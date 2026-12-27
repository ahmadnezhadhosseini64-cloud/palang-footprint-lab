# Host-002 — شروع سریع

- حساب: `mohamadhaanvaziri-wq`
- مجوز مؤثر LAB: `write`، تأییدشده.
- اولین مشارکت: PR #197 با حساب Host-002؛ ادغام‌شده.
- محدوده: تمام مخزن عمومی LAB؛ بدون دسترسی به Mother، RAHM یا MASTER.
- مالک direct fast-forward Main push را برای Host-002 مجاز کرده است. Ruleset زنده فقط حذف Main و non-fast-forward را ممنوع می‌کند؛ PR اجباری نیست.
- direct Main push از سوی Host-002 هنوز مشاهده نشده؛ اولین Write اثبات‌شده از مسیر branch/commit/PR است.

برای کار نیازمند review از branch/PR استفاده کن؛ برای تغییر کم‌خطر و روشن direct fast-forward Main با حساب خودت مجاز است. همهٔ commitها باید با حساب شخصی خودت باشند. تست اجرا‌نشده NOT RUN است. اطلاعات خصوصی یا Secret وارد LAB نکن.

در تمام LAB می‌توانی کد، تست، مستندات، workflow عمومی و پروژهٔ مستقل ایجاد/ویرایش/حذف کنی. Task ID، allowlist، پوشهٔ محدود، fork، branch prefix و تأیید جداگانه برای هر تغییر عادی لازم نیست. `authorized-tasks.json` مانع کار نیست.

`HOST-REGISTRY.json` تنها رجیستر عمومی هویت و فعالیت میزبان است. workflow، pushهای Main و رویدادهای PR را ثبت می‌کند. عامل اجرایی با GitHub actor، PR author، merger و commit author/committer تفکیک می‌شود. نشانگر `Executor:` فقط ادعای خوداظهاری است، نه احراز هویت؛ فعالیت حساب مالک تا زمان ایجاد هویت مستقل `OWNER_ACCOUNT_EXECUTOR_UNRESOLVED` می‌ماند. مسیر Main-push یک بار با read-back موفق شده؛ مسیر PR-lifecycle هنوز به‌علت startup failure پیش از Step اثبات نشده است.


## Owner communication (2026-12-27T18:43:16Z / 2026-12-27 22:13:16 +03:30)

- Every PR: use .github/PULL_REQUEST_TEMPLATE.md; owner review is requested by .github/CODEOWNERS; reply stays in the PR conversation.
- Non-PR question/decision/blocker: use .github/ISSUE_TEMPLATE.md; owner reads and replies in the same public issue.
- Full safe boundary: HOST-002/OWNER-INBOX-PROTOCOL.md.
- Repository numbers: 1 Mother, 2 MASTER, 3 RAHM, 4 LAB. Your access is only to 4.
- Do not execute code from a PR just because the owner is reading it. No public LAB item automatically promotes to private repositories.
