import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from goal_interaction_runtime import GoalInteractionLedger, INTERACTION, DELIVERY
from goal_interaction_worker import process_record, PLIntakeLedgerError
from pl_intake_runtime import PLGitHubIntakeLedger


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


class GoalInteractionWorkerTests(unittest.TestCase):

class SyntheticTransportLedger(GoalInteractionLedger):
    """Test-only fake transport adapter; never connected to a live sender."""

    def __init__(self, ledger):
        super().__init__(ledger, transport_receipt_verifier=self.verify_synthetic_receipt)

    @staticmethod
    def verify_synthetic_receipt(receipt):
        return (
            receipt.get("adapter_id") == "TEST-ONLY-SYNTHETIC"
            and receipt.get("attestation") == "SYNTHETIC-TEST-FIXTURE"
            and receipt.get("disposition") == "ACCEPTED"
        )

    def append_delivery_event(self, **kwargs):
        event = kwargs.get("event")
        if event in {"SEND", "RETRY"} and not isinstance(kwargs.get("transport_receipt"), dict):
            supplied_id = kwargs.pop("transport_receipt_id", None)
            interaction_id = kwargs["interaction_id"]
            out_event_id = kwargs.get("out_event_id") or self.read_latest_output(interaction_id)["event_id"]
            out = self._read_output_event(interaction_id, out_event_id)
            kwargs["transport_receipt"] = {
                "receipt_id": supplied_id or f"TEST-TRANSPORT:{kwargs['event_id']}",
                "adapter_id": "TEST-ONLY-SYNTHETIC",
                "disposition": "ACCEPTED",
                "out_event_id": out_event_id,
                "payload_sha256": out["text_sha256"],
                "accepted_at_utc": "2026-12-07T10:00:00Z",
                "accepted_at_tehran": "2026-12-07T13:30:00+03:30",
                "attestation": "SYNTHETIC-TEST-FIXTURE",
            }
        return super().append_delivery_event(**kwargs)


