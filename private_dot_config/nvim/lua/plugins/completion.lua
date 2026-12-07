return {
  "saghen/blink.cmp",
  opts = {
    keymap = {
      -- The community Copilot mapping swallowed Ctrl-E when no AI suggestion existed.
      ["<C-e>"] = {
        function(cmp)
          local suggestion = require "copilot.suggestion"
          local visible = suggestion.is_visible()
          if visible then suggestion.dismiss() end
          if cmp.is_visible() then
            cmp.cancel()
            return true
          end
          if visible then return true end
        end,
        "fallback",
      },
    },
  },
}
