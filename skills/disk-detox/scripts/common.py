"""Shared helpers: platform detection, path expansion, real on-disk sizing,
installed/running app detection. Standard library only (Python 3.8+)."""

import glob
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from targets import TARGETS, PROTECTED, LEFTOVER_ROOTS


# Overrides for scanning a mounted copy of another machine's home folder
# (e.g. a Mac home mounted inside a Linux VM). Set via --os / --home-dir.
OS_OVERRIDE = None
APPS_DIRS = None


def real_os():
    p = sys.platform
    if p.startswith("darwin"):
        return "darwin"
    if p.startswith("win"):
        return "windows"
    return "linux"


def foreign():
    """True when scanning another OS's files from here (no app/process info)."""
    return OS_OVERRIDE is not None and OS_OVERRIDE != real_os()


def apply_overrides(os_name=None, home_dir=None, apps_dirs=None):
    global OS_OVERRIDE, APPS_DIRS
    if os_name:
        OS_OVERRIDE = os_name
    if home_dir:
        h = os.path.abspath(os.path.expanduser(home_dir))
        os.environ["HOME"] = h
        os.environ["USERPROFILE"] = h
        for k in ("XDG_CACHE_HOME", "XDG_DATA_HOME", "XDG_CONFIG_HOME"):
            os.environ.pop(k, None)
        if foreign() or (os_name or real_os()) == "windows":
            os.environ["LOCALAPPDATA"] = os.path.join(h, "AppData", "Local")
            os.environ["APPDATA"] = os.path.join(h, "AppData", "Roaming")
            os.environ["TEMP"] = os.path.join(h, "AppData", "Local", "Temp")
    if apps_dirs:
        APPS_DIRS = [os.path.abspath(os.path.expanduser(a)) for a in apps_dirs]


def current_os():
    if OS_OVERRIDE:
        return OS_OVERRIDE
    p = sys.platform
    if p.startswith("darwin"):
        return "darwin"
    if p.startswith("win"):
        return "windows"
    return "linux"


def home():
    return Path.home()


def tokens():
    h = home()
    env = os.environ
    return {
        "home": str(h),
        "localappdata": env.get("LOCALAPPDATA") or str(h / "AppData" / "Local"),
        "appdata": env.get("APPDATA") or str(h / "AppData" / "Roaming"),
        "temp": env.get("TEMP") or env.get("TMP") or tempfile.gettempdir(),
        "xdg_cache": env.get("XDG_CACHE_HOME") or str(h / ".cache"),
        "xdg_data": env.get("XDG_DATA_HOME") or str(h / ".local" / "share"),
        "xdg_config": env.get("XDG_CONFIG_HOME") or str(h / ".config"),
    }


def expand(pattern):
    """Expand tokens and globs; return existing paths (deduplicated, sorted)."""
    s = pattern.format(**tokens())
    s = os.path.expanduser(s)
    if any(c in s for c in "*?["):
        found = glob.glob(s)
    else:
        found = [s] if os.path.lexists(s) else []
    out = []
    for f in found:
        p = os.path.normpath(f)
        if p not in out:
            out.append(p)
    return sorted(out)


def targets_for(os_name=None):
    os_name = os_name or current_os()
    return [t for t in TARGETS if os_name in t["os"]]


# ---------------------------------------------------------------- sizing

def _win_allocated(path, st):
    """Real allocated size on Windows (handles sparse/compressed files)."""
    try:
        import ctypes
        from ctypes import wintypes
        high = wintypes.DWORD(0)
        fn = ctypes.windll.kernel32.GetCompressedFileSizeW
        fn.restype = wintypes.DWORD
        low = fn(str(path), ctypes.byref(high))
        if low == 0xFFFFFFFF and ctypes.GetLastError() != 0:
            return st.st_size
        return (high.value << 32) + low
    except Exception:
        return st.st_size


def allocated(path, st):
    """Bytes actually used on disk. Sparse disk images (Docker, OrbStack, VMs)
    report a huge logical size but use far less; st_blocks gives the truth."""
    blocks = getattr(st, "st_blocks", None)
    if blocks is not None:
        return blocks * 512
    if os.name == "nt" and st.st_size > 64 * 1024 * 1024:
        return _win_allocated(path, st)
    return st.st_size


