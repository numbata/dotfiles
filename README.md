# numbata’s Mac development setup

Apple Silicon macOS dotfiles for Ruby, Go, Rust, Python, web/CLI projects and
Arduino UNO R4 WiFi. Neovim is the primary editor; **VS Code stays installed**.
WezTerm provides project workspaces and persistent local terminal sessions.

## Bootstrap a new Mac

Install available macOS updates first. Download the script, inspect it, then run
it with **Bash** (it is not a POSIX `sh` script):

```sh
curl -fsSLo /tmp/dotfiles-bootstrap.sh https://raw.githubusercontent.com/numbata/dotfiles/main/bootstrap.sh
less /tmp/dotfiles-bootstrap.sh
bash /tmp/dotfiles-bootstrap.sh
```

The bootstrap targets an ARM64 Mac and is idempotent: on an already-initialized
Mac it skips installed prerequisites (Homebrew, chezmoi, 1Password) and runs
`chezmoi update --init` instead of re-cloning. If Command Line Tools are
missing, finish Apple’s installer and rerun. Full Xcode is not required for this
setup. Homebrew installs chezmoi and 1Password when absent. Open/unlock
1Password, enable its CLI integration and SSH agent in Settings → Developer, and
rerun when prompted. There is no need to export a private SSH key to disk.

On the `personal` profile the default public-key reference is
`op://Private/ssh_key/public key`; `work` defaults to blank (no key, no signing).
The item must be a 1Password **SSH Key** item accessible to its agent (personal or work
account). Initialization asks for the machine profile (`personal` or `work`),
Git identity, SSH key reference, and domains to install; existing answers are
retained. Leave the Git email blank and git refuses to commit until one is set,
for example in `~/.gitconfig.local`. A machine set up from an earlier version of
this repo has no profile answers yet, so re-run `chezmoi init` (bootstrap does it).

| Domain | Personal default | Work default |
|---|---|---|
| Core: Git, modern CLI tools, WezTerm, 1Password | Installed | Installed |
| Neovim + Treesitter (+ optional Sidekick terminals) | Installed (`sidekick` opt-in) | Installed (`sidekick` opt-in) |
| Languages (`ruby`, `go`, `node`, `python`, `rust`) | All 5 | `python` (pick any or `none`) |
| AI tools (`claude-code`, `codex`, `openchamber`) | All 3 | `claude-code` (pick any or `none`) |
| GUI dev tools (`vscode`, `dbngin`, `rectangle`) | All 3 | `vscode`, `rectangle` (pick any or `none`) |
| Arduino IDE/CLI, UNO R4 core and Rosetta | Selected | Opt-in |
| Weekly update reminder LaunchAgent | Selected | Opt-in |
| Personal apps, macOS preferences/Caps Lock, Dock cleanup | Opt-in | Opt-in |
| Tailscale/WireGuard, Colima + Docker CLI, GPG | Opt-in | Opt-in |

Machine-local overrides stay untracked outside chezmoi:
- `~/.zshrc.local` (sourced at the end of `~/.zshrc_profile` for work env vars/aliases)
- `~/.gitconfig.local` (included at the end of `~/.gitconfig`)
- `~/.ssh/config.local` (included at the top of `~/.ssh/config` so host overrides win)

Optional app guide: [Rectangle window layout how-to](docs/rectangle.md).

To change choices later: `chezmoi edit-config`, edit the `[data]` values, then
`chezmoi apply` (or run `chezmoi init` to re-prompt for newly added keys).
Package installation reruns when the selected Brewfile changes. Removing a
choice stops managing that optional file/package declaration; it does not
uninstall existing apps, delete local configurations, or undo preferences.

## First-run checklist

1. Authorize 1Password’s SSH agent and signing prompts. Register the public key
   as an authentication key and a signing key on GitHub as needed. Before
   SSH cloning, obtain and verify the server’s host key through a trusted channel
   and put it in `~/.ssh/known_hosts`. Strict host checking is enabled.
2. Log into Codex (`codex`) and Claude (`claude`) independently. Open OpenChamber
   and connect its providers/integrations. Desktop bundles OpenCode. These tools
   keep their own authentication; dotfiles do not copy tokens or force a model.
