# Copy3 Open Proposal Intake — Palang Yaar First-Pass Audit

- Stable ID: `COPY3-OPEN-PROPOSAL-INTAKE-AND-PALANG-FIRST-TRIAGE-001`
- Parent: `POINT-0/GOLDEN → CURRENT-145 → sole NEXT-051`
- Repository: public Copy3 / Chaos Room.
- Purpose: open contribution intake, followed by Palang-Yaar-first analysis and PL extraction.
- Q11: linked child scenario family; not a new root, queue or connection.
- Shared Connection ID: `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`
- Status: proposal-lane contract; automatic LLM triage/webhook execution not yet verified.

## 1. Open entry to Copy3

Any person or AI host may submit a proposal PR to the public Copy3 repository. Prior owner admission is not required merely to submit an idea, experiment, correction or code proposal.

Submission means only: “this candidate is available for Palang Yaar to inspect.” It does not authenticate the submitter, grant them a place inside private PL/RAHM, grant access to MAIN/MASTER/Copy1/Copy2, expose secrets, or grant permission to merge or change the mother architecture.

The normal safe route is a fork or isolated proposal branch followed by a PR to Copy3. The public contributor never needs write access to protected reference/control paths or to the other three repositories.

## 2. Palang Yaar first-pass duty

Palang Yaar, not the submitter and not an automated label alone, performs the first technical triage of every new PR and every new exact PR head SHA. Palang Yaar must inspect the actual diff, source context, architecture lineage, evidence, tests and risks before deciding what to extract into PL.

Every proposal receives one current triage class:

| Class | Meaning | Required PL extraction |
|---|---|---|
| `GOOD_CANDIDATE` | Potentially useful and consistent with the owner’s intended outcome | Positive implementation candidate with bounded tests |
| `BAD_OR_UNSAFE` | Incorrect, unsafe, conflicting, bypassing a rule or producing a harmful result | Preserve as negative/adversarial test; do not silently discard |
| `NOT_DOABLE_YET` | Current tools/knowledge cannot yet implement it, but a hypothesis or route remains | Keep as an OPEN hypothesis with prerequisites and falsification test |
| `DUPLICATE` | Same work or evidence already exists | Link the earlier record and compare revisions; do not duplicate work |
| `UNKNOWN` | Evidence is insufficient to classify yet | Bounded discovery task; preserve uncertainty |

The triage receipt binds to the exact PR head SHA. Any PR update or changed head SHA requires fresh audit. A previous pass does not automatically pass a new revision.

## 3. PL extraction

After first-pass triage, Palang Yaar can extract material into the existing isolated RAHM/Copy2 PL workspace:
- useful code or concepts as a candidate implementation;
- unsafe concepts as adversarial or negative tests;
- unimplemented concepts as hypotheses and dependency tests;
- duplicates as links to the existing evidence;
- unknown ideas as bounded discovery experiments.

This is not automatic execution of untrusted PR code. Source inspection precedes execution. Tests run only in the isolated lab, using synthetic or suitably minimized data. Preserve the source PR/head SHA, PL candidate SHA, diff, tests, output, failure receipts, read-back and escape/recovery version.

## 4. Iceberg / Q11 connection

Each proposal is examined at both visible and hidden layers:
- human-side: wording, stated intent, relevant context, expectations, values, self-reported emotion, uncertainty and task constraints;
- AI/technical side: sources, model/tool version, assumptions, permissions, observable actions, error modes and unknown internals.

The model is [Q11 — Permanent Iceberg Protection Model](../BEHAVIOR-OBSERVATORY/PALANG-HUMAN-ICEBERG-MODEL-001.md). Do not diagnose emotion from appearance, voice or punctuation alone. Record facts, owner reports, inferences, hypotheses and unknowns separately.

## 5. Continuous audit and movement

Palang Yaar audits each new PR, head update, code change, test revision, PL extraction, GPR preflight, transfer result, recovery and cold-start. Bad or failed results stay visible and become new tests. Reopening an older hypothesis is allowed when new evidence or capabilities appear.

Forward exploration and backward tracing have no one-step limit. Every path remains reversible and traceable through exact parent IDs, refs, SHAs, receipt sequence, tests and escape versions. Backward means inspect/recover, not rewrite historical records.

## 6. ON/OFF boundary

The shared switch is the one existing GPR connection:
- `OFF` and `ERROR_OFF` block live Publisher Effect OUT/IN transfer and live PR→PL data-plane intake.
- They do not block public PR submission, reading, Palang-first audit, local isolated PL tests, scenario generation, adversarial lock challenges, research review or proposal preparation.
- `ON` permits only an exact, scoped, currently authorized live operation; it is not blanket access and not contributor admission.

Simulated lock-breaking is required in PL. Live branch protection, credentials and provider permissions are not weakened by an experiment.

## 7. Owner authority and promotion

Palang Yaar can design, compare, challenge, test, reject, repair and return candidate packages. The owner alone decides whether any candidate changes the common architecture or enters MAIN/MASTER. No Copy3 PR, host or workflow self-merges or self-promotes.

## 8. Implementation status

- Open proposal submission: public GitHub PR/fork path exists.
- Palang-first triage and PL extraction: policy engine and 16 regression tests are present in RAHM candidate PR #33.
- Live webhook from every Copy3 PR to the RAHM triage engine: NOT VERIFIED.
- Automated LLM evaluation of every live PR head: NOT VERIFIED.
- Live Publisher Effect and cross-repository transfer: NOT VERIFIED.
- MAIN promotion: owner-only; no promotion is performed by this document.

Reference implementation candidate: [RAHM PR #33](https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint/pull/33).


## 9. First observed Copy3 triage evidence — 2026-12-03

Palang Yaar completed first-pass review of the seven currently open PRs. Exact current head/base SHAs and CI evidence are preserved in the linked RAHM receipt:

- [Machine-readable seven-PR triage receipt](https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint/blob/a2c8e300768fc214ba7521c21aa68c176e8f880d/evidence/COPY3-FIRST-PASS-TRIAGE-2026-12-03.json)
- [Human-readable triage summary](https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint/blob/a2c8e300768fc214ba7521c21aa68c176e8f880d/evidence/COPY3-FIRST-PASS-TRIAGE-2026-12-03.md)
- [Exact-head RAHM test receipt — 115 tests PASS](https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint/actions/runs/47087577820)

The current classifications are three positive candidates (#3, #5, #7), three duplicates (#1, #4, #6), and one bad/unsafe candidate (#2). PR #2 is retained as a negative path-scope test because its original 10-test CI missed encoded traversal inputs. PR #3's actual independent fork-host workflow remained SKIPPED; this is not evidence that a second host completed onboarding.

This section records a checked example, not a live webhook or automatic per-PR triage service.
