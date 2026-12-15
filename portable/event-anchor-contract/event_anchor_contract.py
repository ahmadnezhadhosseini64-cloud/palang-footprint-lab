"""Synthetic-safe event anchor contract with one stable event ID and unbounded revisions."""
from datetime import datetime, timezone, timedelta
from hashlib import sha256
import re

ALLOWED = {"INPUT", "OUTPUT", "TIME_BINDING", "RECEIPT", "ACK", "CORRECTION", "ROOT_SNAPSHOT", "SYNC"}
STABLE_EVENT_RE = re.compile(r"^EVT-[0-9]{4}$")
EVENT_VERSION_RE = re.compile(r"^(EVT-[0-9]{4})\.([0-9]{14,})$")
SHA_RE = re.compile(r"^(?:[0-9a-f]{40}|[0-9a-f]{64})$")
MIN_REVISION_WIDTH = 14

class AnchorError(ValueError):
    pass

def _utc(value):
    if not isinstance(value, str) or not value.endswith("Z"):
        raise AnchorError("canonical UTC-Z timestamp required")
    try:
        return datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError as exc:
        raise AnchorError("invalid UTC timestamp") from exc

def _validate_stable_event_id(stable_event_id):
    if not isinstance(stable_event_id, str) or not STABLE_EVENT_RE.fullmatch(stable_event_id):
        raise AnchorError("stable event ID must use EVT-NNNN")
    return stable_event_id

def first_event_version(stable_event_id):
    """Return revision one; the stable event number itself never increments."""
    stable_event_id = _validate_stable_event_id(stable_event_id)
    return f"{stable_event_id}.{'0' * (MIN_REVISION_WIDTH - 1)}1"

def _parse_event_version(event_version):
    if not isinstance(event_version, str):
        raise AnchorError("event version must be a string")
    match = EVENT_VERSION_RE.fullmatch(event_version)
    if not match:
        raise AnchorError("event version must be EVT-NNNN plus at least 14 decimal digits")
    stable_event_id, digits = match.groups()
    if not any(ch != "0" for ch in digits):
        raise AnchorError("event revision must be positive")
    return stable_event_id, digits

def next_event_version(current_event_version):
    """Increment a decimal revision as text; never parse through int/float."""
    stable_event_id, digits = _parse_event_version(current_event_version)
    chars = list(digits)
    carry = 1
    for index in range(len(chars) - 1, -1, -1):
        if carry == 0:
            break
        value = ord(chars[index]) - 48 + carry
        if value == 10:
            chars[index] = "0"
            carry = 1
        else:
            chars[index] = chr(48 + value)
            carry = 0
    if carry:
        chars.insert(0, "1")
    result = "".join(chars)
    if len(result) < MIN_REVISION_WIDTH:
        result = result.zfill(MIN_REVISION_WIDTH)
    return f"{stable_event_id}.{result}"

def make_event(*, event_id, interaction_id, kind, utc, tehran, payload,
               parent=None, stable_event_id=None, version_id=None,
               readback_verified=None):
    if kind not in ALLOWED:
        raise AnchorError("unsupported event kind")
    instant = _utc(utc)
    try:
        local = datetime.fromisoformat(tehran)
    except (TypeError, ValueError) as exc:
        raise AnchorError("invalid Tehran timestamp") from exc
    if local.utcoffset() != timedelta(hours=3, minutes=30) or local.astimezone(timezone.utc) != instant:
        raise AnchorError("UTC and Tehran must identify one instant")
    if not all(isinstance(value, str) and value.strip() for value in (event_id, interaction_id, payload)):
        raise AnchorError("event ID, interaction ID and payload required")
    record = {
        "event_id": event_id,
        "interaction_id": interaction_id,
        "kind": kind,
        "occurred_at_utc": utc,
        "occurred_at_tehran": tehran,
        "parent_event_id": parent,
        "payload": payload,
        "payload_sha256": sha256(payload.encode("utf-8")).hexdigest(),
        "append_only": True,
    }
    if stable_event_id is not None or version_id is not None:
        stable_event_id = _validate_stable_event_id(stable_event_id)
        parsed_stable, _ = _parse_event_version(version_id)
        if parsed_stable != stable_event_id or event_id != version_id:
            raise AnchorError("version ID must belong to the stable event and equal event_id")
        record["stable_event_id"] = stable_event_id
        record["version_id"] = version_id
    if readback_verified is not None:
        record["readback_verified"] = readback_verified
    return record

