"""Portable scheduling and slot reconciliation model for the single daily mission."""
from datetime import datetime, timezone
from pathlib import Path
import json
from zoneinfo import ZoneInfo
import re

ROOT = "POINT-0/GOLDEN"
QUEUE = "NEXT-051"
TEHRAN = ZoneInfo("Asia/Tehran")
ROLES = {"A", "B", "C"}
SCHEDULER_LIMIT = 3
MIN_C_AFTER_B_GAP_MINUTES = 60
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
FAILURES = {"FAILED", "MISSED", "BLOCKED"}


class DailySchedulerError(ValueError):
    """Invalid or conflicting daily schedule/slot data."""


TEMPORAL_ROOT_ID = "PALANG-TEMPORAL-ROOT-POINT0-UTC-20261215-001"
MOTHER_CURRENT_POINTER = (
    "https://github.com/ahmadnezhadhosseini64-cloud/future-ai-palang-footprint/"
    "blob/main/docs/0.0/anchors/PALANG-TEMPORAL-ROOT-CURRENT.md"
)


def validate_temporal_root_binding(config):
    """Validate an optional canonical-root pointer without importing private data.

    Older synthetic fixtures may omit this extension. When present, it must
    point to the one Mother-owned temporal root and identify this repository
    only as a public synthetic mirror.
    """
    binding = config.get("temporal_root")
    if binding is None:
        return None
    if not isinstance(binding, dict):
        raise DailySchedulerError("temporal_root must be an object")
    required = {
        "root_id", "current_version", "mother_current_pointer",
        "mother_index_url", "repository_role",
    }
    if set(binding) != required:
        raise DailySchedulerError("temporal_root fields are incomplete or unsupported")
    if binding.get("root_id") != TEMPORAL_ROOT_ID:
        raise DailySchedulerError("temporal_root root_id must match the canonical shared root")
    version = binding.get("current_version")
    if not isinstance(version, str) or not re.fullmatch(r"[0-9]+\\.[0-9]+\\.[0-9]+", version):
        raise DailySchedulerError("temporal_root current_version must be semantic version text")
    if binding.get("mother_current_pointer") != MOTHER_CURRENT_POINTER:
        raise DailySchedulerError("temporal_root must point to the canonical Mother current pointer")
    expected_index = (
        "https://github.com/ahmadnezhadhosseini64-cloud/future-ai-palang-footprint/"
        "blob/main/docs/0.0/anchors/"
        "PALANG-TEMPORAL-ROOT-POINT0-UTC-20261215-001-v" + version + ".md"
    )
    if binding.get("mother_index_url") != expected_index:
        raise DailySchedulerError("temporal_root index URL does not match its version")
    if binding.get("repository_role") != "PUBLIC_SYNTHETIC_MIRROR":
        raise DailySchedulerError("LAB temporal_root role must remain PUBLIC_SYNTHETIC_MIRROR")
    return dict(binding)


def parse_aware(value):
    if not isinstance(value, str) or not value:
        raise DailySchedulerError("timezone-aware timestamp required")
    try:
        result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise DailySchedulerError("invalid ISO-8601 timestamp") from exc
    if result.tzinfo is None or result.utcoffset() is None:
        raise DailySchedulerError("timestamp must include a timezone")
    return result


