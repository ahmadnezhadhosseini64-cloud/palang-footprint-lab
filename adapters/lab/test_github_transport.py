"""No-network boundary tests for the read-only GitHub transport."""
from __future__ import annotations

import unittest
from unittest.mock import patch

from adapters.lab.adapter import AdapterError, LAB_REPOSITORY
from adapters.lab.github_transport import GitHubReadOnlyTransport


class Response:
    def __init__(self, value: bytes) -> None:
        self.value = value

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self, size=-1):
        return self.value[:size]


class GitHubTransportBoundaryTests(unittest.TestCase):
    def test_head_is_read_from_fixed_lab_main(self):
        payload = b'{"sha":"' + b"a" * 40 + b'"}'
        transport = GitHubReadOnlyTransport(token="synthetic-test-token")
        with patch("adapters.lab.github_transport.urlopen", return_value=Response(payload)) as open_url:
            head = transport.get_head(LAB_REPOSITORY, "main")
        self.assertEqual(head, "a" * 40)
        request = open_url.call_args.args[0]
        self.assertEqual(request.method, "GET")
        self.assertTrue(request.full_url.endswith("/repos/" + LAB_REPOSITORY + "/commits/main"))
        self.assertNotIn("synthetic-test-token", request.full_url)

    def test_live_main_check_is_importable_as_package(self):
        from adapters.lab.live_main_check import main
        self.assertTrue(callable(main))

    def test_other_repository_and_non_main_ref_are_rejected(self):
        transport = GitHubReadOnlyTransport()
        with self.assertRaises(AdapterError):
            transport.get_head("example/other", "main")
        with self.assertRaises(AdapterError):
            transport.get_head(LAB_REPOSITORY, "feature")

    def test_blob_read_requires_immutable_sha_and_fixed_repository(self):
        transport = GitHubReadOnlyTransport()
        with self.assertRaises(AdapterError):
            transport.get_blob(LAB_REPOSITORY, "README.md", "main")
        with self.assertRaises(AdapterError):
            transport.get_blob("example/other", "README.md", "a" * 40)

    def test_blob_path_traversal_is_rejected(self):
        transport = GitHubReadOnlyTransport()
        with self.assertRaises(AdapterError):
            transport.get_blob(LAB_REPOSITORY, "../secret", "a" * 40)


if __name__ == "__main__":
    unittest.main()
