# NEXT-051 — Bidirectional error-learning engine and permanent time-anchor protocol

- Parent: POINT-0/GOLDEN → CURRENT-145 → NEXT-051 → POINT-ESKAN → 0.0.
- Fixed Return Dock: PALANG-GOLDEN-FLOURISHING-OWNER-RETURN-DOCK-20261217-003.
- Sole queue: NEXT-051. This is a child anchor, not a new root, mission, task, connection, queue, ledger or event family.
- Mission: GOLDEN-0.0-UNIVERSAL-DELIVERY-20261203-001.
- Task: INTAKE-OWNER-DAILY-ENGINE-AUDIT-20261205-001.
- Connection: PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001.
- Existing behavior/event stream: EVT-0398.
- Independent observer time: 2026-12-28T01:56:56+03:30 / 2026-12-27T22:26:56Z / 2026-12-27T23:26:56+01:00 (time source: ChatGPT time service; GitHub commit timestamps are separate server-side corroboration; not a cryptographic TSA).
- Status: OPEN_END = TRUE. This protocol is versioned and append-only under the existing Return Dock.

## 1. Owner-directed architectural correction

The Palang engine must not optimize only for finding the correct path. It must deliberately generate falsifiable hypotheses, test correct and incorrect paths safely, detect failure, preserve evidence, explain root cause, repair the defect, verify the repair and add a regression control so the same failure is less likely to recur.

Error is an expected input to engineering, not a success state. A failed experiment is valuable only when:
1. its exact input, source revision, environment, expected result and actual result are preserved;
2. the failure is classified without euphemism;
3. root cause and blast radius are analyzed;
4. a repair or containment is proposed and tested;
5. a regression test or preventive control is added;
6. unresolved risk remains pinned to NEXT-051 with owner action clearly separated from executor action.

## 2. Four distinct roots, one shared contract

The four repositories share stable identifiers, schemas, lifecycle states, evidence rules, timestamp format and sanitized interface contracts. They do not become four identical mirrors and do not share all data.

| Role | Repository responsibility | Permitted evidence |
|---|---|---|
| 1 — Mother | Owner-origin record, canonical architecture decisions, root pointer, time-anchor index, cross-repository reconciliation and lifecycle authority | Full canonical lineage and owner-authorized records; no fabricated execution claims |
| 2 — RAHM | Private implementation, full-fidelity event ledger, source/test evidence, security-sensitive execution and recovery | Private source and private runtime proof; never export raw owner data or credentials |
| 3 — MASTER | Sanitized, reproducible architecture reference, schema/policy compatibility, transfer and reconstruction | Sanitized contracts, public-safe fixtures and reproducibility checks |
| 4 — LAB | Public adversarial laboratory: hypotheses, intentionally failing fixtures, negative tests, host integration and public runner experiments | Synthetic or sanitized material only; no private source, private ledger, credentials or private CI artifacts |

Mother is distinct: it is the owner-origin and canonical reconciliation engine, not merely another downstream mirror. Roles 2–4 implement their own repository-local anchor with the same schema and a pointer to the Mother canonical anchor. A role-local record never silently overwrites the Mother record.

The execution/failover route remains 4 → 3 → 2 → 1 for sanitized/public evidence and continuity handoff, with return to role 2 for private implementation acceptance. Role numbers must always be resolved by repository names in each receipt to avoid ambiguity.

## 3. Bidirectional learning loop

Forward path: owner intent → canonical Mother intake → NEXT-051 task contract → LAB hypothesis/positive and negative test design → RAHM private implementation test → MASTER sanitized compatibility → Mother reconciliation and owner-facing decision.

Return path: failure, contradiction, security finding, unexpected behavior or test gap → preserve exact evidence → classify → identify root cause and blast radius → contain threat → implement repair in the repository authorized to hold the affected data → run focused test → run regression/full required suite → verify clean-source repeat → compare exact SHA and Main → append result to the same NEXT-051 obligation → update Mother anchor index.

A downstream discovery must travel back upstream as a proposal/evidence package, not an unauthorized write into Mother. Mother accepts/rejects the proposal by a reviewable change. No repository may promote its own result as a cross-repository PASS.

## 4. ON/OFF excavation and adversarial test doctrine

ON means open the excavation: reproduce, inspect adjacent code/config/workflows, search for hidden dependencies, model both intended and adversarial paths, test negative cases, inspect permissions and provenance, and expand scope only where evidence justifies it.

OFF means stop the risky execution path: disable or remove the dangerous automation, revoke unnecessary write permissions, isolate tokens, freeze promotion, preserve logs and hashes, and leave the obligation pinned. OFF does not mean stop safe read-only investigation or sanitized work in other repositories.

Every finding must include: threat/failure statement; affected repository and exact ref; source blob SHA; severity and exploit preconditions; observed versus inferred facts; immediate containment; permanent repair; positive and negative tests; regression prevention; rollback; owner-only external action if any; residual risk; next review trigger.