def validate_schedule(entries, minimum_spacing_minutes=60):
    """Validate configured trigger times; this does not create mission tasks."""
    if not isinstance(entries, list) or not entries:
        raise DailySchedulerError("at least one configured schedule entry is required")
    if (isinstance(minimum_spacing_minutes, bool)
            or not isinstance(minimum_spacing_minutes, int)
            or minimum_spacing_minutes < 60):
        raise DailySchedulerError("minimum schedule spacing cannot be less than 60 minutes")

    ids, roles, moments = set(), set(), []
    for entry in entries:
        if not isinstance(entry, dict):
            raise DailySchedulerError("schedule entry must be an object")
        slot_id, role = entry.get("slot_id"), entry.get("role")
        if not isinstance(slot_id, str) or not slot_id.strip() or slot_id in ids:
            raise DailySchedulerError("slot_id missing or duplicated")
        if role not in ROLES or role in roles:
            raise DailySchedulerError("only one configured entry per A/B/C role is allowed")
        if entry.get("scheduler_backed") is not True:
            raise DailySchedulerError("registered A/B/C entry must be scheduler-backed")
        instant = parse_aware(entry.get("scheduled_local"))
        if entry.get("timezone") != "Asia/Tehran" or instant.utcoffset() != TEHRAN.utcoffset(instant):
            raise DailySchedulerError("configured time must use Asia/Tehran with matching offset")
        ids.add(slot_id)
        roles.add(role)
        moments.append((instant, slot_id))

    moments.sort()
    for (left, left_id), (right, right_id) in zip(moments, moments[1:]):
        gap = (right - left).total_seconds() / 60
        if gap < minimum_spacing_minutes:
            raise DailySchedulerError(f"minimum spacing violated: {left_id} -> {right_id}")
    return True


def validate_scheduler_capacity(entries, limit=SCHEDULER_LIMIT):
    """Enforce the existing three-entry A/B/C scheduler limit."""
    if limit != SCHEDULER_LIMIT:
        raise DailySchedulerError("scheduler capacity is fixed at three entry points")
    if not isinstance(entries, list):
        raise DailySchedulerError("schedule entries must be a list")
    registered = [entry for entry in entries if isinstance(entry, dict)
                  and entry.get("scheduler_backed") is True]
    if len(registered) > limit:
        raise DailySchedulerError("scheduler capacity exceeded")
    roles = [entry.get("role") for entry in registered]
    if any(role not in ROLES for role in roles) or len(roles) != len(set(roles)):
        raise DailySchedulerError("only unique A/B/C roles may be scheduler-backed")
    return len(registered)


def build_slot_snapshot(schedule_entries, explicit_assignments=None):
    """Project configured slots without inventing work for unassigned roles."""
    validate_schedule(schedule_entries)
    validate_scheduler_capacity(schedule_entries)
    assignments = explicit_assignments or {}
    if not isinstance(assignments, dict) or set(assignments) - ROLES:
        raise DailySchedulerError("assignments must name only A/B/C roles")
    values = [value for value in assignments.values() if value is not None]
    if any(not isinstance(value, str) or not value.strip() for value in values):
        raise DailySchedulerError("assigned task IDs must be non-empty strings")
    if len(values) != len(set(values)):
        raise DailySchedulerError("one task ID cannot be assigned to multiple slots")

    result = []
    for entry in schedule_entries:
        task_id = assignments.get(entry["role"])
        result.append({
            "slot_id": entry["slot_id"],
            "role": entry["role"],
            "scheduled_local": entry["scheduled_local"],
            "timezone": "Asia/Tehran",
            "task_id": task_id,
            "assignment_state": "ASSIGNED" if task_id else "UNASSIGNED",
            "project_root": ROOT,
            "mission_queue": QUEUE,
        })
    return result


def quota_used(slot):
    """Count work only when exact-source tests, clean run, and read-back agree."""
    if not isinstance(slot, dict) or slot.get("status") != "COMPLETED":
        return False
    evidence = slot.get("evidence")
    if not isinstance(evidence, dict) or evidence.get("readback_verified") is not True:
        return False
    source_sha = evidence.get("source_sha")
    if not isinstance(source_sha, str) or not SHA_RE.fullmatch(source_sha):
        return False
    if (evidence.get("tested_sha") != source_sha
            or evidence.get("ci_conclusion") != "success"):
        return False
    tests = evidence.get("tests")
    if not isinstance(tests, list) or not tests:
        return False
    for test in tests:
        if (not isinstance(test, dict) or test.get("status") != "PASS"
                or test.get("tested_sha") != source_sha
                or isinstance(test.get("count"), bool)
                or not isinstance(test.get("count"), int)
                or test["count"] < 1):
            return False
    clean = evidence.get("clean_workspace")
    return bool(
        isinstance(clean, dict)
        and clean.get("status") == "PASS"
        and clean.get("tested_sha") == source_sha
        and isinstance(clean.get("count"), int)
        and not isinstance(clean.get("count"), bool)
        and clean["count"] > 0
    )


