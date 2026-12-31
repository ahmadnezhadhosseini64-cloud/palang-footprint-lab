import json
import unittest
from pathlib import Path

MANIFEST = Path(__file__).parents[1] / "evaluations" / "research_observatory" / "sources.json"
REQUIRED = {"opentelemetry-python", "inspect-ai", "agentbench", "langfuse", "transect"}


class ResearchObservatorySourceRegistryTests(unittest.TestCase):
    def test_all_four_sources_have_license_capability_limits_and_decision(self):
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(data["schema"], "palang.research-observatory.sources.v1")
        sources = {row["id"]: row for row in data["sources"]}
        self.assertEqual(set(sources), REQUIRED)
        for source in sources.values():
            for key in ("repository", "license", "adaptable_capability", "limitations", "palang_compatibility_test", "engineering_decision"):
                self.assertTrue(source.get(key), f"{source['id']} missing {key}")
            self.assertTrue(source["license"].get("spdx"))
            self.assertTrue(source["license"].get("conditions"))
            self.assertFalse(source["code_or_data_copied"])

    def test_agentbench_subdatasets_are_not_assumed_to_share_repo_license(self):
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        source = next(row for row in data["sources"] if row["id"] == "agentbench")
        self.assertIn("separate terms", source["license"]["scope"])
        self.assertIn("separately", source["engineering_decision"])


    def test_transect_requires_both_project_and_vendored_notices_and_synthetic_only_use(self):
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        source = next(row for row in data["sources"] if row["id"] == "transect")
        self.assertIn("LICENSES/inspect-scout-MIT.txt", source["license"]["verified_files"])
        self.assertFalse(source["code_or_data_copied"])
        limitations = " ".join(source["limitations"]).lower()
        self.assertIn("prompt", limitations)
        self.assertIn("not anonymized", limitations)
        decision = source["engineering_decision"].lower()
        self.assertIn("synthetic", decision)
        self.assertIn("do not install", decision)

    def test_langfuse_ee_is_not_misclassified_as_mit(self):
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        source = next(row for row in data["sources"] if row["id"] == "langfuse")
        self.assertIn("separate enterprise license", source["license"]["spdx"])
        self.assertIn("ee/", source["license"]["conditions"][1])


if __name__ == "__main__":
    unittest.main()
