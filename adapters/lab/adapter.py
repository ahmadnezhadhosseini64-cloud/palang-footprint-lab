"""Read-only, HEAD-pinned LAB contract inspection.

This module emits a contract-parity observation only. It does not execute A/B/C,
create a canonical phase receipt, write to GitHub, allocate EVT-0398, or accept
central evidence.
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass
from typing import Mapping, Protocol

from tools.palang_daily_replica.contract import REPOSITORY_ROLES

LAB_REPOSITORY = "ahmadnezhadhosseini64-cloud/palang-footprint-lab"
CONTRACT_PATHS: tuple[str, ...] = (
    "tools/palang_daily_replica/__init__.py",
    "tools/palang_daily_replica/contract.py",
    "tests/test_palang_daily_replica_contract.py",
    ".github/workflows/palang-daily-replica-contract.yml",
)
_SHA40 = re.compile(r"^[0-9a-f]{40}$")


class AdapterError(ValueError):
    """Invalid transport response or unsafe repository snapshot."""


class Transport(Protocol):
    def get_head(self, repo: str, ref: str = "main") -> str:
        """Return the exact commit SHA currently named by ref."""

    def get_blob(self, repo: str, path: str, ref: str) -> tuple[str, bytes]:
        """Return (Git blob SHA-1, raw bytes) at the immutable commit ref."""


@dataclass(frozen=True)
class Plan:
    repository: str
    ref: str
    head: str
    contract_blobs: Mapping[str, str]


@dataclass(frozen=True)
class VerifyResult:
    verified: bool
    head: str
    reasons: tuple[str, ...]
    contract_parity: bool


@dataclass(frozen=True)
class InspectionReceipt:
    observation_type: str
    adapter: str
    repository: str
    ref: str
    source_head: str
    contract_blobs: Mapping[str, str]
    verified: bool
    reasons: tuple[str, ...]
    phase_execution: str
    canonical_phase_receipt: bool
    central_acceptance: str

    def to_dict(self) -> dict:
        value = asdict(self)
        value["contract_blobs"] = dict(sorted(self.contract_blobs.items()))
        value["reasons"] = list(self.reasons)
        return value

    def sha256(self) -> str:
        canonical = json.dumps(
            self.to_dict(), sort_keys=True, separators=(",", ":"), ensure_ascii=False
        )
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def git_blob_sha1(content: bytes) -> str:
    """Calculate Git's SHA-1 object ID for a blob, not SHA1(content)."""
    if not isinstance(content, bytes):
        raise AdapterError("blob content must be bytes")
    header = b"blob " + str(len(content)).encode("ascii") + b"\x00"
    return hashlib.sha1(header + content).hexdigest()


def _valid_sha(value: object) -> bool:
    return isinstance(value, str) and _SHA40.fullmatch(value) is not None


class LabAdapter:
    """Public LAB adapter. Repository identity and read-only scope are fixed."""

    name = "LAB"
    repository = LAB_REPOSITORY
    ref = "main"

    def __init__(self, transport: Transport) -> None:
        if self.repository not in REPOSITORY_ROLES:
            raise AdapterError("LAB repository is not registered in the shared contract")
        if REPOSITORY_ROLES[self.repository] != "LAB":
            raise AdapterError("registered repository role is not LAB")
        self.transport = transport

    def _read_blob(self, path: str, head: str) -> str:
        blob_sha, content = self.transport.get_blob(self.repository, path, ref=head)
        if not isinstance(content, bytes):
            raise AdapterError("transport returned non-bytes content for " + path)
        if not _valid_sha(blob_sha):
            raise AdapterError("transport returned an invalid Git blob SHA for " + path)
        actual_sha = git_blob_sha1(content)
        if blob_sha != actual_sha:
            raise AdapterError("transport blob SHA does not match raw Git blob bytes for " + path)
        return blob_sha

    def plan(self) -> Plan:
        head = self.transport.get_head(self.repository, self.ref)
        if not _valid_sha(head):
            raise AdapterError("Main ref did not resolve to a full 40-character commit SHA")
        try:
            blobs = {path: self._read_blob(path, head) for path in CONTRACT_PATHS}
        except KeyError as exc:
            raise AdapterError("required contract path is missing at pinned Main head") from exc
        if self.transport.get_head(self.repository, self.ref) != head:
            raise AdapterError("LAB Main moved while the plan snapshot was being read")
        return Plan(
            repository=self.repository,
            ref=self.ref,
            head=head,
            contract_blobs=blobs,
        )

    def verify(
        self,
        plan: Plan,
        expected_blobs: Mapping[str, str] | None = None,
    ) -> VerifyResult:
        reasons: list[str] = []
        if not isinstance(plan, Plan):
            raise AdapterError("verify requires a Plan created from a pinned source")
        if plan.repository != self.repository or plan.ref != self.ref or not _valid_sha(plan.head):
            raise AdapterError("plan repository/ref/head identity is invalid")

        expected_source = plan.contract_blobs if expected_blobs is None else expected_blobs
        try:
            expected = dict(expected_source)
        except (TypeError, ValueError):
            expected = {}
            reasons.append("expected contract blob map is malformed")

        if set(expected) != set(CONTRACT_PATHS):
            reasons.append("expected blob map must contain exactly the four shared contract paths")
        if any(not _valid_sha(expected.get(path)) for path in CONTRACT_PATHS):
            reasons.append("expected blob map contains a missing or invalid Git blob SHA")

        current_before = self.transport.get_head(self.repository, self.ref)
        if current_before != plan.head:
            reasons.append("LAB Main no longer matches the plan's pinned source head")

        for path in CONTRACT_PATHS:
            try:
                actual_sha = self._read_blob(path, plan.head)
            except KeyError:
                reasons.append("contract path missing at pinned source: " + path)
                continue
            except AdapterError as exc:
                reasons.append(str(exc))
                continue
            if path in expected and actual_sha != expected[path]:
                reasons.append("contract blob mismatch at " + path)

        current_after = self.transport.get_head(self.repository, self.ref)
        if current_after != plan.head:
            reasons.append("LAB Main moved during verification")

        return VerifyResult(
            verified=not reasons,
            head=plan.head,
            reasons=tuple(reasons),
            contract_parity=not reasons,
        )

    def emit_receipt(
        self,
        plan: Plan,
        expected_blobs: Mapping[str, str] | None = None,
    ) -> InspectionReceipt:
        result = self.verify(plan, expected_blobs)
        observed = plan.contract_blobs if expected_blobs is None else expected_blobs
        try:
            blobs = dict(observed)
        except (TypeError, ValueError):
            blobs = {}
        return InspectionReceipt(
            observation_type="REPLICA_CONTRACT_PARITY_ONLY",
            adapter=self.name,
            repository=self.repository,
            ref=self.ref,
            source_head=result.head,
            contract_blobs=blobs,
            verified=result.verified,
            reasons=result.reasons,
            phase_execution="NOT_PERFORMED",
            canonical_phase_receipt=False,
            central_acceptance="NOT_ACCEPTED",
        )
