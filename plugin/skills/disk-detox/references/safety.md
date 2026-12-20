# Safety rules for removing files

Read this before removing, moving or emptying anything. Follow every rule, every time.

## Before removing

1. **Get an explicit yes for the exact items.** A yes covers only what was named in that question. "Clean it up" with no list shown is not a yes for specific items, so show the list first.
2. **Expand every pattern into the full list** of real paths and show it before acting. Never act on a pattern you haven't expanded and shown.
3. **Check every path against the protected list below.** If a path is protected, or contains a protected folder, don't remove it, whatever the person said. Explain why instead.
4. **Stay inside the home folder.** Never remove anything in the system's own folders (the system, library, program and application folders at the root of the drive). The Windows temporary-files folder is fine, because it lives inside the home folder.
5. **Don't follow links or shortcuts** into another location. Remove a link only if that is what was asked.
6. **Check the app is closed** before clearing its cache. If it's running, ask the person to quit it, or skip that item.

## While removing

- **One item at a time,** with the full path written out and quoted, so a space or an odd character can't widen it.
- **Prefer the Trash or Recycle Bin** for app data, installers, duplicates, leftovers and anything you are unsure about.
- **Delete directly only self-rebuilding caches:** developer tool caches, browser web caches, temporary files, thumbnail caches and logs.
- **For a "contents only" item** (a temporary-files folder, a logs folder, a cache folder that must stay), remove what is inside it, not the folder itself.
- **Never** remove the home folder or the root of a drive, never wipe, format, repartition or reset anything, and never use administrator rights.
- **Stop at the first surprise:** a path that doesn't exist, a much larger size than measured, or a permission error on something that should belong to the person. Report it rather than pushing through.

## Protected: never remove these, or a folder that contains them

In the home folder:
- The home folder itself
- Desktop, Documents, Downloads, Pictures, Movies, Music and Videos (the folders themselves; chosen installer files or duplicate copies inside them are fine)
- Cloud and sync folders, such as iCloud Drive, OneDrive, Dropbox and Google Drive, and the macOS folders that hold them (Library/Mobile Documents and Library/CloudStorage)
- Any folder that holds keys or sign-in details for accounts, cloud services or developer tools. If unsure whether a folder holds such things, treat it as protected.
- Personal data stores: mail, messages, photos, contacts, calendars and system preferences
- The parent folders that hold app data: Library, Library/Application Support, Library/Containers and Library/Group Containers on macOS; AppData and its Local, Roaming and LocalLow folders on Windows; the hidden local, share, config and cache parent folders on Linux. Items inside them can be removed; the folders themselves can't.
- Any photo or media library, wherever it is, for example a Photos, Music, TV, Lightroom or Aperture library
- Browser profiles (bookmarks, history, saved logins). Only the cache folders inside a profile may be cleared.

## After removing

Measure again and report what was freed, what went to the Trash, and anything skipped with the reason.
