"""Evidence-gated shared task/quota engine for Future AI / Palang.
Scheduler triggers are not proof of execution. A/B/C are the only registered
automation entry points; D-G remain logical compensation queue slots when the
host scheduler's active-task limit prevents separate registrations.
"""
from datetime import datetime
import json
from urllib.request import Request, urlopen
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo
import re

TEHRAN = ZoneInfo("Asia/Tehran")
MIN_GAP_MINUTES = 60
MAX_SCHEDULED_AUTOMATIONS = 3
ROLES = set("ABCDEFGHIJ")
FAILURES = {"FAILED", "MISSED", "BLOCKED", "REPORT_ONLY", "UNKNOWN"}
SHA_RE = re.compile(r"^(?:[0-9a-f]{40}|[0-9a-f]{64})$")
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")

class TaskEngineError(ValueError):
    pass

def parse_dt(value):
    if not isinstance(value, str) or not value:
        raise TaskEngineError("timestamp required")
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise TaskEngineError("invalid ISO-8601 timestamp") from exc
    if dt.tzinfo is None:
        raise TaskEngineError("timestamp must include timezone")
    return dt

def quota_used(slot, ci_run=None):
    """Count quota only when a live GitHub Actions API snapshot proves exact-head CI.

    The caller must supply the API response fetched from
    /repos/{repo}/actions/runs/{ci_run_id}; receipt-shaped URLs or claimed
    run IDs are never sufficient.
    """
    if not isinstance(slot, dict):
        return False
    required = ("slot_id", "run_id", "started_at_utc", "completed_at_utc",
                "source_sha", "tested_sha", "readback_ref", "ci_run_id",
                "candidate_branch", "repository")
    if not all(slot.get(k) for k in required):
        return False
    if slot.get("status") != "COMPLETED" or slot.get("lane") != "Copy2/RAHM":
        return False
    if slot["repository"] != "palang-public-lab-synthetic/fixture-ledger":
        return False
    if slot["source_sha"] != slot["tested_sha"]:
        return False
    if isinstance(slot["ci_run_id"], bool) or not isinstance(slot["ci_run_id"], int) or slot["ci_run_id"] <= 0:
        return False
    # Never fall back to a receipt-embedded snapshot: only an explicitly
    # supplied live Actions API response can authorize quota consumption.
    run = ci_run
    if not isinstance(run, dict):
        return False
    if run.get("id") != slot["ci_run_id"]:
        return False
    run_repository = run.get("repository")
    if not isinstance(run_repository, dict) or run_repository.get("full_name") != slot["repository"]:
        return False
    if run.get("path") != ".github/workflows/task-engine-validation.yml":
        return False
    if isinstance(run.get("workflow_id"), bool) or not isinstance(run.get("workflow_id"), int) or run.get("workflow_id") <= 0:
        return False
    if run.get("status") != "completed" or run.get("conclusion") != "success":
        return False
    if run.get("event") not in {"push", "pull_request", "workflow_dispatch"}:
        return False
    if run.get("head_branch") != slot["candidate_branch"]:
        return False
    if run.get("head_sha") != slot["source_sha"] or run.get("head_sha") != slot["tested_sha"]:
        return False
    try:
        started, completed = parse_dt(slot["started_at_utc"]), parse_dt(slot["completed_at_utc"])
        if started.utcoffset().total_seconds() != 0 or completed.utcoffset().total_seconds() != 0:
            return False
        if not slot["started_at_utc"].endswith("Z") or not slot["completed_at_utc"].endswith("Z"):
            return False
        if completed < started:
            return False
    except (TaskEngineError, AttributeError):
        return False
    if not SHA_RE.fullmatch(slot["source_sha"]):
        return False
    try:
        readback = urlsplit(slot["readback_ref"])
        if readback.scheme != "https" or readback.netloc != "github.com":
            return False
        if not readback.path.startswith("/palang-public-lab-synthetic/fixture-ledger/"):
            return False
    except (ValueError, TypeError):
        return False
    tests = slot.get("tests")
    if not isinstance(tests, list) or not tests:
        return False
    if any(not isinstance(t, dict) or t.get("status") != "PASS"
           or t.get("tested_sha") != slot["source_sha"]
           or not isinstance(t.get("count"), int) or t["count"] < 1
           or (t.get("log_sha256") is not None and
               (not isinstance(t.get("log_sha256"), str) or not SHA256_RE.fullmatch(t["log_sha256"])))
           for t in tests):
        return False
    clean = slot.get("clean_workspace")
    if (not isinstance(clean, dict) or clean.get("status") != "PASS"
            or clean.get("tested_sha") != slot["source_sha"]
            or not isinstance(clean.get("count"), int) or clean["count"] < 1):
        return False
    paths = slot.get("changed_paths")
    if paths is not None and (not isinstance(paths, list) or any(not isinstance(x, str) or not x.strip() for x in paths)):
        return False
    return bool(paths or
                (isinstance(slot.get("no_change_reason"), str) and slot["no_change_reason"].strip()))


def fetch_actions_run(repository, run_id, token, opener=None):
    """Fetch a workflow run directly from GitHub Actions API; never trust a pasted snapshot."""
    if repository != "palang-public-lab-synthetic/fixture-ledger":
        raise TaskEngineError("unexpected GitHub repository")
    if not isinstance(run_id, int) or run_id <= 0 or not isinstance(token, str) or not token:
        raise TaskEngineError("GitHub Actions API run id and token required")
    url = f"https://api.github.com/repos/{repository}/actions/runs/{run_id}"
    request = Request(url, headers={
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "X-GitHub-Api-Version": "2022-11-28",
    })
    fetch = opener or urlopen
    try:
        with fetch(request, timeout=15) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except Exception as exc:
        raise TaskEngineError(f"GitHub Actions API read failed: {exc}") from exc
    if payload.get("id") != run_id:
        raise TaskEngineError("GitHub Actions API returned a different run id")
    return payload


def _live_ci_run_for_slot(slot, ci_runs_by_id):
    """Return only an explicitly supplied live Actions API object for this slot."""
    if not isinstance(ci_runs_by_id, dict):
        return None
    run_id = slot.get("ci_run_id") if isinstance(slot, dict) else None
    if isinstance(run_id, bool) or not isinstance(run_id, int):
        return None
    return ci_runs_by_id.get(run_id)


