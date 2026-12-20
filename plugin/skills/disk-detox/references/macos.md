# macOS

## Measure (read-only)

Free space, then the home folder's biggest top-level items, including hidden ones:

```bash
df -h ~
du -xsh ~/* ~/.[!.]* 2>/dev/null | sort -h | tail -25
```

Known locations (missing ones are skipped silently):

```bash
du -sh \
  ~/Library/Caches ~/Library/Logs \
  ~/Library/Containers/com.apple.mail/Data/Library/Mail\ Downloads \
  ~/Library/Application\ Support/MobileSync/Backup \
  ~/Library/Messages/Attachments \
  ~/Library/Developer/Xcode/DerivedData ~/Library/Developer/Xcode/Archives \
  ~/Library/Developer/Xcode/iOS\ DeviceSupport ~/Library/Developer/CoreSimulator/Devices \
  ~/.npm/_cacache ~/.npm/_npx ~/Library/Caches/Yarn ~/Library/pnpm/store ~/.bun/install/cache \
  ~/.gradle/caches ~/.gradle/daemon ~/.m2/repository ~/.android/avd \
  ~/Library/Caches/pip ~/.cache/uv ~/.cache/huggingface ~/.cache/puppeteer \
  ~/Library/Caches/ms-playwright ~/.cargo/registry ~/Library/Caches/go-build \
  ~/Library/Caches/CocoaPods ~/Library/Caches/Homebrew \
  ~/Library/Containers/com.docker.docker \
  ~/.Trash 2>/dev/null | sort -h
ls -1 ~/Downloads | grep -iE '\.(dmg|pkg|iso)$'
```

`du` reports real disk usage, so sparse disk images (Docker and other VMs) show their true size here even when Finder shows a much larger one.

## Locations

| Item | Path | Verdict | How to clean |
|---|---|---|---|
| App caches | `~/Library/Caches/*` (each folder inside) | Safe; quit the app first | Move each folder to Trash |
| Browser web caches | `~/Library/Caches/Google/Chrome`, `.../BraveSoftware`, `.../Firefox`, `.../Microsoft Edge` | Safe; browser closed | Delete directly; logins and history live elsewhere |
| Logs and crash reports | `~/Library/Logs/*` | Safe | Delete the contents, keep the folder |
| Mail attachment copies | `~/Library/Containers/com.apple.mail/Data/Library/Mail Downloads/*` | Safe; Mail closed | Move contents to Trash; emails keep the originals |
| Installers in Downloads | `~/Downloads/*.dmg`, `*.pkg`, `*.iso` | Your call | Move each file to Trash |
| iPhone / iPad backups | `~/Library/Application Support/MobileSync/Backup` | Your call, can't be recreated | Person removes them: Finder > device > Manage Backups |
| Messages attachments | `~/Library/Messages/Attachments` | Your call | Person removes them: System Settings > General > Storage > Messages |
| npm cache | `~/.npm/_cacache` | Safe | `npm cache clean --force`, or delete if npm is missing |
| npx cache | `~/.npm/_npx` | Safe | Delete directly |
| Yarn / pnpm / Bun caches | `~/Library/Caches/Yarn`, `~/Library/pnpm/store`, `~/.bun/install/cache` | Safe | Yarn and Bun: delete. pnpm: `pnpm store prune` only |
| Gradle | `~/.gradle/caches`, `~/.gradle/daemon` | Safe; next build slower | `gradle --stop` if installed, then delete |
| Maven | `~/.m2/repository` | Your call; slow to re-download | Delete directly |
| pip / uv | `~/Library/Caches/pip`, `~/.cache/uv` | Safe | Delete directly |
| Downloaded AI models | `~/.cache/huggingface` | Your call; large to re-download | Delete directly |
| Test browsers | `~/.cache/puppeteer`, `~/Library/Caches/ms-playwright` | Safe | Delete directly |
| Cargo / Go | `~/.cargo/registry/cache`, `~/.cargo/registry/src`, `~/Library/Caches/go-build` | Safe | Delete directly |
| Xcode build data | `~/Library/Developer/Xcode/DerivedData` | Safe; Xcode closed | Delete directly |
| Xcode device support | `~/Library/Developer/Xcode/iOS DeviceSupport` | Safe; recreated when a device is plugged in | Delete directly |
| Xcode archives | `~/Library/Developer/Xcode/Archives` | Your call; old builds | Move to Trash |
| Old simulators | `~/Library/Developer/CoreSimulator/Devices` | Your call | `xcrun simctl delete unavailable` only; never delete the folder |
| CocoaPods / Homebrew caches | `~/Library/Caches/CocoaPods`, `~/Library/Caches/Homebrew` | Safe | CocoaPods: delete. Homebrew: `brew cleanup --prune=all` |
| Android emulators | `~/.android/avd` | Your call | Person removes them in Android Studio > Device Manager |
| Docker Desktop disk | `~/Library/Containers/com.docker.docker` | Your call | Person runs `docker system prune -a` or uses Docker Desktop; never delete the folder |
| Spotlight index | `~/Library/Metadata/CoreSpotlight` | Never | macOS manages it |
| Trash | `~/.Trash` | Person decides | Person empties it in Finder |

## Commands

Delete a self-rebuilding cache (one quoted path at a time):
```bash
rm -rf -- "/Users/NAME/Library/Caches/com.example.app"
```

Move an item to the Trash. The Finder way keeps "Put Back" working; macOS may ask once to allow it:
```bash
osascript -e 'tell application "Finder" to delete POSIX file "/Users/NAME/Downloads/Setup.dmg"'
```
If that's refused, move it into the Trash folder instead (rename it if the name is taken):
```bash
mv -- "/Users/NAME/Downloads/Setup.dmg" ~/.Trash/
```

Remove the contents of a folder but keep the folder:
```bash
find "/Users/NAME/Library/Logs" -mindepth 1 -maxdepth 1 -print
```
Show that list, then remove each item it printed with one of the commands above.

## Things only the person can do

- Time Machine local snapshots: `tmutil listlocalsnapshots /`, then `sudo tmutil thinlocalsnapshots / 999999999999 4`. macOS also removes them by itself when space runs low.
- Photos: Photos > Settings > iCloud > Optimize Mac Storage. Never touch the library directly.
- System Settings > General > Storage lists recommendations and per-app storage that clear space safely.
