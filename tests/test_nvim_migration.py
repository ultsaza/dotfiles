"""Check that moving the AstroCommunity spec preserves local overrides."""

from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


SOURCE = Path(__file__).resolve().parents[1]
LEGACY_SPEC = '''return {
  "AstroNvim/astrocommunity",
  { import = "astrocommunity.pack.lua" },
  { import = "astrocommunity.pack.python" },
  { import = "astrocommunity.pack.typescript-all-in-one" },
  { import = "astrocommunity.pack.rust" },
  { import = "astrocommunity.pack.cpp" },
  { import = "astrocommunity.pack.nix" },
  { import = "astrocommunity.pack.java" },
  { import = "astrocommunity.pack.scala" },
  { import = "astrocommunity.completion.copilot-lua-cmp" },
}
'''


class NeovimMigrationTest(unittest.TestCase):
    def test_retires_only_unmodified_legacy_community_spec(self):
        chezmoi = shutil.which("chezmoi")
        self.assertIsNotNone(chezmoi, "Install chezmoi to test Neovim migration")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            home = root / "Home with spaces"
            legacy = home / ".config/nvim/lua/plugins/community.lua"
            legacy.parent.mkdir(parents=True)
            original = root / "outside.lua"
            original.write_text(LEGACY_SPEC)
            config = root / "chezmoi.toml"
            config.touch()
            command = [
                chezmoi, "--source", str(SOURCE), "--destination", str(home),
                "--config", str(config), "--persistent-state", str(root / "state"),
                "--cache", str(root / "cache"), "--no-tty", "apply", "--exclude=scripts",
                str(home / ".config/nvim"),
            ]

            def apply():
                result = subprocess.run(command, capture_output=True, text=True, timeout=20)
                self.assertEqual(result.returncode, 0, result.stderr)

            legacy.write_text(LEGACY_SPEC)
            apply()
            self.assertFalse(legacy.exists(), "old duplicate spec remains on upgrade")
            self.assertTrue((home / ".config/nvim/lua/community.lua").is_file())
            apply()
            self.assertFalse(legacy.exists())

            customized = "-- local override\n" + LEGACY_SPEC
            legacy.write_text(customized)
            apply()
            self.assertEqual(legacy.read_text(), customized)

            legacy.unlink()
            legacy.symlink_to(original)
            apply()
            self.assertTrue(legacy.is_symlink())
            self.assertEqual(original.read_text(), LEGACY_SPEC)

    def test_remove_does_not_follow_symlinked_ancestors(self):
        parents = (".config", ".config/nvim", ".config/nvim/lua", ".config/nvim/lua/plugins")
        for parent in parents:
            with self.subTest(parent=parent), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                home = root / "home"
                symlink = home / parent
                symlink.parent.mkdir(parents=True)
                outside = root / "outside"
                outside.mkdir()
                symlink.symlink_to(outside, target_is_directory=True)
                legacy = Path(".config/nvim/lua/plugins/community.lua")
                external_file = outside / legacy.relative_to(parent)
                external_file.parent.mkdir(parents=True, exist_ok=True)
                external_file.write_text(LEGACY_SPEC)
                config = root / "chezmoi.toml"
                config.touch()
                subprocess.run([
                    "chezmoi", "--source", str(SOURCE), "--destination", str(home),
                    "--config", str(config), "--persistent-state", str(root / "state"),
                    "--no-tty", "apply", "--exclude=scripts", str(home / legacy),
                ], capture_output=True, text=True, timeout=20)
                self.assertTrue(symlink.is_symlink())
                self.assertTrue(external_file.is_file(), "legacy spec outside the destination was removed")
                self.assertEqual(external_file.read_text(), LEGACY_SPEC)

    def test_respects_an_explicit_java_home(self):
        with tempfile.TemporaryDirectory() as directory:
            java_home = Path(directory) / "Project JDK"
            java = java_home / "bin/java"
            java.parent.mkdir(parents=True)
            java.write_text("#!/bin/sh\nexit 0\n")
            java.chmod(0o755)
            root = SOURCE / "private_dot_config/nvim/lua"
            lua = '''
local lua_dir, java_home = unpack(arg)
vim.env.JAVA_HOME = java_home
local executable = vim.fn.executable
vim.fn.executable = function(path)
  if path:match('temurin%-25%.jdk') or path:match('java%-25%-openjdk') then return 1 end
  return executable(path)
end
dofile(lua_dir .. '/runtime_paths.lua')
assert(vim.env.JAVA_HOME == java_home, 'explicit JAVA_HOME was overwritten')
assert(vim.fn.exepath('java') == java_home .. '/bin/java', 'explicit JDK is not first on PATH')
'''
            script = Path(directory) / "check.lua"
            script.write_text(lua)
            result = subprocess.run(["nvim", "-l", str(script), str(root), str(java_home)],
                                    capture_output=True, text=True, timeout=15)
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_keeps_other_plugin_specs_without_loading_legacy_community(self):
        with tempfile.TemporaryDirectory() as directory:
            root = SOURCE / "private_dot_config/nvim/lua"
            lua = '''
local modules = { 'plugins.java', 'plugins.community', 'plugins.user', 'plugins' }
package.loaded['plugins'] = { 'example/root-plugin' }
package.loaded['lazy.core.util'] = { lsmod = function(root, visit)
  assert(root == 'plugins')
  for _, module in ipairs(modules) do visit(module, module == 'plugins' and arg[2] or nil) end
end }
package.loaded.lazy = { setup = function(spec)
  local imports, root_spec = {}, false
  for _, entry in ipairs(spec) do
    if entry.import == 'plugins' then error('legacy plugin spec would still be loaded') end
    if type(entry.import) == 'function' then
      for _, item in ipairs(entry.import()) do
        if item.import then imports[item.import] = true end
        if type(item.import) == 'function' then
          local value = item.import()
          if value[1] == 'example/root-plugin' then root_spec = true end
        end
      end
    end
  end
  assert(imports['plugins.java'] and imports['plugins.user'], 'normal plugin specs were skipped')
  assert(not imports['plugins'] and not imports['plugins.community'], 'legacy plugin spec would still be loaded')
  assert(root_spec, 'root plugin spec was not preserved')
end }
dofile(arg[1] .. '/lazy_setup.lua')
'''
            script = Path(directory) / "check.lua"
            script.write_text(lua)
            for name in ("plugins.lua", "plugins/init.lua"):
                with self.subTest(name=name):
                    root_spec = Path(directory) / name
                    root_spec.parent.mkdir(exist_ok=True)
                    root_spec.write_text("return { 'example/root-plugin' }\n")
                    result = subprocess.run(["nvim", "-l", str(script), str(root), str(root_spec)],
                                            capture_output=True, text=True, timeout=15)
                    self.assertEqual(result.returncode, 0, result.stderr)

    def test_uses_separate_plugin_storage_for_astronvim_v6(self):
        with tempfile.TemporaryDirectory() as directory:
            root = SOURCE / "private_dot_config/nvim/lua"
            lua = '''
package.loaded.lazy = { setup = function(_, opts)
  assert(opts.root == vim.fn.stdpath('data') .. '/lazy-astro6', 'old AstroNvim plugin cache was reused')
end }
dofile(arg[1] .. '/lazy_setup.lua')
'''
            script = Path(directory) / "check.lua"
            script.write_text(lua)
            result = subprocess.run(["nvim", "-l", str(script), str(root)],
                                    capture_output=True, text=True, timeout=15)
            self.assertEqual(result.returncode, 0, result.stderr)
