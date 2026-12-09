"""Trusted-base privacy and immutable-reference gate for public Copy3 PRs.

The workflow checks out the trusted base commit and scans Git objects from the
untrusted PR head. It never executes contributor code or imports PR content.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import PurePosixPath

IMMUTABLE_REFERENCE_PATH = (
    "گواهی/شروع-جدید-۳۰-آبان-۱۴۰۵/"
    "مرجع-ثابت-یکپارچه-چهارگانه-ثبت-۱۴۰۵-۰۹-۰۹.md"
)
EXPECTED_REFERENCE_BLOB = "80edcdfab2e0ae29b4a908412958f7d13b38c13a"

_DIGIT_TRANSLATION = str.maketrans(
    "۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩",
    "01234567890123456789",
)
EMAIL_RE = re.compile(r"(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b")
IRAN_MOBILE_RE = re.compile(
    r"(?<!\d)(?:(?:\+|00)?98[\s().-]*)?0?9(?:[\s().-]*\d){9}(?!\d)"
)
INTERNATIONAL_PHONE_RE = re.compile(r"(?<!\w)(?:\+|00)\d{8,15}(?!\w)")
IBAN_RE = re.compile(r"(?i)\b[A-Z]{2}\d{2}(?:[\s-]*[A-Z0-9]){11,30}\b")
SECRET_PATTERNS = (
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"),
    re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b"),
    re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_-]{20,}\b"),
    re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/-]{24,}"),
)
SENSITIVE_LABEL_RE = re.compile(
    r"(?i)(national\s*(?:id|code)|کد\s*ملی|"
    r"شماره\s*موبایل|موبایل|mobile|cell(?:ular)?\s*(?:phone)?|"
    r"شماره\s*تلفن|private\s*phone|phone\s*(?:number)?|"
    r"personal\s*email|email|پست\s*الکترونیکی|"
    r"passport|گذرنامه|شماره\s*(?:حساب|کارت)|"
    r"bank\s*(?:account|card)|"
    r"home\s*address|residential\s*address|private\s*address|"
    r"آدرس\s*منزل|نشانی\s*منزل|نشانی\s*محل\s*سکونت|"
    r"date\s*of\s*birth|birth\s*date|تاریخ\s*تولد)"
)
LONG_NUMBER_RE = re.compile(r"(?<!\d)\d{6,}(?!\d)")


class PrivacyGateError(ValueError):
    pass


def normalize_digits(value: str) -> str:
    return value.translate(_DIGIT_TRANSLATION)


def scan_public_text(path: str, text: str) -> list[str]:
    """Return conservative findings; masked fields containing **** are accepted."""
    normalized = normalize_digits(text)
    findings: list[str] = []

    if EMAIL_RE.search(normalized):
        findings.append("UNMASKED_EMAIL")
    if IRAN_MOBILE_RE.search(normalized):
        findings.append("UNMASKED_IRAN_MOBILE")
    if INTERNATIONAL_PHONE_RE.search(normalized):
        findings.append("UNMASKED_INTERNATIONAL_PHONE")
    if IBAN_RE.search(normalized):
        findings.append("UNMASKED_IBAN")
    if any(pattern.search(normalized) for pattern in SECRET_PATTERNS):
        findings.append("POSSIBLE_SECRET_OR_TOKEN")

    for line in normalized.splitlines():
        if "****" in line:
            continue
        for match in SENSITIVE_LABEL_RE.finditer(line):
            value = line[match.end():].strip()
            value = re.sub(r"^[\\s:：=,;|/-]+", "", value)
            # Explicit **** masking and long dotted placeholders are accepted.
            if not value or value.startswith("****") or re.match(r"^(?:\\.{4,}|…{2,})", value):
                continue
            findings.append("UNMASKED_SENSITIVE_LABEL_VALUE")
            break

    return sorted(set(findings))


def validate_reference_blob(actual_blob: str) -> None:
    if actual_blob != EXPECTED_REFERENCE_BLOB:
        raise PrivacyGateError("REFERENCE_00_BASELINE_BLOB_MISMATCH")


def validate_changed_content(changed_paths: list[str], contents: dict[str, bytes]) -> dict:
    if IMMUTABLE_REFERENCE_PATH in changed_paths:
        raise PrivacyGateError("IMMUTABLE_REFERENCE_PATH_MODIFIED_USE_SUCCESSOR_REVISION")

    checked = []
    for path in sorted(changed_paths):
        if PurePosixPath(path).is_absolute() or ".." in PurePosixPath(path).parts:
            raise PrivacyGateError("INVALID_CHANGED_PATH")
        raw = contents.get(path)
        if not isinstance(raw, bytes):
            raise PrivacyGateError("CHANGED_FILE_MISSING_OR_NOT_BYTES:" + path)
        if len(raw) > 1_000_000:
            raise PrivacyGateError("CHANGED_FILE_TOO_LARGE:" + path)
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise PrivacyGateError("CHANGED_FILE_NOT_UTF8:" + path) from exc
        findings = scan_public_text(path, text)
        if findings:
            raise PrivacyGateError("PUBLIC_DATA_REDACTION_REQUIRED:" + path + ":" + ",".join(findings))
        checked.append(path)

    return {
        "status": "PUBLIC_DATA_REDACTION_GATE_PASS",
        "checked_files": checked,
        "immutable_reference_unchanged": True,
        "privacy_scope": "PATTERN_BASED_NOT_A_COMPLETE_PRIVACY_GUARANTEE",
    }


def _git(*args: str) -> bytes:
    return subprocess.check_output(["git", *args], stderr=subprocess.STDOUT)


def main() -> int:
    try:
        with open(os.environ["GITHUB_EVENT_PATH"], "r", encoding="utf-8") as handle:
            event = json.load(handle)
        pr = event["pull_request"]
        base = pr["base"]
        head = pr["head"]
        base_sha = base["sha"]
        head_sha = head["sha"]
        head_repo = head["repo"]["full_name"]
        if base.get("ref") != "main":
            raise PrivacyGateError("BASE_BRANCH_MUST_BE_MAIN")
        if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", head_repo or ""):
            raise PrivacyGateError("HEAD_REPOSITORY_INVALID")
        checked_out = _git("rev-parse", "HEAD").decode().strip()
        if checked_out != base_sha:
            raise PrivacyGateError("TRUSTED_GATE_NOT_CHECKED_OUT_AT_BASE_SHA")

        fetch_url = "https://github.com/" + head_repo + ".git"
        _git("fetch", "--no-tags", "--depth=1", fetch_url, head_sha)
        _git("cat-file", "-e", head_sha + "^{commit}")
        base_reference_blob = _git("rev-parse", base_sha + ":" + IMMUTABLE_REFERENCE_PATH).decode().strip()
        validate_reference_blob(base_reference_blob)
        changed = _git("diff", "--name-only", "--diff-filter=ACMRT", base_sha, head_sha).decode().splitlines()
        all_changed = _git("diff", "--name-only", base_sha, head_sha).decode().splitlines()

        # Include deletions in the immutable-path check, even though no blob remains.
        if IMMUTABLE_REFERENCE_PATH in all_changed:
            raise PrivacyGateError("IMMUTABLE_REFERENCE_PATH_MODIFIED_USE_SUCCESSOR_REVISION")

        contents = {}
        for path in changed:
            if path == IMMUTABLE_REFERENCE_PATH:
                raise PrivacyGateError("IMMUTABLE_REFERENCE_PATH_MODIFIED_USE_SUCCESSOR_REVISION")
            contents[path] = _git("show", head_sha + ":" + path)

        receipt = validate_changed_content(changed, contents)
        receipt.update({
            "base_sha": base_sha,
            "head_sha": head_sha,
            "pr_number": pr.get("number"),
            "immutable_reference_expected_blob": EXPECTED_REFERENCE_BLOB,
        })
        print(json.dumps(receipt, sort_keys=True, ensure_ascii=False))
        return 0
    except Exception as exc:
        print("PUBLIC_DATA_GATE_FAILED:" + str(exc).splitlines()[0], file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
