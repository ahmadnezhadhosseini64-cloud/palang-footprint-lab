"""Deterministic, simulation-only model for pin/follow and open-gate governance.

This module deliberately does not call GitHub, dispatch work, transmit messages,
change repository refs, acknowledge deliveries, or promote/close project gates.
"""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import re
from typing import Iterable, Mapping

CANONICAL_ROOT = "POINT-0/GOLDEN"
CANONICAL_CHAIN = "POINT-0/GOLDEN → CURRENT-145 → NEXT-051 → existing GPR"
CANONICAL_QUEUE = "NEXT-051"
CONNECTION_ID = "PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001"
ANCHOR_ID = "PALANG-0.0-PIN-FOLLOW-OPEN-GATES-20261204-001"

RELATIONS = {"NEW", "CORRECTION", "SUPERSEDES", "DUPLICATE"}
OWNER_DECISIONS = {"PENDING", "ACCEPT", "REJECT", "HOLD"}


@dataclass(frozen=True)
class ReferencePin:
    pin_id: str
    source_repo: str
    source_ref: str
    source_commit_sha: str
    source_path: str
    content_sha256: str
    immutable: bool = True


@dataclass(frozen=True)
class FollowRevision:
    revision_id: str
    content: str
    content_sha256: str


@dataclass(frozen=True)
class FollowRecord:
    event_id: str
    pin_id: str
    parent_receipt_id: str
    relation: str
    target_task_id: str | None
    queue_id: str
    connection_id: str
    revisions: tuple[FollowRevision, ...]
    creates_new_task: bool


def _valid_sha(value: str) -> bool:
    return bool(re.fullmatch(r"[0-9a-f]{40}", value or ""))


def digest_text(content: str) -> str:
    if not isinstance(content, str):
        raise TypeError("content must be a string")
    return sha256(content.encode("utf-8")).hexdigest()


def pin_reference(*, pin_id: str, source_repo: str, source_ref: str,
                  source_commit_sha: str, source_path: str, content: str) -> ReferencePin:
    """Pin one exact source snapshot. Updates must create a new pin/version."""
    required = (pin_id, source_repo, source_ref, source_path)
    if not all(isinstance(v, str) and v.strip() for v in required):
        raise ValueError("pin identity, source repo/ref and path are required")
    if not _valid_sha(source_commit_sha):
        raise ValueError("source_commit_sha must be a full 40-character Git SHA")
    return ReferencePin(pin_id, source_repo, source_ref, source_commit_sha,
                        source_path, digest_text(content), True)


def follow_instruction(*, event_id: str, pin: ReferencePin,
                        parent_receipt_id: str, relation: str,
                        target_task_id: str | None, content: str,
                        revision_id: str) -> FollowRecord:
    """Create a linked follow event without creating a second root/queue."""
    if not event_id.strip() or not parent_receipt_id.strip() or not revision_id.strip():
        raise ValueError("event, parent receipt and revision IDs are required")
    if relation not in RELATIONS:
        raise ValueError("unsupported relation")
    if relation in {"CORRECTION", "SUPERSEDES"} and not (target_task_id or "").strip():
        raise ValueError("correction/supersession must target an existing task")
    if relation == "DUPLICATE" and not (target_task_id or "").strip():
        raise ValueError("duplicate must link to the original task/event")
    revision = FollowRevision(revision_id, content, digest_text(content))
    return FollowRecord(
        event_id=event_id, pin_id=pin.pin_id, parent_receipt_id=parent_receipt_id,
        relation=relation, target_task_id=target_task_id, queue_id=CANONICAL_QUEUE,
        connection_id=CONNECTION_ID, revisions=(revision,),
        creates_new_task=(relation == "NEW"),
    )


def append_revision(record: FollowRecord, *, revision_id: str, content: str) -> FollowRecord:
    """Append a new immutable revision; never edits or replaces prior revision."""
    if record.relation not in {"CORRECTION", "SUPERSEDES"}:
        raise ValueError("only correction/supersession records accept task revisions")
    if not revision_id.strip() or any(r.revision_id == revision_id for r in record.revisions):
        raise ValueError("revision ID must be nonempty and unique")
    revision = FollowRevision(revision_id, content, digest_text(content))
    return FollowRecord(**{**record.__dict__, "revisions": record.revisions + (revision,)})


