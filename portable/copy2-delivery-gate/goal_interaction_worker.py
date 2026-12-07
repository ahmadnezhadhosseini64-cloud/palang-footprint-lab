"""Persist one complete interaction and delivery receipt to existing private RAHM PR #3."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from goal_interaction_runtime import (
    GoalInteractionLedger, INTERACTION, DELIVERY, digest,
)
from pl_intake_runtime import PLGitHubIntakeLedger, PLIntakeLedgerError
from reference_custody_runtime import VerbatimCustody


def _find_event(ledger: GoalInteractionLedger, event_id: str):
    try:
        return ledger._one(INTERACTION, "event_id", event_id)
    except PLIntakeLedgerError as exc:
        if "found 0" in str(exc):
            return None
        raise


def _append_or_verify_input(ledger: GoalInteractionLedger, record: dict[str, Any]) -> str:
    event_id = record["interaction_id"] + ":IN"
    existing = _find_event(ledger, event_id)
    if existing is None:
        return ledger.append_input(
            goal_id=record["goal_id"],
            interaction_id=record["interaction_id"],
            turn_index=record["turn_index"],
            input_text=record["input_text"],
            previous_interaction_id=record.get("previous_interaction_id"),
            input_time_utc=record["input_time_utc"],
            input_time_tehran=record["input_time_tehran"],
        )
    # Resolve the latest exact IN revision rather than comparing only with
    # the immutable base event. This supports a separately evidenced correction
    # without rewriting the original user event.
    latest = ledger.read_latest_input(record["interaction_id"])
    expected = {
        "goal_id": record["goal_id"],
        "interaction_id": record["interaction_id"],
        "turn_index": record["turn_index"],
        "role": "USER",
        "text": record["input_text"],
        "text_sha256": digest(record["input_text"]),
        "previous_interaction_id": record.get("previous_interaction_id"),
        "event_time_utc": record["input_time_utc"],
        "event_time_tehran": record["input_time_tehran"],
    }
    for key, value in expected.items():
        if latest.get(key) != value:
            raise PLIntakeLedgerError(f"immutable IN retry conflict at {key}")
    return ledger._one(INTERACTION, "event_id", event_id).get("_ledger_comment_url", "EXACT_IN_ALREADY_PRESENT")


def _append_or_verify_output(ledger: GoalInteractionLedger, record: dict[str, Any]) -> str:
    event_id = record["interaction_id"] + ":OUT"
    existing = _find_event(ledger, event_id)
    if existing is None:
        return ledger.append_output(
            goal_id=record["goal_id"],
            interaction_id=record["interaction_id"],
            output_text=record["output_text"],
            output_time_utc=record.get("output_time_utc", "UNKNOWN"),
            output_time_tehran=record.get("output_time_tehran", "UNKNOWN"),
        )
    latest = ledger.read_latest_output(record["interaction_id"])
    if latest.get("text") == record["output_text"]:
        return "EXACT_OUT_ALREADY_PRESENT"
    revision = record.get("output_revision")
    if not isinstance(revision, dict):
        raise PLIntakeLedgerError("immutable OUT retry conflict at text")
    if not revision.get("revision_id") or not revision.get("reason"):
        raise PLIntakeLedgerError("OUT revision metadata is incomplete")
    ref = ledger.append_output_revision(
        revision_id=revision["revision_id"],
        goal_id=record["goal_id"],
        interaction_id=record["interaction_id"],
        text=record["output_text"],
        reason=revision["reason"],
    )
    verified = ledger.read_latest_output(record["interaction_id"])
    if verified.get("text") != record["output_text"]:
        raise PLIntakeLedgerError("revised OUT exact read-back mismatch")
    record["out_event_id"] = verified["event_id"]
    return ref


def _ensure_delivery(ledger: GoalInteractionLedger, record: dict[str, Any]) -> dict[str, Any]:
    delivery_id = record["delivery_id"]
    out_event_id = record.get("out_event_id") or ledger.read_latest_output(record["interaction_id"])["event_id"]
    try:
        history = ledger.read_delivery(delivery_id)
    except PLIntakeLedgerError as exc:
        if "delivery not found" not in str(exc):
            raise
        history = []

    # This worker has no user-facing transport adapter. It may prepare and
    # seal the exact OUT, but it MUST NOT manufacture a SEND/SENT receipt.
    # Only the actual host transport adapter may append SEND with its receipt.
    next_event = {
        None: ("PREPARE", "PREPARED"),
        "PREPARED": ("SEAL", "SEALED"),
    }
    current = history[-1]["status"] if history else None
    while current in next_event:
        event, resulting_status = next_event[current]
        ledger.append_delivery_event(
            delivery_id=delivery_id,
            event_id=f"{delivery_id}:{event}",
            goal_id=record["goal_id"],
            interaction_id=record["interaction_id"],
            event=event,
            payload_sha256=digest(record["output_text"]),
            out_event_id=out_event_id,
            occurred_at_utc=record.get("delivery_time_utc", "UNKNOWN"),
            occurred_at_tehran=record.get("delivery_time_tehran", "UNKNOWN"),
        )
        history = ledger.read_delivery(delivery_id)
        current = history[-1]["status"]

    status = history[-1]["status"] if history else "UNKNOWN"
    if status not in {"SEALED", "SENT", "DELIVERY_UNKNOWN", "ACKED"}:
        raise PLIntakeLedgerError(f"invalid delivery state on read-back: {status}")
    latest = history[-1] if history else {}
    # Handoff evidence remains true after later TIMEOUT or ACK events; derive it
    # from the complete immutable delivery chain, never only its last row.
    transport_handoff_proven = any(
        row.get("event") in {"SEND", "RETRY"}
        and row.get("schema_version", 1) >= 3
        and row.get("_delivery_contract_verified") is True
        and row.get("_transport_receipt_verified") is True
        for row in history
    )
    exposed_status = status
    delivery_state = status
    if status == "SEALED":
        delivery_state = "AWAITING_TRANSPORT"
    elif status == "SENT" and not transport_handoff_proven:
        exposed_status = "SENT_UNVERIFIED"
        delivery_state = "TRANSPORT_UNVERIFIED_LEGACY"
    return {
        "delivery_id": delivery_id,
        "status": exposed_status,
        "ledger_status": status,
        "delivery_state": delivery_state,
        "event_ids": [row["event_id"] for row in history],
        "payload_sha256": digest(record["output_text"]),
        "out_event_id": out_event_id,
        "transport_handoff_proven": transport_handoff_proven,
        "transport_receipt_id": latest.get("transport_receipt_id"),
        "user_visible_delivery_proven": status == "ACKED",
        "next_action": (
            "WAIT_FOR_REAL_TRANSPORT_ADAPTER_RECEIPT" if delivery_state == "AWAITING_TRANSPORT"
            else "RECORD_USER_ACK_WHEN_OBSERVED" if status == "SENT"
            else "REVIEW_UNVERIFIED_LEGACY_SEND" if delivery_state == "TRANSPORT_UNVERIFIED_LEGACY"
            else "NONE"
        ),
    }




def _record_user_reported_missing_delivery(
    ledger: GoalInteractionLedger, recovery: dict[str, Any]
) -> dict[str, Any]:
    required = (
        "delivery_id", "goal_id", "interaction_id", "out_event_id",
        "payload_sha256", "event_id", "reported_missing_by_event_id",
    )
    missing = [key for key in required if key not in recovery]
    if missing:
        raise PLIntakeLedgerError("missing-delivery recovery fields missing: " + ",".join(missing))
    history = ledger.read_delivery(recovery["delivery_id"])
    prior = [row for row in history if row.get("event_id") == recovery["event_id"]]
    if prior:
        row = prior[0]
        expected = {
            "event": "TIMEOUT",
            "status": "DELIVERY_UNKNOWN",
            "goal_id": recovery["goal_id"],
            "interaction_id": recovery["interaction_id"],
            "out_event_id": recovery["out_event_id"],
            "payload_sha256": recovery["payload_sha256"],
            "reported_missing_by_event_id": recovery["reported_missing_by_event_id"],
        }
        for key, value in expected.items():
            if row.get(key) != value:
                raise PLIntakeLedgerError(f"missing-delivery recovery replay conflicts at {key}")
        return {"delivery_id": recovery["delivery_id"], "status": "DELIVERY_UNKNOWN",
                "event_ref": "EXACT_TIMEOUT_ALREADY_PRESENT", "idempotent": True}
    if history[-1].get("status") != "SENT":
        raise PLIntakeLedgerError(
            f"missing-delivery report requires SENT; found {history[-1].get('status')}"
        )
    result = ledger.append_delivery_event(
        delivery_id=recovery["delivery_id"],
        event_id=recovery["event_id"],
        goal_id=recovery["goal_id"],
        interaction_id=recovery["interaction_id"],
        event="TIMEOUT",
        payload_sha256=recovery["payload_sha256"],
        out_event_id=recovery["out_event_id"],
        reported_missing_by_event_id=recovery["reported_missing_by_event_id"],
    )
    verified = ledger.read_delivery(recovery["delivery_id"])
    if verified[-1].get("event_id") != recovery["event_id"] or verified[-1].get("status") != "DELIVERY_UNKNOWN":
        raise PLIntakeLedgerError("reported missing-delivery state failed independent read-back")
    return {**result, "idempotent": False}


def _retry_user_reported_missing_delivery(
    ledger: GoalInteractionLedger, recovery: dict[str, Any]
) -> dict[str, Any]:
    """Retry the exact previously reported-missing OUT after adapter confirmation."""
    required = (
        "delivery_id", "goal_id", "interaction_id", "out_event_id",
        "payload_sha256", "reported_missing_by_event_id", "transport_receipt",
    )
    missing = [key for key in required if key not in recovery]
    if missing:
        raise PLIntakeLedgerError("transport retry fields missing: " + ",".join(missing))
    if not isinstance(recovery["transport_receipt"], dict):
        raise PLIntakeLedgerError("transport retry requires a structured real-adapter receipt")
    history = ledger.read_delivery(recovery["delivery_id"])
    retry_event_id = recovery["delivery_id"] + ":RETRY:" + recovery["reported_missing_by_event_id"]
    existing = [row for row in history if row.get("event_id") == retry_event_id]
    if existing:
        row = existing[0]
        if (row.get("event") != "RETRY"
            or row.get("status") != "SENT"
            or row.get("out_event_id") != recovery["out_event_id"]
            or row.get("payload_sha256") != recovery["payload_sha256"]
            or row.get("transport_receipt_id") != recovery["transport_receipt"].get("receipt_id")
            or row.get("_transport_receipt_verified") is not True):
            raise PLIntakeLedgerError("delivery retry replay conflicts with its original payload")
        latest = history[-1]
        if latest.get("status") not in {"SENT", "ACKED"}:
            raise PLIntakeLedgerError("delivery retry is not the latest verified state")
        return {
            "delivery_id": recovery["delivery_id"],
            "status": latest["status"],
            "event_ref": "EXACT_RETRY_ALREADY_PRESENT",
            "retry_event_id": retry_event_id,
            "transport_handoff_proven": True,
            "transport_receipt_id": recovery["transport_receipt"].get("receipt_id"),
            "user_visible_delivery_proven": latest["status"] == "ACKED",
            "idempotent": True,
        }
    if history[-1].get("status") != "DELIVERY_UNKNOWN":
        raise PLIntakeLedgerError(
            "exact retry requires DELIVERY_UNKNOWN; found " + str(history[-1].get("status"))
        )
    result = ledger.append_delivery_event(
        delivery_id=recovery["delivery_id"],
        event_id=retry_event_id,
        goal_id=recovery["goal_id"],
        interaction_id=recovery["interaction_id"],
        event="RETRY",
        payload_sha256=recovery["payload_sha256"],
        transport_receipt=recovery["transport_receipt"],
        out_event_id=recovery["out_event_id"],
    )
    verified = ledger.read_delivery(recovery["delivery_id"])
    if (verified[-1].get("event_id") != retry_event_id
        or verified[-1].get("status") != "SENT"
        or verified[-1].get("payload_sha256") != recovery["payload_sha256"]
        or verified[-1].get("out_event_id") != recovery["out_event_id"]
        or verified[-1].get("transport_receipt_id") != recovery["transport_receipt"].get("receipt_id")
        or verified[-1].get("_transport_receipt_verified") is not True
        or verified[-1].get("user_visible_delivery_proven") is not False):
        raise PLIntakeLedgerError("exact retry failed independent read-back")
    return {
        **result,
        "retry_event_id": retry_event_id,
        "transport_handoff_proven": True,
        "transport_receipt_id": recovery["transport_receipt"].get("receipt_id"),
        "user_visible_delivery_proven": False,
        "idempotent": False,
    }


def process_event_record(record: dict[str, Any], ledger: GoalInteractionLedger) -> dict[str, Any]:
    """Persist exactly one IN or OUT event without requiring a matching counterpart."""
    required = ("goal_id", "thread_id", "event_type", "text")
    missing = [key for key in required if key not in record]
    if missing:
        raise PLIntakeLedgerError("missing standalone event fields: " + ",".join(missing))
    receipt = VerbatimCustody(ledger).capture_event(
        goal_id=record["goal_id"],
        thread_id=record["thread_id"],
        event_id=record.get("event_id"),
        event_type=record["event_type"],
        text=record["text"],
        related_input_event_ids=record.get("related_input_event_ids"),
        source_event_time_utc=record.get("source_event_time_utc", "UNKNOWN"),
        source_event_time_tehran=record.get("source_event_time_tehran", "UNKNOWN"),
    )
    return {
        "status": "DONE WITH EVIDENCE",
        "event": receipt,
        "pair_required": False,
        "one_to_many_supported": True,
        "many_to_one_supported": True,
    }


def process_record(record: dict[str, Any], ledger: GoalInteractionLedger) -> dict[str, Any]:
    if record.get("event_type") in {"IN", "OUT"}:
        return process_event_record(record, ledger)

    required = (
        "goal_id", "interaction_id", "turn_index", "input_text",
        "input_time_utc", "input_time_tehran", "output_text",
        "assessment_id", "criterion_results", "delivery_id",
    )
    missing = [key for key in required if key not in record]
    if missing:
        raise PLIntakeLedgerError("missing interaction inbox fields: " + ",".join(missing))
    if not isinstance(record["output_text"], str) or not record["output_text"]:
        raise PLIntakeLedgerError("full assistant output text is mandatory")
    if not isinstance(record["input_text"], str) or not record["input_text"]:
        raise PLIntakeLedgerError("full user input text is mandatory")
    if record.get("user_acceptance", "UNCONFIRMED") != "UNCONFIRMED":
        raise PLIntakeLedgerError("worker inbox cannot self-assert user acceptance")

    input_revision = record.get("input_revision")
    if input_revision is not None:
        if _find_event(ledger, record["interaction_id"] + ":IN") is None:
            raise PLIntakeLedgerError("cannot revise IN before its immutable base event exists")
        if not isinstance(input_revision, dict):
            raise PLIntakeLedgerError("input_revision must be an object")
        ledger.append_input_revision(
            revision_id=input_revision["revision_id"],
            goal_id=record["goal_id"],
            interaction_id=record["interaction_id"],
            text=record["input_text"],
            previous_text_sha256=input_revision["previous_text_sha256"],
            reason=input_revision["reason"],
            source_amendment_comment_id=input_revision.get("source_amendment_comment_id"),
        )

    in_ref = _append_or_verify_input(ledger, record)
    out_ref = _append_or_verify_output(ledger, record)
    latest_input = ledger.read_latest_input(record["interaction_id"])
    latest_out = ledger.read_latest_output(record["interaction_id"])
    out_event_id = latest_out["event_id"]

    # The reference ledger is event-based, not pair-based. Preserve the exact
    # IN as its own event and each output revision as a separate OUT event.
    # A later OUT may cite this IN again or cite several earlier IN events.
    input_event_id = record["interaction_id"] + ":IN"
    if input_revision is not None:
        input_event_id = record["interaction_id"] + ":IN:REV:" + input_revision["revision_id"]
    custody = VerbatimCustody(ledger)
    input_custody = custody.capture_event(
        goal_id=record["goal_id"],
        thread_id=record.get("thread_id") or record["goal_id"],
        event_id=input_event_id,
        event_type="IN",
        text=latest_input["text"],
        source_event_time_utc=record.get("input_time_utc", "UNKNOWN"),
        source_event_time_tehran=record.get("input_time_tehran", "UNKNOWN"),
    )
    related_input_ids = record.get("related_input_event_ids") or [input_event_id]
    output_custody = custody.capture_event(
        goal_id=record["goal_id"],
        thread_id=record.get("thread_id") or record["goal_id"],
        event_id=out_event_id,
        event_type="OUT",
        text=latest_out["text"],
        related_input_event_ids=related_input_ids,
        source_event_time_utc=record.get("output_time_utc", "UNKNOWN"),
        source_event_time_tehran=record.get("output_time_tehran", "UNKNOWN"),
    )
    custody_receipt = {"IN": input_custody, "OUT": output_custody}
    record["out_event_id"] = out_event_id
    assessment_ref = ledger.append_assessment(
        assessment_id=record["assessment_id"],
        goal_id=record["goal_id"],
        interaction_id=record["interaction_id"],
        criterion_results=record["criterion_results"],
        user_acceptance="UNCONFIRMED",
        assessed_at_utc=record.get("assessed_at_utc", "UNKNOWN"),
        assessed_at_tehran=record.get("assessed_at_tehran", "UNKNOWN"),
        note=record.get("assessment_note", ""),
        assessed_out_event_id=out_event_id,
    )
    # Verify the exact OUT before creating an outbox handoff state.
    pair_before_delivery = ledger.read_pair(record["interaction_id"])
    if pair_before_delivery["OUT"]["text_sha256"] != digest(record["output_text"]):
        raise PLIntakeLedgerError("OUT must pass exact read-back before delivery preparation")
    delivery = _ensure_delivery(ledger, record)
    prior_delivery_recovery = None
    if record.get("prior_delivery_recovery") is not None:
        prior_delivery_recovery = _record_user_reported_missing_delivery(
            ledger, record["prior_delivery_recovery"]
        )
        if prior_delivery_recovery.get("status") == "DELIVERY_UNKNOWN":
            prior_delivery_recovery = {
                **prior_delivery_recovery,
                "retry_state": "BLOCKED_UNTIL_REAL_TRANSPORT_ADAPTER_RECEIPT",
            }
    pair = ledger.read_pair(record["interaction_id"])
    if pair["OUT"]["text_sha256"] != digest(record["output_text"]):
        raise PLIntakeLedgerError("post-write exact OUT read-back failed")
    completion_status = {
        "SEALED": "OUT_CAPTURED_AWAITING_TRANSPORT",
        "SENT": "TRANSPORT_ACCEPTED_AWAITING_USER_ACK",
        "DELIVERY_UNKNOWN": "DELIVERY_UNKNOWN",
        "ACKED": "DELIVERY_ACKNOWLEDGED",
        "SENT_UNVERIFIED": "LEGACY_SEND_UNVERIFIED",
    }.get(delivery["status"], "OUT_CAPTURED_DELIVERY_NOT_PROVEN")
    return {
        "status": completion_status,
        "goal_id": record["goal_id"],
        "interaction_id": record["interaction_id"],
        "turn_index": record["turn_index"],
        "in_event_id": record["interaction_id"] + ":IN",
        "out_event_id": out_event_id,
        "input_sha256": pair["IN"]["text_sha256"],
        "output_sha256": pair["OUT"]["text_sha256"],
        "input_readback": "VERIFIED",
        "output_readback": "VERIFIED",
        "assessment_ref": assessment_ref,
        "in_ref": in_ref,
        "out_ref": out_ref,
        "reference_custody": custody_receipt,
        "reference_relation_policy": "MANY_TO_MANY_EVENT_LINKS; NO_ONE_TO_ONE_PAIR_REQUIRED",
        "delivery": delivery,
        "prior_delivery_recovery": prior_delivery_recovery,
        "user_acceptance": "UNCONFIRMED",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Persist an exact goal-linked interaction to private RAHM PR #3.")
    parser.add_argument("--record-file", required=True)
    args = parser.parse_args()
    try:
        record = json.loads(Path(args.record_file).read_text(encoding="utf-8"))
        if not isinstance(record, dict):
            raise PLIntakeLedgerError("interaction inbox must be a JSON object")
        result = process_record(record, GoalInteractionLedger(PLGitHubIntakeLedger()))
        print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))
        return 0
    except Exception as exc:
        print(f"PL_INTERACTION=FAILED: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
