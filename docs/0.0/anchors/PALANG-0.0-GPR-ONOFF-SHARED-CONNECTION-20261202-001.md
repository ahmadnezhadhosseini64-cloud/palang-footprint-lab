# POINT-0/GOLDEN — GPR shared connection, one line / two directions / ON-OFF

- Anchor ID: PALANG-GPR-ONOFF-SHARED-CONNECTION-20261202-001
- Owner and architect: احمد نژادحسینی
- Canonical root: POINT-0/GOLDEN
- Current lineage: POINT-0/GOLDEN → CURRENT-145 → sole active NEXT-051 → GPR
- Canonical repository: ahmadnezhadhosseini64-cloud/future-ai-palang-footprint
- Canonical model file: docs/architecture/GPR/PALANG-GPR-SHARED-BIDIRECTIONAL-TRANSFER-CONTRACT-001.md
- Related PR-PL entry: PR #209 (existing, OPEN; intentionally unchanged)
- Status: MAIN INTEGRATED; foundational connection model closed as baseline and remains upgradeable. Runtime activation is NOT VERIFIED.

## One simple connection

**Connection ID:** `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`

There is exactly one logical connection record for this architecture path:

`POINT-0/GOLDEN ↔ MAIN ↔ TIME ↔ PR-PL ↔ GPR ↔ TASK ENGINE`

- The connection has two directions: forward transfer and return/recovery.
- A single shared state controls both directions: `ON` activates both directions; `OFF` deactivates both directions.
- ON/OFF is a route state, not an authorization bypass. Every real write/transfer still requires verified endpoint identity, exact source/destination refs and SHAs, scope, and the applicable owner authorization gate.
- Each logical line/connection ID is defined once. Repeated events append to this same connection record; they do not create another line, root, point family, or queue.
- Directional receipts remain distinct: proof of forward transfer does not prove return/recovery, and vice versa.
- OFF blocks both directions while preserving all receipts and history. Turning ON again resumes the same connection after endpoint and state revalidation; it does not reset or duplicate history.

## Time is a dimension, not a point

Every event attaches to the same connection ID and canonical root, regardless of its time or position in a 24-hour cycle. Time records event occurrence/observation and recovery ordering only; it never creates a new architecture root or connection.

- Canonical timestamp: UTC.
- Display timestamp: Asia/Tehran, derived from the same UTC instant.
- This conversational instruction was observed at minute precision: 2026-12-02 04:23 Asia/Tehran = 2026-12-02 00:53 UTC. Seconds and the exact user-send timestamp were not supplied; no greater precision is claimed.
- Cycle rollover preserves state, lineage, connection ID, and append-only history.

## Repository and PR-PL boundary

The complete canonical GPR specification belongs in the main Future AI / Palang Footprint repository, not in Copy2. Copy2/RAHM remains an isolated implementation, stress-test, and candidate lane. PR-PL is the review/return bridge; it does not itself execute a transfer or prove a merge.

This proposal is carried by a PR targeting `main`. It does not directly write to `main`, change protections, or merge itself. Existing PR #209 is preserved unchanged. The owner retains final control of acceptance and promotion.

## Recovery, extraction, growth, and updates

A portable extraction must contain this anchor, the complete GPR contract, the connection ID/state, endpoint map, append-only receipts, exact commit/blob hashes, and the latest verified resume pointer. A fresh environment must be able to locate the canonical root, reconstruct both directions, verify the state and hashes, and continue without relying on chat memory.

Changes are versioned and append-only where they are events/receipts. Corrections supersede by explicit linkage; they never erase history. An update is accepted only after tests and independent read-back on the exact candidate SHA.

## Required validation before calling the connection live

1. ON enables both directions; OFF disables both directions.
2. Repeated identical event input is idempotently linked to the existing connection; it does not create a duplicate connection.
3. Forward and return paths are independently exercised and independently receipted.
4. Export/extraction and fresh-process recovery restore the same connection ID, state, history, and resume point.
5. Unauthorized endpoint, scope expansion, stale SHA, tamper, interruption, and missing read-back are rejected.
6. Tests and CI are tied to the exact candidate SHA; changed files are fetched back and blob hashes compared.

**Current truth:** this anchor defines the simple architecture and its gates. It does not claim that a production GPR runtime, live bidirectional transfer, persistent time adapter, or independent cold-start recovery has been deployed or tested.


## Owner clarification — single publisher-effect bridge and four repository roles

