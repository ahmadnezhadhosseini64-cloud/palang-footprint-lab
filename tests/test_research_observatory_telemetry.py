import hashlib
import json
import unittest
from contextlib import contextmanager
from unittest.mock import patch

from adapters.research_observatory.telemetry import (
    _parse_otlp_headers, _verified_result_projection, build_otlp_tracer, export_event, export_verified_claim, export_verified_result, make_event, _verified_claim_projection, resolve_otlp_trace_endpoint,
)

SHA = "a" * 40
UTC = "2026-12-31T11:18:00Z"


class FakeSpan:
    def __init__(self):
        self.attributes = {}
    def set_attribute(self, key, value):
        self.attributes[key] = value


class FakeTracer:
    def __init__(self):
        self.span = FakeSpan()
    @contextmanager
    def start_as_current_span(self, name):
        self.name = name
        yield self.span


class FakeProvider:
    def __init__(self):
        self.flushed = False
        self.closed = False
    def force_flush(self):
        self.flushed = True
    def shutdown(self):
        self.closed = True


class ResearchObservatoryTelemetryTests(unittest.TestCase):
    def event(self, **overrides):
        fields = dict(
            event_id="EVT-0398.411", engine="RAHM", phase="B",
            status="COMPLETED", source_sha=SHA, observed_at=UTC,
            attributes={"repo_role": "executor", "test_result": "PASS"},
        )
        fields.update(overrides)
        return make_event(**fields)

    def test_four_engines_and_three_phases(self):
        for engine in ("MOTHER", "RAHM", "MASTER", "LAB"):
            for phase in ("A", "B", "C"):
                event = self.event(engine=engine, phase=phase)
                self.assertEqual(event["engine"], engine)
                self.assertEqual(event["phase"], phase)
                self.assertEqual(len(event["trace_id"]), 32)
                self.assertEqual(len(event["span_id"]), 16)

    def test_duplicate_ids_are_not_deduplicated_by_projection(self):
        first = self.event(status="COMPLETED")
        second = self.event(status="FAILED")
        projections = [first, second]
        self.assertEqual(len(projections), 2)
        self.assertEqual(projections[0]["event_id"], projections[1]["event_id"])
        self.assertNotEqual(projections[0]["status"], projections[1]["status"])

    def test_private_or_unknown_attributes_rejected(self):
        with self.assertRaisesRegex(ValueError, "unsafe"):
            self.event(attributes={"prompt": "private owner data"})

    def test_invalid_trace_identity_and_non_utc_time_rejected(self):
        with self.assertRaisesRegex(ValueError, "trace_id"):
            self.event(trace_id="not-a-trace-id")
        with self.assertRaisesRegex(ValueError, "UTC"):
            self.event(observed_at="2026-12-31T14:48:00+03:30")

    def test_negative_duration_rejected(self):
        with self.assertRaisesRegex(ValueError, "duration_ms"):
            self.event(attributes={"duration_ms": -1})

    def test_otlp_is_opt_in_and_headers_are_parsed(self):
        tracer, provider = build_otlp_tracer(endpoint=None, headers=None)
        self.assertIsNone(tracer)
        self.assertIsNone(provider)
        self.assertFalse(export_event(tracer, self.event()))
        self.assertEqual(
            resolve_otlp_trace_endpoint("https://cloud.langfuse.com/api/public/otel"),
            "https://cloud.langfuse.com/api/public/otel/v1/traces",
        )
        self.assertEqual(
            resolve_otlp_trace_endpoint("https://collector.example/v1/traces"),
            "https://collector.example/v1/traces",
        )
        self.assertEqual(
            resolve_otlp_trace_endpoint(
                "https://cloud.langfuse.com/api/public/otel",
                "https://collector.example/v1/traces",
            ),
            "https://collector.example/v1/traces",
        )
        headers = _parse_otlp_headers(
            "Authorization=Bearer secret,langfuse-project-id=project,x-langfuse-ingestion-version=4"
        )
        self.assertEqual(headers["Authorization"], "Bearer secret")
        self.assertEqual(headers["x-langfuse-ingestion-version"], "4")

    def canonical_result_pair(self):
        key = "b" * 64
        result = {
            "record_id": f"RESULT-{key}-1",
            "record_type": "RESULT",
            "event_anchor_id": "EVT-EXEC-" + key[:16] + "-RESULT-001",
            "time_anchor_id": "TIME-EXEC-" + key[:16] + "-RESULT-001",
            "occurred_at_utc": UTC,
            "occurred_at_tehran": "2026-12-31T14:48:00+03:30",
            "idempotency_key": key,
            "attempt": 1,
            "task_id": "PALANG-DAILY-ENGINE-TASK",
            "source_intake_id": "OWNER-DAILY-ENGINE-AUDIT-20261205-001",
            "parent_receipt_id": "READBACK-" + "c" * 64 + "-2",
            "phase_id": "B-20261231",
            "project_root": "POINT-0/GOLDEN",
            "mission_queue": "NEXT-051",
            "connection_id": "PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001",
            "source_sha": SHA,
            "status": "EXECUTED",
            "error_code": None,
            "observations": [],
            "quota_count": 0,
            "quota_state": "UNUSED",
            "delivery_state": "PREPARED",
            "user_ack": "NOT_RECEIVED",
            "gpr": "OFF",
        }
        payload = json.dumps(result, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        result["result_sha256"] = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        readback = {
            "record_id": f"READBACK-{key}-1",
            "record_type": "READBACK",
            "claim_record_id": f"CLAIM-{key}-1",
            "result_record_id": result["record_id"],
            "result_sha256": result["result_sha256"],
            "result_status": result["status"],
            "task_id": result["task_id"],
            "phase_id": result["phase_id"],
            "source_sha": result["source_sha"],
            "parent_receipt_id": result["parent_receipt_id"],
            "project_root": result["project_root"],
            "mission_queue": result["mission_queue"],
            "connection_id": result["connection_id"],
            "status": "READBACK_VERIFIED",
        }
        return result, readback

    def test_verified_result_requires_exact_readback_and_digest(self):
        result, readback = self.canonical_result_pair()
        self.assertEqual(export_verified_result(result, readback, engine="RAHM", repo_role="executor"), "DISABLED")
        changed = dict(result, status="BLOCKED")
        with self.assertRaisesRegex(ValueError, "digest mismatch"):
            export_verified_result(changed, readback, engine="RAHM", repo_role="executor")
        wrong_readback = dict(readback, result_status="BLOCKED")
        with self.assertRaisesRegex(ValueError, "identity mismatch"):
            export_verified_result(result, wrong_readback, engine="RAHM", repo_role="executor")

    def test_verified_result_is_exported_after_canonical_readback(self):
        result, readback = self.canonical_result_pair()
        tracer = FakeTracer()
        provider = FakeProvider()
        with patch("adapters.research_observatory.telemetry.build_otlp_tracer", return_value=(tracer, provider)):
            status = export_verified_result(result, readback, engine="RAHM", repo_role="executor", run_id="12345")
        self.assertEqual(status, "EXPORTED")
        self.assertTrue(provider.flushed)
        self.assertTrue(provider.closed)
        self.assertEqual(tracer.name, "palang.rahm.B")
        self.assertEqual(tracer.span.attributes["palang.canonical_event_id"], result["event_anchor_id"])
        self.assertNotIn("palang.trace_id", tracer.span.attributes)
        self.assertNotIn("palang.span_id", tracer.span.attributes)
        self.assertEqual(tracer.span.attributes["palang.gate_state"], "READBACK_VERIFIED")
        self.assertNotIn("quota_count", tracer.span.attributes)


    def test_only_approved_repo_roles_are_exportable(self):
        with self.assertRaisesRegex(ValueError, "repo_role"):
            self.event(attributes={"repo_role": "unknown-external-repo"})

    def test_blocked_result_emits_only_safe_reason_code(self):
        result, readback = self.canonical_result_pair()
        result["status"] = "BLOCKED"
        result["error_code"] = "TimeoutError"
        payload = json.dumps(
            {key: value for key, value in result.items() if key != "result_sha256"},
            ensure_ascii=False, sort_keys=True, separators=(",", ":"),
        )
        result["result_sha256"] = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        readback.update({
            "status": "READBACK_BLOCKED",
            "result_status": "BLOCKED",
            "result_sha256": result["result_sha256"],
        })
        event = _verified_result_projection(result, readback, engine="RAHM", repo_role="executor")
        self.assertEqual(event["status"], "BLOCKED")
        self.assertEqual(event["attributes"]["reason_code"], "TimeoutError")
        self.assertNotIn("error_code", event["attributes"])

    def test_verified_projection_uses_exact_receipt_lineage_and_stable_span_identity(self):
        result, readback = self.canonical_result_pair()
        first = _verified_result_projection(result, readback, engine="RAHM", repo_role="executor")
        second = _verified_result_projection(result, readback, engine="RAHM", repo_role="executor")
        self.assertEqual(first["parent_event_id"], result["parent_receipt_id"])
        self.assertEqual(first["span_id"], second["span_id"])
        self.assertEqual(first["trace_id"], second["trace_id"])
        wrong_id = dict(readback, record_id="READBACK-" + "c" * 64 + "-1")
        with self.assertRaisesRegex(ValueError, "READBACK identity"):
            _verified_result_projection(result, wrong_id, engine="RAHM", repo_role="executor")

    def test_quota_delivery_ack_and_gpr_invariants_must_remain_unchanged(self):
        result, readback = self.canonical_result_pair()
        for field, value in (
            ("quota_count", 1), ("quota_state", "USED"),
            ("delivery_state", "SENT"), ("user_ack", "ACKNOWLEDGED"), ("gpr", "ON"),
        ):
            with self.subTest(field=field):
                bad = dict(result, **{field: value})
                payload = {key: item for key, item in bad.items() if key != "result_sha256"}
                bad["result_sha256"] = hashlib.sha256(
                    json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
                ).hexdigest()
                bad_readback = dict(readback, result_sha256=bad["result_sha256"])
                with self.assertRaisesRegex(ValueError, "quota, delivery"):
                    _verified_result_projection(bad, bad_readback, engine="RAHM", repo_role="executor")

    def test_false_otlp_flush_is_not_reported_as_exported(self):
        result, readback = self.canonical_result_pair()
        class FlushFailureProvider:
            def __init__(self):
                self.closed = False
            def force_flush(self):
                return False
            def shutdown(self):
                self.closed = True
        tracer = FakeTracer()
        provider = FlushFailureProvider()
        with patch("adapters.research_observatory.telemetry.build_otlp_tracer", return_value=(tracer, provider)):
            status = export_verified_result(result, readback, engine="RAHM", repo_role="executor")
        self.assertEqual(status, "EXPORT_FAILED:RuntimeError")
        self.assertTrue(provider.closed)

    def test_export_rejects_unknown_top_level_fields(self):
        tracer = FakeTracer()
        event = self.event()
        event["private_payload"] = "not allowed"
        with self.assertRaisesRegex(ValueError, "event fields"):
            export_event(tracer, event)

    def test_export_sends_only_allowlisted_metadata(self):
        tracer = FakeTracer()
        event = self.event()
        self.assertTrue(export_event(tracer, event))
        self.assertEqual(tracer.name, "palang.rahm.B")
        self.assertEqual(tracer.span.attributes["palang.canonical_event_id"], "EVT-0398.411")
        self.assertEqual(tracer.span.attributes["palang.canonical_trace_key"], event["trace_id"])
        self.assertEqual(tracer.span.attributes["palang.canonical_span_key"], event["span_id"])
        self.assertEqual(tracer.span.attributes["langfuse.observation.type"], "span")
        self.assertEqual(tracer.span.attributes["langfuse.observation.metadata.canonical_event_id"], "EVT-0398.411")
        self.assertEqual(tracer.span.attributes["langfuse.observation.metadata.palang_engine"], "RAHM")
        self.assertNotIn("palang.trace_id", tracer.span.attributes)
        self.assertNotIn("palang.span_id", tracer.span.attributes)
        self.assertEqual(tracer.span.attributes["palang.test_result"], "PASS")
        self.assertNotIn("prompt", tracer.span.attributes)



    def claim_pair(self):
        key = "d" * 64
        claim = {
            "record_id": f"CLAIM-{key}-1",
            "record_type": "CLAIM",
            "event_anchor_id": "EVT-EXEC-" + key[:16] + "-CLAIM-001",
            "time_anchor_id": "TIME-EXEC-" + key[:16] + "-CLAIM-001",
            "occurred_at_utc": UTC,
            "occurred_at_tehran": "2026-12-31T14:48:00+03:30",
            "idempotency_key": key,
            "attempt": 1,
            "task_id": "PALANG-DAILY-ENGINE-TASK",
            "source_intake_id": "OWNER-DAILY-ENGINE-AUDIT-20261205-001",
            "parent_receipt_id": "OWNER-APPROVED-PARENT-RECEIPT",
            "phase_id": "B-20261231",
            "project_root": "POINT-0/GOLDEN",
            "mission_queue": "NEXT-051",
            "connection_id": "PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001",
            "source_sha": SHA,
            "action_sha256": "e" * 64,
            "status": "CLAIMED",
        }
        return claim, dict(claim)

    def test_verified_claim_requires_exact_readback_and_exports_started_span(self):
        claim, observed = self.claim_pair()
        event = _verified_claim_projection(claim, observed, engine="RAHM", repo_role="executor")
        self.assertEqual(event["status"], "STARTED")
        self.assertEqual(event["attributes"]["gate_state"], "CLAIM_READBACK_VERIFIED")
        self.assertEqual(event["parent_event_id"], claim["parent_receipt_id"])
        wrong = dict(observed, source_sha="f" * 40)
        with self.assertRaisesRegex(ValueError, "read-back mismatch"):
            _verified_claim_projection(claim, wrong, engine="RAHM", repo_role="executor")

        tracer = FakeTracer()
        provider = FakeProvider()
        with patch("adapters.research_observatory.telemetry.build_otlp_tracer", return_value=(tracer, provider)):
            status = export_verified_claim(claim, observed, engine="RAHM", repo_role="executor", run_id="12345")
        self.assertEqual(status, "EXPORTED")
        self.assertEqual(tracer.name, "palang.rahm.B")
        self.assertEqual(tracer.span.attributes["palang.palang_status"], "STARTED")
        self.assertEqual(tracer.span.attributes["palang.gate_state"], "CLAIM_READBACK_VERIFIED")
        self.assertTrue(provider.flushed)
        self.assertTrue(provider.closed)


if __name__ == "__main__":
    unittest.main()
