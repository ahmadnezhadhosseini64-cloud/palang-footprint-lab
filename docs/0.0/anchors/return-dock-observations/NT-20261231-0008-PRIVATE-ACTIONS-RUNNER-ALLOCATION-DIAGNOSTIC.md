# NT-20261231-0008 — Public-safe Actions availability observation

Fixed root: `PALANG-GOLDEN-FLOURISHING-OWNER-RETURN-DOCK-20261217-003`. Sole queue: `NEXT-051`. Canonical chain unchanged.

Observation time: 2026-12-31T07:15:17+03:30 / 2026-12-31T03:45:17Z (application time, not cryptographic TSA).

The four Main heads were independently read at this observation:
- Mother: `8f2b7656696473dd6a8ceea2c3e7b0eb11262d11`
- RAHM: `d8c860ae1703360db275a24b4e5a0ff4d632b94f`
- MASTER: `e9afc121cd0b53c8006482e5841ab17fdc4db2ee`
- LAB: `a573e619d1ca00d985f6d5057a62fa016e4c5ed6`

LAB Main hosted-runner probe passed all three steps and allocated an ubuntu-latest runner. This is proof of LAB's public runner allocation only.

Private Mother/RAHM have a separately documented pre-step Actions startup symptom; private run IDs, source data and implementation details are intentionally excluded from this public mirror. Root cause remains unknown; no billing inference or global-outage claim.

No private CL tests are claimed to have run. No secrets, credentials, ledger rows, private payloads, or workflow/runtime changes are included. Same fixed Return Dock and sole NEXT-051.


## Post-merge readback — public-runner control — 2026-12-31T07:18:27+03:30 / 2026-12-31T03:48:27Z

- LAB PR #299 merged to Main `a9af6e3a70ef0a71ad97e065138d9de9d923e6b5`.
- Runner probe job `163760456052` passed with runner ID `1000099101`; Host 2 public safety scan job `163760455860` passed with runner ID `1000099100`. All visible steps passed.
- Private Mother, RAHM and MASTER have separately recorded pre-step hosted-runner allocation failures. Their run IDs and private details remain excluded from this public mirror. Root cause remains unknown; no billing inference or global-outage claim.
- No private CL tests are claimed to have run. No secrets, credentials, ledger rows, private payloads, or workflow/runtime changes are included.


## NT-0008 follow-up — public adapter CI closure

Observation boundary: 2026-12-31T04:06:57Z UTC / 2026-12-31T07:36:57+03:30 Tehran; application time derived from completed public GitHub job logs, not a cryptographic TSA.

- Public LAB PR #301 merged as `6787f52c7ae20aa48c17388dd28b4d666e8f8716`; current LAB Main independently read back at that SHA.
- PR #301 strengthened the immutable-SHA fixture test and added a package-import regression for the live Main checker. Both existing adapter workflows now also expose `workflow_dispatch` for future manual checks.
- Exact PR-head and post-merge Main evidence: public LAB adapter suite 15/15 plus clean archive 15/15; live current-Main snapshot PASS; synthetic private-source fixture suite 9/9 plus clean archive 9/9; Host 2 Admission Gate 28 tests PASS; safety scan and Runner Probe PASS. Runs: PR `52898672138`, `52898672119`, `52898672101`, `52898672265`; Main `52898758314`, `52898758123`, `52898758153`.
- Earlier public failures are classified: a stale fake transport in the immutable-Main-movement test; script-style invocation of a package module; and an old safety-scan failure caused by a prohibited public credential consumer that was subsequently removed. The relevant current Main adapter workflows now pass.
- These are public LAB/synthetic fixture results only. No private Mother/RAHM source, ledger, token, key, Secret, or live A/B/C execution is involved. No private CL health claim is made.
- Private Mother/RAHM runner diagnostics remain in the private records; root cause is unknown and no billing inference is mirrored here.
- No secrets, private payloads, ledger rows, or credentials are included. Same fixed Return Dock and sole NEXT-051.


## NT-0008 final four-Main reconciliation

Observation boundary: 2026-12-31T04:11:25Z UTC / 2026-12-31T07:41:25+03:30 Tehran; application readback, not a cryptographic TSA.

- Mother Main: `becab4d514de12e603555f48d95376923e2dcfa4`
- RAHM Main: `5b9d580d565e3486b7a35c85dc94838d2c202984`
- MASTER Main: `555447caa9739c6cb7df2ddcacae27b0e2f3031e`
- LAB Main: `dd5e8c89da80bbb307179ba3a97e9976be1482cd`

- Public LAB PR #301 is merged and exact-head/post-merge adapter and fixture tests passed. These are public/synthetic results only.
- Private RAHM PR #293 remains OPEN/DRAFT/UNMERGED; its exact-head tests did not execute because the hosted jobs failed before runner allocation. Full private details remain in Mother/RAHM records. Root cause remains unknown; no billing inference or private CL health claim is mirrored.
- Same fixed Return Dock and sole NEXT-051; no new root, queue, task, ledger, EVT or event family. No private payloads, secrets, credentials or keys included.
