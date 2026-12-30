"""Fixture-based tests for the read-only POINT-ESKAN gate."""
from __future__ import annotations

import copy
import unittest

from point_eskan.harness import EXPECTED_REPOSITORIES, Outcome, accept
from tools.palang_daily_replica.contract import build_receipt

HEADS = {
    repository: chr(97 + index) * 40
    for index, repository in enumerate(EXPECTED_REPOSITORIES)
}
PHASE = "B-20261231"
PARENT = "READBACK-" + "f" * 64 + "-1"
STARTED = "2026-12-31T02:30:00Z"
COMPLETED = "2026-12-31T02:30:05Z"
OBSERVED = "2026-12-31T02:30:06Z"


def make_receipts(*, status: str = "EXECUTED", parent: str = PARENT, phase: str = PHASE):
    return [
        build_receipt(
            repository=repository,
            phase_id=phase,
            source_sha=HEADS[repository],
            parent_receipt_id=parent,
            status=status,
            started_at=STARTED,
            completed_at=COMPLETED,
            observed_at=OBSERVED,
            execution_id="fixture-execution-" + str(index),
        )
        for index, repository in enumerate(EXPECTED_REPOSITORIES)
    ]


class PointEskalHarnessTests(unittest.TestCase):
    def test_pass_requires_all_four_valid_executed_receipts_on_current_heads(self):
        result = accept(make_receipts(), HEADS)
        self.assertIs(result.outcome, Outcome.PASS)
        self.assertEqual(result.reasons, ())
        self.assertEqual(result.valid_receipt_count, 4)

    def test_missing_receipt_holds(self):
        result = accept(make_receipts()[:-1], HEADS)
        self.assertIs(result.outcome, Outcome.HOLD)
        self.assertEqual(len(result.missing), 1)

    def test_duplicate_repository_receipt_holds(self):
        receipts = make_receipts()
        duplicate = copy.deepcopy(receipts[0])
        duplicate["execution_id"] = "duplicate-execution-id"
        receipts[-1] = duplicate
        result = accept(receipts, HEADS)
        self.assertIs(result.outcome, Outcome.HOLD)
        self.assertTrue(result.duplicate_repositories)

    def test_invalid_receipt_holds(self):
        receipts = make_receipts()
        receipts[0]["central_acceptance"] = "ACCEPTED"
        result = accept(receipts, HEADS)
        self.assertIs(result.outcome, Outcome.HOLD)
        self.assertTrue(any("invalid receipt" in reason for reason in result.reasons))

    def test_blocked_or_failed_replica_holds(self):
        result = accept(make_receipts(status="BLOCKED"), HEADS)
        self.assertIs(result.outcome, Outcome.HOLD)

    def test_one_stale_head_yields_stale_not_pass(self):
        receipts = make_receipts()
        current = dict(HEADS)
        current[EXPECTED_REPOSITORIES[0]] = "e" * 40
        result = accept(receipts, current)
        self.assertIs(result.outcome, Outcome.STALE)
        self.assertEqual(result.stale, (EXPECTED_REPOSITORIES[0],))

    def test_phase_mismatch_holds(self):
        receipts = make_receipts()
        receipts[0] = build_receipt(
            repository=EXPECTED_REPOSITORIES[0],
            phase_id="C-20261231",
            source_sha=HEADS[EXPECTED_REPOSITORIES[0]],
            parent_receipt_id=PARENT,
            status="EXECUTED",
            started_at=STARTED,
            completed_at=COMPLETED,
            observed_at=OBSERVED,
            execution_id="different-phase",
        )
        result = accept(receipts, HEADS)
        self.assertIs(result.outcome, Outcome.HOLD)

    def test_cross_replica_parent_conflict_holds(self):
        receipts = make_receipts()
        receipts[0] = build_receipt(
            repository=EXPECTED_REPOSITORIES[0],
            phase_id=PHASE,
            source_sha=HEADS[EXPECTED_REPOSITORIES[0]],
            parent_receipt_id="READBACK-" + "e" * 64 + "-1",
            status="EXECUTED",
            started_at=STARTED,
            completed_at=COMPLETED,
            observed_at=OBSERVED,
            execution_id="different-parent",
        )
        result = accept(receipts, HEADS)
        self.assertIs(result.outcome, Outcome.HOLD)

    def test_incomplete_current_head_map_holds(self):
        current = dict(HEADS)
        current.pop(EXPECTED_REPOSITORIES[0])
        result = accept(make_receipts(), current)
        self.assertIs(result.outcome, Outcome.HOLD)

    def test_malformed_current_head_holds(self):
        current = dict(HEADS)
        current[EXPECTED_REPOSITORIES[0]] = ["not-a-sha"]
        result = accept(make_receipts(), current)
        self.assertIs(result.outcome, Outcome.HOLD)

    def test_duplicate_execution_identity_across_replicas_holds(self):
        receipts = make_receipts()
        receipts[1]["execution_id"] = receipts[0]["execution_id"]
        result = accept(receipts, HEADS)
        self.assertIs(result.outcome, Outcome.HOLD)

    def test_pass_does_not_claim_central_acceptance_or_allocate_event(self):
        result = accept(make_receipts(), HEADS)
        self.assertIs(result.outcome, Outcome.PASS)
        self.assertEqual(result.central_acceptance, "NOT_ACCEPTED")
        self.assertFalse(result.central_write_performed)
        self.assertFalse(result.evt_0398_allocated)


if __name__ == "__main__":
    unittest.main()
