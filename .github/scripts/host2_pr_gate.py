"""Read-only, fork-only intake gate for the first independent Host 2.

This runs from trusted Copy3 main via pull_request_target. It inspects Git objects
and metadata only; it never executes fork code and never grants merge authority.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from typing import Callable

CONNECTION_ID = "PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001"
HOST2_MARKER = "PALANG-HOST2-SUBMISSION-V1"
SAFE_ROOT = "host2-contributions"
MAX_FILES = 25
SECRET_PATTERNS = (
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"),
    re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b"),
    re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_-]{20,}\b"),
    re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/-]{24,}"),
)


class Host2GateError(ValueError):
    pass


def _parse_manifest(body: str) -> tuple[dict, str]:
    if not isinstance(body, str):
        raise Host2GateError("PR_BODY_MISSING")
    lines = body.splitlines()
    try:
        index = lines.index(HOST2_MARKER)
        raw = lines[index + 1]
    except (ValueError, IndexError) as exc:
        raise Host2GateError("HOST2_SUBMISSION_MARKER_OR_JSON_MISSING") from exc
    try:
        manifest = json.loads(raw)
    except (TypeError, ValueError) as exc:
        raise Host2GateError("HOST2_SUBMISSION_JSON_INVALID") from exc
    if not isinstance(manifest, dict):
        raise Host2GateError("HOST2_SUBMISSION_NOT_OBJECT")
    return manifest, raw


def _safe_path(path: str, task_id: str) -> None:
    if (not isinstance(path, str) or not path or path.startswith("/")
            or "\\" in path or "%" in path or "//" in path):
        raise Host2GateError("INVALID_HOST2_FILE_PATH")
    parts = path.split("/")
    if any(part in ("", ".", "..", ".git") for part in parts):
        raise Host2GateError("INVALID_HOST2_FILE_PATH")
    if parts[:2] != [SAFE_ROOT, task_id]:
        raise Host2GateError("HOST2_FILE_OUTSIDE_TASK_SANDBOX")
    lower = path.lower()
    if any(part.startswith(".env") for part in parts):
        raise Host2GateError("HOST2_PRIVATE_PATH_FORBIDDEN")
    if any(part in ("secret", "secrets", "credentials", "rahm") for part in lower.split("/")):
        raise Host2GateError("HOST2_PRIVATE_PATH_FORBIDDEN")
    if lower.endswith((".pem", ".key", ".p12", ".pfx")):
        raise Host2GateError("HOST2_PRIVATE_PATH_FORBIDDEN")
    if parts[0] == ".github":
        raise Host2GateError("HOST2_CANNOT_CHANGE_GOVERNANCE_WORKFLOWS")


def validate_host2_submission(
    event: dict,
    changed_paths: list[str],
    blob_lookup: Callable[[str], str],
    content_lookup: Callable[[str], bytes],
    authorized_task_ids: set[str] | None = None,
) -> dict:
    if not isinstance(event, dict):
        raise Host2GateError("GITHUB_EVENT_INVALID")
    pr = event.get("pull_request")
    base_repo = event.get("repository", {}).get("full_name")
    if not isinstance(pr, dict) or not isinstance(base_repo, str):
        raise Host2GateError("PULL_REQUEST_CONTEXT_MISSING")
    head = pr.get("head", {})
    base = pr.get("base", {})
    head_repo = head.get("repo", {}).get("full_name")
    if not isinstance(head_repo, str) or head_repo == base_repo:
        raise Host2GateError("HOST2_MUST_SUBMIT_FROM_AN_INDEPENDENT_FORK")
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", head_repo):
        raise Host2GateError("FORK_REPOSITORY_ID_INVALID")
    head_ref = head.get("ref", "")
    if not isinstance(head_ref, str) or not head_ref.startswith("host2/"):
        raise Host2GateError("HOST2_BRANCH_PREFIX_REQUIRED")
    if base.get("ref") != "main":
        raise Host2GateError("HOST2_BASE_MUST_BE_COPY3_MAIN")
    manifest, raw_manifest = _parse_manifest(pr.get("body", ""))
    if manifest.get("schema_version") != 1:
        raise Host2GateError("HOST2_SCHEMA_VERSION_INVALID")
    if manifest.get("project_root") != "POINT-0/GOLDEN":
        raise Host2GateError("PROJECT_ROOT_MISMATCH")
    if manifest.get("queue") != "NEXT-051":
        raise Host2GateError("SOLE_QUEUE_MISMATCH")
    if manifest.get("connection_id") != CONNECTION_ID:
        raise Host2GateError("CONNECTION_ID_MISMATCH")
    task_id = manifest.get("task_id")
    if not isinstance(task_id, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{2,40}", task_id):
        raise Host2GateError("HOST2_TASK_ID_INVALID")
    if authorized_task_ids is None or task_id not in authorized_task_ids:
        raise Host2GateError("HOST2_TASK_NOT_OWNER_AUTHORIZED")
    if head_ref != "host2/" + task_id:
        raise Host2GateError("HOST2_BRANCH_TASK_ID_MISMATCH")
    if manifest.get("scope") != "COPY3_LAB_ONLY":
        raise Host2GateError("HOST2_SCOPE_MUST_REMAIN_COPY3_LAB_ONLY")
    if manifest.get("promotion_request") != "REVIEW_ONLY":
        raise Host2GateError("HOST2_CANNOT_REQUEST_AUTOMATIC_PROMOTION")
    if manifest.get("owner_approval") != "NOT_GRANTED":
        raise Host2GateError("HOST2_CANNOT_ASSERT_OWNER_APPROVAL")
    summary = manifest.get("summary")
    if not isinstance(summary, str) or not 1 <= len(summary.strip()) <= 2000:
        raise Host2GateError("HOST2_SUMMARY_REQUIRED")
    for field in ("tests", "evidence", "limitations"):
        value = manifest.get(field)
        if (not isinstance(value, list) or not value
                or any(not isinstance(item, str) or not item.strip() or len(item) > 2000 for item in value)):
            raise Host2GateError("HOST2_" + field.upper() + "_REQUIRED")
    files = manifest.get("files")
    if not isinstance(files, list) or not 1 <= len(files) <= MAX_FILES:
        raise Host2GateError("HOST2_FILE_MANIFEST_INVALID")
    paths = []
    observed = []
    for item in files:
        if not isinstance(item, dict):
            raise Host2GateError("HOST2_FILE_ENTRY_INVALID")
        path = item.get("path")
        expected_blob = item.get("source_blob")
        _safe_path(path, task_id)
        if not isinstance(expected_blob, str) or not re.fullmatch(r"[0-9a-f]{40}", expected_blob):
            raise Host2GateError("HOST2_SOURCE_BLOB_SHA_INVALID")
        paths.append(path)
    if len(set(paths)) != len(paths):
        raise Host2GateError("HOST2_DUPLICATE_FILE_PATH")
    if sorted(changed_paths) != sorted(paths):
        raise Host2GateError("HOST2_CHANGED_PATH_SET_MISMATCH")
    head_sha = head.get("sha")
    base_sha = base.get("sha")
    if not re.fullmatch(r"[0-9a-f]{40}", head_sha or "") or not re.fullmatch(r"[0-9a-f]{40}", base_sha or ""):
        raise Host2GateError("HOST2_HEAD_OR_BASE_SHA_INVALID")
    for item in files:
        path = item["path"]
        actual_blob = blob_lookup(path)
        if actual_blob != item["source_blob"]:
            raise Host2GateError("HOST2_DESTINATION_BLOB_SHA_MISMATCH:" + path)
        raw = content_lookup(path)
        if not isinstance(raw, bytes) or len(raw) > 1_000_000:
            raise Host2GateError("HOST2_FILE_SIZE_OR_TYPE_INVALID")
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise Host2GateError("HOST2_FILE_NOT_UTF8") from exc
        if any(pattern.search(text) for pattern in SECRET_PATTERNS):
            raise Host2GateError("HOST2_SECRET_PATTERN_DETECTED")
        observed.append({"path": path, "blob_sha": actual_blob})
    return {
        "schema_version": 1,
        "status": "HOST2_SUBMISSION_STRUCTURALLY_VALIDATED",
        "project_root": "POINT-0/GOLDEN",
        "queue": "NEXT-051",
        "connection_id": CONNECTION_ID,
        "task_id": task_id,
        "fork_repository": head_repo,
        "base_repository": base_repo,
        "head_sha": head_sha,
        "base_sha": base_sha,
        "files": observed,
        "tests": manifest["tests"],
        "evidence": manifest["evidence"],
        "limitations": manifest["limitations"],
        "promotion_request": "REVIEW_ONLY",
        "owner_approval": "NOT_GRANTED",
        "automatic_merge": False,
        "private_access": False,
        "manifest_sha256": hashlib.sha256(raw_manifest.encode("utf-8")).hexdigest(),
    }


def _git_output(*args: str) -> bytes:
    return subprocess.check_output(["git", *args], stderr=subprocess.STDOUT)


def main() -> int:
    try:
        with open(os.environ["GITHUB_EVENT_PATH"], "r", encoding="utf-8") as handle:
            event = json.load(handle)
        pr = event["pull_request"]
        with open("HOST-002/authorized-tasks.json", "r", encoding="utf-8") as handle:
            task_policy = json.load(handle)
        authorized_task_ids = task_policy.get("authorized_task_ids") if isinstance(task_policy, dict) else None
        if (not isinstance(task_policy, dict) or task_policy.get("schema_version") != 1
                or not isinstance(authorized_task_ids, list)
                or any(not isinstance(item, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{2,40}", item)
                       for item in authorized_task_ids)
                or len(set(authorized_task_ids)) != len(authorized_task_ids)):
            raise Host2GateError("HOST2_OWNER_TASK_POLICY_INVALID")
        head_sha = pr["head"]["sha"]
        base_sha = pr["base"]["sha"]
        head_repo = pr["head"]["repo"]["full_name"]
        if _git_output("rev-parse", "HEAD").decode().strip() != base_sha:
            raise Host2GateError("VERIFIER_NOT_PINNED_TO_COPY3_BASE_SHA")
        fork_url = "https://github.com/" + head_repo + ".git"
        _git_output("fetch", "--no-tags", "--depth=1", fork_url, head_sha)
        _git_output("cat-file", "-e", head_sha + "^{commit}")
        changed = _git_output("diff", "--name-only", base_sha, head_sha).decode().splitlines()

        def blob_lookup(path: str) -> str:
            return _git_output("rev-parse", head_sha + ":" + path).decode().strip()

        def content_lookup(path: str) -> bytes:
            return _git_output("show", head_sha + ":" + path)

        receipt = validate_host2_submission(
            event, changed, blob_lookup, content_lookup, set(authorized_task_ids)
        )
        print(json.dumps(receipt, sort_keys=True, separators=(",", ":"), ensure_ascii=False))
        return 0
    except Exception as exc:
        print("HOST2_GATE_FAILED:" + str(exc).splitlines()[0], file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