- The only bridge is the **Publisher Effect**: one shared, owner-governed publishing path for both directions. No repository pair may create its own side bridge, hidden sync route, or independent architecture.
- The same Connection ID and one shared ON/OFF value govern OUT and IN. OFF stops both directions and records ERROR; it does not erase source, receipts, hashes, or history.
- Any mismatch with the immutable source, incorrect search/retrieval, wrong endpoint/ref/SHA, missing or incorrect output, failed validation, or failed read-back is an ERROR and forces the shared route to OFF. Correction is not closed by explanation alone: rerun the relevant checks, read back exact SHAs, then restore ON on the same connection only after the defined acceptance checks pass.
- Current four-repository role proposal on the single POINT-0/GOLDEN root:
  - MAIN `future-ai-palang-footprint`: mother/operational canonical GPR location; changes only by owner-reviewed PR.
  - MASTER `future-ai-palang-footprint-master`: foundational reference mirror; no host writes or automatic promotion.
  - Copy2 `palang-footprint`: private owner-controlled work, implementation, stress-test, recovery, and candidate lane.
  - Copy3 `palang-footprint-lab`: thought room / bounded experiment and proposal lane; proposals return by PR only. It is not a second root and grants no authority over MAIN, MASTER, or Copy2.
- These are role assignments, not proof of live cross-repository transfer. Each endpoint still requires fresh identity, permission, branch, SHA, and read-back verification.
- The owner-selected first external host is not admitted by this record. Host identity (provider/account username and owner-assigned host code) is collected at the owner's chosen entry point; no mass enrollment, shared credential, or host authority is implied.
- Every PR remains a proposal. PR → PL is a separate owner-only decision. The Publisher Effect may carry an accepted artifact only after the owner has selected the direction, scope, endpoint, and acceptance gate.

**Status:** architecture clarification proposed on this branch; no live Publisher Effect, automatic fault monitor, cross-repository transfer, host enrollment, or PR → PL promotion is claimed.


## Owner-directed root clarification — 2026-12-02

**Root role:** POINT-0/GOLDEN is the one common source of truth and parent reference for all four role-bound repositories. It is not a fifth repository and creates no second root. MAIN, MASTER, Copy2/RAHM, and Copy3/Chaos Room each carry a role-bound, independently readable mirror of the same root model.

**Authority direction (one-way):** owner/architect → POINT-0/GOLDEN → role-bound environments. Scope, task assignment, ON/OFF authority, host admission, and promotion authority flow outward from the owner/root. No repository, PL worker, automation, or host may originate or enlarge authority in reverse.

**GPR information direction (two-way):** OUT carries owner-authorized tasks, snapshots, and instructions to the permitted endpoint; IN returns results, evidence, defects, proposed corrections, and recovery receipts to root/MAIN intake. This is information/workflow reciprocity, not reciprocal privilege. Both directions share the same Connection ID and one ON/OFF state.

**PL execution:** PL is the task execution and return engine. It receives one owner instruction, binds it to the existing NEXT-051 queue and relevant Issue #218 task record, executes only within the assigned repository/branch/path scope, validates, and returns a traceable PR/evidence package. It must not silently merge, promote, or widen scope. The owner may direct merge after checks.

**Living closure:** the POINT-0 model and connection definition are closed as the current foundational baseline, but remain versionable and upgradeable through owner-directed changes. Issue #218 remains a living task register; it is not closed. Runtime transfer, automated ON/OFF enforcement, and recovery remain unverified until real tests and read-back prove them.

**Time anchor for this owner instruction:** UTC 2026-12-02T04:57:22Z; Asia/Tehran 2026-12-02 08:27:22 (+03:30). Source: current-time service queried during this execution. This is a processing-time anchor, not a claim about the exact client-send timestamp.

## Owner delegation without ownership transfer — EVT-0329

- Owner instruction: [EVT-0329](../architecture/BEHAVIOR-TRACE/EVT-0329-OWNER-DELEGATED-EXECUTION-AUTHORITY-2026-12-03.md).
- Time binding: [TIME-BINDING-EVT-0329](../architecture/BEHAVIOR-TRACE/TIME-BINDING-EVT-0329-DELEGATED-EXECUTION-2026-12-03.md).
- Authority originates only from احمد نژادحسینی. Palang Yaar is delegated the technical work of understanding, analysis, design, bounded execution, testing, follow-up, and returning evidence.
- This delegation allows ordinary in-scope technical steps without repeated confirmation. It does not confer ownership, owner identity, independent approval authority, protection-bypass authority, host-admission authority, or automatic promotion rights.
- OUT and IN remain two directions on this one Connection ID and share one switch. `OFF` blocks both transfer directions. `ON` is a route state, not an authorization bypass. The production switch remains NOT VERIFIED.
- A returned package must reach the owner in the established decision format; no approval is assumed from a PR, a passing test, or a technical recommendation.
