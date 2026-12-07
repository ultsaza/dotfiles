# Neovim

この設定は AstroNvim v6 を使います。Neovim 0.11 以降を用意してください。

## AstroNvim v5 から更新する

```sh
chezmoi diff ~/.config/nvim
chezmoi apply ~/.config/nvim
nvim
```

初回起動時に、`lazy.nvim` が `lazy-lock.json` に記載した plugin を `stdpath('data')/lazy-astro6` に導入します。通常の `stdpath('data')` は `~/.local/share/nvim` です。従来の `lazy` 配下の plugin はそのまま残ります。初回の導入にはネットワーク接続が必要です。

旧 `lua/plugins/community.lua` に独自の設定がある場合、ファイルは残りますが v6 では読み込みません。必要な設定だけ別名の `lua/plugins/*.lua` に移してください。管理中の AstroCommunity の import は `lua/community.lua` にあります。

Java では明示した `JAVA_HOME` を優先します。未設定の場合は、macOS の標準配置にある Temurin 25 または Linux の既定パスにある OpenJDK 25 を使います。
