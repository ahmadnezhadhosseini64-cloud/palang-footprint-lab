# 0.0 Engineering Point — Daily Engine / Quota / Runner

- Shared point ID: `PALANG-0.0-DAILY-ENGINE-QUOTA-RUNNER-20261212-001`
- Parent root: `PALANG-ROOT-COMMON-OWNER-PL-BIRTH-20261202-001`
- Canonical chain: `POINT-0/GOLDEN → CURRENT-145 → NEXT-051 → POINT-ESKAN`
- Connection: `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`
- Existing mission: `GOLDEN-0.0-UNIVERSAL-DELIVERY-20261203-001`
- Existing task: `INTAKE-OWNER-DAILY-ENGINE-AUDIT-20261205-001`
- Repository role: **LAB**
- Repository-local registration event: `PALANG-LAB-0.0-ENGINE-QUOTA-RUNNER-POINT-20261212-001`
- Registration capture UTC: `2026-12-12T17:24:33.479492Z`
- Matching Asia/Tehran capture: `2026-12-12T20:54:33.479492+03:30`
- Source-message/client-send time: `NOT_EXPOSED`; registration capture is not source-send time.
- Append-only policy: true. Corrections are additive and never rewrite historical schedule records.

## Owner-corrected phase cycle

The owner's latest instruction confirms **C = 22:59 Asia/Tehran**. This supersedes older root/schedule snapshots that stated C = 16:00. The historical records remain unchanged.

| Phase | Daily target (Tehran) | One-task responsibility |
|---|---:|---|
| C | 22:59 | Independently read back B, run C gate, register outcome and pass handoff |
| A | 00:01 next day | Reconcile C, verify existing compensation, prepare the same task |
| B | 06:00 | Bounded implementation and exact-source validation |

The existing C automation has been updated and remains enabled. It is a flexible daily schedule target; exact execution time is established only by the actual run receipt, not by the configured target alone. No additional automation or parallel task is created.

## Daily validation capacity

The existing A/B/C entry points carry one six-pack daily validation plan, two core packs per phase. Optional expansion to nine packs is allowed only within those same three entry points and only when capacity/evidence supports it. The packs are validation scopes, not tasks, compensation units, or scheduler slots.

1. A — anchor-event contract.
2. A — compensation inventory.
3. B — task-engine regression.
4. B — daily-mission model.
5. C — clean-workspace replay.
6. C — four-repository role-safe parity.

Optional scopes: intake replay/idempotency (A), read-only runner-bootstrap state (B), and delivery/ACK/GPR separation (C).

## Compensation and quota invariants

- Only an existing source-backed OPEN obligation linked to the exact existing task and sole queue can be considered.
- The current verified candidate is the A-role compensation only; it remains OPEN / quota count zero / UNUSED until production proof qualifies.
- C's unverified historical obligation is not dispatchable. Historical USED records stay historical. Other-queue obligations are excluded.
- Six or nine test packs never create or consume compensation quota.
- A scheduler completion, simulation, synthetic LAB PASS, PR merge, or documentation write cannot by itself mark quota USED.
- Quota use requires a live Actions API snapshot for the exact run, exact source/test SHA, successful executed steps, complete normal and clean-snapshot suites, a genuine execution RESULT, durable private receipt, and independent read-back.

## Engineering baseline and missing integration

The shared design separates four responsibilities:

1. **Task engine:** creates the plan and evaluates evidence/compensation eligibility.
2. **Task lifecycle:** governs OPEN → READY → CLAIMED → RUNNING → terminal task state and keeps delivery/ACK separate.
3. **Task executor:** executes only an explicitly allowlisted bounded action; it must not execute arbitrary owner text or shell instructions.
4. **Quota/receipt gate:** counts a unit only after live source/test proof and durable read-back.

The remaining integration gap is the bounded worker bridge that takes an eligible pack from the plan, claims the one existing task through the lifecycle, calls only an allowlisted executor action, writes a genuine RESULT, and then permits the evidence gate to evaluate quota. A read-model dispatch plan is not a live dispatch or a quota-consuming worker.

## Current proof boundary

- The private implementation candidate remains separate from the shared-root proposal. It must not be merged or treated as live until exact-head private CI actually allocates a runner and executes real steps.
- Runner bootstrap failures before the first step are `BLOCKED_PRE_STEP / NOT_RUN`, not Python test failures and not PASS.
- Public LAB tests prove only the sanitized synthetic model. They do not prove private RAHM execution, quota consumption, delivery, ACK, or GPR.
- GPR remains OFF / NOT VERIFIED. Delivery, receiver ACK and owner ACK remain separate proof gates.
- No new root, task, queue, ledger family, compensation ID, or automation is created by this point.

## Acceptance path

The single NEXT-051 continuation is: exact source → bounded task claim → actual runner steps → normal suite → clean-snapshot suite → genuine RESULT → private append-only receipt → independent read-back → quota evaluation → separate delivery/ACK gates.

Status labels remain distinct: **انجام‌شده با مدرک**, **شدنی و در صف اجرا**, **وابسته به اقدام بیرونی**.

## LAB public synthetic-only interpretation

This repository contains only synthetic fixtures and public-safe tests. It contains no real owner text, live private task or compensation identifiers, RAHM event payloads, private comments, credentials, or production adapter source.

- C22:59 model alignment is already merged by [LAB PR #79](https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint-lab/pull/79).
- Merge commit: `375322b3fff38bc2071ccec9adc2fcf107764ee3`.
- Exact tested source: `7952f8bed3e2c601df1e93f4813f0166b93b310b`.
- Model checks verify A00:01 / B06:00 / C22:59 and same-task handoff; tests are synthetic only.
- Previously reported hosted regression: 54 tests normal and the same 54 tests from a clean source snapshot; runner probe passed. This is not private RAHM execution, quota, delivery, ACK, or GPR proof.

LAB is the synthetic model/parity lane only. No private source code or real event IDs are added in this point.
