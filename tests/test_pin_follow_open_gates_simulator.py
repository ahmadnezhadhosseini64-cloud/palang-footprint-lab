import unittest
from tools.pin_follow_open_gates_simulator import (
    ANCHOR_ID, CANONICAL_ROOT, CANONICAL_QUEUE, CONNECTION_ID, OPEN_GATES,
    OWNER_DECISION_SWITCHES, append_revision, build_owner_package,
    evaluate_artifact_gate, evaluate_artifact_publication, evaluate_closure,
    evaluate_merge_readiness, follow_instruction, pin_reference,
    validate_owner_decision_switches,
)

SHA = "a" * 40


def sample_pin():
    return pin_reference(
        pin_id=ANCHOR_ID,
        source_repo="ahmadnezhadhosseini64-cloud/palang-footprint-lab",
        source_ref="mirror/gpr-root-engine-20261202",
        source_commit_sha=SHA,
        source_path="docs/0.0/anchors/PALANG-0.0-POINT-STAR-20261202-001.md",
        content="immutable source snapshot",
    )


class PinFollowOpenGatesTests(unittest.TestCase):
    def test_pin_binds_exact_source_and_content_digest(self):
        first, second = sample_pin(), sample_pin()
        self.assertEqual(first, second)
        self.assertTrue(first.immutable)
        self.assertEqual(len(first.content_sha256), 64)

    def test_pin_rejects_non_exact_git_sha(self):
        with self.assertRaises(ValueError):
            pin_reference(pin_id="p", source_repo="r", source_ref="b",
                          source_commit_sha="deadbeef", source_path="x", content="x")

    def test_correction_attaches_to_existing_task_and_same_queue_connection(self):
        record = follow_instruction(event_id="EVT-1", pin=sample_pin(),
            parent_receipt_id="RECEIPT-1", relation="CORRECTION",
            target_task_id="TASK-EXISTING", content="change direction", revision_id="REV-1")
        self.assertFalse(record.creates_new_task)
        self.assertEqual(record.target_task_id, "TASK-EXISTING")
        self.assertEqual(record.queue_id, CANONICAL_QUEUE)
        self.assertEqual(record.connection_id, CONNECTION_ID)

    def test_correction_without_existing_task_fails_closed(self):
        with self.assertRaises(ValueError):
            follow_instruction(event_id="EVT-2", pin=sample_pin(),
                parent_receipt_id="R", relation="CORRECTION",
                target_task_id=None, content="x", revision_id="V")

    def test_new_instruction_uses_existing_queue_not_a_new_queue(self):
        record = follow_instruction(event_id="EVT-3", pin=sample_pin(),
            parent_receipt_id="R", relation="NEW", target_task_id="TASK-NEW-WITHIN-NEXT051",
            content="new scoped child", revision_id="V1")
        self.assertTrue(record.creates_new_task)
        self.assertEqual(record.queue_id, "NEXT-051")
        self.assertEqual(record.connection_id, CONNECTION_ID)

    def test_revision_is_append_only_and_preserves_old_revision(self):
        record = follow_instruction(event_id="EVT-4", pin=sample_pin(),
            parent_receipt_id="R", relation="CORRECTION", target_task_id="TASK-4",
            content="v1", revision_id="REV-1")
        revised = append_revision(record, revision_id="REV-2", content="v2")
        self.assertEqual([x.revision_id for x in revised.revisions], ["REV-1", "REV-2"])
        self.assertEqual(record.revisions[0].content, "v1")
        self.assertEqual(revised.revisions[0].content, "v1")

    def test_duplicate_revision_id_rejected(self):
        record = follow_instruction(event_id="EVT-5", pin=sample_pin(),
            parent_receipt_id="R", relation="CORRECTION", target_task_id="TASK-5",
            content="v1", revision_id="REV-1")
        with self.assertRaises(ValueError):
            append_revision(record, revision_id="REV-1", content="overwrite")

    def test_simulation_never_closes_a_project_gate(self):
        status, missing = evaluate_closure(proof_level="SIMULATION", source_sha=SHA,
            test_sha=SHA, clean_workspace_sha=SHA, independent_readback=True, owner_decision="ACCEPT")
        self.assertEqual(status, "OPEN")
        self.assertIn("LIVE_EXECUTION_PROOF", missing)

    def test_ci_pass_without_owner_acceptance_stays_open(self):
        status, missing = evaluate_closure(proof_level="LIVE", source_sha=SHA,
            test_sha=SHA, clean_workspace_sha=SHA, independent_readback=True, owner_decision="PENDING")
        self.assertEqual(status, "OPEN")
        self.assertIn("OWNER_ACCEPTANCE", missing)

    def test_mismatched_sha_stays_open(self):
        status, missing = evaluate_closure(proof_level="LIVE", source_sha=SHA,
            test_sha="b" * 40, clean_workspace_sha=SHA,
            independent_readback=True, owner_decision="ACCEPT")
        self.assertEqual(status, "OPEN")
        self.assertIn("TEST_SHA_MUST_MATCH_SOURCE", missing)

    def test_only_complete_live_proof_and_owner_acceptance_can_close(self):
        status, missing = evaluate_closure(proof_level="LIVE", source_sha=SHA,
            test_sha=SHA, clean_workspace_sha=SHA, independent_readback=True, owner_decision="ACCEPT")
        self.assertEqual(status, "CLOSED")
        self.assertEqual(missing, ())

    def test_all_known_unverified_obligations_default_open(self):
        self.assertGreaterEqual(len(OPEN_GATES), 8)
        self.assertTrue(all(g["status"] == "OPEN" for g in OPEN_GATES))
        out07 = next(g for g in OPEN_GATES if g["id"] == "GATE-OUT-07")
        self.assertIn("DELIVERY_UNKNOWN", out07["why"])

    def test_owner_package_is_review_only_and_keeps_gates_open(self):
        pin = sample_pin()
        follow = follow_instruction(event_id="EVT-6", pin=pin,
            parent_receipt_id="PARENT-6", relation="CORRECTION",
            target_task_id="TASK-6", content="correct", revision_id="REV-6")
        package = build_owner_package(pin=pin, follow=follow, proposal_pr="#6", proposal_head_sha=SHA)
        self.assertEqual(package["owner_decision"], "PENDING")
        self.assertEqual(package["simulation_status"], "SIMULATION_ONLY")
        self.assertEqual(package["production"], "OFF")
        self.assertEqual(package["merge_promotion"], "OFF")
        self.assertEqual(package["follow"]["queue_id"], "NEXT-051")
        self.assertEqual(package["follow"]["connection_id"], CONNECTION_ID)
        self.assertGreater(package["open_gate_count"], 0)
        self.assertEqual(package["delivery_ack"], "NOT_ESTABLISHED")


    def test_owner_correction_002_is_bound_to_the_same_parent_task_and_connection(self):
        # Sanitized metadata only: raw owner direction and private receipts stay in RAHM.
        pin = pin_reference(
            pin_id=ANCHOR_ID,
            source_repo="ahmadnezhadhosseini64-cloud/palang-footprint-lab",
            source_ref="mirror/gpr-root-engine-20261202",
            source_commit_sha="f31f9e342db3d7b8dc7b147dd792602a1037709b",
            source_path="docs/0.0/anchors/PALANG-PIN-FOLLOW-OPEN-GATES-SIMULATION-20261204-001.md",
            content="PALANG-0.0-PIN-FOLLOW-OPEN-GATES-20261204-001",
        )
        record = follow_instruction(
            event_id="OWNER-DIRECTION-CORRECTION-20261204-002",
            pin=pin,
            parent_receipt_id="PR3-COMMENT-7404076981",
            relation="CORRECTION",
            target_task_id="INTAKE-OWNER-MISSION-20261204-001",
            content="Sanitized route correction: Copy3 simulation -> Palang-Yaar review -> private RAHM -> sanitized MASTER -> MAIN owner review.",
            revision_id="TASK-REV-OWNER-DIRECTION-CORRECTION-20261204-002",
        )
        self.assertFalse(record.creates_new_task)
        self.assertEqual(record.target_task_id, "INTAKE-OWNER-MISSION-20261204-001")
        self.assertEqual(record.parent_receipt_id, "PR3-COMMENT-7404076981")
        self.assertEqual(record.queue_id, CANONICAL_QUEUE)
        self.assertEqual(record.connection_id, CONNECTION_ID)
        self.assertEqual([r.revision_id for r in record.revisions],
                         ["TASK-REV-OWNER-DIRECTION-CORRECTION-20261204-002"])
        status, missing = evaluate_closure(
            proof_level="SIMULATION",
            source_sha="f31f9e342db3d7b8dc7b147dd792602a1037709b",
            test_sha="f31f9e342db3d7b8dc7b147dd792602a1037709b",
            clean_workspace_sha="f31f9e342db3d7b8dc7b147dd792602a1037709b",
            independent_readback=True,
            owner_decision="PENDING",
        )
        self.assertEqual(status, "OPEN")
        self.assertIn("LIVE_EXECUTION_PROOF", missing)
        self.assertIn("OWNER_ACCEPTANCE", missing)


    def test_artifact_quota_failure_keeps_main_audit_gate_open(self):
        status, missing = evaluate_artifact_publication(
            audit_head_sha=SHA, artifact_head_sha=SHA,
            upload_succeeded=False, artifact_id=None, artifact_size_bytes=None,
            downloaded_sha256=None, expected_sha256="c" * 64)
        self.assertEqual(status, "OPEN")
        self.assertIn("ARTIFACT_UPLOAD_FAILED", missing)
        self.assertIn("ARTIFACT_ID_MISSING", missing)
        self.assertIn("ARTIFACT_READBACK_MISSING", missing)

    def test_uploaded_artifact_without_independent_readback_stays_open(self):
        status, missing = evaluate_artifact_publication(
            audit_head_sha=SHA, artifact_head_sha=SHA,
            upload_succeeded=True, artifact_id="artifact-123", artifact_size_bytes=128,
            downloaded_sha256=None, expected_sha256="c" * 64)
        self.assertEqual(status, "OPEN")
        self.assertIn("ARTIFACT_READBACK_MISSING", missing)

    def test_artifact_for_different_audit_head_stays_open(self):
        status, missing = evaluate_artifact_publication(
            audit_head_sha=SHA, artifact_head_sha="b" * 40,
            upload_succeeded=True, artifact_id="artifact-123", artifact_size_bytes=128,
            downloaded_sha256="c" * 64, expected_sha256="c" * 64)
        self.assertEqual(status, "OPEN")
        self.assertIn("ARTIFACT_HEAD_MISMATCH", missing)

    def test_exact_head_artifact_with_matching_readback_can_pass_its_own_gate(self):
        status, missing = evaluate_artifact_publication(
            audit_head_sha=SHA, artifact_head_sha=SHA,
            upload_succeeded=True, artifact_id="artifact-123", artifact_size_bytes=128,
            downloaded_sha256="c" * 64, expected_sha256="c" * 64)
        self.assertEqual(status, "PUBLISHED_AND_READBACK_VERIFIED")
        self.assertEqual(missing, ())


    def test_owner_decision_surface_has_exactly_seven_unique_switches_on_same_root(self):
        switch_ids = validate_owner_decision_switches()
        self.assertEqual(len(switch_ids), 7)
        self.assertEqual(len(set(switch_ids)), 7)
        self.assertEqual(CANONICAL_ROOT, "POINT-0/GOLDEN")
        self.assertEqual(CANONICAL_QUEUE, "NEXT-051")
        self.assertEqual(CONNECTION_ID,
                         "PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001")

    def test_seven_switches_allow_only_continuity_observation_readonly_and_simulation(self):
        states = {item["id"]: item["state"] for item in OWNER_DECISION_SWITCHES}
        self.assertEqual([states[f"SW-0{i}"] for i in range(1, 6)],
                         ["ON", "ON", "ON", "ON", "ON"])
        self.assertEqual(states["SW-06"], "OFF")
        self.assertEqual(states["SW-07"], "ON")

    def test_merge_only_switch_keeps_promotion_host_and_production_off(self):
        sw07 = next(x for x in OWNER_DECISION_SWITCHES if x["id"] == "SW-07")
        self.assertEqual(sw07["state"], "ON")
        for boundary in ("PROMOTION=OFF", "HOST_ADMISSION=OFF", "PRODUCTION=OFF"):
            self.assertIn(boundary, sw07["scope"])

    def test_owner_cannot_turn_live_transfer_on_or_remove_sw07_boundaries(self):
        unsafe = [dict(x) for x in OWNER_DECISION_SWITCHES]
        unsafe[5]["state"] = "ON"
        with self.assertRaises(ValueError):
            validate_owner_decision_switches(unsafe)
        unsafe = [dict(x) for x in OWNER_DECISION_SWITCHES]
        unsafe[6]["scope"] = "Merge and production may proceed."
        with self.assertRaises(ValueError):
            validate_owner_decision_switches(unsafe)

    def test_artifact_gate_simulation_keeps_quota_failure_open(self):
        status, missing = evaluate_artifact_gate(
            upload_succeeded=False, artifact_present=False, independent_readback=False)
        self.assertEqual(status, "OPEN")
        self.assertEqual(set(missing), {
            "ARTIFACT_UPLOAD", "ARTIFACT_NOT_PUBLISHED", "INDEPENDENT_ARTIFACT_READBACK"
        })

    def test_artifact_gate_simulation_pass_requires_publication_and_readback(self):
        status, missing = evaluate_artifact_gate(
            upload_succeeded=True, artifact_present=True, independent_readback=True)
        self.assertEqual(status, "PASS")
        self.assertEqual(missing, ())


    def test_owner_approved_merge_is_allowed_only_when_all_repo_gates_pass(self):
        status, missing = evaluate_merge_readiness(
            owner_approved=True, pr_open=True, draft=False,
            mergeable_state="clean", exact_head_match=True,
            required_checks_pass=True, independent_review_satisfied=True)
        self.assertEqual(status, "MERGE_ALLOWED")
        self.assertEqual(missing, ())

    def test_owner_approval_does_not_bypass_missing_independent_review(self):
        status, missing = evaluate_merge_readiness(
            owner_approved=True, pr_open=True, draft=False,
            mergeable_state="blocked", exact_head_match=True,
            required_checks_pass=True, independent_review_satisfied=False)
        self.assertEqual(status, "BLOCKED")
        self.assertIn("REQUIRED_INDEPENDENT_REVIEW_MISSING", missing)
        self.assertIn("GITHUB_MERGEABLE_STATE_NOT_CLEAN", missing)

    def test_owner_approval_does_not_bypass_draft_or_failed_required_check(self):
        status, missing = evaluate_merge_readiness(
            owner_approved=True, pr_open=True, draft=True,
            mergeable_state="unstable", exact_head_match=True,
            required_checks_pass=False, independent_review_satisfied=True)
        self.assertEqual(status, "BLOCKED")
        self.assertIn("PR_STILL_DRAFT", missing)
        self.assertIn("REQUIRED_CHECKS_NOT_PASS", missing)

    def test_head_movement_blocks_merge_even_after_owner_approval(self):
        status, missing = evaluate_merge_readiness(
            owner_approved=True, pr_open=True, draft=False,
            mergeable_state="clean", exact_head_match=False,
            required_checks_pass=True, independent_review_satisfied=True)
        self.assertEqual(status, "BLOCKED")
        self.assertIn("APPROVED_HEAD_MOVED_OR_MISMATCHED", missing)


if __name__ == "__main__":
    unittest.main()
