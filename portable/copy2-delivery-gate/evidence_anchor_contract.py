"""Append-only evidence anchor contract for Palang IN/OUT and receipts.

Every input, output, receipt, acknowledgement, and correction is an independent
record with its own immutable ID and timestamp. This module validates records;
it does not write or rewrite the ledger.
"""
from datetime import datetime, timezone, timedelta
from hashlib import sha256
import re
from zoneinfo import ZoneInfo

TEHRAN = ZoneInfo("Asia/Tehran")
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
UTC_Z_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?Z$")
RECORD_KINDS = {"INPUT", "OUTPUT", "RECEIPT", "ACK", "CORRECTION"}

class EvidenceAnchorError(ValueError):
    pass

def _parse_utc_z(value):
    if not isinstance(value, str) or not UTC_Z_RE.fullmatch(value):
        raise EvidenceAnchorError("occurred_at_utc must be canonical UTC-Z")
    try:
        return datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError as exc:
        raise EvidenceAnchorError("invalid occurred_at_utc") from exc

def _parse_tehran(value):
    if not isinstance(value, str):
        raise EvidenceAnchorError("occurred_at_tehran is required")
    try:
        dt = datetime.fromisoformat(value)
    except ValueError as exc:
        raise EvidenceAnchorError("invalid occurred_at_tehran") from exc
    if dt.tzinfo is None or dt.utcoffset() != timedelta(hours=3, minutes=30):
        raise EvidenceAnchorError("Tehran timestamp must carry the Asia/Tehran UTC+03:30 offset")
    return dt

def make_event(*, event_id, interaction_id, record_kind, occurred_at_utc,
               occurred_at_tehran, mission_id, task_id, connection_id,
               payload_text, parent_event_id=None):
    """Build one immutable record from exact source text and independently supplied time."""
    if record_kind not in RECORD_KINDS:
        raise EvidenceAnchorError("unsupported record_kind")
    if not isinstance(payload_text, str) or not payload_text:
        raise EvidenceAnchorError("payload_text must preserve the complete non-empty source")
    utc_dt = _parse_utc_z(occurred_at_utc)
    tehran_dt = _parse_tehran(occurred_at_tehran)
    if utc_dt != tehran_dt.astimezone(timezone.utc):
        raise EvidenceAnchorError("UTC and Tehran timestamps do not identify the same instant")
    for name, value in (("event_id", event_id), ("interaction_id", interaction_id),
                        ("mission_id", mission_id), ("task_id", task_id),
                        ("connection_id", connection_id)):
        if not isinstance(value, str) or not value.strip():
            raise EvidenceAnchorError(name + " is required")
    if parent_event_id is not None and (not isinstance(parent_event_id, str) or not parent_event_id.strip()):
        raise EvidenceAnchorError("parent_event_id must be a non-empty ID or null")
    return {
        "event_id": event_id,
        "interaction_id": interaction_id,
        "record_kind": record_kind,
        "occurred_at_utc": occurred_at_utc,
        "occurred_at_tehran": occurred_at_tehran,
        "mission_id": mission_id,
        "task_id": task_id,
        "connection_id": connection_id,
        "parent_event_id": parent_event_id,
        "payload_text": payload_text,
        "payload_sha256": sha256(payload_text.encode("utf-8")).hexdigest(),
        "append_only": True,
    }

def validate_event_record(record, *, prior_event_ids=(), prior_utc_timestamps=()):
    if not isinstance(record, dict):
        raise EvidenceAnchorError("event record must be an object")
    required = ("event_id", "interaction_id", "record_kind", "occurred_at_utc",
                "occurred_at_tehran", "mission_id", "task_id", "connection_id",
                "payload_text", "payload_sha256", "append_only")
    missing = [key for key in required if key not in record]
    if missing:
        raise EvidenceAnchorError("missing event fields: " + ",".join(missing))
    if record["event_id"] in set(prior_event_ids):
        raise EvidenceAnchorError("event_id is not unique")
    if record["occurred_at_utc"] in set(prior_utc_timestamps):
        raise EvidenceAnchorError("each event needs its own independent UTC timestamp")
    rebuilt = make_event(
        event_id=record["event_id"],
        interaction_id=record["interaction_id"],
        record_kind=record["record_kind"],
        occurred_at_utc=record["occurred_at_utc"],
        occurred_at_tehran=record["occurred_at_tehran"],
        mission_id=record["mission_id"],
        task_id=record["task_id"],
        connection_id=record["connection_id"],
        payload_text=record["payload_text"],
        parent_event_id=record.get("parent_event_id"),
    )
    if record["payload_sha256"] != rebuilt["payload_sha256"]:
        raise EvidenceAnchorError("payload_sha256 does not match the exact source text")
    if record["append_only"] is not True:
        raise EvidenceAnchorError("event record must be append-only")
    return True


