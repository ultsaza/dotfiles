-- Select the language server before starting it, per project.
return {
  {
    "WhoIsSethDaniel/mason-tool-installer.nvim",
    opts = { ensure_installed = { "deno" } },
  },
  {
    "AstroNvim/astrolsp",
    opts = {
      servers = { "denols" },
      config = {
        denols = {
          root_dir = function(bufnr, on_dir)
            local root = vim.fs.root(bufnr, { "deno.json", "deno.jsonc" })
            if root then on_dir(root) end
          end,
          workspace_required = true,
        },
        vtsls = {
          root_dir = function(bufnr, on_dir)
            if vim.fs.root(bufnr, { "deno.json", "deno.jsonc" }) then return end
            local root = vim.fs.root(bufnr, { "tsconfig.json", "jsconfig.json", "package.json", ".git" })
            on_dir(root or vim.fs.dirname(vim.api.nvim_buf_get_name(bufnr)))
          end,
        },
      },
    },
  },
}
