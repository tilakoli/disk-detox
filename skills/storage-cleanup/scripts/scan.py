#!/usr/bin/env python3
"""Scan for reclaimable disk space. Read-only: this script never deletes.

Examples:
  python scan.py                      # catalog of caches + leftovers
  python scan.py --home               # also break down the home folder
  python scan.py --large-files 1000   # also list files over 1 GB
  python scan.py --duplicates 10      # also find identical files over 10 MB
  python scan.py --json > scan.json   # machine-readable output
"""

import argparse
import json
import os
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from common import (  # noqa: E402
    current_os, home, expand, targets_for, disk_usage, human, free_space,
    installed_apps, is_installed, running_processes, is_running, _norm, iter_dir, allocated,
)
from common import apply_overrides, foreign  # noqa: E402
from targets import LEFTOVER_ROOTS  # noqa: E402


def add_override_args(ap):
    g = ap.add_argument_group("scanning a mounted home folder from another OS")
    g.add_argument("--os", choices=["darwin", "linux", "windows"],
                   help="use this OS's catalog instead of the one running the script")
    g.add_argument("--home-dir", help="treat this folder as the home folder")
    g.add_argument("--apps-dir", action="append",
                   help="installed-apps folder to check (repeatable), e.g. a mounted /Applications")

SYSTEM_PREFIXES = ("com.apple", "group.com.apple", "apple", "microsoft", "windows")
SYSTEM_NAMES = {_norm(n) for n in """
AddressBook Animoji CallHistoryDB CallHistoryTransactions CloudDocs CrashReporter
DifferentialPrivacy Dock FileProvider Knowledge iCloud Mobile Sync MobileSync
networkserviceproxy ContextStoreAgent Caches SyncServices default.store
icdd identityservicesd FaceTime Keychains com.crashlytics Spotlight Siri
Packages Temp Programs Comms ConnectedDevicesPlatform D3DSCache PeerDistRepub
Publishers VirtualStore CrashDumps PackageCache Package Cache History
autostart dconf gtk-2.0 gtk-3.0 gtk-4.0 pulse systemd ibus fontconfig menus enchant
Trash applications icons fonts keyrings gvfs-metadata nautilus gnome-shell
evolution tracker tracker3 flatpak pki mime sounds themes nano recently-used.xbel
user-dirs.dirs mimeapps.list kdeglobals plasma-org.kde.plasma.desktop-appletsrc
""".split()}


def claimed_paths(targets):
    """Paths owned by specific (non-generic) targets."""
    out = []
    for t in targets:
        if t.get("generic"):
            continue
        for pat in t["paths"]:
            out.extend(expand(pat))
    return out


def removal_items(target, claimed):
    """Concrete paths clean.py would remove for this target."""
    items = []
    claimed_norm = {os.path.normcase(os.path.normpath(c)) for c in claimed}
    for pat in target["paths"]:
        for p in expand(pat):
            if target.get("generic") and os.path.normcase(p) in claimed_norm:
                continue
            if target.get("contents_only"):
                try:
                    children = [os.path.join(p, c) for c in os.listdir(p)]
                except OSError:
                    children = []
                for c in children:
                    if os.path.normcase(os.path.normpath(c)) in claimed_norm:
                        continue
                    items.append(c)
            else:
                items.append(p)
    # Drop items nested inside another item.
    items = sorted(set(items), key=len)
    kept = []
    for i in items:
        if not any(i.startswith(k.rstrip(os.sep) + os.sep) for k in kept):
            kept.append(i)
    return kept