3. Open DBngin and create only the database engines/versions your projects need.
   Nothing starts PostgreSQL, MySQL, Redis, or a container VM at login.
4. Start Neovim and inspect `:checkhealth`, `:Mason`, and `:ConformInfo`. Initial
   language-server/parser downloads need internet access and may take time.
5. For Arduino, select UNO R4 WiFi and its port in IDE 2. Use Tools → Programmer
   → ARM CMSIS-DAP compatible, then the debugger. A USB **data** cable is enough;
   this board has onboard debug support. Update connectivity firmware using the
   IDE Firmware Updater if board detection fails.

Existing-machine migration is explicit: obsolete private key files, old MCP
configuration, exported shell tokens, and the former manual SSH agent may still
exist outside chezmoi. Review them locally; applying this repo does not delete
those files or revoke credentials. GPG is available for non-Git needs, but keys
are not imported or automatically trusted.

## Tool ownership

| Language | Global owner | Project workflow |
|---|---|---|
| Ruby | mise, initially 4.0.9 | Pin Ruby per repo; Bundler owns gems/RuboCop |
| Go | mise, initially 1.27.3 | `go.mod`, gopls, gofmt, `go test ./...` |
| Node | mise, initially LTS 24.22.2 | Project package manager/lockfile; local Prettier |
| Python | uv, initially 3.15.2 | `uv init`, `uv sync`, project `.python-version` |
| Rust | rustup stable, minimal profile | `rust-toolchain.toml`, Cargo, rustfmt, Clippy |
| Arduino | Arduino CLI, Renesas UNO core 1.6.0 | Sketch build config and board FQBN |

Project pins override the global baseline. mise does not manage Python or Rust;
there is no second Ruby manager or global gem installation. Use `uv tool install`
for standalone Python tools. Mason owns external editor servers; rust-analyzer
comes from rustup. Formatting runs explicitly with `,f` and uses project tools
where available; Ruby expects `bundle exec rubocop`, web projects use Prettier,
Python uses Mason’s Ruff, Go uses gofmt and Rust uses rustfmt. No blanket
whitespace deletion runs on save.

The default Neovim configuration requires **0.12+** and uses current native LSP
and Treesitter APIs. Plugins are locked in `lazy-lock.json`. Elixir/Nim/Vue and
Copilot are not installed by default; EditorConfig and commenting use Neovim’s
native implementations. Slim/Rails navigation and useful existing editing/Git
plugins are retained. See [the plugin audit](docs/neovim-plugins.md).

## WezTerm projects and agents

`Ctrl+a` is the WezTerm leader. Tmux is not required or installed by default.

| Shortcut | Action |
|---|---|
| Leader `p` | Pick a repository or Git worktree |
| Leader `w` | Switch an existing workspace |
| Leader `e` / `c` / `x` | New Neovim / Claude / Codex tab in the current directory |
| Leader `-` / `|` | Split pane |
| Leader `h/j/k/l` / `z` | Navigate / zoom panes |
| Leader `D` | Detach the GUI from the mux domain, leaving programs running |
| Leader `a` | Send literal Ctrl+a to the program |

The picker scans `~/repos/<owner>/<repo>` and uses Git to discover linked
worktrees, including those outside that tree. Workspace identity is the absolute
path, avoiding repositories with the same basename colliding. It reuses existing
workspaces and supports spaces in paths.

A local WezTerm mux server starts on demand. Detaching and reconnecting retains
live programs while that server runs; deliberately closing panes terminates
them. A reboot/server termination ends processes. This is not automatic reboot
restoration. Remote persistence needs a remote mux server or an optional tmux
setup; ordinary SSH alone does not supply it.

In Neovim, `,ay` copies `file:line` or the selected `file:start-end` reference to
the clipboard for OpenChamber/terminal agents. Copy code with the usual clipboard
yank. Optional Sidekick (`sidekick = true`) adds `,aa` for an agent terminal and
visual `,as` to send selection. It launches the existing CLIs; it does not
configure an API client, require Copilot, or add another subscription.

## Arduino CLI

