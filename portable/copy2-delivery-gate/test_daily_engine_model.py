import unittest

from daily_engine_model import (
    AppendOnlyLedger, DeliveryMachine, ModelError, c_gate,
    build_compensation_dispatch_plan, qualifies_execution,
    reconcile_compensation, simulate_daily_cycle,
)


class DailyEngineModelTests(unittest.TestCase):
    def good_b(self):
        return {
            "source_sha": "a" * 40,
            "tested_sha": "a" * 40,
            "ci_conclusion": "success",
            "normal_test_count": 12,
            "clean_test_count": 12,
            "executed_result_id": "SYNTH-RESULT-001",
            "private_receipt_readback": True,
            "completed_at_utc": "2026-12-13T10:00:00Z",
        }

    def test_scheduler_only_does_not_qualify_execution(self):
        self.assertFalse(qualifies_execution({"scheduler_status": "completed"}))

    def test_exact_sha_and_both_test_suites_required(self):
        b = self.good_b()
        self.assertTrue(qualifies_execution(b))
        b["tested_sha"] = "b" * 40
        self.assertFalse(qualifies_execution(b))
        b = self.good_b()
        b["clean_test_count"] = 0
        self.assertFalse(qualifies_execution(b))

    def test_private_receipt_readback_required(self):
        b = self.good_b()
        b["private_receipt_readback"] = False
        self.assertFalse(qualifies_execution(b))

    def test_c_holds_without_b_evidence(self):
        self.assertEqual(c_gate(None, "2026-12-13T12:00:00Z")["decision"], "HOLD")

    def test_c_holds_before_sixty_minutes(self):
        result = c_gate(self.good_b(), "2026-12-13T10:59:59Z")
        self.assertEqual(result["decision"], "HOLD")
        self.assertFalse(result["quota_allowed"])

    def test_c_releases_after_sixty_minutes(self):
        result = c_gate(self.good_b(), "2026-12-13T11:00:00Z")
        self.assertEqual(result["decision"], "RELEASE")
        self.assertTrue(result["quota_allowed"])

    def test_existing_open_compensation_is_carried_without_duplication(self):
        old = {"compensation_id": "SYNTH-COMP-A", "task_id": "SYNTH-TASK",
               "status": "OPEN", "quota_count": 0, "quota_state": "UNUSED"}
        self.assertEqual(reconcile_compensation(
            old, task_id="SYNTH-TASK", slot_id="A", failed_or_unverified=True), old)

    def test_unassigned_scheduler_slot_does_not_create_compensation(self):
        self.assertIsNone(reconcile_compensation(
            None, task_id=None, slot_id="A", failed_or_unverified=True))

    def test_assigned_failed_slot_gets_one_zero_quota_compensation(self):
        comp = reconcile_compensation(
            None, task_id="SYNTH-TASK", slot_id="B", failed_or_unverified=True)
        self.assertEqual(comp["status"], "OPEN")
        self.assertEqual(comp["quota_count"], 0)

    def test_conflicting_existing_compensation_fails_closed(self):
        old = {"compensation_id": "SYNTH-COMP-A", "task_id": "OTHER",
               "status": "OPEN", "quota_count": 0}
        with self.assertRaises(ModelError):
            reconcile_compensation(old, task_id="SYNTH-TASK", slot_id="A",
                                   failed_or_unverified=True)

    def test_append_only_event_replay_is_idempotent(self):
        ledger = AppendOnlyLedger()
        first = ledger.append("SYNTH-EVENT-1", {"type": "IN", "text_sha": "a"})
        second = ledger.append("SYNTH-EVENT-1", {"type": "IN", "text_sha": "a"})
        self.assertEqual(first, second)
        self.assertEqual(ledger.readback("SYNTH-EVENT-1")["type"], "IN")

    def test_append_only_event_conflict_is_rejected(self):
        ledger = AppendOnlyLedger()
        ledger.append("SYNTH-EVENT-1", {"type": "IN", "text_sha": "a"})
        with self.assertRaises(ModelError):
            ledger.append("SYNTH-EVENT-1", {"type": "OUT", "text_sha": "b"})

    def test_delivery_needs_seal_and_verified_transport_receipt(self):
        machine = DeliveryMachine("c" * 64)
        with self.assertRaises(ModelError):
            machine.send({"adapter_id": "fake", "receipt_id": "r", "payload_sha256": "c" * 64})
        machine.prepare()
        machine.seal("c" * 64)
        with self.assertRaises(ModelError):
            machine.send({"adapter_id": "fake", "receipt_id": "r", "payload_sha256": "d" * 64})
        machine.send({"adapter_id": "test-adapter", "receipt_id": "SYNTH-TRANSPORT-1",
                      "payload_sha256": "c" * 64})
        self.assertEqual(machine.status, "SENT")

    def test_receiver_ack_is_separate_from_send(self):
        machine = DeliveryMachine("c" * 64)
        machine.prepare()
        machine.seal("c" * 64)
        machine.send({"adapter_id": "test-adapter", "receipt_id": "SYNTH-TRANSPORT-1",
                      "payload_sha256": "c" * 64})
        with self.assertRaises(ModelError):
            DeliveryMachine("c" * 64).acknowledge("SYNTH-ACK")
        machine.acknowledge("SYNTH-ACK")
        self.assertEqual(machine.status, "ACKED")

    def test_cycle_is_synthetic_and_does_not_consume_quota(self):
        result = simulate_daily_cycle(task_id="SYNTH-TASK")
        self.assertEqual(result["mode"], "SYNTHETIC_ONLY")
        self.assertFalse(result["task_created"])
        self.assertEqual(result["quota_count"], 0)
        self.assertEqual([x["role"] for x in result["phases"]], ["A", "B", "C"])



    def test_tehran_daily_schedule_comes_from_shared_config(self):
        result = simulate_daily_cycle(task_id="SYNTH-TASK-001")
        self.assertEqual(
            [(p["role"], p["scheduled_time"], p["timezone"]) for p in result["phases"]],
            [
                ("A", "00:01", "Asia/Tehran"),
                ("B", "06:00", "Asia/Tehran"),
                ("C", "22:59", "Asia/Tehran"),
            ],
        )
        self.assertEqual(result["schedule_revision"], "PALANG-DAILY-SCHEDULE-20261230-FOURREPO-ALIGNMENT-001")

    def test_schedule_change_uses_only_the_supplied_config(self):
        changed = {
            "schema_version": 1,
            "schedule_revision": "PALANG-DAILY-SCHEDULE-TEST-002",
            "timezone": "Asia/Tehran",
            "phases": [
                {"role": "A", "time": "01:10", "phase": "RECONCILE_AND_PREPARE"},
                {"role": "B", "time": "07:20", "phase": "IMPLEMENT_AND_VALIDATE"},
                {"role": "C", "time": "23:15", "phase": "INDEPENDENT_READBACK_AND_GATE"},
            ],
        }
        result = simulate_daily_cycle(task_id="SYNTH-TASK-002", schedule_config=changed)
        self.assertEqual([p["scheduled_time"] for p in result["phases"]],
                         ["01:10", "07:20", "23:15"])
        self.assertEqual(result["schedule_revision"], "PALANG-DAILY-SCHEDULE-TEST-002")

    def test_schedule_rejects_duplicate_or_out_of_order_times(self):
        changed = {
            "schema_version": 1,
            "schedule_revision": "BAD-SCHEDULE",
            "timezone": "Asia/Tehran",
            "phases": [
                {"role": "A", "time": "06:00", "phase": "A"},
                {"role": "B", "time": "06:00", "phase": "B"},
                {"role": "C", "time": "22:59", "phase": "C"},
            ],
        }
        with self.assertRaises(ModelError):
            simulate_daily_cycle(task_id="SYNTH-TASK-003", schedule_config=changed)

    def test_source_role_A_compensation_is_claimed_by_A_only(self):
        compensation = {
            "compensation_id": "SYNTH-COMP-A-001",
            "role": "A",
            "task_id": "SYNTH-TASK-001",
            "status": "OPEN",
            "quota_count": 0,
            "quota_state": "UNUSED",
        }
        result = simulate_daily_cycle(
            task_id="SYNTH-TASK-001",
            existing_compensation=compensation,
        )
        self.assertEqual(
            [p["compensation_claim_id"] for p in result["phases"]],
            ["SYNTH-COMP-A-001", None, None],
        )
        self.assertEqual(
            [p["compensation_claim_state"] for p in result["phases"]],
            ["OPEN", "NOT_APPLICABLE", "NOT_APPLICABLE"],
        )
        self.assertEqual(result["quota_count"], 0)

    def test_unverified_historical_C_compensation_is_quarantined(self):
        plan = build_compensation_dispatch_plan(
            [{
                "compensation_id": "SYNTH-COMP-C-001",
                "role": "C",
                "task_id": "SYNTH-HISTORICAL-TASK-C",
                "sole_queue": "NEXT-051",
                "status": "OPEN_UNVERIFIED",
                "quota_count": 0,
            }],
            ["SYNTH-HISTORICAL-TASK-C"],
            "C",
            "NEXT-051",
        )
        self.assertIsNone(plan["selected"])
        self.assertEqual(
            plan["rows"][0]["dispatch_state"],
            "STATUS_NOT_OPEN_OR_UNVERIFIED",
        )
        self.assertEqual(plan["quota_count"], 0)

