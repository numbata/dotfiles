-- The main branch uses native Neovim Treesitter APIs (Neovim >= 0.12).
vim.treesitter.language.register("cpp", "arduino")
local parsers = {
  "lua", "vim", "vimdoc", "query", "ruby", "python", "go", "rust", "c", "cpp",
  "javascript", "typescript", "tsx", "html", "css", "json", "yaml", "toml",
  "markdown", "markdown_inline", "bash", "dockerfile", "sql", "regex",
}
require("nvim-treesitter").install(parsers)
vim.api.nvim_create_autocmd("FileType", {
  callback = function(event)
    local stats = vim.uv.fs_stat(vim.api.nvim_buf_get_name(event.buf))
    if stats and stats.size > 100 * 1024 then return end
    local lang = vim.treesitter.language.get_lang(vim.bo[event.buf].filetype)
    if lang and pcall(vim.treesitter.start, event.buf, lang) then
      vim.wo.foldmethod = "expr"
      vim.wo.foldexpr = "v:lua.vim.treesitter.foldexpr()"
      vim.wo.foldenable = false
    end
  end,
})
