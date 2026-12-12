"""Independent, append-only IN/OUT event custody on the existing private RAHM ledger.

IN events and OUT events are not forced into one-to-one pairs. An OUT can cite
several earlier IN events; any IN can be cited by several later OUT events.
Each event receives its own capture timestamp and immutable reference.
"""
from __future__ import annotations

import hashlib
import json
import uuid
from datetime import datetime, timezone
from typing import Any, Callable
from zoneinfo import ZoneInfo

from goal_interaction_runtime import GoalInteractionLedger, PLIntakeLedgerError

REFERENCE_MARKER = "PALANG-PL-VERBATIM-EVENT-REFERENCE-V1"
WORKING_MARKER = "PALANG-PL-VERBATIM-EVENT-WORKING-V1"
CUSTODY_CONTRACT_ID = "PALANG-VERBATIM-CUSTODY-20261206-001"
DELIVERY_CONTRACT_ID = "PALANG-OUT-DELIVERY-STATE-MACHINE-20261207-001"
CONTRACT_VERSION = 1
PROJECT_ROOT = "POINT-0/GOLDEN"
PROJECT_QUEUE = "NEXT-051"
CONNECTION_ID = "PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001"
TEHRAN = ZoneInfo("Asia/Tehran")
EVENT_TYPES = {"IN", "OUT"}


def _canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _sha(value: str) -> str:
    if not isinstance(value, str):
        raise PLIntakeLedgerError("event text must be a string")
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _now_pair(clock: Callable[[], datetime] | None = None) -> tuple[str, str]:
    instant = (clock or (lambda: datetime.now(timezone.utc)))()
    if not isinstance(instant, datetime) or instant.tzinfo is None:
        raise PLIntakeLedgerError("capture clock must return an aware datetime")
    instant = instant.astimezone(timezone.utc)
    return (
        instant.isoformat(timespec="microseconds").replace("+00:00", "Z"),
        instant.astimezone(TEHRAN).isoformat(timespec="microseconds"),
    )


def _normalize_source_times(utc_value: str, tehran_value: str) -> tuple[str, str]:
    """Keep source-send time distinct; derive the other timezone if one is known."""
    if not isinstance(utc_value, str) or not isinstance(tehran_value, str):
        raise PLIntakeLedgerError("source event timestamps must be strings")
    if utc_value == "UNKNOWN" and tehran_value == "UNKNOWN":
        return "UNKNOWN", "UNKNOWN"
    try:
        if utc_value != "UNKNOWN":
            instant = datetime.fromisoformat(utc_value.replace("Z", "+00:00"))
        else:
            instant = datetime.fromisoformat(tehran_value)
        if instant.tzinfo is None:
            raise ValueError("timezone is required")
        instant = instant.astimezone(timezone.utc)
    except (TypeError, ValueError) as exc:
        raise PLIntakeLedgerError("source event time must be an ISO timestamp with timezone") from exc
    normalized_utc = instant.isoformat(timespec="microseconds").replace("+00:00", "Z")
    normalized_tehran = instant.astimezone(TEHRAN).isoformat(timespec="microseconds")
    if utc_value != "UNKNOWN":
        try:
            supplied_utc = datetime.fromisoformat(utc_value.replace("Z", "+00:00"))
            if supplied_utc.tzinfo is None or supplied_utc.astimezone(timezone.utc) != instant:
                raise ValueError("UTC instant mismatch")
        except ValueError as exc:
            raise PLIntakeLedgerError("invalid source UTC timestamp") from exc
    if tehran_value != "UNKNOWN":
        try:
            supplied_tehran = datetime.fromisoformat(tehran_value)
            if supplied_tehran.tzinfo is None or supplied_tehran.astimezone(timezone.utc) != instant:
                raise ValueError("Tehran instant mismatch")
        except ValueError as exc:
            raise PLIntakeLedgerError("source Tehran timestamp does not match UTC") from exc
    return normalized_utc, normalized_tehran


def _integrity(record: dict[str, Any]) -> str:
    return hashlib.sha256(
        _canonical({key: value for key, value in record.items() if key != "integrity_sha256"}).encode("utf-8")
    ).hexdigest()


