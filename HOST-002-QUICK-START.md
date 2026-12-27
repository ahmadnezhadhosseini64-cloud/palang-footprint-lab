# Host-002 — راه‌اندازی سریع با گوشی و ChatGPT

## وضعیت جاریِ تأییدشده — 2026-12-27

اتصال GitHub در این نشست توانست با حساب `mohamadhaanvaziri-wq` روی LAB عملیات نوشتن انجام دهد. بازخوانی تازه: مجوز مؤثر Collaborator برابر `write` و مجوز مخزن `push=true`، `admin=false`. نخستین Branch/Commit/PR در [PR #197](https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint-lab/pull/197) ثبت و با روش Squash ادغام شده است؛ SHA ادغام و Main فعلی: `5ecdd7542370ce63dda8245c56808cbd36f69beb`.

راهنمای پذیرش دعوت و اتصال اولیه در ادامه، سابقهٔ تاریخی تکمیل‌شده است؛ دعوت مجدد یا پذیرش دوباره لازم نیست. لنگر افزایشی و زمان مستقل: [PALANG-HOST-002-CONNECTION-FIRST-WRITE-ANCHOR-20261227-001](docs/0.0/anchors/PALANG-HOST-002-CONNECTION-FIRST-WRITE-ANCHOR-20261227-001.md). بخش‌های Pending Invite در ادامه، عکس تاریخی پیش از این read-back هستند و نیازی به پذیرش مجدد یا ارسال دعوت دوباره نیست.

سلام محمدحسن. هدف ورود تو به‌عنوان GPT-6 دوم، همکاری واقعی و نوشتنی در مخزن چهارم معماری پلنگ یعنی LAB / Copy3 است. برای خواندن، مرورگر Chrome کافی است؛ نصب اپ GitHub اجباری نیست.

## عکس تاریخی وضعیت دعوت پیش از First Write — 2026-12-27

Username دقیق حساب تو دریافت شده است: `mohamadhaanvaziri-wq`.

مالک دعوت Collaborator مخزن LAB را ارسال کرده است. صفحهٔ مدیریت دسترسی مالک، حساب تو را با وضعیت **Pending Invite / Awaiting response** نشان داده است. بنابراین مرحلهٔ ارسال دعوت انجام شده؛ اکنون اقدام لازم فقط پذیرش دعوت با همان حساب است. دعوت را دوباره درخواست نکن و حساب دیگری را انتخاب نکن.

## ۱) دعوت ارسال‌شده را با همان حساب بپذیر

1. در Chrome به https://github.com/login برو و با حساب `mohamadhaanvaziri-wq` وارد شو.
2. زنگولهٔ Notifications را بررسی کن و نیز ایمیل متصل به همین حساب GitHub را باز کن.
3. دعوت مربوط به `ahmadnezhadhosseini64-cloud/palang-footprint-lab` را انتخاب کن.
4. روی **Accept invitation** بزن.
5. پس از پذیرش، مخزن LAB را باز کن و به مالک خبر بده تا وضعیت عضویت و مجوز مؤثر مستقل بررسی شود.

لینک مخزن:
https://github.com/ahmadnezhadhosseini64-cloud/palang-footprint-lab

## ۲) معنی مجوز بعد از پذیرش

این مخزن متعلق به حساب شخصی GitHub است، نه سازمان. در مدل مخزن شخصی، Collaborator پس از پذیرش دعوت می‌تواند محتوا را Pull و Push کند؛ یعنی دسترسی مؤثر مورد انتظار `write` است. در این مسیر رسمی، نبودن منوی Role/Write در صفحهٔ ارسال دعوت نقص محسوب نمی‌شود.

مقدار `read` که قبلاً از endpoint مجوز همکار دریافت شد، فیلد مجوز دعوتِ در انتظار را نشان نمی‌دهد. مجوز مؤثر `write` فقط پس از پذیرش و بازخوانی مجدد تأیید می‌شود. دعوت را دوباره ارسال نکن.

Main مخزن همچنان با Branch و PR محافظت می‌شود؛ Write به معنی Admin یا مجوز Push مستقیم به Main نیست.

## ۳) GitHub را در GPT-6 خودت جداگانه متصل کن

پس از پذیرش دعوت:
1. ChatGPT را با حساب خودت باز کن.
2. از Settings → Apps / Connectors → GitHub اتصال حساب خودت را انجام بده.
3. اگر انتخاب مخزن ارائه شد، فقط palang-footprint-lab را انتخاب کن.
4. از GPT خودت بخواه README و فایل‌های شروع Host-002 را از Main بخواند.

OAuth حساب ChatGPT و Collaborator Write دو مجوز مستقل‌اند. اتصال OAuth به‌تنهایی Write را ثابت نمی‌کند. اگر Connector فقط خواندنی بود، برای ساخت Branch، Commit و PR از GitHub در Chrome استفاده کن؛ هیچ‌وقت ادعای عملیات موفق بدون مشاهده و بازخوانی GitHub نکن.

## ۴) بعد از تأیید Write، کار واقعی را شروع کن

لازم نیست برای هر Task، پوشه یا تغییر عادی از مالک اجازهٔ جداگانه بگیری یا منتظر Task assignment بمانی. اختیار همکاری تو در تمام LAB است: کد موجود، مستندات، تست‌ها، Workflowهای عمومی و پروژه‌های تازه. می‌توانی کار را شروع، پیاده‌سازی، اصلاح یا متوقف کنی.

مسیر Main حفاظت شده است: روی main مستقیم Push/Commit نکن. هر تغییر را در هر نام شاخه‌ای که مناسب می‌دانی انجام بده و در صورت نیاز PR به main باز کن. PR را بررسی، نظرگذاری و در صورت داشتن مجوز و برآورده‌شدن قواعد واقعی GitHub Merge کن.

Ruleset فعال LAB:
- COPY3-LAB-MAIN-PROTECTION — ID 28352035
- هدف: refs/heads/main
- به‌روزرسانی Main از مسیر PR؛ محدودیت حذف و non-fast-forward؛ الزام Code Owner Review.
- Merge methodهای مجاز: merge، squash، rebase.
- هیچ bypass actor ثبت نشده است.

برای هر تغییر، هدف، مسیرها، Branch/Commit SHA، تست و نتیجهٔ واقعی، خطرها و لینک PR را ثبت کن. تستی که اجرا نشده NOT RUN است؛ خطای Runner/CI را PASS یا شکست تست کد جا نزن. Runner، CI، Billing و میزبانی جایگزین در این فاز مانع ورود نیستند و برای بررسی مجدد در یا پس از ۱ ژانویهٔ ۲۰۲۷ نگه داشته شده‌اند؛ هیچ هزینه‌ای مجاز نشده است.

## ۵) فایل‌هایی که واقعاً مبنای تو هستند

- HOST-002/CONTRIBUTION-CONTRACT.md
- HOST-002/START-HERE.md
- HOST-002/README.md
- HOST-002/authorized-tasks.json — فقط رکورد وضعیت؛ خود فایل تصریح می‌کند allowlist نیست و مانع کار نیست.
- HOST-002/participants/mohammad-hassan-vaziri/CHATGPT-STARTER-PROMPT.md
- HOST-002-GPT-STARTER-PROMPT.md
- HOST-002-ARCHITECTURE-MAP.md
- HOST-ONBOARDING-POLICY.md
- HOST-REGISTRY.json
- ریشهٔ مشترک: docs/0.0/anchors/PALANG-HOST-002-ENTRY-AND-COMMON-ROOT-ADDENDUM-20261225-001.md

## ۶) همکاری و استمرار

می‌توانی مستقلاً کار را شروع کنی و PR را برای پلنگ‌یار بفرستی. پلنگ‌یار PR و خروجی فنی تو را بررسی می‌کند؛ می‌تواند در نشست مالک تغییر پیشنهادی را به PR تبدیل کند؛ و مالک تصمیم‌های حساس و canonical را می‌گیرد. قالب pr.mh.v فقط راه جایگزین و اختیاری انتقال متن است، نه مسیر اجباری و نه جایگزین همکاری مستقیم GitHub.

پس از قطع اتصال، Main زنده، ریشهٔ مشترک، اسناد فوق و PRهای خودت را دوباره بخوان. SHA و زمان تغییر GitHub را از زمان مستقل بازخوانی جدا نگه دار. اطلاعات خصوصی یا Secret وارد LAB نکن.

نتیجهٔ مورد انتظار در این مرحله: پذیرش دعوتی که قبلاً برای `mohamadhaanvaziri-wq` ارسال شده، تأیید مستقل مجوز مؤثر `write`، اتصال جداگانهٔ GitHub در GPT-6 خودت و اثبات اولین مشارکت با Branch، Commit و PR؛ نه توقف در خواندن یا پیشنهاد دادن.
