"""Catalog of known disk-space consumers, per operating system.

Each target is a dict:
  id        unique, stable identifier (used by clean.py --ids)
  os        list of "darwin", "linux", "windows"
  name      human label
  paths     path patterns; tokens like {home} are expanded, globs allowed
  safety    "safe"   - rebuildable cache, fine to remove
            "review" - removable, but the user must decide (data loss possible)
            "never"  - reported for context only; clean.py refuses it
  method    "delete"  - permanent delete (only for rebuildable caches)
            "trash"   - move to Trash / Recycle Bin (reversible)
            "command" - run a tool's own clean command, fall back to delete
            "manual"  - user must act (app UI, admin rights); clean.py refuses
  contents_only  remove the children, keep the folder itself (e.g. TEMP)
  command   argv for method "command" (first item looked up on PATH)
  pre_command    argv run before deleting (e.g. stop a daemon), optional
  app       app names whose running state / install state matters
  close_app True if the app must be closed before cleaning
  no_fallback    for "command": if the tool is missing or fails, do nothing
  generic   True for catch-all buckets; paths claimed by other targets are
            excluded from them
  note      one line shown to the user
"""

MAC, LIN, WIN = "darwin", "linux", "windows"
ALL = [MAC, LIN, WIN]

TARGETS = [
    # ---------------- JavaScript tooling ----------------
    dict(id="npm-cache", os=[MAC, LIN], name="npm package cache",
         paths=["{home}/.npm/_cacache"], safety="safe", method="command",
         command=["npm", "cache", "clean", "--force"],
         note="Re-downloads packages when a project needs them."),
    dict(id="npm-cache", os=[WIN], name="npm package cache",
         paths=["{localappdata}/npm-cache/_cacache"], safety="safe", method="command",
         command=["npm", "cache", "clean", "--force"],
         note="Re-downloads packages when a project needs them."),
    dict(id="npx-cache", os=[MAC, LIN], name="npx cache",
         paths=["{home}/.npm/_npx"], safety="safe", method="delete",
         note="Temporary installs from npx."),
    dict(id="npx-cache", os=[WIN], name="npx cache",
         paths=["{localappdata}/npm-cache/_npx"], safety="safe", method="delete",
         note="Temporary installs from npx."),
    dict(id="yarn-cache", os=[MAC], name="Yarn cache",
         paths=["{home}/Library/Caches/Yarn", "{home}/.yarn/berry/cache"],
         safety="safe", method="delete", note="Rebuilds on next install."),
    dict(id="yarn-cache", os=[LIN], name="Yarn cache",
         paths=["{xdg_cache}/yarn", "{home}/.yarn/berry/cache"],
         safety="safe", method="delete", note="Rebuilds on next install."),
    dict(id="yarn-cache", os=[WIN], name="Yarn cache",
         paths=["{localappdata}/Yarn/Cache", "{home}/.yarn/berry/cache"],
         safety="safe", method="delete", note="Rebuilds on next install."),
    dict(id="pnpm-store", os=[MAC], name="pnpm store",
         paths=["{home}/Library/pnpm/store"], safety="safe", method="command",
         command=["pnpm", "store", "prune"], no_fallback=True,
         note="Prunes packages no project uses."),
    dict(id="pnpm-store", os=[LIN], name="pnpm store",
         paths=["{xdg_data}/pnpm/store"], safety="safe", method="command",
         command=["pnpm", "store", "prune"], no_fallback=True,
         note="Prunes packages no project uses."),
    dict(id="pnpm-store", os=[WIN], name="pnpm store",
         paths=["{localappdata}/pnpm/store"], safety="safe", method="command",
         command=["pnpm", "store", "prune"], no_fallback=True,
         note="Prunes packages no project uses."),
    dict(id="bun-cache", os=ALL, name="Bun install cache",
         paths=["{home}/.bun/install/cache"], safety="safe", method="delete",
         note="Rebuilds on next install."),
    dict(id="expo-cache", os=ALL, name="Expo caches",
         paths=["{home}/.expo/expo-go", "{home}/.expo/ios-simulator-app-cache",
                "{home}/.expo/*-cache", "{home}/.expo/cache"],
         safety="safe", method="delete",
         note="Keeps your Expo login (state.json) and codesigning."),
    dict(id="puppeteer-browsers", os=ALL, name="Puppeteer browser downloads",
         paths=["{home}/.cache/puppeteer"], safety="safe", method="delete",
         note="Re-downloaded by projects that need them."),
    dict(id="playwright-browsers", os=[MAC], name="Playwright browsers",
         paths=["{home}/Library/Caches/ms-playwright"], safety="safe", method="delete",
         note="Re-download with `npx playwright install`."),
    dict(id="playwright-browsers", os=[LIN], name="Playwright browsers",
         paths=["{xdg_cache}/ms-playwright"], safety="safe", method="delete",
         note="Re-download with `npx playwright install`."),
    dict(id="playwright-browsers", os=[WIN], name="Playwright browsers",
         paths=["{localappdata}/ms-playwright"], safety="safe", method="delete",
         note="Re-download with `npx playwright install`."),
    dict(id="node-versions", os=[MAC, LIN], name="Installed Node versions (nvm)",
         paths=["{home}/.nvm/versions/node"], safety="review", method="manual",
         note="Remove versions you don't use with `nvm uninstall <version>`."),

    # ---------------- JVM / Android ----------------
    dict(id="gradle-cache", os=ALL, name="Gradle caches and daemons",
         paths=["{home}/.gradle/caches", "{home}/.gradle/daemon"],
         safety="safe", method="delete", pre_command=["gradle", "--stop"],
         note="Next Android/Java build is slower once."),
    dict(id="maven-repo", os=ALL, name="Maven local repository",
         paths=["{home}/.m2/repository"], safety="review", method="delete",
         note="Re-downloads dependencies; slow offline."),
    dict(id="android-avd", os=ALL, name="Android emulators (AVDs)",
         paths=["{home}/.android/avd"], safety="review", method="manual",
         note="Delete unused emulators in Android Studio > Device Manager."),

    # ---------------- Python / Rust / Go ----------------
    dict(id="pip-cache", os=[MAC], name="pip cache",
         paths=["{home}/Library/Caches/pip"], safety="safe", method="delete",
         note="Re-downloads wheels when needed."),
    dict(id="pip-cache", os=[LIN], name="pip cache",
         paths=["{xdg_cache}/pip"], safety="safe", method="delete",
         note="Re-downloads wheels when needed."),
    dict(id="pip-cache", os=[WIN], name="pip cache",
         paths=["{localappdata}/pip/Cache"], safety="safe", method="delete",
         note="Re-downloads wheels when needed."),
    dict(id="uv-cache", os=[MAC, LIN], name="uv cache",
         paths=["{xdg_cache}/uv", "{home}/Library/Caches/uv"], safety="safe",
         method="delete", note="Re-downloads packages when needed."),
    dict(id="uv-cache", os=[WIN], name="uv cache",
         paths=["{localappdata}/uv/cache"], safety="safe", method="delete",
         note="Re-downloads packages when needed."),
    dict(id="huggingface", os=ALL, name="Hugging Face models and datasets",
         paths=["{home}/.cache/huggingface"], safety="review", method="delete",
         note="Downloaded models; large to re-download."),
    dict(id="cargo-registry", os=ALL, name="Cargo registry cache",
         paths=["{home}/.cargo/registry/cache", "{home}/.cargo/registry/src"],
         safety="safe", method="delete", note="Re-downloads crates when needed."),
    dict(id="go-build-cache", os=[MAC], name="Go build cache",
         paths=["{home}/Library/Caches/go-build"], safety="safe", method="delete",
         note="Rebuilds automatically."),
    dict(id="go-build-cache", os=[LIN], name="Go build cache",
         paths=["{xdg_cache}/go-build"], safety="safe", method="delete",
         note="Rebuilds automatically."),
    dict(id="go-build-cache", os=[WIN], name="Go build cache",
         paths=["{localappdata}/go-build"], safety="safe", method="delete",
         note="Rebuilds automatically."),

    # ---------------- Apple developer tools ----------------
    dict(id="xcode-deriveddata", os=[MAC], name="Xcode DerivedData",
         paths=["{home}/Library/Developer/Xcode/DerivedData"], safety="safe",
         method="delete", app=["Xcode"], close_app=True,
         note="Build products; Xcode rebuilds them."),
    dict(id="xcode-device-support", os=[MAC], name="Xcode device support files",
         paths=["{home}/Library/Developer/Xcode/iOS DeviceSupport",
                "{home}/Library/Developer/Xcode/watchOS DeviceSupport"],
         safety="safe", method="delete",
         note="Re-created when you plug in a device."),
    dict(id="xcode-archives", os=[MAC], name="Xcode archives",
         paths=["{home}/Library/Developer/Xcode/Archives"], safety="review",
         method="trash", note="Old app builds; needed to symbolicate old crashes."),
    dict(id="simulator-devices", os=[MAC], name="Unavailable iOS simulators",
         paths=["{home}/Library/Developer/CoreSimulator/Devices"], safety="review",
         method="command", command=["xcrun", "simctl", "delete", "unavailable"],
         no_fallback=True,
         note="Only removes simulators for runtimes no longer installed."),
    dict(id="cocoapods-cache", os=[MAC], name="CocoaPods cache",
         paths=["{home}/Library/Caches/CocoaPods"], safety="safe", method="delete",
         note="Re-downloads pods when needed."),
    dict(id="homebrew-cache", os=[MAC, LIN], name="Homebrew downloads",
         paths=["{home}/Library/Caches/Homebrew", "{xdg_cache}/Homebrew"],
         safety="safe", method="command", command=["brew", "cleanup", "--prune=all"],
         note="Old bottles and downloads."),

    # ---------------- Containers / VMs ----------------
    dict(id="orbstack-data", os=[MAC], name="OrbStack data (containers, images)",
         paths=["{home}/Library/Group Containers/*.dev.orbstack", "{home}/.orbstack"],
         safety="review", method="trash", app=["OrbStack"], close_app=True,
         note="All containers and images. Finder may show a much larger, fake size."),
    dict(id="docker-desktop-data", os=[MAC], name="Docker Desktop disk image",
         paths=["{home}/Library/Containers/com.docker.docker"], safety="review",
         method="manual", app=["Docker"],
         note="Use `docker system prune -a` or Docker Desktop > Troubleshoot."),
    dict(id="docker-desktop-data", os=[WIN], name="Docker Desktop disk image",
         paths=["{localappdata}/Docker/wsl"], safety="review", method="manual",
         app=["Docker Desktop"],
         note="Use `docker system prune -a`, then compact the WSL disk."),
    dict(id="wsl-distros", os=[WIN], name="WSL Linux distro disks",
         paths=["{localappdata}/Packages/*/LocalState/ext4.vhdx"], safety="never",
         method="manual", note="Your Linux installs. Clean inside the distro instead."),
    dict(id="claude-vm", os=[MAC], name="Claude desktop agent VM",
         paths=["{home}/Library/Application Support/Claude/vm_bundles"],
         safety="review", method="manual", app=["Claude"], close_app=True,
         note="Quit Claude, then delete; re-downloads when agent features are used."),
    dict(id="claude-vm", os=[WIN], name="Claude desktop agent VM",
         paths=["{appdata}/Claude/vm_bundles"],
         safety="review", method="manual", app=["Claude"], close_app=True,
         note="Quit Claude, then delete; re-downloads when agent features are used."),

    # ---------------- Browsers ----------------
    dict(id="browser-caches", os=[MAC], name="Browser caches",
         paths=["{home}/Library/Caches/Google/Chrome", "{home}/Library/Caches/BraveSoftware",
                "{home}/Library/Caches/Microsoft Edge", "{home}/Library/Caches/Firefox"],
         safety="safe", method="delete", app=["Google Chrome", "Brave Browser",
                                               "Microsoft Edge", "Firefox"],
         close_app=True, note="Web cache only; logins and history stay."),
    dict(id="browser-caches", os=[LIN], name="Browser caches",
         paths=["{xdg_cache}/google-chrome", "{xdg_cache}/BraveSoftware",
                "{xdg_cache}/microsoft-edge", "{xdg_cache}/mozilla"],
         safety="safe", method="delete", app=["chrome", "brave", "msedge", "firefox"],
         close_app=True, note="Web cache only; logins and history stay."),
    dict(id="browser-caches", os=[WIN], name="Browser caches",
         paths=["{localappdata}/Google/Chrome/User Data/*/Cache",
                "{localappdata}/Google/Chrome/User Data/*/Code Cache",
                "{localappdata}/Microsoft/Edge/User Data/*/Cache",
                "{localappdata}/Microsoft/Edge/User Data/*/Code Cache",
                "{localappdata}/BraveSoftware/Brave-Browser/User Data/*/Cache"],
         safety="safe", method="delete", app=["chrome", "msedge", "brave"],
         close_app=True, note="Web cache only; logins and history stay."),

    # ---------------- OS-level ----------------
    dict(id="windows-temp", os=[WIN], name="Temporary files (%TEMP%)",
         paths=["{temp}"], safety="safe", method="delete", contents_only=True,
         note="Files in use are skipped."),
    dict(id="windows-crashdumps", os=[WIN], name="Crash dumps",
         paths=["{localappdata}/CrashDumps"], safety="safe", method="delete",
         contents_only=True, note="Old app crash reports."),
    dict(id="windows-inetcache", os=[WIN], name="Windows internet cache",
         paths=["{localappdata}/Microsoft/Windows/INetCache"], safety="safe",
         method="delete", contents_only=True, note="Legacy web cache."),
    dict(id="windows-update-cache", os=[WIN], name="Windows Update downloads",
         paths=["C:/Windows/SoftwareDistribution/Download"], safety="safe",
         method="manual",
         note="Needs admin: run Disk Cleanup > Clean up system files."),
    dict(id="linux-thumbnails", os=[LIN], name="Thumbnail cache",
         paths=["{xdg_cache}/thumbnails"], safety="safe", method="delete",
         note="Regenerated when you browse folders."),
    dict(id="linux-journal", os=[LIN], name="systemd journal logs",
         paths=["/var/log/journal"], safety="safe", method="manual",
         note="Needs root: `sudo journalctl --vacuum-size=200M`."),
    dict(id="mac-logs", os=[MAC], name="User logs",
         paths=["{home}/Library/Logs"], safety="safe", method="delete",
         contents_only=True, note="App log files."),
    dict(id="spotlight-index", os=[MAC], name="Spotlight index",
         paths=["{home}/Library/Metadata/CoreSpotlight"], safety="never",
         method="manual", note="System index; macOS manages it."),
    dict(id="trash", os=[MAC], name="Trash",
         paths=["{home}/.Trash"], safety="review", method="manual",
         note="Empty it in Finder to actually free this space."),
    dict(id="trash", os=[LIN], name="Trash",
         paths=["{xdg_data}/Trash"], safety="review", method="manual",
         note="Empty it in your file manager to free this space."),

    # ---------------- Generic buckets (keep last) ----------------
    dict(id="app-caches", os=[MAC], name="Other app caches",
         paths=["{home}/Library/Caches"], safety="safe", method="trash",
         contents_only=True, generic=True,
         note="Per-app caches; apps rebuild them. Quit apps first."),
    dict(id="app-caches", os=[LIN], name="Other app caches",
         paths=["{xdg_cache}"], safety="safe", method="trash",
         contents_only=True, generic=True,
         note="Per-app caches; apps rebuild them. Quit apps first."),
    dict(id="app-caches", os=[WIN], name="Other app caches",
         paths=["{localappdata}/*/Cache", "{localappdata}/*/*/Cache",
                "{appdata}/*/Cache", "{appdata}/*/Code Cache", "{appdata}/*/GPUCache"],
         safety="safe", method="delete", generic=True,
         note="Per-app caches; apps rebuild them. Quit apps first."),
]

# Never touched by clean.py, whatever is asked. Relative to home unless absolute.
PROTECTED = [
    "", "Desktop", "Documents", "Downloads", "Pictures", "Movies", "Music", "Videos",
    ".ssh", ".gnupg", ".aws", ".kube", ".config/gcloud", ".docker/config.json",
    "Library", "Library/Keychains", "Library/Mobile Documents", "Library/CloudStorage",
    "Library/Application Support", "Library/Containers", "Library/Group Containers",
    "Library/Preferences", "Library/Mail", "Library/Messages", "Library/Photos",
    "AppData", "AppData/Local", "AppData/Roaming", "AppData/LocalLow",
    ".local", ".local/share", ".config", ".cache",
    "OneDrive", "iCloud Drive", "Dropbox", "Google Drive",
]

# Folders scanned for leftovers of uninstalled apps. Cache folders are left out:
# the "app-caches" target already covers them.
LEFTOVER_ROOTS = {
    MAC: ["{home}/Library/Application Support",
          "{home}/Library/Group Containers", "{home}/Library/Containers"],
    LIN: ["{xdg_config}", "{xdg_data}"],
    WIN: ["{appdata}", "{localappdata}"],
}
