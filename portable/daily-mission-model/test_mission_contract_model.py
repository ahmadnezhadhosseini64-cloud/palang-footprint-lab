import unittest
from mission_contract_model import *
COMP={"compensation_id":COMPENSATION_ID,"role":"A","task_id":TASK_ID,
      "status":"OPEN","quota_count":0,"connection_id":CONNECTION_ID}
class SyntheticMissionTests(unittest.TestCase):
 def setUp(self): self.m=build_projection("2026-12-13",COMP)
 def test_daily_schedule(self): self.assertEqual([p["scheduled_time"] for p in self.m["phases"]],["08:00","12:00","22:59"])
 def test_single_task_only(self): self.assertEqual({p["task_id"] for p in self.m["phases"]},{TASK_ID})
 def test_compensation_source_role_only(self): self.assertEqual([p["compensation_claim_id"] for p in self.m["phases"]],[COMPENSATION_ID,None,None])
 def test_no_new_task_comp_or_quota(self): self.assertEqual((self.m["new_tasks_created"],self.m["new_compensations_created"],self.m["quota_count"]),(0,0,0))
 def test_wrong_compensation_rejected(self):
  with self.assertRaises(ModelError): build_projection("2026-12-13",dict(COMP,role="B"))
 def test_scheduler_is_not_execution(self): self.assertEqual(evaluate(self.m["phases"][0],scheduler_status="completed",runner_status=None)["status"],"SCHEDULER_ONLY")
 def test_pre_step_failure_is_blocked(self):
  r=evaluate(self.m["phases"][0],scheduler_status="completed",runner_status="BOOTSTRAP_FAILED")
  self.assertEqual((r["status"],r["quota_count"],r["compensation"]),("BLOCKED_PRE_STEP",0,"OPEN"))
 def test_simulation_never_consumes(self):
  r=evaluate(self.m["phases"][0],scheduler_status="completed",runner_status="WORKER_COMPLETED",mode="SIMULATED",
    source_sha="a"*40,tested_sha="a"*40,private_ci=True,normal_tests=2,clean_tests=2,receipt=True,readback=True)
  self.assertEqual((r["status"],r["quota_count"]),("SIMULATED_ONLY",0))
 def test_live_requires_exact_source_and_readback(self):
  r=evaluate(self.m["phases"][1],scheduler_status="completed",runner_status="WORKER_COMPLETED",mode="LIVE",
    source_sha="a"*40,tested_sha="b"*40,private_ci=True,normal_tests=2,clean_tests=2,receipt=True,readback=True)
  self.assertEqual(r["status"],"RESULT_PENDING_VERIFICATION")
 def test_c_gate_actual_completion_plus_sixty(self):
  b={"status":"VERIFIED_EXECUTION","completed_at_utc":"2026-12-13T10:00:00Z"}
  self.assertEqual(c_gate(b,"2026-12-13T10:59:00Z")["decision"],"HOLD")
  self.assertEqual(c_gate(b,"2026-12-13T11:00:00Z")["decision"],"ALLOW")
 def test_delivery_ack_are_separate_and_gpr_off(self):
  r=delivery_state()
  self.assertEqual(r["delivery"],"SEALED_AWAITING_TRANSPORT")
  self.assertEqual(r["receiver_ack"],"NOT_VERIFIED")
  self.assertEqual(r["owner_ack"],"NOT_VERIFIED")
  self.assertEqual(r["gpr"],"OFF")
if __name__=="__main__": unittest.main()
