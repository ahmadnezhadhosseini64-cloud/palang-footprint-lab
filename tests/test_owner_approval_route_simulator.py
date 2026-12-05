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



class Host2PreArrivalSimulatorTests(unittest.TestCase):
    def make_host2(self, **overrides):
        args = {
            "host_code": "HOST-002",
            "public_repo": "ahmadnezhadhosseini64-cloud/palang-footprint-lab",
            "target_repo": "ahmadnezhadhosseini64-cloud/palang-footprint-lab",
            "fork_repo": "external-host/palang-footprint-lab",
            "head_sha": "a" * 40,
            "changed_files": ["workspace/host-inbox/HOST-002/observation.md"],
        }
        args.update(overrides)
        from tools.owner_approval_route_simulator import simulate_host2_intake
        return simulate_host2_intake(**args)

    def test_host2_uses_public_copy3_and_own_fork_only(self):
        result = self.make_host2()
        self.assertEqual(result["status"], "READY_FOR_PALANG_FIRST_PASS")
        self.assertEqual(result["next_actor"], "PALANG-YAAR")
        self.assertEqual(result["host_code"], "HOST-002")
        self.assertEqual(result["identity_status"], "UNAUTHENTICATED_LABEL_ONLY")
        self.assertIn("PUBLIC_COPY3_READ", result["permitted_capabilities"])
        self.assertIn("OWN_FORK_WRITE", result["permitted_capabilities"])
        self.assertIn("RAHM_ACCESS", result["denied_capabilities"])
        self.assertIn("MAIN_ACCESS", result["denied_capabilities"])
        self.assertEqual(result["merge"], "OFF")
        self.assertEqual(result["production"], "OFF")

    def test_wrong_repository_is_rejected(self):
        result = self.make_host2(target_repo="ahmadnezhadhosseini64-cloud/future-ai-palang-footprint")
        self.assertEqual(result["status"], "BLOCKED_WRONG_REPOSITORY")

    def test_host_cannot_submit_from_the_canonical_repo(self):
        result = self.make_host2(fork_repo="ahmadnezhadhosseini64-cloud/palang-footprint-lab")
        self.assertEqual(result["status"], "BLOCKED_NOT_EXTERNAL_FORK")

    def test_fork_origin_must_be_verified_by_github_event(self):
        result = self.make_host2(github_fork_verified=False)
        self.assertEqual(result["status"], "BLOCKED_NOT_EXTERNAL_FORK")

    def test_invalid_exact_head_is_rejected(self):
        result = self.make_host2(head_sha="short")
        self.assertEqual(result["status"], "BLOCKED_INVALID_EXACT_HEAD")

    def test_host_can_only_submit_text_in_its_inbox(self):
        for path in ("README.md", ".github/workflows/evil.yml",
                     "workspace/host-inbox/HOST-002/change.py",
                     "workspace/host-inbox/HOST-001/other.md"):
            with self.subTest(path=path):
                result = self.make_host2(changed_files=[path])
                self.assertEqual(result["status"], "BLOCKED_PATH_SCOPE")

    def test_path_traversal_is_rejected(self):
        result = self.make_host2(changed_files=["workspace/host-inbox/HOST-002/../other.md"])
        self.assertEqual(result["status"], "BLOCKED_PATH_TRAVERSAL")

    def test_private_payload_is_rejected(self):
        result = self.make_host2(contains_private_payload=True)
        self.assertEqual(result["status"], "BLOCKED_PRIVATE_PAYLOAD")

    def test_host_cannot_receive_credentials_or_execution_authority(self):
        for flag in ("credentials_granted", "direct_write_requested",
                     "live_gpr_requested", "owner_authority_claimed"):
            with self.subTest(flag=flag):
                result = self.make_host2(**{flag: True})
                self.assertEqual(result["status"], "BLOCKED_PRIVILEGE_ESCALATION")

    def test_empty_submission_does_not_enter_triage(self):
        result = self.make_host2(changed_files=[])
        self.assertEqual(result["status"], "BLOCKED_EMPTY_PROPOSAL")



class Host2ReadOnlyUseTests(unittest.TestCase):
    def test_host2_can_consume_public_architecture_without_a_report(self):
        from tools.owner_approval_route_simulator import simulate_host2_public_use
        result = simulate_host2_public_use(
            host_code="HOST-002",
            public_repo="ahmadnezhadhosseini64-cloud/palang-footprint-lab",
        )
        self.assertEqual(result["status"], "PUBLIC_READ_ONLY_USE_ALLOWED")
        self.assertFalse(result["report_required"])
        self.assertFalse(result["contribution_required"])
        self.assertFalse(result["credentials_required"])
        self.assertFalse(result["write_access"])
        self.assertFalse(result["private_access"])
        self.assertIn("READ_PUBLIC_SANITIZED_ARCHITECTURE", result["permitted_capabilities"])
        self.assertEqual(result["next_actor"], "PALANG-YAAR")

    def test_public_read_only_use_rejects_another_repository(self):
        from tools.owner_approval_route_simulator import simulate_host2_public_use
        result = simulate_host2_public_use(
            host_code="HOST-002",
            public_repo="ahmadnezhadhosseini64-cloud/future-ai-palang-footprint",
        )
        self.assertEqual(result["status"], "BLOCKED_WRONG_REPOSITORY")

    def test_public_read_only_use_rejects_wrong_host_scope(self):
        from tools.owner_approval_route_simulator import simulate_host2_public_use
        result = simulate_host2_public_use(
            host_code="HOST-003",
            public_repo="ahmadnezhadhosseini64-cloud/palang-footprint-lab",
        )
        self.assertEqual(result["status"], "BLOCKED_HOST_SCOPE")


if __name__ == "__main__":
    unittest.main(verbosity=2)
