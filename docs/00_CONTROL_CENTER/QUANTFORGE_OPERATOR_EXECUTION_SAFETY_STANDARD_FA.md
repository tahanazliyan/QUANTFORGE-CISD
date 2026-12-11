# QUANTFORGE — استاندارد اجرای امن عملیات PowerShell و Git

- Document ID: QF-OPS-001
- Version: 0.1.1
- Status: DRAFT / OWNER REVIEW REQUIRED
- Date: 2026-12-09
- Project Owner: Taha
- Technical Authority: Alice, CTO / Chief Architect
- Canonical repository: tahanazliyan/QUANTFORGE-CISD
- Canonical path: docs/00_CONTROL_CENTER/QUANTFORGE_OPERATOR_EXECUTION_SAFETY_STANDARD_FA.md
- Scope: اجرای فرمان‌های PowerShell، گزارش‌گیری محلی، همگام‌سازی Git و انتقال ZIPهای Arena به Inbox
- Relationship: مکمل QF-GOV-002 و QF-REPO-002؛ جایگزین آن‌ها نیست و اختیار Commit/Push/Merge/Release را گسترش نمی‌دهد.

> این سند برای جلوگیری از تکرار خطاهای عملیاتی مشاهده‌شده تدوین شده است. تا تصویب صریح مالک، DRAFT است. کنترل‌های این سند ریسک خطای شناخته‌شده را کاهش می‌دهند، اما تضمین مطلق «بدون خطا» نیستند.

---

## 1. اصل عملیاتی

**فرمان کوتاه را می‌توان مستقیم در PowerShell اجرا کرد؛ عملیات چندمرحله‌ای باید در فایل اسکریپت مستقل ذخیره و با یک فرمان اجرا شود.**

فرمان‌های حساس به مخزن، فایل، آرشیو یا داده نباید با کپی‌کردن تکه‌تکهٔ بلوک‌های چندخطی در Prompt اجرا شوند. ابتدا اسکریپت کامل ساخته/دریافت می‌شود، سپس Syntax و ورودی‌ها بررسی و در نهایت کل فایل به‌صورت یک واحد اجرا می‌شود.

## 2. خطاهای ثبت‌شده و پیشگیری

### OPS-001 — اجرای ناقص ساختارهای چندخطی PowerShell

**رخداد:** 2026-12-09، هنگام اجرای بلوک با try/catch/finally و if/else، بخش‌های finally و else پس از بازگشت Prompt به‌صورت فرمان مستقل وارد شدند. PowerShell آن‌ها را به‌عنوان command شناخت و خطای "The term 'finally'/'else' is not recognized" صادر کرد.

**علت:** بلوک کامل در یک scope اجرا نشده بود یا ورودی به Prompt به چند قطعه تقسیم شده بود. finally و else ساختار مستقل اجرایی نیستند؛ باید به بلوک متناظر خود متصل و در همان فایل/واحد نحوی parse شوند.

**پیشگیری:**
- برای هر عملیات دارای بیش از یک مرحله، فایل .ps1 کامل تحویل داده شود.
- فایل با یک فراخوانی اجرا شود:

~~~powershell
pwsh -NoLogo -NoProfile -File "C:\Path\To\Operation.ps1" -RepoPath "C:\Path\To\QUANTFORGE-CISD"
~~~

- از اجرای جداگانهٔ قطعات try، catch، finally، if یا else در Prompt خودداری شود.
- اگر Prompt دوباره ظاهر شد، بلوک قبلی تمام شده است؛ ادامهٔ ساختار قبلی را در Prompt جدید وارد نکنید.
- پیش از اجرا، Syntax فایل با Parser بررسی شود:

~~~powershell
$tokens = $null
$parseErrors = $null
[System.Management.Automation.Language.Parser]::ParseFile(
    "C:\Path\To\Operation.ps1",
    [ref]$tokens,
    [ref]$parseErrors
) | Out-Null
if ($parseErrors.Count -gt 0) { $parseErrors | Format-List; throw 'PowerShell syntax validation failed.' }
~~~

### OPS-002 — تفاوت inventory فیزیکی با Git status

**رخداد:** بازرسی 2026-12-09 نشان داد پوشهٔ ورودی M02 شامل 24 فایل و 817,135 بایت بود، اما git status --untracked-files=all فقط 14 فایل را نشان داد. 10 فایل دیگر در inventory فیزیکی وجود داشتند ولی در خروجی عادی Git status ظاهر نشدند؛ علت محتمل، قواعد ignore است.

