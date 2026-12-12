"""Synthetic-only daily mission model for Palang's A/B/C engine.

This model is an executable contract fixture, not a production executor.
It demonstrates one existing task, one carried-forward compensation, strict
execution evidence, C-after-B timing, and separate delivery/ACK transitions.
No private payloads, tokens, network calls, or production endpoints are used.
"""
from __future__ import annotations

from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
from zoneinfo import ZoneInfo

SHA_RE = re.compile(r"^(?:[0-9a-f]{40}|[0-9a-f]{64})$")
ROLES = ("A", "B", "C")
MIN_C_GAP_SECONDS = 60 * 60


class ModelError(ValueError):
    """Raised when a synthetic state transition violates the contract."""


DEFAULT_SCHEDULE_PATH = Path(__file__).resolve().parents[2] / "config" / "palang_daily_schedule.json"


def load_daily_schedule(schedule_config: dict | None = None) -> dict:
    """Load and validate the one shared A/B/C schedule configuration."""
    if schedule_config is None:
        try:
            with DEFAULT_SCHEDULE_PATH.open("r", encoding="utf-8") as handle:
                schedule_config = json.load(handle)
        except (OSError, json.JSONDecodeError) as exc:
            raise ModelError("canonical daily schedule config is unavailable or invalid") from exc
    if not isinstance(schedule_config, dict) or schedule_config.get("schema_version") != 1:
        raise ModelError("daily schedule schema_version must be 1")
    revision = schedule_config.get("schedule_revision")
    timezone_name = schedule_config.get("timezone")
    phases = schedule_config.get("phases")
    if not isinstance(revision, str) or not revision.strip():
        raise ModelError("schedule_revision is required")
    if not isinstance(timezone_name, str) or not timezone_name.strip():
        raise ModelError("schedule timezone is required")
    try:
        ZoneInfo(timezone_name)
    except Exception as exc:
        raise ModelError("schedule timezone is not a valid IANA zone") from exc
    if not isinstance(phases, list) or [row.get("role") if isinstance(row, dict) else None for row in phases] != list(ROLES):
        raise ModelError("schedule must define roles A, B and C exactly once and in order")
    previous_minutes = -1
    normalized = []
    for row in phases:
        phase_name, clock = row.get("phase"), row.get("time")
        if not isinstance(phase_name, str) or not phase_name.strip():
            raise ModelError("each phase requires a non-empty phase name")
        if not isinstance(clock, str) or not re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d", clock):
            raise ModelError("phase time must use strict 24-hour HH:MM format")
        hour, minute = map(int, clock.split(":"))
        minutes = hour * 60 + minute
        if minutes <= previous_minutes:
            raise ModelError("A/B/C times must be strictly increasing in local-day order")
        previous_minutes = minutes
        normalized.append({"role": row["role"], "phase": phase_name, "time": clock})
    return {
        "schema_version": 1,
        "schedule_revision": revision,
        "timezone": timezone_name,
        "phases": normalized,
    }


def parse_utc(value: str) -> datetime:
    if not isinstance(value, str) or not value.endswith("Z"):
        raise ModelError("timestamp must be canonical UTC ending in Z")
    try:
        parsed = datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError as exc:
        raise ModelError("timestamp is not valid ISO-8601 UTC") from exc
    return parsed


def qualifies_execution(evidence: dict) -> bool:
    """Return true only for the complete synthetic execution proof bundle."""
    if not isinstance(evidence, dict):
        return False
    source = evidence.get("source_sha")
    tested = evidence.get("tested_sha")
    if not isinstance(source, str) or not SHA_RE.fullmatch(source):
        return False
    if tested != source:
        return False
    if evidence.get("ci_conclusion") != "success":
        return False
    for key in ("normal_test_count", "clean_test_count"):
        count = evidence.get(key)
        if isinstance(count, bool) or not isinstance(count, int) or count <= 0:
            return False
    if not isinstance(evidence.get("executed_result_id"), str) or not evidence["executed_result_id"].strip():
        return False
    if evidence.get("private_receipt_readback") is not True:
        return False
    try:
        parse_utc(evidence.get("completed_at_utc"))
    except ModelError:
        return False
    return True


