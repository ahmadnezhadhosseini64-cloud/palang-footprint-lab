# Copy2 delivery-gate portable regression snapshot

This folder is a public, synthetic-only test lane for the private Copy2 candidate.

- Candidate source commit (private Copy2): `04f6949016c0c7b9f49c435f9005bf54b7155d92`
- The three core custody/delivery runtime files listed in `source-blob-manifest.json` are byte-identical to their source Git blob IDs. The workflow verifies this using `git hash-object` before running tests. Supporting task-engine/adapter files use a synthetic public locator in place of the private Copy2 repository path; their logic is unchanged.
- The adapter and test harness contain fake in-memory GitHub requests only. Private repository locator strings are replaced with a synthetic Lab fixture locator.
- No real owner input/output text, raw interaction events, private ledger comments, tokens or credentials are included.

The public workflow runs:
1. exact core-file blob verification against the private candidate's recorded blob IDs;
2. Python bytecode compilation;
3. `test_goal_interaction_worker`, `test_goal_interaction_runtime` and `test_reference_custody_runtime` with fake in-memory persistence.

A PASS proves these exact source files pass the included portable regression suite in the public Lab runner. It does **not** prove that the private GitHub Actions runner allocated, that a live ChatGPT-app transport adapter exists, or that a user-visible delivery/ACK occurred. GPR remains OFF.
