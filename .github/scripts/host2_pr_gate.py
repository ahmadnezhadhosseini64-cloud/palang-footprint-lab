"""Read-only changed-file secret scan for public LAB pull requests; never executes PR code."""
import json, os, re, subprocess, sys
SECRET_PATTERNS=(
 re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"),
 re.compile(rb"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b"),
 re.compile(rb"\bAKIA[0-9A-Z]{16}\b"), re.compile(rb"\bxox[baprs]-[A-Za-z0-9-]{10,}\b"),
 re.compile(rb"\bsk-(?:proj-)?[A-Za-z0-9_-]{20,}\b"),
 re.compile(rb"(?i)\bBearer\s+[A-Za-z0-9._~+/-]{24,}"))
REPO=re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+"); SHA=re.compile(r"[0-9a-f]{40}")
class Host2GateError(ValueError): pass
def validate_workflow_privilege_boundary(path, raw):
 if not path.startswith(".github/workflows/") or not path.lower().endswith((".yml",".yaml")):
  return
 try: text=raw.decode("utf-8")
 except UnicodeDecodeError as exc: raise Host2GateError("WORKFLOW_NOT_UTF8:"+path) from exc
 if re.search(r"\bpull_request_target\s*:",text): raise Host2GateError("PRIVILEGED_PULL_REQUEST_TARGET_FORBIDDEN:"+path)
 if re.search(r"\bworkflow_run\s*:",text): raise Host2GateError("PRIVILEGED_WORKFLOW_RUN_FORBIDDEN:"+path)
 if re.search(r"\brepository_dispatch\s*:",text): raise Host2GateError("PRIVILEGED_REPOSITORY_DISPATCH_FORBIDDEN:"+path)
 if not re.search(r"(?m)^permissions\s*:",text): raise Host2GateError("EXPLICIT_TOP_LEVEL_PERMISSIONS_REQUIRED:"+path)
 if re.search(r"(?im)\bpermissions\s*:\s*write-all\b",text): raise Host2GateError("WRITE_ALL_PERMISSIONS_FORBIDDEN:"+path)
 write_scopes=re.findall(r"(?im)^\s*([a-z][a-z-]*)\s*:\s*write\s*$",text)
 if write_scopes:
  if path != ".github/workflows/palang-public-anchor-attestation.yml" or write_scopes != ["id-token"]:
   raise Host2GateError("WORKFLOW_WRITE_PERMISSION_FORBIDDEN:"+path)
  top=re.search(r"(?m)^permissions:\n((?:^  .*(?:\n|$))*)",text)
  if not top:
   raise Host2GateError("TIMESTAMP_WORKFLOW_TOP_LEVEL_PERMISSION_INVALID:"+path)
  top_pairs=re.findall(r"(?m)^  ([a-z][a-z-]*):\s*([a-z]+)\s*$",top.group(1))
  if sorted(top_pairs) != [("contents","read")]:
   raise Host2GateError("TIMESTAMP_WORKFLOW_TOP_LEVEL_PERMISSION_INVALID:"+path)
  jobs_match=re.search(r"(?m)^jobs:\n(.*)\Z",text,re.S)
  if not jobs_match:
   raise Host2GateError("TIMESTAMP_WORKFLOW_JOBS_MISSING:"+path)
  jobs_text=jobs_match.group(1)
  starts=list(re.finditer(r"(?m)^  ([A-Za-z0-9_-]+):\s*$",jobs_text))
  token_jobs=[]
  for index,match in enumerate(starts):
   job_end=starts[index+1].start() if index+1<len(starts) else len(jobs_text)
   job_block=jobs_text[match.start():job_end]
   permission_blocks=re.findall(r"(?m)^    permissions:\n((?:^      .*(?:\n|$))*)",job_block)
   pairs=[]
   for block in permission_blocks:
    pairs.extend(re.findall(r"(?m)^      ([a-z][a-z-]*):\s*([a-z]+)\s*$",block))
   if ("id-token","write") in pairs:
    token_jobs.append((match.group(1),job_block,permission_blocks,pairs))
  if len(token_jobs)!=1:
   raise Host2GateError("TIMESTAMP_WORKFLOW_TOKEN_JOB_NOT_UNIQUE:"+path)
  job_name,token_job,permission_blocks,pairs=token_jobs[0]
  if job_name != "sign-and-timestamp-public-anchor":
   raise Host2GateError("TIMESTAMP_WORKFLOW_TOKEN_JOB_NAME_INVALID:"+path)
  if len(permission_blocks)!=1 or sorted(pairs) != [("contents","read"),("id-token","write")]:
   raise Host2GateError("TIMESTAMP_WORKFLOW_JOB_PERMISSION_INVALID:"+path)
  guard=r"(?m)^    if: github\.event_name != 'pull_request' && github\.actor == 'ahmadnezhadhosseini64-cloud' && github\.ref == 'refs/heads/main'$"
  if not re.search(guard,token_job):
   raise Host2GateError("TIMESTAMP_WORKFLOW_TOKEN_JOB_GUARD_MISSING:"+path)
  if ("cosign sign-blob" not in token_job or "cosign verify-blob" not in token_job
      or token_job.count("--bundle") < 2 or "--certificate-identity" not in token_job
      or "--certificate-oidc-issuer" not in token_job):
   raise Host2GateError("TIMESTAMP_WORKFLOW_VERIFICATION_REQUIREMENT_MISSING:"+path)
  if "--timestamp-threshold" in token_job:
   raise Host2GateError("TIMESTAMP_WORKFLOW_UNSUPPORTED_TIMESTAMP_OPTION:"+path)
 if re.search(r"(?im)\bpersist-credentials\s*:\s*true\b",text): raise Host2GateError("PERSIST_CREDENTIALS_TRUE_FORBIDDEN:"+path)
 if re.search(r"\$\{\{\s*secrets\.",text): raise Host2GateError("PUBLIC_WORKFLOW_SECRET_REFERENCE_FORBIDDEN:"+path)
 for action_ref in re.findall(r"\buses:\s*([^\s,#}]+)",text):
  if not action_ref.startswith("./") and not re.search(r"@[0-9a-f]{40}$",action_ref): raise Host2GateError("ACTION_NOT_SHA_PINNED:"+path)