def classify_slot(slot):
    if not isinstance(slot, dict):
        raise DailySchedulerError("slot must be an object")
    if not slot.get("task_id"):
        return "UNASSIGNED"
    if quota_used(slot):
        return "USED"
    if slot.get("status") in FAILURES:
        return "UNUSED_COMPENSATION_REQUIRED"
    if slot.get("status") == "COMPLETED":
        return "UNUSED_REPORT_OR_UNVERIFIED"
    return "OPEN_UNVERIFIED"


def compensation_obligations(slots):
    """Create one open, zero-quota compensation only for assigned failed work."""
    if not isinstance(slots, list):
        raise DailySchedulerError("slots must be a list")
    seen, obligations = set(), []
    for slot in slots:
        if not isinstance(slot, dict):
            raise DailySchedulerError("slot must be an object")
        slot_id = slot.get("slot_id")
        if not isinstance(slot_id, str) or not slot_id.strip() or slot_id in seen:
            raise DailySchedulerError("slot_id missing or duplicated")
        seen.add(slot_id)
        task_id = slot.get("task_id")
        if task_id is None or (isinstance(task_id, str) and not task_id.strip()):
            continue
        if not isinstance(task_id, str):
            raise DailySchedulerError("assigned task_id must be a non-empty string")
        if quota_used(slot):
            continue
        if slot.get("status") in FAILURES or slot.get("status") == "COMPLETED":
            obligations.append({
                "obligation_id": "COMP-" + slot_id,
                "source_slot_id": slot_id,
                "source_task_id": task_id,
                "role": slot.get("role"),
                "status": "OPEN",
                "quota_count": 0,
                "quota_state": "UNUSED",
            })
    return obligations


def reconcile_compensation_obligations(slots, existing_obligations):
    """Carry forward existing obligations without duplicate task or obligation IDs."""
    if not isinstance(existing_obligations, list):
        raise DailySchedulerError("existing obligations must be a list")
    result, seen_ids, open_task_ids = [], set(), set()
    for row in existing_obligations:
        if not isinstance(row, dict):
            raise DailySchedulerError("existing obligation must be an object")
        obligation_id = row.get("obligation_id") or row.get("compensation_id")
        if not isinstance(obligation_id, str) or not obligation_id.strip() or obligation_id in seen_ids:
            raise DailySchedulerError("existing obligation ID missing or duplicated")
        seen_ids.add(obligation_id)
        task_id = row.get("source_task_id") or row.get("task_id")
        if row.get("status") == "OPEN":
            quota_count = row.get("quota_count", 0)
            if isinstance(quota_count, bool) or not isinstance(quota_count, int) or quota_count != 0:
                raise DailySchedulerError("OPEN compensation must retain quota_count=0")
            if task_id:
                if not isinstance(task_id, str) or task_id in open_task_ids:
                    raise DailySchedulerError("multiple or malformed OPEN task compensations")
                open_task_ids.add(task_id)
        result.append(dict(row))
    for candidate in compensation_obligations(slots):
        if candidate["obligation_id"] in seen_ids or candidate["source_task_id"] in open_task_ids:
            continue
        result.append(candidate)
        seen_ids.add(candidate["obligation_id"])
        open_task_ids.add(candidate["source_task_id"])
    return result


DAILY_MISSION_CONNECTION_ID = "PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001"
DEFAULT_DAILY_SCHEDULE_PATH = Path(__file__).resolve().parents[1] / "config" / "palang_daily_schedule.json"


