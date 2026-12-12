import unittest
from event_anchor_contract import AnchorError,make_event,validate_stream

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

class SyntheticAnchorTests(unittest.TestCase):
    def test_complete_stream_has_distinct_event_ids_and_times(self):
        rows=valid()
        self.assertTrue(validate_stream(rows))
        self.assertEqual(len({x["event_id"] for x in rows}),5)
        self.assertEqual(len({x["occurred_at_utc"] for x in rows}),5)
    def test_input_and_output_are_independent(self):
        i,o,*_=valid()
        self.assertNotEqual(i["event_id"],o["event_id"])
        self.assertNotEqual(i["occurred_at_utc"],o["occurred_at_utc"])
        self.assertEqual(o["parent_event_id"],i["event_id"])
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

if __name__=="__main__": unittest.main(verbosity=2)