def c_gate(b_evidence: dict | None, c_started_at_utc: str) -> dict:
    """C is independent and remains held until B proof plus a full 60 minutes."""
    if not qualifies_execution(b_evidence):
        return {"decision": "HOLD", "reason": "B evidence is incomplete", "quota_allowed": False}
    try:
        c_started = parse_utc(c_started_at_utc)
        b_completed = parse_utc(b_evidence["completed_at_utc"])
    except ModelError as exc:
        return {"decision": "HOLD", "reason": str(exc), "quota_allowed": False}
    elapsed = (c_started - b_completed).total_seconds()
    if elapsed < MIN_C_GAP_SECONDS:
        return {"decision": "HOLD", "reason": "less than 60 minutes after B completion",
                "elapsed_seconds": elapsed, "quota_allowed": False}
    return {"decision": "RELEASE", "reason": "B proof valid and 60-minute gap elapsed",
            "elapsed_seconds": elapsed, "quota_allowed": True}


def reconcile_compensation(existing: dict | None, *, task_id: str | None,
                           slot_id: str, failed_or_unverified: bool) -> dict | None:
    """Carry one OPEN compensation; never invent a task or duplicate a task debt."""
    if existing is not None:
        if existing.get("status") != "OPEN" or existing.get("quota_count") != 0:
            raise ModelError("existing compensation must remain OPEN / quota_count=0")
        if existing.get("task_id") != task_id:
            raise ModelError("existing compensation belongs to a different task")
        return dict(existing)
    if not task_id or not failed_or_unverified:
        return None
    return {
        "compensation_id": "SYNTH-COMP-" + slot_id,
        "task_id": task_id,
        "status": "OPEN",
        "quota_count": 0,
        "quota_state": "UNUSED",
    }


class AppendOnlyLedger:
    """Small in-memory append-only event store with idempotent exact replay."""
    def __init__(self):
        self._events = {}

    def append(self, event_id: str, event: dict) -> str:
        if not isinstance(event_id, str) or not event_id.strip() or not isinstance(event, dict):
            raise ModelError("event ID and object payload are required")
        digest = hashlib.sha256(repr(sorted(event.items())).encode("utf-8")).hexdigest()
        prior = self._events.get(event_id)
        if prior is not None:
            if prior["digest"] != digest:
                raise ModelError("immutable event ID conflict")
            return digest
        self._events[event_id] = {"event": dict(event), "digest": digest}
        return digest

    def readback(self, event_id: str) -> dict:
        if event_id not in self._events:
            raise ModelError("event not found")
        return dict(self._events[event_id]["event"])


class DeliveryMachine:
    """PREPARE → SEAL → verified SEND → separate ACK."""
    def __init__(self, out_sha256: str):
        if not isinstance(out_sha256, str) or not re.fullmatch(r"[0-9a-f]{64}", out_sha256):
            raise ModelError("OUT payload SHA-256 is required")
        self.out_sha256 = out_sha256
        self.events = []
        self.status = "NOT_PREPARED"

    def prepare(self):
        if self.status != "NOT_PREPARED":
            raise ModelError("PREPARE is allowed exactly once")
        self.events.append("PREPARE")
        self.status = "PREPARED"

    def seal(self, readback_sha256: str):
        if self.status != "PREPARED" or readback_sha256 != self.out_sha256:
            raise ModelError("SEAL requires exact OUT read-back")
        self.events.append("SEAL")
        self.status = "SEALED"

    def send(self, transport_receipt: dict):
        if self.status != "SEALED":
            raise ModelError("SEND requires SEALED state")
        required = ("adapter_id", "receipt_id", "payload_sha256")
        if not isinstance(transport_receipt, dict) or any(
            not isinstance(transport_receipt.get(k), str) or not transport_receipt[k].strip()
            for k in required
        ):
            raise ModelError("verified transport receipt is incomplete")
        if transport_receipt["payload_sha256"] != self.out_sha256:
            raise ModelError("transport receipt is bound to another payload")
        self.events.append("SEND")
        self.status = "SENT"

    def acknowledge(self, receiver_ack_id: str):
        if self.status != "SENT" or not isinstance(receiver_ack_id, str) or not receiver_ack_id.strip():
            raise ModelError("ACK requires a prior verified SEND and receiver evidence")
        self.events.append("ACK")
        self.status = "ACKED"