if __name__ == "__main__":
    unittest.main()


class CompensationDispatchPlanModelTests(unittest.TestCase):
    def test_only_linked_open_compensation_in_next051_is_selected(self):
        plan = build_compensation_dispatch_plan([
            {"compensation_id": "SYNTH-COMP-A-001", "role": "A",
             "task_id": "SYNTH-TASK-001",
             "sole_queue": "NEXT-051", "status": "OPEN", "quota_count": 0},
            {"compensation_id": "SYNTH-COMP-C-001",
             "status": "OPEN", "quota_count": 0},
            {"compensation_id": "SYNTH-COMP-B-001",
             "status": "USED", "quota_count": 0},
            {"compensation_id": "SYNTH-COMP-MISSED-001",
             "task_id": "INTAKE-SYNTH-COMP-MISSED-001",
             "mission_queue": "PALANG-SHARED-MISSION", "status": "OPEN", "quota_count": 0},
        ], ["SYNTH-TASK-001"], "A", "NEXT-051")
        self.assertEqual(plan["selected"]["compensation_id"], "SYNTH-COMP-A-001")
        states = {row["compensation_id"]: row["dispatch_state"] for row in plan["rows"]}
        self.assertEqual(states["SYNTH-COMP-C-001"], "OPEN_UNLINKED_NO_TASK_ID")
        self.assertEqual(states["SYNTH-COMP-B-001"], "HISTORICAL_NOT_DISPATCHABLE")
        self.assertEqual(states["SYNTH-COMP-MISSED-001"], "OPEN_TASK_NOT_IN_EXISTING_QUEUE")
        self.assertEqual(plan["new_tasks_created"], 0)
        self.assertEqual(plan["new_compensations_created"], 0)

    def test_open_compensation_without_task_is_not_dispatched(self):
        plan = build_compensation_dispatch_plan([
            {"compensation_id": "SYNTH-COMP-C-001", "status": "OPEN", "quota_count": 0}
        ], ["SYNTH-TASK-001"], "A", "NEXT-051")
        self.assertIsNone(plan["selected"])
        self.assertEqual(plan["rows"][0]["dispatch_state"], "OPEN_UNLINKED_NO_TASK_ID")

    def test_duplicate_compensation_id_fails_closed(self):
        row = {"compensation_id": "COMP-A", "role": "A", "task_id": "TASK-A",
               "sole_queue": "NEXT-051", "status": "OPEN", "quota_count": 0}
        with self.assertRaises(ModelError):
            build_compensation_dispatch_plan([row, row], ["TASK-A"], "A", "NEXT-051")

    def test_wrong_queue_never_dispatches(self):
        plan = build_compensation_dispatch_plan([
            {"compensation_id": "COMP-A", "role": "A", "task_id": "TASK-A",
             "mission_queue": "OTHER-QUEUE", "status": "OPEN", "quota_count": 0}
        ], ["TASK-A"], "A", "NEXT-051")
        self.assertIsNone(plan["selected"])
        self.assertEqual(plan["rows"][0]["dispatch_state"], "OPEN_QUEUE_NOT_VERIFIED")


