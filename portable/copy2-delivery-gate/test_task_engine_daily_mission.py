"""Synthetic A/B/C dispatch tests; no private IDs or repository data."""
import unittest

from daily_engine_model import (
    ModelError,
    build_compensation_dispatch_plan,
    simulate_daily_cycle,
)


TASK = "SYNTH-TASK-001"
COMP_A = {
    "compensation_id": "SYNTH-COMP-A-001",
    "role": "A",
    "task_id": TASK,
    "status": "OPEN",
    "quota_count": 0,
    "quota_state": "UNUSED",
}


class SyntheticDailyMissionParityTests(unittest.TestCase):
    def test_one_existing_task_three_phase_schedule(self):
        mission = simulate_daily_cycle(
            task_id=TASK,
            existing_compensation=dict(COMP_A),
        )
        self.assertEqual(
            [x["scheduled_time"] for x in mission["phases"]],
            ["08:00", "12:00", "22:59"],
        )
        self.assertEqual(
            [x["role"] for x in mission["phases"]],
            ["A", "B", "C"],
        )
        self.assertEqual(
            {x["task_id"] for x in mission["phases"]},
            {TASK},
        )
        self.assertFalse(mission["task_created"])
        self.assertFalse(mission["queue_created"])
        self.assertEqual(mission["quota_count"], 0)

    def test_source_A_compensation_is_bound_to_A_only(self):
        mission = simulate_daily_cycle(
            task_id=TASK,
            existing_compensation=dict(COMP_A),
        )
        self.assertEqual(
            [x["compensation_claim_id"] for x in mission["phases"]],
            ["SYNTH-COMP-A-001", None, None],
        )
        self.assertEqual(
            [x["compensation_claim_state"] for x in mission["phases"]],
            ["OPEN", "NOT_APPLICABLE", "NOT_APPLICABLE"],
        )

    def test_B_or_C_cannot_dispatch_A_compensation(self):
        obligations = [{
            "compensation_id": "SYNTH-COMP-A-001",
            "source_task_id": TASK,
            "task_id": TASK,
            "role": "A",
            "sole_queue": "NEXT-051",
            "status": "OPEN",
            "quota_count": 0,
        }]
        for role in ("B", "C"):
            with self.subTest(role=role):
                plan = build_compensation_dispatch_plan(
                    obligations, [TASK], role, "NEXT-051"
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
                "compensation_id": "SYNTH-COMP-A-001",
                "source_task_id": TASK,
                "task_id": TASK,
                "role": "A",
                "sole_queue": "NEXT-051",
                "status": "OPEN",
                "quota_count": 0,
            }],
            [TASK],
            "A",
            "NEXT-051",
        )
        self.assertEqual(plan["selected"]["compensation_id"], "SYNTH-COMP-A-001")
        self.assertEqual(plan["selected"]["task_id"], TASK)
        self.assertFalse(plan["selected"]["task_created"])
        self.assertFalse(plan["selected"]["compensation_created"])
        self.assertEqual(plan["quota_count"], 0)

    def test_unassigned_scheduler_role_cannot_create_compensation(self):
        mission = simulate_daily_cycle(task_id=None)
        self.assertEqual(
            [x["task_id"] for x in mission["phases"]],
            [None, None, None],
        )
        self.assertIsNone(mission["compensation"])
        self.assertEqual(
            [x["compensation_claim_id"] for x in mission["phases"]],
            [None, None, None],
        )
        self.assertEqual(mission["quota_count"], 0)

    def test_unverified_historical_compensation_is_not_dispatchable(self):
        plan = build_compensation_dispatch_plan(
            [{
                "compensation_id": "SYNTH-COMP-HISTORICAL-C",
                "source_task_id": "SYNTH-OLD-TASK",
                "role": "C",
                "sole_queue": "NEXT-051",
                "status": "OPEN_UNVERIFIED",
                "quota_count": 0,
            }],
            ["SYNTH-OLD-TASK"],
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
                "compensation_id": "SYNTH-COMP-OTHER-QUEUE",
                "source_task_id": TASK,
                "task_id": TASK,
                "role": "A",
                "mission_queue": "OTHER-QUEUE",
                "status": "OPEN",
                "quota_count": 0,
            }],
            [TASK],
            "A",
            "NEXT-051",
        )
        self.assertIsNone(plan["selected"])
        self.assertEqual(
            plan["rows"][0]["dispatch_state"],
            "OPEN_QUEUE_NOT_VERIFIED",
        )

    def test_historical_used_and_duplicate_records_fail_closed(self):
        used = build_compensation_dispatch_plan(
            [{
                "compensation_id": "SYNTH-COMP-USED",
                "source_task_id": TASK,
                "task_id": TASK,
                "role": "A",
                "sole_queue": "NEXT-051",
                "status": "USED",
                "quota_count": 0,
            }],
            [TASK],
            "A",
            "NEXT-051",
        )
        self.assertIsNone(used["selected"])
        self.assertEqual(
            used["rows"][0]["dispatch_state"],
            "HISTORICAL_NOT_DISPATCHABLE",
        )
        row = {
            "compensation_id": "SYNTH-COMP-DUPLICATE",
            "source_task_id": TASK,
            "task_id": TASK,
            "role": "A",
            "sole_queue": "NEXT-051",
            "status": "OPEN",
            "quota_count": 0,
        }
        with self.assertRaises(ModelError):
            build_compensation_dispatch_plan(
                [row, dict(row)], [TASK], "A", "NEXT-051"
            )


if __name__ == "__main__":
    unittest.main()
