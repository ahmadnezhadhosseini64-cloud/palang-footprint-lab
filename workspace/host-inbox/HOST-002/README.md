# HOST-002 — public proposal inbox contract

**Status:** PRE-ARRIVAL SIMULATION / NOT AN ADMISSION  
**Parent:** `POINT-0/GOLDEN → CURRENT-145 → sole NEXT-051 → existing GPR`  
**Connection:** `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`

## What the host receives

- Read-only access to the public, sanitized Copy3 architecture and its published proposal/test references.
- No collaborator invitation, access token, repository secret, deploy key, App token, or private repository credential.
- No access to MAIN, MASTER write, RAHM, Copy1, or Copy2.
- No authority to change the common root, queue, Connection ID, shared switch, protected controls, or any canonical branch.

## Normal use — no task or PR required

The host may simply read and use the public, sanitized architecture. No report, PR, code change, implementation, credential, or special setup is required for ordinary read-only use. The owner and Palang Yaar retain all project work, PL decisions, tests, triage, and MAIN growth.

A report is optional and is needed only when the host independently notices a reproducible defect, limitation, or observation worth returning.

## Optional host report

The host may submit one evidence/report file from its own GitHub fork through a PR to Copy3. The allowed path is:

`workspace/host-inbox/HOST-002/<report>.md`  
or a `.json` / `.txt` report in the same folder.

The host does not need to implement the Palang architecture, edit workflows, modify tests, or prepare a MAIN change. Palang Yaar performs first-pass inspection, PL classification, isolated testing, private evidence capture, sanitized mirroring, and preparation of the owner package.

## Report template

A report should contain only:

1. The source PR URL and exact 40-character HEAD SHA observed.
2. The architecture component or rule used.
3. A reproducible scenario or observation.
4. Expected result versus observed result.
5. Evidence references that are public and safe to share.
6. The limitation, uncertainty, or failure state.
7. A suggested correction, if any.

Do not include raw owner conversations, private IN/OUT payloads, private ledger comments, personal data, secrets, tokens, or credential material.

## Processing after submission

`HOST-002 fork PR → Palang Yaar exact-diff inspection → PL classification → isolated tests → private RAHM evidence/read-back → sanitized MASTER mirror → MAIN owner-review candidate`

A proposal is not an accepted finding. The host's self-declared code is not authentication. No host code is executed before inspection. Every source HEAD change requires a fresh audit.

## Explicit non-claims

This contract and its simulator do not prove that HOST-002 has connected, authenticated, run code, submitted a real fork PR, or passed negative access probes. It does not activate GPR, merge a PR, promote a candidate, or turn production ON. All those gates remain separate and evidence-driven.
