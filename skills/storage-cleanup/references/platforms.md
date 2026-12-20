# Platform notes

## macOS

**Storage settings categories**
- *Documents*: catch-all for files in the home folder that macOS doesn't classify, including most of `~/Library` (app data and caches) and hidden folders such as `~/.npm` or `~/.cache`.
- *System Data*: Time Machine local snapshots, caches, VM swap, logs. It shrinks by itself over time.
- *Developer*: Xcode, simulators, DerivedData.

**Things the scan won't do, with the commands to give the user**
| Item | Command / step | Notes |
|---|---|---|
| Time Machine local snapshots | `tmutil listlocalsnapshots /`, then `sudo tmutil thinlocalsnapshots / 999999999999 4` | Safe; macOS also purges them when space runs low |
| Docker Desktop | `docker system prune -a` (add `--volumes` only if the user agrees) | Wipes unused images and containers |
| Homebrew old versions | `brew cleanup --prune=all` | Already offered by the `homebrew-cache` target |
| iOS simulators | `xcrun simctl delete unavailable`, or Xcode > Settings > Platforms | Removing runtimes frees GBs |
| Old iOS device backups | Finder > device > Manage Backups | Ask first, they can't be recreated |
| Mail attachments | Delete large emails in Mail; attachment copies are offered by the `mail-downloads` target | Never automate mail itself |
| Messages attachments | System Settings > General > Storage > Messages, or Messages > Settings > Keep Messages | Review large attachments there |
| Photos | Photos > Settings > iCloud > Optimize Mac Storage | Never touch the library directly |

**Gotchas**
- Finder shows logical sizes for sparse disk images. A container or VM image can show hundreds of GB while using a fraction of that. Get Info's "on disk" figure is the real one.
- `~/Library/Application Support` and `~/Library/Containers` can be blocked for sandboxed shells. Use Finder (cmd+shift+G, list view, cmd+J > Calculate all sizes).
- cmd+shift+. shows hidden files in Finder. Turn it off again afterwards.
- Apps rewrite their caches while running, so quit them first.

## Windows

**Storage settings categories**
- *Other*: anything Windows can't classify, often dev caches in `%LOCALAPPDATA%` or big folders outside the libraries.
- *System & reserved*: pagefile, hibernation file, reserved storage, restore points.
- *Temporary files*: %TEMP%, Windows Update, Delivery Optimization, Recycle Bin.

**Admin-only cleanups (the user runs them)**
| Item | Command / step |
|---|---|
| Windows Update and old Windows versions | Settings > System > Storage > Cleanup recommendations, or `cleanmgr /sageset:1` then `cleanmgr /sagerun:1` |
| Component store | `DISM /Online /Cleanup-Image /StartComponentCleanup` (admin) |
| Hibernation file | `powercfg /hibernate off` (admin; disables hibernate and Fast Startup) |
| Restore points | System Properties > System Protection > Configure > Delete |
| WSL / Docker disks | Clean inside the distro, then `wsl --shutdown` and compact: `diskpart` > `select vdisk file=<path>` > `compact vdisk` |

**Gotchas**
- Files in use (TEMP, browser caches) can't be deleted while the app runs. `clean.py` skips them and reports it.
- OneDrive "Files On-Demand" placeholders use almost no space. Never delete inside OneDrive to "free space"; use *Free up space* on the folder instead.
- Use `py` (the Python launcher). `python` may open the Microsoft Store stub.

## Linux

**Admin-only cleanups (the user runs them)**
| Item | Command |
|---|---|
| Package cache | Debian/Ubuntu `sudo apt clean`; Fedora `sudo dnf clean all`; Arch `sudo paccache -rk2` |
| Old kernels / orphans | `sudo apt autoremove --purge` |
| Journal logs | `sudo journalctl --vacuum-size=200M` |
| Snap old revisions | `snap list --all`, then remove `disabled` revisions with `sudo snap remove <name> --revision=<rev>` |
| Flatpak unused runtimes | `flatpak uninstall --unused` |
| Docker | `docker system prune -a` (data lives in `/var/lib/docker`, owned by root) |

**Gotchas**
- `~/.cache` is safe by the XDG spec, but quit apps first.
- Trash lives in `~/.local/share/Trash`. Empty it in the file manager or with `gio trash --empty`.
- `du` and the scan count real blocks, so compressed or deduplicated filesystems (btrfs, zfs) can differ from `df`.