class CompensationRoleBindingTests(unittest.TestCase):
    def test_a_compensation_cannot_be_claimed_by_b_or_c(self):
        row = {"compensation_id": "SYNTH-COMP-A-001",
               "role": "A", "task_id": "SYNTH-TASK-001",
               "sole_queue": "NEXT-051", "status": "OPEN", "quota_count": 0}
        for phase in ("B", "C"):
            plan = build_compensation_dispatch_plan(
                [row], ["SYNTH-TASK-001"],
                phase, "NEXT-051")
            self.assertIsNone(plan["selected"])
            self.assertEqual(plan["rows"][0]["dispatch_state"], "OPEN_WRONG_SOURCE_ROLE")

    def test_phase_role_is_mandatory(self):
        with self.assertRaises(ModelError):
            build_compensation_dispatch_plan([], [], None, "NEXT-051")

    def test_daily_cycle_claims_compensation_only_in_source_phase(self):
        comp = {"compensation_id": "SYNTH-COMP-A-001",
                "role": "A", "task_id": "SYNTH-TASK", "status": "OPEN",
                "quota_count": 0}
        result = simulate_daily_cycle(task_id="SYNTH-TASK", existing_compensation=comp)
        self.assertEqual([x["compensation_claim_id"] for x in result["phases"]],
                         ["SYNTH-COMP-A-001", None, None])
        self.assertEqual([x["compensation_claim_state"] for x in result["phases"]],
                         ["OPEN", "NOT_APPLICABLE", "NOT_APPLICABLE"])

    def test_daily_cycle_does_not_mint_compensation_when_none_is_linked(self):
        result = simulate_daily_cycle(task_id="SYNTH-TASK")
        self.assertIsNone(result["compensation"])
        self.assertEqual([x["compensation_claim_id"] for x in result["phases"]],
                         [None, None, None])
