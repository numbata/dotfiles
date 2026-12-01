-- Run after rendering into a disposable XDG home and restoring the plugin lock.
-- Requires the Brewfile compiler/tree-sitter prerequisites; never use `nvim -l`,
-- which skips normal init. Use --headless '+luafile /absolute/path/to/this/file'.
assert(vim.wait(90000, function()
  return vim.fn.filereadable(vim.fn.stdpath("data") .. "/site/parser/python.so") == 1
end, 500), "Python parser install timed out")
vim.wait(500)
assert(vim.v.errmsg == "", vim.v.errmsg)
assert(vim.g.colors_name == "onehalflight", "light theme failed")
assert(vim.lsp.config.basedpyright and vim.lsp.config.ruff, "Python servers missing")
assert(vim.lsp.config.gopls.settings.gopls.gofumpt, "Go settings missing")
assert(vim.lsp.config.rust_analyzer.settings["rust-analyzer"].check.command == "clippy")
if require("core.features").arduino then
  assert(vim.tbl_contains(vim.lsp.config.arduino_language_server.filetypes, "arduino"), "sketch LSP missing")
  assert(vim.treesitter.language.get_lang("arduino") == "cpp", "sketch parser mapping missing")
end
assert(require("conform").format, "formatter not loaded")
assert(vim.fn.maparg("<C-k>", "n") == "<C-W>k", "window navigation overwritten")
assert(vim.fn.maparg(",ay", "n") ~= "", "agent reference mapping missing")
local lock = vim.json.decode(table.concat(vim.fn.readfile(vim.fn.stdpath("config") .. "/lazy-lock.json"), "\n"))
assert(lock["sidekick.nvim"], "optional Sidekick pin lost during restore")
if require("core.features").sidekick then
  assert(require("sidekick.cli").toggle, "optional CLI integration failed")
end
print("NEOVIM_SMOKE_OK")
vim.cmd("qa!")
