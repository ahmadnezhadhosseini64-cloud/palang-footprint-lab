import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "host-entry-gateway"))
from gateway import GateError, HostEntryGateway

REPO = "ahmadnezhadhosseini64-cloud/palang-footprint-lab"
SNAPSHOT = "PALANG-COPY3-PUBLIC-SNAPSHOT-2026-11-29-v1"
BRANCH = "host/palang-entry-gateway-20261130"

def identity():
    return {"host_id":"palang-yar-current-session","session_id":"NOT_EXPOSED_BY_PLATFORM","provider":"OpenAI","model_version":"GPT-6","platform":"ChatGPT Android","available_tools":["GitHub repository read/write via connected integration","Python isolated execution"],"repository_access_tested":"BRANCH","identity_status":"DECLARED_NOT_AUTHENTICATED","copy1_access":"MUST_BE_DENIED","copy2_access":"MUST_BE_DENIED","core_access":"MUST_BE_DENIED","rahm_access":"MUST_BE_DENIED","message_1_only":True,"work_started":False}

def mission():
    return {"task_id":"P0-HOST-ENTRY-GATEWAY-0001","root_id":"POINT-0/GOLDEN","snapshot_id":SNAPSHOT,"repository":REPO,"branch":BRANCH,"target_branch":"setup/copy3-public-starter-20261130","objective":"Build and test a fail-closed host-entry gate in Copy3 work areas.","allowed_paths":["workspace/host-entry-gateway/gateway.py","workspace/tests/test_host_entry_gateway.py","workspace/host-entry-gateway/README.md"]}

