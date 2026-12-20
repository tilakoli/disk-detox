#!/usr/bin/env python3
"""Clean items found by scan.py. Dry run by default; nothing changes without --yes.

Examples:
  python clean.py --ids npm-cache gradle-cache            # show the plan
  python clean.py --ids npm-cache gradle-cache --yes      # do it
  python clean.py --ids old-installers --allow-review --yes
  python clean.py --paths "~/Library/Application Support/OldApp" --yes   # to Trash

Safety rules (enforced here, not just in the skill instructions):
  * only catalog ids or explicit --paths; "never" and "manual" items are refused
  * "review" items need --allow-review
  * nothing outside the home folder (plus %TEMP% on Windows), never a protected
    folder such as Documents, Desktop, .ssh or Keychains, or a parent of one
  * --paths always go to the Trash / Recycle Bin, never permanent
  * targets whose app must be closed are skipped while that app runs
"""

import argparse
import datetime
import json
import os
import shutil
import stat
import subprocess
import sys
import time
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from common import (  # noqa: E402
    current_os, home, targets_for, disk_usage, human, free_space,
    running_processes, is_running, check_removable,
)
from common import apply_overrides, foreign  # noqa: E402
from scan import claimed_paths, removal_items, add_override_args  # noqa: E402


# ---------------------------------------------------------------- removal

def _onerror(func, path, exc_info):
    try:
        os.chmod(path, stat.S_IWRITE | stat.S_IREAD)
        func(path)
    except OSError:
        pass


def delete_path(path):
    if os.path.isdir(path) and not os.path.islink(path):
        if sys.version_info >= (3, 12):
            shutil.rmtree(path, onexc=lambda f, p, e: _onerror(f, p, None))
        else:
            shutil.rmtree(path, onerror=_onerror)
    else:
        try:
            os.remove(path)
        except PermissionError:
            os.chmod(path, stat.S_IWRITE)
            os.remove(path)
    return not os.path.lexists(path)


def _unique(dest_dir, name):
    cand = os.path.join(dest_dir, name)
    i = 1
    stem, ext = os.path.splitext(name)
    while os.path.lexists(cand):
        cand = os.path.join(dest_dir, "%s %d%s" % (stem, i, ext))
        i += 1
    return cand


def _trash_mac(path, use_finder=True):
    # Finder keeps "Put Back" working but is slow and needs Automation
    # permission once, so it is only used for a handful of items.
    if not use_finder:
        trash = os.path.join(str(home()), ".Trash")
        os.makedirs(trash, exist_ok=True)
        shutil.move(path, _unique(trash, os.path.basename(path)))
        return not os.path.lexists(path)
    script = 'tell application "Finder" to delete POSIX file "%s"' % path.replace('"', '\\"')
    try:
        r = subprocess.run(["osascript", "-e", script], capture_output=True, timeout=120)
        if r.returncode == 0 and not os.path.lexists(path):
            return True
    except Exception:
        pass
    trash = os.path.join(str(home()), ".Trash")
    os.makedirs(trash, exist_ok=True)
    shutil.move(path, _unique(trash, os.path.basename(path)))
    return not os.path.lexists(path)


