"""Synthetic-only daily mission model for Palang's A/B/C engine.

This model is an executable contract fixture, not a production executor.
It demonstrates one existing task, one carried-forward compensation, strict
execution evidence, C-after-B timing, and separate delivery/ACK transitions.
No private payloads, tokens, network calls, or production endpoints are used.
"""
from __future__ import annotations

from datetime import datetime
import hashlib
import re

SHA_RE = re.compile(r"^(?:[0-9a-f]{40}|[0-9a-f]{64})$")
ROLES = ("A", "B", "C")
MIN_C_GAP_SECONDS = 60 * 60


class ModelError(ValueError):
    """Raised when a synthetic state transition violates the contract."""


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


def simulate_daily_cycle(*, task_id: str | None, existing_compensation: dict | None = None) -> dict:
    """Exercise all three phase projections without executing production work."""
    phases = [
        {"role": "A", "phase": "RECONCILE", "task_id": task_id},
        {"role": "B", "phase": "IMPLEMENT_VALIDATE", "task_id": task_id},
        {"role": "C", "phase": "INDEPENDENT_GATE", "task_id": task_id},
    ]
    if tuple(x["role"] for x in phases) != ROLES:
        raise ModelError("A/B/C phase sequence is invalid")
    compensation = reconcile_compensation(
        existing_compensation, task_id=task_id, slot_id="A-2026-12-13",
        failed_or_unverified=True,
    )
    return {
        "mode": "SYNTHETIC_ONLY",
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
