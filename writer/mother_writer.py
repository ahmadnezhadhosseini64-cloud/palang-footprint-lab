"""Bounded Mother write planner.

This is intentionally DRY_RUN only. A production transport is not implemented
until a Mother-only GitHub App installation is independently verified.
No token is imported, read, created, logged, or accepted by this module.
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from pathlib import PurePosixPath

MOTHER_REPOSITORY = "ahmadnezhadhosseini64-cloud/future-ai-palang-footprint"
ALLOWED_DIRECTORY = "docs/0.0/anchors/return-dock-observations"
ALLOWED_PREFIX = ALLOWED_DIRECTORY + "/"
MAX_BYTES = 64 * 1024
_FILENAME = re.compile(r"^NT-[A-Za-z0-9][A-Za-z0-9._-]*\.md$")
_SHA40 = re.compile(r"^[0-9a-f]{40}$")


class WriterRejection(ValueError):
    """A write request violates the bounded Mother path/content policy."""


class WriterNotReady(RuntimeError):
    """The production GitHub-App transport is not installed or verified."""


@dataclass(frozen=True)
class WriteRequest:
    path: str
    content: bytes
    changed_files: int = 1


@dataclass(frozen=True)
class WritePlan:
    repository: str
    path: str
    base_sha: str
    content_sha256: str
    content_bytes: int
    changed_files: int
    mode: str = "DRY_RUN"


def validate_request(request: WriteRequest) -> None:
    if not isinstance(request, WriteRequest):
        raise WriterRejection("request must be a WriteRequest")
    if not isinstance(request.path, str) or not request.path:
        raise WriterRejection("path must be a non-empty string")
    if "\x00" in request.path or "\\" in request.path:
        raise WriterRejection("NUL and backslash path characters are forbidden")

    path = PurePosixPath(request.path)
    if path.is_absolute() or path.as_posix() != request.path:
        raise WriterRejection("path must be canonical and relative")
    if any(part in {"", ".", ".."} for part in request.path.split("/")):
        raise WriterRejection("path traversal or empty path segment is forbidden")
    if path.parent.as_posix() != ALLOWED_DIRECTORY:
        raise WriterRejection("path must be directly inside the approved Mother observation directory")

    filename = path.name
    if not _FILENAME.fullmatch(filename):
        raise WriterRejection("filename must match NT-*.md")

    if not isinstance(request.content, bytes):
        raise WriterRejection("content must be immutable bytes")
    if not request.content:
        raise WriterRejection("empty content is forbidden")
    if len(request.content) > MAX_BYTES:
        raise WriterRejection("content exceeds the 65536-byte limit")
    if b"\x00" in request.content:
        raise WriterRejection("binary content is forbidden")
    try:
        request.content.decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        raise WriterRejection("content must be valid UTF-8") from exc

    if (
        not isinstance(request.changed_files, int)
        or isinstance(request.changed_files, bool)
        or request.changed_files != 1
    ):
        raise WriterRejection("a Mother writer PR must contain exactly one file")


class MotherWriter:
    """Prepare a bounded one-file plan; never writes in this version."""

    mode = "DRY_RUN"

    def prepare(self, request: WriteRequest, *, base_sha: str) -> WritePlan:
        validate_request(request)
        if not isinstance(base_sha, str) or not _SHA40.fullmatch(base_sha):
            raise WriterRejection("base_sha must be the exact 40-character Mother Main commit")
        return WritePlan(
            repository=MOTHER_REPOSITORY,
            path=request.path,
            base_sha=base_sha,
            content_sha256=hashlib.sha256(request.content).hexdigest(),
            content_bytes=len(request.content),
            changed_files=request.changed_files,
        )

    def apply(self, plan: WritePlan) -> None:
        if not isinstance(plan, WritePlan):
            raise WriterRejection("apply requires a WritePlan")
        raise WriterNotReady(
            "DRY_RUN only: install and verify the Mother-only GitHub App "
            "with Contents: Read and write before enabling a production transport"
        )
