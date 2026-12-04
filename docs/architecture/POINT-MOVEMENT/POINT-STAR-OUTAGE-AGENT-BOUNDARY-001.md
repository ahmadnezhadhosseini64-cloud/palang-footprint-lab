# POINT-STAR — network interruption/recovery and external-agent boundary

- Model ID: `PALANG-POINT-STAR-OUTAGE-AGENT-BOUNDARY-001`
- Version: `0.1.0`
- Parent: `POINT-0/GOLDEN → CURRENT-145 → sole NEXT-051 → existing GPR`
- Point: `PALANG-POINT-STAR-20261202-001`
- Shared Connection ID: `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`
- Owner / architect / final authority: احمد نژادحسینی
- PL control roles: owner + Palang Yaar acting only under a bound owner instruction
- Safe model mode: `OFF`; live production endpoint state: `NOT VERIFIED`
- Status: policy model and isolated tests PASS; live network fault injection and live Publisher Effect remain OPEN

## 1. Three separate connectivity dimensions

Do not collapse these into one generic "connected" flag:

1. **Client/host internet** — whether the user/assistant work surface can reach the network.
2. **Repository endpoint reachability** — separately observed for MAIN, MASTER, Copy2/RAHM and Copy3/Chaos Room.
3. **Publisher Effect** — the one shared GPR route and its single ON/OFF/ERROR_OFF state for OUT and IN.

The client internet may be OFF while the four GitHub repository endpoints still report CONNECTED through an independent integration path. This is a real test case, not an impossible state and not proof that the complete bridge is healthy.

## 2. Internet interruption while repositories remain connected

When client internet is OFF and all four repository endpoints remain CONNECTED:

- record the client link as OFFLINE and each repository endpoint as CONNECTED separately;
- allow, at most, read-only repository metadata/status inspection through a separately verified connection;
- put the shared Publisher Effect into logical `ERROR_OFF`: both OUT and IN are disabled together;
- stop PL task creation/execution and any transfer, intake, sync, promotion or ON restoration;
- preserve the last verified root, queue, Connection ID, per-repository refs/SHAs, latest task/PR, append-only receipt sequence and recovery pointer;
- do not infer missing data, event order or authority from cached content or a local clock.

If one or more repository endpoints are also disconnected, record that as a distinct degraded state. If client internet is ONLINE but a repository link is disconnected, that is another distinct failure. Any UNKNOWN endpoint/link state fails closed.

A submitted or already-open PR may remain visible as a proposal. It is not automatically executed, accepted as PL or merged while the route is OFF.

## 3. Reconnect and reconciliation — no automatic ON

On return of client internet, the process is:

1. independently confirm client network and all four repository endpoint states;
2. read back the same `POINT-0/GOLDEN`, `CURRENT-145`, sole `NEXT-051`, and the same Connection ID;
3. compare all four repository ref/head SHAs with the last verified checkpoint;
4. verify the checkpoint identity, append-only receipt chain, task/PR identity, event sequence and recovery pointer;
5. distinguish an expected, owner-authorized and exactly receipted remote advance from an unexpected SHA/ref/event/identity change;
6. run relevant positive/negative tests and independent exact-SHA read-back.

Outcomes:
- Exact state and receipts match → `RECONNECTED_RECONCILED_STILL_OFF`.
- A remote advance has fresh owner authorization and a matching exact receipt → `RECONNECTED_AUTHORIZED_ADVANCE_STILL_OFF`.
- Unexpected SHA/ref, missing/changed receipt, sequence regression, root/queue/Connection ID mismatch, or any unavailable required endpoint → `ERROR_OFF`; quarantine the affected return and preserve evidence.

**Reconnection never turns ON automatically.** A verified return only restores observability and reconciliation. The owner alone may restore ON on the same Connection ID after tests, exact read-back and recovery proof. A successful reconnect does not itself authorize a transfer.

## 4. Time and checkpoint rules during outages

- UTC remains canonical; Asia/Tehran is derived from the exact same instant.
- Store timestamp type and source: client send, trusted capture, Git commit, CI run, endpoint read-back or receipt.
- If the exact client-send time is unavailable, record `UNKNOWN/NOT_CAPTURED`; never replace it with a later processing time.
- During a network outage, do not trust an unverified local wall clock for event ordering. Preserve a monotonically increasing event/receipt sequence and the last trusted UTC anchor.
- On reconnect, a timestamp anomaly is a review signal; it is not repaired by silently rewriting history.
- Idempotency key remains the same task/event identity + source SHA + scope + Connection ID. A repeat resumes the existing event; a collision with changed source/scope becomes `ERROR_OFF`.

## 5. External agents — identity and PR-only participation

An external agent remains outside the PL execution authority even when its identity has been verified.

Before an agent can submit a proposal, keep an attributable identity receipt containing, at minimum:
- provider/platform;
- AI/account username;
- owner-assigned host/agent code;
- session or run identifier;
- identity verification source and time;
- owner-admitted proposal lane;
- target repository role (Copy3 only);
- allowed path scope and expiry;
- proposal PR URL, base/head refs and exact head SHA.

A declaration is not authentication. Identity verification is attribution, not internal membership, repository-owner status or PL permission.

