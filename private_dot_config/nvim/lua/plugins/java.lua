return {
  "mfussenegger/nvim-jdtls",
  opts = function(_, opts)
    -- These support jars are not Eclipse bundles and must not be loaded as extensions.
    opts.init_options.bundles = vim.tbl_filter(function(path)
      local name = vim.fs.basename(path)
      return name ~= "com.microsoft.java.test.runner-jar-with-dependencies.jar" and name ~= "jacocoagent.jar"
    end, opts.init_options.bundles or {})
  end,
}
