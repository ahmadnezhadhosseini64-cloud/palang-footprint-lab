"""Goal-linked exact IN/OUT continuity on the existing private RAHM ledger.

Uses PLGitHubIntakeLedger's existing private PR #3 comment stream. No new
repository, queue, root, connection, or second persistence store is created.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from typing import Any, Callable
from zoneinfo import ZoneInfo

from pl_intake_runtime import PLGitHubIntakeLedger, PLIntakeLedgerError
from task_engine import validate_intake_time_pair

GOAL = "PALANG-PL-GOAL-V1"
INTERACTION = "PALANG-PL-INTERACTION-V1"
INTERACTION_IN_REVISION = "PALANG-PL-INTERACTION-IN-REVISION-V1"
INTERACTION_AMENDMENT = "PALANG-PL-INTERACTION-DIGEST-AMENDMENT-V1"
INTERACTION_OUT_REVISION = "PALANG-PL-INTERACTION-OUT-REVISION-V1"
OUT_REVISION = INTERACTION_OUT_REVISION
ASSESSMENT = "PALANG-PL-GOAL-ASSESSMENT-V1"
GOAL_STATE = "PALANG-PL-GOAL-STATE-V1"
GOAL_AMENDMENT = "PALANG-PL-GOAL-EXACT-INPUT-AMENDMENT-V1"
DELIVERY = "PALANG-PL-DELIVERY-V1"
DELIVERY_CONTRACT_ID = "PALANG-OUT-DELIVERY-STATE-MACHINE-20261207-001"
DELIVERY_CONTRACT_VERSION = 1
PROJECT_ROOT = "POINT-0/GOLDEN"
PROJECT_QUEUE = "NEXT-051"
CONNECTION_ID = "PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001"
TEHRAN = ZoneInfo("Asia/Tehran")


def _capture_time_pair() -> tuple[str, str]:
    """Capture one aware UTC instant and derive Tehran from that same instant."""
    instant = datetime.now(timezone.utc)
    return (
        instant.isoformat(timespec="microseconds").replace("+00:00", "Z"),
        instant.astimezone(TEHRAN).isoformat(timespec="microseconds"),
    )


def _canonical_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


DELIVERY_TRANSITIONS = {
    "PREPARE": (None, "PREPARED"),
    "SEAL": ("PREPARED", "SEALED"),
    "SEND": ("SEALED", "SENT"),
    "TIMEOUT": ("SENT", "DELIVERY_UNKNOWN"),
    "RETRY": ("DELIVERY_UNKNOWN", "SENT"),
    "ACK": (("SENT", "DELIVERY_UNKNOWN", "ACKED"), "ACKED"),
}

CRITERION_STATES = {"MET", "MISSING", "CONTRADICTED", "UNKNOWN"}
ACCEPTANCE_STATES = {"UNCONFIRMED", "ACCEPTED", "CORRECTION_REQUESTED", "REJECTED"}
BOUND_MARKERS = {
    GOAL, INTERACTION, INTERACTION_IN_REVISION, INTERACTION_AMENDMENT,
    INTERACTION_OUT_REVISION, ASSESSMENT, GOAL_STATE, GOAL_AMENDMENT, DELIVERY,
}
CONTRACT_ANCHOR_FIELDS = (
    "contract_id", "contract_version", "connection_id", "project_root", "queue",
)


def _contract_anchor_digest(marker: str, record: dict[str, Any]) -> str:
    key = record.get("contract_anchor_key")
    payload = {
        "marker": marker,
        "record_key": key,
        "record_identity": record.get("contract_anchor_identity"),
        "contract_id": record.get("contract_id"),
        "contract_version": record.get("contract_version"),
        "connection_id": record.get("connection_id"),
        "project_root": record.get("project_root"),
        "queue": record.get("queue"),
    }
    return digest(_canonical_json(payload))


def _validate_contract_anchor(marker: str, record: dict[str, Any]) -> None:
    if marker not in BOUND_MARKERS or record.get("schema_version", 1) < 2:
        return
    expected = {
        "contract_id": DELIVERY_CONTRACT_ID,
        "contract_version": DELIVERY_CONTRACT_VERSION,
        "connection_id": CONNECTION_ID,
        "project_root": PROJECT_ROOT,
        "queue": PROJECT_QUEUE,
    }
    for field, value in expected.items():
        if record.get(field) != value:
            raise PLIntakeLedgerError(
                f"{marker} contract/version/root/queue/connection anchor mismatch at {field}"
            )
    key = record.get("contract_anchor_key")
    identity = record.get("contract_anchor_identity")
    if (not isinstance(key, str) or not key or record.get(key) != identity):
        raise PLIntakeLedgerError(f"{marker} contract anchor identity mismatch")
    observed = record.get("contract_anchor_sha256")
    if not isinstance(observed, str) or observed != _contract_anchor_digest(marker, record):
        raise PLIntakeLedgerError(f"{marker} contract anchor fingerprint mismatch")


def digest(text: str) -> str:
    if not isinstance(text, str):
        raise PLIntakeLedgerError("message text must be a string")
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _validate_time(utc: str, tehran: str) -> None:
    if utc == "UNKNOWN" and tehran == "UNKNOWN":
        return
    if utc == "UNKNOWN" or tehran == "UNKNOWN":
        raise PLIntakeLedgerError("both event timestamps must be UNKNOWN together")
    try:
        validate_intake_time_pair(utc, tehran)
    except Exception as exc:
        raise PLIntakeLedgerError(f"invalid UTC/Tehran time pair: {exc}") from exc


class GoalInteractionLedger:
    """Typed records within the one existing append-only private RAHM ledger."""

    def __init__(
        self, ledger: PLGitHubIntakeLedger | None = None, *,
        transport_receipt_verifier: Callable[[dict[str, Any]], bool] | None = None,
    ):
        self.ledger = ledger or PLGitHubIntakeLedger()
        if transport_receipt_verifier is not None and not callable(transport_receipt_verifier):
            raise PLIntakeLedgerError("transport_receipt_verifier must be callable")
        # No default verifier exists. In production, SEND/RETRY stay disabled
        # until a real host transport adapter supplies a verifiable receipt.
        self.transport_receipt_verifier = transport_receipt_verifier

    def _append(self, marker: str, key: str, record: dict[str, Any]) -> str:
        if marker in BOUND_MARKERS:
            if not isinstance(record, dict):
                raise PLIntakeLedgerError("typed PL record must be a mapping")
            schema_version = record.get("schema_version", 1)
            if isinstance(schema_version, bool) or not isinstance(schema_version, int):
                raise PLIntakeLedgerError("typed PL record schema_version must be an integer")
            record["schema_version"] = max(2, schema_version)
            expected = {
                "contract_id": DELIVERY_CONTRACT_ID,
                "contract_version": DELIVERY_CONTRACT_VERSION,
                "connection_id": CONNECTION_ID,
                "project_root": PROJECT_ROOT,
                "queue": PROJECT_QUEUE,
            }
            for field, value in expected.items():
                supplied = record.get(field)
                if supplied is not None and supplied != value:
                    raise PLIntakeLedgerError(
                        f"refusing PL write with mismatched contract anchor: {field}"
                    )
                record[field] = value
            if record.get("contract_anchor_key") not in (None, key):
                raise PLIntakeLedgerError("refusing PL write with mismatched contract anchor key")
            if record.get("contract_anchor_identity") not in (None, record.get(key)):
                raise PLIntakeLedgerError("refusing PL write with mismatched contract anchor identity")
            record["contract_anchor_key"] = key
            record["contract_anchor_identity"] = record.get(key)
            fingerprint = _contract_anchor_digest(marker, record)
            supplied_fingerprint = record.get("contract_anchor_sha256")
            if supplied_fingerprint is not None and supplied_fingerprint != fingerprint:
                raise PLIntakeLedgerError("refusing PL write with mismatched contract fingerprint")
            record["contract_anchor_sha256"] = fingerprint

        ref = self.ledger._append(marker, key, record)
        if marker in BOUND_MARKERS:
            observed = self._one(marker, key, str(record.get(key, "")))
            if observed != record:
                raise PLIntakeLedgerError(f"{marker} immediate durable read-back mismatch")
        return ref

    def _all(self, marker: str) -> list[dict[str, Any]]:
        rows = [value for value, _ in self.ledger._records(marker)]
        if marker in BOUND_MARKERS:
            for row in rows:
                _validate_contract_anchor(marker, row)
        return rows

    def _one(self, marker: str, key: str, identity: str) -> dict[str, Any]:
        matches = [r for r in self._all(marker) if r.get(key) == identity]
        if len(matches) != 1:
            raise PLIntakeLedgerError(
                f"expected exactly one {marker} record for {identity}; found {len(matches)}"
            )
        return matches[0]

    def append_goal(
        self, *, goal_id: str, project_id: str, parent_receipt_id: str,
        original_input: str, acceptance_criteria: list[dict[str, str]],
        created_at_utc: str = "UNKNOWN", created_at_tehran: str = "UNKNOWN",
    ) -> str:
        if not all(isinstance(v, str) and v.strip() for v in
                   (goal_id, project_id, parent_receipt_id)):
            raise PLIntakeLedgerError("goal_id, project_id and parent receipt are required")
        if not isinstance(original_input, str) or not original_input:
            raise PLIntakeLedgerError("original input must be exact non-empty text")
        if not isinstance(acceptance_criteria, list) or not acceptance_criteria:
            raise PLIntakeLedgerError("at least one acceptance criterion is required")
        criteria = []
        ids = set()
        for item in acceptance_criteria:
            if not isinstance(item, dict):
                raise PLIntakeLedgerError("criterion must be an object")
            cid, description = item.get("criterion_id"), item.get("description")
            if not isinstance(cid, str) or not cid.strip() or not isinstance(description, str) or not description.strip():
                raise PLIntakeLedgerError("criterion_id and description are required")
            if cid in ids:
                raise PLIntakeLedgerError("criterion IDs must be unique")
            ids.add(cid)
            criteria.append({"criterion_id": cid, "description": description})
        _validate_time(created_at_utc, created_at_tehran)
        record = {
            "schema_version": 1, "project_root": "POINT-0/GOLDEN",
            "queue": "NEXT-051", "goal_id": goal_id, "project_id": project_id,
            "parent_receipt_id": parent_receipt_id,
            "original_input": original_input, "original_input_sha256": digest(original_input),
            "acceptance_criteria": criteria, "initial_state": "OPEN",
            "closure_policy": "CLOSED_REOPENABLE; new evidence or correction may reopen",
            "created_at_utc": created_at_utc, "created_at_tehran": created_at_tehran,
        }
        ref = self._append(GOAL, "goal_id", record)
        if self._one(GOAL, "goal_id", goal_id) != record:
            raise PLIntakeLedgerError("goal exact read-back mismatch")
        return ref

    def read_goal(self, goal_id: str) -> dict[str, Any]:
        record = self._one(GOAL, "goal_id", goal_id)
        amendments = [r for r in self._all(GOAL_AMENDMENT) if r.get("goal_id") == goal_id]
        if amendments:
            latest = amendments[-1]
            exact_text = latest.get("original_input")
            exact_digest = latest.get("original_input_sha256")
            if not isinstance(exact_text, str) or not exact_text or exact_digest != digest(exact_text):
                raise PLIntakeLedgerError("goal exact-input amendment digest mismatch")
            record = dict(record)
            record["original_input"] = exact_text
            record["original_input_sha256"] = exact_digest
            record["original_input_amendment_id"] = latest["amendment_id"]
        elif record.get("original_input_sha256") != digest(record.get("original_input", "")):
            raise PLIntakeLedgerError("goal original input digest mismatch; append an exact-input amendment")
        return record

    def append_goal_exact_input_amendment(
        self, *, goal_id: str, amendment_id: str, original_input: str,
        supersedes_comment_id: str, reason: str,
    ) -> str:
        base = self._one(GOAL, "goal_id", goal_id)
        if not isinstance(original_input, str) or not original_input:
            raise PLIntakeLedgerError("exact original user input is required")
        if not isinstance(supersedes_comment_id, str) or not supersedes_comment_id.strip():
            raise PLIntakeLedgerError("superseded source comment ID is required")
        if not isinstance(reason, str) or not reason.strip():
            raise PLIntakeLedgerError("amendment reason is required")
        amendments = [r for r in self._all(GOAL_AMENDMENT) if r.get("goal_id") == goal_id]
        if amendments:
            last = amendments[-1]
            if last.get("original_input_sha256") == digest(original_input):
                if last.get("original_input") != original_input:
                    raise PLIntakeLedgerError("same input digest but text mismatch")
                return str(last.get("event_ref", "IDEMPOTENT"))
            previous_amendment = last["amendment_id"]
        else:
            previous_amendment = None
        record = {
            "schema_version": 1, "project_root": "POINT-0/GOLDEN",
            "queue": "NEXT-051", "amendment_id": amendment_id,
            "goal_id": goal_id, "supersedes_goal_record": True,
            "supersedes_amendment_id": previous_amendment,
            "supersedes_comment_id": supersedes_comment_id,
            "original_input": original_input,
            "original_input_sha256": digest(original_input),
            "reason": reason,
        }
        ref = self._append(GOAL_AMENDMENT, "amendment_id", record)
        if self._one(GOAL_AMENDMENT, "amendment_id", amendment_id) != record:
            raise PLIntakeLedgerError("exact-input amendment read-back mismatch")
        if self.read_goal(goal_id).get("original_input") != original_input:
            raise PLIntakeLedgerError("canonical goal original input not updated by amendment")
        return ref


    def append_input(
        self, *, goal_id: str, interaction_id: str, turn_index: int,
        input_text: str, previous_interaction_id: str | None = None,
        input_time_utc: str = "UNKNOWN", input_time_tehran: str = "UNKNOWN",
    ) -> str:
        """Persist a user IN immediately, before the assistant OUT exists."""
        goal = self.read_goal(goal_id)
        if not isinstance(turn_index, int) or isinstance(turn_index, bool) or turn_index < 1:
            raise PLIntakeLedgerError("turn_index must be a positive integer")
        if not isinstance(interaction_id, str) or not interaction_id.strip():
            raise PLIntakeLedgerError("interaction_id required")
        if not isinstance(input_text, str) or not input_text:
            raise PLIntakeLedgerError("full user IN text is required")
        _validate_time(input_time_utc, input_time_tehran)
        history = [r for r in self._all(INTERACTION) if r.get("goal_id") == goal_id]
        turns = sorted({r["turn_index"] for r in history})
        expected_turn = max(turns) + 1 if turns else 1
        if turn_index != expected_turn:
            raise PLIntakeLedgerError(f"turn sequence gap: expected {expected_turn}")
        previous = None
        if turns:
            previous_rows = [r for r in history if r["turn_index"] == max(turns)]
            previous = previous_rows[0]["interaction_id"]
        if previous_interaction_id != previous:
            raise PLIntakeLedgerError("previous interaction link mismatch")
        event_id, linked = f"{interaction_id}:IN", f"{interaction_id}:OUT"
        record = {
            "schema_version": 1, "project_root": "POINT-0/GOLDEN", "queue": "NEXT-051",
            "goal_id": goal_id, "project_id": goal["project_id"],
            "interaction_id": interaction_id, "event_id": event_id,
            "turn_index": turn_index, "role": "USER", "linked_event_id": linked,
            "previous_interaction_id": previous_interaction_id,
            "text": input_text, "text_sha256": digest(input_text),
            "event_time_utc": input_time_utc, "event_time_tehran": input_time_tehran,
        }
        ref = self._append(INTERACTION, "event_id", record)
        if self._one(INTERACTION, "event_id", event_id) != record:
            raise PLIntakeLedgerError("standalone IN exact read-back mismatch")
        states = [r for r in self._all(GOAL_STATE) if r.get("goal_id") == goal_id]
        if states and states[-1]["state"] == "CLOSED_REOPENABLE":
            self.set_goal_state(
                state_event_id=f"REOPEN:{interaction_id}", goal_id=goal_id,
                state="REOPENED", decided_by="PALANG_YAAR",
                reason="New user input evidence arrived after a closed stopping point.",
                source_event_id=event_id,
            )
        return ref

    def read_latest_input(self, interaction_id: str) -> dict[str, Any]:
        """Resolve the immutable IN plus any append-only exact-text corrections."""
        base = self._one(INTERACTION, "event_id", f"{interaction_id}:IN")
        if base.get("role") != "USER":
            raise PLIntakeLedgerError("base IN has an invalid role")
        current = dict(base)
        revisions = [r for r in self._all(INTERACTION_IN_REVISION)
                     if r.get("interaction_id") == interaction_id]
        if current.get("text_sha256") != digest(current.get("text", "")) and not revisions:
            raise PLIntakeLedgerError("base IN digest mismatch without a correction revision")
        for revision in revisions:
            if (revision.get("event_id") != current.get("event_id")
                or revision.get("previous_text_sha256") != current.get("text_sha256")
                or revision.get("goal_id") != current.get("goal_id")
                or revision.get("turn_index") != current.get("turn_index")
                or revision.get("role") != "USER"
                or revision.get("text_sha256") != digest(revision.get("text", ""))):
                raise PLIntakeLedgerError("IN revision chain or digest mismatch")
            current = {
                **current,
                "text": revision["text"],
                "text_sha256": revision["text_sha256"],
                "input_revision_id": revision["revision_id"],
                "input_revision_comment_id": revision.get("source_amendment_comment_id"),
            }
        if current.get("text_sha256") != digest(current.get("text", "")):
            raise PLIntakeLedgerError("latest IN digest mismatch")
        return current

    def append_input_revision(
        self, *, revision_id: str, goal_id: str, interaction_id: str,
        text: str, previous_text_sha256: str, reason: str,
        source_amendment_comment_id: str | None = None,
    ) -> str:
        """Append a corrected exact IN while preserving the original event and hash."""
        if not isinstance(revision_id, str) or not revision_id.strip():
            raise PLIntakeLedgerError("input revision_id required")
        if not isinstance(text, str) or not text:
            raise PLIntakeLedgerError("exact revised IN text is required")
        if not isinstance(reason, str) or not reason.strip():
            raise PLIntakeLedgerError("input revision reason required")
        base = self._one(INTERACTION, "event_id", f"{interaction_id}:IN")
        if base.get("role") != "USER" or base.get("goal_id") != goal_id:
            raise PLIntakeLedgerError("input revision must target the matching USER IN")
        record = {
            "schema_version": 1,
            "project_root": "POINT-0/GOLDEN",
            "queue": "NEXT-051",
            "revision_id": revision_id,
            "goal_id": goal_id,
            "interaction_id": interaction_id,
            "event_id": base["event_id"],
            "previous_text_sha256": previous_text_sha256,
            "role": "USER",
            "turn_index": base["turn_index"],
            "text": text,
            "text_sha256": digest(text),
            "reason": reason,
            "source_amendment_comment_id": source_amendment_comment_id,
        }
        existing = [r for r in self._all(INTERACTION_IN_REVISION)
                    if r.get("revision_id") == revision_id]
        if existing:
            comparable = {
                key: value for key, value in record.items()
                if key not in {"schema_version", "project_root", "queue"}
            }
            if len(existing) != 1 or any(existing[0].get(key) != value for key, value in comparable.items()):
                raise PLIntakeLedgerError("input revision identity conflict")
            latest = self.read_latest_input(interaction_id)
            if latest.get("text") != text or latest.get("text_sha256") != digest(text):
                raise PLIntakeLedgerError("existing IN revision is not the latest exact text")
            return "IDEMPOTENT"
        prior_revisions = [r for r in self._all(INTERACTION_IN_REVISION)
                           if r.get("interaction_id") == interaction_id]
        if prior_revisions:
            current = self.read_latest_input(interaction_id)
            expected_previous = current.get("text_sha256")
        else:
            # One legacy base record may have a bad digest. The first correction
            # must bind to that immutable recorded digest; the corrected revision
            # is then independently validated against its own text.
            expected_previous = base.get("text_sha256")
            if expected_previous == digest(base.get("text", "")):
                pass
        if expected_previous != previous_text_sha256:
            raise PLIntakeLedgerError("input revision previous digest does not match latest IN")
        ref = self._append(INTERACTION_IN_REVISION, "revision_id", record)
        latest = self.read_latest_input(interaction_id)
        if latest.get("text") != text or latest.get("text_sha256") != digest(text):
            raise PLIntakeLedgerError("exact IN revision read-back mismatch")
        return ref

    def append_output(
        self, *, goal_id: str, interaction_id: str, output_text: str,
        output_time_utc: str = "UNKNOWN", output_time_tehran: str = "UNKNOWN",
    ) -> str:
        """Persist the assistant OUT later against a previously stored user IN."""
        goal = self.read_goal(goal_id)
        in_event_id, out_event_id = f"{interaction_id}:IN", f"{interaction_id}:OUT"
        in_record = self._one(INTERACTION, "event_id", in_event_id)
        if in_record.get("role") != "USER" or in_record.get("goal_id") != goal_id:
            raise PLIntakeLedgerError("matching user IN for this goal is required before OUT")
        if not isinstance(output_text, str) or not output_text:
            raise PLIntakeLedgerError("full assistant OUT text is required")
        _validate_time(output_time_utc, output_time_tehran)
        record = {
            "schema_version": 1, "project_root": "POINT-0/GOLDEN", "queue": "NEXT-051",
            "goal_id": goal_id, "project_id": goal["project_id"],
            "interaction_id": interaction_id, "event_id": out_event_id,
            "turn_index": in_record["turn_index"], "role": "ASSISTANT",
            "linked_event_id": in_event_id,
            "previous_interaction_id": in_record.get("previous_interaction_id"),
            "text": output_text, "text_sha256": digest(output_text),
            "event_time_utc": output_time_utc, "event_time_tehran": output_time_tehran,
        }
        ref = self._append(INTERACTION, "event_id", record)
        if self._one(INTERACTION, "event_id", out_event_id) != record:
            raise PLIntakeLedgerError("standalone OUT exact read-back mismatch")
        self.read_pair(interaction_id)
        return ref


    def read_latest_output(self, interaction_id: str) -> dict[str, Any]:
        """Resolve the base OUT plus every immutable revision and digest correction."""
        current = self._one(INTERACTION, "event_id", f"{interaction_id}:OUT")
        if current.get("role") != "ASSISTANT":
            raise PLIntakeLedgerError("base OUT is malformed")
        current = self._apply_output_digest_amendments(current)
        for revision in [r for r in self._all(INTERACTION_OUT_REVISION)
                         if r.get("interaction_id") == interaction_id]:
            if (revision.get("previous_out_event_id") != current.get("event_id")
                or revision.get("previous_text_sha256") != current.get("text_sha256")
                or revision.get("goal_id") != current.get("goal_id")
                or revision.get("turn_index") != current.get("turn_index")
                or revision.get("role") != "ASSISTANT"):
                raise PLIntakeLedgerError("OUT revision chain mismatch")
            current = self._apply_output_digest_amendments(revision)
            current["revision_id"] = revision["revision_id"]
        return current

    def _read_output_event(self, interaction_id: str, out_event_id: str) -> dict[str, Any]:
        current = self._one(INTERACTION, "event_id", f"{interaction_id}:OUT")
        if current.get("role") != "ASSISTANT":
            raise PLIntakeLedgerError("base OUT is malformed")
        current = self._apply_output_digest_amendments(current)
        if current.get("event_id") == out_event_id:
            return current
        selected = None
        for revision in [r for r in self._all(INTERACTION_OUT_REVISION)
                         if r.get("interaction_id") == interaction_id]:
            if (revision.get("previous_out_event_id") != current.get("event_id")
                or revision.get("previous_text_sha256") != current.get("text_sha256")
                or revision.get("goal_id") != current.get("goal_id")
                or revision.get("turn_index") != current.get("turn_index")
                or revision.get("role") != "ASSISTANT"):
                raise PLIntakeLedgerError("OUT revision chain mismatch")
            current = self._apply_output_digest_amendments(revision)
            current["revision_id"] = revision["revision_id"]
            if current.get("event_id") == out_event_id:
                selected = current
        if selected is None:
            raise PLIntakeLedgerError("unknown OUT event or revision")
        return selected

    def append_output_revision(
        self, *, revision_id: str, goal_id: str, interaction_id: str,
        text: str, reason: str,
    ) -> str:
        """Append a new immutable assistant OUT version with safe idempotent replay."""
        if not isinstance(revision_id, str) or not revision_id.strip():
            raise PLIntakeLedgerError("revision_id required")
        if not isinstance(text, str) or not text:
            raise PLIntakeLedgerError("revision text must be exact non-empty text")
        if not isinstance(reason, str) or not reason.strip():
            raise PLIntakeLedgerError("revision reason required")
        existing = [r for r in self._all(OUT_REVISION)
                    if r.get("revision_id") == revision_id]
        if existing:
            if len(existing) != 1:
                raise PLIntakeLedgerError("duplicate OUT revision identity")
            prior = existing[0]
            if (prior.get("goal_id") != goal_id
                or prior.get("interaction_id") != interaction_id
                or prior.get("text") != text
                or prior.get("reason") != reason):
                raise PLIntakeLedgerError("immutable OUT revision identity conflict")
            latest = self.read_latest_output(interaction_id)
            if latest.get("event_id") != prior.get("event_id") or latest.get("text") != text:
                raise PLIntakeLedgerError("existing OUT revision is not the latest exact output")
            return "IDEMPOTENT"
        previous = self.read_latest_output(interaction_id)
        if previous.get("goal_id") != goal_id:
            raise PLIntakeLedgerError("OUT revision belongs to another goal")
        event_id = f"{interaction_id}:OUT:{revision_id}"
        record = {
            "schema_version": 1, "project_root": "POINT-0/GOLDEN", "queue": "NEXT-051",
            "revision_id": revision_id, "goal_id": goal_id,
            "interaction_id": interaction_id, "event_id": event_id,
            "previous_out_event_id": previous["event_id"],
            "previous_text_sha256": previous["text_sha256"],
            "role": "ASSISTANT", "turn_index": previous["turn_index"],
            "text": text, "text_sha256": digest(text), "reason": reason,
        }
        # OUT revisions are durably identified by revision_id. event_id is
        # retained as the semantic output-event identifier, not the ledger key.
        ref = self._append(OUT_REVISION, "revision_id", record)
        if self._one(OUT_REVISION, "event_id", event_id) != record:
            raise PLIntakeLedgerError("OUT revision exact read-back mismatch")
        updated = self.read_latest_output(interaction_id)
        if updated.get("event_id") != event_id or updated.get("text") != text:
            raise PLIntakeLedgerError("new OUT revision did not become canonical read-back")
        return ref

    def append_pair(
        self, *, goal_id: str, interaction_id: str, turn_index: int,
        input_text: str, output_text: str, previous_interaction_id: str | None = None,
        input_time_utc: str = "UNKNOWN", input_time_tehran: str = "UNKNOWN",
        output_time_utc: str = "UNKNOWN", output_time_tehran: str = "UNKNOWN",
    ) -> dict[str, str]:
        goal = self.read_goal(goal_id)
        if not isinstance(turn_index, int) or isinstance(turn_index, bool) or turn_index < 1:
            raise PLIntakeLedgerError("turn_index must be a positive integer")
        if not isinstance(interaction_id, str) or not interaction_id.strip():
            raise PLIntakeLedgerError("interaction_id required")
        if not isinstance(input_text, str) or not input_text or not isinstance(output_text, str) or not output_text:
            raise PLIntakeLedgerError("full IN and OUT text are required")
        _validate_time(input_time_utc, input_time_tehran)
        _validate_time(output_time_utc, output_time_tehran)

        history = [r for r in self._all(INTERACTION) if r.get("goal_id") == goal_id]
        same = [r for r in history if r.get("interaction_id") == interaction_id]
        turns = sorted({r["turn_index"] for r in history})
        if not same:
            expected_turn = max(turns) + 1 if turns else 1
            if turn_index != expected_turn:
                raise PLIntakeLedgerError(f"turn sequence gap: expected {expected_turn}")
            previous = None
            if turns:
                prior = [r for r in history if r["turn_index"] == max(turns)]
                previous = prior[0]["interaction_id"]
            if previous_interaction_id != previous:
                raise PLIntakeLedgerError("previous interaction link mismatch")

        in_id, out_id = f"{interaction_id}:IN", f"{interaction_id}:OUT"
        in_record = {
            "schema_version": 1, "project_root": "POINT-0/GOLDEN", "queue": "NEXT-051",
            "goal_id": goal_id, "project_id": goal["project_id"],
            "interaction_id": interaction_id, "event_id": in_id, "turn_index": turn_index,
            "role": "USER", "linked_event_id": out_id,
            "previous_interaction_id": previous_interaction_id,
            "text": input_text, "text_sha256": digest(input_text),
            "event_time_utc": input_time_utc, "event_time_tehran": input_time_tehran,
        }
        out_record = {
            "schema_version": 1, "project_root": "POINT-0/GOLDEN", "queue": "NEXT-051",
            "goal_id": goal_id, "project_id": goal["project_id"],
            "interaction_id": interaction_id, "event_id": out_id, "turn_index": turn_index,
            "role": "ASSISTANT", "linked_event_id": in_id,
            "previous_interaction_id": previous_interaction_id,
            "text": output_text, "text_sha256": digest(output_text),
            "event_time_utc": output_time_utc, "event_time_tehran": output_time_tehran,
        }
        in_ref = self._append(INTERACTION, "event_id", in_record)
        out_ref = self._append(INTERACTION, "event_id", out_record)
        if self._one(INTERACTION, "event_id", in_id) != in_record:
            raise PLIntakeLedgerError("IN exact read-back mismatch")
        if self._one(INTERACTION, "event_id", out_id) != out_record:
            raise PLIntakeLedgerError("OUT exact read-back mismatch")
        self.read_pair(interaction_id)
        # A closed checkpoint is a safe stopping point, never a permanent tombstone.
        # New interaction evidence reopens it append-only before the caller proceeds.
        states = [r for r in self._all(GOAL_STATE) if r.get("goal_id") == goal_id]
        latest_state = states[-1]["state"] if states else "OPEN"
        if latest_state == "CLOSED_REOPENABLE":
            self.set_goal_state(
                state_event_id=f"REOPEN:{interaction_id}",
                goal_id=goal_id,
                state="REOPENED",
                decided_by="PALANG_YAAR",
                reason="New interaction evidence arrived after a closed stopping point.",
                source_event_id=in_id,
            )
        return {"in_ref": in_ref, "out_ref": out_ref, "in_event_id": in_id, "out_event_id": out_id}

    def append_interaction_digest_amendment(
        self, *, amendment_id: str, event_id: str, exact_text: str,
        previous_digest: str, reason: str, supersedes_comment_id: str,
    ) -> str:
        """Append a digest correction for an immutable base OUT or OUT revision."""
        source = None
        try:
            source = self._one(INTERACTION, "event_id", event_id)
        except PLIntakeLedgerError:
            source = self._one(INTERACTION_OUT_REVISION, "event_id", event_id)
        if source.get("role") != "ASSISTANT":
            raise PLIntakeLedgerError("only an assistant OUT digest may be amended here")
        if exact_text != source.get("text"):
            raise PLIntakeLedgerError("amendment text differs from immutable original OUT")
        correct_digest = digest(exact_text)
        amendments = [r for r in self._all(INTERACTION_AMENDMENT)
                      if r.get("event_id") == event_id]
        current_digest = amendments[-1]["text_sha256"] if amendments else source.get("text_sha256")
        if previous_digest != current_digest:
            raise PLIntakeLedgerError("previous digest does not match latest immutable record")
        if not isinstance(reason, str) or not reason.strip() or not supersedes_comment_id:
            raise PLIntakeLedgerError("amendment reason and source comment are required")
        if current_digest == correct_digest:
            return "IDEMPOTENT"
        record = {
            "schema_version": 1, "project_root": "POINT-0/GOLDEN",
            "queue": "NEXT-051", "amendment_id": amendment_id,
            "event_id": event_id, "interaction_id": source["interaction_id"],
            "goal_id": source["goal_id"], "role": "ASSISTANT",
            "previous_text_sha256": current_digest,
            "text_sha256": correct_digest, "text": exact_text,
            "supersedes_comment_id": str(supersedes_comment_id),
            "reason": reason,
        }
        ref = self._append(INTERACTION_AMENDMENT, "amendment_id", record)
        if self._one(INTERACTION_AMENDMENT, "amendment_id", amendment_id) != record:
            raise PLIntakeLedgerError("interaction digest amendment read-back mismatch")
        self.read_pair(source["interaction_id"])
        return ref

    def append_out_revision(
        self, *, revision_id: str, interaction_id: str, output_text: str,
        reason: str,
    ) -> str:
        """Append a newer assistant OUT version without mutating earlier output."""
        existing = [r for r in self._all(INTERACTION_OUT_REVISION)
                    if r.get("revision_id") == revision_id]
        if existing:
            prior = existing[0]
            if (prior.get("interaction_id") == interaction_id
                and prior.get("text") == output_text
                and prior.get("reason") == reason):
                self.read_pair(interaction_id)
                return "IDEMPOTENT"
            raise PLIntakeLedgerError("immutable OUT revision identity conflict")
        current_pair = self.read_pair(interaction_id)
        previous = current_pair["OUT"]
        if not isinstance(revision_id, str) or not revision_id.strip():
            raise PLIntakeLedgerError("OUT revision_id is required")
        if not isinstance(output_text, str) or not output_text:
            raise PLIntakeLedgerError("revised OUT text must be exact non-empty text")
        if not isinstance(reason, str) or not reason.strip():
            raise PLIntakeLedgerError("OUT revision reason is required")
        event_id = f"{interaction_id}:OUT:{revision_id}"
        record = {
            "schema_version": 1, "project_root": "POINT-0/GOLDEN",
            "queue": "NEXT-051", "revision_id": revision_id,
            "goal_id": previous["goal_id"], "interaction_id": interaction_id,
            "previous_out_event_id": previous["event_id"],
            "previous_text_sha256": previous["text_sha256"],
            "event_id": event_id, "role": "ASSISTANT",
            "turn_index": previous["turn_index"],
            "text": output_text, "text_sha256": digest(output_text),
            "reason": reason,
        }
        ref = self._append(INTERACTION_OUT_REVISION, "revision_id", record)
        if self._one(INTERACTION_OUT_REVISION, "revision_id", revision_id) != record:
            raise PLIntakeLedgerError("OUT revision exact read-back mismatch")
        updated = self.read_pair(interaction_id)["OUT"]
        if updated.get("event_id") != event_id or updated.get("text") != output_text:
            raise PLIntakeLedgerError("newest OUT revision did not become canonical read-back")
        return ref

    def _apply_output_digest_amendments(self, event: dict[str, Any]) -> dict[str, Any]:
        """Resolve append-only digest corrections for either a base OUT or OUT revision."""
        current = dict(event)
        current_digest = current.get("text_sha256")
        amendments = [r for r in self._all(INTERACTION_AMENDMENT)
                      if r.get("event_id") == current.get("event_id")]
        for amendment in amendments:
            if amendment.get("previous_text_sha256") != current_digest:
                raise PLIntakeLedgerError("OUT digest amendment chain mismatch")
            if amendment.get("text") != current.get("text"):
                raise PLIntakeLedgerError("OUT amendment changed immutable source text")
            amended_digest = digest(current.get("text", ""))
            if amendment.get("text_sha256") != amended_digest:
                raise PLIntakeLedgerError("OUT amendment digest mismatch")
            current_digest = amended_digest
        if current_digest != digest(current.get("text", "")):
            raise PLIntakeLedgerError("OUT digest mismatch")
        current["text_sha256"] = current_digest
        return current

    def read_pair(self, interaction_id: str) -> dict[str, dict[str, Any]]:
        rows = [r for r in self._all(INTERACTION) if r.get("interaction_id") == interaction_id]
        ins = [r for r in rows if r.get("role") == "USER"]
        outs = [r for r in rows if r.get("role") == "ASSISTANT"]
        if len(ins) != 1 or len(outs) != 1:
            raise PLIntakeLedgerError(f"pair incomplete/duplicated: IN={len(ins)} OUT={len(outs)}")
        base_i, original_out = ins[0], outs[0]
        if base_i.get("linked_event_id") != original_out.get("event_id") or original_out.get("linked_event_id") != base_i.get("event_id"):
            raise PLIntakeLedgerError("pair links mismatch")
        if base_i.get("goal_id") != original_out.get("goal_id") or base_i.get("turn_index") != original_out.get("turn_index"):
            raise PLIntakeLedgerError("pair lineage mismatch")
        i = self.read_latest_input(interaction_id)
        o = self._apply_output_digest_amendments(original_out)
        revisions = [r for r in self._all(INTERACTION_OUT_REVISION)
                     if r.get("interaction_id") == interaction_id]
        for revision in revisions:
            if revision.get("previous_out_event_id") != o.get("event_id"):
                raise PLIntakeLedgerError("OUT revision parent link mismatch")
            if revision.get("previous_text_sha256") != o.get("text_sha256"):
                raise PLIntakeLedgerError("OUT revision previous digest mismatch")
            o = self._apply_output_digest_amendments(revision)
            o["revision_id"] = revision["revision_id"]
        return {"IN": i, "OUT": o}

    def append_delivery_event(
        self, *, delivery_id: str, event_id: str, goal_id: str,
        interaction_id: str, event: str,
        payload_sha256: str | None = None,
        acknowledgement_event_id: str | None = None,
        transport_receipt: dict[str, Any] | None = None,
        out_event_id: str | None = None,
        reported_missing_by_event_id: str | None = None,
        occurred_at_utc: str = "UNKNOWN", occurred_at_tehran: str = "UNKNOWN",
    ) -> dict[str, Any]:
        """Append one delivery lifecycle event to the same private PR #3 ledger.

        The payload digest must equal the exact assistant OUT text digest already
        preserved for this interaction. SENT never proves the user saw the text.
        """
        goal = self.read_goal(goal_id)
        pair = self.read_pair(interaction_id)
        if pair["IN"]["goal_id"] != goal_id:
            raise PLIntakeLedgerError("delivery interaction belongs to another goal")
        latest_out = self.read_latest_output(interaction_id)
        target_out = out_event_id or latest_out["event_id"]
        selected_out = self._read_output_event(interaction_id, target_out)
        if selected_out.get("goal_id") != goal_id:
            raise PLIntakeLedgerError("delivery OUT belongs to another goal")
        if not isinstance(delivery_id, str) or not delivery_id.strip():
            raise PLIntakeLedgerError("delivery_id required")
        if not isinstance(event_id, str) or not event_id.strip():
            raise PLIntakeLedgerError("delivery event_id required")
        if event not in DELIVERY_TRANSITIONS:
            raise PLIntakeLedgerError("unknown delivery event")
        exact_digest = selected_out["text_sha256"]
        if event in {"SEND", "RETRY"}:
            if self.transport_receipt_verifier is None:
                raise PLIntakeLedgerError(
                    f"{event} blocked: no real host transport receipt verifier is registered"
                )
            if not isinstance(transport_receipt, dict):
                raise PLIntakeLedgerError(
                    f"{event} requires a structured receipt returned by the real transport adapter"
                )
            required_receipt_fields = (
                "receipt_id", "adapter_id", "disposition", "out_event_id",
                "payload_sha256", "accepted_at_utc", "accepted_at_tehran", "attestation",
            )
            missing_receipt_fields = [
                key for key in required_receipt_fields
                if key not in transport_receipt
                or not isinstance(transport_receipt.get(key), str)
                or not transport_receipt.get(key, "").strip()
            ]
            if missing_receipt_fields:
                raise PLIntakeLedgerError(
                    "transport receipt fields missing: " + ",".join(missing_receipt_fields)
                )
            if transport_receipt["disposition"] != "ACCEPTED":
                raise PLIntakeLedgerError("transport adapter receipt is not ACCEPTED")
            if (transport_receipt["out_event_id"] != target_out
                or transport_receipt["payload_sha256"] != exact_digest):
                raise PLIntakeLedgerError(
                    "transport receipt does not bind to the exact OUT event and payload SHA-256"
                )
            _validate_time(
                transport_receipt["accepted_at_utc"],
                transport_receipt["accepted_at_tehran"],
            )
            if transport_receipt["accepted_at_utc"] == "UNKNOWN":
                raise PLIntakeLedgerError("transport adapter receipt requires its own accepted timestamp")
            try:
                verified_receipt = bool(self.transport_receipt_verifier(dict(transport_receipt)))
            except Exception as exc:
                raise PLIntakeLedgerError(f"transport receipt verifier failed: {exc}") from exc
            if not verified_receipt:
                raise PLIntakeLedgerError("transport adapter receipt signature/authority was not verified")
        elif transport_receipt is not None:
            raise PLIntakeLedgerError("only SEND/RETRY may carry a transport receipt")
        if payload_sha256 is not None and payload_sha256 != exact_digest:
            raise PLIntakeLedgerError("delivery payload digest differs from exact OUT")
        payload_sha256 = exact_digest
        if not isinstance(payload_sha256, str) or len(payload_sha256) != 64:
            raise PLIntakeLedgerError("delivery payload SHA-256 required")
        try:
            int(payload_sha256, 16)
        except ValueError as exc:
            raise PLIntakeLedgerError("delivery payload digest must be hexadecimal") from exc
        _validate_time(occurred_at_utc, occurred_at_tehran)
        if event in {"SEND", "RETRY"}:
            accepted_utc = transport_receipt["accepted_at_utc"]
            accepted_tehran = transport_receipt["accepted_at_tehran"]
            if occurred_at_utc == "UNKNOWN" and occurred_at_tehran == "UNKNOWN":
                occurred_at_utc, occurred_at_tehran = accepted_utc, accepted_tehran
            elif (occurred_at_utc != accepted_utc or occurred_at_tehran != accepted_tehran):
                raise PLIntakeLedgerError("delivery occurred-at time differs from the adapter receipt")
        captured_at_utc, captured_at_tehran = _capture_time_pair()
        history = [r for r in self._all(DELIVERY) if r.get("delivery_id") == delivery_id]
        if history:
            for prior in history:
                if (prior.get("goal_id") != goal_id
                    or prior.get("interaction_id") != interaction_id
                    or prior.get("payload_sha256") != payload_sha256
                    or prior.get("out_event_id") != target_out):
                    raise PLIntakeLedgerError("delivery identity/payload conflict")
            current = history[-1]["status"]
            previous_event_id = history[-1]["event_id"]
        else:
            current = None
            previous_event_id = None

        allowed_from, next_status = DELIVERY_TRANSITIONS[event]
        if isinstance(allowed_from, tuple):
            allowed = current in allowed_from
        else:
            allowed = current == allowed_from
        if not allowed:
            raise PLIntakeLedgerError(
                f"invalid delivery transition: {current or 'NONE'} + {event}"
            )
        if event == "ACK":
            if not acknowledgement_event_id:
                raise PLIntakeLedgerError("ACK requires an explicit user-IN acknowledgement event")
            acknowledgement = self._one(INTERACTION, "event_id", acknowledgement_event_id)
            if (acknowledgement.get("role") != "USER"
                or acknowledgement.get("goal_id") != goal_id
                or acknowledgement.get("turn_index", 0) <= selected_out["turn_index"]):
                raise PLIntakeLedgerError("ACK evidence must be a later user IN in the same goal")
        elif acknowledgement_event_id is not None:
            raise PLIntakeLedgerError("only ACK may carry acknowledgement evidence")
        if event == "TIMEOUT":
            if not reported_missing_by_event_id:
                raise PLIntakeLedgerError("TIMEOUT requires a later user-IN missing-delivery report")
            report = self._one(INTERACTION, "event_id", reported_missing_by_event_id)
            if (report.get("role") != "USER"
                or report.get("goal_id") != goal_id
                or report.get("turn_index", 0) <= selected_out.get("turn_index", 0)):
                raise PLIntakeLedgerError("missing-delivery report must be a later user IN in the same goal")
        elif reported_missing_by_event_id is not None:
            raise PLIntakeLedgerError("only TIMEOUT may carry missing-delivery report evidence")
        # An ACK after ACKED is an idempotent no-op, not another receipt.
        if event == "ACK" and current == "ACKED":
            return {"delivery_id": delivery_id, "status": "ACKED",
                    "idempotent": True, "event_ref": None,
                    "out_event_id": target_out}

        receipt_fingerprint = (
            digest(_canonical_json(transport_receipt)) if transport_receipt is not None else None
        )
        record = {
            "schema_version": 3,
            "contract_id": DELIVERY_CONTRACT_ID,
            "contract_version": DELIVERY_CONTRACT_VERSION,
            "connection_id": CONNECTION_ID,
            "project_root": PROJECT_ROOT,
            "queue": PROJECT_QUEUE,
            "delivery_id": delivery_id,
            "event_id": event_id, "goal_id": goal_id,
            "interaction_id": interaction_id,
            "out_event_id": target_out,
            "payload_sha256": payload_sha256,
            "event": event, "previous_event_id": previous_event_id,
            "previous_status": current, "status": next_status,
            "transport_receipt": dict(transport_receipt) if transport_receipt is not None else None,
            "transport_receipt_id": transport_receipt["receipt_id"] if transport_receipt is not None else None,
            "transport_receipt_sha256": receipt_fingerprint,
            "acknowledgement_event_id": acknowledgement_event_id,
            "reported_missing_by_event_id": reported_missing_by_event_id,
            "user_visible_delivery_proven": event == "ACK",
            "captured_at_utc": captured_at_utc,
            "captured_at_tehran": captured_at_tehran,
            "occurred_at_utc": occurred_at_utc,
            "occurred_at_tehran": occurred_at_tehran,
        }
        ref = self._append(DELIVERY, "event_id", record)
        observed = self._one(DELIVERY, "event_id", event_id)
        if observed != record:
            raise PLIntakeLedgerError("delivery event exact read-back mismatch")
        return {"delivery_id": delivery_id, "status": next_status,
                "idempotent": False, "event_ref": ref,
                "out_event_id": target_out}

    def read_delivery(self, delivery_id: str) -> list[dict[str, Any]]:
        records = [r for r in self._all(DELIVERY) if r.get("delivery_id") == delivery_id]
        if not records:
            raise PLIntakeLedgerError(f"delivery not found: {delivery_id}")
        previous = None
        status = None
        verified_rows: list[dict[str, Any]] = []
        seen_event_ids: set[str] = set()
        for record in records:
            if record.get("event_id") in seen_event_ids:
                raise PLIntakeLedgerError("duplicate delivery event ID")
            seen_event_ids.add(record.get("event_id"))
            if record.get("delivery_id") != delivery_id:
                raise PLIntakeLedgerError("delivery ID changed within its event chain")
            if record.get("previous_event_id") != previous or record.get("previous_status") != status:
                raise PLIntakeLedgerError("delivery event chain mismatch")

            version = record.get("schema_version", 1)
            receipt_verified = False
            if version >= 3:
                if (record.get("contract_id") != DELIVERY_CONTRACT_ID
                    or record.get("contract_version") != DELIVERY_CONTRACT_VERSION
                    or record.get("connection_id") != CONNECTION_ID
                    or record.get("project_root") != PROJECT_ROOT
                    or record.get("queue") != PROJECT_QUEUE):
                    raise PLIntakeLedgerError(
                        "delivery contract/root/queue/connection anchor mismatch"
                    )
                event = record.get("event")
                if event not in DELIVERY_TRANSITIONS:
                    raise PLIntakeLedgerError("unknown delivery event in read-back")
                allowed_from, expected_status = DELIVERY_TRANSITIONS[event]
                if isinstance(allowed_from, tuple):
                    transition_allowed = status in allowed_from
                else:
                    transition_allowed = status == allowed_from
                if not transition_allowed or record.get("status") != expected_status:
                    raise PLIntakeLedgerError("delivery state-machine transition mismatch")
                if status == "ACKED":
                    raise PLIntakeLedgerError("no event may follow a terminal ACKED state")

                captured_utc = record.get("captured_at_utc")
                captured_tehran = record.get("captured_at_tehran")
                if not captured_utc or not captured_tehran or captured_utc == "UNKNOWN":
                    raise PLIntakeLedgerError("delivery capture time is mandatory")
                _validate_time(captured_utc, captured_tehran)
                out = self._read_output_event(
                    record.get("interaction_id", ""), record.get("out_event_id", "")
                )
                if (out.get("goal_id") != record.get("goal_id")
                    or out.get("text_sha256") != record.get("payload_sha256")):
                    raise PLIntakeLedgerError("delivery payload does not match the immutable OUT reference")

                if event in {"SEND", "RETRY"}:
                    receipt = record.get("transport_receipt")
                    required_receipt_fields = (
                        "receipt_id", "adapter_id", "disposition", "out_event_id",
                        "payload_sha256", "accepted_at_utc", "accepted_at_tehran", "attestation",
                    )
                    if (not isinstance(receipt, dict)
                        or any(not isinstance(receipt.get(key), str) or not receipt.get(key, "").strip()
                               for key in required_receipt_fields)
                        or receipt.get("disposition") != "ACCEPTED"
                        or receipt.get("out_event_id") != record.get("out_event_id")
                        or receipt.get("payload_sha256") != record.get("payload_sha256")
                        or receipt.get("receipt_id") != record.get("transport_receipt_id")):
                        raise PLIntakeLedgerError("transport receipt is incomplete or bound to another OUT")
                    _validate_time(receipt["accepted_at_utc"], receipt["accepted_at_tehran"])
                    fingerprint = digest(_canonical_json(receipt))
                    if fingerprint != record.get("transport_receipt_sha256"):
                        raise PLIntakeLedgerError("transport receipt fingerprint mismatch")
                    if (record.get("occurred_at_utc") != receipt.get("accepted_at_utc")
                        or record.get("occurred_at_tehran") != receipt.get("accepted_at_tehran")):
                        raise PLIntakeLedgerError("transport event time differs from adapter receipt")
                    if self.transport_receipt_verifier is not None:
                        try:
                            receipt_verified = bool(self.transport_receipt_verifier(dict(receipt)))
                        except Exception as exc:
                            raise PLIntakeLedgerError(f"transport receipt read-back verifier failed: {exc}") from exc
                        if not receipt_verified:
                            raise PLIntakeLedgerError("transport receipt failed independent verification")
                    # Without a trusted verifier on this runtime, retain the receipt
                    # but do not expose the historical SENT state as verified.
                elif (record.get("transport_receipt") is not None
                    or record.get("transport_receipt_id") is not None
                    or record.get("transport_receipt_sha256") is not None):
                    raise PLIntakeLedgerError("non-send delivery event contains transport receipt data")

                if event == "ACK":
                    evidence_id = record.get("acknowledgement_event_id")
                    evidence = self._one(INTERACTION, "event_id", evidence_id) if evidence_id else None
                    if (not evidence or evidence.get("role") != "USER"
                        or evidence.get("goal_id") != record.get("goal_id")
                        or evidence.get("turn_index", 0) <= out.get("turn_index", 0)):
                        raise PLIntakeLedgerError("delivery ACK lacks later user-IN proof")
                elif record.get("acknowledgement_event_id") is not None:
                    raise PLIntakeLedgerError("non-ACK delivery event has ACK evidence")

                if event == "TIMEOUT":
                    report_id = record.get("reported_missing_by_event_id")
                    report = self._one(INTERACTION, "event_id", report_id) if report_id else None
                    if (not report or report.get("role") != "USER"
                        or report.get("goal_id") != record.get("goal_id")
                        or report.get("turn_index", 0) <= out.get("turn_index", 0)):
                        raise PLIntakeLedgerError("delivery TIMEOUT lacks later user-IN missing evidence")
                elif record.get("reported_missing_by_event_id") is not None:
                    raise PLIntakeLedgerError("non-TIMEOUT delivery event has missing-delivery evidence")

            else:
                # Historical schema v1/v2 entries remain preserved. A string
                # receipt or SENT label from these versions is not independently
                # trusted as proof of real transport.
                if version >= 2:
                    if record.get("event") in {"SEND", "RETRY"}:
                        receipt_verified = False
                    elif record.get("transport_receipt_id") is not None:
                        raise PLIntakeLedgerError("legacy non-send event contains a transport receipt")

            view = dict(record)
            view["_transport_receipt_verified"] = receipt_verified
            view["_delivery_contract_verified"] = version >= 3
            verified_rows.append(view)
            previous = record["event_id"]
            status = record["status"]
        return verified_rows

    def append_assessment(
        self, *, assessment_id: str, goal_id: str, interaction_id: str,
        criterion_results: list[dict[str, str]], user_acceptance: str = "UNCONFIRMED",
        acceptance_evidence_event_id: str | None = None,
        assessed_at_utc: str = "UNKNOWN", assessed_at_tehran: str = "UNKNOWN",
        note: str = "",
        assessed_out_event_id: str | None = None,
    ) -> str:
        goal, pair = self.read_goal(goal_id), self.read_pair(interaction_id)
        assessed_out = self._read_output_event(
            interaction_id, assessed_out_event_id or self.read_latest_output(interaction_id)["event_id"]
        )
        if pair["IN"]["goal_id"] != goal_id:
            raise PLIntakeLedgerError("interaction belongs to a different goal")
        if user_acceptance not in ACCEPTANCE_STATES:
            raise PLIntakeLedgerError("invalid user acceptance state")
        _validate_time(assessed_at_utc, assessed_at_tehran)
        expected = {x["criterion_id"] for x in goal["acceptance_criteria"]}
        observed = {}
        for item in criterion_results if isinstance(criterion_results, list) else []:
            cid, state = item.get("criterion_id"), item.get("status")
            if cid not in expected or state not in CRITERION_STATES or cid in observed:
                raise PLIntakeLedgerError("unknown, duplicate or invalid criterion result")
            observed[cid] = state
        if set(observed) != expected:
            raise PLIntakeLedgerError("every goal criterion needs exactly one assessment")
        if user_acceptance == "UNCONFIRMED":
            if acceptance_evidence_event_id is not None:
                raise PLIntakeLedgerError("unconfirmed acceptance cannot cite confirmation")
        else:
            if not acceptance_evidence_event_id:
                raise PLIntakeLedgerError("explicit user evidence required")
            evidence = self._one(INTERACTION, "event_id", acceptance_evidence_event_id)
            if evidence.get("role") != "USER" or evidence.get("goal_id") != goal_id:
                raise PLIntakeLedgerError("acceptance evidence must be a user IN in this goal")
            if evidence.get("turn_index", 0) <= pair["OUT"]["turn_index"]:
                raise PLIntakeLedgerError("acceptance evidence must follow the assessed output")
        total = len(expected)
        met = sum(1 for v in observed.values() if v == "MET")
        missing = sorted(k for k, v in observed.items() if v in {"MISSING", "CONTRADICTED"})
        unknown = sorted(k for k, v in observed.items() if v == "UNKNOWN")
        record = {
            "schema_version": 1, "project_root": "POINT-0/GOLDEN", "queue": "NEXT-051",
            "assessment_id": assessment_id, "goal_id": goal_id, "interaction_id": interaction_id,
            "assessed_out_event_id": assessed_out["event_id"],
            "assessed_out_sha256": assessed_out["text_sha256"],
            "criterion_results": [{"criterion_id": k, "status": observed[k]} for k in sorted(observed)],
            "criteria_total": total, "criteria_met": met, "coverage_ratio": met / total,
            "missing_criteria": missing, "unknown_criteria": unknown,
            "user_acceptance": user_acceptance,
            "acceptance_evidence_event_id": acceptance_evidence_event_id,
            "assessed_at_utc": assessed_at_utc, "assessed_at_tehran": assessed_at_tehran,
            "goal_state": "OPEN", "note": note,
        }
        ref = self._append(ASSESSMENT, "assessment_id", record)
        if self._one(ASSESSMENT, "assessment_id", assessment_id) != record:
            raise PLIntakeLedgerError("assessment exact read-back mismatch")
        return ref

    def set_goal_state(
        self, *, state_event_id: str, goal_id: str, state: str,
        decided_by: str, reason: str, source_event_id: str | None = None,
        decided_at_utc: str = "UNKNOWN", decided_at_tehran: str = "UNKNOWN",
    ) -> str:
        self.read_goal(goal_id)
        if state not in {"CLOSED_REOPENABLE", "REOPENED"}:
            raise PLIntakeLedgerError("state must be CLOSED_REOPENABLE or REOPENED")
        if decided_by not in {"OWNER", "PALANG_YAAR"} or not isinstance(reason, str) or not reason.strip():
            raise PLIntakeLedgerError("authorized decision and reason required")
        _validate_time(decided_at_utc, decided_at_tehran)
        history = [r for r in self._all(GOAL_STATE) if r.get("goal_id") == goal_id]
        previous = history[-1]["state"] if history else "OPEN"
        if state == "CLOSED_REOPENABLE" and previous not in {"OPEN", "REOPENED"}:
            raise PLIntakeLedgerError("only OPEN can close")
        if state == "REOPENED" and previous != "CLOSED_REOPENABLE":
            raise PLIntakeLedgerError("only CLOSED_REOPENABLE can reopen")
        record = {
            "schema_version": 1, "project_root": "POINT-0/GOLDEN", "queue": "NEXT-051",
            "state_event_id": state_event_id, "goal_id": goal_id,
            "previous_state": previous, "state": state, "decided_by": decided_by,
            "reason": reason, "source_event_id": source_event_id,
            "decided_at_utc": decided_at_utc, "decided_at_tehran": decided_at_tehran,
            "reopen_rule": "new evidence, correction, or owner request may reopen",
        }
        ref = self._append(GOAL_STATE, "state_event_id", record)
        if self._one(GOAL_STATE, "state_event_id", state_event_id) != record:
            raise PLIntakeLedgerError("goal state exact read-back mismatch")
        return ref
