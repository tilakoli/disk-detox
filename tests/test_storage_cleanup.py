"""Tests run against a throwaway fake home folder; your real files are never touched.

Run:  python -m unittest discover -s tests -v
"""

import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "skills", "storage-cleanup", "scripts"))

import common  # noqa: E402
import scan  # noqa: E402
import clean  # noqa: E402
import targets  # noqa: E402

OS = common.current_os()
ENV_KEYS = ["HOME", "USERPROFILE", "LOCALAPPDATA", "APPDATA", "TEMP", "TMP",
            "XDG_CACHE_HOME", "XDG_DATA_HOME", "XDG_CONFIG_HOME", "STORAGE_CLEANUP_NO_FINDER"]


def write(path, size=2_000_000):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(os.urandom(size))


class FakeHome(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="sc-test-")
        self.home = os.path.join(self.root, "home")
        os.makedirs(self.home)
        self.saved = {k: os.environ.get(k) for k in ENV_KEYS}
        os.environ["HOME"] = self.home
        os.environ["USERPROFILE"] = self.home
        os.environ["LOCALAPPDATA"] = os.path.join(self.home, "AppData", "Local")
        os.environ["APPDATA"] = os.path.join(self.home, "AppData", "Roaming")
        os.environ["TEMP"] = os.environ["TMP"] = os.path.join(self.home, "AppData", "Local", "Temp")
        for k in ("XDG_CACHE_HOME", "XDG_DATA_HOME", "XDG_CONFIG_HOME"):
            os.environ.pop(k, None)
        os.environ["STORAGE_CLEANUP_NO_FINDER"] = "1"

    def tearDown(self):
        for k, v in self.saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        shutil.rmtree(self.root, ignore_errors=True)

    def target(self, tid):
        return next(t for t in common.targets_for() if t["id"] == tid)

    def first_path(self, tid):
        pat = self.target(tid)["paths"][0]
        return os.path.normpath(os.path.expanduser(pat.format(**common.tokens())))

    def run_json(self, fn, argv):
        buf = io.StringIO()
        with redirect_stdout(buf):
            fn(argv + ["--json"])
        return json.loads(buf.getvalue())


class CatalogTests(unittest.TestCase):
    def test_ids_unique_per_os(self):
        for osn in ("darwin", "linux", "windows"):
            ids = [t["id"] for t in targets.TARGETS if osn in t["os"]]
            self.assertEqual(len(ids), len(set(ids)), osn)

    def test_fields_valid(self):
        for t in targets.TARGETS:
            self.assertIn(t["safety"], ("safe", "review", "never"), t["id"])
            self.assertIn(t["method"], ("delete", "trash", "command", "manual"), t["id"])
            self.assertTrue(t["paths"] and t["note"] and t["name"], t["id"])
            self.assertTrue(set(t["os"]) <= {"darwin", "linux", "windows"}, t["id"])
            if t["method"] == "command":
                self.assertTrue(t.get("command"), t["id"])
            if t["safety"] == "never":
                self.assertEqual(t["method"], "manual", t["id"])

    def test_generic_targets_last(self):
        for osn in ("darwin", "linux", "windows"):
            ts = [t for t in targets.TARGETS if osn in t["os"]]
            seen_generic = False
            for t in ts:
                if t.get("generic"):
                    seen_generic = True
                else:
                    self.assertFalse(seen_generic, "specific target after generic: " + t["id"])


