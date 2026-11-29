import importlib.util
from pathlib import Path
import unittest

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "validate_host_paths.py"
SPEC = importlib.util.spec_from_file_location("validate_host_paths", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)

class Copy3PathScopeTests(unittest.TestCase):
    def test_allows_substantial_work_in_workspace(self):
        self.assertEqual(MODULE.validate([
            "workspace/src/engine.py",
            "workspace/tests/test_engine.py",
            "proposals/engine-change.md",
            "experiments/replay-case.json"
        ]), [])

    def test_rejects_copy2_or_private_lane_paths(self):
        self.assertTrue(MODULE.validate(["copy2/mission.json"]))

    def test_rejects_control_plane_changes(self):
        for path in [".github/workflows/ci.yml", "reference/snapshot.md",
                     "governance/GOVERNANCE.md", "schemas/evidence.json",
                     "scripts/validate_host_paths.py", "HOST-ENTRY.md"]:
            self.assertTrue(MODULE.validate([path]), path)

    def test_rejects_path_traversal(self):
        self.assertTrue(MODULE.validate(["workspace/../../.github/workflows/x.yml"]))

    def test_rejects_empty_or_duplicate_changes(self):
        self.assertTrue(MODULE.validate([]))
        self.assertTrue(MODULE.validate(["workspace/a.py","workspace/a.py"]))

if __name__ == "__main__":
    unittest.main(verbosity=2)
