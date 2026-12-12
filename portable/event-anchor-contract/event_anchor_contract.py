"""Public-safe synthetic event anchor contract; no real owner payloads or IDs."""
from datetime import datetime, timezone, timedelta
from hashlib import sha256

ALLOWED={"INPUT","OUTPUT","RECEIPT","ACK","CORRECTION"}

class AnchorError(ValueError):
    pass

def _utc(value):
    if not isinstance(value,str) or not value.endswith("Z"):
        raise AnchorError("canonical UTC-Z timestamp required")
    try:
        return datetime.fromisoformat(value[:-1]+"+00:00")
    except ValueError as exc:
        raise AnchorError("invalid UTC timestamp") from exc

def make_event(*,event_id,interaction_id,kind,utc,tehran,payload,parent=None):
    if kind not in ALLOWED:
        raise AnchorError("unsupported event kind")
    u=_utc(utc)
    try:
        t=datetime.fromisoformat(tehran)
    except (TypeError,ValueError) as exc:
        raise AnchorError("invalid Tehran timestamp") from exc
    if t.utcoffset()!=timedelta(hours=3,minutes=30) or t.astimezone(timezone.utc)!=u:
        raise AnchorError("UTC and Tehran must identify one instant")
    if not all(isinstance(x,str) and x.strip() for x in (event_id,interaction_id,payload)):
        raise AnchorError("event ID, interaction ID and payload required")
    return {"event_id":event_id,"interaction_id":interaction_id,"kind":kind,
            "occurred_at_utc":utc,"occurred_at_tehran":tehran,
            "parent_event_id":parent,"payload":payload,
            "payload_sha256":sha256(payload.encode("utf-8")).hexdigest(),
            "append_only":True}

def validate_stream(events):
    if not isinstance(events,list) or not events:
        raise AnchorError("non-empty event stream required")
    ids=set()
    times=set()
    prior={}
    for e in events:
        if not isinstance(e,dict) or e.get("kind") not in ALLOWED:
            raise AnchorError("invalid event record")
        if e.get("event_id") in ids or e.get("occurred_at_utc") in times:
            raise AnchorError("duplicate event ID or independent timestamp")
        expected=sha256(e["payload"].encode("utf-8")).hexdigest()
        if e.get("payload_sha256")!=expected or e.get("append_only") is not True:
            raise AnchorError("payload digest or append-only flag mismatch")
        current=_utc(e["occurred_at_utc"])
        t=datetime.fromisoformat(e["occurred_at_tehran"])
        if t.utcoffset()!=timedelta(hours=3,minutes=30) or t.astimezone(timezone.utc)!=current:
            raise AnchorError("UTC/Tehran mismatch")
        parent_id=e.get("parent_event_id")
        if e["kind"]=="INPUT":
            if parent_id is not None and parent_id not in prior:
                raise AnchorError("INPUT parent missing")
        else:
            if not isinstance(parent_id,str) or parent_id not in prior:
                raise AnchorError("non-INPUT needs an earlier parent")
            if current<=_utc(prior[parent_id]["occurred_at_utc"]):
                raise AnchorError("child event must be later than parent")
        if e["kind"]=="OUTPUT":
            parent=prior[parent_id]
            if parent["kind"]!="INPUT" or parent["interaction_id"]!=e["interaction_id"]:
                raise AnchorError("OUTPUT must link to matching INPUT")
        if e["kind"]=="RECEIPT" and prior[parent_id]["kind"] not in {"INPUT","OUTPUT"}:
            raise AnchorError("RECEIPT must link to INPUT or OUTPUT")
        if e["kind"]=="ACK" and prior[parent_id]["kind"] not in {"OUTPUT","RECEIPT"}:
            raise AnchorError("ACK must link to OUTPUT or RECEIPT")
        ids.add(e["event_id"]); times.add(e["occurred_at_utc"]); prior[e["event_id"]]=e
    return True
