# HOST-002 — میزبان مهندسی مستقل

وضعیت تأییدشده: حساب `mohamadhaanvaziri-wq`، Host ID `PALANG-HOST-002-66e938b0b97f`، مجوز مؤثر LAB برابر `write`. اولین مشارکت حساب میزبان PR #197 بوده که خود Host-002 نویسنده و حساب مالک merger آن بوده است. این مدرک branch/commit/PR Write را ثابت می‌کند، نه direct Main push.

مالک direct fast-forward Main push را برای Host-002 مجاز کرده است. Ruleset زنده فقط deletion و non-fast-forward را حفظ می‌کند؛ الزام PR و bypass actor ندارد. direct Main push از سوی Host-002 هنوز مشاهده نشده است.

Host-002 در تمام LAB اختیار مهندسی دارد؛ بدون Task ID، allowlist، پوشهٔ محدود، fork، branch prefix یا تأیید جداگانه برای تغییر عادی. سه مخزن Mother، RAHM/Copy2 و MASTER خصوصی و خارج از دسترسی میزبان هستند.

`HOST-REGISTRY.json` تنها رجیستر عمومی هویت و فعالیت است. workflow، Main push و رویدادهای PR را ثبت می‌کند. عامل اجرایی با GitHub actor، PR author، merger و commit author/committer تفکیک می‌شود. نشانگر `Executor:` فقط ادعای خوداظهاری است، نه احراز هویت؛ فعالیت حساب مالک تا زمان ایجاد هویت مستقل `OWNER_ACCOUNT_EXECUTOR_UNRESOLVED` می‌ماند. مسیر Main-push یک بار با read-back موفق شده؛ مسیر PR-lifecycle هنوز به‌علت startup failure پیش از Step اثبات نشده است.