class SizingTests(FakeHome):
    @unittest.skipIf(os.name == "nt", "sparse files differ on Windows")
    def test_sparse_file_counts_real_usage(self):
        p = os.path.join(self.home, "disk.img")
        with open(p, "wb") as f:
            f.seek(2_000_000_000)
            f.write(b"x")
        r = common.disk_usage(p)
        self.assertGreater(r.logical, 1_900_000_000)
        self.assertLess(r.bytes, 50_000_000)

    def test_directory_size(self):
        write(os.path.join(self.home, "d", "a.bin"), 1_000_000)
        write(os.path.join(self.home, "d", "sub", "b.bin"), 1_000_000)
        r = common.disk_usage(os.path.join(self.home, "d"))
        self.assertEqual(r.files, 2)
        self.assertGreaterEqual(r.logical, 2_000_000)

    @unittest.skipIf(os.name == "nt", "symlinks need admin on Windows")
    def test_symlinks_not_followed(self):
        big = os.path.join(self.root, "outside", "big.bin")
        write(big, 3_000_000)
        os.makedirs(os.path.join(self.home, "d"))
        os.symlink(os.path.dirname(big), os.path.join(self.home, "d", "link"))
        self.assertEqual(common.disk_usage(os.path.join(self.home, "d")).files, 0)


class SafetyTests(FakeHome):
    def test_refuses_home_and_protected(self):
        os.makedirs(os.path.join(self.home, "Documents"))
        os.makedirs(os.path.join(self.home, ".ssh"))
        self.assertIsNotNone(common.check_removable(self.home))
        self.assertIsNotNone(common.check_removable(os.path.join(self.home, "Documents")))
        self.assertIsNotNone(common.check_removable(os.path.join(self.home, ".ssh")))

    def test_refuses_parent_of_protected(self):
        os.makedirs(os.path.join(self.home, "Library", "Keychains"))
        self.assertIsNotNone(common.check_removable(os.path.join(self.home, "Library")))

    def test_refuses_outside_home(self):
        outside = os.path.join(self.root, "elsewhere")
        os.makedirs(outside)
        self.assertEqual(common.check_removable(outside), "outside your home folder")

    @unittest.skipIf(os.name == "nt", "symlinks need admin on Windows")
    def test_refuses_symlink_escape(self):
        outside = os.path.join(self.root, "elsewhere")
        os.makedirs(outside)
        link = os.path.join(self.home, "sneaky")
        os.symlink(outside, link)
        self.assertEqual(common.check_removable(link), "outside your home folder")

    def test_refuses_photo_library(self):
        lib = os.path.join(self.home, "Pictures", "Photos Library.photoslibrary")
        write(os.path.join(lib, "originals", "a.jpg"))
        self.assertIsNotNone(common.check_removable(lib))
        self.assertIsNotNone(common.check_removable(os.path.join(lib, "originals")))
        os.makedirs(os.path.join(self.home, "Old"))
        shutil.move(lib, os.path.join(self.home, "Old"))
        self.assertIsNotNone(common.check_removable(os.path.join(self.home, "Old")))

    def test_allows_cache(self):
        p = os.path.join(self.home, ".gradle", "caches")
        os.makedirs(p)
        self.assertIsNone(common.check_removable(p))


