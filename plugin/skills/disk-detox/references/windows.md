# Windows

`~` is the home folder, for example C:\Users\NAME.

## What to measure

Free space on the system drive, the biggest folders in the home folder, and each location below. Windows reports file sizes rather than allocated space, so disk images (container and Linux-subsystem disks) can look bigger than the space they really use. Say so when they show up.

## Locations

| Item | Where | Verdict | How to clean |
|---|---|---|---|
| Temporary files | Contents of `~\AppData\Local\Temp` | Safe; files in use are skipped | Delete the contents, keep the folder |
| Crash dumps and error reports | Contents of `~\AppData\Local\CrashDumps` and of the ReportArchive and ReportQueue folders in `~\AppData\Local\Microsoft\Windows\WER` | Safe | Delete the contents |
| Internet cache | Contents of `~\AppData\Local\Microsoft\Windows\INetCache` | Safe | Delete the contents |
| Thumbnail cache | The thumbcache files in `~\AppData\Local\Microsoft\Windows\Explorer` | Safe; files in use are skipped | Delete directly |
| Browser web caches | The Cache and Code Cache folders inside each Chrome, Edge or Brave profile in `~\AppData\Local` | Safe; browser closed | Delete directly. Never remove the profile itself. |
| Other app caches | Cache, Code Cache and GPUCache folders inside app folders in `~\AppData\Roaming` and `~\AppData\Local` | Safe; app closed | Delete directly |
| Installers in Downloads | Setup programs, installer packages and ISO files in `~\Downloads` | Your call | Send each file to the Recycle Bin |
| iPhone and iPad backups | The MobileSync\Backup folder in `~\AppData\Roaming\Apple Computer` or `~\Apple` | Your call; can't be recreated | The person removes them in iTunes or Apple Devices > Manage Backups |
| Developer tool caches | Cache folders that package managers and build tools keep in `~\AppData\Local` or in hidden folders in the home folder | Safe | Use the tool's own cache-cleaning feature when it's installed, otherwise delete only the cache folder. Never touch the tool's settings or sign-in files. |
| Downloaded AI models | Model caches in hidden folders in the home folder | Your call | Delete directly once the person agrees |
| Container and Linux-subsystem disks | Virtual disk files in `~\AppData\Local` | Never delete | The person cleans up inside the app or the Linux distribution |
| Windows.old, Windows Update files, Recycle Bin | System locations | The person decides | Settings > System > Storage > Temporary files |

## How to remove

- **To the Recycle Bin:** use the Recycle Bin, not a permanent delete, for anything that isn't a self-rebuilding cache.
- **Delete directly:** only for the caches marked so above, one quoted path at a time.
- **Contents only:** list what is inside, show it, then remove each item, skipping files in use.

## Things only the person can do (some need administrator rights)

- Settings > System > Storage > Cleanup recommendations, and Temporary files (Windows Update, previous Windows installation, Recycle Bin)
- Removing old Windows component files and turning off hibernation, which both need administrator rights
- OneDrive: right-click a folder and choose Free up space. Never delete inside OneDrive to save space.
