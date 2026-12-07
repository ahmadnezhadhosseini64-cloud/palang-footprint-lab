#!/usr/bin/env python3
"""Verify byte-identical Copy2 core source files before portable regression tests."""
import json
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parent
manifest = json.loads((root / "source-blob-manifest.json").read_text(encoding="utf-8"))
for item in manifest["exact_core_blobs"]:
    path = root / item["file"]
    actual = subprocess.check_output(["git", "hash-object", str(path)], text=True).strip()
    expected = item["git_blob_sha"]
    if actual != expected:
        raise SystemExit(f"SOURCE_BLOB_MISMATCH {item['file']}: expected={expected} actual={actual}")
    print(f"SOURCE_BLOB_MATCH {item['file']} {actual}")
print("PRIVATE_SOURCE_BLOB_VERIFICATION=PASS")
