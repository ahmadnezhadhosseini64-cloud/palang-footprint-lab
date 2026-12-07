import json
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pl_intake_runtime import PLGitHubIntakeLedger, PLIntakeLedgerError
from goal_interaction_runtime import GoalInteractionLedger
from reference_custody_runtime import VerbatimCustody, REFERENCE_MARKER, WORKING_MARKER, _seal
from goal_interaction_worker import process_record


class FakeClock:
    def __init__(self):
        self.current = datetime(2026, 12, 6, 12, 0, 0, tzinfo=timezone.utc)

    def __call__(self):
        value = self.current
        self.current += timedelta(seconds=1)
        return value


class FakeGitHub:
    def __init__(self):
        self.comments = []
        self.next_id = 1

    def __call__(self, method, path, token, body=None):
        if token != "test-token":
            raise AssertionError("wrong token")
        if method == "GET":
            if "page=2" in path:
                return self.comments[1:], ""
            if self.comments:
                return self.comments[:1], '<https://api.github.com/repos/palang-public-lab-synthetic/fixture-ledger/issues/3/comments?per_page=100&page=2>; rel="next"'
            return [], ""
        if method == "POST":
            item = {
                "id": self.next_id,
                "html_url": f"https://github.com/palang-public-lab-synthetic/fixture-ledger/pull/3#issuecomment-{self.next_id}",
                "body": body["body"],
            }
            self.next_id += 1
            self.comments.append(item)
            return item, ""
        raise AssertionError(method)