def _seal(record: dict[str, Any]) -> dict[str, Any]:
    value = dict(record)
    value["integrity_sha256"] = _integrity(value)
    return value


def _verify_seal(record: dict[str, Any], label: str) -> None:
    if not isinstance(record, dict) or record.get("integrity_sha256") != _integrity(record):
        raise PLIntakeLedgerError(f"{label} integrity mismatch")
    if record.get("project_root") != PROJECT_ROOT or record.get("queue") != PROJECT_QUEUE:
        raise PLIntakeLedgerError(f"{label} root/queue mismatch")
    schema_version = record.get("schema_version", 1)
    if schema_version >= 2:
        if (
            record.get("contract_id") != CUSTODY_CONTRACT_ID
            or record.get("contract_version") != CONTRACT_VERSION
            or record.get("delivery_contract_id") != DELIVERY_CONTRACT_ID
            or record.get("delivery_contract_version") != CONTRACT_VERSION
            or record.get("connection_id") != CONNECTION_ID
        ):
            raise PLIntakeLedgerError(f"{label} contract/version/connection anchor mismatch")
    if record.get("event_type") not in EVENT_TYPES or record.get("event_id") is None:
        raise PLIntakeLedgerError(f"{label} event identity/type invalid")
    if not isinstance(record.get("text"), str) or not record["text"]:
        raise PLIntakeLedgerError(f"{label} exact text missing")
    if record.get("text_sha256") != _sha(record["text"]):
        raise PLIntakeLedgerError(f"{label} exact text digest mismatch")
    if record.get("captured_at_utc") == "UNKNOWN" or record.get("captured_at_tehran") == "UNKNOWN":
        raise PLIntakeLedgerError(f"{label} capture timestamp is mandatory")
    capture_utc, capture_tehran = _normalize_source_times(
        record["captured_at_utc"], record["captured_at_tehran"]
    )
    if capture_utc != record["captured_at_utc"] or capture_tehran != record["captured_at_tehran"]:
        raise PLIntakeLedgerError(f"{label} capture timestamp pair mismatch")
    if record.get("source_event_time_utc") == "UNKNOWN" and record.get("source_event_time_tehran") != "UNKNOWN":
        raise PLIntakeLedgerError(f"{label} source time pair is incomplete")
    if record.get("source_event_time_tehran") == "UNKNOWN" and record.get("source_event_time_utc") != "UNKNOWN":
        raise PLIntakeLedgerError(f"{label} source time pair is incomplete")
    source_utc, source_tehran = _normalize_source_times(
        record["source_event_time_utc"], record["source_event_time_tehran"]
    )
    if source_utc != record["source_event_time_utc"] or source_tehran != record["source_event_time_tehran"]:
        raise PLIntakeLedgerError(f"{label} source timestamp pair mismatch")


