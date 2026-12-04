# EVT-0329 — Owner-origin authority and Palang Yaar technical delegation (sanitized mirror)

- Event ID: `EVT-0329`
- Date: 2026-12-03
- Parent: `POINT-0/GOLDEN → CURRENT-145 → sole active NEXT-051 → existing GPR`
- Existing child: `PALANG-POINT-STAR-20261202-001` / first `0.0` movement
- Connection ID: `PALANG-CONNECTION-POINT0-MAIN-TIME-PRPL-GPR-TASKENGINE-001`
- Owner and source of authority: احمد نژادحسینی
- Technical role: Palang Yaar
- Host status: no new host is admitted or required
- Model switch: one shared state, default `OFF`; production state `NOT_VERIFIED`

## Governing rule

Authority originates from the owner, احمد نژادحسینی. Palang Yaar is responsible for technical understanding, analysis, design, bounded execution, testing, follow-up, and returning results. No second owner, second root, or parallel queue is created.

## Delegated technical scope

For the existing 0.0 / NEXT-051 work, the owner delegates discretion to Palang Yaar to inspect and reconcile the four repository roles; choose the safe technical sequence; make bounded changes on authorized working branches; execute available tests; inspect CI; collect exact-SHA evidence; perform independent read-back and recovery checks; reuse existing task/PR identities; and update the living MAIN register. Ordinary in-scope technical steps do not require repeated confirmation.

This delegation does not transfer ownership, final authority, GitHub review identity, or provider-level permissions. It does not permit owner impersonation, self-approval, bypassing branch protection, changing permissions, admitting hosts, protected-branch writes to evade review, automatic promotion, or production ON activation.

## Shared GPR model

OUT and IN are two directions of one GPR connection and share one Connection ID and one ON/OFF state. OFF blocks both transfer directions and PL dispatch while allowing read-only inspection and local proposal preparation. ON is not an authorization bypass. IN returns information and evidence, never authority or automatic approval.

When an owner decision is genuinely required, the result must return in a decision-ready format with exact PR/head SHA, scope, changed files, tests/CI, independent read-back, risks, reversibility, and a pending `APPROVE / HOLD / REJECT` field. Only the owner can supply that decision.

## Four repository roles

- MAIN / Copy1: mother, canonical root and living decision register.
- MASTER: sanitized foundational reference mirror.
- Copy2 / RAHM: isolated implementation, validation, stress and recovery.
- Copy3 / Chaos Room: observation, hypotheses, adversarial analysis and bounded candidate PRs.

These are four role-bound environments under one POINT-0/GOLDEN root. No fifth repository, host authority, second bridge or parallel task queue is created.

## Source and truth boundary

The complete owner wording is preserved only in the private canonical MAIN event record. This public-safe mirror carries the governing rule and scoped operating interpretation, not the raw owner input. This event does not prove a PR merge, production Publisher Effect, persistent switch enforcement, actual four-way transfer, autonomous PL daemon, daily scheduler run, or host admission.
