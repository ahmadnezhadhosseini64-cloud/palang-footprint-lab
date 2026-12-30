"""No-network tests for the read-only LAB adapter."""
from __future__ import annotations

import unittest

from adapters.lab.adapter import (
    AdapterError,
    CONTRACT_PATHS,
    LAB_REPOSITORY,
    LabAdapter,
    git_blob_sha1,
)


class FakeTransport:
    def __init__(self, head: str, blobs: dict[str, bytes]) -> None:
        self.head = head
        self.blobs = dict(blobs)
        self.blob_ref_calls: list[tuple[str, str]] = []
        self.sha_overrides: dict[str, str] = {}

    def get_head(self, repo: str, ref: str = "main") -> str:
        if repo != LAB_REPOSITORY or ref != "main":
            raise AssertionError("adapter escaped the fixed LAB/main scope")
        return self.head

    def get_blob(self, repo: str, path: str, ref: str) -> tuple[str, bytes]:
        if repo != LAB_REPOSITORY:
            raise AssertionError("adapter attempted to read a non-LAB repository")
        self.blob_ref_calls.append((path, ref))
        if path not in self.blobs:
            raise KeyError(path)
        content = self.blobs[path]
        return self.sha_overrides.get(path, git_blob_sha1(content)), content


def fixture_blobs() -> dict[str, bytes]:
    return {path: ("fixture:" + path + "\n").encode("utf-8") for path in CONTRACT_PATHS}


class MovingDuringPlan(FakeTransport):
    def __init__(self, first_head: str, second_head: str, blobs: dict[str, bytes]) -> None:
        super().__init__(first_head, blobs)
        self.head_reads = 0
        self.first_head = first_head
        self.second_head = second_head

    def get_head(self, repo: str, ref: str = "main") -> str:
        self.head_reads += 1
        if self.head_reads == 1:
            return self.first_head
        return self.second_head


class LabAdapterTests(unittest.TestCase):
    def test_plan_reads_every_contract_blob_at_one_immutable_head(self):
        head = "a" * 40
        transport = FakeTransport(head, fixture_blobs())
        plan = LabAdapter(transport).plan()
        self.assertEqual(plan.repository, LAB_REPOSITORY)
        self.assertEqual(plan.head, head)
        self.assertEqual(set(plan.contract_blobs), set(CONTRACT_PATHS))
        self.assertEqual({ref for _, ref in transport.blob_ref_calls}, {head})

    def test_verify_passes_only_on_exact_blob_parity_and_current_head(self):
        transport = FakeTransport("a" * 40, fixture_blobs())
        adapter = LabAdapter(transport)
        plan = adapter.plan()
        result = adapter.verify(plan, expected_blobs=plan.contract_blobs)
        self.assertTrue(result.verified)
        self.assertTrue(result.contract_parity)
        self.assertEqual(result.reasons, ())

    def test_verify_detects_a_blob_mismatch(self):
        transport = FakeTransport("a" * 40, fixture_blobs())
        adapter = LabAdapter(transport)
        plan = adapter.plan()
        wrong = dict(plan.contract_blobs)
        wrong[CONTRACT_PATHS[0]] = "0" * 40
        result = adapter.verify(plan, expected_blobs=wrong)
        self.assertFalse(result.verified)
        self.assertTrue(any("mismatch" in reason for reason in result.reasons))

    def test_verify_detects_missing_expected_path(self):
        transport = FakeTransport("a" * 40, fixture_blobs())
        adapter = LabAdapter(transport)
        plan = adapter.plan()
        expected = dict(plan.contract_blobs)
        expected.pop(CONTRACT_PATHS[-1])
        result = adapter.verify(plan, expected_blobs=expected)
        self.assertFalse(result.verified)
        self.assertTrue(any("exactly the four" in reason for reason in result.reasons))

    def test_verify_detects_missing_path_in_repository(self):
        blobs = fixture_blobs()
        blobs.pop(CONTRACT_PATHS[-1])
        transport = FakeTransport("a" * 40, blobs)
        adapter = LabAdapter(transport)
        plan = None
        with self.assertRaises(KeyError):
            plan = adapter.plan()
        self.assertIsNone(plan)

    def test_plan_rejects_a_moving_main_ref_during_snapshot(self):
        head_a = "a" * 40
        head_b = "b" * 40
        transport = MovingDuringPlan(head_a, head_b, fixture_blobs())
        with self.assertRaises(AdapterError):
            LabAdapter(transport).plan()

    def test_verify_marks_a_plan_stale_after_main_moves(self):
        transport = FakeTransport("a" * 40, fixture_blobs())
        adapter = LabAdapter(transport)
        plan = adapter.plan()
        transport.head = "b" * 40
        result = adapter.verify(plan)
        self.assertFalse(result.verified)
        self.assertTrue(any("no longer matches" in reason for reason in result.reasons))

    def test_verify_rejects_transport_digest_not_matching_blob_bytes(self):
        transport = FakeTransport("a" * 40, fixture_blobs())
        transport.sha_overrides[CONTRACT_PATHS[0]] = "f" * 40
        adapter = LabAdapter(transport)
        plan = None
        with self.assertRaises(AdapterError):
            plan = adapter.plan()
        self.assertIsNone(plan)

    def test_emitted_observation_never_claims_phase_execution_or_acceptance(self):
        transport = FakeTransport("a" * 40, fixture_blobs())
        adapter = LabAdapter(transport)
        plan = adapter.plan()
        receipt = adapter.emit_receipt(plan)
        self.assertTrue(receipt.verified)
        self.assertEqual(receipt.observation_type, "REPLICA_CONTRACT_PARITY_ONLY")
        self.assertEqual(receipt.phase_execution, "NOT_PERFORMED")
        self.assertFalse(receipt.canonical_phase_receipt)
        self.assertEqual(receipt.central_acceptance, "NOT_ACCEPTED")
        self.assertEqual(receipt.sha256(), adapter.emit_receipt(plan).sha256())

    def test_expected_map_rejects_invalid_sha_values(self):
        transport = FakeTransport("a" * 40, fixture_blobs())
        adapter = LabAdapter(transport)
        plan = adapter.plan()
        wrong = dict(plan.contract_blobs)
        wrong[CONTRACT_PATHS[1]] = ["not-a-sha"]
        result = adapter.verify(plan, expected_blobs=wrong)
        self.assertFalse(result.verified)
        self.assertTrue(any("invalid Git blob SHA" in reason for reason in result.reasons))


if __name__ == "__main__":
    unittest.main()