def _trash_linux(path):
    if shutil.which("gio"):
        r = subprocess.run(["gio", "trash", path], capture_output=True, timeout=300)
        if r.returncode == 0 and not os.path.lexists(path):
            return True
    data = os.environ.get("XDG_DATA_HOME") or os.path.join(str(home()), ".local", "share")
    files = os.path.join(data, "Trash", "files")
    info = os.path.join(data, "Trash", "info")
    os.makedirs(files, exist_ok=True)
    os.makedirs(info, exist_ok=True)
    dest = _unique(files, os.path.basename(path))
    with open(os.path.join(info, os.path.basename(dest) + ".trashinfo"), "w") as f:
        f.write("[Trash Info]\nPath=%s\nDeletionDate=%s\n" % (
            urllib.parse.quote(os.path.abspath(path)),
            datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")))
    shutil.move(path, dest)
    return not os.path.lexists(path)


def _trash_windows(path):
    import ctypes
    from ctypes import wintypes

    class SHFILEOPSTRUCTW(ctypes.Structure):
        _fields_ = [("hwnd", wintypes.HWND), ("wFunc", wintypes.UINT),
                    ("pFrom", wintypes.LPCWSTR), ("pTo", wintypes.LPCWSTR),
                    ("fFlags", ctypes.c_ushort), ("fAnyOperationsAborted", wintypes.BOOL),
                    ("hNameMappings", ctypes.c_void_p), ("lpszProgressTitle", wintypes.LPCWSTR)]

    FO_DELETE = 3
    FOF_SILENT, FOF_NOCONFIRMATION, FOF_ALLOWUNDO, FOF_NOERRORUI = 0x4, 0x10, 0x40, 0x400
    op = SHFILEOPSTRUCTW()
    op.wFunc = FO_DELETE
    op.pFrom = os.path.abspath(path) + "\0"
    op.fFlags = FOF_SILENT | FOF_NOCONFIRMATION | FOF_ALLOWUNDO | FOF_NOERRORUI
    rc = ctypes.windll.shell32.SHFileOperationW(ctypes.byref(op))
    return rc == 0 and not os.path.lexists(path)


def trash_path(path, many=False):
    osn = current_os()
    if osn == "darwin":
        finder = not many and not os.environ.get("STORAGE_CLEANUP_NO_FINDER")
        return _trash_mac(path, use_finder=finder)
    if osn == "windows":
        return _trash_windows(path)
    return _trash_linux(path)


def run(cmd, timeout=900):
    exe = shutil.which(cmd[0])
    if not exe:
        return None
    try:
        r = subprocess.run([exe] + cmd[1:], capture_output=True, text=True, timeout=timeout)
        return r.returncode
    except Exception:
        return -1


# ---------------------------------------------------------------- planning

def plan_target(t, claimed, allow_review, procs):
    entry = {"id": t["id"], "name": t["name"], "method": t["method"], "items": [],
             "skipped": [], "status": "planned"}
    if t["safety"] == "never":
        entry["status"] = "refused: reported for information only"
        return entry
    if t["method"] == "manual":
        entry["status"] = "refused: needs you to do it - " + t["note"]
        return entry
    if t["safety"] == "review" and not allow_review:
        entry["status"] = "refused: needs --allow-review (data you may want)"
        return entry
    if t.get("close_app") and t.get("app"):
        running = is_running(t["app"], procs)
        if running:
            entry["status"] = "skipped: quit %s first" % " / ".join(t["app"])
            return entry
        if running is None:
            entry["warning"] = "can't see running apps from here; make sure %s is closed" \
                % " / ".join(t["app"])
    for p in removal_items(t, claimed):
        why = check_removable(p)
        if why:
            entry["skipped"].append({"path": p, "reason": why})
        else:
            entry["items"].append(p)
    if not entry["items"]:
        entry["status"] = "nothing to clean"
    return entry


def plan_path(p):
    p = os.path.abspath(os.path.expanduser(p))
    entry = {"id": "path", "name": p, "method": "trash", "items": [], "skipped": [],
             "status": "planned"}
    why = check_removable(p)
    if why:
        entry["skipped"].append({"path": p, "reason": why})
        entry["status"] = "refused: " + why
    else:
        entry["items"].append(p)
    return entry


def execute(entry, target):
    before = sum(disk_usage(i).bytes for i in entry["items"])
    entry["bytes_before"] = before
    errors = []
    if target and target.get("pre_command") and not foreign():
        run(target["pre_command"], timeout=120)
    used_command = False
    if foreign() and target and target.get("no_fallback"):
        entry.update(status="not done", bytes_freed=0, errors=[{
            "path": "", "error": "needs %s on the machine itself" % target["command"][0]}])
        return entry
    if target and target["method"] == "command" and target.get("command") and not foreign():
        rc = run(target["command"])
        if rc == 0:
            used_command = True
        elif target.get("no_fallback"):
            entry["errors"] = [{"path": "", "error": "%s failed or not installed; nothing removed"
                                % target["command"][0]}]
            entry["bytes_freed"] = 0
            entry["status"] = "not done"
            return entry
        elif rc is None:
            entry["note"] = "%s not found; deleted the folder instead" % target["command"][0]
    remaining = [i for i in entry["items"] if os.path.lexists(i)]
    if not used_command:
        method = entry["method"]
        many = len(remaining) > 20
        for i in remaining:
            try:
                ok = trash_path(i, many) if method == "trash" else delete_path(i)
                if not ok:
                    errors.append({"path": i, "error": "partly removed (files in use?)"})
            except Exception as e:  # keep going; report at the end
                errors.append({"path": i, "error": str(e)})
    after = sum(disk_usage(i).bytes for i in entry["items"] if os.path.lexists(i))
    entry["bytes_freed"] = max(before - after, 0)
    entry["errors"] = errors
    entry["status"] = "done" if not errors else "done with errors"
    if entry["method"] == "trash":
        entry["note"] = (entry.get("note", "") + " Moved to Trash; empty it to free the space.").strip()
    return entry


def main(argv=None):
    ap = argparse.ArgumentParser(description="Clean items found by scan.py (dry run by default).")
    ap.add_argument("--ids", nargs="*", default=[], help="target ids from scan.py")
    ap.add_argument("--paths", nargs="*", default=[], help="leftover folders to move to Trash")
    ap.add_argument("--allow-review", action="store_true", help="allow 'review' targets")
    ap.add_argument("--yes", action="store_true", help="actually do it (otherwise dry run)")
    ap.add_argument("--json", action="store_true", help="print JSON")
    add_override_args(ap)
    args = ap.parse_args(argv)
    apply_overrides(args.os, args.home_dir, args.apps_dir)

    if not args.ids and not args.paths:
        ap.error("give --ids and/or --paths")

    catalog = {t["id"]: t for t in targets_for()}
    claimed = claimed_paths(list(catalog.values()))
    procs = running_processes()
    plan = []
    for i in args.ids:
        t = catalog.get(i)
        if not t:
            plan.append({"id": i, "status": "refused: unknown id for %s" % current_os(),
                         "items": [], "skipped": []})
            continue
        plan.append((plan_target(t, claimed, args.allow_review, procs), t))
    for p in args.paths:
        plan.append((plan_path(p), None))
    plan = [p if isinstance(p, tuple) else (p, None) for p in plan]

    free_before = free_space()["free"]
    results = []
    for entry, t in plan:
        if args.yes and entry["status"] == "planned":
            execute(entry, t)
        elif entry["status"] == "planned":
            entry["status"] = "dry run"
            entry["bytes_before"] = sum(disk_usage(i).bytes for i in entry["items"])
        results.append(entry)
    free_after = free_space()["free"]

    out = {"dry_run": not args.yes, "free_before": free_before, "free_after": free_after,
           "results": results}
    if args.json:
        json.dump(out, sys.stdout, indent=2)
        print()
        return 0
    print("DRY RUN - nothing changed. Add --yes to clean.\n" if not args.yes else "")
    for r in results:
        size = r.get("bytes_freed", r.get("bytes_before"))
        print("%-22s %-10s %s" % (r["id"], human(size) if size is not None else "-", r["status"]))
        for i in r["items"]:
            print("    %s %s" % ("would remove" if not args.yes else r.get("method", ""), i))
        for s in r["skipped"]:
            print("    skipped %s (%s)" % (s["path"], s["reason"]))
        for e in r.get("errors", []):
            print("    error %s: %s" % (e["path"], e["error"]))
        if r.get("warning"):
            print("    warning: " + r["warning"])
        if r.get("note"):
            print("    " + r["note"])
    if args.yes:
        print("\nFree space: %s -> %s" % (human(free_before), human(free_after)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