def load_daily_mission_schedule_config(config=None):
    """Read the single canonical schedule file, or validate an explicit test override."""
    if config is None:
        try:
            with DEFAULT_DAILY_SCHEDULE_PATH.open("r", encoding="utf-8") as handle:
                config = json.load(handle)
        except (OSError, json.JSONDecodeError) as exc:
            raise DailySchedulerError("canonical daily schedule config is unavailable or invalid") from exc
    if not isinstance(config, dict) or config.get("schema_version") != 1:
        raise DailySchedulerError("daily schedule schema_version must be 1")
    revision, timezone_name, phases = (
        config.get("schedule_revision"), config.get("timezone"), config.get("phases")
    )
    if not isinstance(revision, str) or not revision.strip():
        raise DailySchedulerError("schedule_revision is required")
    if not isinstance(timezone_name, str) or not timezone_name.strip():
        raise DailySchedulerError("schedule timezone is required")
    try:
        ZoneInfo(timezone_name)
    except Exception as exc:
        raise DailySchedulerError("schedule timezone is not a valid IANA zone") from exc
    if not isinstance(phases, list) or [x.get("role") if isinstance(x, dict) else None for x in phases] != ["A", "B", "C"]:
        raise DailySchedulerError("schedule must define roles A, B and C exactly once and in order")
    previous_minutes, normalized = -1, []
    for row in phases:
        clock, phase = row.get("time"), row.get("phase")
        if not isinstance(clock, str) or not re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d", clock):
            raise DailySchedulerError("phase time must use strict 24-hour HH:MM format")
        if not isinstance(phase, str) or not phase.strip():
            raise DailySchedulerError("each phase requires a non-empty phase name")
        hour, minute = map(int, clock.split(":"))
        current_minutes = hour * 60 + minute
        if current_minutes <= previous_minutes:
            raise DailySchedulerError("A/B/C times must be strictly increasing in local-day order")
        previous_minutes = current_minutes
        normalized.append((row["role"], clock, phase))
    result = {"schedule_revision": revision, "timezone": timezone_name, "phases": normalized}
    temporal_root = validate_temporal_root_binding(config)
    if temporal_root is not None:
        result["temporal_root"] = temporal_root
    return result


DAILY_MISSION_CONFIG = load_daily_mission_schedule_config()
DAILY_MISSION_STAGES = tuple(DAILY_MISSION_CONFIG["phases"])


