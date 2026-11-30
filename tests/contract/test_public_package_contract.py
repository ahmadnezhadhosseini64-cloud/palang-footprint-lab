import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]

class PublicPackageContractTests(unittest.TestCase):
    def test_public_snapshot_manifest_is_sanitized(self):
        manifest = json.loads((ROOT / "reference" / "SNAPSHOT-MANIFEST.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["root_id"], "POINT-0/GOLDEN")
        self.assertEqual(manifest["sole_queue"], "NEXT-051")
        self.assertFalse(manifest["private_repository_access_required"])
        self.assertEqual(manifest["visibility_class"], "PUBLIC_SANITIZED")

    def test_identity_and_evidence_templates_are_valid_json(self):
        host = json.loads((ROOT / "templates" / "HOST-RECEIPT-TEMPLATE.json").read_text(encoding="utf-8"))
        evidence = json.loads((ROOT / "templates" / "EVIDENCE-RECEIPT-TEMPLATE.json").read_text(encoding="utf-8"))
        self.assertEqual(host["identity_status"], "DECLARED_NOT_AUTHENTICATED")
        self.assertFalse(host["work_started"])
        self.assertEqual(evidence["status"], "NOT_VERIFIED")

    def test_both_schemas_parse_and_require_provenance(self):
        host_schema = json.loads((ROOT / "schemas" / "host-receipt.schema.json").read_text(encoding="utf-8"))
        evidence_schema = json.loads((ROOT / "schemas" / "evidence-receipt.schema.json").read_text(encoding="utf-8"))
        self.assertIn("host_id", host_schema["required"])
        self.assertIn("commit_sha", evidence_schema["required"])
        self.assertIn("receipt_id", evidence_schema["required"])

    def test_public_pr_workflow_uses_repository_root_paths(self):
        workflow = (ROOT / ".github" / "workflows" / "copy3-proposal-validation.yml").read_text(encoding="utf-8")
        self.assertIn("Enforce path scope", workflow)
        self.assertIn("BOOTSTRAP_PR2_EXACT_ALLOWLIST=PASS", workflow)
        self.assertIn("reference/SNAPSHOT-MANIFEST.json", workflow)
        self.assertIn("schemas/host-receipt.schema.json", workflow)
        self.assertNotIn("PUBLIC-COPY3-STARTER/", workflow)

    def test_public_payload_has_no_private_repository_identifiers(self):
        text_suffixes = {".md", ".json", ".yml", ".yaml"}
        texts = [p.read_text(encoding="utf-8") for p in ROOT.rglob("*") if p.is_file() and p.suffix.lower() in text_suffixes]
        joined = "\n".join(texts).lower()
        self.assertNotIn("palang-footprint", joined)
        self.assertNotIn("rahm/", joined)
        self.assertNotIn("integration/pl-continuity", joined)

if __name__ == "__main__":
    unittest.main(verbosity=2)
