#!/usr/bin/env python3
"""Package skills/storage-cleanup into dist/storage-cleanup.skill (a zip with the
skill folder at the top level) for uploading in Claude's Skills settings."""
import os
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skills", "storage-cleanup")
DIST = os.path.join(ROOT, "dist")

os.makedirs(DIST, exist_ok=True)
out = os.path.join(DIST, "storage-cleanup.skill")
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for dirpath, dirnames, files in os.walk(SKILL):
        dirnames[:] = [d for d in dirnames if d != "__pycache__"]
        for f in sorted(files):
            if f.endswith(".pyc") or f == ".DS_Store":
                continue
            full = os.path.join(dirpath, f)
            z.write(full, os.path.join("storage-cleanup", os.path.relpath(full, SKILL)))
print(out)