class SizeResult:
    __slots__ = ("bytes", "logical", "files", "partial", "errors")

    def __init__(self):
        self.bytes = 0
        self.logical = 0
        self.files = 0
        self.partial = False
        self.errors = 0


def iter_dir(d):
    """os.scandir that survives errors raised mid-iteration (stale NFS/FUSE
    handles, folders deleted while scanning). Yields DirEntry objects."""
    try:
        it = os.scandir(d)
    except OSError:
        return
    with it:
        while True:
            try:
                e = next(it)
            except StopIteration:
                return
            except OSError:
                return
            yield e


def disk_usage(path, deadline=None, exclude=()):
    """Walk `path` without following symlinks and sum allocated bytes.
    Hard links are counted once. Stops early (partial=True) at `deadline`."""
    res = SizeResult()
    exclude = {os.path.normcase(os.path.normpath(e)) for e in exclude}
    seen = set()
    try:
        st = os.lstat(path)
    except OSError:
        res.errors += 1
        return res
    if not os.path.isdir(path) or os.path.islink(path):
        res.bytes = allocated(path, st)
        res.logical = st.st_size
        res.files = 1
        return res
    stack = [path]
    checks = 0
    while stack:
        d = stack.pop()
        for e in iter_dir(d):
            checks += 1
            if deadline and checks % 2000 == 0 and time.monotonic() > deadline:
                res.partial = True
                return res
            full = e.path
            if exclude and os.path.normcase(os.path.normpath(full)) in exclude:
                continue
            try:
                if e.is_symlink():
                    continue
                if e.is_dir(follow_symlinks=False):
                    stack.append(full)
                    continue
                st = e.stat(follow_symlinks=False)
            except OSError:
                res.errors += 1
                continue
            nlink = getattr(st, "st_nlink", 1)
            if nlink > 1 and st.st_ino:
                key = (st.st_dev, st.st_ino)
                if key in seen:
                    continue
                seen.add(key)
            res.bytes += allocated(full, st)
            res.logical += st.st_size
            res.files += 1
    return res


def human(n):
    n = float(n)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if abs(n) < 1000 or unit == "TB":
            return ("%.0f %s" if unit in ("B", "KB") else "%.1f %s") % (n, unit)
        n /= 1000.0  # decimal units, matching Finder / Storage settings


def free_space(path=None):
    u = shutil.disk_usage(str(path or home()))
    return {"total": u.total, "used": u.used, "free": u.free}


# ---------------------------------------------------------------- apps

def _norm(s):
    return "".join(ch for ch in s.lower() if ch.isalnum())


