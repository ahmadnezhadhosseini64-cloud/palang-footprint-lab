"""Negative and positive policy tests for the DRY_RUN Mother writer."""
from __future__ import annotations

import unittest

from writer.mother_writer import (
    ALLOWED_PREFIX,
    MAX_BYTES,
    MOTHER_REPOSITORY,
    MotherWriter,
    WriterNotReady,
    WriterRejection,
    WriteRequest,
    validate_request,
)

BASE_SHA = "a" * 40
GOOD = WriteRequest(
    path=ALLOWED_PREFIX + "NT-20261231-0003.md",
    content=b"# NT-20261231-0003\nBounded synthetic fixture.\n",
    changed_files=1,
)


class MotherWriterPolicyTests(unittest.TestCase):
    def test_valid_request_prepares_mother_only_dry_run_plan(self):
        writer = MotherWriter()
        plan = writer.prepare(GOOD, base_sha=BASE_SHA)
        self.assertEqual(writer.mode, "DRY_RUN")
        self.assertEqual(plan.repository, MOTHER_REPOSITORY)
        self.assertEqual(plan.path, GOOD.path)
        self.assertEqual(plan.base_sha, BASE_SHA)
        self.assertEqual(plan.content_bytes, len(GOOD.content))
        self.assertEqual(plan.changed_files, 1)

    def test_path_outside_approved_directory_is_rejected(self):
        bad = WriteRequest("docs/other/NT-20261231-0003.md", b"x")
        with self.assertRaises(WriterRejection):
            validate_request(bad)

    def test_parent_traversal_is_rejected(self):
        bad = WriteRequest(ALLOWED_PREFIX + "../escape/NT-20261231-0003.md", b"x")
        with self.assertRaises(WriterRejection):
            validate_request(bad)

    def test_absolute_and_backslash_paths_are_rejected(self):
        for path in (
            "/docs/0.0/anchors/return-dock-observations/NT-20261231-0003.md",
            ALLOWED_PREFIX + r"..\NT-20261231-0003.md",
        ):
            with self.subTest(path=path), self.assertRaises(WriterRejection):
                validate_request(WriteRequest(path, b"x"))

    def test_nested_subdirectory_is_rejected(self):
        bad = WriteRequest(ALLOWED_PREFIX + "nested/NT-20261231-0003.md", b"x")
        with self.assertRaises(WriterRejection):
            validate_request(bad)

    def test_filename_must_be_nt_markdown(self):
        for filename in ("notes.md", "NT-20261231-0003.txt", "NT-.md", "NT-20261231-0003"):
            with self.subTest(filename=filename), self.assertRaises(WriterRejection):
                validate_request(WriteRequest(ALLOWED_PREFIX + filename, b"x"))

    def test_size_over_limit_is_rejected(self):
        big = b"x" * (MAX_BYTES + 1)
        with self.assertRaises(WriterRejection):
            validate_request(WriteRequest(GOOD.path, big))

    def test_nul_and_non_utf8_content_are_rejected(self):
        for content in (b"x\x00y", b"\xff"):
            with self.subTest(content=content), self.assertRaises(WriterRejection):
                validate_request(WriteRequest(GOOD.path, content))

    def test_empty_content_is_rejected(self):
        with self.assertRaises(WriterRejection):
            validate_request(WriteRequest(GOOD.path, b""))

    def test_multiple_file_pr_is_rejected(self):
        with self.assertRaises(WriterRejection):
            validate_request(WriteRequest(GOOD.path, GOOD.content, changed_files=2))

    def test_bool_is_not_accepted_as_file_count(self):
        with self.assertRaises(WriterRejection):
            validate_request(WriteRequest(GOOD.path, GOOD.content, changed_files=True))

    def test_bad_base_sha_is_rejected(self):
        with self.assertRaises(WriterRejection):
            MotherWriter().prepare(GOOD, base_sha="not-a-commit")

    def test_apply_is_blocked_until_app_transport_is_verified(self):
        writer = MotherWriter()
        plan = writer.prepare(GOOD, base_sha=BASE_SHA)
        with self.assertRaises(WriterNotReady):
            writer.apply(plan)


if __name__ == "__main__":
    unittest.main()
