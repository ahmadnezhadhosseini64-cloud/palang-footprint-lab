"""Synthetic tests against the sanitized current Copy2 task-engine snapshot."""
import unittest

from task_engine import (
    TaskEngineError,
    CURRENT_DAILY_GOAL_ID,
    CURRENT_DAILY_TASK_ID,
    CURRENT_DAILY_COMPENSATION_ID,
    CURRENT_DAILY_PARENT_RECEIPT_ID,
    CONNECTION_ID,
    build_daily_mission_schedule,
    validate_daily_mission_schedule,
    classify_slot,
    compensation_obligations,
    reconcile_compensation_obligations,
    build_compensation_dispatch_plan,
)


COMPENSATION = {
    "compensation_id": CURRENT_DAILY_COMPENSATION_ID,
    "role": "A",
    "source_activation_id": "SYNTH-ACTIVATION-A",
    "goal_id": CURRENT_DAILY_GOAL_ID,
    "task_id": CURRENT_DAILY_TASK_ID,
    "parent_receipt_id": CURRENT_DAILY_PARENT_RECEIPT_ID,
    "project_root": "POINT-0/GOLDEN",
    "current": "CURRENT-145",
    "sole_queue": "NEXT-051",
    "connection_id": CONNECTION_ID,
    "status": "OPEN",
    "quota_count": 0,
}