An identified and owner-admitted external agent may:
- submit a bounded proposal PR to **Copy3 / Chaos Room only**;
- attach its identity receipt, exact head SHA, scope, tests and provenance.

It may not:
- create or execute a PL task;
- select its own PR for PL;
- access MAIN, MASTER or Copy2/RAHM as an execution lane;
- widen scope, approve, merge, promote, transfer between repositories, or restore ON;
- create a parallel root, queue, connection or bridge.

If no valid identity receipt, owner admission, safe path scope or exact candidate SHA exists, the proposal is rejected/held. An external PR is always a proposal until the owner reviews it.

## 6. PL authority boundary — only owner and Palang Yaar

PL remains under only:
- **Owner/architect:** احمد نژادحسینی — final authority, selects the exact PR/task, sets scope, chooses the work lane, accepts/rejects, and alone authorizes promotion and ON restoration.
- **Palang Yaar:** technical coordinator, architecture-drift detector, evidence auditor and bounded PL execution partner. It may create/execute the owner-selected PL task only from a direct bound owner instruction, the exact selected PR/head SHA, valid scope, shared ON and the required tests/read-back.

Palang Yaar cannot self-authorize, choose an external PR, change scope, admit another host, promote/merge, or restore ON. This role definition does not promise a permanently running model or continuity independent of service/session availability; durable continuity is carried by repository evidence and clean recovery.

No external agent, later host, workflow or repository mirror becomes PL by identity, PR submission, CI success or mere connectivity.

## 7. Policy test evidence and limits

The Copy2 isolated policy evaluator is in `palang_gpr/resilience.py`, with tests in `tests/test_resilience.py`. Copy2 PR #28 merged as `3d22887090c0b221185297d849035c8c24b9b4ff`.

Exact tested head: `1c009a3848362b21299edcd8697a776baf37a053`.
Hosted run: `46833487121`; job: `143296083802`.
Result: **61/61 tests PASS**, PR event identity PASS.

The tests cover the requested split outage (client internet OFF, all four repositories CONNECTED), repository-link failures, clean and dirty reconnect, unauthorized remote SHA changes, receipt-chain integrity, owner-receipted advance, external identity/admission, Copy3-only PR submissions, and absolute external-agent denial from PL/promotion/ON.

This proves the pure policy evaluator and its fixtures only. It does not simulate a real physical internet outage, prove that all four production repository links remain available during that outage, or activate a live Publisher Effect. Those remain explicit OPEN runtime gates.


## 8. Stable decision-state identifiers

- `CLIENT_OFFLINE_REPOSITORIES_STILL_CONNECTED_READ_ONLY` — client internet is offline while MAIN, MASTER, Copy2 and Copy3 endpoints are individually CONNECTED; repository observation is read-only and the shared route is ERROR_OFF.
- `CLIENT_OFFLINE_WITH_REPOSITORY_LINK_LOSS` — client internet is offline and at least one repository endpoint is disconnected.
- `CLIENT_ONLINE_REPOSITORY_LINK_LOSS` — client is online but at least one repository endpoint is disconnected.
- `RECONNECTED_RECONCILED_STILL_OFF` — all checkpoint identities, four endpoint heads and receipts match; the shared route still stays OFF.
- `RECONNECTED_AUTHORIZED_ADVANCE_STILL_OFF` — remote advance has fresh owner authorization and its exact receipt; route still stays OFF.
- `ERROR_OFF_UNEXPECTED_REMOTE_CHANGE`, `ERROR_OFF_RECEIPT_CHAIN`, `ERROR_OFF_SEQUENCE` — drift, receipt tamper/missing data or sequence regression; no resume/PL execution.
- `EXTERNAL_PR_PROPOSAL_ONLY` — an identified and owner-admitted external agent may submit a scoped Copy3 PR only; no PL authority is granted.
- `OWNER_CONTROLLED_PL_ACTION_READY` — an owner-selected exact PR may enter the bounded PL path only through the owner/Palang Yaar gate, with ON, tests and read-back.


## 9. Owner clarification source and time

- Clarification event: [EVT-0327](../BEHAVIOR-TRACE/EVT-0327-OWNER-POINT-STAR-OUTAGE-AGENT-CLARIFICATION-2026-12-02.md).
- Processing-time binding: [TIME-BINDING-EVT-0327](../BEHAVIOR-TRACE/TIME-BINDING-EVT-0327-POINT-STAR-OUTAGE-2026-12-02.md).
- The exact client-send time is unknown; the captured processing time must not be relabeled as the send time.


## 23. Hardening amendment — sticky ERROR_OFF and path traversal

The shared switch error latch is monotonic for a failed session: restored connectivity cannot silently convert `ERROR_OFF` into plain `OFF`. Reconciliation may recover observability, but the error latch remains until the owner-controlled recovery procedure, exact-SHA read-back, positive/negative tests and explicit same-connection ON decision complete.

External-agent proposal scope validation rejects POSIX traversal, Windows drive/UNC/backslash paths, empty/dot components and encoded traversal tokens. The Copy3 PR-only boundary is unchanged.

This is a pure policy rule validated with fixtures; it does not operate a production switch or filesystem sandbox.
