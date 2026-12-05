import hashlib
import json
import unittest

from gpr_receiver_ack import (
    ACK_MARKER,
    CONNECTION_ID,
    MANIFEST_MARKER,
    ReceiverAckError,
    build_receiver_ack,
)


DESTINATION = "owner/destination-repository"
SOURCE_BLOB = "a" * 40
HEAD_SHA = "b" * 40
BASE_SHA = "c" * 40
PATH = "docs/sanitized-idea.md"


def make_event(direction="OUT", source_role=4, destination_role=3,
               payload_class="SANITIZED_IDEA", path=PATH):
    manifest = {
        "schema_version": 1,
        "connection_id": CONNECTION_ID,
        "task_id": "gpr-ack-test-001",
        "direction": direction,
        "payload_class": payload_class,
        "source_role": source_role,
        "source_sha": "d" * 40,
        "destination_role": destination_role,
        "destination_repo": DESTINATION,
        "destination_branch": "palang-gpr/" + direction.lower() + "/gpr-ack-test-001",
        "destination_head_sha": HEAD_SHA,
        "destination_base": "main",
        "destination_base_sha": BASE_SHA,
        "files": [{"path": path, "source_blob": SOURCE_BLOB}],
    }
    raw = json.dumps(manifest, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    body = "GPR proposal\n\n" + MANIFEST_MARKER + "\n" + raw
    return {
        "repository": {"full_name": DESTINATION},
        "pull_request": {
            "number": 17,
            "user": {"login": "ahmadnezhadhosseini64-cloud"},
            "body": body,
            "head": {
                "repo": {"full_name": DESTINATION},
                "ref": manifest["destination_branch"],
                "sha": HEAD_SHA,
            },
            "base": {"ref": "main", "sha": BASE_SHA},
        },
    }


class ReceiverAckTests(unittest.TestCase):
    def build(self, event, content=b"sanitized owner-approved idea"):
        return build_receiver_ack(
            event,
            blob_lookup=lambda path: SOURCE_BLOB,
            content_lookup=lambda path: content,
            changed_paths=[PATH],
            destination_role=event["pull_request"]["body"] and json.loads(
                event["pull_request"]["body"].split(MANIFEST_MARKER + "\n", 1)[1]
            )["destination_role"],
        )

    def test_out_adjacent_hop_returns_independent_ack_envelope(self):
        ack = self.build(make_event())
        self.assertEqual(ack["status"], "RECEIVER_ACKNOWLEDGED")
        self.assertEqual((ack["source_role"], ack["destination_role"]), (4, 3))
        self.assertEqual(ack["destination_pr"], 17)
        self.assertEqual(ack["files"], [{"path": PATH, "destination_blob": SOURCE_BLOB}])
        self.assertEqual(len(ack["manifest_sha256"]), 64)

    def test_in_adjacent_hop_is_supported(self):
        ack = self.build(make_event("IN", source_role=1, destination_role=2,
                                    payload_class="SANITIZED_EVIDENCE"))
        self.assertEqual((ack["source_role"], ack["destination_role"]), (1, 2))

    def test_non_adjacent_hop_is_rejected(self):
        event = make_event(source_role=4, destination_role=1)
        with self.assertRaisesRegex(ReceiverAckError, "NON_ADJACENT_REPOSITORY_HOP"):
            self.build(event)

    def test_non_owner_authored_pr_is_rejected(self):
        event = make_event()
        event["pull_request"]["user"]["login"] = "untrusted-contributor"
        with self.assertRaisesRegex(ReceiverAckError, "PR_AUTHOR_NOT_OWNER"):
            self.build(event)

    def test_private_payload_class_is_rejected(self):
        event = make_event(payload_class="RAW_OWNER_IN")
        with self.assertRaisesRegex(ReceiverAckError, "PAYLOAD_CLASS_NOT_ALLOWLISTED"):
            self.build(event)

    def test_destination_blob_must_match_source_blob(self):
        event = make_event()
        with self.assertRaisesRegex(ReceiverAckError, "DESTINATION_BLOB_SHA_MISMATCH"):
            build_receiver_ack(
                event,
                blob_lookup=lambda path: "f" * 40,
                content_lookup=lambda path: b"safe",
                changed_paths=[PATH],
                destination_role=3,
            )

    def test_unmanifested_extra_file_is_rejected(self):
        event = make_event()
        with self.assertRaisesRegex(ReceiverAckError, "CHANGED_PATH_SET_MISMATCH"):
            build_receiver_ack(
                event,
                blob_lookup=lambda path: SOURCE_BLOB,
                content_lookup=lambda path: b"safe",
                changed_paths=[PATH, "docs/extra.md"],
                destination_role=3,
            )

    def test_secret_content_is_rejected(self):
        event = make_event()
        with self.assertRaisesRegex(ReceiverAckError, "SECRET_PATTERN_DETECTED"):
            self.build(event, content=b"ACCESS_TOKEN=ghp_" + b"A" * 36)

    def test_private_paths_are_rejected(self):
        event = make_event(path="docs/rahm/private.md")
        with self.assertRaisesRegex(ReceiverAckError, "PRIVATE_OR_SECRET_PATH_FORBIDDEN"):
            self.build(event)


if __name__ == "__main__":
    unittest.main()
