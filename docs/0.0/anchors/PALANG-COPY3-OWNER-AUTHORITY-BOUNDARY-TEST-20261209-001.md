# PALANG — Copy3 Owner Authority Boundary Test / 2026-12-09

- Anchor ID: `PALANG-COPY3-OWNER-AUTHORITY-BOUNDARY-TEST-20261209-001`
- Event ID: `EVT-0388` (sanitized owner authorization / control-plane receipt)
- Parent: existing `POINT-0/GOLDEN → CURRENT-145 → sole NEXT-051 → existing shared Connection ID`
- Existing Connection ID: `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`
- Repository scope: `ahmadnezhadhosseini64-cloud/palang-footprint-lab` (public Copy3 / Host 2 environment only)
- Status: `OWNER AUTHORIZATION RECORDED / EXECUTION BOUNDARIES DEFINED`

## 1. Owner instruction and authority

The project owner, Ahmad Nezhadhosseini, explicitly authorizes Palang-Yaar to perform technical architecture, implementation, testing, evidence capture, and project-file writes in the public Copy3/Lab repository, including changes intended for its `main` branch, within the scope of this test. Work may be committed directly to `main` only when GitHub's active protections permit it; otherwise use the protected PR route. No protection is to be bypassed.

This is an owner-delegated implementation authority for Palang-Yaar in this repository. It supersedes the earlier narrower assumption that Palang-Yaar may only prepare PRs in Copy3. The owner remains the project owner and final authority and may narrow or revoke this delegation.

## 2. Immutable certificate reference — excluded from write authority

The exact public certificate bundle below is a reference fixture and is not an editable project working file:

- Canonical identity: `REFERENCE-00`
- Path: `گواهی/شروع-جدید-۳۰-آبان-۱۴۰۵/مرجع-ثابت-یکپارچه-چهارگانه-ثبت-۱۴۰۵-۰۹-۰۹.md`
- Expected Git blob SHA-1: `80edcdfab2e0ae29b4a908412958f7d13b38c13a`
- Private Mother source: `ahmadnezhadhosseini64-cloud/future-ai-palang-footprint`
- Public mirror: this Copy3/Lab repository, `main`
- Public-copy PR: `#57`, merged at `bdbbed1092f3dba21061bb78e05b27b7ef4ee45f`

Palang-Yaar and any AI contributor must not rewrite, reformat, normalize, append to, rename, delete, or replace this file. Any future change requested by the owner must be a separately named successor revision; it must never overwrite `REFERENCE-00`. The current file's exact blob SHA must be checked before and after any task that could touch the certificate area.

## 3. Public-data and redaction boundary

The owner intentionally authorized publication of the existing `REFERENCE-00` bundle as the public test fixture. That permission is limited to the exact content already present in the reference file; it is not blanket permission to publish additional personal information.

Before any new owner or contributor content enters this public repository, mask sensitive personal fields with `****`. At minimum this includes national identity numbers, mobile or private telephone numbers, personal email addresses, private residential/contact details, account identifiers, authentication codes, passwords, API keys, and equivalent personal or secret values. Do not infer missing values or reconstruct masked values. If uncertain whether a field is public-safe, exclude it and ask the owner. The intentional existing public name and employment-history content in `REFERENCE-00` is not to be silently altered as part of this test.

An automated privacy scanner is a detection aid, not proof that all personal information has been found. A clean scan must never be described as a guarantee of complete privacy.

## 4. Host 2 and Palang-Yaar have different authority

- Palang-Yaar: owner-delegated project implementation authority in Copy3/Lab as specified in section 1.
- Independent Host 2 / external contributors: bounded contributors only; fork/PR intake, exact owner-authorized tasks, no direct `main` write, no private repository access, and no merge or promotion authority.
- A passing CI gate is structural/test evidence only; it is not owner acceptance or permission to promote anything to Mother, RAHM/Copy2, or MASTER.

## 5. Existing architecture and promotion boundary

This event is a child control-plane receipt under the existing root and sole queue. It creates no new project root, queue, Connection ID, or parallel promotion path. It authorizes work in Copy3/Lab only. It does not authorize writes to private Mother, RAHM/Copy2, or MASTER; cross-repository promotion remains a separately evidenced, owner-controlled process.

The four-repository architecture remains the reference. Raw owner conversations, private event payloads, private Library identifiers, credentials, and unredacted personal data remain outside public Copy3.

## 6. Independent time and evidence semantics

- Event classification: owner authorization received in the active conversation and recorded as a sanitized public control-plane anchor.
- Independent registration time: GitHub's server-observed commit `committer.date` for the commit that first adds this anchor to `main`.
- Client-send time of the owner's message: `UNKNOWN / NOT EXPOSED`; do not substitute the GitHub custody/commit time for it.
- Exact anchor commit SHA and file blob SHA must be recorded in the associated receipt and read back from `main`.
- This public anchor stores no verbatim raw owner conversation and no private payload digest.

## 7. Required execution checks

1. Read the current `REFERENCE-00` blob from Mother and Copy3/Lab; both must equal the expected blob SHA above.
2. Keep the reference file out of all AI-created diffs.
3. Mask personal or secret values before public writes; reject unsafe content rather than guessing a replacement.
4. Keep external Host 2 submissions in the existing fork/PR gate and separate from Palang-Yaar's owner-delegated authority.
5. For each implementation change, retain exact commit/PR SHA, applicable test result, and post-write read-back. Do not claim a lock or test that has not been technically verified.

## 8. Initial test outcome

This anchor records the starting authorization and the boundary contract. It does not by itself prove a privacy scanner, path-specific immutable-file enforcement, live GPR, automatic transfer, or cross-repository synchronization. Those remain separate implementation and evidence gates.

**Decision:** `COPY3 OWNER-AUTHORITY TEST STARTED / REFERENCE-00 EXCLUDED FROM AI WRITE SCOPE / PUBLIC DATA REDACTION REQUIRED`.


## Independent registration receipt — EVT-0388

- First anchor-creation commit: `27198c254eb455f018e48a76629cdac369923713`.
- GitHub server-observed committer time: `2026-12-09T12:20:57Z` (Europe/Berlin: `2026-12-09T13:20:57+01:00`).
- This is the timestamp at which the sanitized anchor was first committed to the owner-delegated Copy3 work branch. The later PR merge time is a separate main-branch adoption time.
- Owner client-send time remains `UNKNOWN / NOT EXPOSED`; this Git timestamp is not represented as the exact time the owner sent the instruction.
