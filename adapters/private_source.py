"""Read-only source snapshot adapters for Mother and MASTER.

These adapters inspect the canonical .003 and NEXT-051 anchors at one immutable
Main SHA. They do not execute A/B/C, write files, use credentials, or create
canonical phase receipts.
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass
from typing import Any, Mapping, Protocol

from tools.palang_daily_replica.contract import REPOSITORY_ROLES

MOTHER_REPOSITORY = "ahmadnezhadhosseini64-cloud/future-ai-palang-footprint"
MASTER_REPOSITORY = "ahmadnezhadhosseini64-cloud/future-ai-palang-footprint-master"

RETURN_DOCK = "docs/0.0/anchors/PALANG-GOLDEN-FLOURISHING-OWNER-RETURN-DOCK-20261217-003.md"
MOTHER_NEXT = "docs/architecture/INTEGRATION-QUEUE/NEXT-051-TIME-ANCHOR.md"
MASTER_NEXT = "docs/architecture/CONTINUITY/NEXT-051-TIME-ANCHOR-SANITIZED.md"

SHA40_RE = re.compile(r"^[0-9a-f]{40}$")


class SourceAdapterError(ValueError):
    """Invalid or unsafe source snapshot or transport response."""


class ReadOnlyTransport(Protocol):
    def get_head(self, repo: str, ref: str = "main") -> str:
        """Return a full commit SHA for the requested default branch."""

    def get_blob(self, repo: str, path: str, ref: str) -> tuple[str, bytes]:
        """Return the Git blob SHA and raw content at the immutable commit ref."""


@dataclass(frozen=True)
class SnapshotPlan:
    role: str
    repository: str
    ref: str
    head: str
    paths: tuple[str, ...]
    blobs: Mapping[str, str]


@dataclass(frozen=True)
class SnapshotVerification:
    verified: bool
    role: str
    repository: str
    head: str
    reasons: tuple[str, ...]


@dataclass(frozen=True)
class SnapshotObservation:
    observation_type: str
    role: str
    repository: str
    ref: str
    source_head: str
    blobs: Mapping[str, str]
    verified: bool
    reasons: tuple[str, ...]
    phase_execution: str = "NOT_PERFORMED"
    canonical_phase_receipt: bool = False
    central_acceptance: str = "NOT_ACCEPTED"

    def to_dict(self) -> dict[str, Any]:
        value = asdict(self)
        value["blobs"] = dict(sorted(self.blobs.items()))
        value["reasons"] = list(self.reasons)
        return value

    def sha256(self) -> str:
        canonical = json.dumps(
            self.to_dict(), sort_keys=True, separators=(",", ":"), ensure_ascii=False
        )
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def git_blob_sha1(content: bytes) -> str:
    if not isinstance(content, bytes):
        raise SourceAdapterError("source content must be bytes")
    header = b"blob " + str(len(content)).encode("ascii") + b"\x00"
    return hashlib.sha1(header + content).hexdigest()


def _valid_sha(value: object) -> bool:
    return isinstance(value, str) and SHA40_RE.fullmatch(value) is not None


class _ReadOnlySourceAdapter:
    role: str
    repository: str
    paths: tuple[str, ...]
    ref = "main"

    def __init__(self, transport: ReadOnlyTransport) -> None:
        if not isinstance(self.repository, str) or self.repository not in REPOSITORY_ROLES:
            raise SourceAdapterError("repository is not registered in the shared receipt contract")
        if REPOSITORY_ROLES[self.repository] != self.role:
            raise SourceAdapterError("repository role does not match the adapter profile")
        if not self.paths or len(set(self.paths)) != len(self.paths):
            raise SourceAdapterError("adapter paths must be non-empty and unique")
        self.transport = transport

    def _read(self, path: str, head: str) -> str:
        blob_sha, content = self.transport.get_blob(self.repository, path, ref=head)
        if not isinstance(content, bytes):
            raise SourceAdapterError("transport returned non-bytes content: " + path)
        if not _valid_sha(blob_sha):
            raise SourceAdapterError("transport returned an invalid Git blob SHA: " + path)
        if git_blob_sha1(content) != blob_sha:
            raise SourceAdapterError("Git blob SHA does not match raw bytes: " + path)
        return blob_sha

    def plan(self) -> SnapshotPlan:
        head = self.transport.get_head(self.repository, self.ref)
        if not _valid_sha(head):
            raise SourceAdapterError("Main did not resolve to a full commit SHA")
        try:
            blobs = {path: self._read(path, head) for path in self.paths}
        except KeyError as exc:
            raise SourceAdapterError("required anchor file missing at pinned Main") from exc
        if self.transport.get_head(self.repository, self.ref) != head:
            raise SourceAdapterError("Main moved while the snapshot plan was being created")
        return SnapshotPlan(
            role=self.role,
            repository=self.repository,
            ref=self.ref,
            head=head,
            paths=self.paths,
            blobs=blobs,
        )

    def verify(
        self,
        plan: SnapshotPlan,
        expected_blobs: Mapping[str, str] | None = None,
    ) -> SnapshotVerification:
        reasons: list[str] = []
        if not isinstance(plan, SnapshotPlan):
            raise SourceAdapterError("verify requires an immutable SnapshotPlan")
        if (
            plan.role != self.role
            or plan.repository != self.repository
            or plan.ref != self.ref
            or plan.paths != self.paths
            or not _valid_sha(plan.head)
        ):
            raise SourceAdapterError("snapshot plan identity/profile is invalid")

        source = plan.blobs if expected_blobs is None else expected_blobs
        try:
            expected = dict(source)
        except (TypeError, ValueError):
            expected = {}
            reasons.append("expected blob map is malformed")

        if set(expected) != set(self.paths):
            reasons.append("expected blob map must contain exactly the role-specific anchor paths")
        if any(not _valid_sha(expected.get(path)) for path in self.paths):
            reasons.append("expected blob map contains a missing or malformed Git blob SHA")

        before = self.transport.get_head(self.repository, self.ref)
        if before != plan.head:
            reasons.append("current Main differs from the plan's pinned source SHA")

        for path in self.paths:
            try:
                actual = self._read(path, plan.head)
            except KeyError:
                reasons.append("required anchor file missing: " + path)
                continue
            except SourceAdapterError as exc:
                reasons.append(str(exc))
                continue
            if path in expected and actual != expected[path]:
                reasons.append("anchor blob differs from expected source at " + path)

        after = self.transport.get_head(self.repository, self.ref)
        if after != plan.head:
            reasons.append("Main moved during snapshot verification")

        return SnapshotVerification(
            verified=not reasons,
            role=self.role,
            repository=self.repository,
            head=plan.head,
            reasons=tuple(reasons),
        )

    def emit_receipt(
        self,
        plan: SnapshotPlan,
        expected_blobs: Mapping[str, str] | None = None,
    ) -> SnapshotObservation:
        result = self.verify(plan, expected_blobs)
        source = plan.blobs if expected_blobs is None else expected_blobs
        try:
            blobs = dict(source)
        except (TypeError, ValueError):
            blobs = {}
        return SnapshotObservation(
            observation_type="PRIVATE_REPLICA_ANCHOR_SNAPSHOT_ONLY",
            role=self.role,
            repository=self.repository,
            ref=self.ref,
            source_head=result.head,
            blobs=blobs,
            verified=result.verified,
            reasons=result.reasons,
        )


class MotherAdapter(_ReadOnlySourceAdapter):
    """Read-only snapshot of Mother .003 and NEXT-051. Writing is separate."""

    role = "MOTHER"
    repository = MOTHER_REPOSITORY
    paths = (RETURN_DOCK, MOTHER_NEXT)


class MasterAdapter(_ReadOnlySourceAdapter):
    """Read-only snapshot of MASTER .003 and its sanitized NEXT-051 mirror."""

    role = "MASTER"
    repository = MASTER_REPOSITORY
    paths = (RETURN_DOCK, MASTER_NEXT)
