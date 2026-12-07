-- Mason also contains alternative servers. Use the ones selected by the language packs.
return {
  "AstroNvim/astrolsp",
  opts = {
    handlers = {
      pyrefly = false,
      ty = false,
      ts_ls = false,
      tsgo = false,
      tsc = false,
    },
  },
}