def installed_apps(os_name=None):
    """Return a set of normalized names / identifiers of installed apps."""
    os_name = os_name or current_os()
    names = set()
    if foreign() and not APPS_DIRS:
        return None  # unknown: we can't see the other machine's apps
    if os_name == "darwin":
        import plistlib
        roots = APPS_DIRS or ["/Applications", "/Applications/Utilities",
                              "/System/Applications", str(home() / "Applications")]
        for root in roots:
            for app in glob.glob(os.path.join(root, "*.app")) + \
                    glob.glob(os.path.join(root, "*", "*.app")):
                base = os.path.basename(app)[:-4]
                names.add(_norm(base))
                names.update(_norm(w) for w in base.split() if len(w) >= 4)
                try:
                    with open(os.path.join(app, "Contents", "Info.plist"), "rb") as f:
                        info = plistlib.load(f)
                    bid = info.get("CFBundleIdentifier", "")
                    if bid:
                        names.add(bid.lower())
                        parts = bid.lower().split(".")
                        names.update(_norm(p) for p in parts[1:] if len(p) > 2)
                except Exception:
                    pass
    elif os_name == "windows":
        try:
            import winreg
            keys = [
                (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
                (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"),
                (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
            ]
            for hive, sub in keys:
                try:
                    k = winreg.OpenKey(hive, sub)
                except OSError:
                    continue
                for i in range(winreg.QueryInfoKey(k)[0]):
                    try:
                        sk = winreg.OpenKey(k, winreg.EnumKey(k, i))
                        for field in ("DisplayName", "Publisher"):
                            try:
                                val = winreg.QueryValueEx(sk, field)[0]
                                names.add(_norm(val))
                                names.update(_norm(w) for w in str(val).split() if len(w) > 2)
                            except OSError:
                                pass
                    except OSError:
                        continue
        except ImportError:
            pass
        for root in (os.environ.get("ProgramFiles", ""), os.environ.get("ProgramFiles(x86)", ""),
                     os.path.join(tokens()["localappdata"], "Programs")):
            if root and os.path.isdir(root):
                for d in os.listdir(root):
                    names.add(_norm(d))
    else:
        for d in os.environ.get("PATH", "").split(os.pathsep):
            if os.path.isdir(d):
                try:
                    names.update(_norm(f) for f in os.listdir(d))
                except OSError:
                    pass
        for root in ("/usr/share/applications", os.path.join(tokens()["xdg_data"], "applications"),
                     "/var/lib/flatpak/exports/share/applications", "/snap/bin", "/opt"):
            if os.path.isdir(root):
                for f in os.listdir(root):
                    base = f[:-8] if f.endswith(".desktop") else f
                    names.add(_norm(base))
                    names.update(_norm(p) for p in base.split(".") if len(p) > 2)
    names.discard("")
    return names


def is_installed(app_names, installed):
    if installed is None:
        return None
    return any(_norm(a) in installed for a in app_names)


def running_processes():
    names = set()
    if foreign():
        return None  # can't see the other machine's processes
    try:
        if current_os() == "windows":
            out = subprocess.run(["tasklist", "/fo", "csv", "/nh"], capture_output=True,
                                 text=True, timeout=20).stdout
            for line in out.splitlines():
                if line.startswith('"'):
                    names.add(_norm(line.split('","')[0].strip('"').rsplit(".", 1)[0]))
        else:
            out = subprocess.run(["ps", "-axco", "comm"], capture_output=True,
                                 text=True, timeout=20).stdout
            if not out.strip():
                out = subprocess.run(["ps", "-eo", "comm"], capture_output=True,
                                     text=True, timeout=20).stdout
            names.update(_norm(os.path.basename(l.strip())) for l in out.splitlines()[1:])
    except Exception:
        pass
    names.discard("")
    return names


def is_running(app_names, procs):
    if procs is None:
        return None
    return any(_norm(a) in procs for a in app_names)


# ---------------------------------------------------------------- safety

def _real(p):
    return os.path.normcase(os.path.realpath(str(p)))


def protected_paths():
    h = home()
    out = set()
    for rel in PROTECTED:
        out.add(_real(rel if os.path.isabs(rel) else (h / rel if rel else h)))
    return out


def allowed_roots():
    roots = [_real(home())]
    if current_os() == "windows":
        roots.append(_real(tokens()["temp"]))
    return roots


# Libraries managed by Photos, Music, Lightroom etc. are never touched.
MEDIA_LIBRARIES = (".photoslibrary", ".musiclibrary", ".tvlibrary", ".lrlibrary",
                   ".lrcat", ".aplibrary", "iphoto library")


def check_removable(path):
    """Return None if `path` may be removed, else a reason string."""
    rp = _real(path)
    if not os.path.lexists(path):
        return "does not exist"
    if not any(rp == r or rp.startswith(r.rstrip(os.sep) + os.sep) for r in allowed_roots()):
        return "outside your home folder"
    if rp in allowed_roots():
        return "is your home folder"
    for prot in protected_paths():
        if rp == prot:
            return "protected location"
        if prot.startswith(rp.rstrip(os.sep) + os.sep):
            return "contains a protected location"
    if any(part.lower().endswith(MEDIA_LIBRARIES) for part in rp.split(os.sep)):
        return "inside a photo or media library"
    if os.path.isdir(path) and not os.path.islink(path):
        try:
            if any(c.lower().endswith(MEDIA_LIBRARIES) for c in os.listdir(path)):
                return "contains a photo or media library"
        except OSError:
            pass
    return None
