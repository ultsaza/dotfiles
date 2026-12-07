-- Java files are handled by jdtls; avoid starting two Java language servers.
return {
  "scalameta/nvim-metals",
  ft = { "scala", "sbt" },
}
