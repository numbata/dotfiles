require("conform").setup({
  formatters_by_ft = {
    python = { "ruff_fix", "ruff_format" },
    go = { "gofmt" }, rust = { "rustfmt" }, ruby = { "rubocop" },
    javascript = { "prettier" }, typescript = { "prettier" }, typescriptreact = { "prettier" },
    javascriptreact = { "prettier" }, html = { "prettier" }, css = { "prettier" },
    json = { "prettier" }, yaml = { "prettier" }, markdown = { "prettier" },
  },
  formatters = {
    rubocop = {
      command = "bundle",
      prepend_args = { "exec", "rubocop" },
      cwd = require("conform.util").root_file({ "Gemfile" }),
      require_cwd = true,
    },
  },
})
vim.keymap.set({ "n", "v" }, "<leader>f", function()
  require("conform").format({ async = true, lsp_format = "fallback" })
end, { desc = "Format buffer or selection" })
