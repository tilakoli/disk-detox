# Linux

## Measure (read-only)

```bash
df -h ~
du -xsh ~/* ~/.[!.]* 2>/dev/null | sort -h | tail -25
du -sh \
  ~/.cache/* ~/.local/share/Trash \
  ~/.npm/_cacache ~/.npm/_npx ~/.local/share/pnpm/store ~/.bun/install/cache \
  ~/.gradle/caches ~/.gradle/daemon ~/.m2/repository ~/.android/avd \
  ~/.cargo/registry ~/.var/app 2>/dev/null | sort -h
ls -1 ~/Downloads | grep -iE '\.(deb|rpm|appimage|iso)$'
```

## Locations

| Item | Path | Verdict | How to clean |
|---|---|---|---|
| App caches | each folder inside `~/.cache` | Safe; quit the app first | Move to Trash, or delete for package caches |
| Thumbnails | `~/.cache/thumbnails` | Safe | Delete directly |
| Browser web caches | `~/.cache/google-chrome`, `~/.cache/BraveSoftware`, `~/.cache/mozilla`, `~/.cache/microsoft-edge` | Safe; browser closed | Delete directly; profiles live in `~/.config` and stay |
| Package caches | `~/.cache/pip`, `~/.cache/uv`, `~/.cache/yarn`, `~/.cache/go-build`, `~/.cache/ms-playwright`, `~/.cache/puppeteer` | Safe | Delete directly |
| Downloaded AI models | `~/.cache/huggingface` | Your call | Delete directly |
| npm / pnpm / Bun | `~/.npm/_cacache`, `~/.npm/_npx`, `~/.local/share/pnpm/store`, `~/.bun/install/cache` | Safe | npm: `npm cache clean --force`. pnpm: `pnpm store prune` only. Others: delete |
| Gradle / Maven / Cargo | `~/.gradle/caches`, `~/.gradle/daemon`, `~/.m2/repository`, `~/.cargo/registry/cache` | Gradle and Cargo safe; Maven your call | `gradle --stop` first if installed, then delete |
| Installers in Downloads | `~/Downloads/*.deb`, `*.rpm`, `*.AppImage`, `*.iso` | Your call | Move each file to Trash |
| Flatpak app data | `~/.var/app/<app>` | Your call, only for uninstalled apps (`flatpak list`) | Move to Trash |
| Trash | `~/.local/share/Trash` | Person decides | Person empties it, or `gio trash --empty` when asked |

## Commands

Delete a self-rebuilding cache:
```bash
rm -rf -- "/home/NAME/.cache/pip"
```

Move an item to the Trash:
```bash
gio trash -- "/home/NAME/Downloads/app.deb"
```
If `gio` isn't installed, use the desktop's file manager, or `trash-put` from the trash-cli package if the person has it.

## Things only the person can do (need root)

| Item | Command |
|---|---|
| Package manager cache | Debian/Ubuntu `sudo apt clean`; Fedora `sudo dnf clean all`; Arch `sudo paccache -rk2` |
| Old kernels and orphans | `sudo apt autoremove --purge` |
| Journal logs | `sudo journalctl --vacuum-size=200M` |
| Snap old revisions | `snap list --all`, then `sudo snap remove NAME --revision=REV` for disabled ones |
| Flatpak unused runtimes | `flatpak uninstall --unused` |
| Docker | `docker system prune -a` |
