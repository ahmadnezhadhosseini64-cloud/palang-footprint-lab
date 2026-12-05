"""Copy3 candidate architecture and open-intake readiness tests.

These tests inspect this exact Copy3 proposal snapshot. They do not authenticate
contributors, grant access to PL, run production GPR, or promote into MAIN.
"""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"


class Copy3HostReadinessTests(unittest.TestCase):
    def setUp(self):
        self.root = (DOCS / "0.0/anchors/PALANG-ROOT-COMMON-OWNER-PL-BIRTH-20261202-001.md").read_text()
        self.iceberg = (DOCS / "architecture/BEHAVIOR-OBSERVATORY/PALANG-HUMAN-ICEBERG-MODEL-001.md").read_text()
        self.research = (DOCS / "architecture/RESEARCH-INTAKE/AI-HUMAN-INTERACTION-RESEARCH-WATCHLIST-001.md").read_text()
        self.intake = (DOCS / "architecture/COPY3-OPEN-PROPOSAL-INTAKE-AND-PALANG-FIRST-TRIAGE-001.md").read_text()

    def test_single_golden_root_and_queue_are_preserved(self):
        self.assertIn("POINT-0/GOLDEN", self.root)
        self.assertIn("CURRENT-145", self.root)
        self.assertIn("NEXT-051", self.root)
        self.assertIn("PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001", self.root)
        self.assertNotIn("NEXT-052", self.root)

    def test_copy3_is_open_for_proposals_without_pre_admission(self):
        self.assertIn("Any person or AI host may submit", self.intake)
        self.assertIn("Prior owner admission is not required", self.intake)
        self.assertIn("does not authenticate the submitter", self.intake)

    def test_copy3_submission_does_not_grant_private_pl_or_canonical_access(self):
        for phrase in ("private PL/RAHM", "MAIN/MASTER/Copy1/Copy2",
                       "expose secrets", "permission to merge"):
            self.assertIn(phrase, self.intake)

    def test_palang_yar_is_first_pass_triage_owner(self):
        self.assertIn("Palang Yaar, not the submitter", self.intake)
        for label in ("GOOD_CANDIDATE", "BAD_OR_UNSAFE", "NOT_DOABLE_YET", "DUPLICATE", "UNKNOWN"):
            self.assertIn(label, self.intake)

    def test_bad_and_unknown_proposals_are_preserved(self):
        self.assertIn("negative/adversarial test", self.intake)
        self.assertIn("adversarial or negative tests", self.intake)
        self.assertIn("OPEN hypothesis", self.intake)
        self.assertIn("do not silently discard", self.intake.lower())

    def test_each_new_pr_head_requires_fresh_audit(self):
        self.assertIn("every new exact PR head SHA", self.intake)
        self.assertIn("Any PR update or changed head SHA requires fresh audit", self.intake)

    def test_two_sided_iceberg_model_is_present(self):
        for phrase in ("Human iceberg", "AI / Palang iceberg", "context", "intent", "emotion"):
            self.assertIn(phrase, self.iceberg)
        self.assertIn("OBSERVED", self.iceberg)
        self.assertIn("UNKNOWN", self.iceberg)

    def test_research_feed_is_evidence_tiered_and_open(self):
        self.assertIn("Evidence tiers", self.research)
        self.assertIn("Official technical documentation", self.research)
        self.assertIn("Peer-reviewed research", self.research)
        self.assertIn("NOT YET VERIFIED", self.research)

    def test_off_does_not_stop_local_thinking_or_tests(self):
        for phrase in ("local isolated PL tests", "scenario", "research", "OFF"):
            self.assertIn(phrase, self.intake)
        self.assertIn("live Publisher Effect", self.intake)

    def test_canonical_promotion_remains_owner_only(self):
        self.assertIn("The owner alone decides", self.intake)
        self.assertIn("No Copy3 PR, host or workflow self-merges", self.intake)

    def test_candidate_docs_are_distinct_from_live_host_proof(self):
        self.assertIn("NOT VERIFIED", self.intake)
        self.assertIn("Live webhook", self.intake)
        self.assertIn("independent fork-host workflow", self.intake)


if __name__ == "__main__":
    unittest.main(verbosity=2)
