# NEXT-051 — Public/synthetic CI failover contract (LAB)

- Parent: existing POINT-0/GOLDEN → CURRENT-145 → NEXT-051 → POINT-ESKAN → 0.0.
- Fixed Return Dock: PALANG-GOLDEN-FLOURISHING-OWNER-RETURN-DOCK-20261217-003.
- Sole queue: NEXT-051. This file is a public/synthetic mirror only.
- Independent observer time: 2026-12-28T00:33:58+03:30 / 2026-12-27T21:03:58Z / 2026-12-27T22:03:58+01:00 (independent application time source; not a cryptographic TSA).

## Purpose

When one execution environment cannot start, the shared engineering obligation continues through tests that are safe and authorized in other repository roles. The handoff transfers test contracts and sanitized evidence, never private access or private source.

## Repository-role proof limits

| Role | Publicly safe activity | Proof ceiling |
|---|---|---|
| 4 — this LAB | Hosted-runner probe; synthetic fixtures; public admission/security tests; sanitized architecture contract | PUBLIC_SYNTHETIC_PASS_ONLY |
| 3 — private implementation lane | Private source, exact-head tests, full suite and clean-source repeat | Not executable or attestable by this public repository |
| 2 — sanitized reference lane | Schema, interface and policy consistency | SANITIZED_CONTRACT_PASS_ONLY |
| 1 — canonical owner root | Root/time/hash/source-readback reconciliation | CANONICAL_LINEAGE_PASS_ONLY |

The route is 4 → 3 → 2 → 1, returning to role 3 for private implementation acceptance. This route does not copy source, grant credentials, synchronize private ledgers or promote a public PASS into a private PASS.

## Evidence classifications

- PRE_STEP_INFRASTRUCTURE_FAILURE: no runner allocated and no step records; tests did not start.
- EXECUTION_FAILURE: a runner and visible command/test steps started and an actual step failed.
- EVIDENCE_INCOMPLETE: runner, steps, exact SHA or logs are missing or contradictory.
- PENDING: queued or still running.
- NOT_RUN: a required job was skipped.
- PASS_EXACT_HEAD: exact expected SHA, successful completed run, unique required jobs, positive runner ID and visible completed successful steps.

A job with `runner_id=0` and `steps=null` is a pre-step infrastructure failure, not a failed code test. A public fixture PASS proves only the exact public candidate and test scope.

## Current LAB evidence

- LAB Main at proposal creation: `e7794e7308636377f6360e4d49d75bef9cfeb990`.
- Public candidate PR #227 exact head: `0fbe9bfef369d5451efdb02cde7998ebcf4bd9f1`.
- On that exact head, six public jobs passed with visible steps and allocated hosted runners:
  - Runner probe run `52168511321`, job `161317828697`, runner `1000096756`.
  - Public Host-2 safety scan run `52168511313`, job `161317828531`, runner `1000096755`.
  - Host-2 admission gate tests run `52168511329`, job `161317828266`, runner `1000096753`.
  - Public daily-engine synthetic model run `52168511323`, job `161317829005`, runner `1000096757`.
  - Byte-identical synthetic regression run `52168512744`, job `161317833485`, runner `1000096758`.
  - Read-only GPR verifier tests / receiver-absence assertion run `52168511343`, job `161317828524`, runner `1000096754`.
- This result is limited to the public LAB candidate SHA and public synthetic test inventory. It does not prove any private repository source, private runner, private event ledger, private tests or actual transport.

## Security boundary

- No automatic GPR receiver ACK workflow is present in LAB Main; GPR remains OFF.
- Host-002 remains confined to public LAB and receives no private repository access.
- The current live Main Ruleset `COPY3-LAB-MAIN-PROTECTION` ID `28352035` is active but only blocks deletion and non-fast-forward changes. It does not require PR or approval. Host-002 effective Collaborator Write remains `write`; a direct fast-forward Main push is technically possible. The owner authorization hold is governance-only, not a technical lock.
- The external Ruleset settings change and independent read-back remain open. No LAB Main promotion is made by this contract.

## Continuity

The contract remains under the existing Return Dock and NEXT-051. Do not create another public queue or root. A public PASS may never close private implementation obligations.

OPEN_END = TRUE
