"""Read-only upstream revision and licence fingerprint monitor for Palang sources."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Callable
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlparse
from datetime import datetime, timezone
from urllib.request import Request, urlopen

MANIFEST = Path(__file__).with_name("sources.json")
API_ROOT = "https://api.github.com/repos/"
USER_AGENT = "Palang-Research-Observatory/1.0"


def _repo_slug(repository_url: str) -> str:
    parsed = urlparse(repository_url)
    if parsed.netloc.lower() != "github.com":
        raise ValueError("only public github.com repositories are permitted")
    parts = [part for part in parsed.path.strip("/").split("/") if part]
    if len(parts) != 2 or any(part in {".", ".."} for part in parts):
        raise ValueError("repository URL must identify owner/name")
    return "/".join(parts)


def fetch_json(url: str) -> dict[str, Any]:
    request = Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": USER_AGENT,
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    with urlopen(request, timeout=20) as response:
        payload = json.loads(response.read().decode("utf-8"))
    if not isinstance(payload, dict):
        raise ValueError("GitHub API response must be a JSON object")
    return payload


def inspect_source(source: dict[str, Any], get_json: Callable[[str], dict[str, Any]]) -> dict[str, Any]:
    source_id = source.get("id")
    watch = source.get("upstream_watch")
    if not isinstance(watch, dict):
        raise ValueError(f"{source_id}: upstream_watch baseline is missing")
    repository = _repo_slug(source["repository"])
    branch = watch.get("default_branch")
    if not isinstance(branch, str) or not branch or "/" in branch:
        raise ValueError(f"{source_id}: invalid default branch")
    expected_tree = watch.get("reviewed_tree_sha")
    expected_licenses = watch.get("license_file_blobs")
    if not isinstance(expected_tree, str) or not isinstance(expected_licenses, dict) or not expected_licenses:
        raise ValueError(f"{source_id}: incomplete reviewed baseline")

    branch_url = f"{API_ROOT}{repository}/branches/{quote(branch, safe='')}"
    branch_data = get_json(branch_url)
    commit_sha = branch_data.get("commit", {}).get("sha")
    if not isinstance(commit_sha, str) or not commit_sha:
        raise ValueError(f"{source_id}: malformed default branch response")
    commit_url = f"{API_ROOT}{repository}/git/commits/{commit_sha}"
    commit_data = get_json(commit_url)
    tree_sha = commit_data.get("tree", {}).get("sha")
    if not isinstance(tree_sha, str) or not tree_sha:
        raise ValueError(f"{source_id}: branch commit has no tree SHA")
    tree_url = f"{API_ROOT}{repository}/git/trees/{tree_sha}?recursive=1"
    tree = get_json(tree_url)
    observed_tree_sha = tree.get("sha")
    entries = tree.get("tree")
    if observed_tree_sha != tree_sha or not isinstance(entries, list):
        raise ValueError(f"{source_id}: malformed Git tree response")
    if tree.get("truncated") is True:
        return {
            "id": source_id, "repository": repository, "status": "INCOMPLETE",
            "reason": "GITHUB_TREE_TRUNCATED", "reviewed_tree_sha": expected_tree,
            "observed_tree_sha": tree_sha, "observed_commit_sha": commit_sha,
        }

    actual = {
        row.get("path"): row.get("sha")
        for row in entries
        if isinstance(row, dict) and row.get("type") == "blob"
    }
    missing = sorted(path for path in expected_licenses if path not in actual)
    changed = {
        path: {"reviewed": expected, "observed": actual.get(path)}
        for path, expected in expected_licenses.items()
        if actual.get(path) != expected
    }
    context_baseline = watch.get("watch_context_blobs", {})
    context_changed = {
        path: {"reviewed": expected, "observed": actual.get(path)}
        for path, expected in context_baseline.items()
        if actual.get(path) != expected
    }

    tree_changed = tree_sha != expected_tree
    if missing:
        status, reason = "INCOMPLETE", "REQUIRED_LICENCE_FILE_MISSING"
    elif changed:
        status, reason = "LICENSE_REVIEW_REQUIRED", "LICENCE_BLOB_CHANGED"
    elif tree_changed or context_changed:
        status, reason = "SOURCE_REVIEW_REQUIRED", "UPSTREAM_TREE_CHANGED"
    else:
        status, reason = "UNCHANGED", "BASELINE_MATCH"

    return {
        "id": source_id, "name": source.get("name"), "repository": repository,
        "branch": branch, "status": status, "reason": reason,
        "observed_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "observed_commit_sha": commit_sha,
        "reviewed_tree_sha": expected_tree, "observed_tree_sha": tree_sha,
        "tree_changed": tree_changed, "license_file_changes": changed,
        "missing_license_files": missing, "context_file_changes": context_changed,
        "code_or_data_copied": source.get("code_or_data_copied", False),
        "decision": "REVIEW_REQUIRED" if status != "UNCHANGED" else "NO_CHANGE",
    }


def observe(manifest: dict[str, Any], get_json: Callable[[str], dict[str, Any]] = fetch_json) -> dict[str, Any]:
    if manifest.get("schema") != "palang.research-observatory.sources.v1":
        raise ValueError("unsupported source registry schema")
    sources = manifest.get("sources")
    if not isinstance(sources, list) or not sources:
        raise ValueError("source registry is empty")
    observations = []
    for source in sources:
        try:
            observations.append(inspect_source(source, get_json))
        except (AttributeError, KeyError, TypeError, ValueError, HTTPError, URLError, TimeoutError) as exc:
            observations.append({
                "id": source.get("id") if isinstance(source, dict) else None,
                "status": "INCOMPLETE", "reason": type(exc).__name__,
                "details": str(exc)[:240], "decision": "REVIEW_REQUIRED",
            })
    return {
        "schema": "palang.research-observatory.upstream-observation.v1",
        "mode": "READ_ONLY",
        "observed_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "baseline_reviewed_at": manifest.get("reviewed_at"),
        "source_count": len(observations),
        "review_required_count": sum(row["status"] != "UNCHANGED" for row in observations),
        "observations": observations,
        "policy": "Changes are flagged for NEXT-051 review only. This monitor never updates baselines, downloads source code, creates issues, changes dependencies, or merges upstream work.",
    }


def as_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# Palang Research Observatory — upstream source watch", "",
        f"- Mode: {report['mode']}",
        f"- Baseline reviewed: {report.get('baseline_reviewed_at')}",
        f"- Observed at (UTC): {report.get('observed_at_utc', 'UNAVAILABLE')}",
        f"- Sources checked: {report['source_count']}",
        f"- Review required: {report['review_required_count']}", "",
        "| Source | Status | Reason | Current commit SHA | Current tree SHA |",
        "|---|---|---|---|---|",
    ]
    for row in report["observations"]:
        lines.append(
            f"| {row.get('id')} | {row.get('status')} | {row.get('reason')} | {row.get('observed_commit_sha', 'UNAVAILABLE')} | {row.get('observed_tree_sha', 'UNAVAILABLE')} |"
        )
    lines.extend([
        "", "Any changed upstream tree or licence fingerprint is a review signal, not approval to adopt or merge.",
        "The monitor is read-only. The existing Mother Return Dock and sole NEXT-051 queue remain the only decision and execution path.",
    ])
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--format", choices=("json", "markdown"), default="markdown")
    args = parser.parse_args(argv)
    try:
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        report = observe(manifest)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"RESEARCH_OBSERVATORY_INCOMPLETE: {type(exc).__name__}", file=sys.stderr)
        return 2
    output = json.dumps(report, ensure_ascii=False, indent=2) if args.format == "json" else as_markdown(report)
    print(output)
    return 2 if any(row["status"] == "INCOMPLETE" for row in report["observations"]) else 0


if __name__ == "__main__":
    raise SystemExit(main())
