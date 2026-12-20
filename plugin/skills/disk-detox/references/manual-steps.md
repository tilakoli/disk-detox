# Manual steps

Use these when you can only see and click the screen, or when a step has to be done by the person.

## Without direct access to the computer

Same flow as always: look at everything, present one list, get one yes, then move items to the Trash. Never empty the Trash for the user unless asked.

### macOS (Finder)
1. Open Finder and press **cmd+shift+G**. Go to `~/Library/Caches`, `~/Library/Application Support`, `~/Library/Group Containers`, `~/Library/Developer`, and the home folder itself.
2. Use list view (**cmd+2**). Press **cmd+J**, tick **Calculate all sizes**, and sort by Size.
3. Press **cmd+shift+.** to show hidden folders. Turn it off again when done.
4. For anything that looks huge, especially disk images, select it and press **cmd+I**. Trust the "on disk" figure, not the logical size.
5. Also check System Settings > General > Storage: its recommendations and per-app lists (Messages, Photos, iOS Files) clear space safely.
6. To check for leftovers, compare folder names against `/Applications`.
7. Remove with **cmd+delete** (moves to Trash). Quit the related app first.

### Windows (File Explorer)
1. Open File Explorer and go to your user folder (`C:\Users\NAME`). Check `AppData\Local`, `AppData\Roaming` and `AppData\Local\Temp`.
2. Turn on View > Show > **Hidden items**. Folder sizes appear in Properties (**Alt+Enter**), or under Settings > System > Storage > Show more categories.
3. Settings > System > Storage > **Temporary files** clears temporary files, Windows Update files and the Recycle Bin safely.
4. To check for leftovers, compare folder names against Settings > Apps > Installed apps.
5. Remove with **Delete** (goes to the Recycle Bin).

### Linux (Files / Nautilus / Dolphin)
1. Press **Ctrl+H** to show hidden folders. Check the hidden cache, local share and config folders in the home folder.
2. GNOME **Disk Usage Analyzer** or KDE **Filelight** give a visual breakdown.
3. Remove with **Delete** (goes to Trash).

## Steps that need the person

Give these as exact instructions. Don't run them yourself.

| Item | Where |
|---|---|
| iPhone / iPad backups | macOS: Finder > your device > Manage Backups. Windows: iTunes or Apple Devices > Manage Backups |
| Messages attachments (macOS) | System Settings > General > Storage > Messages, or Messages > Settings > Keep Messages |
| Photos (macOS) | Photos > Settings > iCloud > Optimize Mac Storage |
| Emptying the Trash or Recycle Bin | Finder > Empty Trash; right-click the Recycle Bin > Empty |
| Windows Update, previous Windows installation | Settings > System > Storage > Temporary files |
| Android emulators | Android Studio > Device Manager |
| Container images and volumes | Inside the container app, such as Docker Desktop |
| Anything that needs administrator rights | See the "Things only the person can do" section of that system's reference |
