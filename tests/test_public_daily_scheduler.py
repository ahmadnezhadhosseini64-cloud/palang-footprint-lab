import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "task_engine_model"))

from daily_scheduler import (
    DailySchedulerError, build_slot_snapshot, classify_slot,
    compensation_obligations, reconcile_compensation_obligations,
    build_daily_mission_schedule, quota_used, validate_c_after_b_completion,
    validate_schedule, validate_scheduler_capacity, load_daily_mission_schedule_config,
)

SHA = "a" * 40


def schedule():
    return [
        {"slot_id": "A-001", "role": "A", "scheduled_local": "2026-12-11T10:00:00+03:30",
         "timezone": "Asia/Tehran", "scheduler_backed": True},
        {"slot_id": "B-001", "role": "B", "scheduled_local": "2026-12-11T12:00:00+03:30",
         "timezone": "Asia/Tehran", "scheduler_backed": True},
        {"slot_id": "C-001", "role": "C", "scheduled_local": "2026-12-11T22:59:00+03:30",
         "timezone": "Asia/Tehran", "scheduler_backed": True},
    ]


def b_receipt():
    return {
        "role": "B",
        "status": "DONE_WITH_EVIDENCE",
        "source_sha": SHA,
        "tested_sha": SHA,
        "completed_at_utc": "2026-12-11T08:00:00Z",
        "readback_verified": True,
        "tests": [{"status": "PASS", "tested_sha": SHA, "count": 14}],
        "clean_workspace": {"status": "PASS", "tested_sha": SHA, "count": 14},
    }


def completed_evidence():
    return {
        "source_sha": SHA,
        "tested_sha": SHA,
        "ci_conclusion": "success",
        "readback_verified": True,
        "tests": [{"status": "PASS", "tested_sha": SHA, "count": 14}],
        "clean_workspace": {"status": "PASS", "tested_sha": SHA, "count": 14},
    }


