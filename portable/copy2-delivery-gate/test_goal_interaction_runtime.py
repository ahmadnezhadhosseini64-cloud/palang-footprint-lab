import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pl_intake_runtime import PLGitHubIntakeLedger, PLIntakeLedgerError
from goal_interaction_runtime import GoalInteractionLedger, GOAL, INTERACTION, INTERACTION_AMENDMENT, ASSESSMENT, GOAL_STATE, DELIVERY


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
            item = {"id": self.next_id,
                    "html_url": f"https://github.com/palang-public-lab-synthetic/fixture-ledger/pull/3#issuecomment-{self.next_id}",
                    "body": body["body"]}
            self.next_id += 1
            self.comments.append(item)
            return item, ""
        raise AssertionError(method)


class SyntheticTransportLedger(GoalInteractionLedger):
    """Test-only adapter; never used by the production worker."""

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
            receipt = {
                "receipt_id": supplied_id or f"TEST-TRANSPORT:{kwargs['event_id']}",
                "adapter_id": "TEST-ONLY-SYNTHETIC",
                "disposition": "ACCEPTED",
                "out_event_id": out_event_id,
                "payload_sha256": out["text_sha256"],
                "accepted_at_utc": "2026-12-07T10:00:00Z",
                "accepted_at_tehran": "2026-12-07T13:30:00+03:30",
                "attestation": "SYNTHETIC-TEST-FIXTURE",
            }
            kwargs["transport_receipt"] = receipt
        return super().append_delivery_event(**kwargs)


