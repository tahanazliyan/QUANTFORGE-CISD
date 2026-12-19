# QUANTFORGE — استاندارد بهداشت، ساختار و نگهداشت مخزن

- Document ID / Policy ID: QF-REPO-002
- Version: 0.1.0
- Status: DRAFT / OWNER APPROVAL REQUIRED
- Date: 2026-11-28
- Project Owner: Taha
- Technical Authority: Alice, CTO / Chief Architect
- Canonical repository: `tahanazliyan/QUANTFORGE-CISD`
- Canonical path: `docs/00_CONTROL_CENTER/QUANTFORGE_REPOSITORY_HYGIENE_STANDARD_FA.md`
- Scope: Repository structure, documentation lifecycle, source quality, dependency hygiene, evidence and maintainability
- Relationship: Supplementary to QF-GOV-002, Product Master, System Architecture and Development & Validation Governance; it does not supersede them.

> **وضعیت تصویب:** این سند بنا به درخواست مالک تهیه شده، اما تا زمان تأیید صریح مالک، پیش‌نویس است و نباید به‌عنوان قانون مصوب یا معیار رد خودکار تغییرات استفاده شود.

---

## 1. هدف و اصل حاکم

هدف QF-REPO-002 حفظ کیفیت مخزن در طول رشد QUANTFORGE است؛ به‌گونه‌ای که ساختار، اسناد، کد، ابزارها و شواهد با افزایش قابلیت‌ها دچار آشفتگی، تکثیر، پیچیدگی پنهان یا بدهی نگهداشت نشوند.

**اصل حاکم: هر تغییر باید کیفیت کل مخزن را حفظ یا بهبود دهد؛ نه اینکه صرفاً قابلیت جدیدی اضافه کند.**

معیار کیفیت فقط «کارکردن» نیست. هر تغییر باید از نظر جایگاه معماری، مالکیت معنایی، خوانایی، آزمون‌پذیری، امنیت، provenance و هزینه نگهداشت قابل دفاع باشد.

## 2. اصول الزام‌آور پیشنهادی

### R-01 — یک مفهوم، یک مرجع canonical

- برای هر مفهوم، تصمیم، قرارداد، معماری یا دامنه فقط یک سند مالک معنایی وجود داشته باشد.
- README، Knowledge Index، File Catalog و Handoff نقش ناوبری/موجودی/وضعیت دارند و نباید محتوای normative اسناد اصلی را کپی کنند.
- قبل از ایجاد فایل جدید، فایل و مؤلفهٔ موجود جست‌وجو شود؛ توسعهٔ موازی یا موتور اعتبارسنجی تکراری بدون توجیه معماری ممنوع است.
- هر سند canonical باید مالک، دامنه، وضعیت، نسخه و مسیر مرجع روشن داشته باشد.

### R-02 — ساختار مبتنی بر دامنه، نه شخص یا تاریخ

- فایل‌ها در مسیر مالکیت معنایی خود قرار گیرند؛ نه در پوشه‌های موقت، پوشهٔ شخصی نویسنده یا ساختارهای مبتنی بر تاریخ.
- ایجاد پوشهٔ جدید فقط وقتی مجاز باشد که حداقل یک خانوادهٔ پایدار از فایل‌ها یا مرز مسئولیت واقعی وجود داشته باشد.
- ساختار موجود بی‌دلیل جابه‌جا نشود؛ هر جابه‌جایی باید دلیل، نگاشت مسیرهای قدیمی، بررسی لینک‌ها و اثر بر مصرف‌کنندگان را داشته باشد.
- ریشهٔ مخزن برای README، نقطه ورود و فایل‌های پیکربندی واقعاً سراسری باقی بماند؛ اسناد دامنه‌ای و گزارش‌ها به مسیر canonical خود منتقل شوند.

### R-03 — نام‌گذاری و فرادادهٔ سازگار

- نام فایل باید از موضوع و نقش آن قابل تشخیص باشد؛ از نام‌های مبهم مانند `final2`, `newest`, `temp`, `misc` و `copy` اجتناب شود.
- قراردادهای نام‌گذاری موجود حفظ شوند: اسناد canonical با الگوی فعلی مخزن، Python با `snake_case` و ابزارهای PowerShell با الگوی تثبیت‌شدهٔ همان خانواده.
- شناسهٔ پایدار، نسخه و وضعیت در اسناد canonical درج شود.
- تغییر نسخه فقط برای تغییر محتوای واقعی سند انجام شود؛ تغییرات کوچک ناوبری یا snapshot به‌تنهایی نباید باعث نسخه‌سازی بی‌دلیل اسناد نامرتبط شوند.

### R-04 — چرخهٔ عمر اسناد و فایل‌ها

هر سند در یکی از وضعیت‌های روشن قرار گیرد:

