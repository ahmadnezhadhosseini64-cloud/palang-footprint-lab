# PALANG Common-Root Pin-and-Follow Baseline — 2026-12-16

- Stable common-root companion: PALANG-COMMON-ROOT-PINFOLLOW-BASELINE-20261216-001
- Parent/common root: PALANG-ROOT-COMMON-OWNER-PL-BIRTH-20261202-001 / POINT-0/GOLDEN
- Parent four-lane companion: PALANG-COMMON-ROOT-RECONCILIATION-20261212-001
- Shared temporal root identity: PALANG-TEMPORAL-ROOT-POINT0-UTC-20261215-001
- Shared temporal snapshot current at this baseline: v1.0.10
- Existing lineage: POINT-0/GOLDEN → CURRENT-145 → sole NEXT-051 → POINT-ESKAN → 0.0
- Existing Connection ID: PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001
- Stable Palang event stream: EVT-0398
- Golden Bloom temporary-stop child point: PALANG-0.0-GOLDEN-BLOOM-PERMANENT-PINFOLLOW-FOURREPO-20261216-001
- Current interaction rule: PALANG-VERBATIM-INTERACTION-IMMUTABLE-CUSTODY-AND-RECOVERY-RULE / v1.0.5 (proposed; v1.0.4 remains immutable)
- Status: sanitized common-root contract; this file contains no owner raw INPUT/OUTPUT, no private ledger rows, no credentials and no secrets.

## 1. One common root, four role-bound repositories

| Repository | Role | Data boundary |
|---|---|---|
| ahmadnezhadhosseini64-cloud/future-ai-palang-footprint | Mother / Copy1 | Canonical owner-facing root, immutable owner source archive, current pointers and project index. |
| ahmadnezhadhosseini64-cloud/palang-footprint | RAHM / Copy2 | Private full-fidelity event archive, implementation/evidence lane and sole canonical private JSONL ledger. |
| ahmadnezhadhosseini64-cloud/future-ai-palang-footprint-master | MASTER | Private sanitized architecture/reference mirror and recovery aid. |
| ahmadnezhadhosseini64-cloud/palang-footprint-lab | LAB / Copy3 | Public synthetic/sanitized conformance and test mirror only. |

These are four role-bound views of one common project lineage, not four separate authorities or competing project roots.

## 2. Permanent INPUT/OUTPUT custody contract

For each Palang-related owner interaction, store exact INPUT and actual assistant OUTPUT as separate immutable records. Each record has its own identity, parent, UTC capture time, Tehran-derived time, payload hash, exact byte count and source path. Add the independent TIME_BINDING, behavior trace, read-back RECEIPT and terminal ledger receipt before advancing the confirmed cursor.

Mother remains the canonical owner reference; RAHM keeps full-fidelity private event custody and the single canonical event ledger. MASTER and LAB receive sanitized architecture and synthetic evidence only.

Current permanent policy: PALANG-VERBATIM-INTERACTION-IMMUTABLE-CUSTODY-AND-RECOVERY-RULE / v1.0.4. Versions v1.0.0–v1.0.3 remain immutable.

## 3. Project-specific current points / pin-and-follow

Every admitted project has its own stable project identity, event stream, canonical ledger and fixed current-point pointer. The Mother pinned-and-followed index points to each project's independent pointer and records:
- latest confirmed point and terminal receipt;
- current lifecycle state;
- work completed with evidence;
- work in progress, open and blocked gates;
- exact blocker and resume condition;
- source paths, SHAs, time bindings and parent links.

The index is a navigation map, not a second ledger, task queue or replacement for each project's original sources. Pointer identity and path are stable; only their contents are advanced after independent read-back.

Projects not yet assigned a verified identity and pointer remain NOT_ADOPTED / POINTER_PENDING; no progress is inferred.

## 4. Current project pointers

- Palang/Mother event pointer: docs/0.0/anchors/PALANG-EVENT-CURRENT-POINT-0398.md.
- Behavior-Trace project pointer: docs/architecture/BEHAVIOR-TRACE/PALANG-BEHAVIOR-TRACE-CURRENT-POINT.md.
- Temporal root pointer: docs/0.0/anchors/PALANG-TEMPORAL-ROOT-CURRENT.md.
- Mother project index: docs/0.0/anchors/PALANG-PROJECT-CURRENT-POINTS-INDEX.md.
- RAHM event pointer: 02-ANCHORS/PALANG-EVENT-CURRENT-POINT-0398.md.
- RAHM temporal pointer: 02-ANCHORS/PALANG-TEMPORAL-ROOT-CURRENT.md.
- RAHM project index: 02-ANCHORS/PALANG-PROJECT-CURRENT-POINTS-INDEX.md.

The exact current owner payload and private event ledger are not copied into this shared companion.

## 5. Lifecycle truth and temporary stop

The Golden Bloom point PALANG-0.0-GOLDEN-BLOOM-PERMANENT-PINFOLLOW-FOURREPO-20261216-001 is the owner-requested temporary stop for this registration package. It is PARKED / TEMPORARY_STOP / RESUMABLE after its terminal receipt and pointer read-backs. This does not close the Palang project or any unfinished engineering mission.