class GoalInteractionTests(unittest.TestCase):
    def setUp(self):
        self.fake = FakeGitHub()
        self.base = PLGitHubIntakeLedger(token="test-token", requester=self.fake)
        self.ledger = SyntheticTransportLedger(self.base)
        self.ledger.append_goal(
            goal_id="GOAL-001", project_id="PALANG-0.0",
            parent_receipt_id="ISSUE161-ROOT",
            original_input="درخواست اولیه\nبا خط دوم",
            acceptance_criteria=[
                {"criterion_id": "C1", "description": "exact IN/OUT"},
                {"criterion_id": "C2", "description": "multi-turn continuity"},
                {"criterion_id": "C3", "description": "separate user ACK"},
            ])

    def add_pair(self, interaction_id="INT-001", turn=1, previous=None,
                 input_text="ورودی کامل\nدوم", output_text="خروجی کامل پلنگ"):
        return self.ledger.append_pair(
            goal_id="GOAL-001", interaction_id=interaction_id, turn_index=turn,
            input_text=input_text, output_text=output_text,
            previous_interaction_id=previous)

    def test_input_revision_preserves_base_and_resolves_exact_text_append_only(self):
        self.add_pair()
        base = self.ledger._one(INTERACTION, "event_id", "INT-001:IN")
        # Simulate the legacy bad-hash IN and repair only through a linked revision.
        marker = INTERACTION
        source_comment = next(
            c for c in self.fake.comments
            if c["body"].startswith(marker + "\n")
            and __import__("json").loads(c["body"].split("\n", 1)[1]).get("event_id") == "INT-001:IN")
        base_record = __import__("json").loads(source_comment["body"].split("\n", 1)[1])
        base_record["text_sha256"] = "f" * 64
        source_comment["body"] = marker + "\n" + __import__("json").dumps(base_record, ensure_ascii=False)
        base = self.ledger._one(INTERACTION, "event_id", "INT-001:IN")
        exact_text = "متن خام دقیق کاربر\nبا خط دوم"
        ref = self.ledger.append_input_revision(
            revision_id="INT-001-IN-EXACT-V2",
            goal_id="GOAL-001",
            interaction_id="INT-001",
            text=exact_text,
            previous_text_sha256=base["text_sha256"],
            reason="Append-only correction after a detected transcription defect.",
            source_amendment_comment_id="7400829790")
        pair = self.ledger.read_pair("INT-001")
        self.assertTrue(ref)
        self.assertEqual(pair["IN"]["text"], exact_text)
        self.assertEqual(pair["IN"]["event_id"], "INT-001:IN")
        self.assertEqual(pair["IN"]["text_sha256"], __import__("hashlib").sha256(exact_text.encode("utf-8")).hexdigest())
        untouched = self.ledger._one(INTERACTION, "event_id", "INT-001:IN")
        self.assertNotEqual(untouched["text"], exact_text)
        self.assertEqual(len(self.ledger._all("PALANG-PL-INTERACTION-IN-REVISION-V1")), 1)
        retry = self.ledger.append_input_revision(
            revision_id="INT-001-IN-EXACT-V2",
            goal_id="GOAL-001",
            interaction_id="INT-001",
            text=exact_text,
            previous_text_sha256=base["text_sha256"],
            reason="Append-only correction after a detected transcription defect.",
            source_amendment_comment_id="7400829790")
        self.assertEqual(retry, "IDEMPOTENT")

    def test_input_revision_tampering_is_detected_on_readback(self):
        self.add_pair()
        base = self.ledger._one(INTERACTION, "event_id", "INT-001:IN")
        self.ledger.append_input_revision(
            revision_id="INT-001-IN-TAMPER-CHECK",
            goal_id="GOAL-001",
            interaction_id="INT-001",
            text="نسخهٔ دقیق",
            previous_text_sha256=base["text_sha256"],
            reason="Tamper-detection regression.")
        marker = "PALANG-PL-INTERACTION-IN-REVISION-V1"
        comment = next(c for c in self.fake.comments if c["body"].startswith(marker + "\n"))
        row = __import__("json").loads(comment["body"].split("\n", 1)[1])
        row["text"] = "نسخهٔ دستکاری‌شده"
        comment["body"] = marker + "\n" + __import__("json").dumps(row, ensure_ascii=False)
        with self.assertRaisesRegex(PLIntakeLedgerError, "IN revision chain or digest"):
            self.ledger.read_pair("INT-001")

    def test_input_revision_rejects_wrong_previous_hash(self):
        self.add_pair()
        with self.assertRaisesRegex(PLIntakeLedgerError, "previous digest"):
            self.ledger.append_input_revision(
                revision_id="INT-001-IN-BAD",
                goal_id="GOAL-001",
                interaction_id="INT-001",
                text="tampered",
                previous_text_sha256="f" * 64,
                reason="must fail closed")

    def test_goal_preserves_original_request_in_existing_private_ledger(self):
        goal = self.ledger.read_goal("GOAL-001")
        self.assertEqual(goal["original_input"], "درخواست اولیه\nبا خط دوم")
        self.assertTrue(any(c["body"].startswith(GOAL + "\n") for c in self.fake.comments))

    def test_exact_input_amendment_preserves_original_record_and_updates_canonical_readback(self):
        exact = "متن خام کامل کاربر\nبا خط دوم و نشانه‌ها: «امانت‌داری»"
        ref = self.ledger.append_goal_exact_input_amendment(
            goal_id="GOAL-001", amendment_id="GOAL-001-EXACT-INPUT-V2",
            original_input=exact, supersedes_comment_id="7386455749",
            reason="Replace the initial goal stub with the full exact owner message; append-only.")
        canonical = self.ledger.read_goal("GOAL-001")
        self.assertTrue(ref)
        self.assertEqual(canonical["original_input"], exact)
        self.assertEqual(canonical["original_input_sha256"], __import__("hashlib").sha256(exact.encode("utf-8")).hexdigest())
        self.assertEqual(canonical["original_input_amendment_id"], "GOAL-001-EXACT-INPUT-V2")
        self.assertEqual(len(self.base._records(GOAL)), 1)
        self.assertEqual(len(self.base._records("PALANG-PL-GOAL-EXACT-INPUT-AMENDMENT-V1")), 1)

    def test_out_digest_amendment_preserves_text_and_corrects_hash_append_only(self):
        self.add_pair()
        original = self.base._records(INTERACTION)
        original_out, original_comment = next(
            (r, c) for r, c in original if r["role"] == "ASSISTANT")
        exact_text = original_out["text"]
        # Model a legacy stored OUT whose text is exact but whose recorded digest is wrong.
        previous_digest = "f" * 64
        legacy_record = dict(original_out, text_sha256=previous_digest)
        original_comment["body"] = INTERACTION + "\n" + __import__("json").dumps(legacy_record, ensure_ascii=False)
        correct_digest = __import__("hashlib").sha256(exact_text.encode("utf-8")).hexdigest()
        ref = self.ledger.append_interaction_digest_amendment(
            amendment_id="INT-001-OUT-DIGEST-V2",
            event_id="INT-001:OUT",
            exact_text=exact_text,
            previous_digest=previous_digest,
            reason="Append-only correction after exact read-back detected the terminal-newline digest mismatch.",
            supersedes_comment_id="7386615323")
        corrected = self.ledger.read_pair("INT-001")["OUT"]
        self.assertTrue(ref)
        self.assertEqual(corrected["text"], exact_text)
        self.assertEqual(corrected["text_sha256"], correct_digest)
        original_after = self.base._records(INTERACTION)
        untouched = next(r for r, _ in original_after if r["event_id"] == "INT-001:OUT")
        self.assertEqual(untouched["text"], exact_text)
        self.assertEqual(untouched["text_sha256"], previous_digest)
        self.assertEqual(sum(1 for c in self.fake.comments if c["body"].startswith(INTERACTION_AMENDMENT + "\n")), 1)

    def test_out_revision_digest_amendment_repairs_hash_without_rewriting_revision(self):
        self.add_pair()
        self.ledger.append_out_revision(
            revision_id="INT-001-OUT-V2",
            interaction_id="INT-001",
            output_text="پاسخ نسخهٔ دوم دقیق",
            reason="Revision with a legacy digest defect.")
        revision, source_comment = next(
            (r, c) for r, c in self.base._records("PALANG-PL-INTERACTION-OUT-REVISION-V1")
            if r.get("revision_id") == "INT-001-OUT-V2")
        wrong_digest = "f" * 64
        legacy = dict(revision, text_sha256=wrong_digest)
        source_comment["body"] = "PALANG-PL-INTERACTION-OUT-REVISION-V1\n" + __import__("json").dumps(legacy, ensure_ascii=False)
        correct_digest = __import__("hashlib").sha256(revision["text"].encode("utf-8")).hexdigest()
        ref = self.ledger.append_interaction_digest_amendment(
            amendment_id="INT-001-OUT-V2-DIGEST-FIX",
            event_id=revision["event_id"],
            exact_text=revision["text"],
            previous_digest=wrong_digest,
            reason="Append-only repair of the recorded digest after independent exact read-back.",
            supersedes_comment_id="7401110428")
        corrected = self.ledger.read_latest_output("INT-001")
        self.assertTrue(ref)
        self.assertEqual(corrected["event_id"], revision["event_id"])
        self.assertEqual(corrected["text"], revision["text"])
        self.assertEqual(corrected["text_sha256"], correct_digest)
        untouched = self.ledger._one("PALANG-PL-INTERACTION-OUT-REVISION-V1", "revision_id", "INT-001-OUT-V2")
        self.assertEqual(untouched["text"], revision["text"])
        self.assertEqual(untouched["text_sha256"], wrong_digest)
        self.assertEqual(len(self.base._records("PALANG-PL-INTERACTION-DIGEST-AMENDMENT-V1")), 1)

    def test_out_digest_amendment_cannot_change_exact_text(self):
        self.add_pair()
        original_out = next(r for r, _ in self.base._records(INTERACTION) if r["role"] == "ASSISTANT")
        correct_digest = __import__("hashlib").sha256(original_out["text"].encode("utf-8")).hexdigest()
        with self.assertRaisesRegex(PLIntakeLedgerError, "differs from immutable"):
            self.ledger.append_interaction_digest_amendment(
                amendment_id="INT-001-OUT-DIGEST-BAD",
                event_id="INT-001:OUT",
                exact_text=original_out["text"]+"changed",
                previous_digest=original_out["text_sha256"],
                reason="must reject text rewrite",
                supersedes_comment_id="7386615323")

    def test_exact_unicode_and_linebreak_in_out_pair_readback(self):
        self.add_pair()
        pair = self.ledger.read_pair("INT-001")
        self.assertEqual(pair["IN"]["text"], "ورودی کامل\nدوم")
        self.assertEqual(pair["OUT"]["text"], "خروجی کامل پلنگ")
        self.assertEqual(pair["IN"]["linked_event_id"], pair["OUT"]["event_id"])
        self.assertEqual(pair["OUT"]["linked_event_id"], pair["IN"]["event_id"])

    def test_exact_pair_retry_is_idempotent_and_conflict_rejected(self):
        first = self.add_pair()
        count = len(self.fake.comments)
        second = self.add_pair()
        self.assertEqual(first, second)
        self.assertEqual(count, len(self.fake.comments))
        with self.assertRaises(PLIntakeLedgerError):
            self.add_pair(input_text="متن اصلاح‌شده")

    def test_turn_sequence_and_parent_interaction_required(self):
        self.add_pair()
        with self.assertRaisesRegex(PLIntakeLedgerError, "turn sequence gap"):
            self.add_pair("INT-003", 3, "INT-001")
        with self.assertRaisesRegex(PLIntakeLedgerError, "previous interaction"):
            self.add_pair("INT-002", 2, None)

    def test_assessment_measures_criteria_and_keeps_silence_unconfirmed(self):
        self.add_pair()
        self.ledger.append_assessment(
            assessment_id="ASSESS-001", goal_id="GOAL-001", interaction_id="INT-001",
            criterion_results=[
                {"criterion_id": "C1", "status": "MET"},
                {"criterion_id": "C2", "status": "UNKNOWN"},
                {"criterion_id": "C3", "status": "MISSING"},
            ])
        row = self.base._records(ASSESSMENT)[0][0]
        self.assertEqual(row["coverage_ratio"], 1 / 3)
        self.assertEqual(row["user_acceptance"], "UNCONFIRMED")
        self.assertEqual(row["missing_criteria"], ["C3"])

    def test_assessment_requires_every_criterion_once(self):
        self.add_pair()
        with self.assertRaisesRegex(PLIntakeLedgerError, "exactly one"):
            self.ledger.append_assessment(
                assessment_id="ASSESS-BAD", goal_id="GOAL-001", interaction_id="INT-001",
                criterion_results=[{"criterion_id": "C1", "status": "MET"}])

    def test_acceptance_requires_a_later_user_input_event(self):
        self.add_pair()
        self.add_pair("INT-002", 2, "INT-001", "بله همین خروجی را می‌خواستم", "پاسخ بعدی")
        with self.assertRaisesRegex(PLIntakeLedgerError, "must follow"):
            self.ledger.append_assessment(
                assessment_id="ASSESS-BAD-ACK", goal_id="GOAL-001", interaction_id="INT-001",
                criterion_results=[{"criterion_id": "C1", "status": "MET"},
                                   {"criterion_id": "C2", "status": "MET"},
                                   {"criterion_id": "C3", "status": "MET"}],
                user_acceptance="ACCEPTED", acceptance_evidence_event_id="INT-001:IN")
        self.ledger.append_assessment(
            assessment_id="ASSESS-GOOD-ACK", goal_id="GOAL-001", interaction_id="INT-001",
            criterion_results=[{"criterion_id": "C1", "status": "MET"},
                               {"criterion_id": "C2", "status": "MET"},
                               {"criterion_id": "C3", "status": "MET"}],
            user_acceptance="ACCEPTED", acceptance_evidence_event_id="INT-002:IN")

    def test_unknown_time_must_be_unknown_on_both_sides(self):
        with self.assertRaisesRegex(PLIntakeLedgerError, "UNKNOWN together"):
            self.ledger.append_pair(
                goal_id="GOAL-001", interaction_id="INT-TIME", turn_index=1,
                input_text="IN", output_text="OUT",
                input_time_utc="UNKNOWN", input_time_tehran="2026-12-03T00:00:00+03:30")

    def test_closed_goal_remains_reopenable(self):
        self.ledger.set_goal_state(
            state_event_id="STATE-CLOSE", goal_id="GOAL-001", state="CLOSED_REOPENABLE",
            decided_by="PALANG_YAAR", reason="Verified stopping point; not permanent deletion.")
        self.ledger.set_goal_state(
            state_event_id="STATE-REOPEN", goal_id="GOAL-001", state="REOPENED",
            decided_by="PALANG_YAAR", reason="New evidence arrived.", source_event_id="INT-002:IN")
        states = [r for r, _ in self.base._records(GOAL_STATE)]
        self.assertEqual([x["state"] for x in states], ["CLOSED_REOPENABLE", "REOPENED"])

    def test_new_interaction_reopens_a_closed_goal_without_erasing_closure(self):
        self.ledger.set_goal_state(
            state_event_id="STATE-CLOSE", goal_id="GOAL-001", state="CLOSED_REOPENABLE",
            decided_by="PALANG_YAAR", reason="Verified stopping point.")
        self.add_pair("INT-AFTER-CLOSE", 1, None, "شاهد تازه", "بررسی تازه")
        states = [r for r, _ in self.base._records(GOAL_STATE)]
        self.assertEqual([x["state"] for x in states], ["CLOSED_REOPENABLE", "REOPENED"])
        self.assertEqual(states[-1]["source_event_id"], "INT-AFTER-CLOSE:IN")
    def test_every_new_goal_and_interaction_record_is_contract_bound_and_drift_fails_closed(self):
        self.add_pair()
        goal = self.ledger._one(GOAL, "goal_id", "GOAL-001")
        interaction_in = self.ledger._one(INTERACTION, "event_id", "INT-001:IN")
        for record in (goal, interaction_in):
            self.assertEqual(record["contract_id"], "PALANG-OUT-DELIVERY-STATE-MACHINE-20261207-001")
            self.assertEqual(record["contract_version"], 1)
            self.assertEqual(record["project_root"], "POINT-0/GOLDEN")
            self.assertEqual(record["queue"], "NEXT-051")
            self.assertEqual(record["connection_id"], "PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001")
            self.assertEqual(len(record["contract_anchor_sha256"]), 64)

        comment = next(
            c for c in self.fake.comments
            if c["body"].startswith(INTERACTION + "\n")
            and __import__("json").loads(c["body"].split("\n", 1)[1]).get("event_id") == "INT-001:IN"
        )
        stored = __import__("json").loads(comment["body"].split("\n", 1)[1])
        stored["connection_id"] = "PALANG-CONNECTION-DRIFT"
        comment["body"] = INTERACTION + "\n" + __import__("json").dumps(stored, ensure_ascii=False)
        with self.assertRaisesRegex(PLIntakeLedgerError, "contract/version/root/queue/connection anchor mismatch"):
            self.ledger.read_pair("INT-001")

    def test_delivery_contract_connection_root_and_transition_drift_fail_readback(self):
        self.add_pair()
        pair = self.ledger.read_pair("INT-001")
        common = dict(
            delivery_id="DELIVERY-CONTRACT-LOCK",
            goal_id="GOAL-001",
            interaction_id="INT-001",
            payload_sha256=pair["OUT"]["text_sha256"],
        )
        self.ledger.append_delivery_event(**common, event="PREPARE", event_id="LOCK-PREP")
        self.ledger.append_delivery_event(**common, event="SEAL", event_id="LOCK-SEAL")
        marker_comment = next(
            c for c in self.fake.comments
            if c["body"].startswith(DELIVERY + "\n")
        )
        original_marker_body = marker_comment["body"]
        record = __import__("json").loads(marker_comment["body"].split("\n", 1)[1])
        record["connection_id"] = "PALANG-CONNECTION-WRONG"
        marker_comment["body"] = DELIVERY + "\n" + __import__("json").dumps(record, ensure_ascii=False)
        with self.assertRaisesRegex(PLIntakeLedgerError, "contract/version/root/queue/connection anchor mismatch"):
            self.ledger.read_delivery("DELIVERY-CONTRACT-LOCK")
        # Restore the fixture after the negative assertion so later transitions
        # can run against an intact synthetic ledger.
        marker_comment["body"] = original_marker_body
        self.assertEqual(self.ledger.read_delivery("DELIVERY-CONTRACT-LOCK")[-1]["status"], "SEALED")

        # A separate delivery proves legal transition order is checked independently.
        self.add_pair("INT-002", 2, "INT-001", "ورودی دوم", "خروجی دوم")
        pair2 = self.ledger.read_pair("INT-002")
        common2 = dict(
            delivery_id="DELIVERY-TRANSITION-LOCK",
            goal_id="GOAL-001",
            interaction_id="INT-002",
            payload_sha256=pair2["OUT"]["text_sha256"],
        )
        self.ledger.append_delivery_event(**common2, event="PREPARE", event_id="ORDER-PREP")
        order_comment = [
            c for c in self.fake.comments
            if c["body"].startswith(DELIVERY + "\n")
            and __import__("json").loads(c["body"].split("\n", 1)[1]).get("delivery_id") == "DELIVERY-TRANSITION-LOCK"
        ][0]
        order_record = __import__("json").loads(order_comment["body"].split("\n", 1)[1])
        order_record["status"] = "SENT"
        order_comment["body"] = DELIVERY + "\n" + __import__("json").dumps(order_record, ensure_ascii=False)
        with self.assertRaisesRegex(PLIntakeLedgerError, "state-machine transition mismatch"):
            self.ledger.read_delivery("DELIVERY-TRANSITION-LOCK")

    def test_delivery_lifecycle_is_append_only_and_exact_out_bound(self):
        self.add_pair()
        pair = self.ledger.read_pair("INT-001")
        common = dict(delivery_id="DELIVERY-001", goal_id="GOAL-001",
                      interaction_id="INT-001",
                      payload_sha256=pair["OUT"]["text_sha256"])
        statuses = []
        for event, event_id in [
            ("PREPARE", "DEL-001-PREP"),
            ("SEAL", "DEL-001-SEAL"),
            ("SEND", "DEL-001-SEND"),
        ]:
            result = self.ledger.append_delivery_event(
                **common, event=event, event_id=event_id)
            statuses.append(result["status"])
        self.ledger.append_input(
            goal_id="GOAL-001", interaction_id="INT-002", turn_index=2,
            input_text="دیدم و دریافت را تأیید می‌کنم",
            previous_interaction_id="INT-001")
        result = self.ledger.append_delivery_event(
            **common, event="ACK", event_id="DEL-001-ACK",
            acknowledgement_event_id="INT-002:IN")
        statuses.append(result["status"])
        self.assertEqual(statuses, ["PREPARED", "SEALED", "SENT", "ACKED"])
        history = self.ledger.read_delivery("DELIVERY-001")
        self.assertEqual(len(history), 4)
        self.assertTrue(history[-1]["user_visible_delivery_proven"])

    def test_sent_and_ci_success_do_not_imply_user_visible_ack(self):
        self.add_pair()
        pair = self.ledger.read_pair("INT-001")
        common = dict(delivery_id="DELIVERY-002", goal_id="GOAL-001",
                      interaction_id="INT-001", payload_sha256=pair["OUT"]["text_sha256"])
        self.ledger.append_delivery_event(**common, event="PREPARE", event_id="D2-P")
        self.ledger.append_delivery_event(**common, event="SEAL", event_id="D2-S")
        sent = self.ledger.append_delivery_event(**common, event="SEND", event_id="D2-SENT")
        self.assertEqual(sent["status"], "SENT")
        self.assertFalse(self.ledger.read_delivery("DELIVERY-002")[-1]["user_visible_delivery_proven"])

    def test_timeout_unknown_and_retry_preserve_same_delivery_payload(self):
        self.add_pair()
        pair = self.ledger.read_pair("INT-001")
        common = dict(delivery_id="DELIVERY-003", goal_id="GOAL-001",
                      interaction_id="INT-001", payload_sha256=pair["OUT"]["text_sha256"])
        for event, event_id in [("PREPARE", "D3-P"), ("SEAL", "D3-SEAL"), ("SEND", "D3-SENT")]:
            self.ledger.append_delivery_event(**common, event=event, event_id=event_id)
        self.ledger.append_input(
            goal_id="GOAL-001", interaction_id="INT-002", turn_index=2,
            input_text="خروجی قبلی به دستم نرسید",
            previous_interaction_id="INT-001")
        result = self.ledger.append_delivery_event(
            **common, event="TIMEOUT", event_id="D3-TIMEOUT",
            reported_missing_by_event_id="INT-002:IN")
        self.assertEqual(result["status"], "DELIVERY_UNKNOWN")
        self.assertEqual(
            self.ledger.read_delivery("DELIVERY-003")[-1]["reported_missing_by_event_id"],
            "INT-002:IN")
        result = self.ledger.append_delivery_event(**common, event="RETRY", event_id="D3-RETRY")
        self.assertEqual(result["status"], "SENT")
        self.assertEqual(self.ledger.read_delivery("DELIVERY-003")[-1]["payload_sha256"],
                         pair["OUT"]["text_sha256"])

    def test_delivery_payload_mutation_is_rejected(self):
        self.add_pair()
        pair = self.ledger.read_pair("INT-001")
        common = dict(delivery_id="DELIVERY-004", goal_id="GOAL-001",
                      interaction_id="INT-001", payload_sha256=pair["OUT"]["text_sha256"])
        self.ledger.append_delivery_event(**common, event="PREPARE", event_id="D4-P")
        with self.assertRaisesRegex(PLIntakeLedgerError, "differs from exact OUT"):
            self.ledger.append_delivery_event(
                **{**common, "payload_sha256": "b" * 64}, event="SEAL", event_id="D4-SEAL")

    def test_delivery_ack_before_send_and_retry_after_ack_are_rejected(self):
        self.add_pair()
        pair = self.ledger.read_pair("INT-001")
        common = dict(delivery_id="DELIVERY-005", goal_id="GOAL-001",
                      interaction_id="INT-001", payload_sha256=pair["OUT"]["text_sha256"])
        with self.assertRaisesRegex(PLIntakeLedgerError, "invalid delivery transition"):
            self.ledger.append_delivery_event(**common, event="ACK", event_id="D5-ACK")
        for event, event_id in [("PREPARE", "D5-P"), ("SEAL", "D5-SEAL"),
                                ("SEND", "D5-SEND")]:
            self.ledger.append_delivery_event(**common, event=event, event_id=event_id)
        self.ledger.append_input(
            goal_id="GOAL-001", interaction_id="INT-002", turn_index=2,
            input_text="دریافت کردم", previous_interaction_id="INT-001")
        self.ledger.append_delivery_event(
            **common, event="ACK", event_id="D5-ACK2",
            acknowledgement_event_id="INT-002:IN")
        with self.assertRaisesRegex(PLIntakeLedgerError, "invalid delivery transition"):
            self.ledger.append_delivery_event(**common, event="RETRY", event_id="D5-RETRY")
        duplicate = self.ledger.append_delivery_event(
            **common, event="ACK", event_id="D5-ACK3",
            acknowledgement_event_id="INT-002:IN")
        self.assertTrue(duplicate["idempotent"])

    def test_goal_can_close_again_after_reopening(self):
        self.ledger.set_goal_state(
            state_event_id="STATE-CLOSE-1", goal_id="GOAL-001", state="CLOSED_REOPENABLE",
            decided_by="PALANG_YAAR", reason="First verified stopping point.")
        self.ledger.set_goal_state(
            state_event_id="STATE-REOPEN-1", goal_id="GOAL-001", state="REOPENED",
            decided_by="PALANG_YAAR", reason="New evidence arrived.")
        self.ledger.set_goal_state(
            state_event_id="STATE-CLOSE-2", goal_id="GOAL-001", state="CLOSED_REOPENABLE",
            decided_by="PALANG_YAAR", reason="Rechecked point and closed again.")
        states = [r for r, _ in self.base._records(GOAL_STATE)]
        self.assertEqual([x["state"] for x in states],
                         ["CLOSED_REOPENABLE", "REOPENED", "CLOSED_REOPENABLE"])

    def test_out_revisions_append_final_without_rewriting_intermediate(self):
        self.add_pair()
        original = self.ledger.read_pair("INT-001")["OUT"]
        intermediate_text = original["text"]
        final_text = "نسخهٔ نهایی پس از تکمیل چکش و read-back"
        ref = self.ledger.append_out_revision(
            revision_id="INT-001-OUT-FINAL-V2",
            interaction_id="INT-001",
            output_text=final_text,
            reason="Final output follows later exact-head CI and root/master pointer read-back.")
        current = self.ledger.read_pair("INT-001")["OUT"]
        self.assertTrue(ref)
        self.assertEqual(current["event_id"], "INT-001:OUT:INT-001-OUT-FINAL-V2")
        self.assertEqual(current["text"], final_text)
        self.assertEqual(current["text_sha256"], __import__("hashlib").sha256(final_text.encode("utf-8")).hexdigest())
        old = next(r for r, _ in self.base._records(INTERACTION) if r["event_id"] == "INT-001:OUT")
        self.assertEqual(old["text"], intermediate_text)
        self.assertEqual(old["text_sha256"], original["text_sha256"])
        self.assertEqual(self.ledger.append_out_revision(
            revision_id="INT-001-OUT-FINAL-V2", interaction_id="INT-001",
            output_text=final_text,
            reason="Final output follows later exact-head CI and root/master pointer read-back."),
            "IDEMPOTENT")

    def test_out_revision_cannot_rewrite_an_existing_revision_identity(self):
        self.add_pair()
        self.ledger.append_out_revision(
            revision_id="INT-001-OUT-FINAL-V2", interaction_id="INT-001",
            output_text="first final", reason="first version")
        with self.assertRaisesRegex(PLIntakeLedgerError, "identity conflict"):
            self.ledger.append_out_revision(
                revision_id="INT-001-OUT-FINAL-V2", interaction_id="INT-001",
                output_text="rewritten final", reason="changed")

    def test_user_input_is_durable_before_assistant_output_exists(self):
        ref = self.ledger.append_input(
            goal_id="GOAL-001", interaction_id="INT-001", turn_index=1,
            input_text="درخواست کامل\nبدون پاسخ هنوز")
        in_record = self.base._records(INTERACTION)[0][0]
        self.assertTrue(ref)
        self.assertEqual(in_record["text"], "درخواست کامل\nبدون پاسخ هنوز")
        with self.assertRaises(PLIntakeLedgerError):
            self.ledger.read_pair("INT-001")
        self.ledger.append_output(
            goal_id="GOAL-001", interaction_id="INT-001",
            output_text="پاسخ بعدی")
        pair = self.ledger.read_pair("INT-001")
        self.assertEqual(pair["OUT"]["text"], "پاسخ بعدی")

    def test_ack_requires_a_later_exact_user_input_event(self):
        self.add_pair()
        pair = self.ledger.read_pair("INT-001")
        common = dict(delivery_id="DELIVERY-ACK", goal_id="GOAL-001",
                      interaction_id="INT-001", payload_sha256=pair["OUT"]["text_sha256"])
        for event, event_id in [("PREPARE", "ACK-P"), ("SEAL", "ACK-S"), ("SEND", "ACK-SEND")]:
            self.ledger.append_delivery_event(**common, event=event, event_id=event_id)
        with self.assertRaisesRegex(PLIntakeLedgerError, "explicit user-IN"):
            self.ledger.append_delivery_event(**common, event="ACK", event_id="ACK-NO-EVIDENCE")
        self.ledger.append_input(
            goal_id="GOAL-001", interaction_id="INT-002", turn_index=2,
            input_text="تأیید می‌کنم", previous_interaction_id="INT-001")
        result = self.ledger.append_delivery_event(
            **common, event="ACK", event_id="ACK-YES",
            acknowledgement_event_id="INT-002:IN")
        self.assertEqual(result["status"], "ACKED")
        self.assertEqual(self.ledger.read_delivery("DELIVERY-ACK")[-1]["acknowledgement_event_id"],
                         "INT-002:IN")

    def test_out_revision_is_append_only_and_delivery_binds_exact_revision(self):
        self.add_pair()
        base = self.ledger.read_latest_output("INT-001")
        revision_ref = self.ledger.append_output_revision(
            revision_id="INT-001-OUT-V2",
            goal_id="GOAL-001", interaction_id="INT-001",
            text="پاسخ نهایی اصلاح‌شده", reason="Final answer after additional verification.")
        revised = self.ledger.read_latest_output("INT-001")
        self.assertTrue(revision_ref)
        self.assertEqual(revised["event_id"], "INT-001:OUT:INT-001-OUT-V2")
        self.assertEqual(revised["previous_out_event_id"], base["event_id"])
        self.assertEqual(revised["previous_text_sha256"], base["text_sha256"])
        common = dict(delivery_id="DELIVERY-REV-001", goal_id="GOAL-001",
                      interaction_id="INT-001", out_event_id=revised["event_id"],
                      payload_sha256=revised["text_sha256"])
        for event, event_id in [("PREPARE", "REV-P"), ("SEAL", "REV-S"), ("SEND", "REV-SEND")]:
            self.ledger.append_delivery_event(**common, event=event, event_id=event_id)
        self.ledger.append_input(
            goal_id="GOAL-001", interaction_id="INT-002", turn_index=2,
            input_text="پاسخ اصلاح‌شده را تأیید می‌کنم",
            previous_interaction_id="INT-001")
        ack = self.ledger.append_delivery_event(
            **common, event="ACK", event_id="REV-ACK",
            acknowledgement_event_id="INT-002:IN")
        self.assertEqual(ack["status"], "ACKED")
        self.assertEqual(self.ledger.read_delivery("DELIVERY-REV-001")[-1]["out_event_id"],
                         revised["event_id"])

    def test_assessment_can_target_exact_out_revision(self):
        self.add_pair()
        self.ledger.append_output_revision(
            revision_id="INT-001-OUT-V2",
            goal_id="GOAL-001", interaction_id="INT-001",
            text="پاسخ اصلاح‌شده", reason="Revision test.")
        self.ledger.append_assessment(
            assessment_id="ASSESS-REV-001", goal_id="GOAL-001", interaction_id="INT-001",
            criterion_results=[
                {"criterion_id": "C1", "status": "MET"},
                {"criterion_id": "C2", "status": "UNKNOWN"},
                {"criterion_id": "C3", "status": "MISSING"},
            ],
            assessed_out_event_id="INT-001:OUT:INT-001-OUT-V2")
        row = self.base._records(ASSESSMENT)[-1][0]
        self.assertEqual(row["assessed_out_event_id"], "INT-001:OUT:INT-001-OUT-V2")

    def test_delivery_ack_reads_historical_out_revision_after_newer_revision_exists(self):
        self.add_pair()
        v2_ref = self.ledger.append_output_revision(
            revision_id="INT-001-OUT-V2",
            goal_id="GOAL-001", interaction_id="INT-001",
            text="پاسخ V2 که کاربر دریافت کرده", reason="Version V2.")
        v2 = self.ledger.read_latest_output("INT-001")
        common = dict(delivery_id="DELIVERY-HISTORIC-V2", goal_id="GOAL-001",
                      interaction_id="INT-001", out_event_id=v2["event_id"],
                      payload_sha256=v2["text_sha256"])
        for event, event_id in [("PREPARE", "HV2-P"), ("SEAL", "HV2-S"), ("SEND", "HV2-SEND")]:
            self.ledger.append_delivery_event(**common, event=event, event_id=event_id)
        self.ledger.append_output_revision(
            revision_id="INT-001-OUT-V3",
            goal_id="GOAL-001", interaction_id="INT-001",
            text="پاسخ بعدی V3", reason="Subsequent revision after V2 delivery.")
        self.ledger.append_input(
            goal_id="GOAL-001", interaction_id="INT-002", turn_index=2,
            input_text="V2 را دریافت کردم", previous_interaction_id="INT-001")
        self.ledger.append_delivery_event(
            **common, event="ACK", event_id="HV2-ACK",
            acknowledgement_event_id="INT-002:IN")
        history = self.ledger.read_delivery("DELIVERY-HISTORIC-V2")
        self.assertEqual(history[-1]["out_event_id"], v2["event_id"])
        self.assertEqual(history[-1]["payload_sha256"], v2["text_sha256"])
        self.assertTrue(v2_ref)

    def test_delivery_id_cannot_be_reused_for_another_interaction_or_out(self):
        self.add_pair()
        first_out = self.ledger.read_pair("INT-001")["OUT"]
        first = dict(
            delivery_id="DELIVERY-CROSS-INTERACTION",
            goal_id="GOAL-001", interaction_id="INT-001",
            payload_sha256=first_out["text_sha256"])
        self.ledger.append_delivery_event(**first, event="PREPARE", event_id="CROSS-PREP")
        self.add_pair("INT-002", 2, "INT-001", "ورودی دوم", "خروجی دوم")
        second_out = self.ledger.read_pair("INT-002")["OUT"]
        with self.assertRaisesRegex(PLIntakeLedgerError, "identity/payload conflict"):
            self.ledger.append_delivery_event(
                delivery_id=first["delivery_id"], goal_id="GOAL-001",
                interaction_id="INT-002", payload_sha256=second_out["text_sha256"],
                event="PREPARE", event_id="CROSS-PREP-SECOND")

    def test_same_private_ledger_destination_is_enforced(self):
        with self.assertRaisesRegex(PLIntakeLedgerError, "fixed to the private RAHM"):
            GoalInteractionLedger(PLGitHubIntakeLedger(
                token="test-token", repository="owner/public-copy3", requester=self.fake))


if __name__ == "__main__":
    unittest.main()