class DailySchedulerTests(unittest.TestCase):
    def test_schedule_accepts_configured_abc_without_assigning_tasks(self):
        rows = schedule()
        self.assertTrue(validate_schedule(rows))
        self.assertEqual(validate_scheduler_capacity(rows), 3)
        snapshots = build_slot_snapshot(rows)
        self.assertEqual([x["assignment_state"] for x in snapshots],
                         ["UNASSIGNED", "UNASSIGNED", "UNASSIGNED"])
        self.assertTrue(all(x["task_id"] is None for x in snapshots))
        self.assertTrue(all(x["mission_queue"] == "NEXT-051" for x in snapshots))

    def test_only_explicit_owner_assignment_creates_assigned_slot_projection(self):
        snapshots = build_slot_snapshot(schedule(), {"A": "TASK-A-001"})
        self.assertEqual(snapshots[0]["task_id"], "TASK-A-001")
        self.assertEqual(snapshots[0]["assignment_state"], "ASSIGNED")
        self.assertEqual(snapshots[1]["assignment_state"], "UNASSIGNED")
        self.assertEqual(snapshots[2]["assignment_state"], "UNASSIGNED")

    def test_unknown_role_assignment_is_rejected(self):
        with self.assertRaises(DailySchedulerError):
            build_slot_snapshot(schedule(), {"D": "TASK-D-001"})

    def test_duplicate_task_assignment_is_rejected(self):
        with self.assertRaises(DailySchedulerError):
            build_slot_snapshot(schedule(), {"A": "TASK-001", "B": "TASK-001"})

    def test_schedule_spacing_and_timezone_are_fail_closed(self):
        bad = schedule()
        bad[1]["scheduled_local"] = "2026-12-11T10:30:00+03:30"
        with self.assertRaisesRegex(DailySchedulerError, "spacing"):
            validate_schedule(bad)
        bad = schedule()
        bad[0]["timezone"] = "UTC"
        with self.assertRaisesRegex(DailySchedulerError, "Asia/Tehran"):
            validate_schedule(bad)

    def test_scheduler_capacity_and_role_uniqueness_are_enforced(self):
        rows = schedule()
        rows.append({"slot_id": "A-002", "role": "A", "scheduled_local": "2026-12-12T10:00:00+03:30",
                     "timezone": "Asia/Tehran", "scheduler_backed": True})
        with self.assertRaises(DailySchedulerError):
            validate_scheduler_capacity(rows)

    def test_scheduler_completion_without_evidence_does_not_consume_quota(self):
        slot = {"slot_id": "A-001", "role": "A", "task_id": "TASK-A-001", "status": "COMPLETED"}
        self.assertFalse(quota_used(slot))
        self.assertEqual(classify_slot(slot), "UNUSED_REPORT_OR_UNVERIFIED")

    def test_exact_source_ci_and_clean_readback_are_required_for_quota(self):
        slot = {"slot_id": "A-001", "role": "A", "task_id": "TASK-A-001",
                "status": "COMPLETED", "evidence": completed_evidence()}
        self.assertTrue(quota_used(slot))
        slot["evidence"]["tested_sha"] = "b" * 40
        self.assertFalse(quota_used(slot))

    def test_failed_assigned_slot_creates_one_open_zero_quota_compensation(self):
        rows = [
            {"slot_id": "A-001", "role": "A", "task_id": "TASK-A-001", "status": "FAILED"},
            {"slot_id": "B-001", "role": "B", "task_id": None, "status": "MISSED"},
        ]
        obligations = compensation_obligations(rows)
        self.assertEqual(len(obligations), 1)
        self.assertEqual(obligations[0]["obligation_id"], "COMP-A-001")
        self.assertEqual(obligations[0]["status"], "OPEN")
        self.assertEqual(obligations[0]["quota_count"], 0)
        self.assertEqual(obligations[0]["quota_state"], "UNUSED")

    def test_unassigned_b_or_c_does_not_create_compensation(self):
        rows = [{"slot_id": "C-001", "role": "C", "task_id": None, "status": "MISSED"}]
        self.assertEqual(compensation_obligations(rows), [])
        self.assertEqual(classify_slot(rows[0]), "UNASSIGNED")

    def test_duplicate_slot_ids_are_rejected(self):
        rows = [
            {"slot_id": "A-001", "task_id": "TASK-1", "status": "FAILED"},
            {"slot_id": "A-001", "task_id": "TASK-2", "status": "FAILED"},
        ]
        with self.assertRaises(DailySchedulerError):
            compensation_obligations(rows)

    def test_c_defers_without_a_verified_b_receipt(self):
        result = validate_c_after_b_completion(None, "2026-12-11T10:00:00Z")
        self.assertEqual(result["decision"], "DEFERRED")
        self.assertFalse(result["quota_allowed"])

    def test_c_defers_when_b_source_test_sha_or_readback_is_wrong(self):
        receipt = b_receipt()
        receipt["tested_sha"] = "b" * 40
        result = validate_c_after_b_completion(receipt, "2026-12-11T10:00:00Z")
        self.assertEqual(result["decision"], "DEFERRED")
        receipt = b_receipt()
        receipt["readback_verified"] = False
        self.assertEqual(validate_c_after_b_completion(receipt, "2026-12-11T10:00:00Z")["decision"], "DEFERRED")

    def test_c_requires_full_sixty_minutes_after_actual_b_completion(self):
        receipt = b_receipt()
        early = validate_c_after_b_completion(receipt, "2026-12-11T08:59:59Z")
        self.assertEqual(early["decision"], "DEFERRED")
        self.assertAlmostEqual(early["remaining_minutes"], 1 / 60)
        allowed = validate_c_after_b_completion(receipt, "2026-12-11T09:00:00Z")
        self.assertEqual(allowed["decision"], "ALLOW")
        self.assertTrue(allowed["quota_allowed"])
        self.assertEqual(allowed["elapsed_minutes"], 60)

    def test_c_cannot_run_on_nominal_slot_time_if_b_has_no_execution_receipt(self):
        result = validate_c_after_b_completion(None, "2026-12-11T19:29:00Z")
        self.assertEqual(result["decision"], "DEFERRED")

    def test_c_gap_cannot_be_weakened(self):
        with self.assertRaises(DailySchedulerError):
            validate_c_after_b_completion(b_receipt(), "2026-12-11T09:00:00Z", 30)



