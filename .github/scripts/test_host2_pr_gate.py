import unittest
from host2_pr_gate import Host2GateError,validate_host2_submission,validate_workflow_privilege_boundary
BASE="ahmadnezhadhosseini64-cloud/palang-footprint-lab"; HEAD="b"*40; BASE_SHA="c"*40
def event(head_repo=BASE,branch="feature/anything",base_ref="main"):
 return {"repository":{"full_name":BASE},"pull_request":{"user":{"login":"host2-example"},
 "head":{"repo":{"full_name":head_repo},"ref":branch,"sha":HEAD},
 "base":{"repo":{"full_name":BASE},"ref":base_ref,"sha":BASE_SHA}}}
class Host2GateTests(unittest.TestCase):
 def test_same_repo_collaborator_pr(self):
  r=validate_host2_submission(event(),["src/new.py"],lambda p:b"safe")
  self.assertEqual(r["status"],"HOST2_PR_CONTEXT_AND_SECRET_SCAN_PASS")
  self.assertFalse(r["fork_required"]); self.assertFalse(r["task_allowlist_required"]); self.assertFalse(r["path_allowlist_required"])
 def test_fork_pr_still_works(self):
  r=validate_host2_submission(event("independent-host/palang-footprint-lab"),["README.md"],lambda p:b"safe")
  self.assertEqual(r["head_repository"],"independent-host/palang-footprint-lab")
 def test_any_branch_name(self):
  r=validate_host2_submission(event(branch="experiment/host2/new-architecture"),["project/a.py"],lambda p:b"safe")
  self.assertEqual(r["head_branch"],"experiment/host2/new-architecture")
 def test_any_repository_path(self):
  paths=[".github/workflows/a.yml","src/core.py","docs/new.md"]
  safe_workflow=b"name: safe\non:\n  pull_request:\npermissions:\n  contents: read\n"
  self.assertEqual(validate_host2_submission(event(),paths,lambda p:safe_workflow if p.endswith(".yml") else b"safe")["scanned_path_count"],3)
 def test_no_task_or_manifest(self):
  self.assertEqual(validate_host2_submission(event(),["project/README.md"],lambda p:b"no manifest")["status"],"HOST2_PR_CONTEXT_AND_SECRET_SCAN_PASS")
 def test_deleted_path_is_nonblocking(self):
  self.assertEqual(validate_host2_submission(event(),["old/file.txt"],lambda p:None)["deleted_paths"],["old/file.txt"])
 def test_secret_is_rejected(self):
  with self.assertRaisesRegex(Host2GateError,"SECRET_PATTERN_DETECTED"):
   validate_host2_submission(event(),["config.py"],lambda p:b"ghp_"+b"A"*40)
 def test_main_is_required(self):
  with self.assertRaisesRegex(Host2GateError,"MUST_TARGET_MAIN"):
   validate_host2_submission(event(base_ref="dev"),["README.md"],lambda p:b"safe")
 def test_bad_head_sha_is_rejected(self):
  e=event(); e["pull_request"]["head"]["sha"]="bad"
  with self.assertRaisesRegex(Host2GateError,"HEAD_SHA_INVALID"): validate_host2_submission(e,["README.md"],lambda p:b"safe")
 def test_empty_diff_is_rejected(self):
  with self.assertRaisesRegex(Host2GateError,"NO_CHANGED_PATHS"): validate_host2_submission(event(),[],lambda p:b"safe")
 def test_read_only_workflow_passes(self):
  validate_workflow_privilege_boundary(".github/workflows/safe.yml",b"name: safe\non:\n  pull_request:\npermissions:\n  contents: read\n  pull-requests: read\n")
 def test_pull_request_target_is_forbidden(self):
  with self.assertRaisesRegex(Host2GateError,"PULL_REQUEST_TARGET_FORBIDDEN"):
   validate_workflow_privilege_boundary(".github/workflows/unsafe.yml",b"on:\n  pull_request_target:\n")
 def test_workflow_run_is_forbidden(self):
  with self.assertRaisesRegex(Host2GateError,"WORKFLOW_RUN_FORBIDDEN"):
   validate_workflow_privilege_boundary(".github/workflows/unsafe.yml",b"on:\n  workflow_run:\n")
 def test_repository_dispatch_is_forbidden(self):
  with self.assertRaisesRegex(Host2GateError,"REPOSITORY_DISPATCH_FORBIDDEN"):
   validate_workflow_privilege_boundary(".github/workflows/unsafe.yml",b"on:\n  repository_dispatch:\n")
 def test_write_scopes_are_forbidden(self):
  for scope in (b"contents: write",b"issues: write",b"pull-requests: write",b"id-token: write",b"actions: write",b"attestations: write",b"security-events: write",b"workflows: write"):
   with self.subTest(scope=scope), self.assertRaisesRegex(Host2GateError,"WRITE_PERMISSION_FORBIDDEN"):
    validate_workflow_privilege_boundary(".github/workflows/unsafe.yml",b"permissions:\n  "+scope+b"\n")
 def test_narrow_public_timestamp_oidc_permission_is_allowed(self):
  workflow=b"""name: Palang public anchor cryptographic timestamp
permissions:
  contents: read
jobs:
  sign-and-timestamp-public-anchor:
    if: github.event_name != 'pull_request' && github.actor == 'ahmadnezhadhosseini64-cloud' && github.ref == 'refs/heads/main'
    permissions:
      contents: read
      id-token: write
    steps:
      - run: cosign sign-blob --yes --bundle bundle.json anchor.md
      - run: cosign verify-blob --bundle bundle.json --certificate-identity=name@example.com --certificate-oidc-issuer=https://token.actions.githubusercontent.com anchor.md
"""
  validate_workflow_privilege_boundary(".github/workflows/palang-public-anchor-attestation.yml",workflow)
 def test_unsupported_cosign_timestamp_threshold_is_rejected(self):
  workflow=b"""name: Palang public anchor cryptographic timestamp
permissions:
  contents: read
jobs:
  sign-and-timestamp-public-anchor:
    if: github.event_name != 'pull_request' && github.actor == 'ahmadnezhadhosseini64-cloud' && github.ref == 'refs/heads/main'
    permissions:
      contents: read
      id-token: write
    steps:
      - run: cosign sign-blob --yes --bundle bundle.json anchor.md
      - run: cosign verify-blob --bundle bundle.json --certificate-identity=name@example.com --certificate-oidc-issuer=https://token.actions.githubusercontent.com --timestamp-threshold=1 anchor.md
"""
  with self.assertRaisesRegex(Host2GateError,"TIMESTAMP_WORKFLOW_UNSUPPORTED_TIMESTAMP_OPTION"):
   validate_workflow_privilege_boundary(".github/workflows/palang-public-anchor-attestation.yml",workflow)

 def test_timestamp_verification_requires_certificate_identity(self):
  workflow=b"""name: Palang public anchor cryptographic timestamp
permissions:
  contents: read
jobs:
  sign-and-timestamp-public-anchor:
    if: github.event_name != 'pull_request' && github.actor == 'ahmadnezhadhosseini64-cloud' && github.ref == 'refs/heads/main'
    permissions:
      contents: read
      id-token: write
    steps:
      - run: cosign sign-blob --yes --bundle bundle.json anchor.md
      - run: cosign verify-blob --bundle bundle.json --certificate-oidc-issuer=https://token.actions.githubusercontent.com anchor.md
"""
  with self.assertRaisesRegex(Host2GateError,"TIMESTAMP_WORKFLOW_VERIFICATION_REQUIREMENT_MISSING"):
   validate_workflow_privilege_boundary(".github/workflows/palang-public-anchor-attestation.yml",workflow)

 def test_timestamp_verification_requires_oidc_issuer(self):
  workflow=b"""name: Palang public anchor cryptographic timestamp
permissions:
  contents: read
jobs:
  sign-and-timestamp-public-anchor:
    if: github.event_name != 'pull_request' && github.actor == 'ahmadnezhadhosseini64-cloud' && github.ref == 'refs/heads/main'
    permissions:
      contents: read
      id-token: write
    steps:
      - run: cosign sign-blob --yes --bundle bundle.json anchor.md
      - run: cosign verify-blob --bundle bundle.json --certificate-identity=name@example.com anchor.md
"""
  with self.assertRaisesRegex(Host2GateError,"TIMESTAMP_WORKFLOW_VERIFICATION_REQUIREMENT_MISSING"):
   validate_workflow_privilege_boundary(".github/workflows/palang-public-anchor-attestation.yml",workflow)

 def test_timestamp_oidc_permission_wrong_path_is_rejected(self):
  workflow=b"""permissions:
  contents: read
jobs:
  sign:
    if: github.event_name != 'pull_request' && github.actor == 'ahmadnezhadhosseini64-cloud' && github.ref == 'refs/heads/main'
    permissions:
      contents: read
      id-token: write
    steps:
      - run: cosign sign-blob
      - run: cosign verify-blob --timestamp-threshold=1
"""
  with self.assertRaisesRegex(Host2GateError,"WORKFLOW_WRITE_PERMISSION_FORBIDDEN"):
   validate_workflow_privilege_boundary(".github/workflows/other.yml",workflow)
 def test_timestamp_oidc_without_owner_guard_is_rejected(self):
  workflow=b"""permissions:
  contents: read
jobs:
  sign-and-timestamp-public-anchor:
    if: github.event_name != 'pull_request'
    permissions:
      contents: read
      id-token: write
    steps:
      - run: cosign sign-blob
      - run: cosign verify-blob --timestamp-threshold=1
"""
  with self.assertRaisesRegex(Host2GateError,"TIMESTAMP_WORKFLOW_TOKEN_JOB_GUARD_MISSING"):
   validate_workflow_privilege_boundary(".github/workflows/palang-public-anchor-attestation.yml",workflow)
 def test_timestamp_oidc_guard_in_a_different_job_is_rejected(self):
  workflow=b"""name: Palang public anchor cryptographic timestamp
permissions:
  contents: read
jobs:
  sign-and-timestamp-public-anchor:
    permissions:
      contents: read
      id-token: write
    steps:
      - run: cosign sign-blob --yes --bundle bundle.json anchor.md
      - run: cosign verify-blob --bundle bundle.json --timestamp-threshold=1 anchor.md
  unrelated-owner-guard:
    if: github.event_name != 'pull_request' && github.actor == 'ahmadnezhadhosseini64-cloud' && github.ref == 'refs/heads/main'
    permissions:
      contents: read
    steps:
      - run: echo guarded
"""
  with self.assertRaisesRegex(Host2GateError,"TIMESTAMP_WORKFLOW_TOKEN_JOB_GUARD_MISSING"):
   validate_workflow_privilege_boundary(".github/workflows/palang-public-anchor-attestation.yml",workflow)
 def test_timestamp_oidc_token_permission_job_name_is_fixed(self):
  workflow=b"""name: Palang public anchor cryptographic timestamp
permissions:
  contents: read
jobs:
  other-signer:
    if: github.event_name != 'pull_request' && github.actor == 'ahmadnezhadhosseini64-cloud' && github.ref == 'refs/heads/main'
    permissions:
      contents: read
      id-token: write
    steps:
      - run: cosign sign-blob
      - run: cosign verify-blob --timestamp-threshold=1
"""
  with self.assertRaisesRegex(Host2GateError,"TIMESTAMP_WORKFLOW_TOKEN_JOB_NAME_INVALID"):
   validate_workflow_privilege_boundary(".github/workflows/palang-public-anchor-attestation.yml",workflow)
 def test_timestamp_oidc_job_cannot_have_extra_permissions(self):
  workflow=b"""name: Palang public anchor cryptographic timestamp
permissions:
  contents: read
jobs:
  sign-and-timestamp-public-anchor:
    if: github.event_name != 'pull_request' && github.actor == 'ahmadnezhadhosseini64-cloud' && github.ref == 'refs/heads/main'
    permissions:
      contents: read
      id-token: write
      actions: read
    steps:
      - run: cosign sign-blob
      - run: cosign verify-blob --timestamp-threshold=1
"""
  with self.assertRaisesRegex(Host2GateError,"TIMESTAMP_WORKFLOW_JOB_PERMISSION_INVALID"):
   validate_workflow_privilege_boundary(".github/workflows/palang-public-anchor-attestation.yml",workflow)
 def test_write_all_is_forbidden(self):
  with self.assertRaisesRegex(Host2GateError,"WRITE_ALL_PERMISSIONS_FORBIDDEN"):
   validate_workflow_privilege_boundary(".github/workflows/unsafe.yml",b"permissions: write-all\n")
 def test_persist_credentials_true_is_forbidden(self):
  with self.assertRaisesRegex(Host2GateError,"PERSIST_CREDENTIALS_TRUE_FORBIDDEN"):
   validate_workflow_privilege_boundary(".github/workflows/unsafe.yml",b"permissions:\n  contents: read\nsteps:\n  - uses: actions/checkout@v4\n    with:\n      persist-credentials: true\n")
 def test_repository_secret_reference_is_forbidden(self):
  with self.assertRaisesRegex(Host2GateError,"SECRET_REFERENCE_FORBIDDEN"):
   validate_workflow_privilege_boundary(".github/workflows/unsafe.yml",b"permissions:\n  contents: read\nenv:\n  TOKEN: "+bytes([36])+b"{{ secrets.MY_TOKEN }}\n")
 def test_explicit_permissions_are_required(self):
  with self.assertRaisesRegex(Host2GateError,"EXPLICIT_TOP_LEVEL_PERMISSIONS_REQUIRED"):
   validate_workflow_privilege_boundary(".github/workflows/unsafe.yml",b"on:\n  push:\n")
 def test_pinned_action_is_allowed(self):
  validate_workflow_privilege_boundary(".github/workflows/safe.yml",b"permissions:\n  contents: read\njobs:\n  test:\n    steps:\n      - uses: actions/checkout@"+b"a"*40+b"\n")
 def test_unpinned_action_is_forbidden(self):
  with self.assertRaisesRegex(Host2GateError,"ACTION_NOT_SHA_PINNED"):
   validate_workflow_privilege_boundary(".github/workflows/unsafe.yml",b"permissions:\n  contents: read\njobs:\n  test:\n    steps:\n      - uses: actions/checkout@v4\n")
if __name__=="__main__": unittest.main()
