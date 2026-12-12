"""Public synthetic-only reference model for one mission with three phases."""
from datetime import datetime
from zoneinfo import ZoneInfo
TEHRAN=ZoneInfo("Asia/Tehran")
MISSION_ID="DEMO-MISSION-001"
TASK_ID="DEMO-TASK-001"
COMPENSATION_ID="DEMO-COMP-A-001"
CONNECTION_ID="DEMO-CONNECTION-001"
PHASES=(("A","08:00","RECONCILE_AND_PREPARE"),
        ("B","12:00","IMPLEMENT_AND_VALIDATE"),
        ("C","22:59","INDEPENDENT_READBACK_AND_GATE"))
class ModelError(ValueError): pass
def _utc(value):
    if not isinstance(value,str) or not value.endswith("Z"): raise ModelError("UTC-Z timestamp required")
    try: return datetime.fromisoformat(value[:-1]+"+00:00")
    except ValueError as exc: raise ModelError("invalid timestamp") from exc
def build_projection(day_text, comp):
    required=("compensation_id","role","task_id","status","quota_count","connection_id")
    if not isinstance(comp,dict) or any(k not in comp for k in required): raise ModelError("compensation receipt incomplete")
    if (comp["compensation_id"]!=COMPENSATION_ID or comp["role"]!="A" or comp["task_id"]!=TASK_ID
        or comp["status"]!="OPEN" or comp["quota_count"]!=0 or comp["connection_id"]!=CONNECTION_ID):
        raise ModelError("source compensation identity or state mismatch")
    try: day=datetime.strptime(day_text,"%Y-%m-%d").date()
    except (TypeError,ValueError) as exc: raise ModelError("invalid service date") from exc
    phases=[]
    for role,clock,purpose in PHASES:
        h,m=map(int,clock.split(":"))
        local=datetime(day.year,day.month,day.day,h,m,tzinfo=TEHRAN)
        claim=role==comp["role"]
        phases.append({"role":role,"phase":purpose,"scheduled_time":clock,
            "scheduled_local":local.isoformat(),"timezone":"Asia/Tehran","task_id":TASK_ID,
            "compensation_claim_id":COMPENSATION_ID if claim else None,
            "compensation_claim_state":"OPEN" if claim else "NOT_APPLICABLE",
            "quota_count":0,"quota_state":"UNUSED"})
    return {"mission_id":MISSION_ID,"task_id":TASK_ID,"connection_id":CONNECTION_ID,
        "phases":phases,"new_tasks_created":0,"new_compensations_created":0,
        "quota_count":0,"quota_state":"UNUSED","execution":"NOT_EXECUTED",
        "delivery":"NOT_RECORDED","receiver_ack":"NOT_VERIFIED","owner_ack":"NOT_VERIFIED","gpr":"OFF"}
def evaluate(stage,*,scheduler_status,runner_status,mode="SIMULATED",source_sha=None,
             tested_sha=None,private_ci=False,normal_tests=0,clean_tests=0,receipt=False,readback=False):
    if not isinstance(stage,dict) or stage.get("task_id")!=TASK_ID:
        return {"status":"UNASSIGNED","quota_count":0,"compensation":"UNCHANGED"}
    if scheduler_status=="completed" and runner_status is None:
        return {"status":"SCHEDULER_ONLY","quota_count":0,"compensation":"OPEN"}
    if runner_status=="BOOTSTRAP_FAILED":
        return {"status":"BLOCKED_PRE_STEP","quota_count":0,"compensation":"OPEN"}
    if runner_status!="WORKER_COMPLETED":
        return {"status":"NOT_EXECUTED","quota_count":0,"compensation":"OPEN"}
    if mode!="LIVE": return {"status":"SIMULATED_ONLY","quota_count":0,"compensation":"OPEN"}
    valid=(isinstance(source_sha,str) and len(source_sha)==40 and source_sha==tested_sha
        and private_ci is True and isinstance(normal_tests,int) and not isinstance(normal_tests,bool) and normal_tests>0
        and isinstance(clean_tests,int) and not isinstance(clean_tests,bool) and clean_tests>0
        and receipt is True and readback is True)
    if not valid: return {"status":"RESULT_PENDING_VERIFICATION","quota_count":0,"compensation":"OPEN"}
    return {"status":"VERIFIED_EXECUTION","quota_count":1,
        "compensation":"VERIFIED_USED" if stage.get("compensation_claim_id") else "UNCHANGED"}
def c_gate(b,started):
    if not isinstance(b,dict) or b.get("status")!="VERIFIED_EXECUTION" or not isinstance(b.get("completed_at_utc"),str):
        return {"decision":"HOLD","quota_allowed":False}
    try: elapsed=(_utc(started)-_utc(b["completed_at_utc"])).total_seconds()/60
    except ModelError: return {"decision":"HOLD","quota_allowed":False}
    return {"decision":"ALLOW" if elapsed>=60 else "HOLD","elapsed_minutes":elapsed,"quota_allowed":elapsed>=60}
def delivery_state(real_receipt=False,receiver_ack=False,owner_ack=False):
    return {"delivery":"DELIVERY_RECEIPT_VERIFIED" if real_receipt else "SEALED_AWAITING_TRANSPORT",
        "receiver_ack":"ACKNOWLEDGED" if receiver_ack else "NOT_VERIFIED",
        "owner_ack":"ACKNOWLEDGED" if owner_ack else "NOT_VERIFIED","gpr":"OFF"}