def classify_slot(slot, ci_runs_by_id=None):
    if not isinstance(slot, dict):
        raise TaskEngineError("slot must be an object")
    task_id = slot.get("task_id")
    if task_id is None or (isinstance(task_id, str) and not task_id.strip()):
        return "UNASSIGNED"
    if not isinstance(task_id, str):
        raise TaskEngineError("assigned task_id must be a non-empty string")
    if quota_used(slot, _live_ci_run_for_slot(slot, ci_runs_by_id)):
        return "USED"
    if slot.get("status") == "COMPLETED":
        return "UNUSED_REPORT_OR_UNVERIFIED"
    if slot.get("status") in FAILURES:
        return "UNUSED_COMPENSATION_REQUIRED"
    return "OPEN_UNVERIFIED"


def compensation_obligations(slots, ci_runs_by_id=None):
    """Project one zero-quota compensation per explicitly assigned failed slot.

    A scheduler miss is not a task miss. Without an existing NEXT-051 task_id,
    no task or compensation may be inferred or created.
    """
    if not isinstance(slots, list):
        raise TaskEngineError("slots must be a list")
    seen, out = set(), []
    for slot in slots:
        if not isinstance(slot, dict):
            raise TaskEngineError("slot must be an object")
        sid = slot.get("slot_id")
        if not isinstance(sid, str) or not sid.strip() or sid in seen:
            raise TaskEngineError("slot_id missing or duplicated")
        seen.add(sid)
        task_id = slot.get("task_id")
        if task_id is None or (isinstance(task_id, str) and not task_id.strip()):
            continue
        if not isinstance(task_id, str):
            raise TaskEngineError("assigned task_id must be a non-empty string")
        if quota_used(slot, _live_ci_run_for_slot(slot, ci_runs_by_id)):
            continue
        if slot.get("status") in FAILURES or slot.get("status") == "COMPLETED":
            out.append({
                "obligation_id": "COMP-" + sid,
                "source_slot_id": sid,
                "source_task_id": task_id,
                "role": slot.get("role"),
                "date": slot.get("date"),
                "reason": slot.get("failure_reason") or classify_slot(slot, ci_runs_by_id),
                "status": "OPEN",
                "quota_count": 0,
                "quota_state": "UNUSED",
            })
    return out


def reconcile_compensation_obligations(slots, existing_obligations, ci_runs_by_id=None):
    """Carry forward existing obligations and deduplicate by ID/task.

    This is a read-model projection only. It never writes a ledger, consumes
    quota, closes a source obligation, or manufactures a second obligation for
    a task that already has an OPEN compensation.
    """
    if not isinstance(existing_obligations, list):
        raise TaskEngineError("existing obligations must be a list")
    existing = []
    seen_ids, open_task_ids = set(), set()
    for row in existing_obligations:
        if not isinstance(row, dict):
            raise TaskEngineError("existing obligation must be an object")
        obligation_id = row.get("obligation_id") or row.get("compensation_id")
        if not isinstance(obligation_id, str) or not obligation_id.strip() or obligation_id in seen_ids:
            raise TaskEngineError("existing obligation ID missing or duplicated")
        seen_ids.add(obligation_id)
        task_id = row.get("source_task_id") or row.get("task_id")
        if task_id is not None and (not isinstance(task_id, str) or not task_id.strip()):
            raise TaskEngineError("existing obligation task reference is malformed")
        status = row.get("status")
        if status == "OPEN":
            quota_count = row.get("quota_count", 0)
            if isinstance(quota_count, bool) or not isinstance(quota_count, int) or quota_count != 0:
                raise TaskEngineError("OPEN compensation must retain quota_count=0")
            if task_id:
                if task_id in open_task_ids:
                    raise TaskEngineError("multiple OPEN compensations point to the same task")
                open_task_ids.add(task_id)
        existing.append(dict(row))

    projected = compensation_obligations(slots, ci_runs_by_id)
    for candidate in projected:
        if (candidate["obligation_id"] in seen_ids
                or candidate["source_task_id"] in open_task_ids):
            continue
        existing.append(candidate)
        seen_ids.add(candidate["obligation_id"])
        open_task_ids.add(candidate["source_task_id"])
    return existing


def build_compensation_dispatch_plan(obligations, existing_task_ids, phase_role, queue_id="NEXT-051"):
    """Select one previously recorded OPEN compensation for the existing sole queue.

    This is a read-model dispatch plan only: it does not create tasks,
    compensations, leases, ledger writes, or quota use. Items without an exact
    existing task ID and queue binding remain visible but not dispatchable.
    """
    if not isinstance(obligations, list):
        raise TaskEngineError("compensation obligations must be a list")
    if not isinstance(existing_task_ids, (list, tuple, set)) or any(
        not isinstance(task_id, str) or not task_id.strip() for task_id in existing_task_ids
    ):
        raise TaskEngineError("existing task IDs must be an explicit string collection")
    if phase_role not in {"A", "B", "C"}:
        raise TaskEngineError("an explicit A/B/C phase role is required")
    if not isinstance(queue_id, str) or not queue_id.strip():
        raise TaskEngineError("sole queue ID is required")

    known_tasks = set(existing_task_ids)
    seen_compensations = set()
    rows = []
    ready = []
    for row in obligations:
        if not isinstance(row, dict):
            raise TaskEngineError("compensation row must be an object")
        compensation_id = row.get("compensation_id") or row.get("obligation_id")
        if not isinstance(compensation_id, str) or not compensation_id.strip():
            raise TaskEngineError("compensation ID is required")
        if compensation_id in seen_compensations:
            raise TaskEngineError("duplicate compensation ID")
        seen_compensations.add(compensation_id)

        status = row.get("status")
        task_id = row.get("source_task_id") or row.get("task_id")
        source_queue = row.get("sole_queue") or row.get("mission_queue") or row.get("queue")
        source_role = row.get("role")
        quota_count = row.get("quota_count", 0)
        if isinstance(quota_count, bool) or not isinstance(quota_count, int) or quota_count < 0:
            raise TaskEngineError("compensation quota_count must be a non-negative integer")

        if status in {"USED", "CLOSED", "RESOLVED"}:
            state = "HISTORICAL_NOT_DISPATCHABLE"
        elif status != "OPEN":
            state = "STATUS_NOT_OPEN_OR_UNVERIFIED"
        elif quota_count != 0:
            state = "OPEN_QUOTA_CONFLICT"
        elif not isinstance(task_id, str) or not task_id.strip():
            state = "OPEN_UNLINKED_NO_TASK_ID"
        elif task_id not in known_tasks:
            state = "OPEN_TASK_NOT_IN_EXISTING_QUEUE"
        elif source_role != phase_role:
            state = "OPEN_WRONG_SOURCE_ROLE"
        elif source_queue != queue_id:
            state = "OPEN_QUEUE_NOT_VERIFIED"
        else:
            state = "READY"
            ready.append((compensation_id, task_id))
        rows.append({
            "compensation_id": compensation_id,
            "task_id": task_id,
            "source_queue": source_queue,
            "source_role": source_role,
            "phase_role": phase_role,
            "status": status,
            "quota_count": quota_count,
            "dispatch_state": state,
        })

    selected = None
    if ready:
        compensation_id, task_id = ready[0]
        selected = {
            "compensation_id": compensation_id,
            "task_id": task_id,
            "queue_id": queue_id,
            "phase_role": phase_role,
            "dispatch_policy": "ONE_AT_A_TIME_EXISTING_TASK_ONLY",
            "task_created": False,
            "compensation_created": False,
            "quota_count": 0,
        }
        for row in rows:
            if row["dispatch_state"] == "READY" and row["compensation_id"] != compensation_id:
                row["dispatch_state"] = "READY_QUEUED_BEHIND_SELECTED"
    return {
        "queue_id": queue_id,
        "selected": selected,
        "rows": rows,
        "new_tasks_created": 0,
        "new_compensations_created": 0,
        "quota_count": 0,
    }


