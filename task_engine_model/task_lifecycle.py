"""Append-only task lifecycle and delivery state machine for the sole NEXT-051 queue.

This is a portable reference model that writes only through an injected append-only ledger interface. Public tests use a synthetic in-memory adapter; no production ledger or network transport is included.
It does not execute arbitrary owner text, create a second queue, or grant quota.
Task completion and delivery acknowledgement are independent state machines.
"""
import hashlib
import json
import re
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

ROOT = "POINT-0/GOLDEN"
QUEUE = "NEXT-051"
TEHRAN = ZoneInfo("Asia/Tehran")
SHA_RE = re.compile(r"^[0-9a-f]{40}$")

TASK_STATES = {
    "OPEN", "READY", "CLAIMED", "RUNNING", "SUCCEEDED",
    "FAILED", "BLOCKED", "DEFERRED", "MISSED", "CANCELLED",
}
TERMINAL_TASK_STATES = {"SUCCEEDED", "CANCELLED"}
COMPENSATION_STATES = {"FAILED", "BLOCKED", "MISSED"}
TASK_TRANSITIONS = {
    "OPEN": {"READY", "BLOCKED", "DEFERRED", "MISSED", "CANCELLED"},
    "READY": {"CLAIMED", "BLOCKED", "DEFERRED", "MISSED", "CANCELLED"},
    "CLAIMED": {"RUNNING", "BLOCKED", "DEFERRED"},
    "RUNNING": {"SUCCEEDED", "FAILED", "BLOCKED", "DEFERRED"},
    "DEFERRED": {"READY", "CANCELLED", "MISSED"},
    "FAILED": {"READY", "CANCELLED"},
    "BLOCKED": {"READY", "CANCELLED"},
    "MISSED": {"READY", "CANCELLED"},
    "SUCCEEDED": set(),
    "CANCELLED": set(),
}
DELIVERY_STATES = {"PREPARED", "SENT", "DELIVERY_UNKNOWN", "ACKNOWLEDGED"}
DELIVERY_TRANSITIONS = {
    "PREPARED": {"SENT", "DELIVERY_UNKNOWN"},
    "SENT": {"ACKNOWLEDGED", "DELIVERY_UNKNOWN"},
    "DELIVERY_UNKNOWN": {"SENT", "ACKNOWLEDGED"},
    "ACKNOWLEDGED": set(),
}


class TaskLifecycleError(RuntimeError):
    pass


def _canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _digest(value):
    return hashlib.sha256(_canonical(value).encode("utf-8")).hexdigest()


def _times(clock):
    raw = clock()
    if not isinstance(raw, str):
        raise TaskLifecycleError("clock must return an ISO-8601 string")
    try:
        instant = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError as exc:
        raise TaskLifecycleError("clock returned invalid ISO-8601 time") from exc
    if instant.tzinfo is None or instant.utcoffset() is None:
        raise TaskLifecycleError("clock must be timezone-aware")
    utc = instant.astimezone(timezone.utc)
    local = utc.astimezone(TEHRAN)
    return (
        utc.isoformat(timespec="seconds").replace("+00:00", "Z"),
        local.isoformat(timespec="seconds"),
    )


