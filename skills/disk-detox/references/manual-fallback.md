# Manual fallback (no shell, screen control only)

Same flow as the scripts: look at everything, present one list, get one yes, then move items to the Trash. Never empty the Trash for the user unless asked.

## macOS (Finder)
1. Open Finder and press **cmd+shift+G**. Go to `~/Library/Caches`, `~/Library/Application Support`, `~/Library/Group Containers`, `~/Library/Developer`, and the home folder itself.
2. Use list view (**cmd+2**). Press **cmd+J**, tick **Calculate all sizes**, and sort by Size.
3. Press **cmd+shift+.** to show hidden folders (such as `.cache`). Turn it off again when done.
4. For anything that looks huge, especially disk images, select it and press **cmd+I**. Trust the "on disk" figure, not the logical size.
5. Also check System Settings > General > Storage: its recommendations and per-app lists (Messages, Photos, iOS Files) clear space safely.
6. To check for leftovers, compare folder names against `/Applications`.
7. Remove with **cmd+delete** (moves to Trash). Quit the related app first.

## Windows (File Explorer)
1. Press **Win+R**, type `%LOCALAPPDATA%` and press Enter. Then try `%APPDATA%`, `%TEMP%` and `%USERPROFILE%`.
2. Turn on View > Show > **Hidden items**. Folder sizes appear in Properties (**Alt+Enter**), or under Settings > System > Storage > Show more categories.
3. Settings > System > Storage > **Temporary files** clears TEMP, Windows Update and Recycle Bin safely.
4. To check for leftovers, compare folder names against Settings > Apps > Installed apps.
5. Remove with **Delete** (goes to the Recycle Bin).

## Linux (Files / Nautilus / Dolphin)
1. Press **Ctrl+H** to show hidden folders. Check `~/.cache`, `~/.local/share`, `~/.config` and dev folders.
2. GNOME **Disk Usage Analyzer** (`baobab`) or KDE **Filelight** give a visual breakdown.
3. Remove with **Delete** (goes to Trash).
