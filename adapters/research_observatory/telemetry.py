"""Privacy-bounded OpenTelemetry projection for Palang's existing event ledger.

This adapter deliberately does not create or own a ledger. The caller must first
append/read back through the existing canonical EVT-0398 / task-execution ledger,
then pass that verified record here for optional OTLP export.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import secrets
from datetime import datetime
from typing import Any, Mapping

ENGINES = frozenset({"MOTHER", "RAHM", "MASTER", "LAB"})
PHASES = frozenset({"A", "B", "C"})
STATUSES = frozenset({"STARTED", "COMPLETED", "FAILED", "HOLD", "BLOCKED"})
SAFE_ATTRIBUTES = frozenset({
    "run_id", "task_id", "repo_role", "commit_sha", "gate_state",
    "reason_code", "test_suite", "test_result", "duration_ms",
})
_SHA_RE = re.compile(r"^(?:[0-9a-f]{40}|[0-9a-f]{64})$")
_ID_RE = re.compile(r"^[A-Za-z0-9._:-]{1,160}$")
_TRACE_RE = re.compile(r"^[0-9a-f]{32}$")
_SPAN_RE = re.compile(r"^[0-9a-f]{16}$")
_REPO_ROLES = frozenset({"canonical", "executor", "reference", "public-synthetic"})


def _validate_utc(value: str) -> None:
    if not isinstance(value, str):
        raise ValueError("observed_at must be an ISO-8601 UTC timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("observed_at must be an ISO-8601 UTC timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None or parsed.utcoffset().total_seconds() != 0:
        raise ValueError("observed_at must use UTC")


def make_event(*, event_id: str, engine: str, phase: str, status: str, source_sha: str,
               parent_event_id: str | None = None, attributes: Mapping[str, Any] | None = None,
               trace_id: str | None = None, span_id: str | None = None,
               observed_at: str) -> dict[str, Any]:
    """Build an in-memory export projection from an existing canonical event identity."""
    if not isinstance(event_id, str) or not _ID_RE.fullmatch(event_id):
        raise ValueError("invalid event_id")
    if engine not in ENGINES:
        raise ValueError("engine must be one of MOTHER, RAHM, MASTER, LAB")
    if phase not in PHASES:
        raise ValueError("phase must be A, B, or C")
    if status not in STATUSES:
        raise ValueError("invalid status")
    if not isinstance(source_sha, str) or not _SHA_RE.fullmatch(source_sha):
        raise ValueError("source_sha must be a full 40- or 64-character hex SHA")
    if parent_event_id is not None and (not isinstance(parent_event_id, str) or not _ID_RE.fullmatch(parent_event_id)):
        raise ValueError("invalid parent_event_id")
    trace_id = trace_id or secrets.token_hex(16)
    span_id = span_id or secrets.token_hex(8)
    if not _TRACE_RE.fullmatch(trace_id):
        raise ValueError("trace_id must be 32 lowercase hex characters")
    if not _SPAN_RE.fullmatch(span_id):
        raise ValueError("span_id must be 16 lowercase hex characters")
    _validate_utc(observed_at)
    safe = dict(attributes or {})
    unknown = set(safe) - SAFE_ATTRIBUTES
    if unknown:
        raise ValueError("unsafe or unsupported attributes: " + ", ".join(sorted(unknown)))
    if "commit_sha" in safe and not _SHA_RE.fullmatch(str(safe["commit_sha"])):
        raise ValueError("commit_sha must be a full Git SHA")
    if "repo_role" in safe and safe["repo_role"] not in _REPO_ROLES:
        raise ValueError("repo_role is not an approved Palang repository role")
    for key, value in safe.items():
        if not isinstance(value, (str, int, float, bool)) and value is not None:
            raise ValueError(f"attribute {key} must be a scalar")
        if isinstance(value, str) and len(value) > 160:
            raise ValueError(f"attribute {key} exceeds the safe length limit")
        if isinstance(value, float) and (value != value or abs(value) == float("inf")):
            raise ValueError(f"attribute {key} must be finite")
    if "duration_ms" in safe and (not isinstance(safe["duration_ms"], (int, float)) or safe["duration_ms"] < 0):
        raise ValueError("duration_ms must be a non-negative number")
    return {
        "schema": "palang.engine-observation.v1",
        "event_id": event_id,
        "parent_event_id": parent_event_id,
        "trace_id": trace_id,
        "span_id": span_id,
        "engine": engine,
        "phase": phase,
        "status": status,
        "source_sha": source_sha,
        "observed_at": observed_at,
        "attributes": safe,
    }


def _parse_otlp_headers(raw_headers: str | None) -> dict[str, str] | None:
    if not raw_headers:
        return None
    parsed: dict[str, str] = {}
    for item in raw_headers.split(","):
        key, separator, value = item.strip().partition("=")
        if not separator or not key.strip():
            raise ValueError("OTEL_EXPORTER_OTLP_HEADERS must contain comma-separated key=value pairs")
        parsed[key.strip()] = value.strip()
    return parsed


def resolve_otlp_trace_endpoint(base_endpoint: str | None = None,
                                traces_endpoint: str | None = None) -> str | None:
    """Resolve OTLP/HTTP's signal endpoint exactly once.

    OTEL_EXPORTER_OTLP_ENDPOINT is a base URL; the traces exporter must append
    /v1/traces. OTEL_EXPORTER_OTLP_TRACES_ENDPOINT is already signal-specific
    and must be used as-is.
    """
    traces_endpoint = traces_endpoint or os.getenv("OTEL_EXPORTER_OTLP_TRACES_ENDPOINT")
    if traces_endpoint:
        return traces_endpoint
    base_endpoint = base_endpoint or os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT")
    if not base_endpoint:
        return None
    base = base_endpoint.rstrip("/")
    return base if base.endswith("/v1/traces") else base + "/v1/traces"


def build_otlp_tracer(*, endpoint: str | None = None, headers: str | None = None,
                      service_name: str = "palang-four-engine-observatory"):
    """Return an isolated OTLP tracer/provider; no endpoint means safely disabled."""
    resolved_endpoint = resolve_otlp_trace_endpoint(endpoint)
    headers = headers if headers is not None else os.getenv("OTEL_EXPORTER_OTLP_HEADERS")
    if not resolved_endpoint:
        return None, None
    try:
        from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
        from opentelemetry.sdk.resources import Resource
        from opentelemetry.sdk.trace import TracerProvider
        from opentelemetry.sdk.trace.export import BatchSpanProcessor
    except ImportError as exc:
        raise RuntimeError("OTLP endpoint configured but OpenTelemetry Python SDK/exporter is not installed") from exc
    exporter = OTLPSpanExporter(endpoint=resolved_endpoint, headers=_parse_otlp_headers(headers))
    provider = TracerProvider(resource=Resource.create({"service.name": service_name}))
    provider.add_span_processor(BatchSpanProcessor(exporter))
    return provider.get_tracer("palang.research_observatory"), provider


def export_event(tracer: Any, event: Mapping[str, Any]) -> bool:
    """Export only allowlisted metadata after the caller's canonical ledger write/readback."""
    if tracer is None:
        return False
    fields = {
        "schema", "event_id", "parent_event_id", "trace_id", "span_id",
        "engine", "phase", "status", "source_sha", "observed_at", "attributes",
    }
    if set(event) != fields:
        raise ValueError("event fields do not match the allowlisted schema")
    checked = make_event(
        event_id=event["event_id"], engine=event["engine"], phase=event["phase"],
        status=event["status"], source_sha=event["source_sha"],
        parent_event_id=event["parent_event_id"], trace_id=event["trace_id"],
        span_id=event["span_id"], observed_at=event["observed_at"],
        attributes=event["attributes"],
    )
    with tracer.start_as_current_span(f"palang.{checked['engine'].lower()}.{checked['phase']}") as span:
        # The SDK owns the actual W3C trace_id/span_id in the exported SpanContext.
        # Palang's stable identifiers are correlation keys, not claims about SDK-generated IDs.
        span.set_attribute("langfuse.observation.type", "span")
        safe_metadata = {
            "canonical_event_id": str(checked["event_id"]),
            "canonical_trace_key": str(checked["trace_id"]),
            "canonical_span_key": str(checked["span_id"]),
            "palang_engine": str(checked["engine"]),
            "palang_phase": str(checked["phase"]),
            "palang_status": str(checked["status"]),
            "source_commit": str(checked["source_sha"]),
        }
        if checked.get("parent_event_id"):
            safe_metadata["parent_receipt_id"] = str(checked["parent_event_id"])
        for key, value in checked.get("attributes", {}).items():
            if value is not None:
                safe_metadata["palang_" + key] = value
        for key, value in safe_metadata.items():
            span.set_attribute("langfuse.observation.metadata." + key, value)
            otel_key = key.removeprefix("palang_") if key.startswith("palang_") else key
            span.set_attribute("palang." + otel_key, value)
    return True


