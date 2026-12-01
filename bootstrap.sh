#!/bin/bash
# Download to a file and run with Bash; do not pipe this script to sh.
set -euo pipefail
[[ "$(uname -s)" == Darwin && "$(uname -m)" == arm64 ]] || {
    echo 'This bootstrap targets Apple Silicon macOS.' >&2; exit 1;
}
if ! xcode-select -p >/dev/null 2>&1; then
    xcode-select --install
    echo 'Finish installing Command Line Tools, then rerun bootstrap.' >&2
    exit 1
fi
export HOMEBREW_NO_ANALYTICS=1
if [[ -x /opt/homebrew/bin/brew ]]; then
    eval "$(/opt/homebrew/bin/brew shellenv)"
else
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
    eval "$(/opt/homebrew/bin/brew shellenv)"
fi
command -v chezmoi >/dev/null 2>&1 || brew install chezmoi
[[ -d /Applications/1Password.app ]] || brew install --cask 1password
command -v op >/dev/null 2>&1 || brew install --cask 1password-cli
if ! op whoami >/dev/null 2>&1; then
    echo 'Open and unlock 1Password (personal or work account). Enable Settings > Developer > Integrate with 1Password CLI and Use the SSH agent.' >&2
    echo 'Then rerun this script. The public SSH key must be an SSH Key item in your vault.' >&2
    exit 1
fi

source_dir="$(chezmoi source-path 2>/dev/null || true)"
if [[ -n "$source_dir" && -d "$source_dir" ]] && git -C "$source_dir" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    if [[ -n "$(git -C "$source_dir" status --porcelain)" ]]; then
        echo 'Chezmoi source has local changes. Commit or reconcile them before updating.' >&2
        exit 1
    fi
    chezmoi update --init -v
else
    # Overrides allow testing a branch or fork before it is merged.
    repo="${DOTFILES_REPO_URL:-https://github.com/numbata/dotfiles.git}"
    ref="${DOTFILES_REF:-main}"
    chezmoi init --apply -v --branch "$ref" "$repo"
fi