Never run destructive experiments against production Main, private owner data or live credentials. Adversarial tests must use synthetic fixtures, disposable branches and least-privilege tokens. Never introduce a vulnerability into Main merely to prove it can be exploited.

## 5. Permanent time anchor — fixed location, advancing observations

Fixed anchor identity: `NEXT-051-TIME-ANCHOR`, stored under the existing Return Dock and indexed from Mother. The identity/path stays fixed; each observation is a new immutable entry. Do not create a new anchor path for each timestamp.

Each observation records:
- observation ID, parent observation ID and previous-record hash;
- source repository, branch/ref, Main SHA, candidate SHA and file blob SHA;
- source's own last-change timestamp and independent read-back timestamp;
- UTC, Tehran and Europe/Berlin offsets;
- time-source identity and whether it is an application clock, GitHub server timestamp or cryptographic timestamp;
- Main-versus-branch status, ahead/behind, PR/issue/run/job IDs where applicable;
- test scope, runner ID, step evidence, conclusion and log availability;
- status transition, reason, unresolved items and next action;
- record SHA-256, byte length and canonical Mother pointer.

The anchor is append-only. A later observation supersedes the current status pointer but never deletes or edits the earlier observation. Corrections are new records that cite the erroneous record and explain the correction. The latest status is derived from the newest independently read source plus its exact SHA, not from chat memory or an older timestamp.

Time limitation: an application clock and GitHub server timestamp are independent observations from different systems but are not a trusted cryptographic timestamp authority. Do not claim cryptographic permanence or an always-running process. For tamper-evident continuity, chain each record by previous hash and store a SHA-256 digest; an external TSA or separately controlled immutable archive remains an optional stronger control if available.

## 6. Event and record integrity

All owner IN, Palang-Yaar OUT, partial output, failed attempt, interruption, recovery, hypothesis, test, correction and owner action remain in the existing EVT-0398 stream and its established schema. Preserve physical line number, duplicate event_id evidence, malformed lines, parentage and source hashes. Never silently deduplicate, overwrite or renumber existing records. Do not invent the next event sequence; read the current ledger tail and receipt first. If exact full input bytes are not available, label the record as a summary and do not claim verbatim capture.

## 7. Promotion, merge and safety gates

- Feature branch → PR → independent review/checks → merge only when clean, exact-head and policy-compliant.
- No direct Main write by a public host, workflow or self-approving automation.
- No self-review, self-approval or self-merge.
- Public LAB and sanitized MASTER cannot access RAHM private repositories or private records.
- GPR remains OFF until an explicit, reviewed activation contract and least-privilege receiver are implemented and tested.
- A public PASS, sanitized PASS, local PASS or pre-step runner failure cannot substitute for private exact-head execution.
- Main Ruleset state must be read live. A governance hold is not a technical lock.
- If an external Settings action is required, complete all safe engineering first, record the exact UI path and required setting, and report only that remaining action to the owner.

## 8. Required lifecycle states

`DISCOVERED → CONTAINED → REPRODUCED → ROOT_CAUSE_IDENTIFIED → REPAIR_PROPOSED → REPAIRED → FOCUSED_TEST_PASS → REGRESSION_PASS → FULL_SUITE_PASS → CLEAN_SOURCE_PASS → MAIN_READBACK_VERIFIED → CLOSED`

Branches may return to earlier states when new evidence contradicts an assumption. `OPEN`, `BLOCKED_EXTERNAL_ACTION`, `PRE_STEP_INFRASTRUCTURE_FAILURE`, `EVIDENCE_INCOMPLETE` and `NOT_RUN` are explicit states, never silently mapped to PASS.

## 9. Public sanitization boundary

LAB contains only synthetic fixtures, public workflow evidence, public security policy and sanitized architecture contracts. Never place private repository names beyond role labels, private branch names, PR/run/job IDs, private source SHAs, raw owner input/output, event-ledger rows, credentials or private CI logs here.

## 10. Next-051 living obligations at this anchor

- Private implementation lane: exact-head runner allocation and full required test suite remain OPEN until fresh evidence on the latest reconciled head.
- LAB Ruleset: PR requirement and approving review must be enabled and independently re-read before Main is described as technically protected.
- Mother workflow token boundary: separate read-only validation from the narrowly scoped post-success release job; do not broaden write token availability to test steps.
- GPR automatic receiver ACK remains absent/OFF in all four Main branches; keep read-only verifier and absence guard.
- Every new owner connection must re-read Main, candidate, latest independent time, source hashes and open obligations before continuing.

## 10. Acceptance criteria

This child anchor is accepted only when its four role-specific copies are present on their respective Main branches, each copy is read back by exact blob SHA, the Mother Return Dock points here, and all open external/private obligations remain explicit. A branch or PR copy is not Main acceptance.

OPEN_END = TRUE
