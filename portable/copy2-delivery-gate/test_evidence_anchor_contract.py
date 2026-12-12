import unittest

from evidence_anchor_contract import (
    EvidenceAnchorError,
    make_event,
    validate_event_record,
    validate_input_output_pair,
    validate_ledger,
)

MISSION = "SYNTH-MISSION-001"
TASK = "SYNTH-TASK-001"
CONNECTION = "SYNTH-CONNECTION-001"
INTERACTION = "SYNTH-INTERACTION-001"


def event(kind, event_id, utc, tehran, payload, parent=None):
    return make_event(
        event_id=event_id,
        interaction_id=INTERACTION,
        record_kind=kind,
        occurred_at_utc=utc,
        occurred_at_tehran=tehran,
        mission_id=MISSION,
        task_id=TASK,
        connection_id=CONNECTION,
        payload_text=payload,
        parent_event_id=parent,
    )


def valid_stream():
    incoming = event(
        "INPUT", "IN-001", "2026-12-12T10:00:00Z",
        "2026-12-12T13:30:00+03:30", "EXACT OWNER INPUT",
    )
    outgoing = event(
        "OUTPUT", "OUT-001", "2026-12-12T10:00:03Z",
        "2026-12-12T13:30:03+03:30", "EXACT ASSISTANT OUTPUT", "IN-001",
    )
    receipt = event(
        "RECEIPT", "RECEIPT-001", "2026-12-12T10:00:06Z",
        "2026-12-12T13:30:06+03:30", "PRIVATE LEDGER READBACK RECEIPT", "OUT-001",
    )
    ack = event(
        "ACK", "ACK-001", "2026-12-12T10:00:09Z",
        "2026-12-12T13:30:09+03:30", "EXPLICIT RECEIVER ACK", "RECEIPT-001",
    )
    correction = event(
        "CORRECTION", "CORR-001", "2026-12-12T10:00:12Z",
        "2026-12-12T13:30:12+03:30", "ADDITIVE CORRECTION; ORIGINAL PRESERVED", "ACK-001",
    )
    return incoming, outgoing, receipt, ack, correction


class EvidenceAnchorContractTests(unittest.TestCase):
    def test_complete_stream_has_independent_ids_and_timestamps(self):
        rows = valid_stream()
        self.assertTrue(validate_ledger(list(rows)))
        self.assertEqual(len({x["event_id"] for x in rows}), 5)
        self.assertEqual(len({x["occurred_at_utc"] for x in rows}), 5)
        self.assertTrue(all(x["append_only"] is True for x in rows))

    def test_input_output_pair_is_separate_and_linked(self):
        incoming, outgoing, *_ = valid_stream()
        self.assertTrue(validate_input_output_pair(incoming, outgoing))
        self.assertNotEqual(incoming["event_id"], outgoing["event_id"])
        self.assertNotEqual(incoming["occurred_at_utc"], outgoing["occurred_at_utc"])
        self.assertEqual(outgoing["parent_event_id"], incoming["event_id"])

    def test_duplicate_event_id_is_rejected(self):
        incoming, outgoing, *_ = valid_stream()
        duplicate = dict(outgoing, event_id=incoming["event_id"])
        with self.assertRaises(EvidenceAnchorError):
            validate_event_record(duplicate, prior_event_ids=[incoming["event_id"]])

    def test_duplicate_timestamp_is_rejected_even_with_new_event_id(self):
        incoming, outgoing, *_ = valid_stream()
        duplicate = dict(outgoing, occurred_at_utc=incoming["occurred_at_utc"],
                         occurred_at_tehran=incoming["occurred_at_tehran"])
        with self.assertRaises(EvidenceAnchorError):
            validate_event_record(duplicate, prior_utc_timestamps=[incoming["occurred_at_utc"]])

    def test_backfilled_source_event_preserves_append_order_but_children_follow_parent(self):
        newer_source = event(
            "INPUT", "IN-LATEST", "2026-12-12T10:00:20Z",
            "2026-12-12T13:30:20+03:30", "LATER SOURCE CAPTURE",
        )
        late_registered_historical_source = event(
            "INPUT", "IN-BACKFILL", "2026-12-12T10:00:15Z",
            "2026-12-12T13:30:15+03:30", "OLDER SOURCE CAPTURE REGISTERED LATER",
        )
        self.assertTrue(validate_ledger([newer_source, late_registered_historical_source]))

        backdated_child = event(
            "OUTPUT", "OUT-BACKDATED", "2026-12-12T10:00:14Z",
            "2026-12-12T13:30:14+03:30", "OUTPUT BEFORE ITS PARENT", "IN-LATEST",
        )
        with self.assertRaises(EvidenceAnchorError):
            validate_ledger([newer_source, backdated_child])

    def test_output_must_link_to_exact_input(self):
        incoming, outgoing, *_ = valid_stream()
        broken = dict(outgoing, parent_event_id="IN-OTHER")
        with self.assertRaises(EvidenceAnchorError):
            validate_input_output_pair(incoming, broken)

    def test_output_must_be_later_than_input(self):
        incoming, outgoing, *_ = valid_stream()
        same_time = dict(outgoing, occurred_at_utc=incoming["occurred_at_utc"],
                         occurred_at_tehran=incoming["occurred_at_tehran"])
        with self.assertRaises(EvidenceAnchorError):
            validate_input_output_pair(incoming, same_time)

    def test_each_record_must_have_matching_utc_and_tehran(self):
        incoming, *_ = valid_stream()
        broken = dict(incoming, occurred_at_tehran="2026-12-12T14:30:00+03:30")
        with self.assertRaises(EvidenceAnchorError):
            validate_event_record(broken)

    def test_receipt_ack_and_correction_need_parent_anchor(self):
        rows = list(valid_stream())
        for index in (2, 3, 4):
            rows[index] = dict(rows[index], parent_event_id="MISSING-PARENT")
            with self.subTest(kind=rows[index]["record_kind"]):
                with self.assertRaises(EvidenceAnchorError):
                    validate_ledger(rows)

    def test_exact_payload_is_hash_pinned(self):
        incoming, *_ = valid_stream()
        broken = dict(incoming, payload_text="REWRITTEN INPUT")
        with self.assertRaises(EvidenceAnchorError):
            validate_event_record(broken)

    def test_unknown_record_kind_is_rejected(self):
        with self.assertRaises(EvidenceAnchorError):
            event("NOTE", "NOTE-001", "2026-12-12T10:00:00Z",
                  "2026-12-12T13:30:00+03:30", "not a permitted record")

if __name__ == "__main__":
    unittest.main(verbosity=2)
