---
name: disk-detox
description: Find and safely free up disk space on macOS, Windows or Linux. Covers caches, temporary files, forgotten installers, duplicate and large files, leftovers from uninstalled apps, phone backups, developer caches, and the mysterious "Documents", "Other" or "System Data" storage. Use when someone says their disk or storage is full or low, asks what is taking up space, or asks to clean up their computer, caches or junk files.
license: MIT
---

# Disk Detox

Help anyone, technical or not, get disk space back safely. Work in one pass: **measure everything, show one clear list, get one yes, clean, report.**

This skill has no scripts of its own. You measure and clean with the computer's ordinary commands, following the references below. The safety rules in `references/safety.md` are not optional: read that file before running any command that removes something.

| Reference | Read it when |
|---|---|
| `references/safety.md` | Always, before the first removal |
| `references/macos.md`, `references/windows.md`, `references/linux.md` | For that system's locations, measuring commands and cleanup commands |
| `references/finding-more.md` | For duplicates, large files and leftovers of uninstalled apps |
| `references/manual-steps.md` | When you can only see the screen, or a step needs the person (admin rights, app settings) |

## 1. Work out where you are

- **You have a shell on the person's computer:** use the commands in the system reference.
- **Your shell is a sandbox with the person's folders mounted:** run the same commands against the mounted home folder. You can't see the person's open apps from there, so ask them to quit the apps involved before cleaning.
- **You can only see the screen:** follow `references/manual-steps.md`.

Find out the system first (`uname -s` on macOS and Linux; on Windows, PowerShell is available). Note the free space before you start, so you can report the difference.

## 2. Measure (read-only)

Run the measuring block from the system reference. It only reads, and it prints the size of each known location. Sizes are real disk usage.

Explain these when they come up, in plain words:
- **"Documents", "Other" and "System Data" are catch-all categories** in storage settings. They include hidden app and cache folders, which is why the real Documents folder can look nearly empty.
- **Some disk images report a fake size.** Container and virtual-machine images can show hundreds of GB in a file manager while using far less. Trust the measured figure.
- **Anything moved to the Trash or Recycle Bin frees space only once it's emptied.**

Ask whether the person wants duplicates and large files checked, or include them if they asked for a thorough cleanup. Those checks look through their personal folders.

## 3. Present one list, ask once

Use plain names, not paths alone, and keep it short:
1. **Safe to clear:** things that rebuild themselves (caches, temporary files, logs). Give the total.
2. **Your call:** installers in Downloads, downloaded models, archives, container images. Say what would be lost.
3. **Duplicates and large files:** show where each copy lives, suggest which to keep, and let the person choose.
4. **Possible leftovers:** data of apps that look uninstalled. Check each one before calling it safe.
5. **Only you can do this:** phone backups, message attachments, items needing admin rights. Give the exact steps.

Then ask one question that names the items, e.g. "Clear the safe items (~6 GB) and move the 3 old installers and 2 duplicate videos to the Trash?" Say which items are deleted directly (only caches that rebuild themselves) and which go to the Trash.

## 4. Clean

Follow `references/safety.md` for every removal:
- Show the exact list of paths first.
- Remove only those paths, one quoted path at a time, never a wildcard you haven't expanded and shown.
- Use the system reference's command for each kind of item.
- Prefer moving to the Trash or Recycle Bin. Delete directly only caches that rebuild themselves.

If a removal fails (file in use, permission denied), skip it and report it. Don't retry with stronger commands.

## 5. Report

Measure the free space again, give before and after, and say what went to the Trash and needs emptying. Also say what was skipped and why, and which steps are left for the person, with exact instructions.

## Rules

- Nothing is removed without the person's explicit yes for those items. A yes covers only what was named.
- Never touch personal documents, photos, music, mail, messages, passwords, browser profiles or cloud-synced folders. Duplicates are the one exception, and only the extra copies the person picked.
- Never use `sudo`, administrator rights, or a command that removes anything outside the person's home folder. Hand those steps to the person.
- Don't uninstall apps, empty the Trash or change system settings unless the person asks for exactly that.
- Be honest about locations you couldn't measure.
- Keep replies short and jargon-free: one table plus one question.
