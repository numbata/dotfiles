# Neovim plugin decisions

All 41 previous declared/installed plugin checkouts were audited before this
change. Old checkouts matched the previous lockfile; that did not establish
working configuration. None of their repositories was archived at audit time.
Old age alone was not used as a removal criterion.

The resulting configuration requires Neovim 0.12+. The lockfile records exact
upstream commits, including optional Sidekick. This inventory records purpose;
the smoke checks do not prove every language server or command works in a real
project. Review plugin upgrades as a set with the editor baseline.

| Plugin | Decision |
|---|---|
| [LuaSnip](https://github.com/L3MON4D3/LuaSnip) | Retain existing editing/navigation functionality or its dependency. |
| [catppuccin](https://github.com/catppuccin/nvim) | Fallback theme. |
| [cmp-buffer](https://github.com/hrsh7th/cmp-buffer) | Retain existing editing/navigation functionality or its dependency. |
| [cmp-nvim-lsp](https://github.com/hrsh7th/cmp-nvim-lsp) | Retain existing editing/navigation functionality or its dependency. |
| [cmp-path](https://github.com/hrsh7th/cmp-path) | Retain existing editing/navigation functionality or its dependency. |
| [cmp_luasnip](https://github.com/saadparwaiz1/cmp_luasnip) | Retain existing editing/navigation functionality or its dependency. |
| [conform.nvim](https://github.com/stevearc/conform.nvim) | Explicit project-aware formatting. |
| [file-line](https://github.com/bogado/file-line) | Retain existing editing/navigation functionality or its dependency. |
| [flash.nvim](https://github.com/folke/flash.nvim) | Retain existing editing/navigation functionality or its dependency. |
| [gitsigns.nvim](https://github.com/lewis6991/gitsigns.nvim) | Git hunks; migrated deprecated navigation/actions. |
| [indent-blankline.nvim](https://github.com/lukas-reineke/indent-blankline.nvim) | Retain existing editing/navigation functionality or its dependency. |
| [lazy.nvim](https://github.com/folke/lazy.nvim) | Plugin manager; restore committed versions. |
| [linediff.vim](https://github.com/AndrewRadev/linediff.vim) | Retain existing editing/navigation functionality or its dependency. |
| [lualine.nvim](https://github.com/nvim-lualine/lualine.nvim) | Retain existing editing/navigation functionality or its dependency. |
| [mason-lspconfig.nvim](https://github.com/mason-org/mason-lspconfig.nvim) | Native server enable/install integration; removed old handlers. |
| [mason.nvim](https://github.com/mason-org/mason.nvim) | Editor server installer; repository moved to mason-org. |
| [nvim-autopairs](https://github.com/windwp/nvim-autopairs) | Retain existing editing/navigation functionality or its dependency. |
| [nvim-cmp](https://github.com/hrsh7th/nvim-cmp) | Retain existing editing/navigation functionality or its dependency. |
| [nvim-lspconfig](https://github.com/neovim/nvim-lspconfig) | Server definitions with native vim.lsp.config/enable. |
| [nvim-surround](https://github.com/kylechui/nvim-surround) | Retain existing editing/navigation functionality or its dependency. |
| [nvim-tree.lua](https://github.com/nvim-tree/nvim-tree.lua) | Retain existing editing/navigation functionality or its dependency. |
| [nvim-treesitter](https://github.com/nvim-treesitter/nvim-treesitter) | Main API rewrite; Neovim 0.12+, includes Python/C/C++ parsers. |
| [nvim-web-devicons](https://github.com/nvim-tree/nvim-web-devicons) | Retain existing editing/navigation functionality or its dependency. |
| [onehalf](https://github.com/sonph/onehalf) | Retain light theme; add its vim/ runtime directory. |
| [plenary.nvim](https://github.com/nvim-lua/plenary.nvim) | Retain existing editing/navigation functionality or its dependency. |
| [sidekick.nvim](https://github.com/folke/sidekick.nvim) | Optional CLI terminals only; NES disabled. |
| [telescope.nvim](https://github.com/nvim-telescope/telescope.nvim) | Retain existing editing/navigation functionality or its dependency. |
| [vim-dispatch](https://github.com/tpope/vim-dispatch) | Retain existing editing/navigation functionality or its dependency. |
| [vim-endwise](https://github.com/tpope/vim-endwise) | Retain existing editing/navigation functionality or its dependency. |
| [vim-fugitive](https://github.com/tpope/vim-fugitive) | Retain existing editing/navigation functionality or its dependency. |
| [vim-obsession](https://github.com/tpope/vim-obsession) | Retain existing editing/navigation functionality or its dependency. |
| [vim-rails](https://github.com/tpope/vim-rails) | Rails navigation; available when entering templates first. |
| [vim-repeat](https://github.com/tpope/vim-repeat) | Retain existing editing/navigation functionality or its dependency. |
| [vim-slim](https://github.com/slim-template/vim-slim) | Retain existing editing/navigation functionality or its dependency. |
| [vim-visual-multi](https://github.com/mg979/vim-visual-multi) | Retain existing editing/navigation functionality or its dependency. |
| [which-key.nvim](https://github.com/folke/which-key.nvim) | Retain existing editing/navigation functionality or its dependency. |

Removed from the declarations:

- `editorconfig-vim`: native EditorConfig has been included since Neovim 0.9.
- `Comment.nvim`: use native `gc`/`gcc` commenting.
- `copilot.vim`: inline AI completion was not selected; agent CLI handoff is separate.
- `vim-go`: use gopls/gofmt and project Go commands without duplicate server/tool installation.
- `phoenix.vim`: Elixir/Phoenix is outside the selected language profile.
- `vim-colors-solarized` and `tokyonight.nvim`: unused alternative themes.

The old configuration used removed Mason handler options and the removed
`nvim-treesitter.configs` module. It also pointed Onehalf at the wrong runtime
directory. Those were compatibility errors, not reasons to replace the editor.
Global trailing-whitespace deletion was removed because it changed Markdown hard
breaks. LSP signature help uses `,k`, preserving Ctrl+k window navigation.

The optional Sidekick plugin launches existing CLIs; it is not an API client and
requires no Copilot subscription in CLI-only mode. Its lock entry is retained
when disabled; enable it before deliberately updating it with `dotupdate --plugins`.
