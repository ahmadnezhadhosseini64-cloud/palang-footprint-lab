import copy
import unittest
from tools.palang_daily_replica.contract import (
    ContractError, REPOSITORY_ROLES, build_receipt, validate_receipt,
    reconcile_receipts, expected_parent_phase,
)

MOTHER = "ahmadnezhadhosseini64-cloud/future-ai-palang-footprint"
RAHM = "ahmadnezhadhosseini64-cloud/palang-footprint"
MASTER = "ahmadnezhadhosseini64-cloud/future-ai-palang-footprint-master"
LAB = "ahmadnezhadhosseini64-cloud/palang-footprint-lab"
SHA = "a" * 40
START = "2026-12-29T18:00:00Z"
END = "2026-12-29T18:00:03Z"
OBSERVED = "2026-12-29T18:00:04Z"
PARENT = "PHASE-RECEIPT-20261229-A"


def receipt(repo=RAHM, phase="B-20261229", parent=PARENT, sha=SHA, status="EXECUTED"):
    return build_receipt(repository=repo, phase_id=phase, source_sha=sha,
                         parent_receipt_id=parent, status=status,
                         started_at=START, completed_at=END, observed_at=OBSERVED)


class FourRepoReceiptContractTests(unittest.TestCase):
    def test_all_four_roles_are_registered(self):
        self.assertEqual(set(REPOSITORY_ROLES.values()), {"MOTHER", "RAHM", "MASTER", "LAB"})

    def test_phase_parentage_rolls_over_midnight_for_a(self):
        self.assertEqual(expected_parent_phase("A-20261230"), "C-20261229")
        self.assertEqual(expected_parent_phase("B-20261230"), "A-20261230")
        self.assertEqual(expected_parent_phase("C-20261230"), "B-20261230")

    def test_receipt_is_bound_to_existing_root_and_pending_central_gate(self):
        item = receipt()
        validate_receipt(item)
        self.assertEqual(item["central_acceptance"], "NOT_ACCEPTED")
        self.assertEqual(item["reconciliation_state"], "PENDING_RECONCILIATION")

    def test_rejects_unknown_repository(self):
        with self.assertRaises(ContractError):
            receipt(repo="someone/other-repo")

    def test_rejects_wrong_parent_phase(self):
        item = receipt(phase="C-20261229")
        item["expected_parent_phase_id"] = "A-20261229"
        with self.assertRaises(ContractError):
            validate_receipt(item)

    def test_rejects_self_asserted_central_acceptance(self):
        item = receipt()
        item["central_acceptance"] = "ACCEPTED"
        with self.assertRaises(ContractError):
            validate_receipt(item)

    def test_one_failed_replica_does_not_invalidate_other_receipts(self):
        rows = [receipt(MOTHER), receipt(RAHM), receipt(MASTER, status="FAILED")]
        summary = reconcile_receipts(rows)
        self.assertEqual(summary["overall_state"], "PENDING_RECONCILIATION")
        phase = summary["phases"]["B-20261229"]
        self.assertEqual(len(phase["repositories_present"]), 3)
        self.assertIn(LAB, phase["repositories_missing"])
        self.assertFalse(summary["central_write_performed"])

    def test_four_replicas_share_one_phase_window_but_have_independent_execution_keys(self):
        rows = [receipt(MOTHER), receipt(RAHM), receipt(MASTER), receipt(LAB)]
        self.assertEqual(len({row["phase_window_key"] for row in rows}), 1)
        self.assertEqual(len({row["logical_execution_key"] for row in rows}), 4)

    def test_four_consistent_replicas_still_do_not_claim_central_acceptance(self):
        rows = [receipt(MOTHER), receipt(RAHM), receipt(MASTER), receipt(LAB)]
        summary = reconcile_receipts(rows)
        phase = summary["phases"]["B-20261229"]
        self.assertEqual(phase["state"], "FOUR_REPLICA_EVIDENCE_PRESENT_PENDING_CENTRAL_ACCEPTANCE")
        self.assertEqual(phase["central_acceptance"], "NOT_ACCEPTED")
        self.assertFalse(summary["central_write_performed"])
        self.assertFalse(summary["evt_0398_allocated"])

    def test_conflicting_parent_receipts_fail_closed(self):
        rows = [receipt(MOTHER), receipt(RAHM, parent="DIFFERENT-PARENT")]
        summary = reconcile_receipts(rows)
        self.assertEqual(summary["overall_state"], "CONFLICT_UNRESOLVED")

    def test_invalid_receipt_is_preserved_as_diagnostic(self):
        item = copy.deepcopy(receipt())
        item["source_sha"] = "not-a-sha"
        summary = reconcile_receipts([item])
        self.assertEqual(summary["invalid_receipt_count"], 1)
        self.assertEqual(summary["overall_state"], "CONFLICT_UNRESOLVED")

    def test_naive_timestamp_is_rejected(self):
        with self.assertRaises(ContractError):
            build_receipt(repository=RAHM, phase_id="B-20261229", source_sha=SHA,
                          parent_receipt_id=PARENT, status="EXECUTED",
                          started_at="2026-12-29T18:00:00", completed_at=END,
                          observed_at=OBSERVED)


    def test_invalid_receipt_does_not_poison_an_unrelated_phase_group(self):
        valid = receipt(repo=MOTHER, phase="A-20261229")
        invalid = copy.deepcopy(receipt(repo=RAHM, phase="B-20261229"))
        invalid["source_sha"] = "not-a-sha"
        summary = reconcile_receipts([valid, invalid])
        self.assertEqual(summary["overall_state"], "CONFLICT_UNRESOLVED")
        self.assertEqual(
            summary["phases"]["A-20261229"]["state"],
            "PARTIAL_EVIDENCE_PENDING_RECONCILIATION",
        )

    def test_duplicate_execution_identity_across_replicas_is_conflict(self):
        first = receipt(repo=MOTHER)
        second = receipt(repo=RAHM)
        first["execution_id"] = "same-execution-id"
        second["execution_id"] = "same-execution-id"
        summary = reconcile_receipts([first, second])
        phase = summary["phases"]["B-20261229"]
        self.assertEqual(phase["state"], "CONFLICT_UNRESOLVED")
        self.assertIn(
            "DUPLICATE_EXECUTION_ID",
            {item["reason"] for item in phase["conflicts"]},
        )


if __name__ == "__main__":
    unittest.main()