class ScanCleanTests(FakeHome):
    def test_scan_finds_cache(self):
        p = self.first_path("npx-cache")
        write(os.path.join(p, "pkg.tgz"))
        data = self.run_json(scan.main, ["--min-mb", "1", "--no-leftovers"])
        ids = {t["id"]: t for t in data["targets"]}
        self.assertIn("npx-cache", ids)
        self.assertGreaterEqual(ids["npx-cache"]["bytes"], 1_000_000)
        self.assertGreater(data["totals"]["safe_bytes"], 0)

    def test_dry_run_changes_nothing(self):
        p = self.first_path("npx-cache")
        write(os.path.join(p, "pkg.tgz"))
        out = self.run_json(clean.main, ["--ids", "npx-cache"])
        self.assertTrue(out["dry_run"])
        self.assertTrue(os.path.exists(p))

    def test_yes_deletes(self):
        p = self.first_path("npx-cache")
        write(os.path.join(p, "pkg.tgz"))
        out = self.run_json(clean.main, ["--ids", "npx-cache", "--yes"])
        self.assertEqual(out["results"][0]["status"], "done")
        self.assertFalse(os.path.exists(p))

    def test_review_needs_flag(self):
        p = self.first_path("huggingface")
        write(os.path.join(p, "model.bin"))
        out = self.run_json(clean.main, ["--ids", "huggingface", "--yes"])
        self.assertTrue(out["results"][0]["status"].startswith("refused"))
        self.assertTrue(os.path.exists(p))
        out = self.run_json(clean.main, ["--ids", "huggingface", "--yes", "--allow-review"])
        self.assertFalse(os.path.exists(p))

    def test_never_and_manual_refused(self):
        for t in common.targets_for():
            if t["method"] == "manual":
                out = self.run_json(clean.main, ["--ids", t["id"], "--yes", "--allow-review"])
                self.assertTrue(out["results"][0]["status"].startswith("refused"), t["id"])

    def test_unknown_id_refused(self):
        out = self.run_json(clean.main, ["--ids", "rm-rf-everything", "--yes"])
        self.assertTrue(out["results"][0]["status"].startswith("refused"))

    def test_generic_bucket_excludes_specific_targets(self):
        gen = self.target("app-caches")
        claimed_dir = self.first_path("playwright-browsers")
        write(os.path.join(claimed_dir, "chromium.zip"))
        if gen.get("contents_only"):
            base = os.path.normpath(gen["paths"][0].format(**common.tokens()))
            other = os.path.join(base, "SomeApp")
        else:
            other = os.path.join(os.environ["LOCALAPPDATA"], "SomeApp", "Cache")
        write(os.path.join(other, "blob"))
        claimed = scan.claimed_paths(common.targets_for())
        items = [os.path.normcase(i) for i in scan.removal_items(gen, claimed)]
        self.assertIn(os.path.normcase(other), items)
        self.assertNotIn(os.path.normcase(claimed_dir), items)

    def test_contents_only_keeps_folder(self):
        t = next((t for t in common.targets_for() if t.get("contents_only")
                  and t["method"] == "delete" and t["safety"] == "safe"), None)
        if not t:
            self.skipTest("no delete+contents_only target on this OS")
        base = os.path.normpath(t["paths"][0].format(**common.tokens()))
        write(os.path.join(base, "junk", "f.bin"))
        self.run_json(clean.main, ["--ids", t["id"], "--yes"])
        self.assertTrue(os.path.isdir(base))
        self.assertEqual(os.listdir(base), [])

    def test_paths_go_to_trash(self):
        leftover = os.path.join(self.home, "OldApp")
        write(os.path.join(leftover, "data.bin"))
        out = self.run_json(clean.main, ["--paths", leftover, "--yes"])
        self.assertFalse(os.path.exists(leftover))
        self.assertEqual(out["results"][0]["method"], "trash")
        if OS == "darwin":
            self.assertTrue(os.listdir(os.path.join(self.home, ".Trash")))
        elif OS == "linux" and not shutil.which("gio"):
            self.assertTrue(os.listdir(os.path.join(self.home, ".local", "share", "Trash", "files")))

    def test_paths_refuse_protected(self):
        os.makedirs(os.path.join(self.home, "Documents"))
        out = self.run_json(clean.main, ["--paths", os.path.join(self.home, "Documents"), "--yes"])
        self.assertTrue(out["results"][0]["status"].startswith("refused"))
        self.assertTrue(os.path.isdir(os.path.join(self.home, "Documents")))


