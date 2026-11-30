#!/usr/bin/env python3
"""Fail-closed path-scope check for incoming Copy3 proposal diffs.

This is a CI policy check, not a provider-level access-control boundary.
"""
from __future__ import annotations

import argparse
from pathlib import PurePosixPath
import sys

ALLOWED_ROOTS = (
    "workspace/",
    "work/",
    "tasks/",
    "missions/",
    "experiments/",
    "fixtures/",
    "proposals/",
    "artifacts/",
    "outputs/",
)

PROTECTED_EXACT = {
    "README.md",
    "HOST-ENTRY.md",
    "GOVERNANCE.md",
    "CODEOWNERS",
}

PROTECTED_PREFIXES = (
    ".github/",
    "reference/",
    "governance/",
    "policy/",
    "security/",
    "host-entry/",
    "schemas/",
    "scripts/",
    "tests/contract/",
)

def validate(paths: list[str]) -> list[str]:
    errors: list[str] = []
    if not paths:
        return ["empty change set: no proposal paths provided"]
    normalized: list[str] = []
    for raw in paths:
        path = raw.replace("\\", "/")
        while path.startswith("./"):
            path = path[2:]
        normalized.append(path)
        parts = PurePosixPath(path).parts
        if path.startswith("/") or ".." in parts:
            errors.append(f"unsafe path: {path}")
            continue
        if path in PROTECTED_EXACT or path.startswith(PROTECTED_PREFIXES):
            errors.append(f"protected Copy3 control-plane path: {path}")
            continue
        if not path.startswith(ALLOWED_ROOTS):
            errors.append(f"path is outside writable Copy3 work areas: {path}")
    if len(set(normalized)) != len(normalized):
        errors.append("duplicate changed path")
    return errors

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--paths-file", required=True)
    args = parser.parse_args()
    try:
        paths = [line.strip() for line in open(args.paths_file, encoding="utf-8") if line.strip()]
    except OSError as exc:
        print(f"FAIL: {exc}")
        return 2
    errors = validate(paths)
    if errors:
        print("COPY3_SCOPE=REJECT")
        for err in errors:
            print(f"- {err}")
        return 1
    print("COPY3_SCOPE=STRUCTURALLY_ALLOWED_ONLY")
    print("NOTE=This does not prove provider-level repository isolation.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
