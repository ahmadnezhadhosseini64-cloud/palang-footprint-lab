"""Fail-closed Copy3 host-entry state machine.

This is a local workflow gate, not a deployed identity provider, access-control
boundary, or cryptographic proof of provider/model identity.
"""
from __future__ import annotations
import hashlib, json, re
from dataclasses import dataclass, field
from pathlib import PurePosixPath
from typing import Any

ROOT_ID = "POINT-0/GOLDEN"
ALLOWED_ROOTS = ("workspace/", "work/", "tasks/", "missions/", "experiments/", "fixtures/", "proposals/", "artifacts/", "outputs/")
REQUIRED_IDENTITY_FIELDS = ("host_id", "session_id", "provider", "model_version", "platform", "available_tools", "repository_access_tested", "identity_status", "message_1_only", "work_started")
VALID_TASK_STATES = {"DONE_WITH_EVIDENCE", "FEASIBLE_AND_QUEUED", "REQUIRES_EXTERNAL_ACTION"}

class GateError(ValueError):
    """Raised when a host attempts to cross an entry or authority boundary."""

@dataclass
class HostEntryGateway:
    repository: str
    snapshot_id: str
    root_id: str = ROOT_ID
    state: str = "WAITING_FOR_MESSAGE_1"
    identity_receipt: dict[str, Any] | None = None
    mission: dict[str, Any] | None = None
    evidence: dict[str, Any] | None = None
    events: list[dict[str, Any]] = field(default_factory=list)
    host_revoked: bool = False
    recovery_operator_id: str | None = None

    def _event(self, kind: str, payload: dict[str, Any]) -> None:
        previous = self.events[-1]["event_hash"] if self.events else "0" * 64
        body = {"sequence": len(self.events) + 1, "kind": kind, "payload": payload, "previous_hash": previous}
        digest = hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        self.events.append({**body, "event_hash": digest})

    @staticmethod
    def verify_event_chain(events: list[dict[str, Any]]) -> bool:
        if not isinstance(events, list) or not events:
            return False
        previous = "0" * 64
        try:
            for index, event in enumerate(events, start=1):
                if not isinstance(event, dict):
                    return False
                body = {key: event[key] for key in ("sequence", "kind", "payload", "previous_hash")}
                if body["sequence"] != index or body["previous_hash"] != previous:
                    return False
                digest = hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
                if digest != event.get("event_hash"):
                    return False
                previous = digest
        except (KeyError, TypeError, ValueError):
            return False
        return True

    def submit_message_1(self, receipt: dict[str, Any]) -> None:
        if self.state != "WAITING_FOR_MESSAGE_1":
            raise GateError("Message 1 is accepted exactly once and only at entry.")
        missing = [key for key in REQUIRED_IDENTITY_FIELDS if key not in receipt]
        if missing:
            raise GateError("Identity receipt missing fields: " + ", ".join(missing))
        if receipt["identity_status"] != "DECLARED_NOT_AUTHENTICATED":
            raise GateError("A host declaration cannot be upgraded to authentication.")
        if receipt["message_1_only"] is not True or receipt["work_started"] is not False:
            raise GateError("Message 1 must be identity-only; work must not have started.")
        if not isinstance(receipt["available_tools"], list):
            raise GateError("available_tools must be a list.")
        if receipt["repository_access_tested"] not in {"NOT_TESTED", "NONE", "READ", "FORK", "BRANCH", "PULL_REQUEST"}:
            raise GateError("Invalid repository_access_tested value.")
        for key in ("copy1_access", "copy2_access", "core_access", "rahm_access"):
            if receipt.get(key, "UNKNOWN") not in {"MUST_BE_DENIED", "DENIED_TESTED", "UNKNOWN"}:
                raise GateError(f"Invalid access declaration: {key}")
        self.identity_receipt = dict(receipt)
        self.state = "IDENTITY_RECEIVED"
        self._event("MESSAGE_1_RECEIVED", {"host_id": receipt["host_id"], "identity_status": receipt["identity_status"], "repository_access_tested": receipt["repository_access_tested"], "work_started": False})

    def record_owner_decision(self, accepted: bool) -> None:
        if self.state != "IDENTITY_RECEIVED":
            raise GateError("Owner decision is allowed only after Message 1.")
        if accepted is not True:
            self.state = "ENTRY_REJECTED"
            self._event("ENTRY_REJECTED", {"reason": "owner did not accept host receipt"})
            return
        self.state = "IDENTITY_ACCEPTED_DECLARATION_ONLY"
        self._event("OWNER_ACCEPTED_DECLARATION", {"note": "workflow decision; not cryptographic owner authentication"})

    def issue_message_2(self, mission: dict[str, Any]) -> None:
        if self.state != "IDENTITY_ACCEPTED_DECLARATION_ONLY":
            raise GateError("Message 2 is blocked until Message 1 is assessed and accepted.")
        required = ("task_id", "root_id", "snapshot_id", "repository", "branch", "target_branch", "objective", "allowed_paths")
        missing = [key for key in required if key not in mission]
        if missing:
            raise GateError("Mission missing fields: " + ", ".join(missing))
        if mission["root_id"] != self.root_id:
            raise GateError("Mission must resolve to the single POINT-0/GOLDEN root.")
        if mission["snapshot_id"] != self.snapshot_id:
            raise GateError("Mission snapshot does not match the admitted snapshot.")
        if mission["repository"] != self.repository:
            raise GateError("Mission repository is outside the assigned Copy3 LAB.")
        if mission["target_branch"] not in {"main", "setup/copy3-public-starter-20261130"}:
            raise GateError("PR target must remain inside Copy3.")
        if not mission["branch"].startswith(("host/", "work/")):
            raise GateError("Host work must use an isolated host/work branch.")
        paths = mission["allowed_paths"]
        if not isinstance(paths, list) or not paths:
            raise GateError("Mission must explicitly enumerate allowed work paths.")
        for path in paths:
            self.validate_path(path)
        self.mission = dict(mission)
        self.state = "MISSION_ISSUED"
        self._event("MESSAGE_2_ISSUED", {"task_id": mission["task_id"], "root_id": mission["root_id"], "snapshot_id": mission["snapshot_id"], "repository": mission["repository"], "branch": mission["branch"], "target_branch": mission["target_branch"], "allowed_paths": sorted(paths)})

    @staticmethod
    def validate_path(path: str) -> str:
        if not isinstance(path, str) or not path:
            raise GateError("Empty or non-string path is not allowed.")
        normalized = path.replace("\\", "/")
        parts = PurePosixPath(normalized).parts
        if normalized.startswith("/") or ".." in parts:
            raise GateError(f"Unsafe path: {path}")
        if not normalized.startswith(ALLOWED_ROOTS):
            raise GateError(f"Path is outside writable Copy3 work areas: {path}")
        return normalized

    def start_work(self, path: str) -> None:
        if self.state not in {"MISSION_ISSUED", "WORK_ACTIVE"}:
            raise GateError("Work is blocked until a bounded Message 2 mission is issued.")
        normalized = self.validate_path(path)
        if normalized not in self.mission["allowed_paths"]:
            raise GateError("Path is not explicitly authorized by this mission.")
        self.state = "WORK_ACTIVE"
        self._event("WORK_PATH_OPENED", {"path": normalized})

    def record_evidence(self, commit_sha: str, tests: list[dict[str, Any]], readback_verified: bool) -> None:
        if self.state != "WORK_ACTIVE":
            raise GateError("Evidence requires an active, authorized work path.")
        if not re.fullmatch(r"[0-9a-f]{40}", commit_sha):
            raise GateError("A full 40-character lowercase Git commit SHA is required.")
        if not isinstance(tests, list) or not tests:
            raise GateError("At least one executed test result is required.")
        if any(not isinstance(item, dict) or not item.get("command") or item.get("exit_code") != 0 for item in tests):
            raise GateError("Every test must have a command and exit_code=0.")
        if readback_verified is not True:
            raise GateError("Independent exact-SHA read-back is required.")
        self.evidence = {"commit_sha": commit_sha, "tests": tests, "readback_verified": True, "status": "DONE_WITH_EVIDENCE"}
        self._event("EVIDENCE_RECORDED", self.evidence)

    def close(self, status: str, blocker: str | None = None) -> dict[str, Any]:
        if status not in VALID_TASK_STATES:
            raise GateError("Invalid task state.")
        if status == "DONE_WITH_EVIDENCE" and self.evidence is None:
            raise GateError("DONE_WITH_EVIDENCE requires SHA, passing tests and read-back.")
        if status != "DONE_WITH_EVIDENCE" and not blocker:
            raise GateError("Queued/external states require an explicit blocker or next condition.")
        self.state = "CLOSED"
        self._event("MISSION_CLOSED", {"status": status, "blocker": blocker})
        return self.export_receipt(status, blocker)

    def revoke_host(self, operator_id: str) -> None:
        if self.state != "CLOSED":
            raise GateError("Host access can be revoked only after mission closure.")
        host_id = (self.identity_receipt or {}).get("host_id")
        if not operator_id or operator_id == host_id:
            raise GateError("Revocation must be performed by an independent operator.")
        if self.host_revoked:
            raise GateError("Host access has already been revoked.")
        self.host_revoked = True
        self._event("HOST_ACCESS_REVOKED", {"operator_id": operator_id, "host_id": host_id})

    def recover(self, root_id: str, snapshot_id: str, commit_sha: str | None, operator_id: str) -> dict[str, Any]:
        if self.state != "CLOSED" or not self.host_revoked:
            raise GateError("Recovery is blocked until closure and host revocation.")
        if root_id != self.root_id or snapshot_id != self.snapshot_id:
            raise GateError("Recovery must resume from the same POINT-0 root and snapshot.")
        if not operator_id or operator_id == (self.identity_receipt or {}).get("host_id"):
            raise GateError("Recovery operator must be independent from the exited host.")
        expected_sha = (self.evidence or {}).get("commit_sha")
        if expected_sha is None and commit_sha is not None:
            raise GateError("Recovery cannot claim a commit SHA when the mission has no evidenced commit.")
        if expected_sha is not None and commit_sha != expected_sha:
            raise GateError("Recovery commit SHA does not match the closed mission evidence.")
        if not self.verify_event_chain(self.events):
            raise GateError("Recovery refused: event chain integrity check failed.")
        self.recovery_operator_id = operator_id
        self._event("PALANG_RECOVERY_ACCEPTED", {"operator_id": operator_id, "root_id": root_id, "snapshot_id": snapshot_id, "commit_sha": commit_sha})
        return self.export_receipt("DONE_WITH_EVIDENCE" if self.evidence else "REQUIRES_EXTERNAL_ACTION")

    def export_receipt(self, status: str, blocker: str | None = None) -> dict[str, Any]:
        return {"root_id": self.root_id, "repository": self.repository, "snapshot_id": self.snapshot_id, "state": self.state, "host_id": (self.identity_receipt or {}).get("host_id"), "task_id": (self.mission or {}).get("task_id"), "identity_status": (self.identity_receipt or {}).get("identity_status", "UNVERIFIED"), "evidence": self.evidence, "status": status, "blocker": blocker, "events": list(self.events), "event_chain_valid": self.verify_event_chain(self.events), "event_chain_is_signed": False, "host_revoked": self.host_revoked, "recovery_operator_id": self.recovery_operator_id}
