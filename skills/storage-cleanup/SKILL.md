---
name: storage-cleanup
description: Find and safely free up disk space on macOS, Windows or Linux. Covers caches, temporary files, forgotten installers, duplicate and large files, leftovers from uninstalled apps, phone backups, developer caches, and the mysterious "Documents", "Other" or "System Data" storage. Use when someone says their disk or storage is full or low, asks what is taking up space, or asks to clean up their computer, caches or junk files.
license: MIT
---

# Storage cleanup

Help anyone, technical or not, get disk space back safely. Work in one pass: **scan everything, show one clear list, get one yes, clean, report.** Use the bundled scripts rather than improvising delete commands. They measure real sizes and enforce the safety rules.

- `scripts/scan.py`: read-only. Prints a report, or JSON with `--json`.
- `scripts/clean.py`: cleans by target id or path. Preview by default; nothing changes without `--yes`.
- `references/platforms.md`: what each system's storage categories mean, plus cleanups only the user can do (admin rights, app settings).
- `references/manual-fallback.md`: click-by-click steps when you can only see the screen.

Both scripts need only Python 3.8+ and its standard library. Use `python3` on macOS and Linux, and `py` (or `python`) on Windows.

## 1. Choose how to run

| Situation | What to do |
|---|---|
| You have a shell on the person's computer | `python3 <skill>/scripts/scan.py --home` |
| Your shell is a sandbox with the person's folders **mounted** | Add `--os darwin\|windows\|linux --home-dir <mounted home folder>`, plus `--apps-dir <mounted apps folder>` to detect leftovers. The scripts can't see open apps from there, so ask the person to quit the apps involved. Tool cleanup commands are skipped and folders are removed directly. |
| You can only see and click the screen | Follow `references/manual-fallback.md` |
| Python isn't installed | macOS: `xcode-select --install`. Windows: `winget install Python.Python.3.12`. Otherwise use the manual fallback. |

If some folders can't be read from where you run (sandboxes often block app-data folders), check them in the file manager instead, and say which parts you couldn't scan.

## 2. Scan

```
python3 scripts/scan.py --home                       # caches, leftovers, home folder breakdown
python3 scripts/scan.py --large-files 1000           # also: single files over 1 GB
python3 scripts/scan.py --duplicates 10              # also: identical files over 10 MB
python3 scripts/scan.py --json                       # for post-processing
```

A full scan can take a few minutes. Each item gives up after `--timeout` seconds (default 60) and is then marked as a minimum size. Ask whether the person wants duplicates and large files checked, or include them when they asked for a thorough cleanup. Those scans look through their personal folders.

Explain these when they come up, in plain words:
- **"Documents", "Other" and "System Data" are catch-all categories** in storage settings. They include hidden app and cache folders, which is why the real Documents folder can look nearly empty.
- **Some disk images report a fake size.** Container and virtual-machine images can show hundreds of GB in a file manager while using far less. The scan shows the real figure.
- **Anything moved to the Trash or Recycle Bin frees space only once it's emptied.**

## 3. Present one list, ask once

Translate ids into plain names, and keep it short:
1. **Safe to clear** (`safety: safe`): things that rebuild themselves (caches, temp files, logs). Give the total.
2. **Your call** (`safety: review`): installers in Downloads, downloaded models, archives, container images. Say what would be lost.
3. **Duplicates and large files**: show where each copy lives. Suggest keeping the oldest copy or the one in the most sensible folder, and let the person choose.
4. **Possible leftovers**: data of apps that look uninstalled. Check each one before calling it safe. A folder changed recently, or one that belongs to an app installed under a different name, means "ask".
5. **Only you can do this** (`method: manual`): phone backups, message attachments, items needing admin rights. Give the exact steps from the note or `references/platforms.md`.

Never present `safety: never` items as removable. Mention them only to explain where space went.

Then ask one question that names the items, e.g. "Clear the safe items (~6 GB) and move the 3 old installers and 2 duplicate videos to the Trash?" Say what is deleted directly (only self-rebuilding caches) and what goes to the Trash.

## 4. Clean

```
python3 scripts/clean.py --ids browser-caches app-caches                  # preview
python3 scripts/clean.py --ids browser-caches app-caches --yes
python3 scripts/clean.py --ids old-installers --allow-review --yes        # "your call" items
python3 scripts/clean.py --paths "<duplicate or leftover>" ... --yes      # always to Trash
```

`clean.py` enforces the rules by itself:
- It refuses `never` and `manual` items.
- `review` items need `--allow-review`.
- It never touches anything outside the home folder, a protected folder (Documents, Desktop, Downloads, Pictures, cloud drives, mail, keychains...) or a parent of one, or a photo or music library.
- It skips caches of open apps.
- `--paths` always go to the Trash.

If it refuses something, tell the person why. Don't work around it with raw shell commands.

If deleting fails with a permission error in a sandbox, ask for delete permission for exactly those folders, or move the items to the Trash through the file manager.

## 5. Report

Give the free space before and after (`clean.py` prints both). Say what went to the Trash and needs emptying, what was skipped and why, and any steps left for the person, with exact instructions.

## Rules

- Nothing is removed without the person's explicit yes for those items. A yes covers only what was named.
- Prefer the Trash. Delete directly only caches that rebuild themselves, and say so.
- Never touch personal documents, photos, music, mail, messages, passwords, browser profiles or cloud-synced folders. Duplicates are the one exception, and only the extra copies the person picked.
- Don't uninstall apps, empty the Trash or run admin commands unless the person asks for exactly that.
- Be honest about partial scans and folders you couldn't read.
- Keep replies short and jargon-free: one table plus one question.

## Extending

Each location is one entry in `scripts/targets.py`, with its system, paths, safety level and method. The tests in `tests/` check the catalog's consistency.
