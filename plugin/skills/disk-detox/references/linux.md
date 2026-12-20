# Linux

`~` is the home folder, for example /home/NAME.

## What to measure

Free space on the home folder's drive, the biggest items at the top of the home folder (hidden ones included), and each location below.

## Locations

| Item | Where | Verdict | How to clean |
|---|---|---|---|
| App caches | Each folder inside the hidden cache folder in the home folder (usually `~/.cache`) | Safe; quit the app first | Move to the Trash, or delete if it's a self-rebuilding cache |
| Thumbnails | The thumbnails folder inside the cache folder | Safe | Delete directly |
| Browser web caches | The Chrome, Brave, Firefox and Edge folders inside the cache folder | Safe; browser closed | Delete directly. Profiles live elsewhere and stay. |
| Developer tool caches | Cache folders that package managers and build tools keep in the cache folder or in their own hidden folders in the home folder | Safe | Use the tool's own cache-cleaning feature when it's installed, otherwise delete only the cache folder. Never touch the tool's settings or sign-in files. |
| Downloaded AI models | Model caches inside the cache folder | Your call | Delete directly once the person agrees |
| Installers in Downloads | Package files, AppImages and ISO files in `~/Downloads` | Your call | Move each file to the Trash |
| Sandboxed app data | App folders in `~/.var/app` | Your call; only for apps no longer installed | Move to the Trash |
| Trash | `~/.local/share/Trash` | The person decides | The person empties it in the file manager |

## How to remove

- **To the Trash:** use the desktop's trash, so items can be restored. If no trash is available, ask the person instead of deleting.
- **Delete directly:** only for the self-rebuilding caches marked so above, one quoted path at a time.

## Things only the person can do (need administrator rights)

- Clearing the system package manager's download cache, and removing old kernels and unused packages
- Shrinking system journal logs
- Removing old snap revisions and unused sandboxed runtimes
- Cleaning up container images and volumes
