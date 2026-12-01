"""Render/apply into a disposable home; never execute installation hooks."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import tempfile
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[1]


def toml_value(value):
    if isinstance(value, bool):
        return "true" if value else "false"
    return json.dumps(value)


@unittest.skipUnless(shutil.which("chezmoi"), "chezmoi is needed for template integration checks")
class TemplatesTest(unittest.TestCase):
    def apply_data(self, data):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        home = root / "home"
        home.mkdir()
        binary = root / "op"
        binary.write_text(
            "#!/bin/sh\n"
            """[ "$1" = account ] && { printf '%s' '[{"shorthand":"work","url":"my.1password.com","account_uuid":"U"}]'; exit 0; }\n"""
            "printf '%s' 'ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAITestOnlyPublicKey'\n"
        )
        binary.chmod(0o755)
        config = root / "chezmoi.toml"
        lines = ["[data]"] + [f"{k} = {toml_value(v)}" for k, v in data.items()]
        lines += ["[onepassword]", f'command = "{binary}"']
        config.write_text("\n".join(lines) + "\n")
        env = dict(os.environ, HOME=str(home), XDG_CONFIG_HOME=str(home / ".config"), PATH=str(root) + ":" + os.environ["PATH"])
        args = ["chezmoi", "--config", str(config), "--source", str(ROOT), "--destination", str(home), "--cache", str(root / "cache"), "--persistent-state", str(root / "state.boltdb")]
        result = subprocess.run(args + ["apply", "--exclude=scripts"], env=env, text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.render_args = args
        self.render_env = env
        return home

    def full_data(self, enabled):
        return {
            "profile": "personal" if enabled else "work",
            "gitName": "Test User",
            "gitEmail": "person@example.com" if enabled else "dev@work.example",
            "githubUser": "testuser" if enabled else "",
            "sshPublicKeyReference": "op://test/key/public key",
            "languages": ["ruby", "go", "node", "python", "rust"] if enabled else [],
            "neovim": enabled,
            "sidekick": enabled,
            "aiTools": ["claude-code", "codex", "openchamber"] if enabled else [],
            "guiDevApps": ["vscode", "dbngin", "rectangle"] if enabled else [],
            "containers": enabled,
            "macosPreferences": enabled,
            "cleanupDock": enabled,
            "personalApps": enabled,
            "networking": enabled,
            "arduino": enabled,
            "gpg": enabled,
            "updateReminder": enabled,
        }

    def test_core_is_minimal_and_has_no_optional_or_private_material(self):
        home = self.apply_data(self.full_data(False))
        brew = (home / ".Brewfile").read_text()
        for pkg in ['brew "git"', 'brew "gh"', 'cask "wezterm"', 'cask "1password"', 'cask "1password-cli"']:
            self.assertIn(pkg, brew)
        for absent in [
            'brew "mise"', 'brew "uv"', 'brew "rustup"', 'brew "neovim"', 'brew "openssl@3"',
            'cask "visual-studio-code"', 'cask "dbngin"', 'cask "rectangle"',
            'cask "codex"', 'cask "claude-code"', 'cask "openchamber"',
            'brew "colima"', 'brew "arduino-cli"', 'brew "wireguard-tools"', 'brew "dockutil"',
        ]:
            self.assertNotIn(absent, brew)
        self.assertFalse((home / ".ssh/id_ed25519").exists())
        self.assertFalse((home / ".gpg/private.asc").exists())
        self.assertFalse((home / ".config/wireguard/dns-helper.sh").exists())
        self.assertFalse((home / ".config/nvim").exists())
        self.assertFalse((home / ".config/mise").exists())
        self.assertFalse((home / ".config/uv").exists())
        self.assertFalse((home / ".claude").exists())
        self.assertFalse((home / "Library/LaunchAgents/local.dotfiles-update.plist").exists())
        self.assertNotIn("GITHUB_TOKEN", (home / ".zshrc_profile").read_text())
        self.assertIn(".zshrc.local", (home / ".zshrc_profile").read_text())
        ssh_cfg = (home / ".ssh/config").read_text()
        self.assertIn("Include ~/.ssh/config.local", ssh_cfg)
        self.assertIn("StrictHostKeyChecking yes", ssh_cfg)
        git_cfg = (home / ".gitconfig").read_text()
        self.assertIn('email = "dev@work.example"', git_cfg)
        self.assertNotIn("person@example.com", git_cfg)
        self.assertNotIn("[github]", git_cfg)
        self.assertIn("editor = vim", git_cfg)
        self.assertIn("path = ~/.gitconfig.local", git_cfg)
        self.assertTrue(os.access(home / ".local/bin/project-list", os.X_OK))

    def test_work_python_profile_selects_only_requested_domains(self):
        data = self.full_data(False)
        data.update({
            "languages": ["python"],
            "neovim": True,
            "aiTools": ["claude-code"],
            "guiDevApps": ["rectangle"],
            "macosPreferences": True,
        })
        home = self.apply_data(data)
        brew = (home / ".Brewfile").read_text()
        for expected in ['brew "uv"', 'brew "neovim"', 'cask "claude-code"', 'cask "rectangle"']:
            self.assertIn(expected, brew)
        for absent in ['brew "mise"', 'brew "rustup"', 'brew "openssl@3"', 'cask "codex"', 'cask "openchamber"', 'cask "visual-studio-code"', 'cask "dbngin"', 'cask "spotify"', 'brew "dockutil"']:
            self.assertNotIn(absent, brew)
        self.assertTrue((home / ".config/uv/.python-version").exists())
        self.assertTrue((home / ".claude/settings.json").exists())
        self.assertFalse((home / ".config/mise").exists())
        self.assertIn("dev@work.example ssh-ed25519", (home / ".config/git/allowed_signers").read_text())
        features = (home / ".config/nvim/lua/core/features.lua").read_text()
        self.assertIn("python = true", features)
        self.assertIn("ruby = false", features)
        self.assertIn("go = false", features)
        self.assertIn("node = false", features)
        self.assertIn("rust = false", features)
        self.assertIn("arduino = false", features)

    def test_full_personal_profile_renders_everything(self):
        home = self.apply_data(self.full_data(True))
        brew = (home / ".Brewfile").read_text()
        for expected in [
            'brew "mise"', 'brew "uv"', 'brew "rustup"', 'brew "openssl@3"', 'brew "neovim"',
            'cask "visual-studio-code"', 'cask "dbngin"', 'cask "rectangle"',
            'cask "claude-code"', 'cask "codex"', 'cask "openchamber"',
            'brew "colima"', 'brew "docker"', 'brew "arduino-cli"',
            'brew "wireguard-tools"', 'brew "gnupg"', 'brew "dockutil"', 'cask "spotify"',
        ]:
            self.assertIn(expected, brew)
        for lang in ("ruby", "go", "node"):
            self.assertTrue((home / f".config/mise/conf.d/{lang}.toml").exists())
        self.assertTrue((home / ".config/wireguard/dns-helper.sh").exists())
        self.assertTrue((home / "Library/LaunchAgents/local.dotfiles-update.plist").exists())
        self.assertIn("person@example.com ssh-ed25519", (home / ".config/git/allowed_signers").read_text())
        self.assertIn('user = "testuser"', (home / ".gitconfig").read_text())
        features = (home / ".config/nvim/lua/core/features.lua").read_text()
        self.assertIn("sidekick = true", features)
        self.assertIn("arduino = true", features)
        self.assertIn("ruby = true", features)

    def test_pre_profile_config_still_applies(self):
        """Machines initialised before this PR lack the new keys; apply must not fail."""
        legacy = {k: False for k in ("personalApps", "macosPreferences", "networking", "containers", "gpg", "sidekick")}
        legacy.update(arduino=True, sshPublicKeyReference="op://test/key/public key")
        home = self.apply_data(legacy)
        self.assertNotIn("email =", (home / ".gitconfig").read_text())
        self.assertFalse((home / ".config/git/allowed_signers").exists())
        self.assertIn("editor = nvim", (home / ".gitconfig").read_text())
        self.assertTrue((home / ".config/nvim").exists())
        self.assertIn('brew "mise"', (home / ".Brewfile").read_text())
        self.assertIn("go = true", (home / ".config/nvim/lua/core/features.lua").read_text())
        self.assertIn('cask "claude-code"', (home / ".Brewfile").read_text())
        self.assertTrue((home / "Library/LaunchAgents/local.dotfiles-update.plist").exists())

    def test_op_account_is_passed_to_onepassword(self):
        data = self.full_data(True)
        data["opAccount"] = "my.1password.com"
        home = self.apply_data(data)
        self.assertIn("person@example.com ssh-ed25519", (home / ".config/git/allowed_signers").read_text())

    def test_work_without_identity_neither_signs_nor_trusts_personal_email(self):
        data = self.full_data(False)
        data.update(gitEmail="", sshPublicKeyReference="")
        home = self.apply_data(data)
        git_cfg = (home / ".gitconfig").read_text()
        self.assertIn("useConfigOnly = true", git_cfg)
        self.assertNotIn("gpgsign", git_cfg)
        self.assertNotIn("email =", git_cfg)
        self.assertFalse((home / ".config/git/allowed_signers").exists())
        self.assertNotIn("person@example.com", git_cfg)

    def test_disabled_features_do_not_manage_their_scripts(self):
        self.apply_data(self.full_data(False))
        managed = subprocess.run(self.render_args + ["managed", "--include=scripts"], env=self.render_env, text=True, capture_output=True, check=True).stdout
        for script in ("20_set_macos_defaults", "30_cleanup_dock", "40_install_rosetta", "50_remap_capslock",
                       "55_install_dev_runtimes", "60_install_nvim_plugins", "70_install_arduino", "90_enable_update_reminder"):
            self.assertNotIn(script, managed)
        self.assertIn("10_install_packages", managed)

    def test_runtime_hook_changes_when_languages_change(self):
        script = ROOT / "home/run_once_55_install_dev_runtimes.sh.tmpl"
        data = self.full_data(True)
        self.apply_data(data)
        render = lambda: subprocess.run(self.render_args + ["execute-template", "--file", str(script)], env=self.render_env, text=True, capture_output=True, check=True).stdout
        before = render()
        config = Path(self.render_args[2])
        config.write_text(config.read_text().replace('"rust"]', '"rust", "elixir"]'))
        self.assertNotEqual(before, render())

    def test_none_skips_the_ssh_key_reference(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        config = root / "chezmoi.toml"
        config.write_text('[data]\nsshPublicKeyReference = "none"\n')  # as if typed at the prompt
        result = subprocess.run(
            ["chezmoi", "--config", str(config), "--source", str(ROOT), "--destination", str(root / "h"), "--cache", str(root / "cache"),
             "--persistent-state", str(root / "state.boltdb"), "init", "--promptDefaults"],
            env=dict(os.environ, HOME=str(root)), text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(tomllib.loads(config.read_text())["data"]["sshPublicKeyReference"], "")

    def test_config_defaults_match_chezmoidata(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        home = root / "home"
        home.mkdir()
        config = root / "chezmoi.toml"
        env = dict(os.environ, HOME=str(home))
        result = subprocess.run(
            ["chezmoi", "--config", str(config), "--source", str(ROOT), "--destination", str(home), "--cache", str(root / "cache"), "--persistent-state", str(root / "state.boltdb"), "init", "--promptDefaults"],
            env=env, text=True, capture_output=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        rendered = config.read_text()
        self.assertIn('profile = "personal"', rendered)
        self.assertIn("python", tomllib.loads(rendered)["data"]["languages"])
        personal = tomllib.loads((ROOT / "home/.chezmoidata.toml").read_text())["personal"]
        data = tomllib.loads(rendered)["data"]
        for key in ("languages", "aiTools", "guiDevApps"):
            self.assertEqual(sorted(personal[key]), sorted(data[key]), key)
        self.assertEqual((data["gitName"], data["gitEmail"], data["githubUser"]), ("", "", ""))

    def test_rendered_hooks_have_valid_bash_syntax(self):
        for label, data in [("full", self.full_data(True)), ("minimal", self.full_data(False))]:
            self.apply_data(data)
            for script in sorted((ROOT / "home").glob("run_*.tmpl")):
                with self.subTest(profile=label, script=script.name):
                    rendered = subprocess.run(self.render_args + ["execute-template", "--file", str(script)], env=self.render_env, capture_output=True, text=True, check=True)
                    syntax = subprocess.run(["bash", "-n"], input=rendered.stdout, capture_output=True, text=True)
                    self.assertEqual(syntax.returncode, 0, syntax.stderr)
