import unittest

from evaluations.research_observatory.source_monitor import (
    _repo_slug,
    as_markdown,
    inspect_source,
    observe,
)

SOURCE = {
    "id": "opentelemetry-python",
    "name": "OpenTelemetry Python",
    "repository": "https://github.com/open-telemetry/opentelemetry-python",
    "license": {"spdx": "Apache-2.0"},
    "code_or_data_copied": False,
    "upstream_watch": {
        "default_branch": "main",
        "reviewed_tree_sha": "tree-1",
        "license_file_blobs": {"LICENSE": "license-1"},
        "watch_context_blobs": {"README.md": "readme-1"},
    },
}


def fake_api(*, tree_sha="tree-1", license_sha="license-1", readme_sha="readme-1", truncated=False):
    calls = []

    def get_json(url):
        calls.append(url)
        if url.endswith("/branches/main"):
            return {"commit": {"sha": "commit-1"}}
        if url.endswith("/git/commits/commit-1"):
            return {"tree": {"sha": tree_sha}}
        if url.endswith(f"/git/trees/{tree_sha}?recursive=1"):
            return {
                "sha": tree_sha,
                "truncated": truncated,
                "tree": [
                    {"type": "blob", "path": "LICENSE", "sha": license_sha},
                    {"type": "blob", "path": "README.md", "sha": readme_sha},
                ],
            }
        raise AssertionError(f"unexpected GitHub API URL: {url}")

    return get_json, calls


class ResearchObservatorySourceMonitorTests(unittest.TestCase):
    def test_repository_slug_rejects_non_github_and_non_repository_urls(self):
        self.assertEqual(_repo_slug(SOURCE["repository"]), "open-telemetry/opentelemetry-python")
        with self.assertRaisesRegex(ValueError, "github.com"):
            _repo_slug("https://example.com/owner/repo")
        with self.assertRaisesRegex(ValueError, "owner/name"):
            _repo_slug("https://github.com/owner/repo/issues/1")

    def test_branch_commit_tree_resolution_uses_exact_tree_sha(self):
        get_json, calls = fake_api()
        result = inspect_source(SOURCE, get_json)
        self.assertEqual(result["status"], "UNCHANGED")
        self.assertEqual(result["observed_commit_sha"], "commit-1")
        self.assertEqual(result["observed_tree_sha"], "tree-1")
        self.assertIn("/branches/main", calls[0])
        self.assertIn("/git/commits/commit-1", calls[1])
        self.assertTrue(calls[2].endswith("/git/trees/tree-1?recursive=1"))

    def test_license_change_requires_license_review(self):
        get_json, _ = fake_api(license_sha="license-2")
        result = inspect_source(SOURCE, get_json)
        self.assertEqual(result["status"], "LICENSE_REVIEW_REQUIRED")
        self.assertEqual(result["decision"], "REVIEW_REQUIRED")

    def test_context_change_requires_source_review(self):
        get_json, _ = fake_api(readme_sha="readme-2")
        result = inspect_source(SOURCE, get_json)
        self.assertEqual(result["status"], "SOURCE_REVIEW_REQUIRED")

    def test_truncated_tree_is_never_reported_unchanged(self):
        get_json, _ = fake_api(truncated=True)
        result = inspect_source(SOURCE, get_json)
        self.assertEqual(result["status"], "INCOMPLETE")
        self.assertEqual(result["reason"], "GITHUB_TREE_TRUNCATED")

    def test_missing_required_license_file_is_incomplete(self):
        get_json, _ = fake_api()
        def missing_license(url):
            data = get_json(url)
            if "/git/trees/" in url:
                data["tree"] = [row for row in data["tree"] if row["path"] != "LICENSE"]
            return data
        result = inspect_source(SOURCE, missing_license)
        self.assertEqual(result["status"], "INCOMPLETE")
        self.assertEqual(result["reason"], "REQUIRED_LICENCE_FILE_MISSING")

    def test_observation_is_read_only_and_markdown_reports_timestamp(self):
        get_json, _ = fake_api()
        report = observe(
            {"schema": "palang.research-observatory.sources.v1", "sources": [SOURCE]},
            get_json,
        )
        self.assertEqual(report["mode"], "READ_ONLY")
        self.assertEqual(report["source_count"], 1)
        self.assertTrue(report["observed_at_utc"].endswith("Z"))
        rendered = as_markdown(report)
        self.assertIn("Observed at (UTC)", rendered)
        self.assertIn("Current commit SHA", rendered)


if __name__ == "__main__":
    unittest.main(verbosity=2)