def scan_targets(timeout, min_bytes, installed, procs):
    targets = targets_for()
    claimed = claimed_paths(targets)
    results = []
    for t in targets:
        items = removal_items(t, claimed)
        if not items:
            continue
        deadline = time.monotonic() + timeout
        total, logical, partial = 0, 0, False
        for it in items:
            r = disk_usage(it, deadline=deadline)
            total += r.bytes
            logical += r.logical
            partial = partial or r.partial
        if total < min_bytes:
            continue
        app = t.get("app") or []
        cmd = t.get("command")
        results.append({
            "id": t["id"],
            "name": t["name"],
            "safety": t["safety"],
            "method": t["method"],
            "bytes": total,
            "logical_bytes": logical,
            "partial": partial,
            "paths": sorted({p for pat in t["paths"] for p in expand(pat)}),
            "items": len(items),
            "note": t["note"],
            "app": app,
            "app_installed": is_installed(app, installed) if app else None,
            "app_running": is_running(app, procs) if app else None,
            "close_app": bool(t.get("close_app")),
            "command": cmd,
            "command_available": bool(cmd and shutil.which(cmd[0])),
        })
    results.sort(key=lambda r: r["bytes"], reverse=True)
    return results, claimed


def _tokens(name):
    raw = name.replace("-", ".").replace("_", ".").replace(" ", ".").split(".")
    return [_norm(x) for x in raw if _norm(x)]


def looks_installed(name, installed):
    n = _norm(name)
    if not n:
        return True
    if n in installed:
        return True
    toks = [t for t in _tokens(name) if t not in ("com", "org", "net", "io", "dev", "app",
                                                  "group", "company", "co", "inc", "llc")]
    for tok in toks:
        if tok in installed:
            return True
    for inst in installed:
        if len(inst) >= 4 and inst in n:
            return True
        for tok in toks:
            if len(tok) >= 4 and tok in inst:
                return True
    return False


def scan_leftovers(timeout, min_bytes, installed, claimed):
    if installed is None:
        return []  # can't tell what's installed; pass --apps-dir to enable
    os_name = current_os()
    claimed_norm = {os.path.normcase(os.path.normpath(c)) for c in claimed}
    out = []
    for pat in LEFTOVER_ROOTS.get(os_name, []):
        for root in expand(pat):
            try:
                names = os.listdir(root)
            except OSError:
                continue
            for name in names:
                full = os.path.join(root, name)
                low = name.lower()
                try:
                    if not os.path.isdir(full) or os.path.islink(full):
                        continue
                except OSError:
                    continue
                if low.startswith(SYSTEM_PREFIXES) or _norm(name) in SYSTEM_NAMES:
                    continue
                if os.path.normcase(os.path.normpath(full)) in claimed_norm:
                    continue
                if any(c.startswith(os.path.normcase(full) + os.sep) for c in claimed_norm):
                    continue
                if looks_installed(name, installed):
                    continue
                r = disk_usage(full, deadline=time.monotonic() + timeout)
                if r.bytes < min_bytes:
                    continue
                try:
                    mtime = os.path.getmtime(full)
                except OSError:
                    mtime = None
                out.append({
                    "path": full, "name": name, "root": root, "bytes": r.bytes,
                    "partial": r.partial, "modified": mtime,
                })
    out.sort(key=lambda r: r["bytes"], reverse=True)
    return out


def scan_home(timeout, min_bytes):
    h = str(home())
    out = []
    try:
        names = os.listdir(h)
    except OSError:
        return out
    for name in names:
        full = os.path.join(h, name)
        if os.path.islink(full):
            continue
        r = disk_usage(full, deadline=time.monotonic() + timeout)
        if r.bytes >= min_bytes:
            out.append({"path": full, "name": name, "bytes": r.bytes,
                        "logical_bytes": r.logical, "partial": r.partial,
                        "hidden": name.startswith(".")})
    out.sort(key=lambda r: r["bytes"], reverse=True)
    return out


def scan_large_files(threshold_bytes, timeout, limit=25):
    deadline = time.monotonic() + timeout
    found, partial = [], False
    stack = [str(home())]
    checks = 0
    while stack:
        d = stack.pop()
        for e in iter_dir(d):
            checks += 1
            if checks % 2000 == 0 and time.monotonic() > deadline:
                partial = True
                stack = []
                break
            try:
                if e.is_symlink():
                    continue
                if e.is_dir(follow_symlinks=False):
                    stack.append(e.path)
                    continue
                st = e.stat(follow_symlinks=False)
            except OSError:
                continue
            if st.st_size >= threshold_bytes:
                alloc = allocated(e.path, st)
                found.append({"path": e.path, "bytes": alloc, "logical_bytes": st.st_size,
                              "sparse": st.st_size > 2 * max(alloc, 1),
                              "modified": st.st_mtime})
    found.sort(key=lambda r: r["bytes"], reverse=True)
    return found[:limit], partial