def build_compensation_dispatch_plan(obligations: list, existing_task_ids: list,
                                     phase_role: str, queue_id: str = "NEXT-051") -> dict:
    """Select one linked OPEN compensation; quarantine stale/unlinked records.

    Read-model only. No task, compensation, lease, ledger write or quota is
    created. Exactly one existing NEXT-051 item may be selected at a time.
    """
    if not isinstance(obligations, list) or not isinstance(existing_task_ids, list):
        raise ModelError("obligations and existing task IDs must be lists")
    if phase_role not in ROLES:
        raise ModelError("an explicit A/B/C phase role is required")
    if not isinstance(queue_id, str) or not queue_id.strip():
        raise ModelError("sole queue ID is required")
    known = set()
    for task_id in existing_task_ids:
        if not isinstance(task_id, str) or not task_id.strip():
            raise ModelError("existing task IDs must be explicit non-empty strings")
        known.add(task_id)
    rows, ready, seen = [], [], set()
    for row in obligations:
        if not isinstance(row, dict):
            raise ModelError("compensation row must be an object")
        cid = row.get("compensation_id") or row.get("obligation_id")
        if not isinstance(cid, str) or not cid.strip() or cid in seen:
            raise ModelError("compensation ID missing or duplicated")
        seen.add(cid)
        status = row.get("status")
        task_id = row.get("source_task_id") or row.get("task_id")
        source_queue = row.get("sole_queue") or row.get("mission_queue") or row.get("queue")
        source_role = row.get("role")
        quota = row.get("quota_count", 0)
        if isinstance(quota, bool) or not isinstance(quota, int) or quota < 0:
            raise ModelError("quota_count must be a non-negative integer")
        if status in {"USED", "CLOSED", "RESOLVED"}:
            state = "HISTORICAL_NOT_DISPATCHABLE"
        elif status != "OPEN":
            state = "STATUS_NOT_OPEN_OR_UNVERIFIED"
        elif quota != 0:
            state = "OPEN_QUOTA_CONFLICT"
        elif not isinstance(task_id, str) or not task_id.strip():
            state = "OPEN_UNLINKED_NO_TASK_ID"
        elif task_id not in known:
            state = "OPEN_TASK_NOT_IN_EXISTING_QUEUE"
        elif source_role != phase_role:
            state = "OPEN_WRONG_SOURCE_ROLE"
        elif source_queue != queue_id:
            state = "OPEN_QUEUE_NOT_VERIFIED"
        else:
            state = "READY"
            ready.append((cid, task_id))
        rows.append({"compensation_id": cid, "task_id": task_id,
                     "source_queue": source_queue, "source_role": source_role,
                     "phase_role": phase_role, "status": status,
                     "quota_count": quota, "dispatch_state": state})
    selected = None
    if ready:
        cid, task_id = ready[0]
        selected = {"compensation_id": cid, "task_id": task_id,
                    "queue_id": queue_id, "phase_role": phase_role,
                    "dispatch_policy": "ONE_AT_A_TIME_EXISTING_TASK_ONLY",
                    "task_created": False, "compensation_created": False,
                    "quota_count": 0}
        for row in rows:
            if row["dispatch_state"] == "READY" and row["compensation_id"] != cid:
                row["dispatch_state"] = "READY_QUEUED_BEHIND_SELECTED"
    return {"queue_id": queue_id, "selected": selected, "rows": rows,
            "new_tasks_created": 0, "new_compensations_created": 0,
            "quota_count": 0}


def simulate_daily_cycle(*, task_id: str | None, existing_compensation: dict | None = None,
                         schedule_config: dict | None = None) -> dict:
    """Project one existing task using the shared, changeable A/B/C schedule."""
    config = load_daily_schedule(schedule_config)
    compensation = reconcile_compensation(
        existing_compensation, task_id=task_id, slot_id="A-2026-12-13",
        failed_or_unverified=False,
    )
    if compensation is not None and compensation.get("role") not in ROLES:
        raise ModelError("existing compensation source role must be A/B/C")
    phases = [
        {"role": row["role"], "phase": row["phase"], "task_id": task_id,
         "scheduled_time": row["time"], "timezone": config["timezone"],
         "schedule_revision": config["schedule_revision"]}
        for row in config["phases"]
    ]
    if tuple(x["role"] for x in phases) != ROLES:
        raise ModelError("A/B/C phase sequence is invalid")
    for phase in phases:
        owns_compensation = compensation is not None and phase["role"] == compensation["role"]
        phase["compensation_claim_id"] = compensation.get("compensation_id") if owns_compensation else None
        phase["compensation_claim_state"] = compensation.get("status") if owns_compensation else "NOT_APPLICABLE"
    return {
        "mode": "SYNTHETIC_ONLY",
        "schedule_revision": config["schedule_revision"],
        "task_created": False,
        "queue_created": False,
        "phases": phases,
        "compensation": compensation,
        "execution": "NOT_EXECUTED",
        "delivery": "NOT_RECORDED",
        "receiver_ack": "NOT_VERIFIED",
        "owner_ack": "NOT_VERIFIED",
        "gpr": "OFF",
        "quota_count": 0,
    }