def evaluate_closure(*, proof_level: str, source_sha: str | None,
                     test_sha: str | None, clean_workspace_sha: str | None,
                     independent_readback: bool, owner_decision: str) -> tuple[str, tuple[str, ...]]:
    """Fail closed: simulation/CI alone cannot close a project obligation."""
    if owner_decision not in OWNER_DECISIONS:
        raise ValueError("invalid owner decision")
    missing: list[str] = []
    if proof_level != "LIVE":
        missing.append("LIVE_EXECUTION_PROOF")
    if not _valid_sha(source_sha or ""):
        missing.append("EXACT_SOURCE_SHA")
    if test_sha != source_sha or not _valid_sha(test_sha or ""):
        missing.append("TEST_SHA_MUST_MATCH_SOURCE")
    if clean_workspace_sha != source_sha or not _valid_sha(clean_workspace_sha or ""):
        missing.append("CLEAN_WORKSPACE_SHA_MUST_MATCH_SOURCE")
    if not independent_readback:
        missing.append("INDEPENDENT_READBACK")
    if owner_decision != "ACCEPT":
        missing.append("OWNER_ACCEPTANCE")
    return ("CLOSED" if not missing else "OPEN", tuple(missing))


OPEN_GATES: tuple[Mapping[str, str], ...] = (
    {"id": "GATE-OWNER-CAPTURE", "name": "Native owner-message capture", "status": "OPEN", "why": "A user message can be relayed into the project; always-on native ChatGPT capture is not proven.", "next_proof": "Prove an authenticated native capture, parent receipt and independent read-back."},
    {"id": "GATE-LIVE-OUT-IN", "name": "Live GPR/CL OUT-IN transport and receiver ACK", "status": "OPEN", "why": "The live receiver transport step was skipped; no transfer PASS is established.", "next_proof": "Run an owner-authorized live transfer and independently read back the receiver receipt."},
    {"id": "GATE-OUT-07", "name": "Historical OUT-07 delivery", "status": "OPEN", "why": "SENT / DELIVERY_UNKNOWN is not ACK and must not be upgraded by inference.", "next_proof": "Resolve the exact delivery ID and payload digest with an independently verifiable receiver ACK or retain UNKNOWN."},
    {"id": "GATE-HOST-002", "name": "Independent HOST-002 cold-start recovery", "status": "OPEN", "why": "A genuinely independent host has not completed a fresh recovery/read-back.", "next_proof": "Run a clean, independent host recovery against exact source SHAs and receipts."},
    {"id": "GATE-MAIN-AUDIT-ARTIFACT", "name": "MAIN Living Architecture Audit artifact", "status": "OPEN", "why": "The prior audit did not reach PASS because artifact upload/read-back was blocked by storage quota.", "next_proof": "Rerun the exact-head audit, publish the artifact and read it back."},
    {"id": "GATE-FOUR-REPO-DEFAULTS", "name": "Four-repository default-branch reconciliation", "status": "OPEN", "why": "Proposal-branch copies/read-backs do not prove default-branch synchronization; role-specific charters require additive reconciliation.", "next_proof": "Compare exact blobs and refs, reconcile differences, then obtain each required owner/reviewer decision."},
    {"id": "GATE-COPY3-REVIEW", "name": "Copy3 selected candidate review", "status": "OPEN", "why": "The current Copy3 selected candidate still requires an independent approving review on its current head.", "next_proof": "Obtain a genuine write-authorized review, then re-fetch and validate the reviewed SHA."},
    {"id": "GATE-PRODUCTION-GPR", "name": "Production GPR / shared ON", "status": "OPEN", "why": "Production remains OFF; simulation, branch tests and documentation are not production activation.", "next_proof": "Keep OFF until owner authorization and every exact-scope runtime safety gate passes."},
)