class GoalInteractionWorkerTests(unittest.TestCase):
    def setUp(self):
        self.fake = FakeGitHub()
        self.base = PLGitHubIntakeLedger(token="test-token", requester=self.fake)
        self.ledger = SyntheticTransportLedger(self.base)
        self.criteria = [
            {"criterion_id": "G1", "description": "exact input/output"},
            {"criterion_id": "G2", "description": "multi-turn continuity"},
            {"criterion_id": "G3", "description": "convergence assessment"},
            {"criterion_id": "G4", "description": "delivery receipt"},
            {"criterion_id": "G5", "description": "reopenable point"},
            {"criterion_id": "G6", "description": "four-repository route"},
            {"criterion_id": "G7", "description": "default-branch integration"},
            {"criterion_id": "G8", "description": "live external receiver"},
        ]
        self.ledger.append_goal(
            goal_id="GOAL-001", project_id="PALANG-0.0",
            parent_receipt_id="ISSUE161-ROOT",
            original_input="درخواست مادر",
            acceptance_criteria=self.criteria)
        previous = None
        for turn in (1, 2, 3):
            interaction_id = f"INT-{turn:03d}"
            self.ledger.append_pair(
                goal_id="GOAL-001", interaction_id=interaction_id,
                turn_index=turn, input_text=f"IN {turn}", output_text=f"OUT {turn}",
                previous_interaction_id=previous)
            previous = interaction_id

    def record(self):
        return {
            "goal_id": "GOAL-001",
            "interaction_id": "INT-004",
            "turn_index": 4,
            "previous_interaction_id": "INT-003",
            "input_text": ".اتصال",
            "input_time_utc": "2026-12-04T03:51:09Z",
            "input_time_tehran": "2026-12-04T07:21:09+03:30",
            "output_text": "Final response for this interaction.",
            "output_time_utc": "UNKNOWN",
            "output_time_tehran": "UNKNOWN",
            "assessment_id": "ASSESS-INT-004",
            "criterion_results": [
                {"criterion_id": "G1", "status": "MET"},
                {"criterion_id": "G2", "status": "MET"},
                {"criterion_id": "G3", "status": "MET"},
                {"criterion_id": "G4", "status": "MET"},
                {"criterion_id": "G5", "status": "MET"},
                {"criterion_id": "G6", "status": "MET"},
                {"criterion_id": "G7", "status": "MISSING"},
                {"criterion_id": "G8", "status": "MISSING"},
            ],
            "user_acceptance": "UNCONFIRMED",
            "assessed_at_utc": "UNKNOWN",
            "assessed_at_tehran": "UNKNOWN",
            "assessment_note": "Test record only.",
            "delivery_id": "DEL-INT-004",
            "delivery_time_utc": "UNKNOWN",
            "delivery_time_tehran": "UNKNOWN",
        }

    def test_worker_applies_exact_in_revision_without_rewriting_base(self):
        record = self.record()
        base_text = "ورودی اولیه با خطای رونویسی"
        self.ledger.append_input(
            goal_id=record["goal_id"],
            interaction_id=record["interaction_id"],
            turn_index=record["turn_index"],
            input_text=base_text,
            previous_interaction_id=record["previous_interaction_id"],
            input_time_utc=record["input_time_utc"],
            input_time_tehran=record["input_time_tehran"])
        base = self.ledger._one(INTERACTION, "event_id", record["interaction_id"] + ":IN")
        record["input_text"] = "ورودی دقیق و اصلاح‌شده کاربر"
        record["input_revision"] = {
            "revision_id": "INT-004-IN-EXACT-V2",
            "previous_text_sha256": base["text_sha256"],
            "reason": "Owner-verbatim correction after transcription defect.",
            "source_amendment_comment_id": "7400829790",
        }
        result = process_record(record, self.ledger)
        self.assertEqual(result["input_readback"], "VERIFIED")
        pair = self.ledger.read_pair("INT-004")
        self.assertEqual(pair["IN"]["text"], record["input_text"])
        self.assertEqual(pair["OUT"]["text"], record["output_text"])
        untouched = self.ledger._one(INTERACTION, "event_id", "INT-004:IN")
        self.assertEqual(untouched["text"], base_text)
        self.assertNotEqual(untouched["text"], pair["IN"]["text"])
        self.assertEqual(len(self.ledger._all("PALANG-PL-INTERACTION-IN-REVISION-V1")), 1)
        count = len(self.fake.comments)
        second = process_record(record, self.ledger)
        self.assertEqual(second["input_sha256"], result["input_sha256"])
        self.assertEqual(len(self.fake.comments), count)

    def test_worker_appends_exact_output_revision_without_overwriting_base(self):
        record = self.record()
        process_record(record, self.ledger)
        base = self.ledger.read_pair("INT-004")["OUT"]
        revised_text = "OUT V2 — متن دقیق و نسخه‌بندی‌شده"
        record["output_text"] = revised_text
        record["output_revision"] = {
            "revision_id": "INT-004-OUT-V2",
            "reason": "Append-only correction after exact owner-visible OUT review.",
        }
        record["assessment_id"] = "ASSESS-INT-004-OUT-V2"
        record["delivery_id"] = "DEL-INT-004-OUT-V2"
        first = process_record(record, self.ledger)
        pair = self.ledger.read_pair("INT-004")
        self.assertEqual(pair["OUT"]["event_id"], "INT-004:OUT:INT-004-OUT-V2")
        self.assertEqual(pair["OUT"]["text"], revised_text)
        self.assertEqual(base["text"], "Final response for this interaction.")
        self.assertEqual(first["output_readback"], "VERIFIED")
        self.assertEqual(first["delivery"]["status"], "SEALED")
        self.assertFalse(first["delivery"]["user_visible_delivery_proven"])
        count = len(self.fake.comments)
        second = process_record(record, self.ledger)
        self.assertEqual(second["output_sha256"], first["output_sha256"])
        self.assertEqual(len(self.fake.comments), count)

    def test_exact_input_output_assessment_and_delivery_are_durable(self):
        result = process_record(self.record(), self.ledger)
        self.assertEqual(result["status"], "OUT_CAPTURED_AWAITING_TRANSPORT")
        self.assertEqual(result["delivery"]["status"], "SEALED")
        self.assertEqual(result["delivery"]["delivery_state"], "AWAITING_TRANSPORT")
        self.assertFalse(result["delivery"]["transport_handoff_proven"])
        self.assertFalse(result["delivery"]["user_visible_delivery_proven"])
        pair = self.ledger.read_pair("INT-004")
        self.assertEqual(pair["IN"]["text"], ".اتصال")
        self.assertEqual(pair["OUT"]["text"], "Final response for this interaction.")
        self.assertEqual(len(self.ledger.read_delivery("DEL-INT-004")), 2)
        assessment = self.base._records("PALANG-PL-GOAL-ASSESSMENT-V1")[0][0]
        self.assertEqual(assessment["user_acceptance"], "UNCONFIRMED")
        self.assertEqual(assessment["coverage_ratio"], 6 / 8)

    def test_exact_retry_is_idempotent(self):
        record = self.record()
        first = process_record(record, self.ledger)
        count = len(self.fake.comments)
        second = process_record(record, self.ledger)
        self.assertEqual(first["output_sha256"], second["output_sha256"])
        self.assertEqual(count, len(self.fake.comments))

    def test_changed_input_or_output_under_same_interaction_id_is_rejected(self):
        record = self.record()
        process_record(record, self.ledger)
        changed = dict(record, input_text=".اتصال تغییرکرده")
        with self.assertRaisesRegex(PLIntakeLedgerError, "IN retry conflict"):
            process_record(changed, self.ledger)
        changed_output = dict(record, output_text="different OUT")
        with self.assertRaisesRegex(PLIntakeLedgerError, "OUT retry conflict"):
            process_record(changed_output, self.ledger)

    def test_partial_input_only_checkpoint_resumes_without_duplicate_in(self):
        record = self.record()
        self.ledger.append_input(
            goal_id=record["goal_id"],
            interaction_id=record["interaction_id"],
            turn_index=record["turn_index"],
            input_text=record["input_text"],
            previous_interaction_id=record["previous_interaction_id"],
            input_time_utc=record["input_time_utc"],
            input_time_tehran=record["input_time_tehran"])
        count = len(self.fake.comments)
        result = process_record(record, self.ledger)
        self.assertEqual(result["delivery"]["status"], "SEALED")
        records = [
            json.loads(c["body"].split("\n", 1)[1])
            for c in self.fake.comments
            if c["body"].startswith(INTERACTION + "\n")
        ]
        self.assertEqual(sum(1 for r in records if r.get("event_id") == "INT-004:IN"), 1)

    def test_user_reported_missing_previous_out_moves_sent_to_delivery_unknown(self):
        record = self.record()
        process_record(record, self.ledger)
        # Simulate the delivered output from turn 4 as an earlier SENT receipt.
        prior_turn = "INT-003"
        prior_pair = self.ledger.read_pair(prior_turn)
        prior_delivery_id = "DEL-PRIOR-INT-003"
        for event, event_id in [
            ("PREPARE", "DEL-PRIOR-INT-003:PREPARE"),
            ("SEAL", "DEL-PRIOR-INT-003:SEAL"),
            ("SEND", "DEL-PRIOR-INT-003:SEND"),
        ]:
            self.ledger.append_delivery_event(
                delivery_id=prior_delivery_id, event_id=event_id,
                goal_id="GOAL-001", interaction_id=prior_turn, event=event,
                payload_sha256=prior_pair["OUT"]["text_sha256"],
                transport_receipt_id=(f"TEST-TRANSPORT:{event_id}" if event == "SEND" else None),
                out_event_id=prior_pair["OUT"]["event_id"])
        recovery = {
            "delivery_id": prior_delivery_id,
            "goal_id": "GOAL-001",
            "interaction_id": prior_turn,
            "out_event_id": prior_pair["OUT"]["event_id"],
            "payload_sha256": prior_pair["OUT"]["text_sha256"],
            "event_id": "DEL-PRIOR-INT-003:USER-REPORTED-MISSING",
            "reported_missing_by_event_id": "INT-004:IN",
        }
        from goal_interaction_worker import _record_user_reported_missing_delivery
        result = _record_user_reported_missing_delivery(self.ledger, recovery)
        self.assertEqual(result["status"], "DELIVERY_UNKNOWN")
        final = self.ledger.read_delivery(prior_delivery_id)[-1]
        self.assertEqual(final["reported_missing_by_event_id"], "INT-004:IN")
        self.assertFalse(final["user_visible_delivery_proven"])
        repeated = _record_user_reported_missing_delivery(self.ledger, recovery)
        self.assertTrue(repeated["idempotent"])
        self.assertEqual(len(self.ledger.read_delivery(prior_delivery_id)), 4)

    def test_timeout_without_later_user_input_evidence_is_rejected(self):
        record = self.record()
        process_record(record, self.ledger)
        prior_pair = self.ledger.read_pair("INT-003")
        prior_delivery_id = "DEL-PRIOR-INT-003-2"
        for event, event_id in [
            ("PREPARE", "DEL-PRIOR-INT-003-2:PREPARE"),
            ("SEAL", "DEL-PRIOR-INT-003-2:SEAL"),
            ("SEND", "DEL-PRIOR-INT-003-2:SEND"),
        ]:
            self.ledger.append_delivery_event(
                delivery_id=prior_delivery_id, event_id=event_id,
                goal_id="GOAL-001", interaction_id="INT-003", event=event,
                payload_sha256=prior_pair["OUT"]["text_sha256"],
                transport_receipt_id=(f"TEST-TRANSPORT:{event_id}" if event == "SEND" else None),
                out_event_id=prior_pair["OUT"]["event_id"])
        with self.assertRaisesRegex(PLIntakeLedgerError, "later user IN"):
            self.ledger.append_delivery_event(
                delivery_id=prior_delivery_id, event_id="DEL-PRIOR-INT-003-2:TIMEOUT",
                goal_id="GOAL-001", interaction_id="INT-003", event="TIMEOUT",
                payload_sha256=prior_pair["OUT"]["text_sha256"],
                out_event_id=prior_pair["OUT"]["event_id"],
                reported_missing_by_event_id="INT-001:IN")

    def test_timeout_report_must_reference_later_user_input_in_same_goal(self):
        record = self.record()
        process_record(record, self.ledger)
        prior_pair = self.ledger.read_pair("INT-003")
        prior_delivery_id = "DEL-PRIOR-INT-003-2"
        for event, event_id in [
            ("PREPARE", "DEL-PRIOR-INT-003-2:PREPARE"),
            ("SEAL", "DEL-PRIOR-INT-003-2:SEAL"),
            ("SEND", "DEL-PRIOR-INT-003-2:SEND"),
        ]:
            self.ledger.append_delivery_event(
                delivery_id=prior_delivery_id, event_id=event_id,
                goal_id="GOAL-001", interaction_id="INT-003", event=event,
                payload_sha256=prior_pair["OUT"]["text_sha256"],
                transport_receipt_id=(f"TEST-TRANSPORT:{event_id}" if event == "SEND" else None),
                out_event_id=prior_pair["OUT"]["event_id"])
        with self.assertRaisesRegex(PLIntakeLedgerError, "later user IN"):
            self.ledger.append_delivery_event(
                delivery_id=prior_delivery_id, event_id="DEL-PRIOR-INT-003-2:TIMEOUT",
                goal_id="GOAL-001", interaction_id="INT-003", event="TIMEOUT",
                payload_sha256=prior_pair["OUT"]["text_sha256"],
                out_event_id=prior_pair["OUT"]["event_id"],
                reported_missing_by_event_id="INT-001:IN")

    def test_turn_five_report_marks_prior_out_unknown_and_leaves_new_out_sealed(self):
        turn4 = self.record()
        process_record(turn4, self.ledger)
        turn4_pair = self.ledger.read_pair("INT-004")
        # This fixture represents a transport adapter response. The production
        # worker itself is not allowed to manufacture this receipt.
        self.ledger.append_delivery_event(
            delivery_id="DEL-INT-004",
            event_id="DEL-INT-004:TEST-TRANSPORT-SEND",
            goal_id="GOAL-001",
            interaction_id="INT-004",
            event="SEND",
            payload_sha256=turn4_pair["OUT"]["text_sha256"],
            transport_receipt_id="TEST-TRANSPORT:DEL-INT-004",
            out_event_id=turn4_pair["OUT"]["event_id"],
        )
        turn5 = dict(
            turn4,
            interaction_id="INT-005",
            turn_index=5,
            previous_interaction_id="INT-004",
            input_text="پاسخ قبلی به دستم نرسید؛ دوباره تحویل بده",
            output_text="مالکانه: پاسخ جدید برای turn پنج",
            assessment_id="ASSESS-INT-005",
            delivery_id="DEL-INT-005",
            prior_delivery_recovery={
                "delivery_id": "DEL-INT-004",
                "goal_id": "GOAL-001",
                "interaction_id": "INT-004",
                "out_event_id": "INT-004:OUT",
                "payload_sha256": turn4_pair["OUT"]["text_sha256"],
                "event_id": "DEL-INT-004:USER-REPORTED-MISSING",
                "reported_missing_by_event_id": "INT-005:IN",
            },
        )
        result = process_record(turn5, self.ledger)
        previous = self.ledger.read_delivery("DEL-INT-004")
        current = self.ledger.read_delivery("DEL-INT-005")
        self.assertEqual(previous[-2]["status"], "SENT")
        self.assertEqual(previous[-2]["transport_receipt_id"], "TEST-TRANSPORT:DEL-INT-004")
        self.assertEqual(previous[-1]["reported_missing_by_event_id"], "INT-005:IN")
        self.assertEqual(previous[-1]["event"], "TIMEOUT")
        self.assertEqual(previous[-1]["status"], "DELIVERY_UNKNOWN")
        self.assertEqual(previous[-1]["payload_sha256"], turn4_pair["OUT"]["text_sha256"])
        self.assertEqual(previous[-1]["out_event_id"], turn4_pair["OUT"]["event_id"])
        self.assertFalse(previous[-1]["user_visible_delivery_proven"])
        self.assertEqual(current[-1]["status"], "SEALED")
        self.assertFalse(current[-1]["user_visible_delivery_proven"])
        self.assertEqual(result["prior_delivery_recovery"]["status"], "DELIVERY_UNKNOWN")
        self.assertEqual(
            result["prior_delivery_recovery"]["retry_state"],
            "BLOCKED_UNTIL_REAL_TRANSPORT_ADAPTER_RECEIPT",
        )
        # Exact retry must not duplicate either the new delivery or prior timeout/retry.
        count = len(self.fake.comments)
        second = process_record(turn5, self.ledger)
        self.assertEqual(second["delivery"]["status"], "SEALED")
        self.assertEqual(len(self.fake.comments), count)
        self.assertEqual(len(self.ledger.read_delivery("DEL-INT-004")), 4)

    def test_worker_preserves_existing_delivery_unknown_without_resending_or_ack(self):
        record = self.record()
        process_record(record, self.ledger)
        # A later owner/user report can move a previously SENT delivery to UNKNOWN.
        from goal_interaction_worker import _record_user_reported_missing_delivery
        prior_pair = self.ledger.read_pair("INT-003")
        prior_delivery_id = "DEL-PRIOR-INT-003-UNKNOWN"
        for event, event_id in [
            ("PREPARE", "DEL-PRIOR-INT-003-UNKNOWN:PREPARE"),
            ("SEAL", "DEL-PRIOR-INT-003-UNKNOWN:SEAL"),
            ("SEND", "DEL-PRIOR-INT-003-UNKNOWN:SEND"),
        ]:
            self.ledger.append_delivery_event(
                delivery_id=prior_delivery_id, event_id=event_id,
                goal_id="GOAL-001", interaction_id="INT-003", event=event,
                payload_sha256=prior_pair["OUT"]["text_sha256"],
                transport_receipt_id=(f"TEST-TRANSPORT:{event_id}" if event == "SEND" else None),
                out_event_id=prior_pair["OUT"]["event_id"])
        self.ledger.append_pair(
            goal_id="GOAL-001", interaction_id="INT-005", turn_index=5,
            input_text="قبلی نرسید", output_text="پاسخ جدید",
            previous_interaction_id="INT-004")
        _record_user_reported_missing_delivery(self.ledger, {
            "delivery_id": prior_delivery_id, "goal_id": "GOAL-001",
            "interaction_id": "INT-003", "out_event_id": prior_pair["OUT"]["event_id"],
            "payload_sha256": prior_pair["OUT"]["text_sha256"],
            "event_id": prior_delivery_id + ":TIMEOUT",
            "reported_missing_by_event_id": "INT-005:IN",
        })
        # Replay turn 4 while its old delivery is DELIVERY_UNKNOWN.
        old = self.record()
        result = process_record(old, self.ledger)
        self.assertEqual(result["delivery"]["status"], "SEALED")
        unknown = self.ledger.read_delivery(prior_delivery_id)
        self.assertEqual(unknown[-1]["status"], "DELIVERY_UNKNOWN")
        self.assertFalse(unknown[-1]["user_visible_delivery_proven"])
        self.assertEqual(len(unknown), 4)

    def test_send_requires_a_real_adapter_receipt_and_is_not_user_ack(self):
        result = process_record(self.record(), self.ledger)
        pair = self.ledger.read_pair("INT-004")
        self.assertEqual(result["delivery"]["status"], "SEALED")
        production_ledger = GoalInteractionLedger(self.base)
        with self.assertRaisesRegex(PLIntakeLedgerError, "no real host transport receipt verifier"):
            production_ledger.append_delivery_event(
                delivery_id="DEL-INT-004",
                event_id="DEL-INT-004:SEND-WITHOUT-RECEIPT",
                goal_id="GOAL-001",
                interaction_id="INT-004",
                event="SEND",
                payload_sha256=pair["OUT"]["text_sha256"],
                out_event_id=pair["OUT"]["event_id"],
            )
        sent = self.ledger.append_delivery_event(
            delivery_id="DEL-INT-004",
            event_id="DEL-INT-004:SEND-WITH-RECEIPT",
            goal_id="GOAL-001",
            interaction_id="INT-004",
            event="SEND",
            payload_sha256=pair["OUT"]["text_sha256"],
            transport_receipt_id="TEST-TRANSPORT:ACCEPTED-001",
            out_event_id=pair["OUT"]["event_id"],
        )
        self.assertEqual(sent["status"], "SENT")
        history = self.ledger.read_delivery("DEL-INT-004")
        self.assertEqual(history[-1]["transport_receipt_id"], "TEST-TRANSPORT:ACCEPTED-001")
        self.assertFalse(history[-1]["user_visible_delivery_proven"])
        self.assertNotIn("ACKED", [x["status"] for x in history])


if __name__ == "__main__":
    unittest.main()