class SanitizedCopy2TaskEngineTests(unittest.TestCase):
    def test_one_existing_task_three_phase_schedule(self):
        mission = build_daily_mission_schedule("2026-12-13", COMPENSATION)
        self.assertEqual(
            [x["scheduled_time"] for x in mission["stages"]],
            ["08:00", "12:00", "22:59"],
        )
        self.assertEqual(
            {x["existing_task_id"] for x in mission["stages"]},
            {CURRENT_DAILY_TASK_ID},
        )
        self.assertEqual(
            [x["timezone"] for x in mission["stages"]],
            ["Asia/Tehran"] * 3,
        )
        self.assertFalse(mission["new_task_created"])
        self.assertFalse(mission["new_compensation_created"])
        self.assertEqual(mission["quota_count"], 0)

    def test_A_source_compensation_is_bound_to_A_only(self):
        mission = build_daily_mission_schedule("2026-12-13", COMPENSATION)
        self.assertEqual(
            [x["compensation_claim_id"] for x in mission["stages"]],
            [CURRENT_DAILY_COMPENSATION_ID, None, None],
        )
        self.assertEqual(
            [x["compensation_claim_state"] for x in mission["stages"]],
            ["OPEN", "NOT_APPLICABLE", "NOT_APPLICABLE"],
        )

    def test_B_or_C_cannot_claim_A_source_compensation(self):
        obligations = [{
            "compensation_id": CURRENT_DAILY_COMPENSATION_ID,
            "source_task_id": CURRENT_DAILY_TASK_ID,
            "task_id": CURRENT_DAILY_TASK_ID,
            "role": "A",
            "sole_queue": "NEXT-051",
            "status": "OPEN",
            "quota_count": 0,
        }]
        for role in ("B", "C"):
            with self.subTest(role=role):
                plan = build_compensation_dispatch_plan(
                    obligations, [CURRENT_DAILY_TASK_ID], role, "NEXT-051"
                )
                self.assertIsNone(plan["selected"])
                self.assertEqual(
                    plan["rows"][0]["dispatch_state"],
                    "OPEN_WRONG_SOURCE_ROLE",
                )
                self.assertEqual(plan["quota_count"], 0)

    def test_A_dispatch_requires_existing_task_role_and_sole_queue(self):
        plan = build_compensation_dispatch_plan(
            [{
                "compensation_id": CURRENT_DAILY_COMPENSATION_ID,
                "source_task_id": CURRENT_DAILY_TASK_ID,
                "task_id": CURRENT_DAILY_TASK_ID,
                "role": "A",
                "sole_queue": "NEXT-051",
                "status": "OPEN",
                "quota_count": 0,
            }],
            [CURRENT_DAILY_TASK_ID],
            "A",
            "NEXT-051",
        )
        self.assertEqual(
            plan["selected"]["compensation_id"],
            CURRENT_DAILY_COMPENSATION_ID,
        )
        self.assertEqual(plan["selected"]["task_id"], CURRENT_DAILY_TASK_ID)
        self.assertFalse(plan["selected"]["task_created"])
        self.assertFalse(plan["selected"]["compensation_created"])
        self.assertEqual(plan["quota_count"], 0)

    def test_unassigned_scheduler_trigger_creates_no_compensation(self):
        slot = {"slot_id": "B-UNASSIGNED", "role": "B", "status": "FAILED"}
        self.assertEqual(classify_slot(slot), "UNASSIGNED")
        self.assertEqual(compensation_obligations([slot]), [])

    def test_existing_open_task_compensation_suppresses_duplicate(self):
        existing = [{
            "compensation_id": CURRENT_DAILY_COMPENSATION_ID,
            "obligation_id": CURRENT_DAILY_COMPENSATION_ID,
            "source_task_id": CURRENT_DAILY_TASK_ID,
            "task_id": CURRENT_DAILY_TASK_ID,
            "role": "A",
            "status": "OPEN",
            "quota_count": 0,
        }]
        failed_b = [{
            "slot_id": "B-SYNTH-FAILED",
            "role": "B",
            "date": "2026-12-13",
            "status": "FAILED",
            "task_id": CURRENT_DAILY_TASK_ID,
        }]
        result = reconcile_compensation_obligations(failed_b, existing)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["compensation_id"], CURRENT_DAILY_COMPENSATION_ID)
        self.assertEqual(result[0]["status"], "OPEN")
        self.assertEqual(result[0]["quota_count"], 0)

    def test_unverified_historical_compensation_is_not_dispatchable(self):
        plan = build_compensation_dispatch_plan(
            [{
                "compensation_id": "SYNTH-HISTORICAL-COMP-C",
                "source_task_id": "SYNTH-HISTORICAL-TASK",
                "task_id": "SYNTH-HISTORICAL-TASK",
                "role": "C",
                "sole_queue": "NEXT-051",
                "status": "OPEN_UNVERIFIED",
                "quota_count": 0,
            }],
            ["SYNTH-HISTORICAL-TASK"],
            "C",
            "NEXT-051",
        )
        self.assertIsNone(plan["selected"])
        self.assertEqual(
            plan["rows"][0]["dispatch_state"],
            "STATUS_NOT_OPEN_OR_UNVERIFIED",
        )

    def test_wrong_queue_is_not_dispatchable(self):
        plan = build_compensation_dispatch_plan(
            [{
                "compensation_id": "SYNTH-OTHER-QUEUE",
                "source_task_id": CURRENT_DAILY_TASK_ID,
                "task_id": CURRENT_DAILY_TASK_ID,
                "role": "A",
                "mission_queue": "OTHER-QUEUE",
                "status": "OPEN",
                "quota_count": 0,
            }],
            [CURRENT_DAILY_TASK_ID],
            "A",
            "NEXT-051",
        )
        self.assertIsNone(plan["selected"])
        self.assertEqual(
            plan["rows"][0]["dispatch_state"],
            "OPEN_QUEUE_NOT_VERIFIED",
        )

    def test_schedule_rejects_compensation_claim_on_B(self):
        mission = build_daily_mission_schedule("2026-12-13", COMPENSATION)
        mission["stages"][1]["compensation_claim_id"] = CURRENT_DAILY_COMPENSATION_ID
        with self.assertRaises(TaskEngineError):
            validate_daily_mission_schedule(mission)

    def test_closed_compensation_fails_closed(self):
        with self.assertRaises(TaskEngineError):
            build_daily_mission_schedule(
                "2026-12-13", dict(COMPENSATION, status="CLOSED")
            )


if __name__ == "__main__":
    unittest.main()