def build_owner_package(*, pin: ReferencePin, follow: FollowRecord,
                        proposal_pr: str, proposal_head_sha: str,
                        additional_open_gates: Iterable[Mapping[str, str]] = OPEN_GATES) -> dict:
    """Build a review packet. It is not a delivery ACK or an owner decision."""
    if not _valid_sha(proposal_head_sha):
        raise ValueError("proposal_head_sha must be a full Git SHA")
    gates = [dict(g) for g in additional_open_gates]
    return {
        "package_id": "OWNER-PACKAGE-PIN-FOLLOW-OPEN-GATES-20261204-001",
        "owner": "احمد نژادحسینی", "owner_decision": "PENDING",
        "canonical_root": CANONICAL_ROOT, "canonical_chain": CANONICAL_CHAIN,
        "queue_id": CANONICAL_QUEUE, "connection_id": CONNECTION_ID, "anchor_id": ANCHOR_ID,
        "source_pin": {"pin_id": pin.pin_id, "repo": pin.source_repo, "ref": pin.source_ref,
            "commit_sha": pin.source_commit_sha, "path": pin.source_path,
            "content_sha256": pin.content_sha256, "immutable": pin.immutable},
        "follow": {"event_id": follow.event_id, "parent_receipt_id": follow.parent_receipt_id,
            "relation": follow.relation, "target_task_id": follow.target_task_id,
            "queue_id": follow.queue_id, "connection_id": follow.connection_id,
            "revision_ids": [r.revision_id for r in follow.revisions],
            "revision_sha256": [r.content_sha256 for r in follow.revisions],
            "creates_new_task": follow.creates_new_task},
        "copy3_proposal": {"pr": proposal_pr, "head_sha": proposal_head_sha},
        "simulation_status": "SIMULATION_ONLY", "production": "OFF",
        "merge_promotion": "OFF", "delivery_ack": "NOT_ESTABLISHED",
        "open_gate_count": len(gates), "open_gates": gates,
        "closure_rule": "No gate closes on simulation, CI, SENT, or document presence alone; require live exact-SHA proof, clean-workspace SHA match, independent read-back, and explicit owner acceptance.",
        "next_route": ["OWNER_REVIEW", "PRIVATE_RAHM_COPY2_TRIAGE", "SANITIZED_MASTER_MIRROR", "MAIN_OWNER_APPROVAL"],
    }


def evaluate_artifact_publication(*, audit_head_sha: str, artifact_head_sha: str | None,
                                  upload_succeeded: bool, artifact_id: str | None,
                                  artifact_size_bytes: int | None,
                                  downloaded_sha256: str | None,
                                  expected_sha256: str | None) -> tuple[str, tuple[str, ...]]:
    """Fail closed unless an exact-head audit artifact is uploaded and read back.

    This is an offline simulation of the GitHub Actions artifact evidence gate.
    It does not call GitHub or prove that any real artifact exists.
    """
    missing: list[str] = []
    if not _valid_sha(audit_head_sha or ""):
        missing.append("AUDIT_HEAD_SHA_INVALID")
    if artifact_head_sha != audit_head_sha or not _valid_sha(artifact_head_sha or ""):
        missing.append("ARTIFACT_HEAD_MISMATCH")
    if not upload_succeeded:
        missing.append("ARTIFACT_UPLOAD_FAILED")
    if not (isinstance(artifact_id, str) and artifact_id.strip()):
        missing.append("ARTIFACT_ID_MISSING")
    if not (isinstance(artifact_size_bytes, int) and artifact_size_bytes > 0):
        missing.append("ARTIFACT_EMPTY_OR_MISSING")
    if not (isinstance(downloaded_sha256, str) and re.fullmatch(r"[0-9a-f]{64}", downloaded_sha256)):
        missing.append("ARTIFACT_READBACK_MISSING")
    if not (isinstance(expected_sha256, str) and re.fullmatch(r"[0-9a-f]{64}", expected_sha256)):
        missing.append("EXPECTED_ARTIFACT_DIGEST_INVALID")
    elif downloaded_sha256 != expected_sha256:
        missing.append("ARTIFACT_DIGEST_MISMATCH")
    return ("PUBLISHED_AND_READBACK_VERIFIED" if not missing else "OPEN", tuple(missing))