CURRENT_DAILY_GOAL_ID = "SYNTH-MISSION-001"
CURRENT_DAILY_TASK_ID = "SYNTH-TASK-001"
CURRENT_DAILY_COMPENSATION_ID = "SYNTH-COMP-A-001"
CURRENT_DAILY_PARENT_RECEIPT_ID = "SYNTH-PARENT-RECEIPT-001"
CONNECTION_ID = "PALANG-SYNTHETIC-CONNECTION-001"
DAILY_STAGE_TIMES = (("A", "08:00", "RECONCILE_AND_PREPARE"),
                     ("B", "12:00", "IMPLEMENT_AND_VALIDATE"),
                     ("C", "22:59", "INDEPENDENT_READBACK_AND_GATE"))


def validate_existing_daily_compensation(receipt):
    """Validate the one existing owner compensation; never create a replacement."""
    required = (
        "compensation_id", "role", "source_activation_id", "goal_id", "task_id",
        "parent_receipt_id", "project_root", "current", "sole_queue",
        "connection_id", "status", "quota_count",
    )
    if not isinstance(receipt, dict) or any(key not in receipt for key in required):
        raise TaskEngineError("existing owner compensation receipt is incomplete")
    expected = {
        "compensation_id": CURRENT_DAILY_COMPENSATION_ID,
        "role": "A",
        "goal_id": CURRENT_DAILY_GOAL_ID,
        "task_id": CURRENT_DAILY_TASK_ID,
        "parent_receipt_id": CURRENT_DAILY_PARENT_RECEIPT_ID,
        "project_root": "POINT-0/GOLDEN",
        "current": "CURRENT-145",
        "sole_queue": "NEXT-051",
        "connection_id": CONNECTION_ID,
        "status": "OPEN",
        "quota_count": 0,
    }
    for key, value in expected.items():
        if receipt.get(key) != value or (key == "quota_count" and isinstance(receipt.get(key), bool)):
            raise TaskEngineError("existing owner compensation identity/state mismatch: " + key)
    if not isinstance(receipt.get("source_activation_id"), str) or not receipt["source_activation_id"].strip():
        raise TaskEngineError("existing compensation source activation is missing")
    return dict(receipt)


def validate_daily_mission_schedule(mission):
    """Check three phase triggers around one existing task, not three new tasks."""
    if not isinstance(mission, dict) or mission.get("project_root") != "POINT-0/GOLDEN" or mission.get("mission_queue") != "NEXT-051":
        raise TaskEngineError("daily mission escaped the canonical root or sole queue")
    if mission.get("connection_id") != CONNECTION_ID:
        raise TaskEngineError("daily mission connection ID mismatch")
    task_id = mission.get("existing_task_id")
    compensation_id = mission.get("existing_compensation_id")
    compensation_role = mission.get("compensation_role")
    if (task_id != CURRENT_DAILY_TASK_ID or compensation_id != CURRENT_DAILY_COMPENSATION_ID
            or compensation_role != "A"):
        raise TaskEngineError("daily mission must resume the one existing task and its source-role compensation")
    if mission.get("new_task_created") is not False or mission.get("new_compensation_created") is not False:
        raise TaskEngineError("daily mission projection cannot create tasks or compensations")
    slots = mission.get("stages")
    if not isinstance(slots, list) or len(slots) != 3:
        raise TaskEngineError("daily mission requires exactly the three existing A/B/C phases")
    seen, moments = set(), []
    for expected, slot in zip(DAILY_STAGE_TIMES, slots):
        role, clock_text, phase = expected
        if not isinstance(slot, dict):
            raise TaskEngineError("daily phase must be an object")
        if (slot.get("role") != role or slot.get("scheduled_time") != clock_text
                or slot.get("phase") != phase or slot.get("existing_task_id") != task_id
                or slot.get("compensation_claim_id") != (compensation_id if role == compensation_role else None)
                or slot.get("compensation_claim_state") != ("OPEN" if role == compensation_role else "NOT_APPLICABLE")
                or slot.get("task_created") is not False
                or slot.get("compensation_created") is not False):
            raise TaskEngineError("daily A/B/C phase identity or assignment mismatch")
        slot_id = slot.get("slot_id")
        if not isinstance(slot_id, str) or not slot_id.strip() or slot_id in seen:
            raise TaskEngineError("daily phase slot_id missing or duplicated")
        seen.add(slot_id)
        instant = parse_dt(slot.get("scheduled_local", ""))
        if slot.get("timezone") != "Asia/Tehran" or instant.utcoffset() != TEHRAN.utcoffset(instant):
            raise TaskEngineError("daily phase must use Asia/Tehran")
        moments.append(instant)
    for left, right in zip(moments, moments[1:]):
        if (right - left).total_seconds() < MIN_GAP_MINUTES * 60:
            raise TaskEngineError("daily phase spacing must be at least 60 minutes")
    return True