- `DRAFT` — در حال تدوین؛ هنوز مرجع الزام‌آور نیست.
- `ACTIVE` یا `APPROVED` — مرجع جاری در دامنهٔ تعریف‌شده.
- `HISTORICAL` — حفظ‌شده برای فهم سابقه و منشأ.
- `SUPERSEDED` — با سند یا تصمیم مشخص دیگری جایگزین شده است.
- `ARCHIVED` — از چرخهٔ فعال خارج شده، اما برای traceability نگهداری می‌شود.

قواعد:
- سند قدیمی به‌صورت خاموش حذف یا طوری بازنویسی نشود که تاریخچهٔ تصمیم را تحریف کند.
- سند superseded باید به جایگزین canonical اشاره کند.
- «قدیمی بودن» به‌تنهایی دلیل حذف نیست؛ حذف نیازمند بررسی ارجاعات، مصرف‌کنندگان، شواهد و تأیید دامنهٔ مربوط است.

### R-05 — تغییر کوچک، متمرکز و قابل‌ردیابی

- هر بستهٔ تغییر باید یک هدف اصلی، دامنهٔ روشن و معیار پذیرش قابل بررسی داشته باشد.
- تغییرات عملکردی، بازآرایی گسترده و اصلاحات صرفاً ظاهری تا حد امکان از هم جدا شوند.
- اصلاحات کوچک مرتبط در همان دامنه قابل تجمیع‌اند؛ اما بازنویسی انبوه، قالب‌بندی کل مخزن یا جابه‌جایی گسترده نباید با تغییر عملکردی مخلوط شود.
- فایل جدید فقط وقتی اضافه شود که مسئولیت واقعی و مصرف‌کنندهٔ مشخص داشته باشد.
- پاک‌سازی مجاز در محدودهٔ تغییر جاری انجام شود؛ refactorهای نامرتبط به backlog مستند منتقل شوند.

### R-06 — کنترل مصنوعات و داده‌ها

موارد زیر به‌صورت پیش‌فرض نباید در Git ثبت شوند:

- محیط‌های مجازی، cache، فایل‌های موقت، خروجی build، پوشه‌های IDE و لاگ‌های اجرای محلی؛
- مدل‌های باینری، datasetهای حجیم یا خام، خروجی بک‌تست حجیم و بسته‌های اجرایی؛
- داده‌های حساب، کارگزار، سرمایه، اطلاعات هویتی، credential و محتوای خام مکالمات خصوصی.

استثنا فقط با نیاز مستند، طبقه‌بندی داده، روش نگهداری، اندازه/نسخه و تأیید مالک مجاز است. شواهد بزرگ و داده‌های خام به‌طور پیش‌فرض خارج از working tree نگهداری شوند؛ Git فقط manifest و metadata پالایش‌شده و قابل انتشار را دریافت کند.

### R-07 — مدیریت وابستگی و زنجیرهٔ تأمین

پیش از افزودن dependency:

1. وجود قابلیت مشابه در استاندارد کتابخانه، ابزار یا dependency فعلی بررسی شود.
2. دلیل نیاز، سطح دسترسی، هزینهٔ نگهداشت و جایگزین‌ها ثبت شود.
3. license و سازگاری با معماری/سیستم‌عامل بررسی شود.
4. نسخه‌ها و روش نصب بازتولیدپذیر باشند؛ در صورت وجود package manager مناسب، lockfile نگهداری شود.
5. به‌روزرسانی امنیتی و وضعیت آسیب‌پذیری‌ها در چرخهٔ نگهداشت بررسی شود.

افزودن framework یا dependency صرفاً برای کاهش چند خط کد، ایجاد abstraction عمومیِ بدون مصرف‌کننده یا معرفی سرویس/زیرساخت توزیع‌شده بدون نیاز اثبات‌شده مجاز نیست.

### R-08 — آزمون و اعتبارسنجی متناسب با تغییر

- کد و تست مرتبط تا حد امکان در یک بستهٔ تغییر ارائه شوند.
- تغییر اسناد: لینک‌های محلی، anchorها، JSON و ارجاعات مربوط بررسی شوند.
- تغییر Python: تست واحد/یکپارچه و پس از تثبیت runtime، lint/format/type/security checks متناسب اجرا شوند.
- تغییر PowerShell: syntax و رفتار واقعی در محیط پشتیبانی‌شده و در صورت نیاز تحلیل‌گر ایستا بررسی شود.
- تغییر MQL5: compile و تست‌های دامنه‌ای فقط وقتی کد و محیط واقعی فراهم است؛ عدم اجرای تست نباید PASS تلقی شود.
- CI باید روی SHA دقیق همان commit خوانده شود. نتیجهٔ commit قبلی، جایگزین Check جدید نیست.
- محدودهٔ تست باید صادقانه گزارش شود؛ Repository Quality CI به‌تنهایی اعتبار استراتژی، امنیت کامل یا رفتار runtime را اثبات نمی‌کند.

