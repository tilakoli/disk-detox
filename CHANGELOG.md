# Changelog

## 1.0.0 - 2026-12-19
- First release: `scan.py` (read-only) and `clean.py` (dry run by default) for macOS, Windows and Linux.
- 30+ known cache targets: npm, Yarn, pnpm, Bun, Expo, Gradle, Maven, pip, uv, Cargo, Go, Xcode, CocoaPods, Homebrew, Playwright, Puppeteer, browsers, OS temp files.
- Leftover detection for apps that are no longer installed.
- Real on-disk sizes (sparse disk images reported correctly).
- Safety guards: home-only, protected folders, review gating, running-app check, Trash for leftovers.
- Mounted-home mode (`--os`, `--home-dir`, `--apps-dir`) for sandboxed agents.