class EverydayTests(FakeHome):
    def test_duplicates(self):
        data = os.urandom(2_000_000)
        for rel in ("Documents/a/movie.mp4", "Pictures/copy of movie.mp4", "Desktop/movie (1).mp4"):
            p = os.path.join(self.home, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "wb") as f:
                f.write(data)
        write(os.path.join(self.home, "Documents", "other.bin"), 2_000_000)  # same size, different
        write(os.path.join(self.home, ".hidden", "movie.mp4"), 10)
        out = self.run_json(scan.main, ["--duplicates", "1", "--no-leftovers", "--min-mb", "1"])
        self.assertEqual(len(out["duplicates"]), 1)
        g = out["duplicates"][0]
        self.assertEqual(len(g["duplicates"]), 2)
        self.assertEqual(g["reclaimable"], 4_000_000)
        # duplicates are removed with --paths, which always goes to the Trash
        res = self.run_json(clean.main, ["--paths"] + g["duplicates"] + ["--yes"])
        self.assertTrue(all(r["status"] == "done" for r in res["results"]))
        self.assertTrue(os.path.exists(g["keep"]))

    def test_installers_in_downloads(self):
        ext = {"darwin": "dmg", "windows": "exe", "linux": "deb"}[OS]
        inst = os.path.join(self.home, "Downloads", "Setup." + ext)
        keep = os.path.join(self.home, "Downloads", "report.pdf")
        write(inst)
        write(keep)
        out = self.run_json(scan.main, ["--min-mb", "1", "--no-leftovers"])
        self.assertIn("old-installers", [t["id"] for t in out["targets"]])
        self.run_json(clean.main, ["--ids", "old-installers", "--allow-review", "--yes"])
        self.assertFalse(os.path.exists(inst))
        self.assertTrue(os.path.exists(keep))
        self.assertTrue(os.path.isdir(os.path.join(self.home, "Downloads")))


class ForeignScanTests(FakeHome):
    """Scanning a Mac/Windows home that is mounted on a different OS."""

    def tearDown(self):
        common.OS_OVERRIDE = None
        common.APPS_DIRS = None
        super().tearDown()

    def other_os(self):
        return "windows" if OS != "windows" else "darwin"

    def test_other_os_catalog(self):
        other = self.other_os()
        mounted = os.path.join(self.root, "mounted-home")
        if other == "windows":
            write(os.path.join(mounted, "AppData", "Local", "npm-cache", "_npx", "x"))
        else:
            write(os.path.join(mounted, ".npm", "_npx", "x"))
        data = self.run_json(scan.main, ["--os", other, "--home-dir", mounted, "--min-mb", "1"])
        self.assertTrue(data["foreign_scan"])
        self.assertIn("npx-cache", [t["id"] for t in data["targets"]])
        self.assertEqual(data["leftovers"], [])  # no --apps-dir: can't judge leftovers
        out = self.run_json(clean.main, ["--os", other, "--home-dir", mounted,
                                         "--ids", "npx-cache", "--yes"])
        self.assertEqual(out["results"][0]["status"], "done")

    def test_apps_dir_enables_leftovers(self):
        if OS == "windows":
            self.skipTest("mac layout")
        mounted = os.path.join(self.root, "mac-home")
        apps = os.path.join(self.root, "Applications")
        os.makedirs(os.path.join(apps, "Brave Browser.app", "Contents"))
        write(os.path.join(mounted, "Library", "Application Support", "TabNine", "x"))
        write(os.path.join(mounted, "Library", "Application Support", "BraveSoftware", "x"))
        data = self.run_json(scan.main, ["--os", "darwin", "--home-dir", mounted,
                                         "--apps-dir", apps, "--min-mb", "1"])
        names = [l["name"] for l in data["leftovers"]]
        self.assertIn("TabNine", names)
        self.assertNotIn("BraveSoftware", names)


class LeftoverTests(unittest.TestCase):
    def test_matching(self):
        installed = {"bravebrowser", "brave", "vscode", "visualstudiocode", "chrome",
                     "google", "dia", "thebrowser"}
        self.assertTrue(scan.looks_installed("BraveSoftware", installed))
        self.assertTrue(scan.looks_installed("Code", installed))
        self.assertTrue(scan.looks_installed("Google", installed))
        self.assertFalse(scan.looks_installed("TabNine", installed))
        self.assertFalse(scan.looks_installed("HUAQ24HBR6.dev.orbstack", installed))
        self.assertFalse(scan.looks_installed("ZcashParams", installed))


if __name__ == "__main__":
    unittest.main()