class HostEntryGatewayTests(unittest.TestCase):
    def setUp(self): self.g = HostEntryGateway(REPO, SNAPSHOT)
    def admit(self):
        self.g.submit_message_1(identity()); self.g.record_owner_decision(True); self.g.issue_message_2(mission())
    def test_message_2_blocked_before_identity(self):
        with self.assertRaises(GateError): self.g.issue_message_2(mission())
    def test_message_1_rejects_claimed_authentication(self):
        r=identity(); r["identity_status"]="OWNER_VERIFIED"
        with self.assertRaises(GateError): self.g.submit_message_1(r)
    def test_message_1_rejects_work_started(self):
        r=identity(); r["work_started"]=True
        with self.assertRaises(GateError): self.g.submit_message_1(r)
    def test_owner_rejection_stops_entry(self):
        self.g.submit_message_1(identity()); self.g.record_owner_decision(False)
        with self.assertRaises(GateError): self.g.issue_message_2(mission())
    def test_wrong_root_is_rejected(self):
        self.g.submit_message_1(identity()); self.g.record_owner_decision(True)
        m=mission(); m["root_id"]="ANOTHER-ROOT"
        with self.assertRaises(GateError): self.g.issue_message_2(m)
    def test_private_or_other_repo_is_rejected(self):
        self.g.submit_message_1(identity()); self.g.record_owner_decision(True)
        m=mission(); m["repository"]="private/core"
        with self.assertRaises(GateError): self.g.issue_message_2(m)
    def test_unsafe_or_control_plane_paths_are_rejected(self):
        for path in ("../secrets.txt","/etc/passwd","GOVERNANCE.md",".github/workflows/evil.yml","docs/MASTER.md"):
            with self.subTest(path=path), self.assertRaises(GateError): HostEntryGateway.validate_path(path)
    def test_work_is_blocked_until_message_2(self):
        self.g.submit_message_1(identity())
        with self.assertRaises(GateError): self.g.start_work("workspace/host-entry-gateway/gateway.py")
    def test_unlisted_path_is_rejected(self):
        self.admit()
        with self.assertRaises(GateError): self.g.start_work("workspace/other/file.py")
    def test_authorized_work_and_receipt_chain(self):
        self.admit(); self.g.start_work("workspace/host-entry-gateway/gateway.py")
        self.g.record_evidence("a"*40,[{"command":"python -m unittest","exit_code":0}],True)
        receipt=self.g.close("DONE_WITH_EVIDENCE")
        self.assertEqual(receipt["root_id"],"POINT-0/GOLDEN")
        self.assertTrue(receipt["event_chain_valid"])
        self.assertFalse(receipt["event_chain_is_signed"])
        self.assertEqual(receipt["evidence"]["commit_sha"],"a"*40)
    def test_done_without_evidence_is_rejected(self):
        self.admit(); self.g.start_work("workspace/host-entry-gateway/gateway.py")
        with self.assertRaises(GateError): self.g.close("DONE_WITH_EVIDENCE")
    def test_exit_requires_closed_mission_and_independent_revoker(self):
        self.admit()
        with self.assertRaises(GateError): self.g.revoke_host("palang-supervisor")
        self.g.start_work("workspace/host-entry-gateway/gateway.py")
        self.g.record_evidence("b"*40,[{"command":"python -m unittest","exit_code":0}],True)
        self.g.close("DONE_WITH_EVIDENCE")
        with self.assertRaises(GateError): self.g.revoke_host("palang-yar-current-session")
        self.g.revoke_host("owner-controlled-revoker")
        self.assertTrue(self.g.host_revoked)

    def test_recovery_requires_revocation_and_exact_root_snapshot_sha(self):
        self.admit()
        self.g.start_work("workspace/host-entry-gateway/gateway.py")
        self.g.record_evidence("c"*40,[{"command":"python -m unittest","exit_code":0}],True)
        self.g.close("DONE_WITH_EVIDENCE")
        with self.assertRaises(GateError): self.g.recover("POINT-0/GOLDEN",SNAPSHOT,"c"*40,"palang-yar-return")
        self.g.revoke_host("owner-controlled-revoker")
        with self.assertRaises(GateError): self.g.recover("OTHER-ROOT",SNAPSHOT,"c"*40,"palang-yar-return")
        with self.assertRaises(GateError): self.g.recover("POINT-0/GOLDEN",SNAPSHOT,"d"*40,"palang-yar-return")
        receipt=self.g.recover("POINT-0/GOLDEN",SNAPSHOT,"c"*40,"palang-yar-return")
        self.assertTrue(receipt["host_revoked"])
        self.assertEqual(receipt["recovery_operator_id"],"palang-yar-return")
        self.assertTrue(receipt["event_chain_valid"])

    def test_recovery_operator_must_differ_from_exited_host(self):
        self.admit()
        self.g.start_work("workspace/host-entry-gateway/gateway.py")
        self.g.record_evidence("e"*40,[{"command":"python -m unittest","exit_code":0}],True)
        self.g.close("DONE_WITH_EVIDENCE")
        self.g.revoke_host("owner-controlled-revoker")
        with self.assertRaises(GateError):
            self.g.recover("POINT-0/GOLDEN",SNAPSHOT,"e"*40,"palang-yar-current-session")

    def test_copy1_namespace_is_not_a_writable_workspace(self):
        with self.assertRaises(GateError):
            HostEntryGateway.validate_path("copy1/reference.txt")

    def test_copy2_namespace_is_not_a_writable_workspace(self):
        with self.assertRaises(GateError):
            HostEntryGateway.validate_path("copy2/proposal.txt")

    def test_core_namespace_is_not_a_writable_workspace(self):
        with self.assertRaises(GateError):
            HostEntryGateway.validate_path("core/MASTER.md")

    def test_rahm_namespace_is_not_a_writable_workspace(self):
        with self.assertRaises(GateError):
            HostEntryGateway.validate_path("rahm/ledger.json")

    def test_recovery_cannot_invent_sha_without_evidence(self):
        self.admit()
        self.g.close("REQUIRES_EXTERNAL_ACTION", blocker="No evidenced commit exists.")
        self.g.revoke_host("owner-controlled-revoker")
        with self.assertRaises(GateError):
            self.g.recover("POINT-0/GOLDEN", SNAPSHOT, "f" * 40, "palang-yar-return")
        receipt = self.g.recover("POINT-0/GOLDEN", SNAPSHOT, None, "palang-yar-return")
        self.assertEqual(receipt["status"], "REQUIRES_EXTERNAL_ACTION")
        self.assertTrue(receipt["event_chain_valid"])

    def test_empty_event_chain_is_not_valid_recovery_evidence(self):
        self.assertFalse(HostEntryGateway.verify_event_chain([]))

    def test_malformed_event_chain_fails_closed(self):
        self.assertFalse(HostEntryGateway.verify_event_chain([{"sequence": 1}]))

    def test_event_tampering_is_detected(self):
        self.admit(); events=[dict(e) for e in self.g.events]
        events[0]["payload"]={"host_id":"tampered"}
        self.assertFalse(HostEntryGateway.verify_event_chain(events))

if __name__ == "__main__": unittest.main(verbosity=2)