SKIP_DUP_DIRS = {"Library", "AppData", "node_modules", "$Recycle.Bin", ".Trash",
                 "Applications", "Program Files", "snap"}


def _hash(path, limit=None):
    import hashlib
    h = hashlib.sha1()
    read = 0
    try:
        with open(path, "rb") as f:
            while True:
                chunk = f.read(1 << 20)
                if not chunk:
                    break
                h.update(chunk)
                read += len(chunk)
                if limit and read >= limit:
                    break
    except OSError:
        return None
    return h.hexdigest()


def scan_duplicates(threshold_bytes, timeout, limit=25):
    """Identical files (same size and content) in the user's own folders.
    Skips hidden folders, app data and system folders."""
    deadline = time.monotonic() + timeout
    by_size, partial = {}, False
    stack = [str(home())]
    checks = 0
    while stack and not partial:
        d = stack.pop()
        for e in iter_dir(d):
            checks += 1
            if checks % 2000 == 0 and time.monotonic() > deadline:
                partial = True
                break
            name = e.name
            try:
                if e.is_symlink():
                    continue
                if e.is_dir(follow_symlinks=False):
                    if not name.startswith(".") and name not in SKIP_DUP_DIRS \
                            and not name.endswith((".app", ".photoslibrary", ".bundle")):
                        stack.append(e.path)
                    continue
                st = e.stat(follow_symlinks=False)
            except OSError:
                continue
            if st.st_size >= threshold_bytes:
                by_size.setdefault(st.st_size, []).append((e.path, st.st_mtime))
    groups = []
    for size, files in by_size.items():
        if len(files) < 2 or time.monotonic() > deadline + timeout:
            continue
        quick = {}
        for p, m in files:
            k = _hash(p, 64 * 1024)
            if k:
                quick.setdefault(k, []).append((p, m))
        for cands in quick.values():
            if len(cands) < 2:
                continue
            full = {}
            for p, m in cands:
                k = _hash(p)
                if k:
                    full.setdefault(k, []).append((p, m))
            for same in full.values():
                if len(same) > 1:
                    same.sort(key=lambda x: x[1])  # oldest first = the "original"
                    groups.append({"size": size, "keep": same[0][0],
                                   "duplicates": [p for p, _ in same[1:]],
                                   "reclaimable": size * (len(same) - 1)})
    groups.sort(key=lambda g: g["reclaimable"], reverse=True)
    return groups[:limit], partial