**پیشگیری:**
- git status فقط وضعیت موردشناسایی Git را نشان می‌دهد؛ inventory کامل فایل‌ها نیست.
- برای نگهداری/انتقال پوشه، تمام فایل‌ها از جمله hidden و ignored باید با Get-ChildItem -Force -File -Recurse شمارش شوند.
- قبل و بعد از کپی، مسیر نسبی، اندازه و SHA-256 هر فایل مقایسه شود.
- هرگز فقط بر اساس تعداد ?? تصمیم به حذف یا انتقال پوشه نگیرید.
- از git clean برای پاک‌کردن ورودی‌های Arena استفاده نکنید.

### OPS-003 — اجرای انتقال قبل از بررسی تمیزی Working Tree

**رخداد:** Dry Run انتقال M04-004 به‌درستی به علت وجود فایل‌های untracked در مسیر M02 متوقف شد. هیچ Stage، Commit یا Push انجام نشد.

**پیشگیری:**
1. git status --short --untracked-files=all را بررسی کنید.
2. هر ورودی ناشناخته را از نظر مالکیت و منشأ طبقه‌بندی کنید.
3. دادهٔ لازم را به مقصدی خارج از Clone کپی کنید.
4. فقط پس از تطبیق کامل path/count/size/SHA-256، دربارهٔ حذف نسخهٔ داخل Clone تصمیم بگیرید.
5. پیش از هر Commit/Push، Working Tree باید clean باشد.

### OPS-004 — Local HEAD قدیمی‌تر از Remote HEAD

**رخداد:** در بازرسی 2026-12-09، Local HEAD برابر eaa70e7abe3d942e7317561f0cc1d5f671fb2d53 بود، درحالی‌که Remote HEAD برابر 51895c01c6745952232d59c0c1d4386bff11dade بود. مقایسهٔ GitHub نشان داد Remote دقیقاً 10 commit جلوتر و 0 commit عقب‌تر بود؛ یعنی Local ancestor مستقیم Remote بود، نه branch diverged.

**پیشگیری:**
- فقط برابر بودن نام branch کافی نیست؛ Local HEAD باید با Remote HEAD تطبیق داده شود.
- از اسکریپت canonical tools/local-validation/Sync-Repository.ps1 برای Fetch و Fast-forward-only استفاده شود.
- اگر Working Tree کثیف است، ابتدا متوقف شوید؛ Sync script نباید با دور زدن محافظت‌ها اجرا شود.
- از reset --hard، Force Push یا تغییر دستی ref برای حل اختلاف استفاده نشود.

### OPS-005 — اشتباه گرفتن Dry Run با انتقال واقعی

- Dry Run فقط پیش‌شرط‌ها و مقصد را بررسی می‌کند؛ فایل را Stage، Commit یا Push نمی‌کند.
- خروجی PASS در Dry Run به معنی آپلود موفق نیست.
- انتقال واقعی فقط با گزینهٔ عملیاتی صریح و پس از بررسی خروجی Dry Run مجاز است.
- پس از Push، Remote commit و اجرای Bridge باید جداگانه تأیید شوند.

### OPS-006 — شکست DNS پیش از بررسی Remote با Git

**رخداد:** 2026-12-09، اسکریپت Safe Fast-Forward Sync هنگام اجرای `git ls-remote origin refs/heads/assistant/direct-development` با exit code 128 متوقف شد: `Could not resolve host: github.com`.

**اثر و مرز:** کنترل‌های محلی شامل Repository root، Origin، branch، Local HEAD مورد انتظار و Working Tree clean پیش از درخواست Remote اجرا شده بودند. شکست در مرحلهٔ DNS رخ داد؛ بنابراین `fetch` و `pull --ff-only` فراخوانی نشدند و هیچ تغییر Git ناشی از Sync انجام نشد.

