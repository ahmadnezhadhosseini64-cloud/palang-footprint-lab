"""Private GitHub-backed PL intake event/task ledger.

The adapter stores immutable records as separate comments in private RAHM PR #3.
It is intentionally owner-side only and is never included in the public Copy3
starter. A record is reported durable only after a fresh paginated read-back.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from cl_runtime import LEDGER_PR, REPOSITORY, _request
from task_engine import execute_intake_hook, intake_fingerprint, validate_intake_time_pair

MARKER_EVENT = "PALANG-PL-INTAKE-V1"
MARKER_TASK = "PALANG-PL-TASK-V1"
MARKER_TASK_REVISION = "PALANG-PL-TASK-REVISION-V1"
MARKER_WORKFLOW_RUN = "PALANG-PL-WORKFLOW-RUN-V1"
TEHRAN = ZoneInfo("Asia/Tehran")


class PLIntakeLedgerError(RuntimeError):
    pass


def canonical_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


class PLGitHubIntakeLedger:
    """Append-only PL ledger using the existing private RAHM PR comment channel."""

    def __init__(self, token: str | None = None, *, repository: str = REPOSITORY,
                 pr_number: int = LEDGER_PR, requester=None):
        self.token = token or os.environ.get("GITHUB_TOKEN")
        if not isinstance(self.token, str) or not self.token.strip():
            raise PLIntakeLedgerError("GITHUB_TOKEN is required; no unauthenticated fallback")
        if repository != REPOSITORY or pr_number != LEDGER_PR:
            raise PLIntakeLedgerError("PL ledger destination is fixed to the private RAHM ledger")
        self.repository = repository
        self.pr_number = pr_number
        self._requester = requester

    def _request(self, method: str, path: str, body=None):
        if self._requester is not None:
            return self._requester(method, path, self.token, body)
        return _request(method, path, self.token, body)

    def _all_comments(self) -> list[dict[str, Any]]:
        path = f"/repos/{self.repository}/issues/{self.pr_number}/comments?per_page=100"
        comments: list[dict[str, Any]] = []
        while path:
            page, link = self._request("GET", path)
            if not isinstance(page, list):
                raise PLIntakeLedgerError("GitHub returned an invalid comment page")
            comments.extend(page)
            next_link = None
            for part in (link or "").split(","):
                part = part.strip()
                if 'rel="next"' in part and part.startswith("<") and ">" in part:
                    next_link = part[1:part.index(">")]
                    break
            path = next_link
        return comments

    def _records(self, marker: str) -> list[tuple[dict[str, Any], dict[str, Any]]]:
        prefix = marker + "\n"
        out = []
        for comment in self._all_comments():
            body = comment.get("body", "")
            if not isinstance(body, str) or not body.startswith(prefix):
                continue
            try:
                value = json.loads(body[len(prefix):])
            except (TypeError, ValueError) as exc:
                raise PLIntakeLedgerError(
                    f"malformed {marker} record in comment {comment.get('id')}"
                ) from exc
            if not isinstance(value, dict):
                raise PLIntakeLedgerError(
                    f"non-object {marker} record in comment {comment.get('id')}"
                )
            out.append((value, comment))
        return out

    @staticmethod
    def _ref(comment: dict[str, Any]) -> str:
        comment_id = comment.get("id")
        url = comment.get("html_url")
        if not isinstance(comment_id, int) or not isinstance(url, str) or not url:
            raise PLIntakeLedgerError("GitHub comment response lacks durable ID or URL")
        return url

    def _append(self, marker: str, key: str, record: dict[str, Any]) -> str:
        if not isinstance(record, dict) or not isinstance(record.get(key), str) or not record[key].strip():
            raise PLIntakeLedgerError(f"{key} is required for {marker}")
        identity = record[key]
        existing = self._records(marker)
        matches = [(value, comment) for value, comment in existing if value.get(key) == identity]
        if len(matches) > 1:
            raise PLIntakeLedgerError(f"duplicate {marker} identity already exists: {identity}")
        if matches:
            observed, comment = matches[0]
            if canonical_json(observed) != canonical_json(record):
                raise PLIntakeLedgerError(f"immutable {marker} identity conflict: {identity}")
            return self._ref(comment)

        result, _ = self._request(
            "POST",
            f"/repos/{self.repository}/issues/{self.pr_number}/comments",
            {"body": marker + "\n" + canonical_json(record)},
        )
        if not isinstance(result, dict):
            raise PLIntakeLedgerError(f"{marker} append returned an invalid response")

        readback = self._records(marker)
        matches = [(value, comment) for value, comment in readback if value.get(key) == identity]
        if len(matches) != 1:
            raise PLIntakeLedgerError(
                f"{marker} independent read-back expected exactly one record; found {len(matches)}"
            )
        observed, comment = matches[0]
        if canonical_json(observed) != canonical_json(record):
            raise PLIntakeLedgerError(f"{marker} independent read-back content mismatch")
        if result.get("id") is not None and comment.get("id") != result.get("id"):
            raise PLIntakeLedgerError(f"{marker} read-back comment ID differs from POST response")
        return self._ref(comment)

    def append_event(self, event: dict[str, Any]) -> str:
        return self._append(MARKER_EVENT, "intake_id", event)

    def append_task(self, task: dict[str, Any]) -> str:
        return self._append(MARKER_TASK, "task_id", task)

    def readback_event(self, intake_id: str) -> dict[str, Any]:
        matches = [value for value, _ in self._records(MARKER_EVENT)
                   if value.get("intake_id") == intake_id]
        if len(matches) != 1:
            raise PLIntakeLedgerError(
                f"expected exactly one event read-back for {intake_id}; found {len(matches)}"
            )
        return matches[0]

    def readback_task(self, task_id: str) -> dict[str, Any]:
        matches = [value for value, _ in self._records(MARKER_TASK)
                   if value.get("task_id") == task_id]
        if len(matches) != 1:
            raise PLIntakeLedgerError(
                f"expected exactly one task read-back for {task_id}; found {len(matches)}"
            )
        return matches[0]

    def append_task_revision(self, revision: dict[str, Any]) -> str:
        return self._append(MARKER_TASK_REVISION, "revision_id", revision)

    def readback_task_revision(self, revision_id: str) -> dict[str, Any]:
        matches = [value for value, _ in self._records(MARKER_TASK_REVISION)
                   if value.get("revision_id") == revision_id]
        if len(matches) != 1:
            raise PLIntakeLedgerError(
                f"expected exactly one task-revision read-back for {revision_id}; found {len(matches)}"
            )
        return matches[0]

    def read_task_revisions(self) -> list[dict[str, Any]]:
        return [value for value, _ in self._records(MARKER_TASK_REVISION)]

    def append_workflow_run(self, receipt: dict[str, Any]) -> str:
        """Append one immutable authenticated GitHub Actions run receipt."""
        return self._append(MARKER_WORKFLOW_RUN, "receipt_id", receipt)

    def readback_workflow_run(self, receipt_id: str) -> dict[str, Any]:
        matches = [value for value, _ in self._records(MARKER_WORKFLOW_RUN)
                   if value.get("receipt_id") == receipt_id]
        if len(matches) != 1:
            raise PLIntakeLedgerError(
                f"expected exactly one workflow-run receipt for {receipt_id}; found {len(matches)}"
            )
        return matches[0]

    def read_events(self) -> list[dict[str, Any]]:
        return [value for value, _ in self._records(MARKER_EVENT)]

    def read_tasks(self) -> list[dict[str, Any]]:
        return [value for value, _ in self._records(MARKER_TASK)]


def _build_task_revision(event: dict[str, Any], target_task: dict[str, Any]) -> dict[str, Any]:
    """Build a deterministic append-only revision against one existing shared task."""
    related_id = event.get("related_intake_id")
    if event.get("classification") not in {"CORRECTION", "SUPERSEDES"}:
        raise PLIntakeLedgerError("task revision requires CORRECTION or SUPERSEDES classification")
    if not isinstance(related_id, str) or not related_id.strip():
        raise PLIntakeLedgerError("task revision requires a linked earlier intake")
    target_task_id = "INTAKE-" + related_id
    if not isinstance(target_task, dict) or target_task.get("task_id") != target_task_id:
        raise PLIntakeLedgerError("linked target task read-back does not match the earlier intake")
    target_digest = __import__("hashlib").sha256(
        canonical_json(target_task).encode("utf-8")
    ).hexdigest()
    return {
        "schema_version": 1,
        "revision_id": "TASK-REV-" + event["intake_id"],
        "source_intake_id": event["intake_id"],
        "related_intake_id": related_id,
        "relation": event["classification"],
        "target_task_id": target_task_id,
        "target_task_sha256": target_digest,
        "parent_receipt_id": event["parent_receipt_id"],
        "project_root": "POINT-0/GOLDEN",
        "mission_queue": "NEXT-051",
        "fingerprint": event["fingerprint"],
        "content": event["content"],
        "evidence_refs": event["evidence_refs"],
        "received_at_utc": event["received_at_utc"],
        "received_at_tehran": event["received_at_tehran"],
        "status": "OPEN_FOR_PROJECT_APPLICATION",
        "application_status": "PENDING",
        "history_policy": "APPEND_ONLY_NO_TASK_OVERWRITE",
    }




def _readback_exact_record(ledger: PLGitHubIntakeLedger, *, marker: str,
                             identity_key: str, record: dict[str, Any]) -> str:
    """Independently read back one exact immutable record even if older duplicate IDs exist."""
    exact = [
        (value, comment) for value, comment in ledger._records(marker)
        if value.get(identity_key) == record.get(identity_key) and value == record
    ]
    if len(exact) != 1:
        raise PLIntakeLedgerError(
            f"{marker} exact identity read-back expected one record; found {len(exact)}"
        )
    return ledger._ref(exact[0][1])


def _append_or_preserve_legacy_queue(ledger: PLGitHubIntakeLedger, *, marker: str,
                                     identity_key: str, record: dict[str, Any],
                                     append, readback,
                                     allowed_parent_receipts=()) -> tuple[dict[str, Any], str, bool, bool]:
    """Append/read back a record, preserving immutable historical queue/parent labels.

    New tasks and revisions use NEXT-051. If an exact identity already exists with
    a legacy queue and/or a parent receipt from a sibling append-only event for the
    same intake, do not overwrite or append a changed object: independently read
    the original record/ref. Any difference outside these narrowly allowed fields
    fails closed.
    """
    identity = record.get(identity_key)
    if not isinstance(identity, str) or not identity:
        raise PLIntakeLedgerError(f"{identity_key} is required")
    matches = [
        (value, comment) for value, comment in ledger._records(marker)
        if value.get(identity_key) == identity
    ]
    if len(matches) > 1:
        raise PLIntakeLedgerError(f"duplicate {marker} identity already exists: {identity}")
    legacy_queue_preserved = False
    parent_receipt_preserved = False
    if matches:
        existing, comment = matches[0]
        if existing != record:
            existing_without_allowed = {
                k: v for k, v in existing.items()
                if k not in {"mission_queue", "parent_receipt_id"}
            }
            expected_without_allowed = {
                k: v for k, v in record.items()
                if k not in {"mission_queue", "parent_receipt_id"}
            }
            queue_ok = (
                existing.get("mission_queue") == "PALANG-SHARED-MISSION"
                and record.get("mission_queue") == "NEXT-051"
            )
            parent_ok = (
                existing.get("parent_receipt_id") in set(allowed_parent_receipts)
                and isinstance(existing.get("parent_receipt_id"), str)
                and existing.get("parent_receipt_id") != record.get("parent_receipt_id")
            )
            if (existing_without_allowed != expected_without_allowed
                    or (existing.get("mission_queue") != record.get("mission_queue") and not queue_ok)
                    or (existing.get("parent_receipt_id") != record.get("parent_receipt_id") and not parent_ok)):
                raise PLIntakeLedgerError(
                    f"immutable {marker} identity conflict outside approved historical fields: {identity}"
                )
            legacy_queue_preserved = bool(queue_ok and existing.get("mission_queue") != record.get("mission_queue"))
            parent_receipt_preserved = parent_ok
        reference = ledger._ref(comment)
        observed = readback(identity)
        if observed != existing:
            raise PLIntakeLedgerError(f"{marker} independent read-back mismatch: {identity}")
        return existing, reference, legacy_queue_preserved, parent_receipt_preserved

    reference = append(record)
    if not isinstance(reference, str) or not reference.strip():
        raise PLIntakeLedgerError(f"{marker} append did not return a durable reference")
    observed = readback(identity)
    if observed != record:
        raise PLIntakeLedgerError(f"{marker} independent read-back mismatch: {identity}")
    return observed, reference, False, False



def execute_owner_intake(record: dict[str, Any], parent_receipt_id: str, *,
                         ledger: PLGitHubIntakeLedger | None = None,
                         now: datetime | None = None) -> dict[str, Any]:
    """Run PL intake against the private ledger; exact retries recover prior records."""
    ledger = ledger or PLGitHubIntakeLedger()
    observed_now = now or datetime.now(timezone.utc)
    if observed_now.tzinfo is None or observed_now.utcoffset() is None:
        raise PLIntakeLedgerError("execution clock must be timezone-aware")
    execution_utc = observed_now.astimezone(timezone.utc)
    execution_tehran = execution_utc.astimezone(TEHRAN)
    execution_utc_text = execution_utc.isoformat(timespec="milliseconds").replace("+00:00", "Z")
    execution_tehran_text = execution_tehran.isoformat(timespec="milliseconds")

    received_utc = record.get("received_at_utc")
    received_tehran = record.get("received_at_tehran")
    if (received_utc is None) != (received_tehran is None):
        raise PLIntakeLedgerError("received_at_utc and received_at_tehran must be supplied together")
    if received_utc is None:
        received_utc, received_tehran = execution_utc_text, execution_tehran_text
    validate_intake_time_pair(received_utc, received_tehran)

    payload = {key: value for key, value in record.items()
               if key not in ("received_at_utc", "received_at_tehran")}
    if not isinstance(parent_receipt_id, str) or not parent_receipt_id.strip():
        raise PLIntakeLedgerError("parent_receipt_id is required")

    existing = ledger.read_events()
    relation = payload.get("relation")
    related_id = payload.get("related_intake_id")
    target_task = None
    if relation in {"CORRECTION", "SUPERSEDES"}:
        if not isinstance(related_id, str) or not any(
            item.get("intake_id") == related_id for item in existing
        ):
            raise PLIntakeLedgerError("correction target intake is not in the existing private ledger")
        target_task_id = "INTAKE-" + related_id
        target_task = ledger.readback_task(target_task_id)
        if target_task.get("source_intake_id") != related_id:
            raise PLIntakeLedgerError("correction target task does not point to the related intake")
    same_id = [item for item in existing if item.get("intake_id") == payload.get("intake_id")]
    same_id = [item for item in existing if item.get("intake_id") == payload.get("intake_id")]
    if same_id:
        exact_matches = [
            item for item in same_id
            if (item.get("fingerprint") == intake_fingerprint(payload)
                and item.get("parent_receipt_id") == parent_receipt_id
                and item.get("content") == payload.get("content", "").strip()
                and item.get("evidence_refs") == sorted(set(payload.get("evidence_refs", [])))
                and item.get("received_at_utc") == received_utc
                and item.get("received_at_tehran") == received_tehran)
        ]
        if len(exact_matches) != 1:
            raise PLIntakeLedgerError(
                "intake identity has no unique exact source/parent match; preserve conflict and do not replay"
            )
        prior = exact_matches[0]
        duplicate_sibling_ids = [
            item.get("intake_id") for item in same_id if item is not prior
        ]
        allowed_parent_receipts = {
            item.get("parent_receipt_id") for item in same_id
            if isinstance(item.get("parent_receipt_id"), str)
        }
        event_ref = _readback_exact_record(
            ledger, marker=MARKER_EVENT, identity_key="intake_id", record=prior
        )
        task = None
        task_ref = None
        task_verified = None
        task_revision = None
        task_revision_ref = None
        task_revision_verified = None
        task_legacy_queue_preserved = False
        task_parent_receipt_preserved = False
        task_revision_legacy_queue_preserved = False
        task_revision_parent_receipt_preserved = False
        if prior.get("classification") == "NEW":
            task_candidate = {
                "task_id": "INTAKE-" + payload["intake_id"],
                "source_intake_id": payload["intake_id"],
                "parent_receipt_id": parent_receipt_id,
                "project_root": "POINT-0/GOLDEN",
                "status": "OPEN",
                "mission_queue": "NEXT-051",
                "priority": "NEXT_AVAILABLE",
            }
            task, task_ref, task_legacy_queue_preserved, task_parent_receipt_preserved = _append_or_preserve_legacy_queue(
                ledger, marker=MARKER_TASK, identity_key="task_id",
                record=task_candidate, append=ledger.append_task,
                readback=ledger.readback_task,
                allowed_parent_receipts=allowed_parent_receipts,
            )
            task_verified = True
        elif prior.get("classification") in {"CORRECTION", "SUPERSEDES"}:
            if target_task is None:
                raise PLIntakeLedgerError("correction target task is unavailable")
            revision_candidate = _build_task_revision(prior, target_task)
            task_revision, task_revision_ref, task_revision_legacy_queue_preserved, task_revision_parent_receipt_preserved = _append_or_preserve_legacy_queue(
                ledger, marker=MARKER_TASK_REVISION, identity_key="revision_id",
                record=revision_candidate, append=ledger.append_task_revision,
                readback=ledger.readback_task_revision,
                allowed_parent_receipts=allowed_parent_receipts,
            )
            task_revision_verified = True
        return {
            "status": "DONE WITH EVIDENCE",
            "event": prior,
            "write_ref": event_ref,
            "event_readback_ref": event_ref,
            "event_readback_verified": True,
            "readback_verified": True,
            "task_append": task,
            "task_ref": task_ref,
            "task_readback_ref": task_ref,
            "task_readback_verified": task_verified,
            "task_legacy_queue_preserved": task_legacy_queue_preserved,
            "task_parent_receipt_preserved": task_parent_receipt_preserved,
            "task_revision": task_revision,
            "task_revision_ref": task_revision_ref,
            "task_revision_readback_verified": task_revision_verified,
            "task_revision_legacy_queue_preserved": task_revision_legacy_queue_preserved,
            "task_revision_parent_receipt_preserved": task_revision_parent_receipt_preserved,
            "superseded_duplicate_event_comment_ids": [
                comment.get("id") for value, comment in ledger._records(MARKER_EVENT)
                if value.get("intake_id") == payload["intake_id"] and value != prior
            ],
            "duplicate_event_count_preserved": len(same_id) - 1,
            "routing_action": prior.get("route"),
            "parent_receipt_id": parent_receipt_id,
            "repository": ledger.repository,
            "ledger_pr": ledger.pr_number,
            "event_received_at_utc": prior.get("received_at_utc"),
            "event_received_at_tehran": prior.get("received_at_tehran"),
            "execution_observed_at_utc": execution_utc_text,
            "execution_observed_at_tehran": execution_tehran_text,
            "idempotent_recovery": True,
        }

    existing_for_classifier = [
        {"intake_id": item.get("intake_id"), "fingerprint": item.get("fingerprint")}
        for item in existing
    ]
    result = execute_intake_hook(
        payload,
        existing_for_classifier,
        parent_receipt_id,
        received_utc,
        received_tehran,
        ledger.append_event,
        ledger.append_task,
        ledger.readback_event,
        ledger.readback_task,
    )
    task_revision = None
    task_revision_ref = None
    task_revision_verified = None
    if result["event"].get("classification") in {"CORRECTION", "SUPERSEDES"}:
        if target_task is None:
            raise PLIntakeLedgerError("correction target task is unavailable")
        task_revision = _build_task_revision(result["event"], target_task)
        task_revision_ref = ledger.append_task_revision(task_revision)
        if ledger.readback_task_revision(task_revision["revision_id"]) != task_revision:
            raise PLIntakeLedgerError("task-revision exact read-back mismatch")
        task_revision_verified = True
    return {
        **result,
        "task_revision": task_revision,
        "task_revision_ref": task_revision_ref,
        "task_revision_readback_verified": task_revision_verified,
        "parent_receipt_id": parent_receipt_id,
        "repository": ledger.repository,
        "ledger_pr": ledger.pr_number,
        "event_readback_ref": result["write_ref"],
        "task_readback_ref": result["task_ref"],
        "event_received_at_utc": received_utc,
        "event_received_at_tehran": received_tehran,
        "execution_observed_at_utc": execution_utc_text,
        "execution_observed_at_tehran": execution_tehran_text,
        "idempotent_recovery": False,
    }

def main() -> int:
    parser = argparse.ArgumentParser(description="Persist one PL intake record to the private RAHM ledger.")
    parser.add_argument("--record-file", required=True)
    args = parser.parse_args()
    try:
        raw = json.loads(Path(args.record_file).read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            raise PLIntakeLedgerError("input file must contain a JSON object")
        parent = raw.pop("parent_receipt_id", None)
        if not isinstance(parent, str) or not parent.strip():
            raise PLIntakeLedgerError("parent_receipt_id is required")
        if not isinstance(raw.get("received_at_utc"), str) or not isinstance(raw.get("received_at_tehran"), str):
            raise PLIntakeLedgerError("inbox records must pin received_at_utc and received_at_tehran for idempotent retries")
        result = execute_owner_intake(raw, parent)
        print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))
        return 0
    except Exception as exc:
        print(f"PL_INTAKE=FAILED: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
