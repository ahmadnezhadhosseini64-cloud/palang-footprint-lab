# POINT-0/0.0 — EVT-0330 owner binding for the canonical GPR bidirectional protocol

**Parent:** `POINT-0/GOLDEN → CURRENT-145 → sole NEXT-051 → existing GPR ↔ V`  
**Child identity:** `0.0 / EVT-0330` — not a new root, queue, checkpoint family, connection, or authority source  
**Owner / final authority:** احمد نژادحسینی  
**Technical partner:** Palang Yaar — analysis, bounded implementation, testing, follow-up, recovery, and return of evidence  
**Connection ID:** `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`  
**Status:** event-bound child specification; the canonical direction and gate protocol is the existing [GPR bidirectional protocol](../../0.0/GPR-BIDIRECTIONAL-OUT-IN-SHARED-SWITCH-001.md).

## 1. Canonical direction convention — authoritative

Direction labels are defined from the **PL / isolated execution-lane endpoint**, matching the existing Copy2 PR #20 executable adapter and the canonical 0.0 protocol:

| Direction | Source → destination | Purpose |
|---|---|---|
| `OUT` | `PL / Copy2 → MAIN` | Publish a bounded result, candidate, evidence, test report and recovery receipt from the isolated execution lane toward the mother repository. |
| `IN` | `MAIN → PL / Copy2` | Receive a bounded owner task, source references, immutable input SHA and permitted scope from the mother repository into the isolated execution lane. |

The canonical detailed protocol is [`docs/0.0/GPR-BIDIRECTIONAL-OUT-IN-SHARED-SWITCH-001.md`](../../0.0/GPR-BIDIRECTIONAL-OUT-IN-SHARED-SWITCH-001.md), blob SHA `a95f45ba9427f6ec5432301421302cef6f1542bb`. That document governs all direction labels and directional acceptance tests. Any older note that reverses these labels is superseded; no payload may be reinterpreted or transferred based only on relabeling.

## 2. One connection, two directions, one shared switch

OUT and IN share one Connection ID and one state machine. They do not have independent switches.

| State | OUT | IN | PL dispatch / PR→PL acceptance |
|---|---|---|---|
| `OFF` | Blocked | Blocked | Blocked |
| `ON` | Allowed only for a fresh, scoped, fully validated PL→MAIN plan | Allowed only for a fresh, scoped, fully validated MAIN→PL plan | Allowed only after the same exact gates |
| `ERROR_OFF` | Blocked | Blocked | Blocked |

Default is `OFF`. Missing or ambiguous state resolves to OFF. A mismatch in endpoint, source/base SHA, path scope, approval, nonce/replay, test, acknowledgement, receipt, content, or independent read-back latches the **whole connection** to `ERROR_OFF`. No automatic restart or auto-ON. Recovery preserves the failed receipt, repairs the cause, tests both directions and independently reads back source, destination and receipts; only then may the owner authorize a new scoped operation.

## 3. Authority and acceptance boundary

Authority remains one-way from احمد نژادحسینی through POINT-0/GOLDEN to the repository roles. Palang Yaar has delegated technical execution scope, not ownership, GitHub review identity, provider permissions, or final promotion authority.

IN returns task/input data from MAIN to PL; it does not return approval authority. OUT returns evidence/results from PL to MAIN; it does not approve or merge them. A PR is a reversible proposal. Neither direction may write a protected default branch, self-approve, self-merge, broaden scope, or promote itself.

## 4. Paired acceptance

The connection is not operationally bidirectional until both direction suites pass independently on exact pinned SHAs, with shared-switch negative tests, fail-closed behavior, ACK/idempotency/replay checks, forbidden-write/promotion tests, interruption/recovery, independent read-back, and cold-start evidence. One-direction PASS is not two-way PASS. Fake API/unit tests do not establish live provider enforcement.

## 5. Existing 0.0 execution sequence

The ordered steps remain children of the one NEXT-051 queue and are detailed in the canonical protocol:

- `0.0.1` — reconcile all root/contract/adapter labels to PL-endpoint direction convention.
- `0.0.2` — prove one shared switch blocks both directions in OFF/ERROR_OFF and never auto-restarts.
- `0.0.3` — test OUT: PL→MAIN, exact SHA, scope, idempotency, ACK, read-back, forbidden writes.
- `0.0.4` — test IN: MAIN→PL, exact SHA, scope, idempotency, ACK, read-back, forbidden promotion.
- `0.0.5` — validate minimum owner-controlled credentials and scopes without exposing secrets.
- `0.0.6` — only after simulation PASS, propose one bounded live two-way rehearsal with fresh owner authorization.
- `0.0.7` — prove recovery/cold-start and no duplicate side effects.
- `0.0.8` — return exact SHA, tests, both direction results, shared-switch results, risks and recovery evidence in the owner's APPROVE / HOLD / REJECT format.

## 6. Owner event and time binding

- Owner event: [EVT-0330](../BEHAVIOR-TRACE/EVT-0330-OWNER-GPR-PAIRED-DIRECTIONS-0.0-2026-12-03.md).
- Independent time binding: [TIME-BINDING-EVT-0330](../BEHAVIOR-TRACE/TIME-BINDING-EVT-0330-GPR-PAIRED-DIRECTIONS-2026-12-03.md).
- Four-repository current proposal refs are tracked in [MAIN Issue #218](https://github.com/ahmadnezhadhosseini64-cloud/future-ai-palang-footprint/issues/218).
- This file binds the owner event to the canonical protocol; it is not a second or competing direction contract.

## 7. Truth boundary

This event-bound file and the detailed canonical protocol are mirrored to the four existing proposal branches. This is branch-level proposal transfer, not default-branch merge or live data-plane transfer. Production switch state remains NOT VERIFIED; live OUT and IN remain NOT VERIFIED; no host is admitted; no PR is approved or merged by this record.
