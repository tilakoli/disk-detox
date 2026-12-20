# Disk Detox

**Free up disk space on any computer, safely.** A Claude skill for macOS, Windows and Linux that finds what's filling your drive, explains it in plain words, and clears only what you approve.

Just tell Claude *"my disk is almost full"*, *"what's taking up my storage?"* or *"clean up my computer"*. Claude measures your drive and shows you one simple list: what's safe to remove, what needs your decision, and how much space each item frees. It asks once, cleans, and tells you how much space you got back.

## What it finds

**For everyone**
- **Junk that rebuilds itself:** app caches, browser caches (not your logins or history), temporary files, old logs, crash reports, thumbnail caches
- **Forgotten downloads:** installer files you already used
- **Leftovers from apps you uninstalled:** data folders that stayed behind
- **Duplicate files:** identical copies of the same photo, video or document
- **Large files:** the biggest single files in your home folder, so you can decide
- **Phone backups and message attachments:** where they are and how to trim them
- **The mystery storage:** what is really inside "Documents", "Other" or "System Data" in your storage settings

**For developers too:** package and build caches for npm, Yarn, pnpm, Bun, pip, uv, Cargo, Go, Gradle, Maven, Xcode, CocoaPods and Homebrew, plus test browsers, simulators and container disk images.

## How it keeps your files safe

- **Nothing is removed without your yes**, and Claude shows the exact list of items first.
- **Your own files are off limits:** your Documents, Desktop, Downloads, Pictures, Music and Videos folders, cloud-drive folders, photo libraries, mail, messages, passwords and keychains. Inside your folders it only offers specific items you have seen, such as installer files and duplicate copies.
- **Reversible by default:** app data, installers, duplicates and leftovers go to the Trash or Recycle Bin. Only caches that rebuild themselves are deleted directly.
- **No admin rights:** it never uses `sudo` or administrator access and never touches system folders. Steps that need those are handed to you with exact instructions.
- **Apps stay healthy:** Claude checks an app is closed before clearing its cache.

## Privacy and what it runs

- **This plugin contains only instructions** (Markdown files). It has no scripts, no network access and no data collection. Nothing is uploaded or sent anywhere.
- With your approval, Claude runs your computer's standard commands to measure and clean: `du`, `df`, `find`, `ls` and `pgrep` on macOS and Linux, PowerShell commands such as `Get-ChildItem` and `Remove-Item` on Windows, and each tool's own cleanup command (`npm cache clean`, `brew cleanup`, `pnpm store prune`, `gradle --stop`, `xcrun simctl delete unavailable`) when that tool is installed.
- It moves items to the Trash with Finder (macOS), `gio trash` (Linux) or the Recycle Bin (Windows).
- It reads folder sizes in your home folder and the list of installed apps. It reads file contents only when you ask it to look for duplicates, to compare them.

Full details are in the [privacy policy](https://github.com/tilakoli/disk-detox/blob/main/PRIVACY.md).

## Install

- **Claude app:** install Disk Detox from the Claude directory.
- **Claude Code:** `/plugin install disk-detox --marketplace tilakoli/disk-detox`

## Source and license

Source, issues and a stand-alone scripted version: [github.com/tilakoli/disk-detox](https://github.com/tilakoli/disk-detox). Released under the [MIT License](LICENSE).
