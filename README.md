# storage-cleanup

A Claude skill that finds and safely clears wasted disk space on **macOS, Windows and Linux**. It covers developer caches (npm, Gradle, Xcode, pip, Expo, Docker...), app caches, leftovers from uninstalled apps, and the mysterious "Documents" / "Other" / "System Data" storage.

Say *"my disk is full"* or *"clean up my storage"*. Claude scans everything, shows one list of what's safe, asks once, cleans, and tells you how much space you got back.

```
KNOWN CACHES AND DATA
id                           size  safety  method   notes
npm-cache                 12.0 GB  safe    command  Re-downloads packages when a project needs them.
orbstack-data             10.3 GB  review  trash    All containers and images. [app not installed (leftover); Finder may show 246.2 GB (sparse)]
gradle-cache               4.3 GB  safe    delete   Next Android/Java build is slower once.
expo-cache                 3.3 GB  safe    delete   Keeps your Expo login (state.json) and codesigning.

POSSIBLE LEFTOVERS FROM UNINSTALLED APPS (verify before removing)
  634.1 MB  ~/Library/Application Support/TabNine

Safe to clear: 19.6 GB   Needs your decision: 10.3 GB   Possible leftovers: 0.8 GB
```

## Install

### Claude app (claude.ai, desktop)
1. Download `storage-cleanup.skill` from the [latest release](https://github.com/tilakoli/storage-cleanup/releases/latest).
2. Upload it in **Settings > Capabilities > Skills** (your organization may need to allow custom skills).

### Claude Code
```
/plugin marketplace add tilakoli/storage-cleanup
/plugin install storage-cleanup@storage-cleanup
```
Or copy `skills/storage-cleanup` into `~/.claude/skills/`.

### Without Claude
The scripts work on their own (Python 3.8+, no dependencies):
```
python3 skills/storage-cleanup/scripts/scan.py --home
python3 skills/storage-cleanup/scripts/clean.py --ids npm-cache gradle-cache        # dry run
python3 skills/storage-cleanup/scripts/clean.py --ids npm-cache gradle-cache --yes
```
On Windows use `py` instead of `python3`.

## Safety model

The rules live in the code, not just in the prompt:

- `scan.py` is read-only.
- `clean.py` is a dry run unless you pass `--yes`.
- It only touches known cache targets, or folders you pass explicitly, and those always go to the Trash or Recycle Bin.
- It never goes outside your home folder, never into Documents, Desktop, Downloads, `.ssh`, Keychains, cloud drives or similar, and never removes a parent of one.
- Items marked `review` (models, archives, container data) need `--allow-review`. Items marked `never` or `manual` are refused, with instructions instead.
- It skips caches of apps that are still running.
- Sizes are real on-disk usage, so sparse Docker and VM images aren't over-reported.

## What it covers

| | macOS | Windows | Linux |
|---|---|---|---|
| npm / Yarn / pnpm / Bun / npx | ✓ | ✓ | ✓ |
| Expo, Playwright, Puppeteer | ✓ | ✓ | ✓ |
| Gradle, Maven, Android AVDs | ✓ | ✓ | ✓ |
| pip, uv, Hugging Face, Cargo, Go | ✓ | ✓ | ✓ |
| Xcode DerivedData, device support, archives, simulators, CocoaPods | ✓ | | |
| Homebrew | ✓ | | ✓ |
| Docker / OrbStack / WSL disks (reported, guided) | ✓ | ✓ | |
| Browser caches (not profiles) | ✓ | ✓ | ✓ |
| OS temp, logs, crash dumps, thumbnails | ✓ | ✓ | ✓ |
| Leftovers of uninstalled apps | ✓ | ✓ | ✓ |
| Home folder breakdown, large files | ✓ | ✓ | ✓ |

Admin-level cleanups (Time Machine snapshots, Windows Update, apt/dnf caches, journald) are explained in [`references/platforms.md`](skills/storage-cleanup/references/platforms.md), so you run them yourself.

## Development

```
python -m unittest discover -s tests -v   # runs in a throwaway fake home folder
python tools/build_skill.py               # builds dist/storage-cleanup.skill
```

CI runs the tests on Ubuntu, macOS and Windows. Pushing a `v*` tag publishes a release with the `.skill` file attached.

To add a cache location, add an entry to [`scripts/targets.py`](skills/storage-cleanup/scripts/targets.py) with its OS, paths, safety and method, then run the tests. PRs welcome.

## License

MIT