# Seven-switch owner decision surface. ON means bounded permission only.
# OFF means the operation is not authorized; every underlying proof gate remains open.
OWNER_DECISION_SWITCHES: tuple[Mapping[str, str], ...] = (
    {"id": "SW-01", "name": "Owner ↔ Palang-Yaar continuity", "state": "ON",
     "scope": "Continue the same existing root/task/queue/connection; no new parallel lineage."},
    {"id": "SW-02", "name": "Palang Eye observation", "state": "ON",
     "scope": "Source-bound manual observation of exact heads, runs, receipts and open gates; no background claim."},
    {"id": "SW-03", "name": "Palang Hunter repository excavation", "state": "ON",
     "scope": "Read/search/compare existing sources and hashes before proposing repair; no duplicate IDs."},
    {"id": "SW-04", "name": "Read-only MAIN audit and reconciliation", "state": "ON",
     "scope": "Read-only checks, diagnostics and evidence collection on authorized proposal lanes."},
    {"id": "SW-05", "name": "Isolated simulation and tests", "state": "ON",
     "scope": "Copy3/offline simulation and exact-head tests only; simulation cannot close project gates."},
    {"id": "SW-06", "name": "Live Copy2 correction-002 application / GPR OUT-IN / receiver ACK",
     "state": "OFF",
     "scope": "No live dispatch or transfer until separately proven with exact source/destination receipts and independent receiver read-back."},
    {"id": "SW-07", "name": "Owner-approved merge of exact reviewed proposal heads",
     "state": "ON",
     "scope": "Merge only exact owner-approved PR heads after repository-required independent review, passing checks and unchanged-head verification. PROMOTION=OFF; HOST_ADMISSION=OFF; PRODUCTION=OFF."},
)


def validate_owner_decision_switches(
    switches: Iterable[Mapping[str, str]] = OWNER_DECISION_SWITCHES,
) -> tuple[str, ...]:
    """Validate the seven bounded owner switches; reject unsafe ON transitions."""
    items = tuple(dict(item) for item in switches)
    ids = tuple(item.get("id", "") for item in items)
    if len(items) != 7 or len(set(ids)) != 7 or any(not value for value in ids):
        raise ValueError("owner decision surface must contain exactly seven unique switch IDs")
    if any(item.get("state") not in {"ON", "OFF"} for item in items):
        raise ValueError("each owner switch must be explicitly ON or OFF")
    if items[5]["state"] != "OFF":
        raise ValueError("live Copy2/GPR/receiver-ACK switch must remain OFF")
    if items[6]["state"] != "ON":
        raise ValueError("the explicitly owner-approved merge-only switch must be ON")
    merge_scope = items[6].get("scope", "")
    for boundary in ("PROMOTION=OFF", "HOST_ADMISSION=OFF", "PRODUCTION=OFF"):
        if boundary not in merge_scope:
            raise ValueError(f"merge-only switch must retain {boundary}")
    return ids



def evaluate_merge_readiness(*, owner_approved: bool, pr_open: bool, draft: bool,
                             mergeable_state: str, exact_head_match: bool,
                             required_checks_pass: bool,
                             independent_review_satisfied: bool) -> tuple[str, tuple[str, ...]]:
    """Owner approval authorizes merge intent, never bypasses GitHub's review/check gates."""
    missing: list[str] = []
    if not owner_approved:
        missing.append("OWNER_MERGE_APPROVAL")
    if not pr_open:
        missing.append("PR_NOT_OPEN")
    if draft:
        missing.append("PR_STILL_DRAFT")
    if mergeable_state != "clean":
        missing.append("GITHUB_MERGEABLE_STATE_NOT_CLEAN")
    if not exact_head_match:
        missing.append("APPROVED_HEAD_MOVED_OR_MISMATCHED")
    if not required_checks_pass:
        missing.append("REQUIRED_CHECKS_NOT_PASS")
    if not independent_review_satisfied:
        missing.append("REQUIRED_INDEPENDENT_REVIEW_MISSING")
    return ("MERGE_ALLOWED" if not missing else "BLOCKED", tuple(missing))


def evaluate_artifact_gate(*, upload_succeeded: bool, artifact_present: bool,
                           independent_readback: bool) -> tuple[str, tuple[str, ...]]:
    """Artifact gate passes only after publication and independent destination read-back."""
    missing: list[str] = []
    if not upload_succeeded:
        missing.append("ARTIFACT_UPLOAD")
    if not artifact_present:
        missing.append("ARTIFACT_NOT_PUBLISHED")
    if not independent_readback:
        missing.append("INDEPENDENT_ARTIFACT_READBACK")
    return ("PASS" if not missing else "OPEN", tuple(missing))
