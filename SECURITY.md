# Security

storage-cleanup removes files, so safety bugs matter. If you find a way to make it remove something it shouldn't (a path outside the home folder, a protected folder, a photo library, an item that wasn't confirmed), please don't open a public issue. Use GitHub's **Report a vulnerability** button on the repository's **Security** tab instead.

Please include your operating system, the command or conversation that triggered it, and the output of `scan.py --json` if you can.

## Design summary

- `scan.py` only reads. `clean.py` is a dry run unless `--yes` is passed.
- `clean.py` only removes catalog targets (`scripts/targets.py`) or paths passed explicitly. Explicit paths always go to the Trash or Recycle Bin.
- Every removal goes through `check_removable()` in `scripts/common.py`: it must be inside the home folder, must not be or contain a protected folder or a media library, and symlinks are resolved first.
- No network access. The only external commands are listed in the README under "Privacy and what it runs".
