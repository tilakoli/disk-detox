# Windows

Use PowerShell. `~` means the home folder, for example `C:\Users\NAME`.

## Measure (read-only)

Free space on the system drive:

```powershell
Get-PSDrive C | Select-Object Used, Free
```

Size of known locations, largest first (missing ones are skipped). This adds up file sizes, so sparse disk images (Docker, WSL) can look bigger than the space they really use:

```powershell
$paths = @(
  '~\AppData\Local\Temp', '~\AppData\Local\CrashDumps',
  '~\AppData\Local\Microsoft\Windows\INetCache', '~\AppData\Local\Microsoft\Windows\WER',
  '~\AppData\Local\Google\Chrome\User Data\Default\Cache',
  '~\AppData\Local\Microsoft\Edge\User Data\Default\Cache',
  '~\AppData\Local\BraveSoftware\Brave-Browser\User Data\Default\Cache',
  '~\AppData\Roaming\Apple Computer\MobileSync\Backup', '~\Apple\MobileSync\Backup',
  '~\AppData\Local\npm-cache', '~\AppData\Local\Yarn\Cache', '~\AppData\Local\pnpm\store',
  '~\.bun\install\cache', '~\.gradle\caches', '~\.gradle\daemon', '~\.m2\repository',
  '~\AppData\Local\pip\Cache', '~\AppData\Local\uv\cache', '~\.cache\huggingface',
  '~\.cache\puppeteer', '~\AppData\Local\ms-playwright', '~\.cargo\registry',
  '~\AppData\Local\go-build', '~\.nuget\packages', '~\AppData\Local\Docker\wsl'
)
$sizes = foreach ($p in $paths) {
  if (Test-Path -LiteralPath $p) {
    $bytes = (Get-ChildItem -LiteralPath $p -Recurse -File -Force -ErrorAction SilentlyContinue |
              Measure-Object Length -Sum).Sum
    [pscustomobject]@{ GB = [math]::Round($bytes / 1GB, 2); Path = (Resolve-Path -LiteralPath $p).Path }
  }
}
$sizes | Sort-Object GB -Descending | Format-Table -AutoSize
Get-ChildItem ~\Downloads -File -Include *.exe, *.msi, *.msix, *.iso -Recurse -Depth 0 |
  Select-Object Name, @{n='MB'; e={[math]::Round($_.Length / 1MB)}}
```

## Locations

| Item | Path | Verdict | How to clean |
|---|---|---|---|
| Temporary files | `~\AppData\Local\Temp\*` | Safe; files in use are skipped | Delete the contents, keep the folder |
| Crash dumps and error reports | `~\AppData\Local\CrashDumps\*`, `~\AppData\Local\Microsoft\Windows\WER\ReportArchive\*`, `...\WER\ReportQueue\*` | Safe | Delete the contents |
| Internet cache | `~\AppData\Local\Microsoft\Windows\INetCache\*` | Safe | Delete the contents |
| Thumbnail cache | `~\AppData\Local\Microsoft\Windows\Explorer\thumbcache_*.db` | Safe; in-use files are skipped | Delete directly |
| Browser web caches | `...\User Data\<profile>\Cache` and `Code Cache` for Chrome, Edge, Brave | Safe; browser closed | Delete directly; never the profile itself |
| Other app caches | `Cache`, `Code Cache`, `GPUCache` folders inside `~\AppData\Roaming\<app>` and `~\AppData\Local\<app>` | Safe; app closed | Delete directly |
| Installers in Downloads | `~\Downloads\*.exe`, `*.msi`, `*.msix`, `*.iso` | Your call | Send each file to the Recycle Bin |
| iPhone / iPad backups | `~\AppData\Roaming\Apple Computer\MobileSync\Backup`, `~\Apple\MobileSync\Backup` | Your call, can't be recreated | Person removes them in iTunes or Apple Devices > Manage Backups |
| npm cache | `~\AppData\Local\npm-cache\_cacache` | Safe | `npm cache clean --force`, or delete if npm is missing |
| npx cache | `~\AppData\Local\npm-cache\_npx` | Safe | Delete directly |
| Yarn / pnpm / Bun | `~\AppData\Local\Yarn\Cache`, `~\AppData\Local\pnpm\store`, `~\.bun\install\cache` | Safe | Yarn and Bun: delete. pnpm: `pnpm store prune` only |
| Gradle / Maven / NuGet | `~\.gradle\caches`, `~\.gradle\daemon`, `~\.m2\repository`, `~\.nuget\packages` | Gradle safe; Maven and NuGet your call | `gradle --stop` first if installed, then delete |
| pip / uv / models | `~\AppData\Local\pip\Cache`, `~\AppData\Local\uv\cache`, `~\.cache\huggingface` | pip and uv safe; models your call | Delete directly |
| Test browsers, Cargo, Go | `~\.cache\puppeteer`, `~\AppData\Local\ms-playwright`, `~\.cargo\registry`, `~\AppData\Local\go-build` | Safe | Delete directly |
| Docker / WSL disks | `~\AppData\Local\Docker\wsl`, `ext4.vhdx` files under `~\AppData\Local\Packages` | Never delete | Person cleans inside Docker or the Linux distro |
| Windows.old, Windows Update, Recycle Bin | system locations | Person decides | Settings > System > Storage > Temporary files |

## Commands

Delete a self-rebuilding cache (one path at a time):
```powershell
Remove-Item -LiteralPath 'C:\Users\NAME\AppData\Local\pip\Cache' -Recurse -Force
```

Send an item to the Recycle Bin:
```powershell
Add-Type -AssemblyName Microsoft.VisualBasic
[Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile('C:\Users\NAME\Downloads\Setup.exe', 'OnlyErrorDialogs', 'SendToRecycleBin')
[Microsoft.VisualBasic.FileIO.FileSystem]::DeleteDirectory('C:\Users\NAME\AppData\Roaming\OldApp', 'OnlyErrorDialogs', 'SendToRecycleBin')
```

Remove the contents of a folder but keep it (list first, then remove what you showed):
```powershell
Get-ChildItem -LiteralPath 'C:\Users\NAME\AppData\Local\Temp' -Force | Select-Object FullName
Get-ChildItem -LiteralPath 'C:\Users\NAME\AppData\Local\Temp' -Force |
  Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
```

## Things only the person can do (some need administrator rights)

- Settings > System > Storage > Cleanup recommendations, and Temporary files (Windows Update, previous Windows installation, Recycle Bin)
- Component store: `DISM /Online /Cleanup-Image /StartComponentCleanup` as administrator
- Hibernation file: `powercfg /hibernate off` as administrator (turns off hibernate and Fast Startup)
- OneDrive: right-click a folder > Free up space. Never delete inside OneDrive to save space.
