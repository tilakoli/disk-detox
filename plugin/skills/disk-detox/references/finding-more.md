# Duplicates, large files and leftovers

These checks only read. Anything they find is removed only by following `safety.md`, and always to the Trash or Recycle Bin.

They look through the person's own folders, so run them only when the person asked for a thorough cleanup or agreed to it. Skip hidden folders, the Library and AppData folders, project dependency folders, app bundles and photo or media libraries.

## Large files

List the biggest single files (for example, over 500 MB) in the home folder, with their size and location, largest first, up to about 25. Large files are never "safe to clear" on their own: present them for the person to decide.

## Duplicate files

Only identical content counts as a duplicate, not similar names.
1. Look in the personal folders (Desktop, Documents, Downloads, Pictures, Movies or Videos, Music) for files over about 10 MB.
2. Group them by exact size. Only files that share a size can be duplicates.
3. Within each group, compare a cryptographic checksum (such as SHA-256) of each file's contents.
4. Files with the same checksum are duplicates.

For each set, suggest keeping the oldest copy, or the one in the most sensible folder, and let the person choose. Move only the copies they pick to the Trash.

## Leftovers of uninstalled apps

Compare app-data folder names with the apps that are installed. A folder with no matching installed app may be a leftover.
- **macOS:** look in Library/Application Support, Library/Containers and Library/Group Containers, and compare with the Applications folders. Ignore Apple's own folders.
- **Windows:** look in AppData\Roaming and AppData\Local, and compare with Settings > Apps > Installed apps. Ignore Microsoft's own folders, Packages, Temp and Programs.
- **Linux:** look in the hidden config and local share folders, and compare with installed packages, sandboxed apps and the apps menu.

Measure each candidate and show only the big ones. Before calling one safe, check:
- Was it changed recently? Then the app, or a related one, may still be using it. Ask.
- Does it belong to an app installed under a different name, such as a vendor name or a newer version? Then keep it.
- Does it hold the person's own files (projects, exports, saved games)? Then it isn't junk. Ask.

Leftovers always go to the Trash, never straight to deletion.