def build_daily_mission_schedule(service_date, existing_compensation):
    """Project A/B/C phases against the same existing NEXT-051 task/compensation.

    This does not append a task, create a new obligation, reserve quota, or
    declare an A/B/C phase complete. It merely maps the existing owner-authorized
    task to the three existing daily automation entry points.
    """
    receipt = validate_existing_daily_compensation(existing_compensation)
    if not isinstance(service_date, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", service_date):
        raise TaskEngineError("service_date must use YYYY-MM-DD")
    try:
        date_value = datetime.strptime(service_date, "%Y-%m-%d").date()
    except ValueError as exc:
        raise TaskEngineError("service_date is not a real calendar date") from exc
    stages = []
    for role, clock_text, phase in DAILY_STAGE_TIMES:
        scheduled = f"{service_date}T{clock_text}:00+03:30"
        slot_id = f"{role}-{service_date}-{clock_text.replace(':', '')}"
        stages.append({
            "slot_id": slot_id,
            "role": role,
            "phase": phase,
            "scheduled_time": clock_text,
            "scheduled_local": scheduled,
            "timezone": "Asia/Tehran",
            "existing_task_id": receipt["task_id"],
            "compensation_claim_id": receipt["compensation_id"] if role == receipt["role"] else None,
            "compensation_claim_state": receipt["status"] if role == receipt["role"] else "NOT_APPLICABLE",
            "task_created": False,
            "compensation_created": False,
            "quota_count": 0,
            "quota_state": "UNUSED",
        })
    mission = {
        "mission_id": CURRENT_DAILY_GOAL_ID,
        "service_date": date_value.isoformat(),
        "project_root": "POINT-0/GOLDEN",
        "current": "CURRENT-145",
        "mission_queue": "NEXT-051",
        "stabilized_stop": "POINT-ESKAN",
        "connection_id": CONNECTION_ID,
        "existing_task_id": receipt["task_id"],
        "existing_compensation_id": receipt["compensation_id"],
        "compensation_role": receipt["role"],
        "existing_compensation_status": receipt["status"],
        "quota_count": 0,
        "quota_state": "UNUSED",
        "new_task_created": False,
        "new_compensation_created": False,
        "stages": stages,
    }
    validate_daily_mission_schedule(mission)
    return mission


def validate_c_after_b_completion(b_receipt, c_started_at_utc, min_gap_minutes=MIN_GAP_MINUTES):
    """Fail closed unless C starts 60+ minutes after a verified B completion.

    This gate uses the B workflow's actual completed_at_utc, never a nominal
    scheduler target. An incomplete receipt returns DEFERRED.
    """
    if not isinstance(min_gap_minutes, int) or isinstance(min_gap_minutes, bool) or min_gap_minutes < MIN_GAP_MINUTES:
        raise TaskEngineError("C-after-B minimum gap cannot be less than 60 minutes")

    required_strings = (
        "receipt_id", "role", "status", "job_conclusion", "source_sha",
        "tested_sha", "clean_workspace_tested_sha", "clean_workspace_step_outcome",
        "completed_at_utc", "ledger_ref",
    )
    if not isinstance(b_receipt, dict):
        return {"decision": "DEFERRED", "reason": "B receipt missing or not an object",
                "quota_allowed": False}
    missing = [key for key in required_strings if not isinstance(b_receipt.get(key), str) or not b_receipt[key].strip()]
    if missing:
        return {"decision": "DEFERRED", "reason": "B receipt missing fields: " + ",".join(missing),
                "quota_allowed": False}
    if b_receipt["role"] != "B":
        return {"decision": "DEFERRED", "reason": "receipt is not a B completion",
                "quota_allowed": False}
    if b_receipt["status"] != "DONE WITH EVIDENCE" or b_receipt["job_conclusion"] != "success":
        return {"decision": "DEFERRED", "reason": "B execution did not complete successfully with evidence",
                "quota_allowed": False}
    if b_receipt.get("readback_verified") is not True:
        return {"decision": "DEFERRED", "reason": "B durable receipt was not independently read back",
                "quota_allowed": False}
    if b_receipt["clean_workspace_step_outcome"] != "success":
        return {"decision": "DEFERRED", "reason": "B clean-workspace verification is not successful",
                "quota_allowed": False}
    source_sha = b_receipt["source_sha"]
    if (not SHA_RE.fullmatch(source_sha)
        or b_receipt["tested_sha"] != source_sha
        or b_receipt["clean_workspace_tested_sha"] != source_sha):
        return {"decision": "DEFERRED", "reason": "B source/test/clean-workspace SHA mismatch",
                "quota_allowed": False}
    for key in ("test_count", "clean_workspace_test_count"):
        value = b_receipt.get(key)
        if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            return {"decision": "DEFERRED", "reason": "B has no positive verified test count",
                    "quota_allowed": False}
    if not b_receipt["ledger_ref"].startswith("https://"):
        return {"decision": "DEFERRED", "reason": "B ledger reference is not independently addressable",
                "quota_allowed": False}

    completed_text = b_receipt["completed_at_utc"]
    if not completed_text.endswith("Z"):
        return {"decision": "DEFERRED", "reason": "B completion timestamp is not canonical UTC-Z",
                "quota_allowed": False}
    if not isinstance(c_started_at_utc, str) or not c_started_at_utc.endswith("Z"):
        return {"decision": "DEFERRED", "reason": "C actual start must be canonical UTC-Z",
                "quota_allowed": False}
    try:
        completed = parse_dt(completed_text)
        started = parse_dt(c_started_at_utc)
    except TaskEngineError as exc:
        return {"decision": "DEFERRED", "reason": "invalid B/C actual timestamp: " + str(exc),
                "quota_allowed": False}
    if completed.utcoffset().total_seconds() != 0 or started.utcoffset().total_seconds() != 0:
        return {"decision": "DEFERRED", "reason": "B/C timestamps must be UTC",
                "quota_allowed": False}
    elapsed = (started - completed).total_seconds() / 60
    if elapsed < min_gap_minutes:
        return {"decision": "DEFERRED",
                "reason": f"C must wait at least {min_gap_minutes} minutes after actual B completion",
                "elapsed_minutes": elapsed,
                "remaining_minutes": min_gap_minutes - elapsed,
                "quota_allowed": False,
                "b_receipt_id": b_receipt["receipt_id"]}
    return {"decision": "ALLOW", "reason": "verified B completion and minimum gap satisfied",
            "elapsed_minutes": elapsed, "remaining_minutes": 0,
            "quota_allowed": True, "b_receipt_id": b_receipt["receipt_id"],
            "source_sha": source_sha}

def validate_schedule(entries, min_gap_minutes=MIN_GAP_MINUTES):
    if not isinstance(entries, list) or not entries:
        raise TaskEngineError("schedule entries required")
    if not isinstance(min_gap_minutes, int) or min_gap_minutes < MIN_GAP_MINUTES:
        raise TaskEngineError("minimum gap cannot be less than 60 minutes")
    ids, moments = set(), []
    for entry in entries:
        tid, role = entry.get("task_id"), entry.get("role")
        if not tid or tid in ids or role not in ROLES:
            raise TaskEngineError("task id must be unique and role recognized")
        ids.add(tid)
        dt = parse_dt(entry.get("scheduled_local", ""))
        if entry.get("timezone") != "Asia/Tehran" or dt.utcoffset() != TEHRAN.utcoffset(dt):
            raise TaskEngineError("schedule must use Asia/Tehran timezone and offset")
        moments.append((dt, tid))
    moments.sort()
    for (left, left_id), (right, right_id) in zip(moments, moments[1:]):
        gap = (right - left).total_seconds() / 60
        if gap < min_gap_minutes:
            raise TaskEngineError(f"minimum spacing violated: {left_id} -> {right_id} ({gap:g} min)")
    return True

def validate_scheduler_capacity(entries, limit=MAX_SCHEDULED_AUTOMATIONS):
    registered = [e for e in entries if e.get("scheduler_backed") is True]
    if limit != MAX_SCHEDULED_AUTOMATIONS:
        raise TaskEngineError("scheduler limit is fixed by the connected plan")
    if len(registered) > limit:
        raise TaskEngineError(f"scheduler capacity exceeded: {len(registered)} > {limit}")
    roles = [e.get("role") for e in registered]
    if set(roles) - {"A", "B", "C"} or len(roles) != len(set(roles)):
        raise TaskEngineError("only unique A/B/C roles may be scheduler-backed")
    return len(registered)

def build_nov29_plan():
    """Three registered A/B/C triggers plus four named logical compensation slots."""
    rows = [
        ("A","03:42","SYNTH-COMP-A-HISTORICAL-001",True),
        ("B","04:42","SYNTH-DAILY-B-001",True),
        ("C","05:42","SYNTH-DAILY-C-001",True),
        ("D","06:42","SYNTH-COMP-B-HISTORICAL-001",False),
        ("E","07:42","SYNTH-COMP-C-HISTORICAL-001",False),
        ("F","08:42","SYNTH-COMP-B-HISTORICAL-002",False),
        ("G","09:42","SYNTH-COMP-C-HISTORICAL-002",False),
    ]
    entries = [{"task_id": f"{r}-2026-11-29-{t.replace(':','')}", "role": r,
                "scheduled_local": f"2026-11-29T{t}:00+03:30",
                "timezone": "Asia/Tehran",
                "mission_id": "SYNTH-MISSION-001",
                "purpose": p,
                "scheduler_backed": registered,
                "execution_mode": "AUTOMATION" if registered else "LOGICAL_QUEUE_ONLY"}
               for r,t,p,registered in rows]
    validate_schedule(entries)
    validate_scheduler_capacity(entries)
    return entries

def handoff_state(slots, next_entries):
    return {"project_root": "POINT-0/GOLDEN",
            "mission_id": "SYNTH-MISSION-001",
            "slots": [{"slot_id": s["slot_id"], "classification": classify_slot(s)} for s in slots],
            "open_compensations": compensation_obligations(slots),
            "next_task": next_entries[0] if next_entries else None,
            "scheduler_backed_count": validate_scheduler_capacity(next_entries),
            "scheduler_limit": MAX_SCHEDULED_AUTOMATIONS,
            "owner_approval": "REQUIRED_FOR_PROMOTION",
            "protected_lanes_write": False}


def validate_copy2_lane_resume_map(resume_map):
    """Fail closed on a stale, disconnected, or unsafe Copy2 resume map."""
    required = {"schema_version", "map_id", "project_root", "captured_at_tehran",
                "captured_at_utc", "source_snapshot_sha", "navigation", "lanes",
                "source_pin_check", "watchdog_findings", "write_policy"}
    if not isinstance(resume_map, dict) or not required.issubset(resume_map):
        raise TaskEngineError("resume map missing required fields")
    if resume_map["project_root"] != "POINT-0/GOLDEN":
        raise TaskEngineError("resume map must use the sole POINT-0/GOLDEN root")
    if not SHA_RE.fullmatch(str(resume_map["source_snapshot_sha"])):
        raise TaskEngineError("resume map source snapshot SHA invalid")
    if parse_dt(resume_map["captured_at_tehran"]).utcoffset() != TEHRAN.utcoffset(parse_dt(resume_map["captured_at_tehran"])):
        raise TaskEngineError("resume map capture time must be Tehran-local")
    if not resume_map["captured_at_utc"].endswith("Z") or parse_dt(resume_map["captured_at_utc"]).utcoffset().total_seconds() != 0:
        raise TaskEngineError("resume map UTC capture must use Z")
    nav = resume_map["navigation"]
    if not isinstance(nav, dict) or nav.get("current_checkpoint") != "CURRENT-145" or nav.get("sole_next") != "NEXT-051":
        raise TaskEngineError("resume map must preserve CURRENT-145 and sole NEXT-051")
    for key in ("reference_index_blob_sha", "current_checkpoint_blob_sha", "next_blob_sha"):
        if not SHA_RE.fullmatch(str(nav.get(key, ""))):
            raise TaskEngineError(f"navigation blob SHA invalid: {key}")
    lanes = resume_map["lanes"]
    if not isinstance(lanes, list) or not lanes:
        raise TaskEngineError("resume map lanes required")
    ids, by_id = set(), {}
    for lane in lanes:
        if not isinstance(lane, dict):
            raise TaskEngineError("lane entry must be object")
        lane_id = lane.get("lane_id")
        if not lane_id or lane_id in ids:
            raise TaskEngineError("lane_id missing or duplicated")
        ids.add(lane_id); by_id[lane_id] = lane
        if not lane.get("repository") or not lane.get("branch"):
            raise TaskEngineError("lane repository and branch required")
        if not SHA_RE.fullmatch(str(lane.get("sha", ""))):
            raise TaskEngineError(f"lane SHA invalid: {lane_id}")
        if not isinstance(lane.get("write_allowed"), bool):
            raise TaskEngineError("lane write_allowed must be boolean")
    protected = {"public-main", "public-copy1", "public-copy2-reference",
                 "public-pr185", "public-pr186", "rahm-main", "rahm-copy2-base"}
    if any(by_id.get(x, {}).get("write_allowed") is not False for x in protected):
        raise TaskEngineError("protected or reference lanes must be read-only")
    active = resume_map.get("active_copy2_lane")
    if active != "rahm-copy2-pr3" or by_id.get(active, {}).get("write_allowed") is not True:
        raise TaskEngineError("only the authorized private RAHM Copy2 PR3 proposal lane may be active")
    if by_id[active].get("pr_number") != 3 or by_id[active].get("status") != "OPEN_DRAFT_UNMERGED":
        raise TaskEngineError("active Copy2 proposal must remain PR3 open/draft/unmerged")
    if nav.get("main_head_sha") != by_id["public-main"]["sha"]:
        raise TaskEngineError("live MAIN SHA and navigation pin must match")
    copy1 = by_id["public-copy1"]
    if copy1.get("content_equal_to_main") is not True:
        raise TaskEngineError("Copy1 content alignment evidence is incomplete")
    if copy1.get("status") == "IDENTICAL_TO_MAIN":
        if copy1.get("sha") != by_id["public-main"]["sha"] or copy1.get("behind_main_commits") != 0:
            raise TaskEngineError("Copy1 identical-ref evidence is inconsistent")
    elif copy1.get("status") == "CONTENT_ALIGNED_WITH_MAIN_NO_FILE_DIFF":
        if copy1.get("behind_main_commits") != 1:
            raise TaskEngineError("Copy1 one-commit content alignment evidence is inconsistent")
    else:
        raise TaskEngineError("Copy1 alignment status unknown")
    copy2_ref = by_id["public-copy2-reference"]
    if copy2_ref.get("status") != "DIVERGED_FROM_MAIN" or not isinstance(copy2_ref.get("ahead_main_commits"), int) or not isinstance(copy2_ref.get("behind_main_commits"), int) or (copy2_ref.get("ahead_main_commits", 0) <= 0 and copy2_ref.get("behind_main_commits", 0) <= 0):
        raise TaskEngineError("public Copy2 drift must remain explicit")
    for pr_id in ("public-pr185", "public-pr186"):
        if by_id[pr_id].get("status") != "OPEN_DRAFT_UNMERGED" or by_id[pr_id].get("write_allowed") is not False:
            raise TaskEngineError("public Copy2 proposals must remain open and unpromoted")
    pr186 = by_id["public-pr186"]
    if pr186.get("stacked_on_pr") != 185 or pr186.get("stack_status") != "DIVERGED_FROM_CURRENT_PR185_HEAD":
        raise TaskEngineError("PR186 must preserve the observed divergent stack state")
    if pr186.get("behind_pr185_commits") <= 0 or pr186.get("ci_base_current") is not False:
        raise TaskEngineError("PR186 stale base/behind state must remain explicit")
    if by_id[active].get("base_sha") != by_id["rahm-copy2-base"]["sha"]:
        raise TaskEngineError("PR3 base pin must match the private Copy2 base")
    if by_id[active]["sha"] != resume_map["source_snapshot_sha"]:
        raise TaskEngineError("active Copy2 snapshot SHA must match map source pin")
    pin = resume_map["source_pin_check"]
    if pin.get("status") != "UNVERIFIED_CROSS_REPOSITORY_EQUIVALENCE" or pin.get("equivalence_proven") is not False:
        raise TaskEngineError("cross-repository Copy2 source equivalence must remain explicitly unverified")
    findings = resume_map["watchdog_findings"]
    required_findings = {"README-CURRENT-144-VS-INDEX-CURRENT-145", "STALE-EMBEDDED-MAIN-SHA-90A0282-VS-LIVE-408009"}
    if not isinstance(findings, list) or not required_findings.issubset({f.get("finding_id") for f in findings if isinstance(f, dict)}):
        raise TaskEngineError("resume map must retain the observed stale-anchor findings")
    if any(f.get("status") != "OPEN" for f in findings if f.get("finding_id") in required_findings):
        raise TaskEngineError("stale anchor findings cannot be silently closed")
    policy = resume_map["write_policy"]
    if not isinstance(policy, dict) or any(policy.get(k) is not False for k in ("main", "master", "child", "copy1", "rahm_main", "public_copy2")):
        raise TaskEngineError("protected-lane write policy must remain disabled")
    return True


HANDOFF_STATUSES = {"DONE WITH EVIDENCE", "FEASIBLE AND QUEUED", "REQUIRES EXTERNAL ACTION"}

def validate_point_handoff_receipt(receipt, expected_parent_receipt_id=None):
    """Validate a portable point-to-point receipt; fail closed on broken continuity.

    This validates handoff continuity only. It never grants quota: quota_used()
    remains the sole quota gate and requires a live Actions API run snapshot.
    """
    required = {
        "schema_version", "project_root", "mission_id",
        "previous_point_id", "previous_receipt_id",
        "current_point_id", "current_receipt_id", "task_id", "role",
        "status", "repository", "candidate_branch",
        "source_sha", "tested_sha", "actions_api_head_sha",
        "changed_paths", "no_change_reason",
        "started_at_utc", "completed_at_utc",
        "started_at_tehran", "completed_at_tehran",
        "ci_run_id", "ci_conclusion", "tests_passed",
        "clean_workspace_status", "open_items", "blocker", "next_action"
    }
    if not isinstance(receipt, dict) or not required.issubset(receipt):
        raise TaskEngineError("handoff receipt missing required fields")
    if set(receipt) != required:
        raise TaskEngineError("handoff receipt contains fields outside the strict schema")
    if not isinstance(expected_parent_receipt_id, str) or not expected_parent_receipt_id.strip():
        raise TaskEngineError("verified parent receipt id is mandatory; standalone handoff is forbidden")
    if receipt["schema_version"] != 1 or receipt["project_root"] != "POINT-0/GOLDEN":
        raise TaskEngineError("handoff receipt must remain on schema v1 and sole GOLDEN root")
    for key in ("mission_id", "previous_point_id", "previous_receipt_id",
                "current_point_id", "current_receipt_id", "task_id", "candidate_branch"):
        if not isinstance(receipt.get(key), str) or not receipt[key].strip():
            raise TaskEngineError(f"handoff receipt field required: {key}")
    if receipt["current_point_id"] == receipt["previous_point_id"]:
        raise TaskEngineError("handoff must advance to a new point")
    if receipt["current_receipt_id"] == receipt["previous_receipt_id"]:
        raise TaskEngineError("handoff receipt id must be new")
    if expected_parent_receipt_id is not None and receipt["previous_receipt_id"] != expected_parent_receipt_id:
        raise TaskEngineError("handoff parent receipt mismatch")
    if receipt["role"] not in {"A", "B", "C"}:
        raise TaskEngineError("daily engine role must be A, B or C")
    if receipt["status"] not in HANDOFF_STATUSES:
        raise TaskEngineError("invalid handoff status")
    if receipt["blocker"] is not None and (not isinstance(receipt["blocker"], str) or not receipt["blocker"].strip()):
        raise TaskEngineError("blocker must be null or a non-empty string")
    if receipt["status"] == "REQUIRES EXTERNAL ACTION":
        if not isinstance(receipt["blocker"], str) or not receipt["blocker"].strip():
            raise TaskEngineError("external-action handoff requires an explicit blocker")
        if any(receipt[k] is not None for k in ("ci_run_id", "ci_conclusion", "tests_passed")):
            raise TaskEngineError("external-action handoff cannot claim CI or passing tests")
        if receipt["clean_workspace_status"] != "NOT_RUN":
            raise TaskEngineError("external-action handoff cannot claim clean-workspace execution")
    if receipt["repository"] != "palang-public-lab-synthetic/fixture-ledger":
        raise TaskEngineError("handoff must identify the authorized private RAHM repository")
    if not isinstance(receipt["changed_paths"], list) or any(not isinstance(p, str) or not p.strip() for p in receipt["changed_paths"]):
        raise TaskEngineError("changed_paths must be a list of non-empty paths")
    if not isinstance(receipt["open_items"], list):
        raise TaskEngineError("open_items must be a list")
    if not isinstance(receipt["next_action"], str) or not receipt["next_action"].strip():
        raise TaskEngineError("handoff next_action is required")
    try:
        for utc_key, tehran_key in (("started_at_utc", "started_at_tehran"),
                                    ("completed_at_utc", "completed_at_tehran")):
            utc_dt = parse_dt(receipt[utc_key])
            tehran_dt = parse_dt(receipt[tehran_key])
            if not receipt[utc_key].endswith("Z") or utc_dt.utcoffset().total_seconds() != 0:
                raise TaskEngineError("handoff UTC timestamps must use Z")
            if tehran_dt.utcoffset() != TEHRAN.utcoffset(tehran_dt):
                raise TaskEngineError("handoff Tehran timestamps must use Asia/Tehran offset")
            if utc_dt != tehran_dt:
                raise TaskEngineError("UTC and Tehran timestamps must represent the same instant")
        if parse_dt(receipt["completed_at_utc"]) < parse_dt(receipt["started_at_utc"]):
            raise TaskEngineError("handoff completion precedes start")
    except (TypeError, AttributeError) as exc:
        raise TaskEngineError("invalid handoff timestamps") from exc
    if receipt["status"] == "DONE WITH EVIDENCE":
        for key in ("source_sha", "tested_sha", "actions_api_head_sha"):
            if not isinstance(receipt[key], str) or not SHA_RE.fullmatch(receipt[key]):
                raise TaskEngineError(f"completed handoff requires valid {key}")
        if not (receipt["source_sha"] == receipt["tested_sha"] == receipt["actions_api_head_sha"]):
            raise TaskEngineError("completed handoff SHA mismatch")
        if not isinstance(receipt["ci_run_id"], int) or receipt["ci_run_id"] <= 0:
            raise TaskEngineError("completed handoff requires real CI run id")
        if receipt["ci_conclusion"] != "success":
            raise TaskEngineError("completed handoff requires successful CI")
        if not isinstance(receipt["tests_passed"], int) or receipt["tests_passed"] < 1:
            raise TaskEngineError("completed handoff requires positive passing test count")
        if receipt["clean_workspace_status"] != "PASS":
            raise TaskEngineError("completed handoff requires clean-workspace PASS")
        if not receipt["changed_paths"] and not (isinstance(receipt["no_change_reason"], str) and receipt["no_change_reason"].strip()):
            raise TaskEngineError("completed handoff requires changed paths or execution-backed no-change reason")
    return True


# POINT-0/0.0 owner-input intake hook: classify before the shared mission queue.
INTAKE_TYPES = {"NEW", "CORRECTION", "SUPERSEDES", "DUPLICATE"}

def intake_fingerprint(record):
    """Stable content identity; intentionally excludes mutable timestamps/labels."""
    if not isinstance(record, dict):
        raise TaskEngineError("intake record must be an object")
    content = record.get("content")
    refs = record.get("evidence_refs", [])
    if not isinstance(content, str) or not content.strip():
        raise TaskEngineError("intake content is required")
    if not isinstance(refs, list) or any(not isinstance(x, str) or not x.strip() for x in refs):
        raise TaskEngineError("evidence_refs must be a list of non-empty strings")
    canonical = json.dumps({"content": content.strip(), "evidence_refs": sorted(set(refs))},
                           ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    import hashlib
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

def classify_intake(record, existing_records=()):
    """Deterministic hook. Exact fingerprint => DUPLICATE; relationship is explicit, not guessed.

    Returns an immutable-style disposition object for downstream routing. Corrections or
    supersessions require the owner/input to provide related_intake_id and relation.
    Similarity is not silently treated as duplicate; downstream can request human review.
    """
    if not isinstance(record, dict):
        raise TaskEngineError("intake record must be an object")
    intake_id = record.get("intake_id")
    if not isinstance(intake_id, str) or not intake_id.strip():
        raise TaskEngineError("intake_id required")
    fingerprint = intake_fingerprint(record)
    relation = record.get("relation")
    related_id = record.get("related_intake_id")
    if relation is not None and relation not in {"CORRECTION", "SUPERSEDES", "DUPLICATE"}:
        raise TaskEngineError("unsupported intake relation")
    if relation and (not isinstance(related_id, str) or not related_id.strip()):
        raise TaskEngineError("explicit relation requires related_intake_id")
    if any(not isinstance(x, dict) for x in existing_records):
        raise TaskEngineError("existing intake records must be objects")
    exact_matches = [x for x in existing_records if x.get("fingerprint") == fingerprint]
    if exact_matches:
        return {"intake_id": intake_id, "fingerprint": fingerprint,
                "classification": "DUPLICATE", "related_intake_id": exact_matches[0].get("intake_id"),
                "requires_review": False, "route": "LINK_EXISTING_NO_NEW_TASK"}
    if relation == "DUPLICATE":
        return {"intake_id": intake_id, "fingerprint": fingerprint,
                "classification": "DUPLICATE", "related_intake_id": related_id,
                "requires_review": True, "route": "LINK_EXISTING_REVIEW"}
    if relation in {"CORRECTION", "SUPERSEDES"}:
        if not any(x.get("intake_id") == related_id for x in existing_records):
            raise TaskEngineError("related intake id not found; cannot link correction/supersession")
        return {"intake_id": intake_id, "fingerprint": fingerprint,
                "classification": relation, "related_intake_id": related_id,
                "requires_review": True, "route": "APPEND_HISTORY_AND_RECONCILE_PARENT"}
    return {"intake_id": intake_id, "fingerprint": fingerprint,
            "classification": "NEW", "related_intake_id": None,
            "requires_review": False, "route": "APPEND_0.0_AND_SHARED_QUEUE"}


# PL EXECUTION HOOK: owner input -> classify -> append durable 0.0 event ->
# append shared task only when NEW -> independent read-back. Live persistence adapter is injected.
def validate_intake_time_pair(received_at_utc, received_at_tehran):
    utc_dt = parse_dt(received_at_utc); tehran_dt = parse_dt(received_at_tehran)
    if not received_at_utc.endswith("Z") or utc_dt.utcoffset().total_seconds() != 0:
        raise TaskEngineError("intake canonical time must be UTC Z")
    if tehran_dt.utcoffset() != TEHRAN.utcoffset(tehran_dt):
        raise TaskEngineError("intake derived time must use Asia/Tehran")
    if utc_dt != tehran_dt:
        raise TaskEngineError("intake UTC/Tehran timestamps must be same instant")
    return utc_dt, tehran_dt

def build_intake_event(record, existing_records, parent_receipt_id, received_at_utc, received_at_tehran):
    """Pure PL stage: validate anchor/parent and produce append-only event + route."""
    if not isinstance(parent_receipt_id, str) or not parent_receipt_id.strip():
        raise TaskEngineError("0.0 parent receipt mandatory; disconnected intake forbidden")
    validate_intake_time_pair(received_at_utc, received_at_tehran)
    d = classify_intake(record, existing_records)
    event = {"schema_version":1,"project_root":"POINT-0/GOLDEN","intake_id":record["intake_id"],
      "fingerprint":d["fingerprint"],"classification":d["classification"],
      "related_intake_id":d["related_intake_id"],"requires_review":d["requires_review"],
      "route":d["route"],"parent_receipt_id":parent_receipt_id,
      "received_at_utc":received_at_utc,"received_at_tehran":received_at_tehran,
      "content":record["content"].strip(),"evidence_refs":sorted(set(record.get("evidence_refs",[])))}
    task = ({"task_id":"INTAKE-"+record["intake_id"],"source_intake_id":record["intake_id"],
      "parent_receipt_id":parent_receipt_id,"project_root":"POINT-0/GOLDEN","status":"OPEN",
      "mission_queue":"NEXT-051","priority":"NEXT_AVAILABLE"}
      if d["classification"] == "NEW" else None)
    return {"event":event,"task_append":task,"routing_action":d["route"]}

def execute_intake_hook(record, existing_records, parent_receipt_id, received_at_utc, received_at_tehran,
                        append_event, append_task, readback_event, readback_task):
    """Execute append-only intake with independent event AND task read-back.

    A NEW item is not reported as durable/queued until both records have non-empty
    adapter references and the exact appended objects are independently read back.
    """
    if not all(callable(x) for x in (append_event, append_task, readback_event, readback_task)):
        raise TaskEngineError("durable event/task append and independent read-back adapters required")
    built = build_intake_event(record, existing_records, parent_receipt_id,
                               received_at_utc, received_at_tehran)
    write_ref = append_event(built["event"])
    if not isinstance(write_ref, str) or not write_ref.strip():
        raise TaskEngineError("intake event append did not return a durable reference")
    observed = readback_event(record["intake_id"])
    if observed != built["event"]:
        raise TaskEngineError("intake independent read-back mismatch")

    task_ref = None
    task_readback_verified = None
    if built["task_append"] is not None:
        task_ref = append_task(built["task_append"])
        if not isinstance(task_ref, str) or not task_ref.strip():
            raise TaskEngineError("shared queue append did not return a durable reference")
        observed_task = readback_task(built["task_append"]["task_id"])
        if observed_task != built["task_append"]:
            raise TaskEngineError("shared queue independent read-back mismatch")
        task_readback_verified = True

    return {
        "status": "DONE WITH EVIDENCE",
        "event": built["event"],
        "write_ref": write_ref,
        "event_readback_verified": True,
        "readback_verified": True,
        "task_append": built["task_append"],
        "task_ref": task_ref,
        "task_readback_verified": task_readback_verified,
        "routing_action": built["routing_action"],
    }


# One compensation mission may have three numbered point stages, but only
# one underlying missed quota. Stage serials are independent per role.
def build_compensation_sequence(mission_id, source_obligation_id, quota_role,
                                serials, created_at_utc, created_at_tehran):
    required_roles = {"A", "B", "C"}
    if not isinstance(mission_id, str) or not mission_id.strip():
        raise TaskEngineError("compensation mission_id required")
    if not isinstance(source_obligation_id, str) or not source_obligation_id.strip():
        raise TaskEngineError("source compensation obligation required")
    if quota_role not in required_roles:
        raise TaskEngineError("quota role must be A, B or C")
    if not source_obligation_id.startswith("COMP-" + quota_role + "-"):
        raise TaskEngineError("source obligation role must match the single quota role")
    if not isinstance(serials, dict) or set(serials) != required_roles:
        raise TaskEngineError("exactly one serial per A, B and C stage is required")
    for role, serial in serials.items():
        if isinstance(serial, bool) or not isinstance(serial, int) or serial < 1:
            raise TaskEngineError("stage serials must be positive integers")
    validate_intake_time_pair(created_at_utc, created_at_tehran)
    stages = [
        {"stage_id": f"{role}.{serials[role]:06d}", "role": role,
         "serial": serials[role], "status": "OPEN", "quota_units": 0}
        for role in ("A", "B", "C")
    ]
    if len({stage["stage_id"] for stage in stages}) != 3:
        raise TaskEngineError("compensation stage IDs must be unique")
    return {
        "schema_version": 1,
        "project_root": "POINT-0/GOLDEN",
        "queue": "NEXT-051",
        "connection_id": "PALANG-SYNTHETIC-CONNECTION-001",
        "mission_id": mission_id,
        "source_obligation_id": source_obligation_id,
        "quota_claim": {"role": quota_role, "units": 1,
                        "status": "PENDING_EVIDENCE", "consumed": False},
        "quota_units_total": 1,
        "created_at_utc": created_at_utc,
        "created_at_tehran": created_at_tehran,
        "stages": stages,
    }