class VerbatimCustody:
    """Immutable event references and separately versioned editable working copies."""

    def __init__(self, ledger: GoalInteractionLedger, *, clock: Callable[[], datetime] | None = None):
        self.ledger = ledger
        self.clock = clock

    def _records(self, marker: str) -> list[dict[str, Any]]:
        return self.ledger._all(marker)

    def _one(self, marker: str, key: str, identity: str) -> dict[str, Any]:
        matches = [item for item in self._records(marker) if item.get(key) == identity]
        if len(matches) != 1:
            raise PLIntakeLedgerError(
                f"expected exactly one {marker} record for {identity}; found {len(matches)}"
            )
        return matches[0]

    def _ref(self, marker: str, key: str, identity: str) -> str:
        matches = [(value, comment) for value, comment in self.ledger.ledger._records(marker)
                   if value.get(key) == identity]
        if len(matches) != 1:
            raise PLIntakeLedgerError(
                f"expected exactly one {marker} receipt for {identity}; found {len(matches)}"
            )
        return self.ledger.ledger._ref(matches[0][1])

    def read_events(self, *, goal_id: str | None = None, thread_id: str | None = None) -> list[dict[str, Any]]:
        rows = [item for item in self._records(REFERENCE_MARKER)
                if (goal_id is None or item.get("goal_id") == goal_id)
                and (thread_id is None or item.get("thread_id") == thread_id)]
        all_rows = self._records(REFERENCE_MARKER)
        by_id: dict[str, dict[str, Any]] = {}
        for item in all_rows:
            _verify_seal(item, "event reference")
            event_id = item["event_id"]
            if event_id in by_id:
                raise PLIntakeLedgerError("duplicate event ID in immutable reference ledger")
            by_id[event_id] = item

        per_thread: dict[tuple[str, str], list[dict[str, Any]]] = {}
        for item in all_rows:
            per_thread.setdefault((item["goal_id"], item["thread_id"]), []).append(item)
        for group in per_thread.values():
            group.sort(key=lambda item: item["event_sequence"])
            previous_id = None
            previous_hash = None
            for expected_sequence, event in enumerate(group, start=1):
                if (event["event_sequence"] != expected_sequence
                    or event["previous_event_id"] != previous_id
                    or event["previous_event_integrity_sha256"] != previous_hash):
                    raise PLIntakeLedgerError("event sequence/hash chain mismatch")
                if expected_sequence > 1 and event["captured_at_utc"] < group[expected_sequence - 2]["captured_at_utc"]:
                    raise PLIntakeLedgerError("capture clock moved backwards within event thread")
                previous_id = event["event_id"]
                previous_hash = event["integrity_sha256"]

        for item in all_rows:
            related = item.get("related_input_event_ids", [])
            if item["event_type"] == "IN":
                if related:
                    raise PLIntakeLedgerError("IN events cannot claim causal parent IN events")
                continue
            if (not isinstance(related, list) or not related
                or any(not isinstance(value, str) or not value.strip() for value in related)
                or len(set(related)) != len(related)):
                raise PLIntakeLedgerError("OUT must cite one or more unique prior IN event IDs")
            for event_id in related:
                source = by_id.get(event_id)
                if (source is None or source["event_type"] != "IN"
                    or source["goal_id"] != item["goal_id"]):
                    raise PLIntakeLedgerError("OUT references an unknown, non-IN, or foreign-goal event")
                if source["captured_at_utc"] > item["captured_at_utc"]:
                    raise PLIntakeLedgerError("OUT cannot precede a cited IN event")
        rows.sort(key=lambda item: (
            item["goal_id"], item["thread_id"], item["event_sequence"]
        ))
        return rows

    def read_reference(self, event_id: str) -> dict[str, Any]:
        record = self._one(REFERENCE_MARKER, "event_id", event_id)
        _verify_seal(record, "event reference")
        self.read_events(goal_id=record["goal_id"])
        return record

    def read_working_copies(self, event_id: str) -> list[dict[str, Any]]:
        reference = self.read_reference(event_id)
        rows = [item for item in self._records(WORKING_MARKER)
                if item.get("source_event_id") == event_id]
        rows.sort(key=lambda item: item.get("working_version", 0))
        previous_id = None
        for expected_version, row in enumerate(rows, start=1):
            if row.get("integrity_sha256") != _integrity(row):
                raise PLIntakeLedgerError("working copy integrity mismatch")
            if (row.get("working_version") != expected_version
                or row.get("previous_working_copy_id") != previous_id
                or row.get("working_copy_id") != f"{event_id}:WORK:v{expected_version}"
                or row.get("source_reference_integrity_sha256") != reference["integrity_sha256"]):
                raise PLIntakeLedgerError("working-copy version/source chain mismatch")
            if not isinstance(row.get("working_text"), str) or not row["working_text"]:
                raise PLIntakeLedgerError("working-copy text missing")
            if row.get("working_text_sha256") != _sha(row.get("working_text", "")):
                raise PLIntakeLedgerError("working-copy text digest mismatch")
            if row.get("captured_at_utc") == "UNKNOWN" or row.get("captured_at_tehran") == "UNKNOWN":
                raise PLIntakeLedgerError("working-copy capture timestamp missing")
            capture_utc, capture_tehran = _normalize_source_times(
                row["captured_at_utc"], row["captured_at_tehran"]
            )
            if capture_utc != row["captured_at_utc"] or capture_tehran != row["captured_at_tehran"]:
                raise PLIntakeLedgerError("working-copy capture timestamp pair mismatch")
            if row.get("project_root") != PROJECT_ROOT or row.get("queue") != PROJECT_QUEUE:
                raise PLIntakeLedgerError("working-copy root/queue mismatch")
            if row.get("schema_version", 1) >= 2 and (
                row.get("contract_id") != CUSTODY_CONTRACT_ID
                or row.get("contract_version") != CONTRACT_VERSION
                or row.get("delivery_contract_id") != DELIVERY_CONTRACT_ID
                or row.get("delivery_contract_version") != CONTRACT_VERSION
                or row.get("connection_id") != CONNECTION_ID
            ):
                raise PLIntakeLedgerError("working-copy contract/version/connection anchor mismatch")
            previous_id = row["working_copy_id"]
        return rows

    def _ensure_initial_working_copy(self, reference: dict[str, Any]) -> tuple[str, str]:
        event_id = reference["event_id"]
        rows = self.read_working_copies(event_id)
        if rows:
            latest = rows[-1]
            return latest["working_copy_id"], self._ref(
                WORKING_MARKER, "working_copy_id", latest["working_copy_id"]
            )
        captured_utc, captured_tehran = _now_pair(self.clock)
        working_id = f"{event_id}:WORK:v1"
        working = _seal({
            "schema_version": 2,
            "contract_id": CUSTODY_CONTRACT_ID,
            "contract_version": CONTRACT_VERSION,
            "delivery_contract_id": DELIVERY_CONTRACT_ID,
            "delivery_contract_version": CONTRACT_VERSION,
            "connection_id": CONNECTION_ID,
            "project_root": PROJECT_ROOT,
            "queue": PROJECT_QUEUE,
            "source_event_id": event_id,
            "source_reference_integrity_sha256": reference["integrity_sha256"],
            "working_copy_id": working_id,
            "working_version": 1,
            "previous_working_copy_id": None,
            "event_type": reference["event_type"],
            "goal_id": reference["goal_id"],
            "thread_id": reference["thread_id"],
            "working_text": reference["text"],
            "working_text_sha256": reference["text_sha256"],
            "captured_at_utc": captured_utc,
            "captured_at_tehran": captured_tehran,
            "change_reason": "Initial exact verbatim copy of immutable reference",
            "state": "EDITABLE_WORKING_COPY",
            "reference_mutated": False,
        })
        ref = self.ledger._append(WORKING_MARKER, "working_copy_id", working)
        observed = self._one(WORKING_MARKER, "working_copy_id", working_id)
        if observed != working:
            raise PLIntakeLedgerError("initial working-copy exact read-back mismatch")
        self.read_working_copies(event_id)
        return working_id, ref

    def capture_event(
        self, *, goal_id: str, thread_id: str, event_type: str,
        text: str, event_id: str | None = None,
        related_input_event_ids: list[str] | None = None,
        source_event_time_utc: str = "UNKNOWN",
        source_event_time_tehran: str = "UNKNOWN",
    ) -> dict[str, Any]:
        """Append one independent IN or OUT event. No matching pair is required."""
        if not all(isinstance(value, str) and value.strip()
                   for value in (goal_id, thread_id)):
            raise PLIntakeLedgerError("goal_id and thread_id are required")
        if event_id is not None and (not isinstance(event_id, str) or not event_id.strip()):
            raise PLIntakeLedgerError("event_id must be a non-empty string when supplied")
        if event_type not in EVENT_TYPES:
            raise PLIntakeLedgerError("event_type must be IN or OUT")
        if not isinstance(text, str) or not text:
            raise PLIntakeLedgerError("complete original event text is required")
        related = list(related_input_event_ids or [])
        if event_type == "IN" and related:
            raise PLIntakeLedgerError("IN events cannot have related_input_event_ids")
        if event_type == "OUT" and (
            not related or any(not isinstance(item, str) or not item.strip() for item in related)
            or len(set(related)) != len(related)
        ):
            raise PLIntakeLedgerError("OUT requires one or more unique related input event IDs")
        source_utc, source_tehran = _normalize_source_times(
            source_event_time_utc, source_event_time_tehran
        )
        expected_payload = {
            "goal_id": goal_id, "thread_id": thread_id, "event_id": event_id,
            "event_type": event_type, "text": text, "text_sha256": _sha(text),
            "related_input_event_ids": related,
            "source_event_time_utc": source_utc,
            "source_event_time_tehran": source_tehran,
        }
        existing = [item for item in self._records(REFERENCE_MARKER)
                    if item.get("event_id") == event_id]
        if len(existing) > 1:
            raise PLIntakeLedgerError("duplicate immutable event ID")
        if existing:
            observed = existing[0]
            _verify_seal(observed, "event reference")
            self.read_events(goal_id=goal_id)
            if any(observed.get(key) != value for key, value in expected_payload.items()):
                raise PLIntakeLedgerError("immutable event ID reused with different source content")
            working_id, working_ref = self._ensure_initial_working_copy(observed)
            return self._receipt(observed, working_id, self._ref(
                REFERENCE_MARKER, "event_id", event_id
            ), working_ref, idempotent=True)

        prior_events = self.read_events(goal_id=goal_id, thread_id=thread_id)
        sequence = len(prior_events) + 1
        previous = prior_events[-1] if prior_events else None
        all_by_id = {item["event_id"]: item for item in self._records(REFERENCE_MARKER)}
        if event_type == "OUT":
            for related_id in related:
                source = all_by_id.get(related_id)
                if (source is None or source.get("event_type") != "IN"
                    or source.get("goal_id") != goal_id):
                    raise PLIntakeLedgerError("OUT related input must already exist in the same goal")
                self.read_reference(related_id)
        captured_utc, captured_tehran = _now_pair(self.clock)
        if event_id is None:
            compact_capture = (captured_utc.replace("-", "").replace(":", "")
                               .replace(".", ""))
            event_id = f"PALANG-{event_type}-{compact_capture}-{uuid.uuid4().hex}"
        if previous and captured_utc < previous["captured_at_utc"]:
            raise PLIntakeLedgerError("capture clock moved backwards; event not appended")
        reference = _seal({
            "schema_version": 2,
            "contract_id": CUSTODY_CONTRACT_ID,
            "contract_version": CONTRACT_VERSION,
            "delivery_contract_id": DELIVERY_CONTRACT_ID,
            "delivery_contract_version": CONTRACT_VERSION,
            "connection_id": CONNECTION_ID,
            "project_root": PROJECT_ROOT,
            "queue": PROJECT_QUEUE,
            "event_id": event_id,
            "event_type": event_type,
            "role": "USER" if event_type == "IN" else "ASSISTANT",
            "goal_id": goal_id,
            "thread_id": thread_id,
            "event_sequence": sequence,
            "previous_event_id": previous["event_id"] if previous else None,
            "previous_event_integrity_sha256": previous["integrity_sha256"] if previous else None,
            "related_input_event_ids": related,
            "text": text,
            "text_sha256": _sha(text),
            "source_event_time_utc": source_utc,
            "source_event_time_tehran": source_tehran,
            "captured_at_utc": captured_utc,
            "captured_at_tehran": captured_tehran,
            "state": "IMMUTABLE_REFERENCE",
            "edit_policy": "NEVER_EDIT_OR_OVERWRITE; CORRECTIONS_ARE_NEW_EVENTS",
        })
        reference_ref = self.ledger._append(REFERENCE_MARKER, "event_id", reference)
        observed = self._one(REFERENCE_MARKER, "event_id", event_id)
        if observed != reference:
            raise PLIntakeLedgerError("immutable event independent exact read-back mismatch")
        self.read_events(goal_id=goal_id)
        working_id, working_ref = self._ensure_initial_working_copy(reference)
        return self._receipt(observed, working_id, reference_ref, working_ref, idempotent=False)

    def _receipt(
        self, reference: dict[str, Any], working_id: str,
        reference_ref: str, working_ref: str, *, idempotent: bool,
    ) -> dict[str, Any]:
        related_outputs = [
            item["event_id"] for item in self._records(REFERENCE_MARKER)
            if item.get("event_type") == "OUT"
            and reference["event_id"] in item.get("related_input_event_ids", [])
        ] if reference["event_type"] == "IN" else []
        return {
            "event_id": reference["event_id"],
            "event_type": reference["event_type"],
            "goal_id": reference["goal_id"],
            "thread_id": reference["thread_id"],
            "event_sequence": reference["event_sequence"],
            "text_sha256": reference["text_sha256"],
            "captured_at_utc": reference["captured_at_utc"],
            "captured_at_tehran": reference["captured_at_tehran"],
            "source_event_time_utc": reference["source_event_time_utc"],
            "source_event_time_tehran": reference["source_event_time_tehran"],
            "related_input_event_ids": reference["related_input_event_ids"],
            "related_output_event_ids": related_outputs,
            "input_state": (
                "OPEN_NO_OUTPUT_YET" if reference["event_type"] == "IN" and not related_outputs
                else "HAS_RELATED_OUTPUTS" if reference["event_type"] == "IN"
                else None
            ),
            "reference_id": reference["event_id"],
            "reference_integrity_sha256": reference["integrity_sha256"],
            "reference_ref": reference_ref,
            "working_copy_id": working_id,
            "working_copy_ref": working_ref,
            "reference_readback": "VERIFIED",
            "working_copy_readback": "VERIFIED",
            "reference_mutated": False,
            "idempotent": idempotent,
        }

    def append_working_copy_revision(
        self, event_id: str, *, text: str, reason: str,
    ) -> dict[str, Any]:
        """Append an editable derivative. The immutable event reference is untouched."""
        reference = self.read_reference(event_id)
        if not isinstance(text, str) or not text:
            raise PLIntakeLedgerError("working-copy text must be non-empty")
        if not isinstance(reason, str) or not reason.strip():
            raise PLIntakeLedgerError("working-copy revision reason is required")
        rows = self.read_working_copies(event_id)
        latest = rows[-1] if rows else None
        if latest and latest["working_text"] == text:
            return {
                "working_copy_id": latest["working_copy_id"],
                "working_copy_ref": self._ref(
                    WORKING_MARKER, "working_copy_id", latest["working_copy_id"]
                ),
                "idempotent": True,
                "reference_mutated": False,
            }
        version = len(rows) + 1
        working_id = f"{event_id}:WORK:v{version}"
        captured_utc, captured_tehran = _now_pair(self.clock)
        working = _seal({
            "schema_version": 2,
            "contract_id": CUSTODY_CONTRACT_ID,
            "contract_version": CONTRACT_VERSION,
            "delivery_contract_id": DELIVERY_CONTRACT_ID,
            "delivery_contract_version": CONTRACT_VERSION,
            "connection_id": CONNECTION_ID,
            "project_root": PROJECT_ROOT,
            "queue": PROJECT_QUEUE,
            "source_event_id": event_id,
            "source_reference_integrity_sha256": reference["integrity_sha256"],
            "working_copy_id": working_id,
            "working_version": version,
            "previous_working_copy_id": latest["working_copy_id"] if latest else None,
            "event_type": reference["event_type"],
            "goal_id": reference["goal_id"],
            "thread_id": reference["thread_id"],
            "working_text": text,
            "working_text_sha256": _sha(text),
            "captured_at_utc": captured_utc,
            "captured_at_tehran": captured_tehran,
            "change_reason": reason,
            "state": "EDITABLE_WORKING_COPY",
            "reference_mutated": False,
        })
        ref = self.ledger._append(WORKING_MARKER, "working_copy_id", working)
        observed = self._one(WORKING_MARKER, "working_copy_id", working_id)
        if observed != working:
            raise PLIntakeLedgerError("working-copy revision independent read-back mismatch")
        self.read_working_copies(event_id)
        return {
            "working_copy_id": working_id,
            "working_copy_ref": ref,
            "idempotent": False,
            "reference_mutated": False,
        }