def _verified_result_projection(result_record: Mapping[str, Any],
                                readback_record: Mapping[str, Any],
                                *, engine: str, repo_role: str,
                                run_id: str | None = None) -> dict[str, Any]:
    """Validate the exact canonical RESULT/READBACK pair before creating telemetry."""
    if not isinstance(result_record, Mapping) or not isinstance(readback_record, Mapping):
        raise ValueError("canonical RESULT and READBACK records are required")
    if result_record.get("record_type") != "RESULT":
        raise ValueError("source record is not a canonical RESULT")
    if readback_record.get("record_type") != "READBACK":
        raise ValueError("source receipt is not a canonical READBACK")
    result_id = result_record.get("record_id")
    digest = result_record.get("result_sha256")
    idempotency_key = result_record.get("idempotency_key")
    attempt = result_record.get("attempt")
    if (
        not isinstance(idempotency_key, str)
        or not re.fullmatch(r"[0-9a-f]{64}", idempotency_key)
        or not isinstance(attempt, int) or isinstance(attempt, bool) or attempt < 1
        or result_id != f"RESULT-{idempotency_key}-{attempt}"
    ):
        raise ValueError("canonical RESULT identity is invalid")
    if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
        raise ValueError("canonical RESULT digest is invalid")
    if (
        readback_record.get("record_id") != f"READBACK-{idempotency_key}-{attempt}"
        or readback_record.get("claim_record_id") != f"CLAIM-{idempotency_key}-{attempt}"
    ):
        raise ValueError("canonical READBACK identity is invalid")
    unsigned = {key: value for key, value in result_record.items() if key != "result_sha256"}
    canonical = json.dumps(unsigned, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    if hashlib.sha256(canonical.encode("utf-8")).hexdigest() != digest:
        raise ValueError("canonical RESULT digest mismatch")
    expected_readback_status = (
        "READBACK_VERIFIED" if result_record.get("status") == "EXECUTED"
        else "READBACK_BLOCKED" if result_record.get("status") == "BLOCKED"
        else None
    )
    if expected_readback_status is None:
        raise ValueError("canonical RESULT status is not exportable")
    if (
        result_record.get("quota_count") != 0
        or result_record.get("quota_state") != "UNUSED"
        or result_record.get("delivery_state") != "PREPARED"
        or result_record.get("user_ack") != "NOT_RECEIVED"
        or result_record.get("gpr") != "OFF"
    ):
        raise ValueError("canonical RESULT violates quota, delivery, acknowledgement, or GPR boundary")
    required_pairs = {
        "result_record_id": result_id,
        "result_sha256": digest,
        "result_status": result_record.get("status"),
        "task_id": result_record.get("task_id"),
        "phase_id": result_record.get("phase_id"),
        "source_sha": result_record.get("source_sha"),
        "parent_receipt_id": result_record.get("parent_receipt_id"),
        "project_root": result_record.get("project_root"),
        "mission_queue": result_record.get("mission_queue"),
        "connection_id": result_record.get("connection_id"),
    }
    if readback_record.get("status") != expected_readback_status:
        raise ValueError("READBACK status does not qualify the RESULT")
    for key, expected in required_pairs.items():
        if readback_record.get(key) != expected:
            raise ValueError("RESULT/READBACK identity mismatch: " + key)
    phase_id = result_record.get("phase_id")
    phase_match = re.fullmatch(r"([ABC])-([0-9]{8})", phase_id) if isinstance(phase_id, str) else None
    if phase_match is None:
        raise ValueError("only scheduled A/B/C phases are observable")
    task_id = result_record.get("task_id")
    source_sha = result_record.get("source_sha")
    event_id = result_record.get("event_anchor_id")
    observed_at = result_record.get("occurred_at_utc")
    if not isinstance(task_id, str) or not task_id:
        raise ValueError("canonical task identity is missing")
    if not isinstance(source_sha, str) or not _SHA_RE.fullmatch(source_sha):
        raise ValueError("canonical source SHA is invalid")
    if not isinstance(event_id, str) or not _ID_RE.fullmatch(event_id):
        raise ValueError("canonical event anchor ID is invalid")
    trace_seed = f"{task_id}:{phase_match.group(2)}".encode("utf-8")
    trace_id = hashlib.sha256(trace_seed).hexdigest()[:32]
    span_id = hashlib.sha256(result_id.encode("utf-8")).hexdigest()[:16]
    attributes: dict[str, Any] = {
        "task_id": task_id,
        "repo_role": repo_role,
        "commit_sha": source_sha,
        "gate_state": expected_readback_status,
    }
    if result_record.get("status") == "BLOCKED":
        reason = result_record.get("error_code")
        if isinstance(reason, str) and re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,79}", reason):
            attributes["reason_code"] = reason
    if run_id:
        attributes["run_id"] = str(run_id)
    return make_event(
        event_id=event_id,
        engine=engine,
        phase=phase_match.group(1),
        status="COMPLETED" if result_record.get("status") == "EXECUTED" else "BLOCKED",
        source_sha=source_sha,
        parent_event_id=result_record.get("parent_receipt_id"),
        trace_id=trace_id,
        span_id=span_id,
        observed_at=observed_at,
        attributes=attributes,
    )