def build_daily_mission_schedule(service_date, existing_task_id, existing_compensation_id,
                                 schedule_config=None, existing_compensation_role="A"):
    """Build a synthetic three-phase projection for one existing task/compensation.

    Stage rows are scheduler triggers only. They are not new task records,
    compensations, or quota-consuming executions.
    """
    if not isinstance(service_date, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", service_date):
        raise DailySchedulerError("service_date must use YYYY-MM-DD")
    try:
        datetime.fromisoformat(service_date)
    except ValueError as exc:
        raise DailySchedulerError("service_date is not a real calendar date") from exc
    if not isinstance(existing_task_id, str) or not existing_task_id.strip():
        raise DailySchedulerError("existing task ID is required")
    if not isinstance(existing_compensation_id, str) or not existing_compensation_id.strip():
        raise DailySchedulerError("existing compensation ID is required")

    config = load_daily_mission_schedule_config(schedule_config)
    if existing_compensation_role not in ROLES:
        raise DailySchedulerError("existing compensation role must be A/B/C")
    stages = []
    for role, clock_text, phase in config["phases"]:
        slot_id = f"{role}-{service_date}-{clock_text.replace(':', '')}"
        stages.append({
            "slot_id": slot_id,
            "task_id": slot_id,
            "role": role,
            "phase": phase,
            "scheduled_local": datetime.fromisoformat(f"{service_date}T{clock_text}:00").replace(tzinfo=ZoneInfo(config["timezone"])).isoformat(),
            "timezone": config["timezone"],
            "schedule_revision": config["schedule_revision"],
            "scheduler_backed": True,
            "existing_task_id": existing_task_id,
            "existing_compensation_id": existing_compensation_id,
            "compensation_claim_id": existing_compensation_id if role == existing_compensation_role else None,
            "compensation_claim_state": "OPEN" if role == existing_compensation_role else "NOT_APPLICABLE",
            "task_created": False,
            "compensation_created": False,
            "quota_count": 0,
        })
    validate_schedule(stages)
    validate_scheduler_capacity(stages)
    return {
        "project_root": ROOT,
        "mission_queue": QUEUE,
        "connection_id": DAILY_MISSION_CONNECTION_ID,
        "service_date": service_date,
        "timezone": config["timezone"],
        "schedule_revision": config["schedule_revision"],
        "existing_task_id": existing_task_id,
        "existing_compensation_id": existing_compensation_id,
        "stages": stages,
        "new_tasks_created": 0,
        "new_compensations_created": 0,
        "quota_count": 0,
        "quota_state": "UNUSED",
    }



# Nine portable, synthetic test packs can run through the three existing A/B/C
# scheduler entry points. Six are the default daily target; packs 7-9 are
# optional extensions when the existing run capacity supports them.
DAILY_TEST_PACKS = (
    ("ANCHOR_EVENT_CONTRACT", "A", "Synthetic IN/OUT event integrity"),
    ("COMPENSATION_INVENTORY", "A", "Synthetic open/used/unverified obligation reconciliation"),
    ("TASK_ENGINE_REGRESSION", "B", "Task assignment, idempotency, quota and compensation regressions"),
    ("DAILY_MISSION_MODEL", "B", "A00:01/B06:00/C22:59 schedule and same-task handoff"),
    ("CLEAN_WORKSPACE_REPLAY", "C", "Repeat the exact source from a clean archive snapshot"),
    ("FOUR_REPO_PARITY_GATE", "C", "Role-safe Mother/RAHM/MASTER/LAB pointer parity"),
    ("INTAKE_REPLAY_IDEMPOTENCY", "A", "Synthetic intake replay and duplicate rejection"),
    ("RUNNER_BOOTSTRAP_STATE", "B", "Read-only runner state comparison; no blind retries"),
    ("DELIVERY_ACK_GPR_SEPARATION", "C", "Synthetic delivery, receiver ACK, owner ACK and GPR gates"),
)
DAILY_TEST_BATCH_DEFAULT = 6
DAILY_TEST_BATCH_MAX = len(DAILY_TEST_PACKS)


def build_daily_test_batch_plan(service_date, max_packs=DAILY_TEST_BATCH_DEFAULT):
    """Plan 5-9 synthetic validation packs without creating tasks or automations."""
    if not isinstance(service_date, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", service_date):
        raise DailySchedulerError("service_date must use YYYY-MM-DD")
    try:
        datetime.fromisoformat(service_date)
    except ValueError as exc:
        raise DailySchedulerError("service_date is not a real calendar date") from exc
    if isinstance(max_packs, bool) or not isinstance(max_packs, int) or not 1 <= max_packs <= DAILY_TEST_BATCH_MAX:
        raise DailySchedulerError("daily test pack limit must be between 1 and 9")

    selected = DAILY_TEST_PACKS[:max_packs]
    packs = [{
        "pack_id": pack_id,
        "phase_role": role,
        "test_scope": scope,
        "status": "NOT_RUN",
        "quota_eligible": False,
    } for pack_id, role, scope in selected]
    distribution = {role: sum(1 for pack in packs if pack["phase_role"] == role)
                    for role in ("A", "B", "C")}
    return {
        "plan_id": f"PALANG-LAB-SYNTHETIC-TEST-BATCH-{service_date.replace('-', '')}",
        "service_date": service_date,
        "project_root": ROOT,
        "mission_queue": QUEUE,
        "connection_id": DAILY_MISSION_CONNECTION_ID,
        "scheduler_entry_points": SCHEDULER_LIMIT,
        "packs_per_day": len(packs),
        "phase_distribution": distribution,
        "maximum_pack_count": DAILY_TEST_BATCH_MAX,
        "packs": packs,
        "new_tasks_created": 0,
        "new_compensations_created": 0,
        "new_automations_created": 0,
        "quota_count": 0,
        "quota_state": "SYNTHETIC_PLAN_ONLY",
    }


def summarize_daily_test_batch(plan, outcomes):
    """Count explicit synthetic pack outcomes without treating tests as quota."""
    if not isinstance(plan, dict) or not isinstance(plan.get("packs"), list):
        raise DailySchedulerError("daily test batch plan is malformed")
    planned = {row.get("pack_id") for row in plan["packs"] if isinstance(row, dict)}
    if len(planned) != len(plan["packs"]) or None in planned:
        raise DailySchedulerError("daily test plan has missing or duplicate pack IDs")
    if not isinstance(outcomes, list):
        raise DailySchedulerError("daily test outcomes must be a list")
    seen = set()
    counts = {"PASS": 0, "FAIL": 0, "BLOCKED": 0, "NOT_RUN": 0}
    total_tests = 0
    for result in outcomes:
        if not isinstance(result, dict):
            raise DailySchedulerError("daily test outcome must be an object")
        pack_id, status = result.get("pack_id"), result.get("status")
        if pack_id not in planned or pack_id in seen:
            raise DailySchedulerError("outcome pack ID is unknown or duplicated")
        if status not in counts:
            raise DailySchedulerError("unsupported daily test outcome status")
        seen.add(pack_id)
        test_count = result.get("test_count", 0)
        if isinstance(test_count, bool) or not isinstance(test_count, int) or test_count < 0:
            raise DailySchedulerError("test_count must be a non-negative integer")
        if status == "PASS":
            source_sha, tested_sha = result.get("source_sha"), result.get("tested_sha")
            if test_count < 1 or not isinstance(source_sha, str) or not SHA_RE.fullmatch(source_sha) or tested_sha != source_sha:
                raise DailySchedulerError("PASS needs a positive test count and exact source/test SHA")
        counts[status] += 1
        total_tests += test_count
    return {
        "plan_id": plan.get("plan_id"),
        "planned_packs": len(planned),
        "reported_packs": len(seen),
        "passed_packs": counts["PASS"],
        "failed_packs": counts["FAIL"],
        "blocked_packs": counts["BLOCKED"],
        "not_run_packs": counts["NOT_RUN"],
        "pending_packs": len(planned) - len(seen),
        "test_count": total_tests,
        "quota_count": 0,
        "compensation_consumed": False,
        "new_tasks_created": 0,
        "new_compensations_created": 0,
        "new_automations_created": 0,
    }


def summarize_synthetic_compensation_inventory(receipts):
    """Synthetic-only inventory projection; never writes or consumes a quota."""
    if not isinstance(receipts, list):
        raise DailySchedulerError("compensation receipts must be a list")
    seen = set()
    result = {
        "known_records": 0,
        "current_queue_open_verified": 0,
        "current_queue_open_unverified": 0,
        "other_queue_open": 0,
        "historical_used": 0,
        "claimable_by_phase": {"A": 0, "B": 0, "C": 0},
        "quota_count": 0,
        "new_compensations_created": 0,
    }
    for row in receipts:
        if not isinstance(row, dict):
            raise DailySchedulerError("compensation row must be an object")
        comp_id = row.get("compensation_id")
        if not isinstance(comp_id, str) or not comp_id.strip() or comp_id in seen:
            raise DailySchedulerError("compensation ID missing or duplicated")
        seen.add(comp_id)
        result["known_records"] += 1
        status = row.get("status")
        if status == "USED":
            result["historical_used"] += 1
            continue
        if status not in {"OPEN", "OPEN_UNVERIFIED"}:
            continue
        if row.get("sole_queue") != QUEUE:
            result["other_queue_open"] += 1
            continue
        task_id = row.get("task_id")
        role = row.get("role")
        verified = (
            status == "OPEN" and isinstance(task_id, str) and bool(task_id.strip())
            and role in ROLES and row.get("quota_count") == 0
            and not isinstance(row.get("quota_count"), bool)
            and row.get("source_receipt_verified") is True
            and row.get("readback_verified") is True
        )
        if verified:
            result["current_queue_open_verified"] += 1
            result["claimable_by_phase"][role] += 1
        else:
            result["current_queue_open_unverified"] += 1
    result["confirmed_available_for_current_queue"] = result["current_queue_open_verified"]
    return result


def validate_c_after_b_completion(b_receipt, c_started_at_utc,
                                  minimum_gap_minutes=MIN_C_AFTER_B_GAP_MINUTES):
    """Defer C unless B has exact-source evidence/read-back and 60+ elapsed minutes."""
    if (isinstance(minimum_gap_minutes, bool)
            or not isinstance(minimum_gap_minutes, int)
            or minimum_gap_minutes < MIN_C_AFTER_B_GAP_MINUTES):
        raise DailySchedulerError("C-after-B minimum gap cannot be less than 60 minutes")

    def deferred(reason):
        return {"decision": "DEFERRED", "reason": reason, "quota_allowed": False}

    if not isinstance(b_receipt, dict):
        return deferred("B evidence receipt is missing")
    if b_receipt.get("role") != "B" or b_receipt.get("status") != "DONE_WITH_EVIDENCE":
        return deferred("B has no qualifying completed receipt")
    if b_receipt.get("readback_verified") is not True:
        return deferred("B receipt read-back is not verified")
    source_sha = b_receipt.get("source_sha")
    if (not isinstance(source_sha, str) or not SHA_RE.fullmatch(source_sha)
            or b_receipt.get("tested_sha") != source_sha):
        return deferred("B source SHA and tested SHA do not match")
    tests = b_receipt.get("tests")
    if (not isinstance(tests, list) or not tests
            or any(not isinstance(test, dict) or test.get("status") != "PASS"
                   or test.get("tested_sha") != source_sha
                   or isinstance(test.get("count"), bool)
                   or not isinstance(test.get("count"), int) or test["count"] < 1
                   for test in tests)):
        return deferred("B exact-source tests are not verified")
    clean = b_receipt.get("clean_workspace")
    if (not isinstance(clean, dict) or clean.get("status") != "PASS"
            or clean.get("tested_sha") != source_sha
            or isinstance(clean.get("count"), bool)
            or not isinstance(clean.get("count"), int) or clean["count"] < 1):
        return deferred("B clean-workspace verification is not successful")

    completed_text = b_receipt.get("completed_at_utc")
    if not isinstance(completed_text, str) or not completed_text.endswith("Z"):
        return deferred("B actual completion time is missing or not UTC-Z")
    if not isinstance(c_started_at_utc, str) or not c_started_at_utc.endswith("Z"):
        return deferred("C actual start time is missing or not UTC-Z")
    try:
        completed = parse_aware(completed_text)
        started = parse_aware(c_started_at_utc)
    except DailySchedulerError:
        return deferred("B/C actual timestamp is invalid")
    if (completed.utcoffset().total_seconds() != 0
            or started.utcoffset().total_seconds() != 0):
        return deferred("B/C timestamps must be UTC")
    elapsed = (started - completed).total_seconds() / 60
    if elapsed < minimum_gap_minutes:
        return {
            "decision": "DEFERRED",
            "reason": "C must wait for the full interval after B actual completion",
            "elapsed_minutes": elapsed,
            "remaining_minutes": minimum_gap_minutes - elapsed,
            "quota_allowed": False,
        }
    return {
        "decision": "ALLOW",
        "reason": "B evidence/read-back and minimum elapsed interval verified",
        "elapsed_minutes": elapsed,
        "remaining_minutes": 0,
        "quota_allowed": True,
        "source_sha": source_sha,
    }
