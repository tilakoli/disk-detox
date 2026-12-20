# macOS

`~` is the home folder, for example /Users/NAME.

## What to measure

The biggest items at the top of the home folder (hidden ones included), plus each location below. Use allocated disk usage, so disk images that report a huge size in Finder show what they really take.

## Locations

| Item | Where | Verdict | How to clean |
|---|---|---|---|
| App caches | Each folder inside `~/Library/Caches` | Safe; quit the app first | Move each folder to the Trash |
| Browser web caches | The Chrome, Brave, Edge and Firefox folders inside `~/Library/Caches` | Safe; browser closed | Delete directly. Logins and history live elsewhere and stay. |
| Logs and crash reports | Contents of `~/Library/Logs` | Safe | Delete the contents, keep the folder |
| Mail attachment copies | Contents of `~/Library/Containers/com.apple.mail/Data/Library/Mail Downloads` | Safe; Mail closed | Move the contents to the Trash. The emails keep the originals. |
| Installers in Downloads | Disk images, installer packages and ISO files in `~/Downloads` | Your call | Move each file to the Trash |
| iPhone and iPad backups | `~/Library/Application Support/MobileSync/Backup` | Your call; can't be recreated | The person removes them in Finder: select the device, then Manage Backups |
| Messages attachments | `~/Library/Messages/Attachments` | Your call | The person trims them in System Settings > General > Storage > Messages |
| Xcode build data | `~/Library/Developer/Xcode/DerivedData` | Safe; Xcode closed | Delete directly |
| Xcode device support | `~/Library/Developer/Xcode/iOS DeviceSupport` | Safe; recreated when a device is plugged in | Delete directly |
| Xcode archives | `~/Library/Developer/Xcode/Archives` | Your call; old app builds | Move to the Trash |
| Simulators | `~/Library/Developer/CoreSimulator/Devices` | Your call | The person removes unused ones in Xcode > Window > Devices and Simulators. Never delete the folder itself. |
| Developer tool caches | Cache folders that package managers and build tools keep in hidden folders in the home folder or in `~/Library/Caches` | Safe | Use the tool's own cache-cleaning feature when it's installed, otherwise delete only the cache folder. Never touch the tool's settings or sign-in files. |
| Downloaded AI models | Model caches in hidden folders in the home folder | Your call; large to download again | Delete directly once the person agrees |
| Container tools | Docker Desktop and similar apps' data in `~/Library/Containers` and `~/Library/Group Containers` | Your call | The person cleans up inside the app. Remove the data folder only if the app is no longer installed, and then to the Trash. |
| Spotlight index | `~/Library/Metadata/CoreSpotlight` | Never | macOS manages it |
| Trash | The Trash | The person decides | The person empties it in Finder |

## How to remove

- **To the Trash:** ask Finder to move the item, so "Put Back" keeps working (macOS may ask once to allow this). If that isn't possible, move it into the Trash folder in the home folder, renaming it if the name is taken.
- **Delete directly:** only for the self-rebuilding caches marked so above, one quoted path at a time.
- **Contents only:** list what is inside, show it, then remove each item.

## Things only the person can do

- Time Machine local snapshots: macOS removes them by itself when space runs low. The person can also remove them with administrator rights.
- Photos: Photos > Settings > iCloud > Optimize Mac Storage. Never touch the library directly.
- System Settings > General > Storage lists recommendations and per-app storage that clear space safely.
