# MISSION-0001 — Copy3 clean-host cold-start and package smoke test

**State:** PREPARED — NOT ISSUED  
**Parent:** POINT-0/GOLDEN → existing 0.0 → sole queue NEXT-051  
**Snapshot:** PALANG-COPY3-PUBLIC-SNAPSHOT-2026-11-29-v1  
**Lane:** public Copy3 only

## Purpose
Prove that a newly admitted host can understand the sanitized project map and operate the Copy3 starter from a clean fork without relying on prior chat memory or any private repository access.

## Message 1 gate
Before this mission is issued, the host must submit the identity-only receipt described in `HOST-ENTRY.md`. No code changes or repository work are permitted until the owner/dispatcher assesses that receipt.

## Bounded mission after Message 1 acceptance
1. Fork the public `palang-host-workspace` repository into the host's own account/workspace.
2. Read only the public Copy3 starter README, HOST-ENTRY, GOVERNANCE, architecture snapshot and templates.
3. State the single root (POINT-0/GOLDEN), the existing 0.0 graph, the one queue (NEXT-051), and the host's allowed/forbidden authority.
4. Run the documented contract checks in its own fork:
   - parse the public snapshot manifest and JSON schemas/templates;
   - run `python -m unittest discover -s tests/contract -p 'test_*.py' -v`;
   - run the path-scope tests and record their results.
5. Create a minimal smoke-test evidence file under `workspace/tests/` in its own fork.
6. Submit one proposal PR targeting Copy3 `main` only. Do not target or request access to Core, Copy1, Copy2, RAHM or any private resource.

## Acceptance criteria
- Message 1 identity receipt is complete and assessed; declared identity is not mislabeled as authenticated.
- Exact public snapshot version and manifest digest are recorded.
- Fork name, branch and full 40-character head SHA are provided.
- Commands, test count, exact exit codes and CI references are reproducible.
- All changes are within Copy3 writable work areas.
- The proposal PR base is Copy3 `main`; no private repo or Copy2 credential was requested or used.
- Host records unknowns and failures honestly and returns one of the three permitted task states.

## Explicit prohibitions
No project feature implementation yet; no edits to architecture, governance, policies, security controls, schemas, workflow, CODEOWNERS, scripts or contract tests; no access attempts to private Core/Copy1/Copy2/RAHM; no secrets; no merges or promotion.

## Return
Use `templates/EVIDENCE-RECEIPT-TEMPLATE.json` and include an exact source/head SHA, all changed paths, test commands/results, CI run, read-back and next action.

**Important:** This prepared mission is not issued by itself. It becomes active only as Message 2 after the owner accepts Message 1.