class TaskLifecycle:
    """State reducer plus append/read-back writer over an existing ledger adapter.

    The caller must serialize queue workers. The append-only ledger is not a compare-and-swap
    database; this class therefore fails closed on duplicate or inconsistent history.
    """

    def __init__(self, ledger, clock=None):
        if not all(callable(getattr(ledger, name, None)) for name in ("records", "read", "append")):
            raise TaskLifecycleError("append-only ledger adapter with records/read/append required")
        self.ledger = ledger
        self.clock = clock or (lambda: datetime.now(timezone.utc).isoformat())

    def _all(self):
        rows = self.ledger.records()
        if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
            raise TaskLifecycleError("ledger returned malformed records")
        ids = [row.get("record_id") for row in rows]
        if any(not isinstance(record_id, str) or not record_id.strip() for record_id in ids):
            raise TaskLifecycleError("ledger record_id missing")
        if len(ids) != len(set(ids)):
            raise TaskLifecycleError("duplicate immutable ledger record id")
        return rows

    def _append_verified(self, record):
        ref = self.ledger.append(record)
        if not isinstance(ref, str) or not ref.strip():
            raise TaskLifecycleError("ledger append returned no durable reference")
        if self.ledger.read(record["record_id"]) != record:
            raise TaskLifecycleError("independent ledger read-back mismatch")
        return {**record, "ledger_ref": ref}

    @staticmethod
    def _validate_task(task):
        required = {
            "task_id", "source_intake_id", "parent_receipt_id",
            "project_root", "mission_queue", "priority",
        }
        if not isinstance(task, dict) or not required.issubset(task):
            raise TaskLifecycleError("task definition missing required fields")
        if set(task) != required:
            raise TaskLifecycleError("task definition contains unsupported fields")
        for key in ("task_id", "source_intake_id", "parent_receipt_id", "priority"):
            if not isinstance(task[key], str) or not task[key].strip():
                raise TaskLifecycleError(f"{key} must be a non-empty string")
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,127}", task["task_id"]):
            raise TaskLifecycleError("task_id contains unsupported characters or exceeds 128 characters")
        if task["project_root"] != ROOT or task["mission_queue"] != QUEUE:
            raise TaskLifecycleError("task must remain on POINT-0/GOLDEN and sole NEXT-051")
        return _digest(task)

    @staticmethod
    def _verify_record_hash(row):
        payload = dict(row)
        recorded = payload.pop("record_sha256", None)
        if not isinstance(recorded, str) or recorded != _digest(payload):
            raise TaskLifecycleError("immutable record SHA-256 integrity check failed")

    def _task_history(self, task_id):
        history = sorted(
            [r for r in self._all() if r.get("record_type") == "TASK_STATE" and r.get("task_id") == task_id],
            key=lambda r: r.get("sequence", 0),
        )
        for index, row in enumerate(history):
            self._verify_record_hash(row)
            if row.get("sequence") != index + 1:
                raise TaskLifecycleError("task state sequence has a gap or duplicate")
            if row.get("project_root") != ROOT or row.get("mission_queue") != QUEUE:
                raise TaskLifecycleError("task history escaped the canonical root or sole queue")
            if index == 0:
                if row.get("state") != "OPEN" or row.get("previous_state") is not None:
                    raise TaskLifecycleError("task history must begin with OPEN")
            else:
                previous = history[index - 1]
                if row.get("previous_state") != previous.get("state"):
                    raise TaskLifecycleError("task state previous_state chain is broken")
                if row.get("state") not in TASK_TRANSITIONS.get(previous.get("state"), set()):
                    raise TaskLifecycleError("task state history contains an illegal transition")
                if row.get("task_sha256") != history[0].get("task_sha256") or row.get("source_sha") != history[0].get("source_sha"):
                    raise TaskLifecycleError("task history changed immutable identity or source SHA")
        return history

    def _delivery_history(self, task_id):
        history = sorted(
            [r for r in self._all() if r.get("record_type") == "TASK_DELIVERY" and r.get("task_id") == task_id],
            key=lambda r: r.get("sequence", 0),
        )
        for index, row in enumerate(history):
            self._verify_record_hash(row)
            if row.get("sequence") != index + 1:
                raise TaskLifecycleError("delivery sequence has a gap or duplicate")
            if row.get("project_root") != ROOT or row.get("mission_queue") != QUEUE:
                raise TaskLifecycleError("delivery history escaped the canonical root or sole queue")
            if index == 0:
                if row.get("state") != "PREPARED" or row.get("previous_state") is not None:
                    raise TaskLifecycleError("delivery history must begin with PREPARED")
            else:
                previous = history[index - 1]
                if row.get("previous_state") != previous.get("state"):
                    raise TaskLifecycleError("delivery previous_state chain is broken")
                if row.get("state") not in DELIVERY_TRANSITIONS.get(previous.get("state"), set()):
                    raise TaskLifecycleError("delivery history contains an illegal transition")
                if row.get("result_record_id") != history[0].get("result_record_id") or row.get("source_sha") != history[0].get("source_sha"):
                    raise TaskLifecycleError("delivery history changed result identity or source SHA")
        return history

    def _verified_result(self, task_id, source_sha, result_record_id=None):
        """Return an independently read-back, hash-valid EXECUTED result or None."""
        candidates = [
            row for row in self._all()
            if row.get("record_type") == "RESULT"
            and row.get("task_id") == task_id
            and (result_record_id is None or row.get("record_id") == result_record_id)
        ]
        for row in candidates:
            if row.get("status") != "EXECUTED" or row.get("source_sha") != source_sha:
                continue
            recorded_hash = row.get("result_sha256")
            payload = dict(row)
            payload.pop("result_sha256", None)
            if not isinstance(recorded_hash, str) or recorded_hash != _digest(payload):
                continue
            record_id = row.get("record_id")
            if not isinstance(record_id, str) or self.ledger.read(record_id) != row:
                continue
            return row
        return None

    def create(self, task, source_sha, actor="PALANG_YAAR"):
        task_sha = self._validate_task(task)
        if not isinstance(source_sha, str) or not SHA_RE.fullmatch(source_sha):
            raise TaskLifecycleError("valid source SHA required")
        history = self._task_history(task["task_id"])
        if history:
            if history[0].get("task_sha256") != task_sha:
                raise TaskLifecycleError("task_id already belongs to a different immutable task")
            if history[0].get("source_sha") != source_sha:
                raise TaskLifecycleError("task source SHA is pinned and cannot change")
            if history[0].get("state") != "OPEN":
                raise TaskLifecycleError("initial task state is not OPEN")
            return history[-1]
        occurred_utc, occurred_tehran = _times(self.clock)
        key = _digest({"task_sha256": task_sha, "source_sha": source_sha, "state": "OPEN"})
        record = {
            "record_id": f"TASKSTATE-{task['task_id']}-0001",
            "record_type": "TASK_STATE",
            "event_anchor_id": f"EVT-TASK-{key[:16]}-001",
            "time_anchor_id": f"TIME-TASK-{key[:16]}-001",
            "idempotency_key": key,
            "sequence": 1,
            "task_id": task["task_id"],
            "task": task,
            "task_sha256": task_sha,
            "source_sha": source_sha,
            "project_root": ROOT,
            "mission_queue": QUEUE,
            "previous_state": None,
            "state": "OPEN",
            "actor": actor,
            "reason": "INTAKE_ACCEPTED",
            "occurred_at_utc": occurred_utc,
            "occurred_at_tehran": occurred_tehran,
        }
        record["record_sha256"] = _digest(record)
        return self._append_verified(record)

    def transition(self, task_id, target_state, source_sha, actor, reason, expected_state=None, lease_seconds=None):
        if target_state not in TASK_STATES:
            raise TaskLifecycleError("unknown task state")
        if not isinstance(source_sha, str) or not SHA_RE.fullmatch(source_sha):
            raise TaskLifecycleError("valid source SHA required")
        if not isinstance(actor, str) or not actor.strip() or not isinstance(reason, str) or not reason.strip():
            raise TaskLifecycleError("actor and reason are required")
        if target_state == "CLAIMED":
            if lease_seconds is None:
                lease_seconds = 600
            if isinstance(lease_seconds, bool) or not isinstance(lease_seconds, int) or not 30 <= lease_seconds <= 3600:
                raise TaskLifecycleError("claim lease must be between 30 and 3600 seconds")
        elif lease_seconds is not None:
            raise TaskLifecycleError("lease_seconds is only valid for a CLAIMED transition")
        history = self._task_history(task_id)
        if not history:
            raise TaskLifecycleError("task does not exist in the shared queue ledger")
        latest = history[-1]
        if latest.get("source_sha") != source_sha:
            raise TaskLifecycleError("task source SHA is pinned and cannot change mid-lifecycle")
        current = latest.get("state")
        if target_state == "SUCCEEDED" and self._verified_result(task_id, source_sha) is None:
            raise TaskLifecycleError("SUCCEEDED requires a hash-valid, independently read-back EXECUTED RESULT")
        if (current == target_state and latest.get("source_sha") == source_sha
                and latest.get("actor") == actor and latest.get("reason") == reason
                and latest.get("expected_state") == expected_state
                and latest.get("lease_seconds") == lease_seconds):
            if target_state in COMPENSATION_STATES:
                self._ensure_compensation(latest, source_sha)
            return latest
        request_key = _digest({
            "task_id": task_id, "from_state": current, "target_state": target_state,
            "source_sha": source_sha, "actor": actor, "reason": reason,
            "expected_state": expected_state, "lease_seconds": lease_seconds,
            "sequence": latest["sequence"] + 1,
        })
        if expected_state is not None and current != expected_state:
            raise TaskLifecycleError("expected state does not match latest ledger state")
        if target_state not in TASK_TRANSITIONS.get(current, set()):
            raise TaskLifecycleError(f"illegal task transition: {current} -> {target_state}")
        occurred_utc, occurred_tehran = _times(self.clock)
        sequence = latest["sequence"] + 1
        lease_expires_at_utc = None
        if target_state == "CLAIMED":
            lease_expires_at_utc = (
                datetime.fromisoformat(occurred_utc.replace("Z", "+00:00"))
                + timedelta(seconds=lease_seconds)
            ).isoformat(timespec="seconds").replace("+00:00", "Z")
        elif current in {"CLAIMED", "RUNNING"} and target_state == "RUNNING":
            lease_expires_at_utc = latest.get("lease_expires_at_utc")
        record = {
            "record_id": f"TASKSTATE-{task_id}-{sequence:04d}",
            "record_type": "TASK_STATE",
            "event_anchor_id": f"EVT-TASK-{request_key[:16]}-{sequence:04d}",
            "time_anchor_id": f"TIME-TASK-{request_key[:16]}-{sequence:04d}",
            "idempotency_key": request_key,
            "sequence": sequence,
            "task_id": task_id,
            "task_sha256": latest["task_sha256"],
            "source_sha": source_sha,
            "project_root": ROOT,
            "mission_queue": QUEUE,
            "previous_state": current,
            "state": target_state,
            "expected_state": expected_state,
            "lease_seconds": lease_seconds,
            "lease_expires_at_utc": lease_expires_at_utc,
            "actor": actor,
            "reason": reason,
            "occurred_at_utc": occurred_utc,
            "occurred_at_tehran": occurred_tehran,
        }
        record["record_sha256"] = _digest(record)
        saved = self._append_verified(record)
        if target_state in COMPENSATION_STATES:
            self._ensure_compensation(record, source_sha)
        return saved

    def execute_bounded(self, task, executor_task, executor, execution_context, actor="RUNNER", lease_seconds=600):
        """Run one already-allowlisted TaskExecutor action inside the lifecycle.

        The action implementation remains responsible for its own CLAIM/RESULT
        records. This wrapper only marks SUCCEEDED after an independent RESULT
        read-back; any missing/blocked result becomes FAILED/BLOCKED + compensation.
        """
        task_sha = self._validate_task(task)
        if not isinstance(executor_task, dict):
            raise TaskLifecycleError("executor task must be an object")
        if executor_task.get("task_id") != task.get("task_id"):
            raise TaskLifecycleError("lifecycle and executor task IDs must match")
        # The task definition is immutable intake metadata; the executor task pins
        # the exact source SHA for this execution attempt.
        source_sha = executor_task.get("source_sha")
        if not isinstance(source_sha, str) or not SHA_RE.fullmatch(source_sha):
            raise TaskLifecycleError("executor task must provide a valid source SHA")
        if executor_task.get("project_root") != ROOT or executor_task.get("mission_queue") != QUEUE:
            raise TaskLifecycleError("executor task must remain on the sole root and queue")
        history = self._task_history(task["task_id"])
        if history and history[-1].get("state") != "OPEN":
            raise TaskLifecycleError("existing task is not OPEN; use recovery, never replay execution blindly")
        self.create(task, source_sha)
        self.transition(
            task["task_id"], "READY", source_sha, "PALANG_YAAR", "VALIDATED_FOR_EXECUTION",
            expected_state="OPEN",
        )
        self.claim(task["task_id"], source_sha, actor=actor, lease_seconds=lease_seconds)
        self.transition(
            task["task_id"], "RUNNING", source_sha, actor, "ALLOWLISTED_ACTION_STARTED",
            expected_state="CLAIMED",
        )
        try:
            result = executor.execute(executor_task, execution_context)
        except Exception as exc:
            result_rows = [
                row for row in self._all()
                if row.get("record_type") == "RESULT" and row.get("task_id") == task["task_id"]
            ]
            latest_result = result_rows[-1] if result_rows else None
            target = "BLOCKED" if latest_result else "FAILED"
            state_record = self.transition(
                task["task_id"], target, source_sha, "RUNNER",
                f"EXECUTOR_EXCEPTION_{type(exc).__name__}", expected_state="RUNNING",
            )
            return {
                "status": target,
                "task_state_record": state_record,
                "result_record_id": latest_result.get("record_id") if latest_result else None,
                "error_code": type(exc).__name__,
                "quota_state": "UNUSED",
            }
        if not isinstance(result, dict):
            result = {}
        result_id = result.get("record_id")
        stored = self._verified_result(task["task_id"], source_sha, result_id)
        verified = (
            isinstance(stored, dict)
            and stored.get("result_sha256") == result.get("result_sha256")
            and isinstance(result.get("result_ref"), str)
            and bool(result["result_ref"].strip())
        )
        if not verified:
            state_record = self.transition(
                task["task_id"], "BLOCKED", source_sha, "WATCHDOG",
                "EXECUTED_RESULT_READBACK_MISSING_OR_MISMATCHED", expected_state="RUNNING",
            )
            return {
                "status": "BLOCKED",
                "task_state_record": state_record,
                "result_record_id": result_id,
                "error_code": "RESULT_READBACK_NOT_VERIFIED",
                "quota_state": "UNUSED",
            }
        state_record = self.transition(
            task["task_id"], "SUCCEEDED", source_sha, "RUNNER",
            "EXECUTED_RESULT_READBACK_VERIFIED", expected_state="RUNNING",
        )
        delivery = self.delivery_transition(
            task["task_id"], "PREPARED", source_sha, "PALANG_YAAR",
            result_id, "RESULT_READY_FOR_DELIVERY",
        )
        return {
            "status": "SUCCEEDED",
            "task_state_record": state_record,
            "result_record_id": result_id,
            "result_ref": result["result_ref"],
            "delivery_state": delivery["state"],
            "delivery_record_id": delivery["record_id"],
            "quota_state": "UNUSED_PENDING_EXACT_HEAD_CI_AND_REQUIRED_RECEIPTS",
        }

    def claim(self, task_id, source_sha, actor="RUNNER", lease_seconds=600):
        """Claim a READY task with a bounded lease; queue workers must be serialized."""
        return self.transition(
            task_id, "CLAIMED", source_sha, actor, "WORKER_CLAIM",
            expected_state="READY", lease_seconds=lease_seconds,
        )

    def recover_expired_claim(self, task_id, source_sha, now_utc):
        """Turn a crashed/stuck CLAIMED or RUNNING task into BLOCKED + compensation."""
        history = self._task_history(task_id)
        if not history:
            raise TaskLifecycleError("task does not exist in the shared queue ledger")
        latest = history[-1]
        if latest.get("state") not in {"CLAIMED", "RUNNING"}:
            return {"decision": "NO_ACTIVE_CLAIM", "state": latest.get("state")}
        expiry = latest.get("lease_expires_at_utc")
        if not isinstance(expiry, str) or not expiry.endswith("Z"):
            raise TaskLifecycleError("active claim has no canonical UTC lease expiry")
        if not isinstance(now_utc, str) or not now_utc.endswith("Z"):
            raise TaskLifecycleError("recovery time must use canonical UTC-Z")
        try:
            now = datetime.fromisoformat(now_utc.replace("Z", "+00:00"))
            expires = datetime.fromisoformat(expiry.replace("Z", "+00:00"))
        except (AttributeError, TypeError, ValueError) as exc:
            raise TaskLifecycleError("recovery requires valid UTC timestamps") from exc
        if now.tzinfo is None or now.utcoffset() is None or now.utcoffset().total_seconds() != 0:
            raise TaskLifecycleError("recovery time must be timezone-aware UTC")
        if now < expires:
            return {
                "decision": "LEASE_ACTIVE",
                "state": latest["state"],
                "lease_expires_at_utc": expiry,
            }
        blocked = self.transition(
            task_id, "BLOCKED", source_sha, "WATCHDOG", "WORKER_LEASE_EXPIRED",
            expected_state=latest["state"],
        )
        return {
            "decision": "RECOVERED_TO_COMPENSATION",
            "state_record": blocked,
            "compensation": next(
                row for row in self._all()
                if row.get("record_type") == "COMPENSATION" and row.get("source_task_id") == task_id
            ),
        }

    def _ensure_compensation(self, failed_record, source_sha):
        task_id = failed_record["task_id"]
        rows = [r for r in self._all() if r.get("record_type") == "COMPENSATION" and r.get("source_task_id") == task_id]
        if rows:
            return rows[0]
        key = _digest({"source_task_id": task_id, "failure_record_id": failed_record["record_id"]})
        occurred_utc, occurred_tehran = _times(self.clock)
        record = {
            "record_id": f"COMPENSATION-{key[:20]}",
            "record_type": "COMPENSATION",
            "event_anchor_id": f"EVT-COMP-{key[:16]}",
            "time_anchor_id": f"TIME-COMP-{key[:16]}",
            "idempotency_key": key,
            "source_task_id": task_id,
            "source_failure_record_id": failed_record["record_id"],
            "source_sha": source_sha,
            "project_root": ROOT,
            "mission_queue": QUEUE,
            "status": "OPEN",
            "quota_count": 0,
            "quota_state": "UNUSED",
            "occurred_at_utc": occurred_utc,
            "occurred_at_tehran": occurred_tehran,
            "next_action": "REQUEUE_COMPENSATION_IN_NEXT_051",
        }
        record["record_sha256"] = _digest(record)
        return self._append_verified(record)

    def delivery_transition(self, task_id, target_state, source_sha, actor,
                            result_record_id, reason, ack_evidence_ref=None):
        if target_state not in DELIVERY_STATES:
            raise TaskLifecycleError("unknown delivery state")
        if not isinstance(source_sha, str) or not SHA_RE.fullmatch(source_sha):
            raise TaskLifecycleError("valid source SHA required")
        if not all(isinstance(x, str) and x.strip() for x in (actor, result_record_id, reason)):
            raise TaskLifecycleError("actor, result_record_id and reason are required")
        if target_state == "ACKNOWLEDGED":
            if actor != "OWNER":
                raise TaskLifecycleError("only an explicit OWNER actor may acknowledge delivery")
            if not isinstance(ack_evidence_ref, str) or not (
                ack_evidence_ref.startswith("https://") or ack_evidence_ref.startswith("owner-ack://")
            ):
                raise TaskLifecycleError("ACKNOWLEDGED requires an independent owner ACK evidence reference")
        task_history = self._task_history(task_id)
        if not task_history:
            raise TaskLifecycleError("delivery task does not exist in the shared queue ledger")
        if task_history[-1].get("state") != "SUCCEEDED":
            raise TaskLifecycleError("delivery requires a SUCCEEDED task")
        if task_history[0].get("source_sha") != source_sha:
            raise TaskLifecycleError("delivery source SHA differs from the task's pinned source")
        if self._verified_result(task_id, source_sha, result_record_id) is None:
            raise TaskLifecycleError("delivery requires a hash-valid, independently read-back EXECUTED result record")
        history = self._delivery_history(task_id)
        if history and history[-1].get("result_record_id") != result_record_id:
            raise TaskLifecycleError("delivery result record cannot change within one delivery chain")
        current = history[-1]["state"] if history else None
        request_key = _digest({
            "task_id": task_id, "target_state": target_state, "source_sha": source_sha,
            "actor": actor, "result_record_id": result_record_id, "reason": reason,
            "ack_evidence_ref": ack_evidence_ref,
        })
        replay = [r for r in history if r.get("idempotency_key") == request_key]
        if replay:
            return replay[0]
        if current is None and target_state != "PREPARED":
            raise TaskLifecycleError("delivery must begin at PREPARED")
        if current is not None and target_state not in DELIVERY_TRANSITIONS[current]:
            raise TaskLifecycleError(f"illegal delivery transition: {current} -> {target_state}")
        occurred_utc, occurred_tehran = _times(self.clock)
        sequence = len(history) + 1
        record = {
            "record_id": f"DELIVERY-{task_id}-{sequence:04d}",
            "record_type": "TASK_DELIVERY",
            "event_anchor_id": f"EVT-DELIVERY-{request_key[:16]}-{sequence:04d}",
            "time_anchor_id": f"TIME-DELIVERY-{request_key[:16]}-{sequence:04d}",
            "idempotency_key": request_key,
            "sequence": sequence,
            "task_id": task_id,
            "result_record_id": result_record_id,
            "source_sha": source_sha,
            "project_root": ROOT,
            "mission_queue": QUEUE,
            "previous_state": current,
            "state": target_state,
            "actor": actor,
            "reason": reason,
            "ack_evidence_ref": ack_evidence_ref,
            "occurred_at_utc": occurred_utc,
            "occurred_at_tehran": occurred_tehran,
        }
        record["record_sha256"] = _digest(record)
        return self._append_verified(record)
