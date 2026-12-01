-- Mason owns external servers; Rust's server follows the active rustup toolchain.
require("mason").setup()
local capabilities = require("cmp_nvim_lsp").default_capabilities()
local features = require("core.features")
local langs = features.languages or {}
local servers = {
  lua_ls = { settings = { Lua = { diagnostics = { globals = { "vim" } }, workspace = { checkThirdParty = false } } } },
}
if langs.go then
  servers.gopls = { settings = { gopls = { analyses = { unusedparams = true }, staticcheck = true, gofumpt = true } } }
end
if langs.ruby then
  servers.ruby_lsp = {}
end
if langs.python then
  servers.basedpyright = {}
  servers.ruff = {}
end
if langs.node then
  servers.ts_ls = {}
  servers.html = {}
  servers.cssls = {}
  servers.jsonls = {}
end
if features.arduino then
  servers.clangd = {} -- C/C++; sketches use the Arduino server below.
  servers.arduino_language_server = {
    cmd = {
      "arduino-language-server", "-cli", "arduino-cli", "-clangd", "clangd",
      "-cli-config", vim.fn.expand("~/Library/Arduino15/arduino-cli.yaml"),
      "-fqbn", "arduino:renesas_uno:unor4wifi",
    },
  }
end
for name, config in pairs(servers) do
  config.capabilities = capabilities
  vim.lsp.config(name, config)
end
if langs.rust then
  vim.lsp.config("rust_analyzer", {
    capabilities = capabilities,
    -- The rustup proxy follows the active toolchain; an old Mason copy must not shadow it.
    cmd = { "/opt/homebrew/opt/rustup/bin/rust-analyzer" },
    settings = { ["rust-analyzer"] = { check = { command = "clippy" } } },
  })
  vim.lsp.enable("rust_analyzer")
end
require("mason-lspconfig").setup({ ensure_installed = vim.tbl_keys(servers), automatic_enable = vim.tbl_keys(servers) })
vim.diagnostic.config({ virtual_text = true, severity_sort = true, float = { border = "rounded" } })
vim.api.nvim_create_autocmd("LspAttach", {
  callback = function(event)
    local function map(lhs, rhs, desc)
      vim.keymap.set("n", lhs, rhs, { buffer = event.buf, desc = desc })
    end
    map("gd", vim.lsp.buf.definition, "Definition")
    map("gD", vim.lsp.buf.declaration, "Declaration")
    map("gi", vim.lsp.buf.implementation, "Implementation")
    map("gr", vim.lsp.buf.references, "References")
    map("K", vim.lsp.buf.hover, "Hover documentation")
    map("<leader>k", vim.lsp.buf.signature_help, "Signature help")
    map("<leader>rn", vim.lsp.buf.rename, "Rename symbol")
    map("<leader>ca", vim.lsp.buf.code_action, "Code action")
    map("[d", function() vim.diagnostic.jump({ count = -1, float = true }) end, "Previous diagnostic")
    map("]d", function() vim.diagnostic.jump({ count = 1, float = true }) end, "Next diagnostic")
    map("<leader>dl", vim.diagnostic.setloclist, "Diagnostics list")
  end,
})
