# Changelog

Disk Detox was first developed under the working name storage-cleanup.

## 1.0.0 - unreleased
- `scan.py` (read-only) and `clean.py` (preview by default) for macOS, Windows and Linux.
- Everyday cleanup: app and browser caches, temporary files, logs, crash reports, thumbnail caches, installer files in Downloads, mail attachment copies, leftovers of uninstalled apps.
- Duplicate-file and large-file finder for personal folders.
- Guided steps for phone backups, message attachments, Windows.old, Recycle Bin and admin-only cleanups.
- Developer caches: npm, Yarn, pnpm, Bun, pip, uv, Cargo, Go, Gradle, Maven, Xcode, CocoaPods, Homebrew, test browsers, emulators, simulators, container images.
- Real on-disk sizes, so sparse disk images aren't over-reported.
- Safety guards: home folder only, protected folders and media libraries, a separate confirmation for "your call" items, open-app check, Trash for anything that isn't a self-rebuilding cache.
- Mounted-home mode (`--os`, `--home-dir`, `--apps-dir`) for sandboxed agents.
