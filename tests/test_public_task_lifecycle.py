import hashlib
import json
import unittest

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "task_engine_model"))
from task_lifecycle import TaskLifecycle, TaskLifecycleError

SHA = "a" * 40


class MemoryLedger:
    """Deterministic synthetic append-only ledger for the portable reference model."""
    def __init__(self):
        self.rows = []

    def records(self):
        return list(self.rows)

    def read(self, record_id):
        matches = [row for row in self.rows if row.get("record_id") == record_id]
        if len(matches) > 1:
            raise AssertionError("duplicate record id")
        return matches[0] if matches else None

    def append(self, record):
        if self.read(record["record_id"]) is not None:
            raise AssertionError("record id already exists")
        self.rows.append(dict(record))
        return f"memory-ledger://record-{len(self.rows)}"


class TaskLifecycleTests(unittest.TestCase):
    def setUp(self):
        self.ledger = MemoryLedger()
        self.ticks = iter([
            "2026-12-10T00:00:00Z",
            "2026-12-10T00:00:01Z",
            "2026-12-10T00:00:02Z",
            "2026-12-10T00:00:03Z",
            "2026-12-10T00:00:04Z",
            "2026-12-10T00:00:05Z",
            "2026-12-10T00:00:06Z",
            "2026-12-10T00:00:07Z",
            "2026-12-10T00:00:08Z",
        ])
        self.engine = TaskLifecycle(self.ledger, clock=lambda: next(self.ticks))
        self.task = {
            "task_id": "TASK-ENGINE-001",
            "source_intake_id": "IN-OWNER-001",
            "parent_receipt_id": "ISSUE161-OWNER-CHECKPOINT",
            "project_root": "POINT-0/GOLDEN",
            "mission_queue": "NEXT-051",
            "priority": "NEXT_AVAILABLE",
        }

    def create_ready_task(self):
        created = self.engine.create(self.task, SHA)
        self.assertEqual(created["state"], "OPEN")
        return self.engine.transition(
            self.task["task_id"], "READY", SHA, "PALANG_YAAR", "validated and queued",
            expected_state="OPEN",
        )

    def append_executed_result(self, result_id):
        row = {
            "record_id": result_id,
            "record_type": "RESULT",
            "status": "EXECUTED",
            "source_sha": SHA,
            "task_id": self.task["task_id"],
        }
        canonical = json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        row["result_sha256"] = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        self.ledger.append(row)
        return row

    def run_to_success(self, result_id="RESULT-001"):
        self.create_ready_task()
        self.engine.transition(self.task["task_id"], "CLAIMED", SHA, "RUNNER", "worker claim")
        self.engine.transition(self.task["task_id"], "RUNNING", SHA, "RUNNER", "allowlisted action started")
        self.append_executed_result(result_id)
        return self.engine.transition(
            self.task["task_id"], "SUCCEEDED", SHA, "RUNNER", "result verified",
            expected_state="RUNNING",
        )

    def test_append_only_lifecycle_and_exact_readback(self):
        self.run_to_success()
        states = [r["state"] for r in self.engine._task_history(self.task["task_id"])]
        self.assertEqual(states, ["OPEN", "READY", "CLAIMED", "RUNNING", "SUCCEEDED"])
        self.assertTrue(all(r["record_sha256"] for r in self.engine._task_history(self.task["task_id"])))
        self.assertTrue(all(r["event_anchor_id"].startswith("EVT-") for r in self.engine._task_history(self.task["task_id"])))
        self.assertTrue(all(r["time_anchor_id"].startswith("TIME-") for r in self.engine._task_history(self.task["task_id"])))

    def test_task_creation_is_idempotent_and_identity_immutable(self):
        first = self.engine.create(self.task, SHA)
        second = self.engine.create(self.task, SHA)
        self.assertEqual(first["record_id"], second["record_id"])
        changed = dict(self.task, priority="URGENT")
        with self.assertRaisesRegex(TaskLifecycleError, "different immutable task"):
            self.engine.create(changed, SHA)
        self.assertEqual(len(self.ledger.rows), 1)

    def test_illegal_transition_fails_closed(self):
        self.engine.create(self.task, SHA)
        with self.assertRaisesRegex(TaskLifecycleError, "illegal task transition"):
            self.engine.transition(self.task["task_id"], "RUNNING", SHA, "RUNNER", "skip required claim")
        with self.assertRaisesRegex(TaskLifecycleError, "SUCCEEDED requires"):
            self.engine.transition(self.task["task_id"], "SUCCEEDED", SHA, "RUNNER", "skip execution")
        self.assertEqual(len(self.ledger.rows), 1)

    def test_failure_creates_one_open_compensation_and_retry_is_idempotent(self):
        self.create_ready_task()
        self.engine.transition(self.task["task_id"], "CLAIMED", SHA, "RUNNER", "claim")
        self.engine.transition(self.task["task_id"], "RUNNING", SHA, "RUNNER", "start")
        failed = self.engine.transition(self.task["task_id"], "FAILED", SHA, "RUNNER", "runner process failed")
        replay = self.engine.transition(self.task["task_id"], "FAILED", SHA, "RUNNER", "runner process failed")
        compensations = [r for r in self.ledger.rows if r["record_type"] == "COMPENSATION"]
        self.assertEqual(failed["record_id"], replay["record_id"])
        self.assertEqual(len(compensations), 1)
        self.assertEqual(compensations[0]["status"], "OPEN")
        self.assertEqual(compensations[0]["quota_count"], 0)
        self.assertEqual(compensations[0]["quota_state"], "UNUSED")
        self.assertEqual(compensations[0]["mission_queue"], "NEXT-051")

    def test_same_failure_after_a_real_retry_is_a_new_event(self):
        self.engine = TaskLifecycle(
            self.ledger, clock=lambda: "2026-12-10T00:00:00Z"
        )
        self.create_ready_task()
        self.engine.transition(self.task["task_id"], "CLAIMED", SHA, "RUNNER", "claim 1")
        self.engine.transition(self.task["task_id"], "RUNNING", SHA, "RUNNER", "start 1")
        first = self.engine.transition(
            self.task["task_id"], "FAILED", SHA, "RUNNER", "same failure",
        )
        replay = self.engine.transition(
            self.task["task_id"], "FAILED", SHA, "RUNNER", "same failure",
        )
        self.assertEqual(first["record_id"], replay["record_id"])
        self.engine.transition(self.task["task_id"], "READY", SHA, "PALANG_YAAR", "retry")
        self.engine.transition(self.task["task_id"], "CLAIMED", SHA, "RUNNER", "claim 2")
        self.engine.transition(self.task["task_id"], "RUNNING", SHA, "RUNNER", "start 2")
        second = self.engine.transition(
            self.task["task_id"], "FAILED", SHA, "RUNNER", "same failure",
        )
        self.assertNotEqual(first["record_id"], second["record_id"])
        failures = [
            row for row in self.engine._task_history(self.task["task_id"])
            if row["state"] == "FAILED"
        ]
        self.assertEqual(len(failures), 2)
        compensations = [r for r in self.ledger.rows if r["record_type"] == "COMPENSATION"]
        self.assertEqual(len(compensations), 1)

    def test_expired_worker_lease_recovers_to_blocked_and_compensation(self):
        self.engine = TaskLifecycle(
            self.ledger, clock=lambda: "2026-12-10T00:00:00Z"
        )
        self.engine.create(self.task, SHA)
        self.engine.transition(
            self.task["task_id"], "READY", SHA, "PALANG_YAAR", "validated",
            expected_state="OPEN",
        )
        claimed = self.engine.claim(self.task["task_id"], SHA, lease_seconds=30)
        self.assertEqual(claimed["lease_expires_at_utc"], "2026-12-10T00:00:30Z")
        active = self.engine.recover_expired_claim(
            self.task["task_id"], SHA, "2026-12-10T00:00:20Z"
        )
        self.assertEqual(active["decision"], "LEASE_ACTIVE")
        self.engine.transition(
            self.task["task_id"], "RUNNING", SHA, "RUNNER", "started",
        )
        recovered = self.engine.recover_expired_claim(
            self.task["task_id"], SHA, "2026-12-10T00:00:31Z"
        )
        self.assertEqual(recovered["decision"], "RECOVERED_TO_COMPENSATION")
        self.assertEqual(recovered["state_record"]["state"], "BLOCKED")
        self.assertEqual(recovered["compensation"]["status"], "OPEN")
        self.assertEqual(recovered["compensation"]["quota_state"], "UNUSED")
        again = self.engine.recover_expired_claim(
            self.task["task_id"], SHA, "2026-12-10T00:01:00Z"
        )
        self.assertEqual(again["decision"], "NO_ACTIVE_CLAIM")

    def test_bounded_executor_integration_requires_result_readback_and_prepares_delivery(self):
        self.engine = TaskLifecycle(
            self.ledger, clock=lambda: "2026-12-10T00:00:00Z"
        )

        class SuccessfulExecutor:
            def __init__(self, ledger):
                self.ledger = ledger

            def execute(self, executor_task, execution_context):
                row = {
                    "record_id": "RESULT-EXEC-001",
                    "record_type": "RESULT",
                    "task_id": executor_task["task_id"],
                    "source_sha": executor_task["source_sha"],
                    "status": "EXECUTED",
                }
                canonical = json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
                row["result_sha256"] = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
                self.ledger.append(row)
                return {
                    **row,
                    "result_ref": "memory-ledger://result/99",
                }

        executor_task = {
            "task_id": self.task["task_id"],
            "source_sha": SHA,
            "project_root": "POINT-0/GOLDEN",
            "mission_queue": "NEXT-051",
            "action": {"type": "VERIFY_FOUR_REPO_ANCHOR"},
        }
        result = self.engine.execute_bounded(
            self.task, executor_task, SuccessfulExecutor(self.ledger), "synthetic-context"
        )
        self.assertEqual(result["status"], "SUCCEEDED")
        self.assertEqual(result["delivery_state"], "PREPARED")
        self.assertEqual(
            self.engine._task_history(self.task["task_id"])[-1]["state"], "SUCCEEDED"
        )
        self.assertEqual(
            self.engine._delivery_history(self.task["task_id"])[-1]["state"], "PREPARED"
        )
        self.assertEqual(
            self.engine._delivery_history(self.task["task_id"])[-1]["ack_evidence_ref"], None
        )

    def test_bounded_executor_failure_creates_compensation_without_false_success(self):
        self.engine = TaskLifecycle(
            self.ledger, clock=lambda: "2026-12-10T00:00:00Z"
        )

        class BrokenExecutor:
            def execute(self, executor_task, execution_context):
                raise RuntimeError("runner unavailable")

        executor_task = {
            "task_id": self.task["task_id"],
            "source_sha": SHA,
            "project_root": "POINT-0/GOLDEN",
            "mission_queue": "NEXT-051",
            "action": {"type": "VERIFY_FOUR_REPO_ANCHOR"},
        }
        result = self.engine.execute_bounded(
            self.task, executor_task, BrokenExecutor(), "synthetic-context"
        )
        self.assertEqual(result["status"], "FAILED")
        self.assertEqual(result["quota_state"], "UNUSED")
        self.assertEqual(
            self.engine._task_history(self.task["task_id"])[-1]["state"], "FAILED"
        )
        compensation = [
            row for row in self.ledger.rows if row.get("record_type") == "COMPENSATION"
        ]
        self.assertEqual(len(compensation), 1)
        self.assertEqual(compensation[0]["quota_state"], "UNUSED")

    def test_succeeded_requires_hash_valid_result_and_independent_readback(self):
        self.create_ready_task()
        self.engine.transition(self.task["task_id"], "CLAIMED", SHA, "RUNNER", "claim")
        self.engine.transition(self.task["task_id"], "RUNNING", SHA, "RUNNER", "start")
        with self.assertRaisesRegex(TaskLifecycleError, "SUCCEEDED requires"):
            self.engine.transition(
                self.task["task_id"], "SUCCEEDED", SHA, "RUNNER", "skip result",
                expected_state="RUNNING",
            )
        row = self.append_executed_result("RESULT-GUARD-001")
        row["result_sha256"] = "0" * 64
        self.ledger.rows[-1] = row
        with self.assertRaisesRegex(TaskLifecycleError, "SUCCEEDED requires"):
            self.engine.transition(
                self.task["task_id"], "SUCCEEDED", SHA, "RUNNER", "tampered result",
                expected_state="RUNNING",
            )
        canonical = json.dumps(
            {key: value for key, value in row.items() if key != "result_sha256"},
            ensure_ascii=False, sort_keys=True, separators=(",", ":"),
        )
        row["result_sha256"] = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        self.ledger.rows[-1] = row
        succeeded = self.engine.transition(
            self.task["task_id"], "SUCCEEDED", SHA, "RUNNER", "verified result",
            expected_state="RUNNING",
        )
        self.assertEqual(succeeded["state"], "SUCCEEDED")

    def test_delivery_cannot_start_before_task_success(self):
        self.engine.create(self.task, SHA)
        with self.assertRaisesRegex(TaskLifecycleError, "requires a SUCCEEDED task"):
            self.engine.delivery_transition(
                self.task["task_id"], "PREPARED", SHA, "PALANG_YAAR",
                "RESULT-001", "prepare delivery",
            )

    def test_delivery_ack_is_separate_and_requires_evidence(self):
        self.run_to_success()
        prepared = self.engine.delivery_transition(
            self.task["task_id"], "PREPARED", SHA, "PALANG_YAAR",
            "RESULT-001", "result prepared",
        )
        sent = self.engine.delivery_transition(
            self.task["task_id"], "SENT", SHA, "PALANG_YAAR",
            "RESULT-001", "message handed to delivery channel",
        )
        self.assertEqual(prepared["state"], "PREPARED")
        self.assertEqual(sent["state"], "SENT")
        with self.assertRaisesRegex(TaskLifecycleError, "independent owner ACK"):
            self.engine.delivery_transition(
                self.task["task_id"], "ACKNOWLEDGED", SHA, "OWNER",
                "RESULT-001", "owner confirmed", ack_evidence_ref=None,
            )
        ack = self.engine.delivery_transition(
            self.task["task_id"], "ACKNOWLEDGED", SHA, "OWNER",
            "RESULT-001", "owner confirmed",
            ack_evidence_ref="owner-ack://fixture-001",
        )
        self.assertEqual(ack["state"], "ACKNOWLEDGED")
        self.assertEqual(ack["ack_evidence_ref"], "owner-ack://fixture-001")
        task_state = self.engine._task_history(self.task["task_id"])[-1]["state"]
        self.assertEqual(task_state, "SUCCEEDED")

    def test_delivery_unknown_is_not_acknowledged(self):
        self.run_to_success("RESULT-002")
        self.engine.delivery_transition(
            self.task["task_id"], "PREPARED", SHA, "PALANG_YAAR", "RESULT-002", "prepared",
        )
        unknown = self.engine.delivery_transition(
            self.task["task_id"], "DELIVERY_UNKNOWN", SHA, "PALANG_YAAR",
            "RESULT-002", "transport outcome unavailable",
        )
        self.assertEqual(unknown["state"], "DELIVERY_UNKNOWN")
        self.assertIsNone(unknown["ack_evidence_ref"])

    def test_wrong_root_or_queue_rejected_before_write(self):
        with self.assertRaises(TaskLifecycleError):
            self.engine.create(dict(self.task, mission_queue="SECOND-QUEUE"), SHA)
        with self.assertRaises(TaskLifecycleError):
            self.engine.create(dict(self.task, project_root="POINT-0/ALT"), SHA)
        self.assertEqual(self.ledger.rows, [])

    def test_timestamp_pair_uses_same_instant(self):
        row = self.engine.create(self.task, SHA)
        self.assertEqual(row["occurred_at_utc"], "2026-12-10T00:00:00Z")
        self.assertEqual(row["occurred_at_tehran"], "2026-12-10T03:30:00+03:30")


if __name__ == "__main__":
    unittest.main(verbosity=2)
