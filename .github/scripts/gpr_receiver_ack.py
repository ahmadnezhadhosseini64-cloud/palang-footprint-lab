"""Independent destination-side verifier for GPR candidate pull requests.

The same sanitized verifier can run in all four repositories. It identifies
repositories by owner-assigned role numbers, never by exposing private repo names.
It reads Git objects only and never executes pull-request code.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from typing import Callable

OWNER_LOGIN = "ahmadnezhadhosseini64-cloud"
CONNECTION_ID = "PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001"
OUT_EDGES = {(4, 3), (3, 2), (2, 1)}
IN_EDGES = {(1, 2), (2, 3), (3, 4)}
SAFE_PAYLOADS = {"SANITIZED_IDEA", "SANITIZED_RESULT", "SANITIZED_EVIDENCE", "REDACTED_RECEIPT"}
MANIFEST_MARKER = "PALANG-GPR-TRANSFER-MANIFEST-V1"
ACK_MARKER = "PALANG-GPR-RECEIVER-ACK-V1"
SECRET_PATTERNS = (
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"),
    re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b"),
    re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_-]{20,}\b"),
    re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/-]{24,}"),
)


class ReceiverAckError(ValueError):
    pass


def _safe_path(path: str) -> None:
    if (not isinstance(path, str) or not path or path.startswith("/")
            or "\\" in path or "%" in path or "//" in path):
        raise ReceiverAckError("INVALID_TRANSFER_PATH")
    parts = path.split("/")
    if any(part in ("", ".", "..", ".git") for part in parts):
        raise ReceiverAckError("INVALID_TRANSFER_PATH")
    lower = path.lower()
    if "rahm" in lower or any(part.startswith(".env") for part in parts):
        raise ReceiverAckError("PRIVATE_OR_SECRET_PATH_FORBIDDEN")
    if any(part in ("secret", "secrets", "credentials") for part in lower.split("/")):
        raise ReceiverAckError("PRIVATE_OR_SECRET_PATH_FORBIDDEN")
    if lower.endswith((".pem", ".key", ".p12", ".pfx")):
        raise ReceiverAckError("PRIVATE_OR_SECRET_PATH_FORBIDDEN")


def _manifest_from_body(body: str) -> tuple[dict, str]:
    if not isinstance(body, str):
        raise ReceiverAckError("PR_BODY_MISSING")
    lines = body.splitlines()
    try:
        index = lines.index(MANIFEST_MARKER)
        raw = lines[index + 1]
    except (ValueError, IndexError) as exc:
        raise ReceiverAckError("GPR_TRANSFER_MANIFEST_MISSING") from exc
    try:
        manifest = json.loads(raw)
    except (TypeError, ValueError) as exc:
        raise ReceiverAckError("GPR_TRANSFER_MANIFEST_INVALID_JSON") from exc
    if not isinstance(manifest, dict):
        raise ReceiverAckError("GPR_TRANSFER_MANIFEST_NOT_OBJECT")
    return manifest, raw


def build_receiver_ack(
    event: dict,
    blob_lookup: Callable[[str], str],
    content_lookup: Callable[[str], bytes],
    changed_paths: list[str],
    destination_role: int,
) -> dict:
    if not isinstance(event, dict):
        raise ReceiverAckError("GITHUB_EVENT_INVALID")
    pr = event.get("pull_request")
    repository = event.get("repository", {}).get("full_name")
    if not isinstance(pr, dict) or not isinstance(repository, str):
        raise ReceiverAckError("PULL_REQUEST_CONTEXT_MISSING")
    head = pr.get("head", {})
    base = pr.get("base", {})
    if head.get("repo", {}).get("full_name") != repository:
        raise ReceiverAckError("CROSS_REPOSITORY_HEAD_NOT_ALLOWED")
    if pr.get("user", {}).get("login") != OWNER_LOGIN:
        raise ReceiverAckError("PR_AUTHOR_NOT_OWNER")
    manifest, raw_manifest = _manifest_from_body(pr.get("body", ""))
    direction = manifest.get("direction")
    if direction == "OUT":
        allowed_edges = OUT_EDGES
        branch_prefix = "palang-gpr/out/"
    elif direction == "IN":
        allowed_edges = IN_EDGES
        branch_prefix = "palang-gpr/in/"
    else:
        raise ReceiverAckError("INVALID_DIRECTION")
    if manifest.get("schema_version") != 1:
        raise ReceiverAckError("MANIFEST_SCHEMA_VERSION_INVALID")
    source_role = manifest.get("source_role")
    manifest_destination_role = manifest.get("destination_role")
    if isinstance(source_role, bool) or not isinstance(source_role, int):
        raise ReceiverAckError("SOURCE_ROLE_INVALID")
    if isinstance(destination_role, bool) or not isinstance(destination_role, int):
        raise ReceiverAckError("DESTINATION_ROLE_INVALID")
    if isinstance(manifest_destination_role, bool) or not isinstance(manifest_destination_role, int):
        raise ReceiverAckError("MANIFEST_DESTINATION_ROLE_INVALID")
    if (source_role, destination_role) not in allowed_edges:
        raise ReceiverAckError("NON_ADJACENT_REPOSITORY_HOP")
    if manifest_destination_role != destination_role:
        raise ReceiverAckError("DESTINATION_ROLE_MISMATCH")
    if manifest.get("destination_repo") != repository:
        raise ReceiverAckError("DESTINATION_REPOSITORY_MISMATCH")
    if manifest.get("connection_id") != CONNECTION_ID:
        raise ReceiverAckError("CONNECTION_ID_MISMATCH")
    task_id = manifest.get("task_id")
    if not isinstance(task_id, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{2,40}", task_id):
        raise ReceiverAckError("INVALID_TASK_ID")
    if manifest.get("payload_class") not in SAFE_PAYLOADS:
        raise ReceiverAckError("PAYLOAD_CLASS_NOT_ALLOWLISTED")
    expected_branch = branch_prefix + task_id
    if head.get("ref") != expected_branch:
        raise ReceiverAckError("DESTINATION_BRANCH_MISMATCH")
    if base.get("ref") != "main" or base.get("ref") != manifest.get("destination_base"):
        raise ReceiverAckError("DESTINATION_BASE_NOT_ALLOWLISTED")
    if head.get("sha") != manifest.get("destination_head_sha"):
        raise ReceiverAckError("DESTINATION_HEAD_SHA_MISMATCH")
    if base.get("sha") != manifest.get("destination_base_sha"):
        raise ReceiverAckError("DESTINATION_BASE_SHA_MISMATCH")
    if not re.fullmatch(r"[0-9a-f]{40}", manifest.get("destination_base_sha", "")):
        raise ReceiverAckError("INVALID_DESTINATION_BASE_SHA")
    if not re.fullmatch(r"[0-9a-f]{40}", manifest.get("source_sha", "")):
        raise ReceiverAckError("INVALID_SOURCE_SHA")
    if not isinstance(manifest.get("files"), list) or not manifest["files"]:
        raise ReceiverAckError("TRANSFER_FILE_MANIFEST_EMPTY")
    files = manifest["files"]
    paths = []
    observed_files = []
    for item in files:
        if not isinstance(item, dict):
            raise ReceiverAckError("TRANSFER_FILE_ENTRY_INVALID")
        path = item.get("path")
        expected_blob = item.get("source_blob")
        _safe_path(path)
        if not isinstance(expected_blob, str) or not re.fullmatch(r"[0-9a-f]{40}", expected_blob):
            raise ReceiverAckError("TRANSFER_SOURCE_BLOB_SHA_INVALID")
        paths.append(path)
    if len(set(paths)) != len(paths):
        raise ReceiverAckError("DUPLICATE_TRANSFER_PATH")
    if sorted(changed_paths) != sorted(paths):
        raise ReceiverAckError("PULL_REQUEST_CHANGED_PATH_SET_MISMATCH")
    for item in files:
        path = item["path"]
        actual_blob = blob_lookup(path)
        if actual_blob != item["source_blob"]:
            raise ReceiverAckError("DESTINATION_BLOB_SHA_MISMATCH:" + path)
        raw = content_lookup(path)
        if not isinstance(raw, bytes) or len(raw) > 1_000_000:
            raise ReceiverAckError("DESTINATION_FILE_SIZE_OR_TYPE_INVALID")
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ReceiverAckError("DESTINATION_FILE_NOT_UTF8") from exc
        if any(pattern.search(text) for pattern in SECRET_PATTERNS):
            raise ReceiverAckError("DESTINATION_SECRET_PATTERN_DETECTED")
        observed_files.append({"path": path, "destination_blob": actual_blob})
    return {
        "schema_version": 1,
        "connection_id": CONNECTION_ID,
        "task_id": task_id,
        "direction": direction,
        "payload_class": manifest["payload_class"],
        "source_role": source_role,
        "source_sha": manifest["source_sha"],
        "destination_role": destination_role,
        "destination_repo": repository,
        "destination_pr": pr.get("number"),
        "destination_branch": head.get("ref"),
        "destination_head_sha": head.get("sha"),
        "destination_base": base.get("ref"),
        "destination_base_sha": base.get("sha"),
        "files": observed_files,
        "manifest_sha256": hashlib.sha256(raw_manifest.encode("utf-8")).hexdigest(),
        "status": "RECEIVER_ACKNOWLEDGED",
    }


def _git_output(*args: str) -> bytes:
    return subprocess.check_output(["git", *args], stderr=subprocess.STDOUT)


def main() -> int:
    try:
        event_path = os.environ["GITHUB_EVENT_PATH"]
        destination_role = int(os.environ["GPR_DESTINATION_ROLE"])
        with open(event_path, "r", encoding="utf-8") as handle:
            event = json.load(handle)
        pr = event["pull_request"]
        head_sha = pr["head"]["sha"]
        base_sha = pr["base"]["sha"]
        actual_checkout = _git_output("rev-parse", "HEAD").decode().strip()
        if actual_checkout != base_sha:
            raise ReceiverAckError("VERIFIER_CHECKOUT_NOT_PINNED_TO_BASE_SHA")
        _git_output("fetch", "--no-tags", "origin", head_sha)
        _git_output("cat-file", "-e", head_sha + "^{commit}")
        changed = _git_output("diff", "--name-only", base_sha, head_sha).decode().splitlines()

        def blob_lookup(path: str) -> str:
            return _git_output("rev-parse", head_sha + ":" + path).decode().strip()

        def content_lookup(path: str) -> bytes:
            return _git_output("show", head_sha + ":" + path)

        ack = build_receiver_ack(event, blob_lookup, content_lookup, changed, destination_role)
        print(json.dumps(ack, sort_keys=True, separators=(",", ":"), ensure_ascii=False))
        return 0
    except Exception as exc:
        print("GPR_RECEIVER_ACK_FAILED:" + str(exc).splitlines()[0], file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
