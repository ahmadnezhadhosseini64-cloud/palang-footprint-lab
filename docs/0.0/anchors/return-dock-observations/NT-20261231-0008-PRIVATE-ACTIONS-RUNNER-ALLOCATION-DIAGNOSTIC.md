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
