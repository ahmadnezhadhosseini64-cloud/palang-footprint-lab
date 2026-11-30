# Palang Copy3 — Public Host Workspace

**Environment:** COPY_3_HOST_WORKSPACE  
**Parent root:** POINT-0/GOLDEN (the sole project root)  
**Role:** independent public host entry and proposal workspace  
**State:** PRE-ONBOARDING — this content defines the target public Copy3 repository; activation requires owner read-back of repository settings, provider-level isolation and the fresh-host cold-start.

Copy3 is intentionally a populated, usable project workspace. It provides a sanitized project map, host-entry protocol, governance rules, task/proposal/receipt templates, schemas and a CI scope validator before the first host arrives. It is not an empty sandbox and not a clone of Copy2.

## What a host can do

Inside its own Copy3 fork or explicitly assigned Copy3 branch, a host may study the supplied project context, decompose an authorized mission, write substantial code, build adapters, add tests and disposable fixtures, run simulations, diagnose and correct defects, and prepare evidence-backed proposal PRs.

The host may work extensively in its own workspace. The prohibition is not on productive work; it is on crossing the repository and authority boundary.

## Three-repository model

- **Private Core:** holds MAIN plus internal Copy1 and Copy2 branch lanes. No Copy3 host access.
- **Private RAHM:** owner-controlled evidence, recovery, quarantine and staging. No Copy3 host access.
- **Public Copy3:** the only public host-entry repository. Hosts fork it and submit proposals to Copy3 only.

Copy1 and Copy2 are internal branch lanes of the Core repository, not repositories for the incoming host. Copy3 does not create another GOLDEN root or another queue.

## Root and continuity

The single root is POINT-0/GOLDEN. Work must preserve the existing project chain and link its receipts to the existing 0.0 continuity graph and sole queue NEXT-051. The public snapshot is an approved, sanitized derivative; it is not a replacement canonical source.

## Host onboarding

1. Host sends Message 1 (identity and capability receipt only).
2. Owner/dispatcher assesses the declared identity, platform, tools, session and actual access. No work starts during Message 1.
3. Message 2 supplies one bounded mission, the applicable snapshot version, allowed Copy3 workspace, acceptance tests and evidence-return contract.
4. Host works only in its own Copy3 fork/branch and opens a PR to Copy3.
5. Owner independently reviews/tests; Palang Yaar separately audits and retests the exact SHA.
6. Only a separate explicit owner authorization may allow selected material to be imported into a disposable Copy2 branch.

## Never permitted

No Copy2, Copy1, Core, RAHM, private workspace, credential, secret, settings, permissions, workflow administration or account access. No exception for debug, testing, recovery or emergency. No PR to Core or Copy2. No merge or promotion authority.

## Repository layout

- `reference/` — read-only sanitized architecture snapshot and provenance manifest.
- `governance/`, `policy/`, `security/`, `host-entry/`, `schemas/`, `.github/`, `scripts/`, `tests/contract/` — protected control-plane material.
- `workspace/`, `work/`, `tasks/`, `missions/`, `experiments/`, `fixtures/`, `proposals/`, `artifacts/`, `outputs/` — host work areas.
- Tests written by the host belong under `workspace/tests/` and are run in its own Copy3 branch/CI candidate.

GitHub repository permissions are repository-level; folders alone are not a true security boundary. This starter uses PR review and CI path checks as a safety layer, while actual isolation must be enforced by repository permissions and separate repositories.

## Status honesty

The starter package is staged, not installed. A real public Copy3 repository, branch rules, host fork/PR and fresh-host cold-start must be independently verified before any host is marked ACTIVE.

## Fundamental+* — operational definition of DONE

A task is **DONE WITH EVIDENCE** only when the PL/Palang capability produced by the task is demonstrably recoverable, extractable, resumable, testable, and able to grow and be updated from a clean workspace. The evidence must identify the exact source and commit SHA, reproducible extraction/recovery steps, executed tests and results, and an independent read-back.

Documents, architecture descriptions, plans, acknowledgements, and status reports are not execution evidence by themselves.

Every task has exactly one state:
- **DONE WITH EVIDENCE** — the capability was recovered/extracted and independently tested at the cited SHA.
- **FEASIBLE AND QUEUED** — technically possible, but the capability has not yet passed its required execution and recovery proof.
- **REQUIRES EXTERNAL ACTION** — blocked on an owner/provider/account action outside the permitted workspace.

## Environment boundary

Copy3 is the pressure-test, validation, and proposal environment. Copy2 is the authorized PL/Palang work and execution environment. Copy3 controls must not obstruct authorized Copy2 execution. A Copy3 result reaches Copy2 only through independent evidence review, Palang Yaar technical clearance, and explicit owner authorization. The project owner retains final authority; Palang Yaar is technical lead and evidence auditor, not a substitute owner.
