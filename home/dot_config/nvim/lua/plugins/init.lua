-- Plugin Configuration
-- Using lazy.nvim as plugin manager

require("lazy").setup({
  -- Core functionality plugins
  {
    "neovim/nvim-lspconfig",
    dependencies = {
      "mason-org/mason.nvim",
      "mason-org/mason-lspconfig.nvim",
    },
    config = function()
      require("plugins.lsp")
    end,
  },

  -- Completion
  {
    "hrsh7th/nvim-cmp",
    dependencies = {
      "hrsh7th/cmp-nvim-lsp",
      "hrsh7th/cmp-buffer",
      "hrsh7th/cmp-path",
      "L3MON4D3/LuaSnip",
      "saadparwaiz1/cmp_luasnip",
    },
    config = function()
      require("plugins.completion")
    end,
  },

  -- Treesitter for syntax highlighting
  {
    "nvim-treesitter/nvim-treesitter",
    branch = "main",
    lazy = false,
    build = ":TSUpdate",
    config = function()
      require("plugins.treesitter")
    end,
  },

  -- Telescope fuzzy finder
  {
    "nvim-telescope/telescope.nvim",
    dependencies = { "nvim-lua/plenary.nvim" },
    config = function()
      require("plugins.telescope")
    end,
  },

  -- File explorer
  {
    "nvim-tree/nvim-tree.lua",
    dependencies = { "nvim-tree/nvim-web-devicons" },
    opts = {
      hijack_netrw = false, -- netrw is disabled before plugins load
      view = {
        width = 30,
      },
      filters = {
        dotfiles = false,
      },
    },
  },

  -- Status line
  {
    "nvim-lualine/lualine.nvim",
    dependencies = { "nvim-tree/nvim-web-devicons" },
    config = function()
      require("plugins.ui").setup_lualine()
    end,
  },

  -- Git integration
  {
    "lewis6991/gitsigns.nvim",
    config = function()
      require("plugins.ui").setup_gitsigns()
    end,
  },

  -- Git wrapper (keep from vim)
  { "tpope/vim-fugitive" },

  -- Colorscheme
  {
    "sonph/onehalf",
    init = function(plugin) vim.opt.rtp:append(plugin.dir .. "/vim") end,
    config = function()
      require("plugins.ui").setup_colorscheme()
    end,
  },
  { "catppuccin/nvim", name = "catppuccin" },

  -- Editor enhancement
  {
    "kylechui/nvim-surround",
    version = "*",
    event = "VeryLazy",
    config = function()
      require("nvim-surround").setup({})
    end,
  },


  {
    "windwp/nvim-autopairs",
    event = "InsertEnter",
    config = function()
      require("nvim-autopairs").setup({})
    end,
  },

  -- Which-key (shows keybindings)
  {
    "folke/which-key.nvim",
    event = "VeryLazy",
    config = function()
      require("which-key").setup({})
    end,
  },

  -- Indent guides
  {
    "lukas-reineke/indent-blankline.nvim",
    main = "ibl",
    opts = {},
  },

  -- Keep some vim plugins that work well
  { "tpope/vim-repeat" },
  { "tpope/vim-obsession" },
  { "tpope/vim-dispatch" },
  { "bogado/file-line" },
  { "mg979/vim-visual-multi" },
  { "AndrewRadev/linediff.vim" },

  -- Motion (modern replacement for easymotion)
  {
    "folke/flash.nvim",
    event = "VeryLazy",
    opts = {},
    keys = {
      { "s", mode = { "n", "x", "o" }, function() require("flash").jump() end, desc = "Flash" },
      { "S", mode = { "n", "x", "o" }, function() require("flash").treesitter() end, desc = "Flash Treesitter" },
    },
  },

  -- Language-specific plugins (only those not covered by Treesitter/LSP)
  { "tpope/vim-rails" },
  { "tpope/vim-endwise", ft = "ruby" },
  { "slim-template/vim-slim", ft = "slim" },
  {
    "stevearc/conform.nvim",
    config = function() require("plugins.format") end,
  },
  {
    "folke/sidekick.nvim",
    cond = require("core.features").sidekick,
    opts = { nes = { enabled = false } },
    keys = {
      { "<leader>aa", function() require("sidekick.cli").toggle() end, desc = "Agent terminal" },
      { "<leader>as", function() require("sidekick.cli").send({ msg = "{selection}" }) end, mode = "x", desc = "Send selection to agent" },
    },
  },
}, {
  -- Lazy.nvim configuration
  ui = {
    border = "rounded",
  },
  performance = {
    rtp = {
      disabled_plugins = {
        "gzip",
        "tarPlugin",
        "tohtml",
        "tutor",
        "zipPlugin",
      },
    },
  },
})
