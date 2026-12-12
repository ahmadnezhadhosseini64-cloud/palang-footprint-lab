"""Synthetic rehearsal for the next two Palang daily phases.

This is a deterministic model, not an actual scheduled execution.
It never dispatches a real task, sends a message, consumes quota, or proves
private RAHM CI / GPR. Only synthetic identifiers and fixtures are used.
"""
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

TEHRAN = ZoneInfo("Asia/Tehran")
UTC = timezone.utc

SCHEDULE = {
    "C": datetime(2026, 12, 12, 22, 59, tzinfo=TEHRAN),
    "A": datetime(2026, 12, 13, 8, 0, tzinfo=TEHRAN),
    "B": datetime(2026, 12, 13, 12, 0, tzinfo=TEHRAN),
}
SIMULATION_ID = "SIM-PALANG-NEXT-TWO-PHASES-20261212-001"
SIM_COMPENSATION = {
    "compensation_id": "SYNTH-COMP-A-001",
    "source_role": "A",
    "state": "OPEN",
    "quota_count": 0,
    "quota_state": "UNUSED",
}


def _time_pair(value):
    return {
        "tehran": value.isoformat(),
        "utc": value.astimezone(UTC).isoformat().replace("+00:00", "Z"),
    }


def _event(event_id, kind, occurred_at, parent_id, phase, payload):
    times = _time_pair(occurred_at)
    return {
        "event_id": event_id,
        "record_kind": kind,
        "phase": phase,
        "occurred_at_utc": times["utc"],
        "occurred_at_tehran": times["tehran"],
        "parent_event_id": parent_id,
        "payload": payload,
        "simulation_only": True,
    }


def _c_decision(b_status, b_completed_at_utc=None):
    """C needs a real verified B and >=60 minutes from B's UTC completion."""
    if b_status != "VERIFIED_EXECUTION" or not b_completed_at_utc:
        return "HOLD"
    try:
        completed = datetime.fromisoformat(b_completed_at_utc.replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return "HOLD"
    scheduled_c = SCHEDULE["C"].astimezone(UTC)
    if (scheduled_c - completed).total_seconds() < 3600:
        return "HOLD"
    return "ELIGIBLE_IN_SIMULATION_ONLY"


def simulate_two_phases(*, b_status="NOT_VERIFIED", b_completed_at_utc=None,
                        c_receipt_available=True):
    """Simulate C then A; A's result is explicitly handed to the next B."""
    c_decision = _c_decision(b_status, b_completed_at_utc)
    c_in = _event(
        "SIM-C-IN-20261212-001", "INPUT", SCHEDULE["C"], None, "C",
        "Read previous B receipt and run independent release gate",
    )
    c_out = _event(
        "SIM-C-OUT-20261212-001", "OUTPUT", SCHEDULE["C"] + timedelta(seconds=1),
        c_in["event_id"], "C", c_decision,
    )
    c_receipt = _event(
        "SIM-C-RECEIPT-20261212-001", "RECEIPT", SCHEDULE["C"] + timedelta(seconds=2),
        c_out["event_id"], "C", "Synthetic read-back of exact C output",
    )

    a_parent = c_receipt["event_id"] if c_receipt_available else None
    a_in = _event(
        "SIM-A-IN-20261213-001", "INPUT", SCHEDULE["A"], a_parent, "A",
        "Consume C's exact result/receipt and reconcile the same task",
    )
    if c_receipt_available:
        a_decision = "PREPARED_FOR_B"
    else:
        a_decision = "HOLD_MISSING_C_RECEIPT"
    a_out = _event(
        "SIM-A-OUT-20261213-001", "OUTPUT", SCHEDULE["A"] + timedelta(seconds=1),
        a_in["event_id"], "A", a_decision,
    )
    a_receipt = _event(
        "SIM-A-RECEIPT-20261213-001", "RECEIPT", SCHEDULE["A"] + timedelta(seconds=2),
        a_out["event_id"], "A", "Synthetic read-back of exact A output",
    )

    compensation = dict(SIM_COMPENSATION)
    compensation["claimable_for"] = "A_ONLY"
    compensation["claimed"] = False
    return {
        "simulation_id": SIMULATION_ID,
        "simulation_only": True,
        "phases": {
            "C": {
                "scheduled": _time_pair(SCHEDULE["C"]),
                "decision": c_decision,
                "events": [c_in, c_out, c_receipt],
                "quota_count": 0,
                "production_execution": False,
            },
            "A": {
                "scheduled": _time_pair(SCHEDULE["A"]),
                "consumed_parent_event_id": a_parent,
                "decision": a_decision,
                "events": [a_in, a_out, a_receipt],
                "quota_count": 0,
                "production_execution": False,
                "next_phase": "B",
                "next_phase_scheduled": _time_pair(SCHEDULE["B"]),
                "handoff_event_id": a_receipt["event_id"],
            },
        },
        "compensation": compensation,
        "gpr": "OFF",
        "delivery": "NOT_EXECUTED",
        "receiver_ack": "NOT_VERIFIED",
        "owner_ack": "NOT_VERIFIED",
    }
