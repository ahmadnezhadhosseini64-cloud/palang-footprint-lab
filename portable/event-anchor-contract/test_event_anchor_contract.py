import unittest
from event_anchor_contract import (
    AnchorError, make_event, validate_stream, first_event_version,
    next_event_version, build_current_pointer,
)

def row(kind,eid,sec,payload,parent=None):
    utc=f"2026-12-12T10:00:{sec:02d}Z"
    tea=f"2026-12-12T13:30:{sec:02d}+03:30"
    return make_event(event_id=eid,interaction_id="SYNTH-INTERACTION-01",
        kind=kind,utc=utc,tehran=tea,payload=payload,parent=parent)

def valid():
    i=row("INPUT","DEMO-IN-01",0,"synthetic input")
    o=row("OUTPUT","DEMO-OUT-01",2,"synthetic output","DEMO-IN-01")
    r=row("RECEIPT","DEMO-RECEIPT-01",4,"synthetic readback","DEMO-OUT-01")
    a=row("ACK","DEMO-ACK-01",6,"synthetic ack","DEMO-RECEIPT-01")
    c=row("CORRECTION","DEMO-CORR-01",8,"synthetic correction","DEMO-ACK-01")
    return [i,o,r,a,c]

def stable_row(kind, version, sec, payload, parent=None, readback=None):
    return make_event(
        event_id=version, interaction_id="SYNTH-STABLE-POINT-01", kind=kind,
        utc=f"2026-12-12T11:00:{sec:02d}Z",
        tehran=f"2026-12-12T14:30:{sec:02d}+03:30", payload=payload,
        parent=parent, stable_event_id="EVT-0398", version_id=version,
        readback_verified=readback,
    )

class SyntheticAnchorTests(unittest.TestCase):
    def test_complete_legacy_stream_remains_valid(self):
        self.assertTrue(validate_stream(valid()))
    def test_duplicate_ids_rejected(self):
        rows=valid(); rows[1]=dict(rows[1],event_id=rows[0]["event_id"])
        with self.assertRaises(AnchorError): validate_stream(rows)
    def test_duplicate_times_rejected(self):
        rows=valid(); rows[1]=dict(rows[1],occurred_at_utc=rows[0]["occurred_at_utc"],occurred_at_tehran=rows[0]["occurred_at_tehran"])
        with self.assertRaises(AnchorError): validate_stream(rows)
    def test_utc_tehran_mismatch_rejected(self):
        rows=valid(); rows[0]=dict(rows[0],occurred_at_tehran="2026-12-12T14:00:00+03:30")
        with self.assertRaises(AnchorError): validate_stream(rows)
    def test_output_must_link_to_matching_input(self):
        rows=valid(); rows[1]=dict(rows[1],parent_event_id="MISSING-IN")
        with self.assertRaises(AnchorError): validate_stream(rows)
    def test_receipt_and_ack_require_exact_parent_kind(self):
        rows=valid(); rows[3]=dict(rows[3],parent_event_id="DEMO-IN-01")
        with self.assertRaises(AnchorError): validate_stream(rows)
    def test_payload_hash_tamper_rejected(self):
        rows=valid(); rows[0]=dict(rows[0],payload="rewritten")
        with self.assertRaises(AnchorError): validate_stream(rows)
    def test_correction_is_additive(self):
        rows=valid()
        self.assertEqual(rows[0]["payload"],"synthetic input")
        self.assertEqual(rows[-1]["kind"],"CORRECTION")
        self.assertTrue(validate_stream(rows))
    def test_first_version_keeps_one_stable_event_number(self):
        self.assertEqual(first_event_version("EVT-0398"),"EVT-0398.00000000000001")
    def test_next_revision_increments_as_decimal_text(self):
        self.assertEqual(next_event_version("EVT-0398.00000000000001"),"EVT-0398.00000000000002")
    def test_revision_rollover_expands_without_a_fixed_ceiling(self):
        self.assertEqual(next_event_version("EVT-0398.99999999999999"),"EVT-0398.100000000000000")
    def test_very_large_revision_avoids_machine_integer_limits(self):
        huge="9"*160
        current="EVT-0398."+huge
        next_id=next_event_version(current)
        self.assertEqual(next_id,"EVT-0398."+"1"+"0"*160)
    def test_invalid_stable_id_and_revision_rejected(self):
        with self.assertRaises(AnchorError): first_event_version("EVT-398")
        with self.assertRaises(AnchorError): next_event_version("EVT-0398.0000000000000x")
        self.assertEqual(next_event_version("EVT-0397.00000000000001"), "EVT-0397.00000000000002")
    def test_stable_stream_has_unique_revisions_under_one_event_number(self):
        v1=first_event_version("EVT-0398")
        v2=next_event_version(v1)
        v3=next_event_version(v2)
        v4=next_event_version(v3)
        rows=[
            stable_row("INPUT",v1,0,"synthetic input"),
            stable_row("OUTPUT",v2,2,"synthetic output",v1),
            stable_row("TIME_BINDING",v3,4,"synthetic time binding",v2),
            stable_row("RECEIPT",v4,6,"synthetic independent readback",v3,True),
        ]
        self.assertTrue(validate_stream(rows))
        self.assertEqual({row["stable_event_id"] for row in rows},{"EVT-0398"})
        self.assertEqual([row["version_id"] for row in rows],[v1,v2,v3,v4])
    def test_stable_stream_rejects_skipped_revision(self):
        v1=first_event_version("EVT-0398")
        v3=next_event_version(next_event_version(v1))
        rows=[stable_row("INPUT",v1,0,"synthetic input"),stable_row("OUTPUT",v3,2,"skip",v1)]
        with self.assertRaises(AnchorError): validate_stream(rows)
    def test_stable_stream_rejects_parent_not_previous_revision(self):
        v1=first_event_version("EVT-0398"); v2=next_event_version(v1)
        rows=[stable_row("INPUT",v1,0,"synthetic input"),stable_row("OUTPUT",v2,2,"synthetic output","OTHER")]
        with self.assertRaises(AnchorError): validate_stream(rows)
    def test_pointer_requires_independently_readback_verified_receipt(self):
        v1=first_event_version("EVT-0398")
        bad=stable_row("OUTPUT",v1,0,"synthetic output",readback=True)
        with self.assertRaises(AnchorError): build_current_pointer(stable_event_id="EVT-0398",receipt=bad,ledger_blob_sha="a"*40,record_count=10)
        receipt=stable_row("RECEIPT",v1,0,"synthetic receipt",readback=False)
        with self.assertRaises(AnchorError): build_current_pointer(stable_event_id="EVT-0398",receipt=receipt,ledger_blob_sha="a"*40,record_count=10)
    def test_pointer_targets_latest_verified_receipt_and_existing_ledger(self):
        v1=first_event_version("EVT-0398")
        receipt=stable_row("RECEIPT",v1,0,"synthetic receipt",readback=True)
        pointer=build_current_pointer(stable_event_id="EVT-0398",receipt=receipt,ledger_blob_sha="a"*40,record_count=390)
        self.assertEqual(pointer["stable_event_id"],"EVT-0398")
        self.assertEqual(pointer["current_version"],v1)
        self.assertEqual(pointer["status"],"REGISTERED_READBACK_VERIFIED")

if __name__=="__main__": unittest.main(verbosity=2)
