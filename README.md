# Disk Detox

**Free up disk space on any computer, safely.** A Claude skill for macOS, Windows and Linux that finds what's filling your drive, explains it in plain words, and clears only what you approve.

Just tell Claude *"my disk is almost full"*, *"what's taking up my storage?"* or *"clean up my computer"*. Claude scans your machine and shows you one simple list: what's safe to remove, what needs your decision, and how much space each item frees. It asks once, cleans, and tells you how much space you got back.

## What it finds

**For everyone**
- **Junk that rebuilds itself:** app caches, browser caches (not your logins or history), temporary files, old logs, crash reports, thumbnail caches
- **Forgotten downloads:** installer files (`.dmg`, `.pkg`, `.exe`, `.msi`, `.deb`...) you already used
- **Leftovers from apps you uninstalled:** data folders that stayed behind
- **Duplicate files:** identical copies of the same photo, video or document
- **Large files:** the biggest single files in your home folder, so you can decide
- **Phone backups and message attachments:** old iPhone/iPad backups and chat media (it shows you where they are; you decide)
- **The mystery storage:** what is really inside "Documents", "Other" or "System Data" in your storage settings

**For developers too**
- Package and build caches: npm, Yarn, pnpm, Bun, pip, uv, Cargo, Go, Gradle, Maven, Xcode, CocoaPods, Homebrew
- Downloaded browsers for test tools, emulators, simulators and container disk images (reported with their real size, not the inflated one your file manager can show)

## How it keeps your files safe

Nothing is removed without your yes, and the safety rules live in the code, not just in the instructions:

- **Scanning only reads.** Cleaning runs as a preview first and changes nothing until confirmed.
- **Your own files are off limits.** It never removes your Documents, Desktop, Downloads, Pictures, Music or Videos folders, your cloud-drive folders, photo libraries, mail, messages or keychains. Inside your folders it only offers specific items you have seen, such as installer files and duplicate copies.
- **Reversible by default.** App data, installers, duplicates and leftovers go to the Trash or Recycle Bin. Only caches that rebuild themselves are deleted directly.
- **"Your call" items** (phone backups, downloaded AI models, container images, old archives) need a separate confirmation, and some are left for you to remove in the app that owns them.
- **Apps stay healthy.** Caches of apps that are still open are skipped.
- **Nothing outside your home folder** is touched, apart from the temporary-files folder on Windows.

## Privacy and what it runs

- **No network access.** The skill never uploads, downloads or sends anything. File names and sizes stay on your computer and in your conversation with Claude.
- **Readable source only.** Everything is plain Python 3.8+ using the standard library, with no packages to install.
- **Commands it may run on your computer**, only while cleaning and only for the matching item:
  - `npm cache clean --force`, `pnpm store prune`, `brew cleanup --prune=all`, `gradle --stop`, `xcrun simctl delete unavailable`: each tool's own cleanup command, used only when that tool is installed
  - `ps` (macOS and Linux) or `tasklist` (Windows), to see which apps are open so their caches are skipped
  - `osascript` (macOS: asks Finder to move items to the Trash, so "Put Back" works) or `gio trash` (Linux), to move items to the Trash
- **What it reads:** folder sizes under your home folder, and the list of installed apps (`/Applications` on macOS, the installed-programs list on Windows, app entries on Linux). It reads file contents only when you ask it to look for duplicates, to compare them.

## Two editions

- **Scripted edition** (this folder): measuring and cleaning are done by bundled Python scripts that enforce the safety rules in code. Install it from GitHub, as shown below.
- **Directory edition** ([`plugin/`](plugin)): the same skill written only as instructions, for Anthropic's Claude directory, which accepts plugins without scripts. Claude follows the same safety rules using your computer's standard commands.

Full details are in the [privacy policy](https://github.com/tilakoli/disk-detox/blob/main/PRIVACY.md).

## Install

**Claude app (claude.ai, desktop):** download `disk-detox.skill` from the [latest release](https://github.com/tilakoli/disk-detox/releases/latest) and upload it under **Settings > Capabilities > Skills**. Your organization may need to allow custom skills.

**Claude Code:**
```
/plugin marketplace add tilakoli/disk-detox
/plugin install disk-detox@disk-detox
```

**Other agents (via [skills.sh](https://skills.sh)):**
```
npx skills add tilakoli/disk-detox
```

## Use it without Claude

The scripts also work on their own:
```
python3 skills/disk-detox/scripts/scan.py --home --duplicates 10
python3 skills/disk-detox/scripts/clean.py --ids browser-caches app-caches        # preview
python3 skills/disk-detox/scripts/clean.py --ids browser-caches app-caches --yes  # clean
```
On Windows, use `py` instead of `python3`. Run `scan.py --help` and `clean.py --help` to see every option.

## Supported systems

macOS, Windows 10 and 11, and common Linux desktops. Automated tests run on all three for every change.

## Contributing

Every location the skill knows about is one entry in [`skills/disk-detox/scripts/targets.py`](skills/disk-detox/scripts/targets.py): its system, paths, safety level and how to clean it. To add one, add an entry and run:
```
python -m unittest discover -s tests -v
```
The tests run in a throwaway folder and never touch your real files. Issues and pull requests are welcome. Please report security problems privately, as described in [SECURITY.md](SECURITY.md).

## License

[MIT](LICENSE)
