# Duplicates, large files and leftovers

All of these only read. Anything they find is removed only through the steps in `safety.md`, and always to the Trash or Recycle Bin.

These checks look through the person's own folders, so do them only when the person asked for a thorough cleanup or agreed to it. Skip hidden folders, `Library`, `AppData`, `node_modules`, app bundles and photo or media libraries.

## Large files

macOS and Linux, files over 500 MB in the home folder:
```bash
find ~ -xdev \( -path ~/Library -o -path '*/.*' -o -name '*.photoslibrary' -o -name node_modules \) -prune -o -type f -size +500M -print0 2>/dev/null | xargs -0 du -h 2>/dev/null | sort -h | tail -25
```

Windows:
```powershell
Get-ChildItem ~ -Recurse -File -Force -ErrorAction SilentlyContinue |
  Where-Object { $_.Length -gt 500MB -and $_.FullName -notmatch '\\AppData\\|\\\.' } |
  Sort-Object Length -Descending | Select-Object -First 25 FullName, @{n='GB'; e={[math]::Round($_.Length / 1GB, 2)}}
```

Present them as a list for the person to decide. Large files are never "safe to clear" by themselves.

## Duplicate files

Group files by size first, then compare contents only among same-size files. Only identical content counts as a duplicate, not similar names.

macOS (uses `shasum`; on Linux use `sha256sum` in its place), files over 10 MB in the usual personal folders:
```bash
find ~/Desktop ~/Documents ~/Downloads ~/Pictures ~/Movies ~/Music -type f -size +10M \
  -not -path '*.photoslibrary/*' -not -path '*/.*' -print0 2>/dev/null \
  | xargs -0 shasum -a 256 2>/dev/null \
  | awk '{ n[$1]++; g[$1] = g[$1] "\n" $0 } END { for (h in n) if (n[h] > 1) print g[h] }'
```
Each printed group is one set of identical files.

Windows:
```powershell
Get-ChildItem ~\Desktop, ~\Documents, ~\Downloads, ~\Pictures, ~\Videos, ~\Music -Recurse -File -ErrorAction SilentlyContinue |
  Where-Object Length -gt 10MB | Group-Object Length | Where-Object Count -gt 1 |
  ForEach-Object { $_.Group | Get-FileHash -Algorithm SHA256 } |
  Group-Object Hash | Where-Object Count -gt 1 |
  ForEach-Object { $_.Group.Path; '' }
```

For each group, suggest keeping the oldest copy, or the one in the most sensible folder, and let the person choose. Move only the copies they pick to the Trash.

## Leftovers of uninstalled apps

Compare app-data folder names against installed apps. A folder with no matching installed app may be a leftover.

- **macOS:** list `~/Library/Application Support`, `~/Library/Containers` and `~/Library/Group Containers`, and compare with `ls /Applications ~/Applications`. Ignore anything starting with `com.apple` or `group.com.apple`.
- **Windows:** list `~\AppData\Roaming` and `~\AppData\Local`, and compare with Settings > Apps > Installed apps, or `Get-ItemProperty HKLM:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*, HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\* | Select-Object DisplayName`. Ignore `Microsoft`, `Packages`, `Temp` and `Programs`.
- **Linux:** list `~/.config` and `~/.local/share`, and compare with installed packages, `flatpak list` and the apps menu.

Measure each candidate (`du -sh`, or the Windows measuring block) and show only the big ones. Before calling one safe, check:
- Was the folder changed recently? Then the app, or a related one, may still be using it. Ask.
- Does it belong to an app installed under a different name, such as a vendor name or a newer version? Then keep it.
- Does it hold the person's own files (projects, exports, saves)? Then it isn't junk. Ask.

Leftovers always go to the Trash, never straight to deletion.
