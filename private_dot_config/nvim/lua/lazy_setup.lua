require("lazy").setup({
  {
    "AstroNvim/AstroNvim",
    version = "^6", -- Remove version tracking to elect for nightly AstroNvim
    import = "astronvim.plugins",
    opts = { -- AstroNvim options must be set here with the `import` key
      mapleader = " ", -- This ensures the leader key must be configured before Lazy is set up
      maplocalleader = ",", -- This ensures the localleader key must be configured before Lazy is set up
      icons_enabled = true, -- Set to false to disable icons (if no Nerd Font is available)
      pin_plugins = nil, -- Default will pin plugins when tracking `version` of AstroNvim, set to true/false to override
      update_notifications = true, -- Enable/disable notification about running `:Lazy update` twice to update pinned plugins
    },
  },
  { import = "community" },
  {
    name = "dotfiles-plugins",
    import = function()
      local specs = {}
      local seen = {}
      require("lazy.core.util").lsmod("plugins", function(module, path)
        if module == "plugins.community" or seen[module] then return end
        seen[module] = true
        if module == "plugins" then
          -- Load plugins.lua or plugins/init.lua without rescanning the namespace.
          specs[#specs + 1] = { name = module, import = function()
            local chunk, err = loadfile(path)
            if not chunk then return nil, err end
            return chunk()
          end }
        else
          specs[#specs + 1] = { import = module }
        end
      end)
      table.sort(specs, function(a, b) return (a.name or a.import) < (b.name or b.import) end)
      return specs
    end,
  },
} --[[@as LazySpec]], {
  -- Configure any other `lazy.nvim` configuration options here
  root = vim.fn.stdpath "data" .. "/lazy-astro6", -- Install v6 pins, leaving v5 checkouts alone.
  rocks = { enabled = false }, -- No configured plugins require LuaRocks.
  install = { colorscheme = { "astrotheme", "habamax" } },
  ui = { backdrop = 100 },
  performance = {
    rtp = {
      -- disable some rtp plugins, add more to your liking
      disabled_plugins = {
        "gzip",
        "netrwPlugin",
        "tarPlugin",
        "tohtml",
        "zipPlugin",
      },
    },
  },
} --[[@as LazyConfig]])
