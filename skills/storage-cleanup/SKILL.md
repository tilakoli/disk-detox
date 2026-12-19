---
name: storage-cleanup
description: Find and safely clear wasted disk space on macOS, Windows or Linux - developer caches (npm, Gradle, Xcode, pip, Docker...), app caches, leftovers from uninstalled apps, and the mysterious "Documents"/"Other"/"System Data" storage. Use when the user says their disk is full, storage is low, asks what is using space, or asks to clean caches or junk files.
license: MIT
---

# Storage cleanup

Free real disk space with as little back-and-forth as possible: **scan everything first, show one ranked list, get one go-ahead, clean, report.** The bundled scripts do the measuring and enforce the safety rules, so use them rather than improvising `rm` commands.

- `scripts/scan.py`: read-only scan. Prints a report, or JSON with `--json`.
- `scripts/clean.py`: cleans by target id or leftover path. Dry run by default; changes nothing without `--yes`.
- `references/platforms.md`: what each OS's storage categories mean, plus admin-only cleanups.
- `references/manual-fallback.md`: steps for when you can only click through Finder, Explorer or a file manager.

Both scripts use only the standard library and run on Python 3.8+. Use `python3` on macOS/Linux and `py` or `python` on Windows.

## 1. Pick the right way to run

| Your situation | How to run |
|---|---|
| You have a shell on the user's machine (Claude Code, a local agent) | `python3 <skill>/scripts/scan.py --home` |
| Your shell is a VM or container with the user's folders **mounted** (e.g. a linked computer in the Claude app) | Add `--os darwin\|windows\|linux --home-dir <mounted home>`. Add `--apps-dir <mounted Applications folder>` to enable leftover detection. In this mode the scripts can't see running apps, so ask the user to quit the apps involved. Tool commands (`npm`, `brew`, `xcrun`) are skipped and folders are deleted directly instead. |
| You can only see the screen (computer use, no shell) | Follow `references/manual-fallback.md` |
| Python is missing | macOS: `xcode-select --install` provides python3. Windows: `winget install Python.Python.3.12`. Or use the manual fallback. |

Some folders can't be mounted or read from a sandbox, such as macOS `~/Library/Application Support` or an app's own data folder. Check those visually (Finder list view with "Calculate all sizes") and say which parts you couldn't scan.

## 2. Scan

```
python3 scripts/scan.py --home            # caches, leftovers, home folder breakdown
python3 scripts/scan.py --large-files 1000  # add: single files over 1 GB
python3 scripts/scan.py --json            # when you want to post-process
```

The scan can take a few minutes on big homes. Each item stops after `--timeout` seconds (default 60) and is then marked as a minimum size.

Things to tell the user while presenting results:
- **"Documents" (macOS), "Other" (Windows) and "System Data" are catch-all categories.** They include hidden developer folders, which is why the real Documents folder can look empty while Storage shows tens of GB.
- **Sparse disk images** (Docker, OrbStack, VMs, WSL) show a huge size in Finder or Explorer but use far less. The scan reports real usage and flags the gap.
- Anything moved to the Trash or Recycle Bin frees space only once it's emptied.

## 3. Present one list, ask once

Group the results and keep them short:
1. **Safe to clear** (`safety: safe`): rebuildable caches. Give the total.
2. **Your call** (`safety: review`): removable but might hold something wanted (models, archives, container images, old Node versions). Say what's lost.
3. **Possible leftovers**: folders of apps that look uninstalled. Verify each one first. A recent modified date or a related app under another name (e.g. Arc data while Dia is installed) means "ask", not "safe".
4. **Only you can do this** (`method: manual`): the user has to act (quit an app first, admin rights, the app's own UI). Give the exact step.

Never list `safety: never` items as cleanable. Mention them only to explain where space went (e.g. the Spotlight index).

Then ask one question, e.g. "Clear the safe ones (~19 GB) and move TabNine + GitKraken leftovers to the Trash?" Say which items are deleted permanently (rebuildable caches) and which go to the Trash.

## 4. Clean

```
python3 scripts/clean.py --ids npm-cache gradle-cache uv-cache            # dry run first
python3 scripts/clean.py --ids npm-cache gradle-cache uv-cache --yes
python3 scripts/clean.py --ids orbstack-data --allow-review --yes         # review items
python3 scripts/clean.py --paths "<leftover folder>" --yes                # always to Trash
```

`clean.py` enforces the rules by itself:
- It refuses `never` and `manual` items.
- `review` items need `--allow-review`.
- It won't touch anything outside the home folder, a protected folder (Documents, Desktop, `.ssh`, Keychains, cloud drives...) or a parent of one.
- It skips items whose app is still running.
- `--paths` always go to the Trash.

If it refuses something, relay the reason. Don't work around it with raw shell commands.

If the shell can't delete (a sandbox returns "Operation not permitted"), request delete permission for exactly those folders, or move the items to the Trash through the file manager.

## 5. Report

Give the free space before and after (`clean.py` prints both), what went to the Trash and needs emptying, and what was skipped and why. Spell out any manual steps that are left, e.g. "Quit Claude, then delete ~/Library/Application Support/Claude/vm_bundles".

## Rules

- Nothing is removed without the user's explicit yes for those items. A yes covers only what was named.
- Prefer the Trash for app data. Permanent delete is only for rebuildable caches, and say so.
- Never touch browser profiles, mail, photos, messages, password stores, cloud-synced folders or the user's own documents. Never run `docker system prune` or uninstall apps unless the user asked for exactly that.
- Be honest about partial scans and folders you couldn't read.
- Keep replies short: one table plus one question.

## Extending

Targets live in `scripts/targets.py`, one dict each, with OS, paths, safety and method. Add new ones there; `tests/` checks the catalog's consistency.
