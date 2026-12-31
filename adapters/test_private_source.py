"""Fixture-based unit tests for Mother and MASTER read-only source adapters."""
from __future__ import annotations

import unittest

from adapters.private_source import (
    MASTER_NEXT,
    MASTER_REPOSITORY,
    MOTHER_NEXT,
    MOTHER_REPOSITORY,
    RETURN_DOCK,
    MasterAdapter,
    MotherAdapter,
    SourceAdapterError,
    git_blob_sha1,
)


class FakeTransport:
    def __init__(self, heads: dict[str, str], blobs: dict[str, dict[str, bytes]]) -> None:
        self.heads = dict(heads)
        self.source_heads = dict(heads)
        self.blobs = {repo: dict(items) for repo, items in blobs.items()}
        self.calls: list[tuple[str, str, str]] = []
        self.sha_overrides: dict[tuple[str, str], str] = {}

    def get_head(self, repo: str, ref: str = "main") -> str:
        if ref != "main" or repo not in self.heads:
            raise AssertionError("unexpected repository/ref read")
        return self.heads[repo]

    def get_blob(self, repo: str, path: str, ref: str) -> tuple[str, bytes]:
        self.calls.append((repo, path, ref))
        if repo not in self.blobs or path not in self.blobs[repo]:
            raise KeyError((repo, path))
        if ref != self.source_heads[repo]:
            raise AssertionError("blob read was not pinned to the original immutable plan SHA")
        content = self.blobs[repo][path]
        return self.sha_overrides.get((repo, path), git_blob_sha1(content)), content


def make_transport() -> FakeTransport:
    heads = {MOTHER_REPOSITORY: "a" * 40, MASTER_REPOSITORY: "b" * 40}
    blobs = {
        MOTHER_REPOSITORY: {
            RETURN_DOCK: b"mother fixed return dock fixture\n",
            MOTHER_NEXT: b"mother NEXT-051 fixture\n",
        },
        MASTER_REPOSITORY: {
            RETURN_DOCK: b"master fixed return dock fixture\n",
            MASTER_NEXT: b"master sanitized NEXT-051 fixture\n",
        },
    }
    return FakeTransport(heads, blobs)


class PrivateSourceAdapterTests(unittest.TestCase):
    def test_mother_plan_is_pinned_to_exact_main_and_two_anchor_paths(self):
        adapter = MotherAdapter(make_transport())
        plan = adapter.plan()
        self.assertEqual(plan.role, "MOTHER")
        self.assertEqual(plan.repository, MOTHER_REPOSITORY)
        self.assertEqual(plan.head, "a" * 40)
        self.assertEqual(set(plan.paths), {RETURN_DOCK, MOTHER_NEXT})
        self.assertEqual(set(plan.blobs), {RETURN_DOCK, MOTHER_NEXT})

    def test_master_plan_reads_only_its_own_sanitized_anchor_paths(self):
        adapter = MasterAdapter(make_transport())
        plan = adapter.plan()
        self.assertEqual(plan.role, "MASTER")
        self.assertEqual(plan.repository, MASTER_REPOSITORY)
        self.assertEqual(plan.head, "b" * 40)
        self.assertEqual(set(plan.paths), {RETURN_DOCK, MASTER_NEXT})

    def test_mother_verification_passes_for_exact_fixture_blobs(self):
        adapter = MotherAdapter(make_transport())
        plan = adapter.plan()
        result = adapter.verify(plan, plan.blobs)
        self.assertTrue(result.verified)
        self.assertEqual(result.reasons, ())

    def test_master_verification_passes_for_exact_fixture_blobs(self):
        adapter = MasterAdapter(make_transport())
        plan = adapter.plan()
        result = adapter.verify(plan, plan.blobs)
        self.assertTrue(result.verified)

    def test_main_head_movement_makes_snapshot_stale(self):
        transport = make_transport()
        adapter = MotherAdapter(transport)
        plan = adapter.plan()
        transport.heads[MOTHER_REPOSITORY] = "c" * 40
        result = adapter.verify(plan)
        self.assertFalse(result.verified)
        self.assertTrue(any("differs from the plan" in reason for reason in result.reasons))
        self.assertTrue(transport.calls)
        self.assertEqual(
            {ref for repo, _path, ref in transport.calls if repo == MOTHER_REPOSITORY},
            {plan.head},
        )

    def test_missing_anchor_is_a_controlled_error(self):
        transport = make_transport()
        del transport.blobs[MOTHER_REPOSITORY][MOTHER_NEXT]
        with self.assertRaises(SourceAdapterError):
            MotherAdapter(transport).plan()

    def test_transport_digest_must_match_raw_git_blob_bytes(self):
        transport = make_transport()
        transport.sha_overrides[(MASTER_REPOSITORY, RETURN_DOCK)] = "f" * 40
        with self.assertRaises(SourceAdapterError):
            MasterAdapter(transport).plan()

    def test_emitted_observations_never_claim_phase_execution_or_acceptance(self):
        adapter = MotherAdapter(make_transport())
        plan = adapter.plan()
        observation = adapter.emit_receipt(plan)
        self.assertTrue(observation.verified)
        self.assertEqual(observation.observation_type, "PRIVATE_REPLICA_ANCHOR_SNAPSHOT_ONLY")
        self.assertEqual(observation.phase_execution, "NOT_PERFORMED")
        self.assertFalse(observation.canonical_phase_receipt)
        self.assertEqual(observation.central_acceptance, "NOT_ACCEPTED")
        self.assertEqual(observation.sha256(), adapter.emit_receipt(plan).sha256())

    def test_adapter_has_no_write_method(self):
        self.assertFalse(hasattr(MotherAdapter(make_transport()), "write"))
        self.assertFalse(hasattr(MasterAdapter(make_transport()), "write"))


if __name__ == "__main__":
    unittest.main()
