-- Clipboard context also works with external OpenChamber and CLI sessions.
local function reference(first, last)
  local path = vim.fn.fnamemodify(vim.api.nvim_buf_get_name(0), ":.")
  if path == "" then return end
  local ref = path .. ":" .. first .. (last ~= first and ("-" .. last) or "")
  vim.fn.setreg("+", ref)
  vim.notify("Copied " .. ref)
end
vim.keymap.set("n", "<leader>ay", function() reference(vim.fn.line("."), vim.fn.line(".")) end, { desc = "Copy file:line for agent" })
vim.keymap.set("x", "<leader>ay", function()
  local a, b = vim.fn.line("v"), vim.fn.line(".")
  reference(math.min(a, b), math.max(a, b))
end, { desc = "Copy file:range for agent" })