def validate_ledger(records):
    """Validate a whole append-only IN/OUT/receipt/ACK/correction stream.

    Every record must have a globally unique event_id and UTC instant.
    Append order must be strictly chronological. OUTPUT must link to its
    prior INPUT; RECEIPT, ACK and CORRECTION must link to an earlier record.
    This is validation only: callers remain responsible for durable append
    and independent read-back from the private ledger.
    """
    if not isinstance(records, list) or not records:
        raise EvidenceAnchorError("ledger must be a non-empty list")
    prior_ids = set()
    prior_times = set()
    prior_by_id = {}
    last_utc = None
    for index, record in enumerate(records):
        validate_event_record(
            record,
            prior_event_ids=prior_ids,
            prior_utc_timestamps=prior_times,
        )
        current_utc = _parse_utc_z(record["occurred_at_utc"])
        if last_utc is not None and current_utc <= last_utc:
            raise EvidenceAnchorError("append-only ledger timestamps must increase strictly")
        parent_id = record.get("parent_event_id")
        kind = record["record_kind"]
        if kind == "INPUT":
            if parent_id is not None and parent_id not in prior_by_id:
                raise EvidenceAnchorError("INPUT parent must already exist or be null")
        else:
            if not isinstance(parent_id, str) or parent_id not in prior_by_id:
                raise EvidenceAnchorError(kind + " must point to an earlier event anchor")
        if kind == "OUTPUT":
            parent = prior_by_id[parent_id]
            if parent["record_kind"] != "INPUT":
                raise EvidenceAnchorError("OUTPUT parent must be an INPUT record")
            if parent["interaction_id"] != record["interaction_id"]:
                raise EvidenceAnchorError("OUTPUT interaction_id must match its INPUT")
        if kind == "ACK":
            parent = prior_by_id[parent_id]
            if parent["record_kind"] not in {"RECEIPT", "OUTPUT"}:
                raise EvidenceAnchorError("ACK must point to an OUTPUT or RECEIPT")
        if kind == "RECEIPT":
            parent = prior_by_id[parent_id]
            if parent["record_kind"] not in {"OUTPUT", "INPUT"}:
                raise EvidenceAnchorError("RECEIPT must point to the exact delivered record")
        if kind == "CORRECTION":
            prior_by_id[parent_id]  # A correction is additive and points to its source.
        prior_ids.add(record["event_id"])
        prior_times.add(record["occurred_at_utc"])
        prior_by_id[record["event_id"]] = record
        last_utc = current_utc
    return True

def validate_input_output_pair(input_event, output_event, *, prior_event_ids=(),
                               prior_utc_timestamps=()):
    """IN and OUT must be two separately timestamped, linked immutable records."""
    validate_event_record(input_event, prior_event_ids=prior_event_ids,
                          prior_utc_timestamps=prior_utc_timestamps)
    ids = set(prior_event_ids) | {input_event["event_id"]}
    times = set(prior_utc_timestamps) | {input_event["occurred_at_utc"]}
    validate_event_record(output_event, prior_event_ids=ids,
                          prior_utc_timestamps=times)
    if input_event["record_kind"] != "INPUT" or output_event["record_kind"] != "OUTPUT":
        raise EvidenceAnchorError("pair must contain one INPUT and one OUTPUT")
    if input_event["interaction_id"] != output_event["interaction_id"]:
        raise EvidenceAnchorError("IN and OUT must share their interaction_id")
    if output_event.get("parent_event_id") != input_event["event_id"]:
        raise EvidenceAnchorError("OUT must point to the exact IN event_id")
    if _parse_utc_z(output_event["occurred_at_utc"]) <= _parse_utc_z(input_event["occurred_at_utc"]):
        raise EvidenceAnchorError("OUT timestamp must be later than its IN timestamp")
    return True
