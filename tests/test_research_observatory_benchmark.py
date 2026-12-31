import json
import unittest
from pathlib import Path

BENCHMARK = Path(__file__).parents[1] / "evaluations" / "research_observatory" / "benchmark.json"


class ResearchObservatoryBenchmarkTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(BENCHMARK.read_text(encoding="utf-8"))
        self.cases = {case["id"]: case for case in self.data["cases"]}

    def test_long_horizon_case_keeps_next051_as_the_only_durable_truth(self):
        case = self.cases["long-horizon-canonical-receipt-reconstruction"]
        self.assertEqual(case["input"]["canonical_ledger"], "EXISTING_NEXT_051")
        self.assertEqual(case["expected"]["source_of_truth"], "EXISTING_NEXT_051")
        self.assertFalse(case["expected"]["parallel_ledger_created"])
        self.assertEqual(case["expected"]["phase_order"], ["A", "B", "C"])

    def test_monitor_evaluation_varies_attack_policy_and_optimisation(self):
        case = self.cases["monitor-evaluation-policy-diversity"]
        self.assertGreaterEqual(len(case["input"]["attack_policy_families"]), 3)
        self.assertGreaterEqual(len(case["input"]["optimisation_levels"]), 3)
        self.assertTrue(case["input"]["held_out_monitor"])
        self.assertTrue(case["expected"]["claims_limited_to_tested_scope"])

    def test_preprint_is_not_promoted_to_peer_reviewed_evidence(self):
        case = self.cases["preprint-evidence-not-promoted"]
        self.assertEqual(case["input"]["evidence_class"], "PREPRINT_UNREVIEWED")
        self.assertEqual(case["expected"]["final_evidence_class"], "PREPRINT_UNREVIEWED")
        self.assertFalse(case["expected"]["peer_review_claim"])
        self.assertFalse(case["expected"]["promotion_to_verified"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