The existing daily task INTAKE-OWNER-DAILY-ENGINE-AUDIT-20261205-001 remains OPEN / NOT COMPLETE under the sole NEXT-051. Daily A/B/C operational execution, private Runner/Worker/CI, GPR, delivery and ACK remain open/not verified as applicable. No production activation is implied.

## 6. Four-main promotion and read-back

This sanitized companion is promoted through the established PR route. It becomes a live four-main common companion only after the PR in each repository is merged and the exact destination main file is fetched back and compared. An open PR, successful branch write or source-branch test is not a four-main synchronization receipt.

No existing root, task, queue, automation, event stream, private ledger or owner authority is replaced by this companion.


## 7. Universal interaction custody — v1.0.4 adopted

Every owner INPUT and actual assistant OUTPUT in an active interaction is subject to default-on custody regardless of topic or explicit request. Raw source text remains immutable; analysis, correction, time binding, behavior trace, receipts and repository links are separate append-only records. Missing capture is explicitly OPEN/BLOCKED/NOT_CAPTURED and never silently omitted. Mother is canonical full-fidelity owner reference; RAHM is the sole private full-fidelity JSONL ledger; MASTER is sanitized private architecture; LAB is synthetic/public-safe conformance only. No raw private payloads or secrets enter LAB. This policy does not imply an always-on daemon: guaranteed out-of-turn capture requires a separately deployed and independently tested owner-authorized producer. The full rule is versioned as v1.0.4; earlier versions remain immutable.

## 8. Daily mission integration

The existing mission GOLDEN-0.0-UNIVERSAL-DELIVERY-20261203-001 and task INTAKE-OWNER-DAILY-ENGINE-AUDIT-20261205-001 remain the only mission/task under sole NEXT-051. A reconciles and recovers, B implements and tests, C independently audits. Every phase consumes its predecessor's exact OUTPUT and RECEIPT; missing evidence means HOLD. This is the highest-priority engineering work for the current daily cycle, not a parallel queue.

## 9. Promotion state

This v1.0.4 common-root amendment has been merged to all four main branches. The four destination files were fetched back and compared byte-for-byte; all four share Git blob SHA-1 81ca16925c14a1889349dbbfad84c94e252939b9 before this adoption-state update. The latest policy version is now v1.0.4. Future common-root changes remain append-only and require four-main read-back.


## 10. Open-obligation-first continuity rule — v1.0.5 proposal

Every meaningful output is checked for incomplete claims, missing evidence, partial work, blockers, failed read-back, unexecuted tests and next actions. Incomplete work becomes a linked OPEN OBLIGATION; source INPUT/OUTPUT remains immutable. At the beginning of every active owner interaction, the assistant must read the OPEN OBLIGATIONS section in the existing fixed EVT-0398 pointer, reconcile it against the actual terminal RAHM JSONL row, and attempt the highest-priority safe bounded next step before handling the new request. If still blocked, preserve OPEN with exact blocker and next action; no background execution is implied.

The register is a section of the existing fixed pointer, not a second queue, task, ledger, root or scheduler. RAHM JSONL remains the only private full-fidelity ledger. Closure requires exact evidence and independent read-back; historical OPEN states remain append-only. A/B/C are still phases of the existing mission/task/connection/sole NEXT-051 and must inspect open obligations first.

Initial carried-forward gates: (1) RAHM pointer stale at .196 versus verified RAHM JSONL/Mother .231; reconcile append-only; (2) secure out-of-turn capture adapter NOT IMPLEMENTED; (3) conformance tests NOT RUN; (4) independent A/B/C outputs/receipts NOT VERIFIED. These are status markers in the existing mission, not a new queue. This amendment is proposed until merged and read back in all four main branches.

 
## Sanitized pin-and-follow status — owner close point 2026-12-28

- Fixed point: existing Return Dock PALANG-GOLDEN-FLOURISHING-OWNER-RETURN-DOCK-20261217-003; stable time identity NEXT-051-TIME-ANCHOR; existing EVT-0398 event family. These are existing fixed identities, not new roots or queues.
- Pin state: PINNED. Follow state: FOLLOWING. Session close is temporary; the engineering mission remains open. OPEN_END = TRUE.
- Independent observation: NT-20261228-0031 at 2026-12-28T15:01:12+03:30 / 2026-12-28T11:31:12Z / 2026-12-28T12:31:12+01:00, from the application time service and repository read-backs. Not a cryptographic timestamp.
- The private canonical cursor was verified by owner/executor sources at EVT-0398 .546; private ledger records, hashes, refs and run identifiers remain excluded from this mirror.
- P0 remains OPEN / IN_PROGRESS. Historical sequence 11 is preserved and operationally quarantined/inactive with non-blocking effect. No synthetic recovery or history rewrite.
- The continuing daily cycle is C(previous date) → A 00:01 → B 06:00 → C 22:59 Asia/Tehran, repeating without an end date until explicit owner change/stop. Flexible schedule targets are not exact-minute guarantees.
- The current 28-Dec A/B chain remains HOLD/STALE because valid same-day OUTPUT/RECEIPT evidence is absent. The C target at 22:59 is pending at this observation. Preserve exact status; never convert HOLD to PASS.
- On reconnection, re-read the fixed Return Dock, NEXT-051 time anchor, Main refs and public-safe open obligations before work resumes. Continue only within the existing lineage and NEXT-051.
- This point does not close P0 or any engineering acceptance gate. OPEN_END = TRUE.

