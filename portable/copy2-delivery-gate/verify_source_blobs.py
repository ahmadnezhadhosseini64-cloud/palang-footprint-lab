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
for item in manifest.get("sanitized_harness_files", []):
    expected = item.get("public_sanitized_git_blob_sha")
    if not expected:
        continue
    path = root / item["file"]
    actual = subprocess.check_output(["git", "hash-object", str(path)], text=True).strip()
    if actual != expected:
        raise SystemExit(
            f"PUBLIC_SANITIZED_BLOB_MISMATCH {item['file']}: "
            f"expected={expected} actual={actual}"
        )
    print(f"PUBLIC_SANITIZED_BLOB_MATCH {item['file']} {actual}")

for item in manifest.get("synthetic_regression_files", []):
    path = root / item["file"]
    actual = subprocess.check_output(["git", "hash-object", str(path)], text=True).strip()
    expected = item["git_blob_sha"]
    if actual != expected:
        raise SystemExit(
            f"SYNTHETIC_REGRESSION_BLOB_MISMATCH {item['file']}: "
            f"expected={expected} actual={actual}"
        )
    print(f"SYNTHETIC_REGRESSION_BLOB_MATCH {item['file']} {actual}")

print("SOURCE_BLOB_VERIFICATION=PASS")
