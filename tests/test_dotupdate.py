import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class DotupdateTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        (self.root / '.config/uv').mkdir(parents=True)
        (self.root / '.config/uv/.python-version').write_text('3.15.2\n')
        self.log = self.root / 'commands.jsonl'
        self.env = dict(os.environ, HOME=str(self.root), MOCK_LOG=str(self.log))
        source = (ROOT / 'home/dot_local/bin/executable_dotupdate').read_text()
        source = '\n'.join('export PATH="' + str(self.root) + ':/usr/bin:/bin"' if line.startswith('export PATH=') else line for line in source.splitlines())
        source = source.replace('/usr/bin/osascript', str(self.root / 'osascript'))
        self.script = self.root / 'dotupdate'
        self.script.write_text(source)
        mock = "#!" + os.sys.executable + "\n" + r"""
import json, os, sys
from pathlib import Path
name = Path(sys.argv[0]).name
with open(os.environ['MOCK_LOG'], 'a') as f:
    f.write(json.dumps([name, sys.argv[1:], os.getcwd()]) + '\n')
if name == 'chezmoi' and sys.argv[1:] == ['source-path']:
    print(os.environ['HOME'])
if name == 'git' and os.environ.get('MOCK_DIRTY'):
    print(' M config.toml')
"""
        for name in ['brew', 'mise', 'nvim', 'chezmoi', 'git', 'osascript', 'uv', 'rustup', 'arduino-cli']:
            p = self.root / name
            p.write_text(mock)
            p.chmod(0o755)

    def run_update(self, *args):
        return subprocess.run(['/bin/bash', str(self.script), *args], env=self.env, capture_output=True, text=True, cwd='/')

    def commands(self):
        return [json.loads(line) for line in self.log.read_text().splitlines()] if self.log.exists() else []

    def test_check_never_installs(self):
        result = self.run_update('--check')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([(name, args) for name, args, _ in self.commands()], [
            ('brew', ['update']), ('brew', ['outdated', '--greedy']), ('mise', ['outdated']),
            ('uv', ['python', 'list', '--only-installed']), ('rustup', ['show'])])

    def test_update_uses_home_and_restores_locked_plugins(self):
        result = self.run_update()
        self.assertEqual(result.returncode, 0, result.stderr)
        calls = self.commands()
        self.assertIn(['brew', ['bundle', 'install', '--global'], str(self.root)], calls)
        self.assertIn(['mise', ['install'], str(self.root)], calls)
        self.assertIn(['uv', ['tool', 'upgrade', '--all'], str(self.root)], calls)
        self.assertIn(['rustup', ['update', 'stable'], str(self.root)], calls)
        self.assertIn(['mise', ['exec', '--', 'nvim', '--headless', '+Lazy! restore', '+qa'], str(self.root)], calls)
        self.assertFalse(any(name == 'chezmoi' for name, _, _ in calls))
        self.assertTrue(all(cwd == str(self.root) for _, _, cwd in calls))

    def test_sync_refuses_uncommitted_source(self):
        self.env['MOCK_DIRTY'] = '1'
        result = self.run_update('--sync')
        self.assertNotEqual(result.returncode, 0)
        calls = self.commands()
        self.assertTrue(any(name == 'git' for name, _, _ in calls))
        self.assertFalse(any(name == 'brew' or (name == 'chezmoi' and args == ['update']) for name, args, _ in calls))

    def test_clean_sync_updates_before_packages(self):
        result = self.run_update('--sync')
        self.assertEqual(result.returncode, 0, result.stderr)
        calls = [(name, args) for name, args, _ in self.commands()]
        self.assertLess(calls.index(('chezmoi', ['update', '--init'])), calls.index(('brew', ['update'])))

    def test_plugins_only_adds_exact_lockfile(self):
        result = self.run_update('--plugins')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([(name, args) for name, args, _ in self.commands()], [
            ('mise', ['exec', '--', 'nvim', '--headless', '+Lazy! sync', '+qa']),
            ('chezmoi', ['add', '--secrets=error', str(self.root / '.config/nvim/lazy-lock.json')])])

    def test_reminder_does_not_update_anything(self):
        result = self.run_update('--remind')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([name for name, _, _ in self.commands()], ['osascript'])

    def test_invalid_arguments_do_nothing(self):
        for args in [('--invalid',), ('--check', 'extra')]:
            self.assertEqual(self.run_update(*args).returncode, 2)
            self.assertEqual(self.commands(), [])

    def test_partial_install_skips_absent_runtimes(self):
        for absent in ('mise', 'rustup', 'arduino-cli'):
            (self.root / absent).unlink()
        check = self.run_update('--check')
        self.assertEqual(check.returncode, 0, check.stderr)
        self.assertEqual([(name, args) for name, args, _ in self.commands()], [
            ('brew', ['update']), ('brew', ['outdated', '--greedy']),
            ('uv', ['python', 'list', '--only-installed'])])
        self.log.unlink()
        update = self.run_update()
        self.assertEqual(update.returncode, 0, update.stderr)
        calls = self.commands()
        self.assertIn(['uv', ['tool', 'upgrade', '--all'], str(self.root)], calls)
        self.assertIn(['nvim', ['--headless', '+Lazy! restore', '+qa'], str(self.root)], calls)
        self.assertFalse(any(name in ('mise', 'rustup', 'arduino-cli') for name, _, _ in calls))


if __name__ == '__main__':
    unittest.main()