def print_report(data):
    fs = data["free_space"]
    print("Disk: %s free of %s  (home: %s, OS: %s)" % (
        human(fs["free"]), human(fs["total"]), data["home"], data["os"]))
    print()
    rows = data["targets"]
    if rows:
        print("KNOWN CACHES AND DATA")
        print("%-22s %10s  %-7s %-8s %s" % ("id", "size", "safety", "method", "notes"))
        for r in rows:
            flags = []
            if r["partial"]:
                flags.append("size is a minimum (scan timed out)")
            if r["app_running"] is None and r["close_app"] and r["app"]:
                flags.append("make sure %s is closed" % "/".join(r["app"]))
            if r["app_running"] and r["close_app"]:
                flags.append("QUIT %s FIRST" % "/".join(r["app"]))
            if r["app"] and r["app_installed"] is False:
                flags.append("app not installed (leftover)")
            if r["logical_bytes"] > 2 * max(r["bytes"], 1) and r["logical_bytes"] > 10 ** 9:
                flags.append("Finder may show %s (sparse)" % human(r["logical_bytes"]))
            note = r["note"] + (" [" + "; ".join(flags) + "]" if flags else "")
            print("%-22s %10s  %-7s %-8s %s" % (r["id"], human(r["bytes"]), r["safety"],
                                                r["method"], note))
        print()
    if data.get("foreign_scan") and not data["leftovers"]:
        print("(Leftover detection skipped: pass --apps-dir with the other machine's apps folder.)\n")
    if data["leftovers"]:
        print("POSSIBLE LEFTOVERS FROM UNINSTALLED APPS (verify before removing)")
        for r in data["leftovers"]:
            print("%10s  %s" % (human(r["bytes"]), r["path"]))
        print()
    if data.get("home_overview"):
        print("HOME FOLDER BREAKDOWN")
        for r in data["home_overview"]:
            print("%10s  %s%s" % (human(r["bytes"]), r["name"],
                                  "  (partial)" if r["partial"] else ""))
        print()
    if data.get("large_files"):
        print("LARGE FILES")
        for r in data["large_files"]:
            extra = "  (sparse; shows as %s)" % human(r["logical_bytes"]) if r["sparse"] else ""
            print("%10s  %s%s" % (human(r["bytes"]), r["path"], extra))
        print()
    if data.get("duplicates"):
        print("DUPLICATE FILES (identical content; keep one, trash the rest)")
        for g in data["duplicates"]:
            print("%10s  keep %s" % (human(g["reclaimable"]), g["keep"]))
            for p in g["duplicates"]:
                print("            dup  %s" % p)
        print()
    t = data["totals"]
    print("Safe to clear: %s   Needs your decision: %s   Possible leftovers: %s" % (
        human(t["safe_bytes"]), human(t["review_bytes"]), human(t["leftover_bytes"])))


def main(argv=None):
    ap = argparse.ArgumentParser(description="Find reclaimable disk space (read-only).")
    ap.add_argument("--json", action="store_true", help="print JSON")
    ap.add_argument("--min-mb", type=float, default=50, help="hide items smaller than this")
    ap.add_argument("--timeout", type=float, default=60, help="seconds per item before giving up")
    ap.add_argument("--home", action="store_true", help="break down the home folder")
    ap.add_argument("--large-files", type=float, metavar="MB",
                    help="list files larger than MB in the home folder")
    ap.add_argument("--duplicates", type=float, metavar="MB",
                    help="find identical files larger than MB in your own folders")
    ap.add_argument("--no-leftovers", action="store_true", help="skip leftover detection")
    add_override_args(ap)
    args = ap.parse_args(argv)
    apply_overrides(args.os, args.home_dir, args.apps_dir)

    min_bytes = int(args.min_mb * 1_000_000)
    installed = installed_apps()
    procs = running_processes()
    targets, claimed = scan_targets(args.timeout, min_bytes, installed, procs)
    leftovers = [] if args.no_leftovers else scan_leftovers(args.timeout, min_bytes,
                                                             installed, claimed)
    data = {
        "os": current_os(),
        "home": str(home()),
        "free_space": free_space(),
        "foreign_scan": foreign(),
        "targets": targets,
        "leftovers": leftovers,
        "totals": {
            "safe_bytes": sum(r["bytes"] for r in targets
                              if r["safety"] == "safe" and r["method"] != "manual"),
            "review_bytes": sum(r["bytes"] for r in targets if r["safety"] == "review"),
            "leftover_bytes": sum(r["bytes"] for r in leftovers),
        },
    }
    if args.home:
        data["home_overview"] = scan_home(args.timeout, min_bytes)
    if args.large_files:
        files, partial = scan_large_files(int(args.large_files * 1_000_000), args.timeout * 3)
        data["large_files"] = files
        data["large_files_partial"] = partial
    if args.duplicates:
        groups, partial = scan_duplicates(int(args.duplicates * 1_000_000), args.timeout * 3)
        data["duplicates"] = groups
        data["duplicates_partial"] = partial
    if args.json:
        json.dump(data, sys.stdout, indent=2)
        print()
    else:
        print_report(data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