class VerbatimCustodyTests(unittest.TestCase):
    def setUp(self):
        self.fake = FakeGitHub()
        base = PLGitHubIntakeLedger(token="test-token", requester=self.fake)
        self.ledger = GoalInteractionLedger(base)
        self.clock = FakeClock()
        self.custody = VerbatimCustody(self.ledger, clock=self.clock)

    def capture_in(self, event_id, thread="THREAD-1", text=None):
        return self.custody.capture_event(
            goal_id="GOAL-1",
            thread_id=thread,
            event_id=event_id,
            event_type="IN",
            text=text or f"متن کامل ورودی {event_id}\nبا حفظ خط و فاصله  ",
        )

    def capture_out(self, event_id, related, thread="THREAD-1", text=None):
        return self.custody.capture_event(
            goal_id="GOAL-1",
            thread_id=thread,
            event_id=event_id,
            event_type="OUT",
            text=text or f"متن کامل خروجی {event_id}\nبا حفظ خط و فاصله  ",
            related_input_event_ids=related,
        )

    def test_one_input_can_be_linked_to_multiple_outputs_and_one_output_to_multiple_inputs(self):
        in1 = self.capture_in("IN-001", text="ورودی اول\nمتن خام")
        in2 = self.capture_in("IN-002", text="ورودی دوم\nمتن خام")
        out1 = self.capture_out("OUT-001", ["IN-001"])
        out2 = self.capture_out("OUT-002", ["IN-001"])
        out3 = self.capture_out("OUT-003", ["IN-001", "IN-002"])

        events = self.custody.read_events(goal_id="GOAL-1")
        self.assertEqual(len(events), 5)
        self.assertEqual([x["event_sequence"] for x in events], [1, 2, 3, 4, 5])
        self.assertEqual(out1["related_input_event_ids"], ["IN-001"])
        self.assertEqual(out2["related_input_event_ids"], ["IN-001"])
        self.assertEqual(out3["related_input_event_ids"], ["IN-001", "IN-002"])
        self.assertEqual(in1["input_state"], "OPEN_NO_OUTPUT_YET")
        refreshed_in1 = self.custody._receipt(
            self.custody.read_reference("IN-001"),
            self.custody.read_working_copies("IN-001")[-1]["working_copy_id"],
            self.custody._ref(REFERENCE_MARKER, "event_id", "IN-001"),
            self.custody._ref(WORKING_MARKER, "working_copy_id", "IN-001:WORK:v1"),
            idempotent=True,
        )
        self.assertEqual(set(refreshed_in1["related_output_event_ids"]), {"OUT-001", "OUT-002", "OUT-003"})
        self.assertEqual(set(out3["related_input_event_ids"]), {"IN-001", "IN-002"})

    def test_worker_accepts_standalone_in_then_multiple_outputs_without_pairing(self):
        incoming = process_record({
            "goal_id": "GOAL-1",
            "thread_id": "THREAD-WORKER",
            "event_id": "IN-WORKER-1",
            "event_type": "IN",
            "text": "ورودی مستقل بدون خروجی فوری",
        }, self.ledger)
        self.assertEqual(incoming["status"], "DONE WITH EVIDENCE")
        self.assertEqual(incoming["pair_required"], False)
        first = process_record({
            "goal_id": "GOAL-1",
            "thread_id": "THREAD-WORKER",
            "event_id": "OUT-WORKER-1",
            "event_type": "OUT",
            "text": "خروجی اول بعدتر",
            "related_input_event_ids": ["IN-WORKER-1"],
        }, self.ledger)
        second = process_record({
            "goal_id": "GOAL-1",
            "thread_id": "THREAD-WORKER",
            "event_id": "OUT-WORKER-2",
            "event_type": "OUT",
            "text": "خروجی دوم بعدتر",
            "related_input_event_ids": ["IN-WORKER-1"],
        }, self.ledger)
        self.assertEqual(first["event"]["related_input_event_ids"], ["IN-WORKER-1"])
        self.assertEqual(second["event"]["related_input_event_ids"], ["IN-WORKER-1"])
        events = self.custody.read_events(goal_id="GOAL-1", thread_id="THREAD-WORKER")
        self.assertEqual([x["event_id"] for x in events], [
            "IN-WORKER-1", "OUT-WORKER-1", "OUT-WORKER-2"
        ])

    def test_input_can_remain_open_without_any_output(self):
        receipt = self.capture_in("IN-OPEN")
        self.assertEqual(receipt["input_state"], "OPEN_NO_OUTPUT_YET")
        self.assertEqual(receipt["related_output_event_ids"], [])
        self.assertEqual(len(self.custody.read_events(goal_id="GOAL-1")), 1)

    def test_each_event_gets_its_own_real_capture_time_and_tehran_derivative(self):
        in_receipt = self.capture_in("IN-TIME")
        out_receipt = self.capture_out("OUT-TIME", ["IN-TIME"])
        self.assertNotEqual(in_receipt["captured_at_utc"], "UNKNOWN")
        self.assertNotEqual(out_receipt["captured_at_utc"], "UNKNOWN")
        self.assertNotEqual(in_receipt["captured_at_utc"], out_receipt["captured_at_utc"])
        self.assertTrue(in_receipt["captured_at_utc"].endswith("Z"))
        self.assertTrue(out_receipt["captured_at_utc"].endswith("Z"))
        self.assertIn("+03:30", in_receipt["captured_at_tehran"])
        self.assertIn("+03:30", out_receipt["captured_at_tehran"])
        self.assertEqual(in_receipt["source_event_time_utc"], "UNKNOWN")

    def test_idempotent_replay_does_not_create_duplicate_or_change_capture_time(self):
        first = self.capture_in("IN-REPLAY")
        before = len(self.custody._records(REFERENCE_MARKER))
        second = self.capture_in("IN-REPLAY")
        after = len(self.custody._records(REFERENCE_MARKER))
        self.assertEqual(before, after)
        self.assertEqual(first["captured_at_utc"], second["captured_at_utc"])
        self.assertTrue(second["idempotent"])

    def test_same_event_id_with_different_text_is_rejected(self):
        self.capture_in("IN-CONFLICT", text="نسخه اصلی")
        with self.assertRaisesRegex(PLIntakeLedgerError, "immutable event ID reused"):
            self.capture_in("IN-CONFLICT", text="نسخه دستکاری‌شده")

    def test_out_requires_existing_prior_input_and_can_link_more_than_one(self):
        with self.assertRaisesRegex(PLIntakeLedgerError, "related input must already exist"):
            self.capture_out("OUT-ORPHAN", ["MISSING-IN"])
        self.capture_in("IN-A")
        self.capture_in("IN-B")
        result = self.capture_out("OUT-MULTI", ["IN-A", "IN-B"])
        self.assertEqual(result["related_input_event_ids"], ["IN-A", "IN-B"])

    def test_working_copy_revision_never_mutates_immutable_event_reference(self):
        self.capture_in("IN-WORK", text="متن مرجع ثابت")
        original = self.custody.read_reference("IN-WORK")
        revision = self.custody.append_working_copy_revision(
            "IN-WORK", text="نسخه کاری ویرایش‌شده", reason="Edit only the working copy"
        )
        rows = self.custody.read_working_copies("IN-WORK")
        unchanged = self.custody.read_reference("IN-WORK")
        self.assertEqual(original["text"], "متن مرجع ثابت")
        self.assertEqual(unchanged["text"], "متن مرجع ثابت")
        self.assertEqual(rows[0]["working_text"], "متن مرجع ثابت")
        self.assertEqual(rows[1]["working_text"], "نسخه کاری ویرایش‌شده")
        self.assertEqual(revision["working_copy_id"], "IN-WORK:WORK:v2")
        self.assertFalse(revision["reference_mutated"])

    def test_reference_tampering_is_detected(self):
        self.capture_in("IN-TAMPER")
        import json
        comment = next(c for c in self.fake.comments if c["body"].startswith(REFERENCE_MARKER + "\n"))
        record = json.loads(comment["body"].split("\n", 1)[1])
        record["text"] = "دستکاری شد"
        comment["body"] = REFERENCE_MARKER + "\n" + json.dumps(record, ensure_ascii=False)
        with self.assertRaisesRegex(PLIntakeLedgerError, "event reference integrity mismatch"):
            self.custody.read_reference("IN-TAMPER")

    def test_working_copy_tampering_is_detected(self):
        self.capture_in("IN-WORK-TAMPER")
        import json
        comment = next(c for c in self.fake.comments if c["body"].startswith(WORKING_MARKER + "\n"))
        record = json.loads(comment["body"].split("\n", 1)[1])
        record["working_text"] = "دستکاری شد"
        comment["body"] = WORKING_MARKER + "\n" + json.dumps(record, ensure_ascii=False)
        with self.assertRaisesRegex(PLIntakeLedgerError, "working copy integrity mismatch"):
            self.custody.read_working_copies("IN-WORK-TAMPER")

    def test_contract_version_root_queue_and_connection_drift_is_rejected_after_resealing(self):
        # Create both source records before any corruption. The verifier is
        # deliberately fail-closed across the complete ledger; once a reference
        # is corrupted, no subsequent append should be possible until restored.
        self.capture_in("IN-CONTRACT-LOCK")
        self.capture_in("IN-CONTRACT-WORKING")

        reference_comment = next(
            c for c in self.fake.comments
            if c["body"].startswith(REFERENCE_MARKER + "\\n")
            and json.loads(c["body"].split("\\n", 1)[1]).get("event_id") == "IN-CONTRACT-LOCK"
        )
        original_reference_body = reference_comment["body"]
        reference = json.loads(original_reference_body.split("\\n", 1)[1])
        reference["connection_id"] = "PALANG-CONNECTION-OTHER"
        tampered = _seal(reference)
        reference_comment["body"] = REFERENCE_MARKER + "\\n" + json.dumps(tampered, ensure_ascii=False)
        with self.assertRaisesRegex(PLIntakeLedgerError, "contract/version/connection anchor mismatch"):
            self.custody.read_reference("IN-CONTRACT-LOCK")

        # Restore the reference after the negative assertion so the independent
        # working-copy guard can be reached without the earlier corruption
        # masking its result.
        reference_comment["body"] = original_reference_body
        self.assertEqual(self.custody.read_reference("IN-CONTRACT-LOCK")["event_id"], "IN-CONTRACT-LOCK")

        working_comment = next(
            c for c in self.fake.comments
            if c["body"].startswith(WORKING_MARKER + "\\n")
            and json.loads(c["body"].split("\\n", 1)[1]).get("source_event_id") == "IN-CONTRACT-WORKING"
        )
        working = json.loads(working_comment["body"].split("\\n", 1)[1])
        working["queue"] = "NEXT-999"
        tampered_working = _seal(working)
        working_comment["body"] = WORKING_MARKER + "\\n" + json.dumps(tampered_working, ensure_ascii=False)
        with self.assertRaisesRegex(PLIntakeLedgerError, "working-copy contract/version/connection anchor mismatch"):
            self.custody.read_working_copies("IN-CONTRACT-WORKING")

    def test_source_time_mismatch_is_rejected_not_silently_recorded(self):
        with self.assertRaisesRegex(PLIntakeLedgerError, "source Tehran timestamp does not match UTC"):
            self.custody.capture_event(
                goal_id="GOAL-1", thread_id="THREAD-1", event_id="IN-BAD-TIME",
                event_type="IN", text="متن",
                source_event_time_utc="2026-12-06T12:00:00Z",
                source_event_time_tehran="2026-12-06T16:30:00+03:30",
            )


    def test_worker_allocates_unique_event_ids_when_source_does_not_supply_one(self):
        first = process_record({
            "goal_id": "GOAL-AUTO",
            "thread_id": "THREAD-AUTO",
            "event_type": "IN",
            "text": "ورودی اول با شناسه خودکار",
        }, self.ledger)
        second = process_record({
            "goal_id": "GOAL-AUTO",
            "thread_id": "THREAD-AUTO",
            "event_type": "IN",
            "text": "ورودی دوم با شناسه خودکار",
        }, self.ledger)

        first_id = first["event"]["event_id"]
        second_id = second["event"]["event_id"]
        self.assertTrue(first_id.startswith("PALANG-IN-"))
        self.assertTrue(second_id.startswith("PALANG-IN-"))
        self.assertNotEqual(first_id, second_id)
        events = self.custody.read_events(goal_id="GOAL-AUTO", thread_id="THREAD-AUTO")
        self.assertEqual([row["event_id"] for row in events], [first_id, second_id])


if __name__ == "__main__":
    unittest.main()
