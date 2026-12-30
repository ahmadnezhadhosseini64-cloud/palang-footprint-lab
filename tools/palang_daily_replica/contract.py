"""Fail-closed, repository-local receipt contract for Palang's four daily replicas.

This module deliberately does not write to Mother, allocate EVT-0398, or promote
any replica result. It only validates and reconciles independently produced
execution receipts. A separate authorized writer must perform central acceptance.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
import hashlib
import json
import re
import uuid
from typing import Any, Iterable
from zoneinfo import ZoneInfo

ROOT_ID = "POINT-0/GOLDEN"
RETURN_DOCK_ID = "PALANG-GOLDEN-FLOURISHING-OWNER-RETURN-DOCK-20261217-003"
MISSION_ID = "GOLDEN-0.0-UNIVERSAL-DELIVERY-20261203-001"
TASK_ID = "INTAKE-OWNER-DAILY-ENGINE-AUDIT-20261205-001"
QUEUE_ID = "NEXT-051"
CONNECTION_ID = "PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001"
SCHEMA_VERSION = "1.0.0"

REPOSITORY_ROLES = {
    "ahmadnezhadhosseini64-cloud/future-ai-palang-footprint": "MOTHER",
    "ahmadnezhadhosseini64-cloud/palang-footprint": "RAHM",
    "ahmadnezhadhosseini64-cloud/future-ai-palang-footprint-master": "MASTER",
    "ahmadnezhadhosseini64-cloud/palang-footprint-lab": "LAB",
}
STATUSES = {"EXECUTED", "FAILED", "BLOCKED", "PENDING_RECONCILIATION"}
_SHA_RE = re.compile(r"^[0-9a-f]{40}$")
_PHASE_RE = re.compile(r"^([ABC])-(\d{8})$")


class ContractError(ValueError):
    """Invalid or contradictory replica evidence."""


def _aware(value: str, field: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ContractError(f"{field} must be a non-empty aware ISO timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ContractError(f"{field} is not valid ISO-8601") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ContractError(f"{field} must include a UTC offset")
    return parsed.astimezone(timezone.utc)


def phase_parts(phase_id: str) -> tuple[str, date]:
    match = _PHASE_RE.fullmatch(phase_id or "")
    if not match:
        raise ContractError("phase_id must use A|B|C-YYYYMMDD")
    try:
        day = datetime.strptime(match.group(2), "%Y%m%d").date()
    except ValueError as exc:
        raise ContractError("phase_id contains an invalid calendar date") from exc
    return match.group(1), day


def expected_parent_phase(phase_id: str) -> str:
    phase, day = phase_parts(phase_id)
    if phase == "A":
        return f"C-{(day - timedelta(days=1)):%Y%m%d}"
    if phase == "B":
        return f"A-{day:%Y%m%d}"
    return f"B-{day:%Y%m%d}"


def phase_window_key(phase_id: str, parent_receipt_id: str) -> str:
    """Shared logical identity for the same phase window across all replicas."""
    phase_parts(phase_id)
    if not isinstance(parent_receipt_id, str) or not parent_receipt_id.strip():
        raise ContractError("exact parent receipt ID is required")
    material = "\n".join((ROOT_ID, MISSION_ID, TASK_ID, phase_id, parent_receipt_id))
    return hashlib.sha256(material.encode("utf-8")).hexdigest()


def logical_execution_key(repository: str, phase_id: str, source_sha: str,
                          parent_receipt_id: str) -> str:
    if repository not in REPOSITORY_ROLES:
        raise ContractError("repository is not one of the four registered replicas")
    phase_parts(phase_id)
    if not _SHA_RE.fullmatch(source_sha or ""):
        raise ContractError("source_sha must be a full 40-character Git commit SHA")
    if not isinstance(parent_receipt_id, str) or not parent_receipt_id.strip():
        raise ContractError("exact parent receipt ID is required")
    material = "\n".join((ROOT_ID, MISSION_ID, TASK_ID, phase_id, repository,
                            source_sha, parent_receipt_id))
    return hashlib.sha256(material.encode("utf-8")).hexdigest()


def build_receipt(*, repository: str, phase_id: str, source_sha: str,
                  parent_receipt_id: str, status: str,
                  started_at: str, completed_at: str, observed_at: str,
                  execution_id: str | None = None,
                  result_sha256: str | None = None) -> dict[str, Any]:
    """Build a receipt envelope; caller supplies independently observed times."""
    if status not in STATUSES:
        raise ContractError("unsupported execution status")
    started = _aware(started_at, "started_at")
    completed = _aware(completed_at, "completed_at")
    observed = _aware(observed_at, "observed_at")
    if completed < started:
        raise ContractError("completed_at precedes started_at")
    key = logical_execution_key(repository, phase_id, source_sha, parent_receipt_id)
    if result_sha256 is not None and not re.fullmatch(r"[0-9a-f]{64}", result_sha256):
        raise ContractError("result_sha256 must be a lowercase SHA-256 digest")
    tehran = ZoneInfo("Asia/Tehran")
    receipt = {
        "schema_version": SCHEMA_VERSION,
        "root_id": ROOT_ID,
        "return_dock_id": RETURN_DOCK_ID,
        "mission_id": MISSION_ID,
        "task_id": TASK_ID,
        "queue_id": QUEUE_ID,
        "connection_id": CONNECTION_ID,
        "phase_id": phase_id,
        "expected_parent_phase_id": expected_parent_phase(phase_id),
        "parent_receipt_id": parent_receipt_id,
        "repository": repository,
        "repository_role": REPOSITORY_ROLES[repository],
        "execution_id": execution_id or str(uuid.uuid4()),
        "phase_window_key": phase_window_key(phase_id, parent_receipt_id),
        "logical_execution_key": key,
        "source_sha": source_sha,
        "started_at_utc": started.isoformat().replace("+00:00", "Z"),
        "completed_at_utc": completed.isoformat().replace("+00:00", "Z"),
        "started_at_tehran": started.astimezone(tehran).isoformat(),
        "completed_at_tehran": completed.astimezone(tehran).isoformat(),
        "observed_at_utc": observed.isoformat().replace("+00:00", "Z"),
        "observed_at_tehran": observed.astimezone(tehran).isoformat(),
        "status": status,
        "central_acceptance": "NOT_ACCEPTED",
        "reconciliation_state": "PENDING_RECONCILIATION",
    }
    if result_sha256 is not None:
        receipt["result_sha256"] = result_sha256
    return receipt


def validate_receipt(receipt: dict[str, Any]) -> None:
    if not isinstance(receipt, dict):
        raise ContractError("receipt must be an object")
    required = {
        "schema_version", "root_id", "return_dock_id", "mission_id", "task_id",
        "queue_id", "connection_id", "phase_id", "expected_parent_phase_id",
        "parent_receipt_id", "repository", "repository_role", "execution_id",
        "phase_window_key", "logical_execution_key", "source_sha", "started_at_utc", "completed_at_utc",
        "started_at_tehran", "completed_at_tehran", "observed_at_utc",
        "observed_at_tehran", "status", "central_acceptance", "reconciliation_state",
    }
    missing = required - set(receipt)
    if missing:
        raise ContractError("missing receipt fields: " + ", ".join(sorted(missing)))
    if (receipt["schema_version"] != SCHEMA_VERSION or receipt["root_id"] != ROOT_ID
            or receipt["return_dock_id"] != RETURN_DOCK_ID
            or receipt["mission_id"] != MISSION_ID or receipt["task_id"] != TASK_ID
            or receipt["queue_id"] != QUEUE_ID or receipt["connection_id"] != CONNECTION_ID):
        raise ContractError("receipt is bound to a different root, dock, mission, task or queue")
    repository = receipt["repository"]
    if repository not in REPOSITORY_ROLES or receipt["repository_role"] != REPOSITORY_ROLES[repository]:
        raise ContractError("repository identity/role mismatch")
    phase_id = receipt["phase_id"]
    if receipt["expected_parent_phase_id"] != expected_parent_phase(phase_id):
        raise ContractError("daily phase parentage mismatch")
    expected_window_key = phase_window_key(phase_id, receipt["parent_receipt_id"])
    if receipt["phase_window_key"] != expected_window_key:
        raise ContractError("shared phase window key mismatch")
    expected_key = logical_execution_key(repository, phase_id, receipt["source_sha"],
                                         receipt["parent_receipt_id"])
    if receipt["logical_execution_key"] != expected_key:
        raise ContractError("logical execution key mismatch")
    if not isinstance(receipt["execution_id"], str) or not receipt["execution_id"].strip():
        raise ContractError("execution_id is required")
    if receipt["status"] not in STATUSES:
        raise ContractError("invalid execution status")
    if receipt["central_acceptance"] != "NOT_ACCEPTED":
        raise ContractError("replica receipts cannot self-assert central acceptance")
    if receipt["reconciliation_state"] != "PENDING_RECONCILIATION":
        raise ContractError("replica receipts must remain pending central reconciliation")
    started = _aware(receipt["started_at_utc"], "started_at_utc")
    completed = _aware(receipt["completed_at_utc"], "completed_at_utc")
    observed = _aware(receipt["observed_at_utc"], "observed_at_utc")
    tehran = ZoneInfo("Asia/Tehran")
    if receipt["started_at_tehran"] != started.astimezone(tehran).isoformat():
        raise ContractError("started_at_tehran does not match UTC instant")
    if receipt["completed_at_tehran"] != completed.astimezone(tehran).isoformat():
        raise ContractError("completed_at_tehran does not match UTC instant")
    if receipt["observed_at_tehran"] != observed.astimezone(tehran).isoformat():
        raise ContractError("observed_at_tehran does not match UTC instant")
    if completed < started:
        raise ContractError("completed_at_utc precedes started_at_utc")
    if observed < completed:
        raise ContractError("independent observed_at_utc precedes completed_at_utc")
    if "result_sha256" in receipt and not re.fullmatch(r"[0-9a-f]{64}", receipt["result_sha256"] or ""):
        raise ContractError("invalid result_sha256")


def reconcile_receipts(receipts: Iterable[dict[str, Any]]) -> dict[str, Any]:
    """Read-only summary. Never selects a winner or claims central completion.

    Invalid receipts affect the overall gate, but are not attributed to unrelated
    phase groups. Duplicate execution IDs are conflicts because each replica run
    must have its own execution identity, even when the phase window is shared.
    """
    valid: list[dict[str, Any]] = []
    invalid: list[dict[str, str]] = []
    for index, receipt in enumerate(receipts):
        try:
            validate_receipt(receipt)
            valid.append(receipt)
        except (ContractError, TypeError, KeyError) as exc:
            invalid.append({"index": str(index), "reason": str(exc)})

    groups: dict[str, list[dict[str, Any]]] = {}
    for receipt in valid:
        groups.setdefault(receipt["phase_id"], []).append(receipt)

    phase_results: dict[str, Any] = {}
    for phase_id, rows in groups.items():
        by_repo: dict[str, list[dict[str, Any]]] = {}
        for row in rows:
            by_repo.setdefault(row["repository"], []).append(row)

        conflicts = []
        for repo, repo_rows in by_repo.items():
            parents = {r["parent_receipt_id"] for r in repo_rows}
            if len(parents) > 1:
                conflicts.append({"repository": repo, "reason": "PARENT_RECEIPT_CONFLICT"})
            keys = {r["logical_execution_key"] for r in repo_rows}
            if len(keys) > 1:
                conflicts.append({"repository": repo, "reason": "LOGICAL_KEY_CONFLICT"})

        execution_ids: dict[str, list[str]] = {}
        for row in rows:
            execution_ids.setdefault(row["execution_id"], []).append(row["repository"])
        for execution_id, repositories in execution_ids.items():
            if len(repositories) > 1:
                conflicts.append({
                    "repository": "ALL",
                    "reason": "DUPLICATE_EXECUTION_ID",
                    "execution_id": execution_id,
                    "repositories": sorted(repositories),
                })

        window_keys = {r["phase_window_key"] for r in rows}
        if len(window_keys) > 1:
            conflicts.append({"repository": "ALL", "reason": "PHASE_WINDOW_KEY_CONFLICT"})
        all_parents = {r["parent_receipt_id"] for r in rows}
        if len(all_parents) > 1:
            conflicts.append({"repository": "ALL", "reason": "CROSS_REPLICA_PARENT_CONFLICT"})

        state = (
            "CONFLICT_UNRESOLVED" if conflicts
            else "FOUR_REPLICA_EVIDENCE_PRESENT_PENDING_CENTRAL_ACCEPTANCE"
            if len(by_repo) == len(REPOSITORY_ROLES)
            else "PARTIAL_EVIDENCE_PENDING_RECONCILIATION"
        )
        phase_results[phase_id] = {
            "state": state,
            "repositories_present": sorted(by_repo),
            "repositories_missing": sorted(set(REPOSITORY_ROLES) - set(by_repo)),
            "attempt_count": len(rows),
            "conflicts": conflicts,
            "central_acceptance": "NOT_ACCEPTED",
        }

    overall = "CONFLICT_UNRESOLVED" if invalid or any(
        item["state"] == "CONFLICT_UNRESOLVED" for item in phase_results.values()
    ) else ("PENDING_RECONCILIATION" if phase_results else "NO_VALID_EVIDENCE")
    return {
        "root_id": ROOT_ID,
        "return_dock_id": RETURN_DOCK_ID,
        "overall_state": overall,
        "valid_receipt_count": len(valid),
        "invalid_receipt_count": len(invalid),
        "invalid_receipts": invalid,
        "phases": phase_results,
        "central_write_performed": False,
        "evt_0398_allocated": False,
        "reducer_status": "NOT_RUN",
    }

def canonical_json_sha256(value: dict[str, Any]) -> str:
    encoded = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()