class DailyMissionProjectionTests(unittest.TestCase):
    def test_daily_phase_times_load_from_the_one_shared_config(self):
        from daily_scheduler import DAILY_MISSION_STAGES
        config = load_daily_mission_schedule_config()
        self.assertEqual([x[1] for x in DAILY_MISSION_STAGES], ["00:01", "06:00", "22:59"])
        self.assertEqual(config["schedule_revision"], "PALANG-DAILY-SCHEDULE-20261230-FOURREPO-ALIGNMENT-001")

    def test_canonical_temporal_root_binding_is_loaded_and_pinned(self):
        config = load_daily_mission_schedule_config()
        temporal_root = config["temporal_root"]
        self.assertEqual(
            temporal_root["root_id"],
            "PALANG-TEMPORAL-ROOT-POINT0-UTC-20261215-001",
        )
        self.assertEqual(temporal_root["current_version"], "1.0.8")
        self.assertEqual(temporal_root["repository_role"], "PUBLIC_SYNTHETIC_MIRROR")
        self.assertTrue(temporal_root["mother_current_pointer"].endswith(
            "PALANG-TEMPORAL-ROOT-CURRENT.md"
        ))
        self.assertTrue(temporal_root["mother_index_url"].endswith(
            "PALANG-TEMPORAL-ROOT-POINT0-UTC-20261215-001-v1.0.8.md"
        ))

    def test_temporal_root_binding_rejects_a_competing_root_id(self):
        config_path = ROOT / "config" / "palang_daily_schedule.json"
        config = json.loads(config_path.read_text(encoding="utf-8"))
        config["temporal_root"]["root_id"] = "PALANG-TEMPORAL-ROOT-SECOND"
        with self.assertRaisesRegex(DailySchedulerError, "canonical shared root"):
            load_daily_mission_schedule_config(config)

    def test_active_owner_schedule_matches_canonical_four_repo_windows(self):
        config = load_daily_mission_schedule_config()
        self.assertEqual(
            [(phase[0], phase[1]) for phase in config["phases"]],
            [("A", "00:01"), ("B", "06:00"), ("C", "22:59")],
        )
        raw = json.loads((ROOT / "config" / "palang_daily_schedule.json").read_text(encoding="utf-8"))
        self.assertEqual(raw["current_owner_schedule"]["B"]["time"], "06:00")
        self.assertEqual(raw["current_owner_schedule"]["C"]["state"], "ACTIVE")

    def test_schedule_override_changes_every_phase_without_stale_defaults(self):
        custom = {
            "schema_version": 1,
            "schedule_revision": "PALANG-DAILY-SCHEDULE-TEST-002",
            "timezone": "Asia/Tehran",
            "phases": [
                {"role": "A", "time": "01:10", "phase": "RECONCILE_AND_PREPARE"},
                {"role": "B", "time": "07:20", "phase": "IMPLEMENT_AND_VALIDATE"},
                {"role": "C", "time": "23:15", "phase": "INDEPENDENT_READBACK_AND_GATE"},
            ],
        }
        mission = build_daily_mission_schedule(
            "2026-12-13", "TASK-SYNTHETIC-002", "COMP-SYNTHETIC-002",
            schedule_config=custom,
        )
        self.assertEqual([x["scheduled_local"] for x in mission["stages"]], [
            "2026-12-13T01:10:00+03:30",
            "2026-12-13T07:20:00+03:30",
            "2026-12-13T23:15:00+03:30",
        ])
        self.assertEqual({x["schedule_revision"] for x in mission["stages"]},
                         {"PALANG-DAILY-SCHEDULE-TEST-002"})

    def test_compensation_claim_follows_its_source_role(self):
        mission = build_daily_mission_schedule(
            "2026-12-13", "TASK-SYNTHETIC-003", "COMP-SYNTHETIC-003",
            existing_compensation_role="B",
        )
        self.assertEqual([x["compensation_claim_id"] for x in mission["stages"]],
                         [None, "COMP-SYNTHETIC-003", None])

    def test_existing_open_compensation_is_carried_without_duplicate(self):
        existing = {
            "obligation_id": "COMP-SYNTHETIC-001",
            "source_task_id": "TASK-SYNTHETIC-001",
            "status": "OPEN",
            "quota_count": 0,
            "quota_state": "UNUSED",
        }
        missed = {
            "slot_id": "A-2026-12-12-1200",
            "role": "A",
            "task_id": "TASK-SYNTHETIC-001",
            "status": "MISSED",
        }
        result = reconcile_compensation_obligations([missed], [existing])
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["obligation_id"], "COMP-SYNTHETIC-001")
        self.assertEqual(result[0]["status"], "OPEN")
        self.assertEqual(result[0]["quota_count"], 0)

    def test_assigned_failure_projects_once_but_unassigned_slot_projects_nothing(self):
        rows = [
            {"slot_id": "A-2026-12-12-1200", "role": "A",
             "task_id": "TASK-SYNTHETIC-001", "status": "FAILED"},
            {"slot_id": "B-2026-12-12-1300", "role": "B",
             "task_id": None, "status": "MISSED"},
        ]
        projected = compensation_obligations(rows)
        self.assertEqual(len(projected), 1)
        self.assertEqual(projected[0]["source_task_id"], "TASK-SYNTHETIC-001")
        self.assertEqual(projected[0]["quota_count"], 0)
        self.assertEqual(classify_slot(rows[1]), "UNASSIGNED")

    def test_daily_mission_maps_three_phases_to_one_existing_task_and_compensation(self):
        mission = build_daily_mission_schedule(
            "2026-12-12", "TASK-SYNTHETIC-001", "COMP-SYNTHETIC-001"
        )
        self.assertEqual([x["role"] for x in mission["stages"]], ["A", "B", "C"])
        self.assertEqual([x["scheduled_local"] for x in mission["stages"]], [
            "2026-12-12T00:01:00+03:30",
            "2026-12-12T06:00:00+03:30",
            "2026-12-12T22:59:00+03:30",
        ])
        self.assertEqual({x["existing_task_id"] for x in mission["stages"]},
                         {"TASK-SYNTHETIC-001"})
        self.assertEqual({x["existing_compensation_id"] for x in mission["stages"]},
                         {"COMP-SYNTHETIC-001"})
        self.assertEqual([x["compensation_claim_id"] for x in mission["stages"]],
                         ["COMP-SYNTHETIC-001", None, None])
        self.assertEqual([x["compensation_claim_state"] for x in mission["stages"]],
                         ["OPEN", "NOT_APPLICABLE", "NOT_APPLICABLE"])
        self.assertEqual(mission["new_tasks_created"], 0)
        self.assertEqual(mission["new_compensations_created"], 0)
        self.assertEqual(mission["quota_count"], 0)
        self.assertEqual(validate_scheduler_capacity(mission["stages"]), 3)

    def test_daily_mission_date_and_spacing_are_fail_closed(self):
        with self.assertRaises(DailySchedulerError):
            build_daily_mission_schedule("2026-02-30", "TASK-1", "COMP-1")
        with self.assertRaises(DailySchedulerError):
            build_daily_mission_schedule("2026-12-12", "", "COMP-1")
        rows = build_daily_mission_schedule(
            "2026-12-12", "TASK-SYNTHETIC-001", "COMP-SYNTHETIC-001"
        )["stages"]
        rows[1]["scheduled_local"] = "2026-12-12T00:30:00+03:30"
        with self.assertRaisesRegex(DailySchedulerError, "spacing"):
            validate_schedule(rows)


