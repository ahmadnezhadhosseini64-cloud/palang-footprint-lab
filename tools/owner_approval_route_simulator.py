"""Deterministic, side-effect-free simulation of Copy3 -> Palang -> MASTER -> MAIN.

This is a proposal-lane model only. It never writes to other repositories, creates
GitHub PRs, persists private payloads, merges, promotes, or enables production.
"""
from __future__ import annotations

import hashlib
import json
import re
from typing import Any

CONNECTION_ID = "PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001"
ROOT_CHAIN = "POINT-0/GOLDEN -> CURRENT-145 -> sole NEXT-051 -> existing GPR"
OWNER = "احمد نژادحسینی"
ALLOWED_RELATIONS = {"NEW", "CORRECTION", "SUPERSEDES", "DUPLICATE"}
ALLOWED_TRIAGE = {"GOOD_CANDIDATE", "BAD_OR_UNSAFE", "NOT_DOABLE_YET", "DUPLICATE", "UNKNOWN"}
SHA40 = re.compile(r"^[0-9a-f]{40}$")


def _sha(value: str) -> bool:
    return bool(SHA40.fullmatch(value or ""))


def _digest(value: Any) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def simulate_route(
    *,
    source_pr: int,
    source_head_sha: str,
    relation: str,
    triage: str,
    task_id: str,
    event_id: str,
    parent_task_id: str | None,
    parent_receipt_digest: str | None,
    private_ledger_readback_verified: bool,
    master_sanitized_readback_verified: bool,
    main_pr: int,
    main_head_sha: str,
    contains_private_payload: bool = False,
    connection_id: str = CONNECTION_ID,
) -> dict[str, Any]:
    """Simulate a bounded proposal route and stop at the owner-approval gate."""
    if connection_id != CONNECTION_ID:
        return {"status": "BLOCKED_PARALLEL_OR_UNKNOWN_CONNECTION", "reason": "Existing Connection ID is immutable."}
    if not _sha(source_head_sha) or not _sha(main_head_sha):
        return {"status": "BLOCKED_INVALID_EXACT_HEAD", "reason": "Both source and MAIN candidate must bind to full 40-character SHAs."}
    if source_pr < 1 or main_pr < 1 or not task_id or not event_id:
        return {"status": "BLOCKED_MISSING_IDENTITY", "reason": "PR, task and event identities are required."}
    if relation not in ALLOWED_RELATIONS or triage not in ALLOWED_TRIAGE:
        return {"status": "BLOCKED_UNKNOWN_CLASSIFICATION", "reason": "Relation or triage value is outside the declared vocabulary."}
    if relation in {"CORRECTION", "SUPERSEDES"} and (not parent_task_id or parent_task_id != task_id or not parent_receipt_digest):
        return {"status": "BLOCKED_CORRECTION_WITHOUT_PARENT", "reason": "A correction must append to the existing task with its parent receipt; no new task is allowed."}
    if contains_private_payload:
        return {"status": "BLOCKED_PRIVATE_DATA_LEAK", "reason": "Raw owner content and private receipts must remain in RAHM; only sanitized evidence may cross public lanes."}
    if not private_ledger_readback_verified:
        return {"status": "HOLD_PRIVATE_LEDGER_READBACK", "reason": "Do not move forward without verified private RAHM append/read-back."}
    if not master_sanitized_readback_verified:
        return {"status": "HOLD_MASTER_SANITIZED_READBACK", "reason": "Do not submit an owner packet before sanitized MASTER mirror read-back."}

    route = {
        "root_chain": ROOT_CHAIN,
        "connection_id": CONNECTION_ID,
        "source": {"lane": "COPY3", "pr": source_pr, "head_sha": source_head_sha},
        "private_triage": {"lane": "RAHM/Copy2", "readback_verified": True, "raw_payload_exported": False},
        "master_mirror": {"lane": "MASTER", "sanitized_readback_verified": True, "raw_payload_exported": False},
        "owner_target": {"lane": "MAIN", "pr": main_pr, "head_sha": main_head_sha},
        "task": {"task_id": task_id, "relation": relation, "event_id": event_id,
                 "parent_task_id": parent_task_id, "parent_receipt_digest": parent_receipt_digest},
        "triage": triage,
        "new_root_created": False,
        "new_queue_created": False,
        "new_connection_created": False,
        "new_task_created_for_correction": False,
        "owner_approval": "PENDING",
        "merge": "OFF",
        "promotion": "OFF",
        "production": "OFF",
    }
    return {
        "status": "OWNER_APPROVAL_PENDING",
        "route": route,
        "sanitized_evidence_sha256": _digest(route),
        "next_actor": OWNER,
        "next_required_action": "Review this exact MAIN PR head; approve or request changes explicitly.",
        "not_proven": [
            "automatic Copy3 webhook dispatch",
            "direct native ChatGPT message interception",
            "owner-device delivery or ACK",
            "live GPR/CL transport",
            "independent HOST-002 recovery",
            "MAIN merge, promotion, or production activation",
        ],
    }


def simulate_owner_decision(package: dict[str, Any], *, actor: str, decision: str, reviewed_main_head_sha: str) -> dict[str, Any]:
    """Model the final owner gate without performing any GitHub merge or promotion."""
    if package.get("status") != "OWNER_APPROVAL_PENDING":
        return {"status": "BLOCKED_PACKAGE_NOT_PENDING"}
    route = package.get("route", {})
    target = route.get("owner_target", {})
    if actor != OWNER:
        return {"status": "BLOCKED_NOT_OWNER"}
    if not _sha(reviewed_main_head_sha) or reviewed_main_head_sha != target.get("head_sha"):
        return {"status": "BLOCKED_HEAD_MISMATCH"}
    if decision == "APPROVE":
        return {
            "status": "OWNER_APPROVED_CANDIDATE_ONLY",
            "reviewed_main_head_sha": reviewed_main_head_sha,
            "merge": "OFF",
            "promotion": "OFF",
            "production": "OFF",
            "note": "Approval in this simulator does not merge, promote, or activate production.",
        }
    if decision == "REQUEST_CHANGES":
        return {
            "status": "RETURNED_FOR_REVISION",
            "reviewed_main_head_sha": reviewed_main_head_sha,
            "same_task_required": True,
            "history_policy": "APPEND_ONLY_NO_OVERWRITE",
            "merge": "OFF",
            "promotion": "OFF",
            "production": "OFF",
        }
    return {"status": "BLOCKED_UNKNOWN_OWNER_DECISION"}
