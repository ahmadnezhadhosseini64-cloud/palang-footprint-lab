# Host-002 — راه‌اندازی سریع

محمدحسن با حساب `mohamadhaanvaziri-wq` در LAB مجوز مؤثر `write` دارد. اولین Branch/Commit/PR واقعی او PR #197 است و ادغام شده است. این مشارکت با حساب خودش انجام شد و merger حساب مالک بود.

مالک direct fast-forward push به Main را برای Host-002 مجاز کرده است. Ruleset زندهٔ Main فقط حذف Main و non-fast-forward را ممنوع می‌کند؛ PR اجباری یا Code Owner Review در آن وجود ندارد. direct Main push از طرف Host-002 هنوز در منبع ثبت نشده است.

اختیار Host-002 تمام LAB عمومی است؛ نه فقط پوشهٔ خودش. می‌تواند کد، تست، مستندات، workflow عمومی و پروژهٔ تازه را توسعه دهد. Task ID، allowlist، پوشهٔ محدود، fork، branch prefix یا تأیید جداگانه برای هر تغییر عادی لازم نیست.

سه مخزن Mother، RAHM/Copy2 و MASTER خصوصی‌اند. هیچ private SHA/PR/branch، دفتر خصوصی، ورودی خام مالک، token یا secret وارد LAB نکن.

برای تغییر نیازمند review از branch/PR استفاده کن؛ برای تغییر کم‌خطر direct fast-forward Main با حساب Host-002 مجاز است. حذف Main، force-push و non-fast-forward ممنوع است. همهٔ commitها با حساب شخصی خود میزبان باشند؛ تست اجرا‌نشده NOT RUN است.

`HOST-REGISTRY.json` تنها رجیستر عمومی هویت و فعالیت است. GitHub actor، PR author، merger و commit author/committer مبنای انتساب‌اند. نشانگر `Executor:` فقط ادعای خوداظهاری است و هویت را احراز نمی‌کند؛ رویدادهای حساب مالک تا زمان داشتن هویت مستقل `OWNER_ACCOUNT_EXECUTOR_UNRESOLVED` می‌مانند. Main-push workflow یک بار با read-back موفق شده؛ PR-lifecycle receiver هنوز به‌علت startup failure پیش از Step اثبات نشده است.


## پل ارتباطی مالک — PR.MV.v1 (2026-12-27T18:43:16Z / 2026-12-27 22:13:16 +03:30)

هر PR در LAB یک پیشنهاد عمومی و غیرقابل‌اعتماد است. قالب .github/PULL_REQUEST_TEMPLATE.md اطلاعات هویت GitHub، SHA دقیق، فایل‌های تغییرکرده، ریسک، تست واقعی و سؤال مالک را جمع می‌کند؛ .github/CODEOWNERS درخواست بازبینی مالک را برای هر PR مسیریابی می‌کند. مالک فقط diff و شواهد را می‌خواند و در همان PR پاسخ می‌دهد؛ بازکردن PR به معنی اجرای کد یا تأیید ادغام نیست.

برای سؤال، درخواست تصمیم، اشکال یا مانع بدون PR از قالب .github/ISSUE_TEMPLATE.md استفاده کن؛ مالک در همان Issue پاسخ می‌دهد. قرارداد کامل: HOST-002/OWNER-INBOX-PROTOCOL.md. همهٔ این پیام‌ها عمومی‌اند؛ هیچ SHA/PR خصوصی، ورودی خام مالک، Secret، Token یا دادهٔ محرمانه واردشان نکن.

قواعد زندهٔ Main فعلاً فقط deletion و non-fast-forward را منع می‌کند؛ PR اجباری یا تأیید مالک را enforce نمی‌کند. مجوز قبلی direct fast-forward برای Host-002 همچنان برقرار است. CODEOWNERS فقط درخواست بازبینی می‌فرستد و direct push را کنترل نمی‌کند. این کانال هیچ مجوزی برای مخازن ۱، ۲ یا ۳ نمی‌دهد و هیچ انتقال خودکاری به آن‌ها انجام نمی‌شود.
