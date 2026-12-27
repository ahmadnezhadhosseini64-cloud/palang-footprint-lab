# Host-002 — راه‌اندازی سریع

محمدحسن با حساب `mohamadhaanvaziri-wq` در LAB مجوز مؤثر `write` دارد. اولین Branch/Commit/PR واقعی او PR #197 است و ادغام شده است. این مشارکت با حساب خودش انجام شد و merger حساب مالک بود.

مالک direct fast-forward push به Main را برای Host-002 مجاز کرده است. Ruleset زندهٔ Main فقط حذف Main و non-fast-forward را ممنوع می‌کند؛ PR اجباری یا Code Owner Review در آن وجود ندارد. direct Main push از طرف Host-002 هنوز در منبع ثبت نشده است.

اختیار Host-002 تمام LAB عمومی است؛ نه فقط پوشهٔ خودش. می‌تواند کد، تست، مستندات، workflow عمومی و پروژهٔ تازه را توسعه دهد. Task ID، allowlist، پوشهٔ محدود، fork، branch prefix یا تأیید جداگانه برای هر تغییر عادی لازم نیست.

سه مخزن Mother، RAHM/Copy2 و MASTER خصوصی‌اند. هیچ private SHA/PR/branch، دفتر خصوصی، ورودی خام مالک، token یا secret وارد LAB نکن.

برای تغییر نیازمند review از branch/PR استفاده کن؛ برای تغییر کم‌خطر direct fast-forward Main با حساب Host-002 مجاز است. حذف Main، force-push و non-fast-forward ممنوع است. همهٔ commitها با حساب شخصی خود میزبان باشند؛ تست اجرا‌نشده NOT RUN است.

`HOST-REGISTRY.json` تنها رجیستر عمومی هویت و فعالیت است. GitHub actor، PR author، merger و commit author/committer مبنای انتساب‌اند. نشانگر `Executor:` فقط ادعای خوداظهاری است و هویت را احراز نمی‌کند؛ رویدادهای حساب مالک تا زمان داشتن هویت مستقل `OWNER_ACCOUNT_EXECUTOR_UNRESOLVED` می‌مانند. Main-push workflow یک بار با read-back موفق شده؛ PR-lifecycle receiver هنوز به‌علت startup failure پیش از Step اثبات نشده است.
