import json
import unittest

from host2_pr_gate import CONNECTION_ID, HOST2_MARKER, Host2GateError, validate_host2_submission

BASE_REPO = "owner/palang-footprint-lab"
FORK_REPO = "independent-host/palang-footprint-lab"
TASK = "host2-test-001"
FILE = f"host2-contributions/{TASK}/proposal.md"
BLOB = "a" * 40
HEAD_SHA = "b" * 40
BASE_SHA = "c" * 40


def make_event(**overrides):
    manifest = {
        "schema_version": 1,
        "project_root": "POINT-0/GOLDEN",
        "queue": "NEXT-051",
        "connection_id": CONNECTION_ID,
        "task_id": TASK,
        "scope": "COPY3_LAB_ONLY",
        "summary": "A sanitized, bounded Host 2 proposal.",
        "files": [{"path": FILE, "source_blob": BLOB}],
        "tests": ["python -m unittest: PASS"],
        "evidence": ["exact head SHA and test output"],
        "limitations": ["No promotion or merge requested"],
        "promotion_request": "REVIEW_ONLY",
        "owner_approval": "NOT_GRANTED",
    }
    manifest.update(overrides)
    raw = json.dumps(manifest, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return {
        "repository": {"full_name": BASE_REPO},
        "pull_request": {
            "number": 7,
            "body": "Host 2 proposal\n\n" + HOST2_MARKER + "\n" + raw,
            "head": {
                "repo": {"full_name": FORK_REPO},
                "ref": "host2/" + TASK,
                "sha": HEAD_SHA,
            },
            "base": {"ref": "main", "sha": BASE_SHA},
        },
    }


def validate(event, content=b"Sanitized proposal only."):
    return validate_host2_submission(
        event,
        [FILE],
        blob_lookup=lambda path: BLOB,
        content_lookup=lambda path: content,
        authorized_task_ids={TASK},
    )


class Host2GateTests(unittest.TestCase):
    def test_valid_independent_fork_submission_passes_structural_gate(self):
        receipt = validate(make_event())
        self.assertEqual(receipt["status"], "HOST2_SUBMISSION_STRUCTURALLY_VALIDATED")
        self.assertEqual(receipt["queue"], "NEXT-051")
        self.assertFalse(receipt["automatic_merge"])
        self.assertFalse(receipt["private_access"])
        self.assertEqual(receipt["owner_approval"], "NOT_GRANTED")

    def test_same_repository_pr_is_not_an_independent_host(self):
        event = make_event()
        event["pull_request"]["head"]["repo"]["full_name"] = BASE_REPO
        with self.assertRaisesRegex(Host2GateError, "INDEPENDENT_FORK"):
            validate(event)

    def test_wrong_queue_is_rejected(self):
        with self.assertRaisesRegex(Host2GateError, "SOLE_QUEUE_MISMATCH"):
            validate(make_event(queue="NEXT-052"))

    def test_wrong_project_root_is_rejected(self):
        with self.assertRaisesRegex(Host2GateError, "PROJECT_ROOT_MISMATCH"):
            validate(make_event(project_root="PARALLEL-ROOT"))

    def test_host_cannot_claim_owner_approval(self):
        with self.assertRaisesRegex(Host2GateError, "CANNOT_ASSERT_OWNER_APPROVAL"):
            validate(make_event(owner_approval="APPROVED"))

    def test_host_cannot_request_automatic_promotion(self):
        with self.assertRaisesRegex(Host2GateError, "AUTOMATIC_PROMOTION"):
            validate(make_event(promotion_request="MERGE_NOW"))

    def test_files_must_stay_inside_task_sandbox(self):
        bad = make_event(files=[{"path": "README.md", "source_blob": BLOB}])
        with self.assertRaisesRegex(Host2GateError, "OUTSIDE_TASK_SANDBOX"):
            validate(bad)

    def test_unmanifested_extra_file_is_rejected(self):
        event = make_event()
        with self.assertRaisesRegex(Host2GateError, "CHANGED_PATH_SET_MISMATCH"):
            validate_host2_submission(
                event, [FILE, "host2-contributions/" + TASK + "/extra.md"],
                lambda path: BLOB, lambda path: b"safe",
                authorized_task_ids={TASK},
            )

    def test_secret_material_is_rejected(self):
        with self.assertRaisesRegex(Host2GateError, "SECRET_PATTERN_DETECTED"):
            validate(make_event(), content=b"ghp_" + b"A" * 40)

    def test_task_not_explicitly_authorized_by_owner_is_rejected(self):
        event = make_event(task_id="host2-unassigned-002")
        event["pull_request"]["head"]["ref"] = "host2/host2-unassigned-002"
        with self.assertRaisesRegex(Host2GateError, "TASK_NOT_OWNER_AUTHORIZED"):
            validate(event)

    def test_wrong_host2_branch_task_binding_is_rejected(self):
        event = make_event()
        event["pull_request"]["head"]["ref"] = "host2/another-task"
        with self.assertRaisesRegex(Host2GateError, "BRANCH_TASK_ID_MISMATCH"):
            validate(event)


if __name__ == "__main__":
    unittest.main()