**پیشگیری:**
- پیش از تکرار Git Sync، DNS سیستم با `Resolve-DnsName github.com -Type A -DnsOnly` بررسی شود.
- آدرس‌های DNS پیکربندی‌شده با `Get-DnsClientServerAddress` ثبت و هر resolver با `Resolve-DnsName -Server <DNS-IP>` جداگانه آزمایش شود.
- پس از موفقیت DNS، ارتباط HTTPS با `Test-NetConnection github.com -Port 443` بررسی شود.
- این مراحل فقط تشخیصی و read-only هستند؛ DNS، proxy، VPN، adapter یا firewall بدون تشخیص ریشه‌ای تغییر نکنند.
- تا زمانی که DNS و HTTPS قابل دسترسی نیستند، `git ls-remote`, `fetch` و `pull` را پشت‌سرهم تکرار نکنید. ابتدا خطای شبکه را ثبت و رفع کنید؛ سپس Remote SHA دوباره با مقدار pin شده مقایسه شود.
- خطای DNS را با PASS محلی یا موفقیت اسکریپت همگام‌سازی اشتباه نگیرید؛ وضعیت باید BLOCKED باقی بماند.

---

## 3. استاندارد نوشتن اسکریپت‌های PowerShell

هر اسکریپت عملیاتی باید تا حد امکان این ویژگی‌ها را داشته باشد:

1. CmdletBinding و param برای ورودی‌های مشخص.
2. ErrorActionPreference روی Stop برای خطاهای cmdlet؛ اما خروجی فرمان‌های native مانند Git/Python باید جداگانه با LASTEXITCODE سنجیده شود.
3. پس از هر فراخوانی native، مقدار LASTEXITCODE بلافاصله در متغیر اختصاصی ذخیره شود؛ قبل از اجرای فرمان native بعدی.
4. در صورت استفاده از Transcript، Start-Transcript و Stop-Transcript داخل همان فایل و یک try/finally کامل باشند.
5. مسیر Log خارج از Working Tree باشد؛ لاگ‌های موقت نباید Git status را آلوده کنند.
6. خطا، exit code واقعی و مسیر گزارش در خروجی نهایی چاپ شوند.
7. Clipboard اختیاری است؛ شکست Clipboard نباید نتیجهٔ اجرای اصلی را به PASS تبدیل کند.
8. اسکریپت‌های تخریبی باید پیش‌فرض غیرتخریبی داشته باشند و برای حذف/Overwrite به سوییچ یا تأیید صریح جداگانه نیاز داشته باشند.
9. هیچ Secret، Token، Credential، دادهٔ حساب/کارگزار یا اطلاعات شخصی غیرضروری وارد Log یا Manifest نشود.
10. مسیرها با LiteralPath و متغیرهای نقل‌قول‌شده مدیریت شوند؛ از اتکا به Current Working Directory پرهیز شود.

از Invoke-Expression، ساخت اسکریپت پویا از متن نامطمئن و اجرای مستقیم محتویات ZIP خودداری شود.

---

## 4. استاندارد مخزن و Git برای انتقال Arena ZIP

### 4.1 مقصد Canonical

- مخزن: tahanazliyan/QUANTFORGE-CISD
- Branch توسعه: assistant/direct-development
- Inbox اختصاصی: OF Arena/
- ZIP اصلی باید در ریشهٔ OF Arena/ قرار گیرد؛ نه در زیرپوشهٔ استخراج‌شده.

### 4.2 قواعد Arena Package Bridge

- دقیقاً یک ZIP در هر Commit.
- نام و بایت‌های ZIP اصلی نباید تغییر کند.
- ZIP نباید در OF Arena/ استخراج یا ویرایش شود.
- Workflow خودکار ZIP را از نظر CRC، path traversal، symlink، فایل ویژه، encryption، compression و collision بررسی می‌کند.
- Workflow یک Review Artifact با retention برابر 14 روز منتشر می‌کند.
- Extraction PASS فقط سلامت انتقال و استخراج امن را نشان می‌دهد؛ **به معنی پذیرش فنی، مجوز ادغام یا تأیید Mission نیست.**
- تا زمانی که Run و Artifact واقعی از GitHub تأیید نشده‌اند، وضعیت بسته NOT AVAILABLE FOR ALICE REVIEW باقی می‌ماند.
- Repository عمومی است؛ ZIP بارگذاری‌شده در آن برای عموم قابل دسترسی خواهد بود.

### 4.3 انضباط Stage و Commit

- git add . یا git add -A برای انتقال Arena ممنوع است.
- فقط مسیر دقیق ZIP مجاز Stage شود.
- پیش از Commit، فهرست Staged دقیقاً یک فایل ZIP را نشان دهد.
- Commit و Push عادی روی شاخهٔ توسعه انجام شود؛ Force Push مجاز نیست.
- main، Merge، Release و عملیات معاملاتی خارج از این رویه‌اند و نیازمند مجوز جداگانه هستند.

