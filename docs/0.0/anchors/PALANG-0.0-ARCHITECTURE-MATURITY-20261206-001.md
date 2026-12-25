# PALANG-0.0 — Architecture Maturity Point (Public Lab Copy)
**Anchor:** `PALANG-0.0-ARCHITECTURE-MATURITY-20261206-001`  
**Date:** 2026-12-06  
**State:** ACTIVE WORKING CHECKPOINT — NOT PROJECT COMPLETE; NOT GPR LIVE; NOT HOST-2 ADMISSION

## Purpose
This public-safe copy defines the contribution boundary for the public lab. It is subordinate to the existing Palang root, connection identity, and sole owner-controlled task queue. It creates no new root, connection ID, or queue.

## Four-role architecture
1. **Mother / authoritative project repository:** private; owner-controlled; no direct contributor access.
2. **MASTER / simulation and portability:** private; isolated verification environment; no contributor access.
3. **RAHM / PL evidence and processing:** private; no contributor access.
4. **Copy3 / Public Lab:** public entry point for bounded independent contributions through a contributor-owned fork and PR.

The common Palang root and existing connection identity establish provenance and role mapping. They are not, by themselves, a live data-transfer channel.

## Permitted contributor route
`Public sanitized task → contributor fork → PR to Copy3 → technical review/PL → private evidence processing → isolated simulation → owner package → owner decision`

Contributor restrictions:
- Work only through a fork and PR against the public lab.
- Work only on the exact bounded task assigned from the existing owner-controlled queue.
- Keep changes inside `host2-contributions/<task-id>/`.
- Do not request or receive access to private repositories, private ledgers, credentials, raw owner data, or internal evidence.
- Do not modify governance workflows, protections, or connection/root identifiers.
- Include reproducible tests, exact commit and blob evidence, limitations, and failure cases.
- A passing automated gate means ready for human review only. It is not acceptance, merge, promotion, or admission.

## Owner and technical authority
The technical lead reviews and tracks eligible submissions, processes them in private evidence systems, and verifies them in an isolated simulation environment. The owner alone decides whether a candidate is promoted into the authoritative repository and whether an independent host is admitted.

## Safety and readiness gates
A real independent fork submission, scoped-path enforcement, secret/private-data rejection, receiver-side acknowledgement, destination read-back, idempotent retry, cold-start recovery, and reproducible simulation evidence are required before recommending operational Host-2 admission. Simulations and workflow definitions alone do not prove live transfer.

GPR remains **OFF / NOT VERIFIED** until actual bidirectional transfer and all receiver-side evidence gates pass. No automatic merge or promotion is enabled.

**Status:** Host-2 public entry contract only. No independent host is admitted by this file.


## Append-only implementation and evidence update — 2026-12-06 (public-safe)

### Merged and verified
- Architecture Maturity Point is merged to Copy3 `main` as PR #15, merge `48cb13ce766f7241e34691bfb7908f4b8179f2e2`; public anchor blob `4f66d21b0064b553b2fd7539bcb3fda8b1a75ab1`.
- Host-2 gate hardening is merged as PR #16, merge `0ac2506a5df707e2eaef75851887acf293897a61`. Positive/negative Host-2 gate unit tests passed on exact head `853cde134342da1cbee766a81e5e7760c374ff57`, run `47574687360`.
- GPR verifier test action pins are merged as PR #17, merge `56bae260244ceeb96fb8b3573580135e06ec9238`; exact-head verifier tests passed on `a86f589ef916a2b2d6f3bf0ba19bec7a78eb4f3b`, run `47574887985`.
- Third-party actions are pinned to verified immutable commits: checkout `11bd71901bbe5b1630ceea73d27597364c9af683`, setup-python `a26af69be951a213d495a4c3e4e4022e16d87065`, github-script `60a0d83039c74a4aee543508d2ffcb1c3799cdea`.
- The Host-2 gate now requires an exact owner-authorized task ID from the trusted `HOST-002/authorized-tasks.json`. The current list is empty; no task is currently assigned.

### Still open — no overclaim
- No independent host identity has been admitted and no real fork submission has been exercised.
- Same-repository PR test events did not start the `pull_request_target` workflows (startup_failure, no jobs). A real fork test remains required.
- No task ID is allowlisted; do not invent one or begin a contribution without an owner-assigned task.
- Live receiver-side transfer, destination read-back, idempotent retry and cold-start recovery remain unproven. The verifier/ACK workflow is not itself a transport service.
- GPR remains `OFF / NOT VERIFIED`; automatic merge/promotion is disabled.

**Status:** public Copy3 entry and unit-tested intake gate are prepared. This does not admit a host or grant access to private repositories.


## Additive child — independent IN/OUT timestamp registration — 2026-12-06

- Child point: [PALANG-0.0-IN-OUT-INDEPENDENT-TIME-20261206-001](./PALANG-0.0-IN-OUT-INDEPENDENT-TIME-20261206-001.md).
- Stable goal: `GOAL-INOUT-INDEPENDENT-TIME-20261206-001`.
- Canonical root, CURRENT-145, sole NEXT-051 and existing Connection ID remain unchanged.
- Every IN and OUT is a separate message event with its own runtime capture timestamp; missing source time falls back to the assistant/runtime capture clock, never to an invented send time.
- PL tracking remains under existing [Issue #218](https://github.com/ahmadnezhadhosseini64-cloud/future-ai-palang-footprint/issues/218); implementation/recovery remains under [Issue #20](https://github.com/ahmadnezhadhosseini64-cloud/future-ai-palang-footprint/issues/20).
- This append-only reference does not assert live ChatGPT capture, four-main-branch synchronization, or GPR transfer. Those require exact-SHA, CI, host-adapter and read-back evidence.