```sh
arduino-cli board list
arduino-cli compile --fqbn arduino:renesas_uno:unor4wifi --debug ./MySketch
arduino-cli upload --fqbn arduino:renesas_uno:unor4wifi --port /dev/cu.usbmodemXXXX ./MySketch
arduino-cli monitor --port /dev/cu.usbmodemXXXX --config baudrate=115200
```

IDE 2 is the supported initial breakpoint/step debugger. With the Arduino
profile enabled, Neovim uses Mason’s Arduino language server and clangd with the
installed Arduino CLI/core. Sketches keep their native `arduino` filetype and
use the C++ Treesitter parser. The language-server FQBN defaults to the
UNO R4 WiFi; update its `-fqbn` argument in the LSP config when using another
board. The server generates the board-specific compiler metadata, rather than
asking generic clangd to interpret a sketch as plain C++. CLI initialization
preserves an existing `~/Library/Arduino15/arduino-cli.yaml`.
A Neovim DAP integration is not preconfigured.

The current Renesas package ships Intel compiler/OpenOCD binaries, hence Rosetta
is part of the Arduino profile even on an M4. Debugging targets the RA4M1 sketch;
programming the ESP32-S3 connectivity firmware is a separate workflow.
[Official debugging guide](https://docs.arduino.cc/tutorials/uno-r4-wifi/debugger/).

## Updates

```sh
dotupdate --check    # Refresh metadata and report installed/outdated tools
dotupdate            # Apply Brewfile, declared runtimes, uv tools and Rust updates
dotupdate --sync      # First pull/apply dotfiles; refuses a dirty chezmoi checkout
dotupdate --plugins   # Explicit plugin upgrade; capture only the plugin lockfile
```

Routine updates restore committed plugin versions. Review and commit the source
lockfile changed by `--plugins`; optional Sidekick must be enabled to update it.
Renovate proposes weekly changes after a seven-day release delay; major updates
need dashboard approval, and nothing merges automatically. Runtime declarations
stay pinned until their version changes are reviewed. Rust’s global stable
channel advances with `rustup update`; project toolchain pins remain in control.
Enable the Renovate app (or a self-hosted instance) on the repository to scan it.

The Sunday 10:00 LaunchAgent only reminds you. Without a GUI session, reminder
loading is deferred. To disable it locally:

```sh
launchctl bootout "gui/$(id -u)/local.dotfiles-update"
```

The optional DNS helper keeps VPN profiles/keys local. An optional untracked
`~/.config/wireguard/dns.conf` (`domain=<name>` and `nameserver=<ipv4>` lines)
scopes one private domain to a fixed nameserver. After changing it, remove
the old `/etc/resolver/<domain>` file by hand. The file is only as trusted as
the script beside it, since both are user-writable and the helper runs as root.
Disconnect cleans VPN DNS even from a service disabled after
connection. It preserves unrelated manual DNS; VPN-listed addresses that were
already manual are still removed on disconnect. Installing the helper alone
makes no live DNS changes. Configure its hooks in your local WireGuard profile.

`vpnsetup [prefix]` (with `networking` enabled) writes WireGuard profiles from
the 1Password vault named by `VPNSETUP_VAULT` (a vault ID also works) into `~/.config/wireguard/` (mode 0600).
It picks items titled `wireguard-client-<name>` and reads their file attachments `<name>.conf` and optional
`<name>.hosts`. `__HOME__` in either is replaced with `$HOME`, so hooks can call
`__HOME__/.config/wireguard/dns-helper.sh`. Then run `vpnup <name>`. The repo
never records which VPNs exist.

## Verification

```sh
shellcheck bootstrap.sh home/dot_local/bin/executable_dotupdate home/dot_config/wireguard/executable_dns-helper.sh
python3 -m unittest discover -s tests -v
```

The optional `tests/nvim_smoke.lua` checks the real editor configuration after
rendering/restoring it in a disposable XDG home; it requires the declared compiler
and tree-sitter CLI. Both core and Sidekick configurations were smoke-checked.

Template tests require chezmoi and apply only to disposable homes with fake public
key lookup and installation scripts excluded. Tests cover update behavior, DNS
cleanup, optional profiles, and real Git worktrees. Fresh-Mac installation,
1Password approvals, real language-server behavior and physical-board debugging
must still be exercised on the target laptop. Never run bootstrap merely to
validate a patch on your existing workstation.