class DailyTestBatchTests(unittest.TestCase):
    def test_six_core_packs_are_distributed_two_per_existing_abc_phase(self):
        from daily_scheduler import build_daily_test_batch_plan
        plan = build_daily_test_batch_plan("2026-12-13")
        self.assertEqual(plan["packs_per_day"], 6)
        self.assertEqual(plan["scheduler_entry_points"], 3)
        self.assertEqual(plan["phase_distribution"], {"A": 2, "B": 2, "C": 2})
        self.assertEqual(plan["quota_count"], 0)
        self.assertEqual(plan["new_tasks_created"], 0)
        self.assertEqual(plan["new_compensations_created"], 0)
        self.assertEqual(plan["new_automations_created"], 0)

    def test_daily_batch_scales_to_nine_without_extra_scheduler_entries(self):
        from daily_scheduler import build_daily_test_batch_plan
        plan = build_daily_test_batch_plan("2026-12-13", 9)
        self.assertEqual(plan["packs_per_day"], 9)
        self.assertEqual(plan["phase_distribution"], {"A": 3, "B": 3, "C": 3})
        self.assertEqual(plan["scheduler_entry_points"], 3)
        with self.assertRaises(DailySchedulerError):
            build_daily_test_batch_plan("2026-12-13", 10)

    def test_daily_batch_rejects_invalid_date_and_boolean_limit(self):
        from daily_scheduler import build_daily_test_batch_plan
        with self.assertRaises(DailySchedulerError):
            build_daily_test_batch_plan("2026-02-30", 6)
        with self.assertRaises(DailySchedulerError):
            build_daily_test_batch_plan("2026-12-13", True)

    def test_batch_summary_keeps_test_count_and_compensation_quota_separate(self):
        from daily_scheduler import build_daily_test_batch_plan, summarize_daily_test_batch
        plan = build_daily_test_batch_plan("2026-12-13")
        outcomes = [
            {"pack_id": plan["packs"][0]["pack_id"], "status": "PASS",
             "test_count": 11, "source_sha": SHA, "tested_sha": SHA},
            {"pack_id": plan["packs"][1]["pack_id"], "status": "BLOCKED", "test_count": 0},
        ]
        summary = summarize_daily_test_batch(plan, outcomes)
        self.assertEqual(summary["passed_packs"], 1)
        self.assertEqual(summary["blocked_packs"], 1)
        self.assertEqual(summary["pending_packs"], 4)
        self.assertEqual(summary["test_count"], 11)
        self.assertEqual(summary["quota_count"], 0)
        self.assertFalse(summary["compensation_consumed"])

    def test_batch_summary_rejects_duplicate_and_wrong_sha_outcomes(self):
        from daily_scheduler import build_daily_test_batch_plan, summarize_daily_test_batch
        plan = build_daily_test_batch_plan("2026-12-13")
        pack_id = plan["packs"][0]["pack_id"]
        with self.assertRaises(DailySchedulerError):
            summarize_daily_test_batch(plan, [
                {"pack_id": pack_id, "status": "NOT_RUN"},
                {"pack_id": pack_id, "status": "NOT_RUN"},
            ])
        with self.assertRaises(DailySchedulerError):
            summarize_daily_test_batch(plan, [
                {"pack_id": pack_id, "status": "PASS", "test_count": 1,
                 "source_sha": SHA, "tested_sha": "b" * 40},
            ])

    def test_synthetic_compensation_inventory_counts_only_verified_current_queue(self):
        from daily_scheduler import summarize_synthetic_compensation_inventory
        rows = [
            {"compensation_id": "COMP-A-SYNTH-001", "role": "A", "task_id": "TASK-SYNTH-001",
             "sole_queue": "NEXT-051", "status": "OPEN", "quota_count": 0,
             "source_receipt_verified": True, "readback_verified": True},
            {"compensation_id": "COMP-C-SYNTH-001", "status": "OPEN_UNVERIFIED",
             "sole_queue": "NEXT-051", "quota_count": 0},
            {"compensation_id": "COMP-B-SYNTH-001", "status": "USED", "quota_count": 1},
            {"compensation_id": "COMP-OTHER-QUEUE-001", "status": "OPEN",
             "sole_queue": "PALANG-SHARED-MISSION", "quota_count": 0},
        ]
        result = summarize_synthetic_compensation_inventory(rows)
        self.assertEqual(result["confirmed_available_for_current_queue"], 1)
        self.assertEqual(result["claimable_by_phase"], {"A": 1, "B": 0, "C": 0})
        self.assertEqual(result["current_queue_open_unverified"], 1)
        self.assertEqual(result["historical_used"], 1)
        self.assertEqual(result["other_queue_open"], 1)
        self.assertEqual(result["quota_count"], 0)

    def test_duplicate_synthetic_compensation_id_fails_closed(self):
        from daily_scheduler import summarize_synthetic_compensation_inventory
        row = {"compensation_id": "COMP-DUP", "status": "OPEN"}
        with self.assertRaises(DailySchedulerError):
            summarize_synthetic_compensation_inventory([row, dict(row)])



if __name__ == "__main__":
    unittest.main(verbosity=2)
