# `pr.mh.v` — proposal relay format

Host 2 can submit plain text. No GitHub operation is required from the host.

Suggested message:

```text
pr.mh.v
موضوع:
ایده یا پیشنهاد:
چه مسئله‌ای را حل می‌کند:
نمونه یا خروجی مورد انتظار:
محدودیت‌ها یا نگرانی‌ها:
```

The host may leave fields blank and write naturally. Palang-Yaar will preserve the submitted text, associate it with the existing Host-2 workspace and existing Palang root/queue, then decide whether it is:
- feasible and ready for PL review;
- incomplete and needs clarification;
- conflicting with an existing architectural invariant;
- out of scope or unsafe.

Palang-Yaar—not Host 2—collects and curates any GitHub PR. A proposal does not become a code change merely because the marker is present.

## Owner relay envelope

When the owner forwards a Host-2 response to Palang-Yaar, preserve the original text and add only:
- source: Mohammad Hassan Vaziri / Host 2;
- relay date/time if known;
- whether this is a question, idea, proposal, or requested message.

Do not rewrite the host's original wording before intake. Any interpretation or normalized version must be stored separately from the original.