### R-09 — امنیت و مرز اعتماد

- هیچ Password، PAT، API Key، SSH Key، Broker Credential، Session Cookie یا Secret در مخزن، لاگ یا artifact ثبت نشود.
- محتوای Arena ZIP، خروجی وب و فایل‌های خارجی untrusted است؛ قرنطینه، بررسی manifest/hash/path/size و بازبینی Alice پیش از ادغام لازم است.
- هیچ script، binary، macro یا دستور دریافتی به‌طور خودکار اجرا نشود.
- فایل‌های حساس و تصمیمات owner-reserved بدون مجوز صریح مالک تغییر نکنند.
- محدودیت فعلی Branch Protection/Rulesets همچنان طبق disposition مالک ثبت می‌شود؛ این سند آن محدودیت را به‌عنوان کنترل فنی فعال یا PASS معرفی نمی‌کند.

### R-10 — انضباط معماری و کنترل پیچیدگی

- معماری جاری Local-first Modular Monolith و مرزهای ports-and-adapters مبنا باقی بمانند.
- GUI، strategy semantics، persistence، risk policy و platform adapter مسئولیت‌های مستقل داشته باشند.
- abstraction فقط وقتی اضافه شود که مسئلهٔ واقعی، مرز دامنه یا مصرف‌کنندهٔ مشخص داشته باشد.
- از speculative features، microservices زودهنگام، generic frameworkهای بی‌مصرف و duplication منطق دامنه در UI جلوگیری شود.
- هدف refactor «زیباتر شدن diff» نیست؛ باید خوانایی، تست‌پذیری، جداسازی مسئولیت یا حذف ریسک نگهداشت را بهبود دهد.

### R-11 — ثبت بدهی نگهداشت و استثناها

- هر نقص شناخته‌شده‌ای که عمداً در بستهٔ جاری حل نمی‌شود، با شرح، اثر، اولویت و محل پیگیری ثبت شود.
- استثنا باید محدود، دلیل‌دار، دارای مالک و در صورت امکان دارای شرط پایان باشد.
- TODO بدون زمینه و مالک یا بدهی مبهم دائمی ساخته نشود.
- خطای CI یا اعتبارسنجی نباید با خاموش‌کردن کنترل، حذف تست یا کاهش scope گزارش‌شده پنهان شود.

### R-12 — بازبینی دوره‌ای متناسب

- **در پایان هر بسته:** بررسی diff، فایل‌های جدید/حذف‌شده، لینک‌ها، تست‌ها، metadata و artifactهای ناخواسته.
- **ماهانه:** مرور وضعیت اسناد ACTIVE/DRAFT/SUPERSEDED، dependencyها، هشدارهای امنیتی و خطاهای CI.
- **فصلی یا پس از تغییر معماری عمده:** مرور ساختار پوشه‌ها، مالکیت canonical، تکرار مسئولیت‌ها، اندازه و مسیر رشد.
- این cadence برای کشف drift است؛ مجوز بازآرایی انبوه یا تولید گزارش‌های غیرضروری نیست.

## 3. دروازهٔ پذیرش هر تغییر

پیش از ادغام هر بسته، این کنترل‌ها بررسی شوند:

| Gate | پرسش پذیرش | نتیجهٔ مورد انتظار |
|---|---|---|
| G-01 Scope | آیا هدف و مسیرهای تغییر روشن‌اند؟ | دامنهٔ محدود و قابل توضیح |
| G-02 Ownership | آیا هر فایل در مسیر و مالک معنایی صحیح است؟ | بدون مالکیت مبهم یا مرجع تکراری |
| G-03 Reuse | آیا قابلیت موجود پیش از ایجاد مجدد بررسی شده است؟ | بدون duplication غیرضروری |
| G-04 Quality | تست/اعتبارسنجی متناسب اجرا شده است؟ | نتیجهٔ دقیق روی SHA تغییر |
| G-05 Documentation | آیا اسناد و فهرست‌های وابسته به‌روزند؟ | traceability حفظ شده |
| G-06 Security | آیا secrets/data/artifacts و untrusted input کنترل شده‌اند؟ | هیچ افشای ناخواسته یا اجرای خودکار |
| G-07 Maintainability | آیا پیچیدگی و هزینهٔ آینده قابل توجیه است؟ | کیفیت کل مخزن کاهش نیافته |
| G-08 Evidence | آیا نتیجه، limitation و وضعیت واقعی ثبت شده‌اند؟ | بدون PASS یا VERIFIED بی‌مدرک |

## 4. سطح بلوغ کنترل‌های خودکار