def validate_host2_submission(event,changed_paths,content_lookup):
 if not isinstance(event,dict): raise Host2GateError("GITHUB_EVENT_INVALID")
 pr,repository=event.get("pull_request"),event.get("repository")
 if not isinstance(pr,dict) or not isinstance(repository,dict): raise Host2GateError("PULL_REQUEST_CONTEXT_MISSING")
 base_repo,head,base=repository.get("full_name"),pr.get("head"),pr.get("base")
 if not isinstance(base_repo,str) or not REPO.fullmatch(base_repo): raise Host2GateError("BASE_REPOSITORY_INVALID")
 if not isinstance(head,dict) or not isinstance(base,dict): raise Host2GateError("PULL_REQUEST_REFS_MISSING")
 hro=head.get("repo"); head_repo=hro.get("full_name") if isinstance(hro,dict) else None
 if not isinstance(head_repo,str) or not REPO.fullmatch(head_repo): raise Host2GateError("HEAD_REPOSITORY_INVALID")
 if base.get("ref")!="main": raise Host2GateError("PULL_REQUEST_MUST_TARGET_MAIN")
 bro=base.get("repo")
 if isinstance(bro,dict) and bro.get("full_name")!=base_repo: raise Host2GateError("BASE_REPOSITORY_MISMATCH")
 branch,head_sha,base_sha=head.get("ref"),head.get("sha"),base.get("sha")
 if not isinstance(branch,str) or not branch.strip(): raise Host2GateError("HEAD_BRANCH_MISSING")
 if not isinstance(head_sha,str) or not SHA.fullmatch(head_sha): raise Host2GateError("HEAD_SHA_INVALID")
 if not isinstance(base_sha,str) or not SHA.fullmatch(base_sha): raise Host2GateError("BASE_SHA_INVALID")
 if not isinstance(changed_paths,list) or not changed_paths: raise Host2GateError("NO_CHANGED_PATHS")
 scanned=[]; deleted=[]
 for path in sorted(set(changed_paths)):
  if not isinstance(path,str) or not path: raise Host2GateError("CHANGED_PATH_INVALID")
  raw=content_lookup(path)
  if raw is None: deleted.append(path); continue
  if not isinstance(raw,bytes): raise Host2GateError("FILE_CONTENT_NOT_BYTES:"+path)
  if any(p.search(raw) for p in SECRET_PATTERNS): raise Host2GateError("SECRET_PATTERN_DETECTED:"+path)
  validate_workflow_privilege_boundary(path,raw)
  scanned.append(path)
 user=pr.get("user") if isinstance(pr.get("user"),dict) else {}
 return {"status":"HOST2_PR_CONTEXT_AND_SECRET_SCAN_PASS","base_repository":base_repo,
  "head_repository":head_repo,"contributor_login":user.get("login"),"head_branch":branch,
  "head_sha":head_sha,"base_sha":base_sha,"changed_path_count":len(set(changed_paths)),
  "scanned_path_count":len(scanned),"deleted_paths":deleted,"secret_scan":"PASS",
  "private_repository_access":False,"scope":"PUBLIC_LAB_REPOSITORY_ONLY",
  "task_allowlist_required":False,"path_allowlist_required":False,"fork_required":False,
  "branch_prefix_required":False,"workflow_privilege_scan":"PASS",
  "merge_authority":"GITHUB_COLLABORATOR_PERMISSION_AND_REPOSITORY_RULES"}
def _git(*args): return subprocess.check_output(["git",*args],stderr=subprocess.STDOUT)
def main():
 try:
  with open(os.environ["GITHUB_EVENT_PATH"],encoding="utf-8") as f: event=json.load(f)
  pr=event["pull_request"]; hr=pr["head"]["repo"]["full_name"]; hs=pr["head"]["sha"]; bs=pr["base"]["sha"]
  _git("fetch","--no-tags","--depth=1","origin",bs)
  _git("fetch","--no-tags","--depth=1","https://github.com/"+hr+".git",hs)
  _git("cat-file","-e",bs+"^{commit}"); _git("cat-file","-e",hs+"^{commit}")
  raw=_git("diff","--name-only","-z",bs,hs); paths=[os.fsdecode(p) for p in raw.split(b"\0") if p]
  def content(path):
   spec=hs+":"+path
   try: _git("cat-file","-e",spec)
   except subprocess.CalledProcessError: return None
   return _git("show",spec)
  print(json.dumps(validate_host2_submission(event,paths,content),sort_keys=True,separators=(",",":"),ensure_ascii=False))
  return 0
 except Exception as exc:
  print("HOST2_GATE_FAILED:"+str(exc).splitlines()[0],file=sys.stderr); return 1
if __name__=="__main__": raise SystemExit(main())