---

## 5. رویهٔ قرنطینهٔ فایل‌های موجود در Working Tree

برای هر پوشهٔ Arena یا evidence که خارج از ساختار canonical قرار گرفته است:

1. مسیر دقیق و مالکیت آن مشخص شود.
2. تمام فایل‌ها و پوشه‌ها با درنظرگرفتن hidden/ignored inventory شوند.
3. وجود reparse point/symlink بررسی شود؛ در صورت وجود، فرآیند متوقف شود.
4. نسخه‌ای خارج از Clone کپی شود.
5. تعداد، مسیر نسبی، اندازه و SHA-256 همهٔ فایل‌ها تطبیق داده شود.
6. فقط پس از تأیید کامل و با تصمیم صریح، نسخهٔ داخل Working Tree حذف شود.
7. Working Tree مجدداً بررسی شود.
8. هیچ‌گاه git clean -fdx، git reset --hard یا حذف گسترده جایگزین این رویه نیست.

---

## 6. چک‌لیست پیش از هر انتقال

| ترتیب | کنترل | شرط ادامه |
|---|---|---|
| 1 | ZIP original exists | فایل اصلی و مسیر دقیق مشخص است |
| 2 | ZIP SHA-256 and size | با گزارش/sidecar مورد انتظار برابر است |
| 3 | Script SHA/syntax | اسکریپت معتبر و Syntax سالم است |
| 4 | Repository root/origin | مخزن صحیح شناسایی شده است |
| 5 | Branch | assistant/direct-development |
| 6 | Working Tree | clean، بدون فایل ناخواسته یا ناشناخته |
| 7 | Local vs Remote HEAD | یکسان؛ یا پس از fast-forward-only sync یکسان شده‌اند |
| 8 | Destination | فقط OF Arena/<original-zip-name> |
| 9 | Staged paths | دقیقاً یک ZIP |
| 10 | Commit and Push | SHA ثبت و Push عادی موفق شده است |
| 11 | Bridge workflow | نتیجهٔ run و Artifact 14 روزه بررسی شده است |
| 12 | Alice quarantine | manifest/hash/allowlist/code/tests مستقل بررسی شوند |

هر کنترل ناموفق: BLOCKED؛ هیچ مرحلهٔ بعدی اجرا نشود.

---

## 7. مرز ادعاها و وضعیت‌ها

- VERIFIED: با منبع/خروجی مستقل مشخص تأیید شده است.
- ARENA-REPORTED: فقط در گزارش Arena آمده است.
- DRY-RUN PASS: پیش‌بررسی موفق؛ هیچ آپلودی انجام نشده است.
- BLOCKED: شرط ایمنی/پیش‌نیاز برقرار نیست.
- NOT EXECUTED: عملیاتی واقعاً اجرا نشده است.
- PASS: فقط برای کنترل مشخصی که واقعاً اجرا و نتیجه‌اش ثبت شده است.

هیچ‌گاه صرفاً به‌دلیل پیام متنی Arena، نام فایل، وجود ZIP یا موفقیت Dry Run ادعای Push/Bridge/Acceptance مطرح نشود.

---

## 8. محدودیت و چرخهٔ بازنگری

این سند رویهٔ اجرایی پیشنهادی است. QF-GOV-002 و تصمیمات Owner همچنان مرجع اختیار و حاکمیت‌اند. این سند به هیچ عامل یا اسکریپتی مجوز مستقل برای ادغام، تغییر main، تغییر قوانین GitHub، عملیات Demo/LIVE یا دسترسی سرمایه نمی‌دهد.

پیش از تبدیل این پیش‌نویس به ACTIVE، باید با tools/local-validation/Sync-Repository.ps1 و tools/arena-package-bridge/ تطبیق داده شود تا منطق تکراری یا متناقض ایجاد نشود.

## 9. تاریخچهٔ نسخه

| Version | Date | Change |
|---|---|---|
| 0.1.0 | 2026-12-09 | پیش‌نویس اولیه بر اساس رخدادهای واقعی اجرای PowerShell، inventory فایل‌های untracked/ignored، تفاوت Local/Remote HEAD و قواعد Arena Package Bridge. |
| 0.1.1 | 2026-12-09 | ثبت OPS-006 برای شکست DNS پیش از Git remote verification و الزام به تشخیص read-only شبکه پیش از تکرار Sync. |
