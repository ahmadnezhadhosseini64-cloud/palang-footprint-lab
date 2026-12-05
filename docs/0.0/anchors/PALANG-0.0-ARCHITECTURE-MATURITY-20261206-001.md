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
