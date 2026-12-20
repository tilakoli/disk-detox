# Safety rules for removing files

Read this before any command that removes, moves or empties anything. These rules replace the guard code that a scripted cleaner would have. Follow every one of them, every time.

## Before removing

1. **Get an explicit yes for the exact items.** A yes covers only what was named in that question. "Clean it up" with no list shown is not a yes for specific items: show the list first.
2. **Expand every path into the full list** and show it to the person before acting. Never act on a wildcard, a variable or a glob that you haven't expanded and shown.
3. **Check every path against the protected list below.** If a path is protected, or contains a protected folder, don't remove it, whatever the person said. Explain why instead.
4. **Stay inside the home folder.** The only exception is the Windows temporary-files folder, which already lives inside the home folder on current Windows versions. Never remove anything under `/System`, `/Library`, `/usr`, `/etc`, `/var`, `/opt`, `C:\Windows` or `C:\Program Files`.
5. **Resolve links first.** If a path is a symbolic link or shortcut, don't follow it into another location. Remove the link only if that is what was asked.
6. **Check the app is closed** before clearing its cache: macOS and Linux `pgrep -il "<app name>"`, Windows `Get-Process -Name "<app name>" -ErrorAction SilentlyContinue`. If it's running, ask the person to quit it, or skip that item.

## While removing

- **Quote every path** and handle one item per command, so a space or an odd character can't widen it.
- **Prefer the Trash or Recycle Bin.** Use the system reference's "move to Trash" command for app data, installers, duplicates, leftovers and anything you are unsure about.
- **Delete directly only self-rebuilding caches:** package-manager caches, browser web caches, temporary files, thumbnail caches, logs.
- **For a "contents only" item** (a temporary-files folder, a logs folder, a cache folder that must stay), remove the items inside it, not the folder itself.
- **Never use** `sudo`, `rm -rf /`, `rm -rf ~`, `rm -rf *`, `del /s` on a drive root, `Remove-Item -Recurse` on a home folder, `diskutil`, `format`, or any command that wipes, repartitions or resets.
- **Stop at the first surprise:** a path that doesn't exist, a much larger size than measured, or a permission error on something that should be yours. Report it rather than pushing through.

## Protected: never remove these, or a folder that contains them

Relative to the home folder (`~`):
- The home folder itself
- `Desktop`, `Documents`, `Downloads`, `Pictures`, `Movies`, `Music`, `Videos` (the folders themselves; individual installer files or chosen duplicate copies inside them are fine)
- Cloud and sync folders: `Library/Mobile Documents`, `Library/CloudStorage`, `iCloud Drive`, `OneDrive`, `Dropbox`, `Google Drive`
- Credentials and keys: `.ssh`, `.gnupg`, `.aws`, `.kube`, `.config/gcloud`, `.docker/config.json`, `Library/Keychains`
- Personal data stores: `Library/Mail`, `Library/Messages`, `Library/Photos`, `Library/Preferences`
- The parent folders that hold everything else: `Library`, `Library/Application Support`, `Library/Containers`, `Library/Group Containers`, `AppData`, `AppData/Local`, `AppData/Roaming`, `AppData/LocalLow`, `.local`, `.local/share`, `.config`, `.cache` (items inside them can be removed; the folders themselves can't)
- Any photo or media library, wherever it is: names ending in `.photoslibrary`, `.musiclibrary`, `.tvlibrary`, `.lrlibrary`, `.lrcat`, `.aplibrary`, or `iPhoto Library`
- Browser profile folders (bookmarks, passwords, history): only the cache folders inside a profile may be cleared

## After removing

Measure again and report what was freed, what went to the Trash, and anything skipped with the reason.
