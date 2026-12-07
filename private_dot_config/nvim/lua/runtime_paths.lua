-- Make existing language tools available in interactive and SSH sessions alike.
local paths = { vim.fn.expand "~/.local/share/nvim-tools/bin", vim.fn.expand "~/.local/share/coursier/bin", vim.fn.expand "~/Library/Application Support/Coursier/bin" }
for i = #paths, 1, -1 do
  if vim.fn.isdirectory(paths[i]) == 1 then vim.env.PATH = paths[i] .. ":" .. vim.env.PATH end
end
-- Use the system JDK 25 only when the shell did not select a JDK.
local java_home = vim.env.JAVA_HOME
if not java_home or java_home == "" then
  java_home = vim.fn.has "mac" == 1 and "/Library/Java/JavaVirtualMachines/temurin-25.jdk/Contents/Home" or "/usr/lib/jvm/java-25-openjdk-amd64"
end
if vim.fn.executable(java_home .. "/bin/java") == 1 then
  vim.env.JAVA_HOME = java_home
  vim.env.PATH = java_home .. "/bin:" .. vim.env.PATH
end