def _verified_claim_projection(claim_record: Mapping[str, Any],
                                observed_claim: Mapping[str, Any],
                                *, engine: str, repo_role: str,
                                run_id: str | None = None) -> dict[str, Any]:
    """Validate the exact independently read-back CLAIM before emitting STARTED."""
    if not isinstance(claim_record, Mapping) or not isinstance(observed_claim, Mapping):
        raise ValueError("canonical CLAIM and independent read-back are required")
    if claim_record.get("record_type") != "CLAIM" or claim_record.get("status") != "CLAIMED":
        raise ValueError("source record is not an active canonical CLAIM")
    if dict(observed_claim) != dict(claim_record):
        raise ValueError("CLAIM independent read-back mismatch")
    key = claim_record.get("idempotency_key")
    attempt = claim_record.get("attempt")
    claim_id = claim_record.get("record_id")
    if (
        not isinstance(key, str) or not re.fullmatch(r"[0-9a-f]{64}", key)
        or not isinstance(attempt, int) or isinstance(attempt, bool) or attempt < 1
        or claim_id != f"CLAIM-{key}-{attempt}"
    ):
        raise ValueError("canonical CLAIM identity is invalid")
    phase_id = claim_record.get("phase_id")
    phase_match = re.fullmatch(r"([ABC])-([0-9]{8})", phase_id) if isinstance(phase_id, str) else None
    if phase_match is None:
        raise ValueError("only scheduled A/B/C CLAIMs are observable")
    if claim_record.get("project_root") != "POINT-0/GOLDEN" or claim_record.get("mission_queue") != "NEXT-051":
        raise ValueError("CLAIM escaped the canonical root or sole queue")
    if claim_record.get("connection_id") != "PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001":
        raise ValueError("CLAIM connection identity is invalid")
    task_id = claim_record.get("task_id")
    source_sha = claim_record.get("source_sha")
    event_id = claim_record.get("event_anchor_id")
    observed_at = claim_record.get("occurred_at_utc")
    if not isinstance(task_id, str) or not task_id:
        raise ValueError("canonical task identity is missing")
    if not isinstance(source_sha, str) or not _SHA_RE.fullmatch(source_sha):
        raise ValueError("canonical source SHA is invalid")
    if not isinstance(event_id, str) or not _ID_RE.fullmatch(event_id):
        raise ValueError("canonical event anchor ID is invalid")
    trace_seed = f"{task_id}:{phase_match.group(2)}".encode("utf-8")
    trace_id = hashlib.sha256(trace_seed).hexdigest()[:32]
    span_id = hashlib.sha256(claim_id.encode("utf-8")).hexdigest()[:16]
    attributes: dict[str, Any] = {
        "task_id": task_id,
        "repo_role": repo_role,
        "commit_sha": source_sha,
        "gate_state": "CLAIM_READBACK_VERIFIED",
    }
    if run_id:
        attributes["run_id"] = str(run_id)
    return make_event(
        event_id=event_id,
        engine=engine,
        phase=phase_match.group(1),
        status="STARTED",
        source_sha=source_sha,
        parent_event_id=claim_record.get("parent_receipt_id"),
        trace_id=trace_id,
        span_id=span_id,
        observed_at=observed_at,
        attributes=attributes,
    )