| سطح | کنترل | وضعیت فعلی / شرط فعال‌سازی |
|---|---|---|
| L1 — Repository Integrity | Markdown target/anchor، JSON syntax، unit tests، inventory آفلاین URL | بخشی از این سطح اکنون فعال است؛ دامنهٔ واقعی CI باید جداگانه گزارش شود |
| L2 — Language Quality | Python lint/format/type، PowerShell static analysis، schema-semantic tests | پس از تثبیت کد و ابزارهای واقعی، به‌تدریج اضافه شود |
| L3 — Supply Chain | Dependency/license review، vulnerability monitoring، secret scanning | بر اساس دسترسی و قابلیت واقعی GitHub/ابزار؛ هرگز با فرض فعال‌بودن ثبت نشود |
| L4 — Release Assurance | integration/reproducibility, package provenance, release checks | پس از وجود runtime و مسیر release قابل آزمون |

کنترل جدید باید ابتدا در حالت گزارش‌دهی آزمایش شود، false positiveها و هزینهٔ نگهداشت آن بررسی شوند، سپس در صورت قابلیت اعتماد به gate الزام‌آور تبدیل شود. کنترل‌های کم‌اثر یا پرهزینه نباید فقط برای افزایش تعداد ابزارها اضافه شوند.

## 5. تناسب با Governance فعلی

- QF-GOV-002 همچنان روش توسعهٔ روزمره است: تغییر مستقیم و کنترل‌شده روی `assistant/direct-development`؛ بدون task branch و PR معمول.
- `main` تحت اختیار مالک باقی می‌ماند؛ هیچ push/merge/release بدون مجوز صریح مالک انجام نمی‌شود.
- پس از Push، CI برای SHA دقیق بررسی می‌شود.
- Arena فقط ZIP تولید می‌کند؛ دسترسی write/approval/merge ندارد.
- QF-REPO-002 اختیار محصول، استراتژی، capital، broker/account، Demo، LIVE یا security administration را گسترش نمی‌دهد.

## 6. شاخص‌های سلامت مخزن

شاخص‌های پایهٔ پیشنهادی:

- Broken local links/anchors: **0**
- Invalid JSON files in the validation scope: **0**
- Failed mandatory exact-SHA Checks at accepted checkpoint: **0**
- Canonical documents without owner/status/version: **0**
- Duplicate active canonical sources for the same concept: **0**
- Secrets and unapproved sensitive artifacts in Git: **0**
- Untracked generated output committed unintentionally: **0**
- Unresolved critical/high dependency alerts: بررسی و disposition مستند؛ نه ادعای صفر بدون اسکن معتبر.

Coverage، تعداد خطوط یا تعداد ابزارها به‌تنهایی معیار کیفیت نیستند. برای runtimeای که هنوز وجود ندارد threshold ساختگی تعیین نشود.

## 7. منابع و مرجعیت

این استاندارد با حفظ مالکیت اسناد داخلی از اصول عمومی مهندسی نگهداشت، بازبینی تغییر، کنترل وابستگی و امنیت مخزن استفاده می‌کند. منابع خارجی راهنمای تکمیلی‌اند و جایگزین تصمیم‌های canonical QUANTFORGE نیستند:

- Google Engineering Practices — Standard of Code Review: https://google.github.io/eng-practices/review/reviewer/standard.html
- Google Engineering Practices — What to look for in a code review: https://google.github.io/eng-practices/review/reviewer/looking-for.html
- GitHub Docs — Best practices for repositories: https://docs.github.com/en/enterprise-cloud@latest/repositories/creating-and-managing-repositories/best-practices-for-repositories
- GitHub Docs — Managing and standardizing pull requests: https://docs.github.com/en/pull-requests/reference/managing-and-standardizing-pull-requests
- GitHub Docs — Exposure to vulnerabilities in code and dependencies: https://docs.github.com/en/code-security/concepts/vulnerability-reporting-and-management/vulnerability-exposure

## 8. معیار تصویب و تغییر استاندارد

این نسخه تا زمان تأیید صریح Project Owner، DRAFT باقی می‌ماند. پس از تصویب:

1. وضعیت سند به ACTIVE / APPROVED تغییر کند.
2. شناسهٔ QF-REPO-002 و rationale در Decision Register ثبت شود.
3. AI Start Here، Knowledge Index و Development & Validation Governance به این استاندارد ارجاع دهند.
4. Gateها به‌صورت مرحله‌ای وارد CI شوند؛ نه به‌صورت یک تغییر انبوه.
5. هر تغییر بعدی استاندارد با نسخه، rationale، دامنهٔ اثر و migration note ثبت شود.

## 9. تاریخچه نسخه

| Version | Date | Change |
|---|---|---|
| 0.1.0 | 2026-11-28 | تدوین پیش‌نویس استاندارد پایدار بهداشت، ساختار و نگهداشت مخزن برای بازبینی و تصویب مالک. |
