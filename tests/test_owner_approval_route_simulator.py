"""Regression tests for the Copy3 -> owner-approval route simulator."""
import unittest

from tools.owner_approval_route_simulator import (
    CONNECTION_ID,
    OWNER,
    simulate_owner_decision,
    simulate_route,
)


class OwnerApprovalRouteSimulatorTests(unittest.TestCase):
    def make_route(self, **overrides):
        args = {
            "source_pr": 7,
            "source_head_sha": "a" * 40,
            "relation": "CORRECTION",
            "triage": "GOOD_CANDIDATE",
            "task_id": "INTAKE-OWNER-MISSION-20261204-001",
            "event_id": "COPY3-OWNER-CORRECTION-SIM-001",
            "parent_task_id": "INTAKE-OWNER-MISSION-20261204-001",
            "parent_receipt_digest": "b" * 64,
            "private_ledger_readback_verified": True,
            "master_sanitized_readback_verified": True,
            "main_pr": 234,
            "main_head_sha": "c" * 40,
        }
        args.update(overrides)
        return simulate_route(**args)

    def test_happy_path_stops_at_main_owner_approval(self):
        result = self.make_route()
        self.assertEqual(result["status"], "OWNER_APPROVAL_PENDING")
        self.assertEqual(result["route"]["owner_target"]["lane"], "MAIN")
        self.assertEqual(result["route"]["connection_id"], CONNECTION_ID)
        self.assertEqual(result["route"]["root_chain"], "POINT-0/GOLDEN -> CURRENT-145 -> sole NEXT-051 -> existing GPR")
        self.assertEqual(result["route"]["owner_approval"], "PENDING")
        self.assertEqual(result["route"]["merge"], "OFF")
        self.assertEqual(result["route"]["promotion"], "OFF")
        self.assertEqual(result["route"]["production"], "OFF")

    def test_correction_reuses_parent_task_without_parallel_task(self):
        result = self.make_route()
        task = result["route"]["task"]
        self.assertEqual(task["task_id"], task["parent_task_id"])
        self.assertFalse(result["route"]["new_task_created_for_correction"])
        self.assertFalse(result["route"]["new_queue_created"])

    def test_correction_without_parent_fails_closed(self):
        result = self.make_route(parent_task_id=None, parent_receipt_digest=None)
        self.assertEqual(result["status"], "BLOCKED_CORRECTION_WITHOUT_PARENT")

    def test_correction_cannot_target_another_task(self):
        result = self.make_route(parent_task_id="OTHER-TASK")
        self.assertEqual(result["status"], "BLOCKED_CORRECTION_WITHOUT_PARENT")

    def test_raw_private_payload_blocks_public_route(self):
        result = self.make_route(contains_private_payload=True)
        self.assertEqual(result["status"], "BLOCKED_PRIVATE_DATA_LEAK")

    def test_missing_private_readback_holds_route(self):
        result = self.make_route(private_ledger_readback_verified=False)
        self.assertEqual(result["status"], "HOLD_PRIVATE_LEDGER_READBACK")

    def test_missing_master_readback_holds_route(self):
        result = self.make_route(master_sanitized_readback_verified=False)
        self.assertEqual(result["status"], "HOLD_MASTER_SANITIZED_READBACK")

    def test_parallel_connection_id_is_rejected(self):
        result = self.make_route(connection_id="NEW-CONNECTION")
        self.assertEqual(result["status"], "BLOCKED_PARALLEL_OR_UNKNOWN_CONNECTION")

    def test_invalid_or_missing_exact_head_is_rejected(self):
        result = self.make_route(main_head_sha="short")
        self.assertEqual(result["status"], "BLOCKED_INVALID_EXACT_HEAD")

    def test_exact_owner_approval_does_not_merge_or_promote(self):
        package = self.make_route()
        result = simulate_owner_decision(
            package, actor=OWNER, decision="APPROVE", reviewed_main_head_sha="c" * 40
        )
        self.assertEqual(result["status"], "OWNER_APPROVED_CANDIDATE_ONLY")
        self.assertEqual(result["merge"], "OFF")
        self.assertEqual(result["promotion"], "OFF")
        self.assertEqual(result["production"], "OFF")

    def test_non_owner_cannot_approve(self):
        result = simulate_owner_decision(
            self.make_route(), actor="UNVERIFIED-HOST", decision="APPROVE",
            reviewed_main_head_sha="c" * 40
        )
        self.assertEqual(result["status"], "BLOCKED_NOT_OWNER")

    def test_stale_main_head_cannot_be_approved(self):
        result = simulate_owner_decision(
            self.make_route(), actor=OWNER, decision="APPROVE",
            reviewed_main_head_sha="d" * 40
        )
        self.assertEqual(result["status"], "BLOCKED_HEAD_MISMATCH")

    def test_owner_can_request_changes_without_overwriting_history(self):
        result = simulate_owner_decision(
            self.make_route(), actor=OWNER, decision="REQUEST_CHANGES",
            reviewed_main_head_sha="c" * 40
        )
        self.assertEqual(result["status"], "RETURNED_FOR_REVISION")
        self.assertTrue(result["same_task_required"])
        self.assertEqual(result["history_policy"], "APPEND_ONLY_NO_OVERWRITE")
        self.assertEqual(result["merge"], "OFF")


if __name__ == "__main__":
    unittest.main(verbosity=2)