def build_current_pointer(*, stable_event_id, receipt, ledger_blob_sha, record_count):
    """Fail closed: the mutable pointer can advance only to a read-back RECEIPT."""
    stable_event_id = _validate_stable_event_id(stable_event_id)
    if not isinstance(receipt, dict) or receipt.get("kind") != "RECEIPT":
        raise AnchorError("current pointer must target a RECEIPT")
    if receipt.get("stable_event_id") != stable_event_id:
        raise AnchorError("receipt belongs to another stable event")
    version_id = receipt.get("version_id")
    parsed_stable, _ = _parse_event_version(version_id)
    if parsed_stable != stable_event_id or receipt.get("event_id") != version_id:
        raise AnchorError("receipt version does not match the stable event")
    if receipt.get("readback_verified") is not True:
        raise AnchorError("receipt must be independently read-back verified")
    if not isinstance(ledger_blob_sha, str) or not SHA_RE.fullmatch(ledger_blob_sha):
        raise AnchorError("canonical ledger blob SHA required")
    if isinstance(record_count, bool) or not isinstance(record_count, int) or record_count < 1:
        raise AnchorError("positive ledger record count required")
    return {
        "stable_event_id": stable_event_id,
        "current_version": version_id,
        "terminal_receipt_version": version_id,
        "ledger_blob_sha": ledger_blob_sha,
        "record_count": record_count,
        "status": "REGISTERED_READBACK_VERIFIED",
        "append_only": True,
    }

def validate_stream(events):
    if not isinstance(events, list) or not events:
        raise AnchorError("non-empty event stream required")
    ids, times, prior = set(), set(), {}
    latest_version_by_stable = {}
    for event in events:
        if not isinstance(event, dict) or event.get("kind") not in ALLOWED:
            raise AnchorError("invalid event record")
        event_id = event.get("event_id")
        occurred_at = event.get("occurred_at_utc")
        if event_id in ids or occurred_at in times:
            raise AnchorError("duplicate event ID or independent timestamp")
        payload = event.get("payload")
        expected = sha256(payload.encode("utf-8")).hexdigest() if isinstance(payload, str) else None
        if event.get("payload_sha256") != expected or event.get("append_only") is not True:
            raise AnchorError("payload digest or append-only flag mismatch")
        current = _utc(occurred_at)
        local = datetime.fromisoformat(event["occurred_at_tehran"])
        if local.utcoffset() != timedelta(hours=3, minutes=30) or local.astimezone(timezone.utc) != current:
            raise AnchorError("UTC/Tehran mismatch")
        parent_id = event.get("parent_event_id")
        if event["kind"] == "INPUT":
            if parent_id is not None and parent_id not in prior:
                raise AnchorError("INPUT parent missing")
        else:
            if not isinstance(parent_id, str) or parent_id not in prior:
                raise AnchorError("non-INPUT needs an earlier parent")
            if current <= _utc(prior[parent_id]["occurred_at_utc"]):
                raise AnchorError("child event must be later than parent")
        if event["kind"] == "OUTPUT":
            parent = prior[parent_id]
            if parent["kind"] != "INPUT" or parent["interaction_id"] != event["interaction_id"]:
                raise AnchorError("OUTPUT must link to matching INPUT")
        if event["kind"] == "TIME_BINDING" and prior[parent_id]["kind"] not in {"INPUT", "OUTPUT", "CORRECTION", "ROOT_SNAPSHOT", "SYNC"}:
            raise AnchorError("TIME_BINDING must link to a source event")
        if event["kind"] == "RECEIPT" and prior[parent_id]["kind"] not in {"INPUT", "OUTPUT", "TIME_BINDING", "CORRECTION", "ROOT_SNAPSHOT", "SYNC"}:
            raise AnchorError("RECEIPT must link to a verifiable source event")
        if event["kind"] == "ACK" and prior[parent_id]["kind"] not in {"OUTPUT", "RECEIPT"}:
            raise AnchorError("ACK must link to OUTPUT or RECEIPT")
        stable_event_id = event.get("stable_event_id")
        version_id = event.get("version_id")
        if stable_event_id is not None or version_id is not None:
            stable_event_id = _validate_stable_event_id(stable_event_id)
            parsed_stable, _ = _parse_event_version(version_id)
            if parsed_stable != stable_event_id or event_id != version_id:
                raise AnchorError("stable event version identity mismatch")
            expected_version = first_event_version(stable_event_id)
            previous = latest_version_by_stable.get(stable_event_id)
            if previous is not None:
                expected_version = next_event_version(previous["version_id"])
                if parent_id != previous["event_id"]:
                    raise AnchorError("each revision must link to the previous revision")
            if version_id != expected_version:
                raise AnchorError("stable event revisions must be gap-free and monotonic")
            latest_version_by_stable[stable_event_id] = event
        ids.add(event_id)
        times.add(occurred_at)
        prior[event_id] = event
    return True
