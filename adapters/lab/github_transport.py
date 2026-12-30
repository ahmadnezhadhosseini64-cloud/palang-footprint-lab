"""Narrow read-only GitHub Contents transport for the public LAB adapter.

Only the fixed public LAB repository and read endpoints are permitted. The
transport is injected into LabAdapter; the adapter itself knows no network/API.
"""
from __future__ import annotations

import base64
import json
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

from adapters.lab.adapter import AdapterError, LAB_REPOSITORY, _valid_sha


class GitHubReadOnlyTransport:
    """Read only exact Main refs and file blobs from the public LAB repository."""

    _API_ROOT = "https://api.github.com"
    _TIMEOUT_SECONDS = 15

    def __init__(self, token: str | None = None) -> None:
        if token is not None and (not isinstance(token, str) or not token.strip()):
            raise AdapterError("GitHub token, when provided, must be a non-empty string")
        self._token = token

    def _get_json(self, url: str) -> dict:
        headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "Palang-ReadOnly-LAB-Adapter",
        }
        if self._token:
            headers["Authorization"] = "Bearer " + self._token
        request = Request(url, headers=headers, method="GET")
        try:
            with urlopen(request, timeout=self._TIMEOUT_SECONDS) as response:
                raw = response.read(2 * 1024 * 1024 + 1)
        except HTTPError as exc:
            raise AdapterError(f"GitHub read API returned HTTP {exc.code}") from exc
        except (URLError, TimeoutError, OSError) as exc:
            raise AdapterError("GitHub read API request failed") from exc
        if len(raw) > 2 * 1024 * 1024:
            raise AdapterError("GitHub read API response exceeds the 2 MiB safety limit")
        try:
            value = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise AdapterError("GitHub read API returned invalid JSON") from exc
        if not isinstance(value, dict):
            raise AdapterError("GitHub read API returned a non-object response")
        return value

    def get_head(self, repo: str, ref: str = "main") -> str:
        if repo != LAB_REPOSITORY or ref != "main":
            raise AdapterError("transport is restricted to the public LAB main branch")
        url = f"{self._API_ROOT}/repos/{LAB_REPOSITORY}/commits/main"
        response = self._get_json(url)
        head = response.get("sha")
        if not _valid_sha(head):
            raise AdapterError("GitHub did not return a full commit SHA for LAB main")
        return head

    def get_blob(self, repo: str, path: str, ref: str) -> tuple[str, bytes]:
        if repo != LAB_REPOSITORY:
            raise AdapterError("transport is restricted to the public LAB repository")
        if not _valid_sha(ref):
            raise AdapterError("blob reads must use a full immutable commit SHA")
        if not isinstance(path, str) or not path or path.startswith("/") or ".." in path.split("/"):
            raise AdapterError("invalid repository file path")
        encoded_path = "/".join(quote(part, safe="") for part in path.split("/"))
        url = f"{self._API_ROOT}/repos/{LAB_REPOSITORY}/contents/{encoded_path}?ref={ref}"
        response = self._get_json(url)
        if response.get("type") != "file" or response.get("encoding") != "base64":
            raise AdapterError("GitHub Contents API did not return a base64 file object")
        blob_sha = response.get("sha")
        encoded = response.get("content")
        if not _valid_sha(blob_sha) or not isinstance(encoded, str):
            raise AdapterError("GitHub Contents API returned malformed blob metadata")
        try:
            content = base64.b64decode("".join(encoded.split()), validate=True)
        except (ValueError, TypeError) as exc:
            raise AdapterError("GitHub Contents API returned invalid base64 content") from exc
        return blob_sha, content