def export_verified_claim(claim_record: Mapping[str, Any],
                          observed_claim: Mapping[str, Any],
                          *, engine: str, repo_role: str,
                          run_id: str | None = None) -> str:
    """Export a verified CLAIM as STARTED; remote failure is non-fatal."""
    event = _verified_claim_projection(
        claim_record, observed_claim, engine=engine, repo_role=repo_role, run_id=run_id
    )
    provider = None
    try:
        tracer, provider = build_otlp_tracer()
        if tracer is None:
            return "DISABLED"
        if not export_event(tracer, event):
            return "DISABLED"
        if provider is not None:
            flushed = provider.force_flush()
            if flushed is False:
                raise RuntimeError("OTLP flush did not complete")
        return "EXPORTED"
    except Exception as exc:
        return "EXPORT_FAILED:" + type(exc).__name__
    finally:
        if provider is not None:
            try:
                provider.shutdown()
            except Exception:
                pass


def export_verified_result(result_record: Mapping[str, Any],
                           readback_record: Mapping[str, Any],
                           *, engine: str, repo_role: str,
                           run_id: str | None = None) -> str:
    """Export an already-verified canonical RESULT; remote failure is non-fatal."""
    # Validate canonical lineage before checking whether a remote endpoint is enabled.
    event = _verified_result_projection(
        result_record, readback_record, engine=engine, repo_role=repo_role, run_id=run_id
    )
    provider = None
    try:
        tracer, provider = build_otlp_tracer()
        if tracer is None:
            return "DISABLED"
        if not export_event(tracer, event):
            return "DISABLED"
        if provider is not None:
            flushed = provider.force_flush()
            if flushed is False:
                raise RuntimeError("OTLP flush did not complete")
        return "EXPORTED"
    except Exception as exc:
        # Do not return exception text: it may contain URLs or endpoint details.
        return "EXPORT_FAILED:" + type(exc).__name__
    finally:
        if provider is not None:
            try:
                provider.shutdown()
            except Exception:
                pass
