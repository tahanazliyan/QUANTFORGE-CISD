# QUANTFORGE-CISD — فهرست جامع فایل‌ها و نقشه سیستم

- Document ID: QF-CISD-FILE-CATALOG-001
- Version: 0.52.0
- Status: CANONICAL INVENTORY BASELINE / LIVING DOCUMENT
- Created: 2026-11-25
- Repository: `tahanazliyan/QUANTFORGE-CISD`
- Inventory branch: `assistant/direct-development`
- Last refreshed: 2026-12-16
- Latest audited source Tree checkpoint before this 2026-12-16 continuity synchronization: HEAD `a303e16e3700466a793dc03d302b089406d8109a`, Tree `61688094339f7dc33b2c715b7695a90c8e52bb0d` (276 entries; `truncated=false`).
- This catalog inventory remains an inventory snapshot; the post-publication Tree must be re-read after the documentation commit. Do not infer changed blob bytes or a post-commit Tree SHA from the parent checkpoint.
- Latest verified WB1-M03 implementation integration commit: `eaa70e7abe3d942e7317561f0cc1d5f671fb2d53` (exact ten-path allowlist, remote read-back and exact-SHA Repository Quality CI PASS).
- Catalog path: `docs/00_CONTROL_CENTER/QUANTFORGE_FILE_CATALOG_AND_SYSTEM_MAP_FA.md`
- Audience: Project owner, technical leadership, engineering/research contributors and future AI work sessions

> این سند «نقشه موجودی، مالکیت و وابستگی فایل‌ها» است. این سند جایگزین Strategy Specification، Requirements، Schemaها، Decision Register، Architecture/Roadmap، Validation Evidence یا Handoff نیست. برای هر موضوع، سند canonical معرفی‌شده در این فهرست مرجع معنایی باقی می‌ماند.

---

## 0. مأموریت، دامنه و قواعد خواندن

هدف این سند آن است که هیچ فایل موجود، مسئولیت معماری، قرارداد، تصمیم، شکاف پیاده‌سازی یا خانواده موردنیاز آینده در جریان توسعه گم نشود. این فهرست هم برای انسان و هم برای عامل مهندسی آینده قابل استفاده است.

### 0.1 اصول غیرقابل مذاکره

1. **GitHub منبع حقیقت پایدار است.** این سند باید با HEAD واقعی شاخه توسعه تطبیق داده شود؛ SHA درج‌شده در بخش فراداده فقط snapshot زمان تهیه موجودی است.
2. **فایل موجود با قابلیت تکمیل‌شده یکسان نیست.** وجود specification، کد، تست یا نام فایل به‌تنهایی اثبات اجرای موفق، صحت کامل یا آمادگی انتشار نیست.
3. **هر مفهوم یک مالک canonical دارد.** اسناد دیگر باید به آن ارجاع دهند، نه اینکه نسخه موازی و مستعد drift بسازند.
4. **ساختار فیزیکی مخزن بر هر نمودار پیشنهادی مقدم است.** نام‌گذاری یا شماره‌گذاری مسیرها بدون migration plan و بررسی لینک‌ها تغییر نمی‌کند.
5. **پیشنهادهای آینده وضعیت مصوب ندارند.** هر فایل یا ماژول آینده تا زمان تصمیم و تأیید صریح، `PLANNED` یا `PROPOSED` است.
6. **هیچ لایه پایین‌دستی Gate بالادستی را دور نمی‌زند.** مدل مرجع، backtest، MT5، EA و اجرای زنده نمی‌توانند ابهام استراتژی، داده یا قرارداد را پنهان کنند.
7. **گزارش validation باید provenance داشته باشد:** commit آزموده‌شده، محیط، فرمان، نتیجه، دامنه، شمار تست و محدودیت.
8. **محرمانگی:** token، credential، account identifier، داده مالی خصوصی و export خام مکالمات وارد مخزن نمی‌شوند.
9. **این سند snapshot کامل فایل‌های قابل ردیابی Git در commit مبناست.** فایل‌های تولیدشده محلی، artifactهای خارج مخزن، داده‌های کاربر و فایل‌های ignored در این شمارش نیستند.
10. **هر تغییر پایدار باید در همین سند منعکس شود**؛ ولی برای هر ویرایش کوچک نباید commit مستقل و پرنویز ساخته شود.

### 0.2 تعریف وضعیت‌ها

| Status | معنی دقیق | شرط استفاده |
|---|---|---|
| `EXISTS` | مسیر در snapshot مخزن وجود دارد | صرفاً موجودیت فایل/مسیر تأیید شده است |
| `SPECIFIED` | قرارداد یا نیازمندی در سند canonical تعریف شده | به معنی کدنویسی نیست |
| `PLANNED` | در نقشه‌راه/طرح پیاده‌سازی برای آینده ثبت شده | هنوز پیاده‌سازی نشده |
| `IN_PROGRESS` | بسته توسعه فعال و تغییرات در جریان است | باید work package و شواهد جاری داشته باشد |
| `IMPLEMENTED` | کد موردنظر ایجاد شده است | به‌تنهایی PASS نیست |
| `EXECUTED` | اجرای مشخصی انجام شده است | نتیجه ممکن است PASS یا FAIL باشد |
| `VALIDATED` | معیارهای مشخص در دامنه تعریف‌شده با شواهد قبول شده‌اند | commit و گزارش دقیق الزامی است |
| `BLOCKED` | پیش‌نیاز/شواهد/مجوز مانع ادامه است | علت و شرط رفع ثبت شود |
| `DEFERRED` | عمداً به مرحله بعد موکول شده | علت و trigger بازگشایی ثبت شود |
| `SUPERSEDED` | سند/فایل با نسخه جدیدتر جایگزین شده | برای traceability حذف تاریخی نمی‌شود |
| `PROPOSED` | پیشنهاد معماری یا محصول هنوز تصویب نشده | نباید مبنای اجرای الزام‌آور قرار گیرد |
| `NOT_STARTED` | هنوز کار اجرایی آغاز نشده | با PLANNED اشتباه نشود |
| `NOT_EXECUTED` | آزمون/عملیات اجرا نشده | هرگز به معنی موفقیت نیست |

**تفکیک حیاتی:** وضعیت حقیقت پژوهشی (مانند CONFIRMED/PROPOSED/OPEN/CONFLICT) با چرخه عمر مهندسی (IMPLEMENTED/VALIDATED) یکی نیست. یک قاعده می‌تواند CONFIRMED ولی NOT_IMPLEMENTED باشد.

### 0.3 روش اولویت‌بندی مرجعیت

1. تصمیم‌های صریح و اسناد normative مصوب.
2. قراردادها و schemaهای نسخه‌بندی‌شده.
3. Requirements و Invariant Traceability.
4. پیاده‌سازی مرجع و تست‌های متناظر.
5. گزارش validation واقعی با commit و دامنه آزموده‌شده.
6. Architecture/Roadmap و اسناد مدیریتی برای جهت‌گیری.
7. Handoff و Session Log برای continuity.
8. مکالمات، یادداشت‌ها و پیشنهادها صرفاً منبع بازیابی زمینه‌اند.

در تعارض، سند جدیدتر صرفاً به دلیل تاریخ جدیدتر برنده نیست؛ باید authority، وضعیت تصمیم و دامنه آن بررسی شود.

---

## 1. Snapshot مخزن مبنا

### 1.1 مشخصات

| مورد | مقدار |
|---|---|
| Repository | `tahanazliyan/QUANTFORGE-CISD` |
| شاخه فعال توسعه | `assistant/direct-development` |
| شاخه انتشار | `main`؛ تحت اختیار مالک؛ enforcement سمت GitHub در دسترس این اتصال UNVERIFIED است |
| HEAD مبنای موجودی | `bb3787ae40fd490ba6140de454c2278e03e8076b` |
| تاریخ commit مبنا | 2026-11-29 |
| Tree SHA | `8f7ee20204c4da284a8bc80e0e859a640e16a7fc` |
| تعداد کل entryهای tree شامل پوشه‌ها | 177 |
| تعداد فایل‌های قابل ردیابی (blob) | 157 |
| تعداد پوشه‌ها | 20 |\n| مجموع اندازه blobهای ردیابی‌شده (bytes) | 3,303,863 |
| Tree truncated | خیر؛ `truncated=false` |

> این inventory از recursive Git Tree روی source HEAD `bb3787ae40fd490ba6140de454c2278e03e8076b` محاسبه شده است. Tree SHA ثبت‌شده، `8f7ee20204c4da284a8bc80e0e859a640e16a7fc` است. این closeout فقط محتوای فایل‌های موجود را اصلاح می‌کند و مسیر یا تعداد فایل‌ها/پوشه‌ها را تغییر نمی‌دهد؛ بنابراین شمارش inventory معتبر می‌ماند، هرچند Tree SHA حاصل از Commit جدید متفاوت خواهد بود. برای وضعیت لحظه‌ای شاخه، HEAD زنده را دوباره بخوانید.

### 1.2 توزیع فایل‌های موجود — historical snapshot

> جدول توزیع زیر متعلق به snapshot قدیمی `65b1325fabf99686c63444dca2c943956d6dfaa9` در 2026-11-25 است؛ برای تعداد یا توزیع فعلی فایل‌ها استفاده نشود. شمارش جاری در §1.1 ثبت شده است.

| خانواده/مسیر فیزیکی | فایل |
|---|---:|
| ریشه مخزن | 2 |
| `docs/00_CONTROL_CENTER/` | 16 |
| `docs/03_STRATEGY/` | 2 |
| `docs/04_REQUIREMENTS/` | 1 |
| `docs/04_SCHEMAS/` | 48 |
| `docs/08_VALIDATION/` | 10 |
| `docs/09_LOCAL_CONTROL_CENTER/` | 3 |
| `docs/assets/` | 1 |
| `tools/cisd-validation/` و زیرپوشه آن | 34 |
| `tools/local-validation/` | 12 |
| `tools/project-progress/` | 2 |
| **مجموع** | **130** |

این اعداد شمارش snapshot مشخص‌شده‌اند؛ با هر commit ساختاری باید دوباره محاسبه شوند.

### 1.3 روش ممیزی و قاعده self-inclusion

- Historical origin of the original catalog inventory: Merge Commit `65b1325fabf99686c63444dca2c943956d6dfaa9` (2026-11-25). The latest exact recursive inventory refresh is recorded in §1.1 at source HEAD `bb3787ae40fd490ba6140de454c2278e03e8076b` (Tree `8f7ee20204c4da284a8bc80e0e859a640e16a7fc`).
- شمارش از Git Tree بازگشتی GitHub انجام شده؛ پاسخ `truncated=false` بود.
- در snapshot تاریخی 2026-11-25، تعداد فایل‌های قابل ردیابی 131، تعداد directory entryها 13 و تعداد کل entryها 144 بود؛ این شمارش با refresh جاری §1.1 جایگزین شده است.
- این نسخه خود فایل Catalog را نیز در شمارش و جدول 4.2 وارد می‌کند؛ بنابراین اعداد 130 فایل نسخه پیش از ایجاد Catalog صرفاً تاریخچه‌اند.
- فایل‌های ignored، محلی، generated، untracked و evidence root خارج از Git در این inventory نیستند.
- برای هر refresh بعدی، tree واقعی branch باید دوباره دریافت و مسیرها به‌صورت exact match بررسی شوند؛ صرفاً افزایش شمارش یا جست‌وجوی نام فایل کافی نیست.


---

## 2. نقشه کلان محصول و سیستم

### 2.1 تعریف محصول

QUANTFORGE یک سامانه مهندسی و پژوهش کمی برای تعریف، بازسازی قطعی، اعتبارسنجی، ارزیابی و در مراحل بعد اجرای کنترل‌شده استراتژی معاملاتی مبتنی بر CISD است. محصول هنوز **پلتفرم معاملاتی آماده یا EA عملیاتی نیست**؛ اما Foundation Shell دسکتاپ QUANTFORGE Workbench در WB1-M01 پیاده‌سازی و پذیرفته شده است. این پذیرش به معنی تکمیل capability featureها، موتور پژوهش/بک‌تست، اتصال MT5 یا Arena ZIP importer نیست؛ این اجزا همچنان NOT IMPLEMENTED هستند.

چشم‌انداز محصول در چهار قابلیت مکمل دیده می‌شود:

1. **Research & Deterministic Market Engine:** داده دارای provenance، مدل ساختار بازار، event lifecycle، replay، reference model و پژوهش.
2. **Validation & Evidence Platform:** schema، semantic validators، traceability، test harness، audit، reproducible reports و evidence integrity.
3. **Workbench — Engineering & Repository Management:** محیط دسکتاپ محلی برای repository profiles، Arena ZIP intake، quarantine/validation، orchestration کنترل‌شده و مدیریت شواهد؛ Local Control Center specifications subsystems داخل Workbench هستند، نه محصول موازی.
4. **Trading Platform Integration:** در آینده MT5 adapter و EA، سپس Shadow/Paper و فقط پس از Gateهای جداگانه بررسی اجرای محدود.

این چهار قابلیت به معنی چهار محصول مستقل یا microservice نیستند. معماری مطلوب در شروع، **Modular Monolith / Modular Toolchain با مرزهای قراردادی سخت** است؛ تقسیم سرویس‌ها فقط در صورت اثبات نیاز عملیاتی انجام می‌شود.

### 2.2 لایه‌های معماری مرجع

| Layer | نام | مسئولیت | وضعیت فعلی در سطح معماری |
|---|---|---|---|
| L0 | Governance & Product Control | authority، تصمیم، security، change/release governance | پایه مستند و فعال |
| L1 | Strategy & Requirements | قواعد CISD، فرضیه‌ها، requirements، acceptance | پایه مستند؛ استراتژی هنوز DRAFT |
| L2 | Source Data & Evidence | source observation، admission، revision، calendar، instrument specification | RP-01 در حال تکمیل؛ بعضی policy/evidence gaps باز |
| L3 | Canonical Contracts & Identity | schemas، event envelope، typed identifiers، hashes، lineage، lifecycle | بخش قابل‌توجه RP-07 پیاده‌سازی/اعتبارسنجی شده |
| L4 | Deterministic Market Core | swing، break، direction، protection، BOS/MSS، consumption، replay | specialist validationها در حال تکمیل |
| L5 | Validation & Independent Audit | schema، semantic، cross-record، invariant، adversarial validation | ابزارهای متعدد موجود؛ پوشش کامل کل دامنه اثبات نشده |
| L6 | Research & Quantitative Evaluation | backtest، هزینه، ablation، OOS، walk-forward، robustness | مرحله آینده؛ هنوز به‌عنوان موتور کامل موجود نیست |
| L7 | Platform Integration | MT5 data adapter، EA، persistence، signal/risk/execution interfaces | برنامه‌ریزی‌شده؛ EA هنوز ایجاد نشده |
| L8 | Controlled Operations | Shadow، Paper، monitoring، reconciliation، incident، release | برنامه‌ریزی‌شده؛ غیرفعال |

### 2.3 جریان منطقی داده و تصمیم

```text
Approved Source Policies
        |
        v
Raw Source Bytes / Source Observations
        |
        v
Integrity, Identity, Typed References, Source Admission
        |
        v
Calendar + Instrument Specification + Revision/Coverage
        |
        v
Canonical Candle Revisions / RP-01 Swing
        |
        v
RP-02 Break -> RP-03 Direction -> RP-04 Protection
        |
        v
RP-05 BOS/MSS/Consumption -> RP-06 Lifecycle/Replay
        |
        v
Validation Context + Specialist Validators
        |
        v
Deterministic CISD Reference Model
        |
        v
Historical Research / Statistical Evaluation
        |
        v
MT5 Data Adapter + EA (future, gated)
        |
        v
Shadow -> Paper -> Independent Release Review
        |
        v
Explicit Owner Authorization (live path remains closed by default)
```

هیچ مرحله‌ای حق ندارد BLOCKED یا نامشخص بودن پیش‌نیاز را با fallback حدسی به PASS تبدیل کند.

### 2.4 مرزهای فناوری

| فناوری | نقش مصوب/موجود | مرز |
|---|---|---|
| Markdown | اسناد تصمیم، قرارداد، راهنما و گزارش | متن تکراری نباید در چند سند canonical تکثیر شود |
| JSON / JSON Schema Draft 2020-12 | قراردادهای machine-readable و fixtures | schema syntax به‌تنهایی semantics را کامل نمی‌کند |
| Python | Workbench Core، validatorها، reference logic، تست و ابزارهای پژوهش | محیط و dependency باید pin/isolated باشد |
| PowerShell 7 | orchestration محلی و Windows runnerها | arbitrary shell execution ممنوع |
| MQL5 | آینده: MT5 adapter و EA | هنوز مجوز یا پیاده‌سازی فعلی ندارد |
| PySide6 | presentation layer منتخب Workbench؛ توزیع مشروط به license/compliance review | UI مالک strategy semantics، risk یا execution logic نیست |
| GitHub | version control، canonical source of truth و Check Run خودکار | توسعه روزمره مستقیم روی assistant/direct-development؛ PR به main فقط برای release candidate با اجازه مالک |
| Local evidence storage | artifactهای validation و run خارج working tree | مسیر محلی، نه فایل canonical Git |
| AI / API runtime | dependency محصول نیست | هیچ مدل محلی/ابری یا API شرط اجرای سامانه نیست |

---

## 3. خانواده‌های فایل — مدل جامع هدف

این خانواده‌بندی، دسته‌بندی معنایی است و الزاماً به معنی ایجاد 14 پوشه فیزیکی جدید نیست. مسیرهای موجود تا زمان تصمیم migration حفظ می‌شوند.

| ID | خانواده | هدف | Canonical owner پیشنهادی |
|---|---|---|---|
| F01 | Governance, Product & Architecture | اختیار، محصول، معماری، نقشه‌راه، تصمیم و continuity | `docs/00_CONTROL_CENTER/` |
| F02 | Strategy Research & Specification | تعاریف بازار، قواعد CISD، فرضیه‌ها و strategy versions | `docs/03_STRATEGY/` |
| F03 | Requirements & Acceptance | requirement IDs، traceability، acceptance و gates | `docs/04_REQUIREMENTS/` و traceability موجود |
| F04 | Canonical Contracts & Schemas | event/data/evidence contracts، invariants، identity و lifecycle | `docs/04_SCHEMAS/` |
| F05 | Source Data & Evidence Ingestion | source registry، source observations، admission، coverage و provenance | آینده؛ قراردادهای فعلی RP-01/RP-07 مرجع مقدماتی |
| F06 | Deterministic CISD & Market Core | reference model، state machine، event generation و replay | آینده؛ ابزارهای validation موجود کپی این هسته نیستند |
| F07 | Validation, Testing & Audit | schema/semantic/specialist validators، fixtures، test suites، reports | `tools/cisd-validation/` و `docs/08_VALIDATION/` |
| F08 | Research, Backtesting & Statistics | historical datasets، test manifests، cost model، OOS و robustness | آینده |
| F09 | MT5 Integration & Expert Advisor | data adapter، MQL5 EA، signal interfaces و platform contracts | آینده؛ مسیر MQL5 هنوز در tree موجود نیست |
| F10 | Workbench Engineering & Local Operations | repository profiles، Arena ZIP quarantine/validation، safe sync، run orchestration، manifests، reports و evidence browser | Workbench Charter/System Architecture؛ `docs/09_LOCAL_CONTROL_CENTER/` مالک subsystem requirements و implementation history است |
| F11 | Risk, Execution & Operational Safety | pre-trade risk، order state، kill switch، exposure و safety gates | آینده؛ specification جدا لازم است |
| F12 | Shadow, Paper & Monitoring | non-live observation، simulated execution، telemetry و reconciliation | آینده |
| F13 | Evidence, Reports & Knowledge | provenance، manifests، audit trail، progress و handoff | `docs/00_CONTROL_CENTER/`, `docs/08_VALIDATION/`, local evidence root |
| F14 | CI, Release & Developer Tooling | GitHub workflows، local repository-quality validation، test automation، packaging و release | repository-quality GitHub Actions workflow EXISTS / ACTIVE (Markdown/HTML local references, anchors, JSON syntax, 15 tests); full SAST/dependency scanning and protected release pipeline are NOT ESTABLISHED |

### 3.1 مالکیت فایل و مرزهای عدم‌تکرار

- Strategy Specification مالک معنا و قواعد استراتژی است؛ Requirements سند الزام و پذیرش است؛ Schema شکل و semantics قراردادی artifact را تعریف می‌کند.
- Validator کد executable برای بررسی قرارداد است؛ مرجع معنا همچنان specification/schema/invariant است.
- Reference Model باید موتور deterministic مستقل باشد؛ validator را به‌عنوان engine معاملاتی بازاستفاده نکنیم.
- Workbench مالک shell و orchestration محلی است؛ LOC specifications به‌عنوان subsystem requirements باقی می‌مانند. Workbench نباید CISD rules یا schema/semantic validator را duplicate کند.
- Handoff وضعیت جاری را ثبت می‌کند؛ تاریخچه کامل یا متن اسناد canonical را کپی نمی‌کند.
- README و Knowledge Index نقش navigation و summary دارند، نه جایگزین جزئیات تخصصی.
- فایل‌های generated reports در evidence root محلی می‌مانند مگر یک export صریح، پالایش‌شده و allowlisted تصویب شود.

---

## 4. Historical detailed inventory baseline — 131 files at PR #13 (see §14.8 for current 151-file inventory)

در جدول‌های زیر هر مسیر فیزیکی snapshot مرجع Merge Commit #13 ثبت شده است. توضیح مسئولیت بر اساس نام، جایگاه درخت و اسناد canonical مرتبط است؛ هرجا محتوا به‌صورت مستقیم بررسی نشده، توضیح صرفاً نقش ساختاری فایل است و نباید به‌عنوان ادعای جزئیات درونی تلقی شود.

### 4.1 ریشه مخزن — 2 فایل در snapshot تاریخی؛ یک فایل continuity پس از baseline افزوده شد

| Path | Family | Status | مسئولیت / توضیح |
|---|---|---|---|
| `README.md` | F01/F13 | EXISTS | نقطه معرفی و نمای مدیریتی مخزن؛ باید خلاصه و لینک‌دهنده بماند؛ بلوک progress در صورت تولید از مدل canonical، منبع مستقل وزن‌دهی نیست. |
| `.gitignore` | F14 | EXISTS | کنترل فایل‌های محلی/موقتی که نباید وارد version control شوند؛ هر تغییر باید با مسیرهای evidence و tooling بررسی شود. |
| `00_QUANTFORGE_NEXT_ROOM_PROMPT_FA.md` | F01/F13 | EXISTS / ACTIVE NAVIGATION / CONTINUATION PROMPT v1.20.0 | پرامپت انتقال اتاق؛ خلاصهٔ وضعیت زندهٔ مخزن، نقش‌ها و اختیارات، Workbench، WB1-M01..M03، محدودیت‌ها و Boot Sequence اتاق بعدی. Navigation only؛ مرجعیت با Governance و اسناد Canonical است. |

### 4.2 Governance، معماری و continuity — `docs/00_CONTROL_CENTER/` (16 فایل)

| Path | Family | Status | مالکیت/مسئولیت |
|---|---|---|---|
| `AI_START_HERE_AND_OPERATING_PROTOCOL_FA.md` | F01 | EXISTS / ACTIVE / MANDATORY | نقطه ورود اجباری؛ Boot Sequence، نقش‌ها، PER-RESPONSE CHECKPOINT، انتقال اتاق و وضعیت‌های HANDOFF_UPDATED / NO_PERSISTENT_CHANGE / UPDATE_BLOCKED. |
| `AI_TRADING_COMPANY_RESEARCH_AND_ARCHITECTURE.md` | F01 | EXISTS / HISTORICAL | پژوهش/چشم‌انداز تاریخی؛ مرجع فعال جدیدتر در موضوعات مصوب، مدل عملیاتی شرکت و اسناد معماری جاری است. |
| `ARENA_MISSION_1_BRIEF.md` | F01/F14 | EXISTS | مأموریت محدود Arena؛ scope، deliverable، acceptance و مرز اختیار باید با مدل عملیاتی و governance تطبیق داده شود. |
| `AUTHORITY_CALENDAR_WORK_PACKAGE_CHECKLIST_FA.md` | F01/F03 | EXISTS | چک‌لیست بسته کاری Authority و Calendar Closure؛ مرجع تیک‌زدن مراحل همان work package تا checkpoint و validation. |
| `DEVELOPMENT_AND_VALIDATION_GOVERNANCE.md` | F01/F07 | EXISTS | سیاست گردش‌کار توسعه، تست، evidence و Gateهای validation؛ باید با Entry Protocol سازگار بماند. |
| `PROJECT_PROGRESS_MODEL.json` | F01/F13 | EXISTS / CANONICAL DATA | منبع canonical وزن مراحل، Gateها، وضعیت و progress؛ نباید با README یا محاسبات دستی جایگزین شود. |
| `QUANTFORGE_CISD_CURRENT_SESSION_HANDOFF_FA.md` | F01/F13 | EXISTS / ACTIVE SNAPSHOT | وضعیت جاری، آخرین commit/report، دامنه اعتبارسنجی، limitations، blocker و next action؛ سند snapshot قابل‌جایگزینی است. |
| `QUANTFORGE_CISD_ENGINEERING_ARCHITECTURE_AND_ROADMAP_FA.md` | F01 | EXISTS / DECIDED BASELINE | معماری لایه‌ای، مرز محصول، ترتیب Gateها، نقشه‌راه A-H و اصول مهندسی؛ مرجع معماری کلان جاری. |
| `QUANTFORGE_CISD_HISTORICAL_CONVERSATION_RECOVERY_FA.md` | F01/F13 | EXISTS / DEFERRED WORKSTREAM | پروتکل بازیابی دانش از مکالمات تاریخی؛ archive خام خصوصی می‌ماند و تا دریافت/بررسی evidence نباید تکمیل‌شده فرض شود. |
| `QUANTFORGE_CISD_PROJECT_KNOWLEDGE_INDEX_FA.md` | F01/F13 | EXISTS / ACTIVE | فهرست canonical اسناد و جلوگیری از duplication؛ مرجع navigation و تعیین اینکه هر موضوع کجا ثبت شود. |
| `QUANTFORGE_CISD_SESSION_HANDOFF_LOG_FA.md` | F01/F13 | EXISTS / APPEND-ONLY | تاریخچه metadata انتقال اتاق‌ها؛ فقط ورودی‌های انتقال واقعی، نه تغییرات هر پاسخ. |
| `QUANTFORGE_COMPANY_OPERATING_MODEL_AND_LOCAL_EVIDENCE_PIPELINE_FA.md` | F01/F10/F13 | EXISTS / APPROVED BASELINE | مدل سه‌نقشی، سه ستون عملیاتی، مرز Arena، معماری Local Control Center، local evidence، MT5 read-only و export policy. |
| `QUANTFORGE_PRODUCT_MASTER_SPECIFICATION_FA.md` | F01 | EXISTS / DRAFT / OWNER REVIEW | مرجع تعریف هویت، مأموریت، outcomes، scope، capability model، lifecycle و تصمیم‌های باز محصول؛ System Architecture باید پس از تأیید از آن مشتق شود. |
| `QUANTFORGE_DECISION_REGISTER_FA.md` | F01 | EXISTS / ACTIVE | فهرست شناسه‌های پایدار تصمیم؛ rationale کامل در سند canonical مربوط نگهداری می‌شود. |
| `SOURCE_RECONCILIATION_REPORT.md` | F05/F07 | EXISTS | گزارش reconciliation منبع/شواهد؛ هر نتیجه باید به ورودی، scope و evidence دقیق متصل باشد. |
| `TECHNICAL_DECISION_AUTHORITY_AND_EVIDENCE_GOVERNANCE.md` | F01/F13 | EXISTS | اختیار تصمیم فنی، سطح اعتبار evidence، approval، review و تفکیک ادعا از اثبات. |
| `QUANTFORGE_FILE_CATALOG_AND_SYSTEM_MAP_FA.md` | F01/F13 | EXISTS / CANONICAL INVENTORY | همین سند؛ موجودی فایل‌ها، خانواده‌ها، مالکیت مسیرها و dependency map. وجود این ردیف در inventory به معنی مالکیت معنایی اسناد دامنه‌ای نیست. |

### 4.3 Strategy — `docs/03_STRATEGY/` (2 فایل)

| Path | Family | Status | مالکیت/مسئولیت |
|---|---|---|---|
| `CISD_REQUIREMENTS_TRACEABILITY.md` | F02/F03 | EXISTS | اتصال قواعد/نیازمندی‌های CISD به منبع و آزمون؛ نباید با requirements register یا invariant matrix بی‌دلیل تکرار شود. |
| `CISD_STRATEGY_SPECIFICATION.md` | F02 | EXISTS / DRAFT / NOT APPROVED | سند مشخصات استراتژی؛ وضعیت DRAFT به معنی عدم تصویب نهایی قواعد و ممنوعیت فرض‌کردن آن به‌عنوان مجوز EA/live است. |

### 4.4 Requirements — `docs/04_REQUIREMENTS/` (1 فایل)

| Path | Family | Status | مسئولیت |
|---|---|---|---|
| `CISD_REQUIREMENTS_REGISTER.md` | F03 | EXISTS | ثبت نیازمندی‌ها و شناسه‌های قابل‌ردیابی؛ مالک requirement، rationale و acceptance باید در همین خانواده canonical باقی بماند. |

### 4.5 Canonical schemas، contracts و تصمیم‌های دامنه — `docs/04_SCHEMAS/` (48 فایل)

| Path | Family | Status | مسئولیت / دامنه |
|---|---|---|---|
| `CISD_EVENT_CONTRACTS.schema.json` | F04 | EXISTS | قرارداد machine-readable رویدادهای CISD؛ مرجع ساختاری schema. |
| `CISD_EVENT_INVARIANTS.md` | F04/F03 | EXISTS | invariants رویدادهای CISD و قواعدی که باید به predicate/test نگاشت شوند. |
| `HTF_STRUCTURAL_BIAS_CONTRACT.md` | F04 | EXISTS | قرارداد bias ساختاری تایم‌فریم بالاتر. |
| `HTF_STRUCTURAL_BIAS_DECISION_PROPOSALS.md` | F04/F02 | EXISTS / PROPOSAL | پیشنهادهای تصمیم درباره HTF bias؛ تا تصویب نباید normative تلقی شود. |
| `MARKET_STRUCTURE_EVENT_LIFECYCLE_CONTRACT.md` | F04 | EXISTS | چرخه عمر رویدادهای ساختار بازار و state transitions. |
| `RP02_BREAK_REFERENCE_DECISIONS.md` | F04/F02 | EXISTS | تصمیم‌های reference برای break در RP-02. |
| `RP03_DIRECTIONAL_AUTHORITY_DECISIONS.md` | F04/F02 | EXISTS | تصمیم‌های directional authority در RP-03. |
| `RP04_PROTECTED_STRUCTURE_INITIALIZATION_DECISIONS.md` | F04/F02 | EXISTS | تصمیم‌های initialization ساختار محافظت‌شده در RP-04. |
| `RP05_CONTINUATION_BOS_MSS_CONSUMPTION_DECISIONS.md` | F04/F02 | EXISTS | تصمیم‌های continuation، BOS/MSS و consumption در RP-05. |
| `RP06_LIFECYCLE_FRESHNESS_CORRECTION_REPLAY_DECISIONS.md` | F04/F02 | EXISTS | تصمیم‌های lifecycle، freshness، correction و replay در RP-06. |
| `RP07_AUTHORITY_EVIDENCE_AND_PROVENANCE_CONTRACT_PROPOSAL.md` | F04/F05 | EXISTS / PROPOSAL | پیشنهاد قرارداد authority evidence و provenance؛ وضعیت proposal باید حفظ شود. |
| `RP07_CALENDAR_CLOSURE_AND_LOCAL_TIME_CONTRACT_PROPOSAL.md` | F04/F05 | EXISTS / PROPOSAL | پیشنهاد calendar closure و local-time contract؛ گرامر/semantics حل‌نشده نباید اختراع شود. |
| `RP07_CANONICAL_EVENT_ENVELOPE_IDENTITY_ARCHITECTURE.md` | F04 | EXISTS | معماری canonical event envelope و identity. |
| `RP07_COMMON_PRIMITIVES_AND_TYPED_IDENTIFIERS.md` | F04 | EXISTS | primitiveهای مشترک و typed identifiers. |
| `RP07_EVIDENCE_ARTIFACTS.schema.json` | F04/F05 | EXISTS | schema artifactهای evidence. |
| `RP07_PHASE_4B_SOURCE_AND_SWING_PAYLOAD_CONTRACTS.md` | F04/F05 | EXISTS | قرارداد payloadهای source و swing در Phase 4B. |
| `RP07_PHASE_4C_STRUCTURAL_EVENT_PAYLOAD_CONTRACTS.md` | F04 | EXISTS | قرارداد payload رویدادهای ساختاری در Phase 4C. |
| `RP07_PHASE_4D_LIFECYCLE_ELIGIBILITY_DEPENDENCY_REPLAY_CONTRACTS.md` | F04 | EXISTS | lifecycle، eligibility، dependency و replay contracts در Phase 4D. |
| `RP07_PHASE_4E_CROSS_RECORD_SEMANTIC_VALIDATION_CONTRACT.md` | F04/F07 | EXISTS | قرارداد validation معنایی cross-record در Phase 4E. |
| `RP07_PHASE_4F_CANONICAL_EVENT_IDENTITY_VERIFICATION.md` | F04/F07 | EXISTS | verification هویت canonical event در Phase 4F. |
| `RP07_PHASE_5A2A_IMMUTABLE_REGISTRY_ARTIFACT_CONTRACTS.md` | F04/F05 | EXISTS | قرارداد immutable registry artifactها. |
| `RP07_PHASE_5A2B_DATASET_MANIFEST_AND_SOURCE_COVERAGE_CONTRACT.md` | F04/F05 | EXISTS | dataset manifest و source coverage. |
| `RP07_PHASE_5A2C_SOURCE_ADMISSION_AND_FINALITY_CONTRACT.md` | F04/F05 | EXISTS | source admission و finality contract؛ جزئیات unresolved باید BLOCKED بمانند. |
| `RP07_PHASE_5A2D_VALIDATION_CONTEXT_RESOLVER_CONTRACT.md` | F04/F07 | EXISTS | قرارداد resolver برای Validation Context. |
| `RP07_PHASE_5A2E_EVIDENCE_AND_TRACEABILITY_RECONCILIATION.md` | F04/F07 | EXISTS | reconciliation شواهد و traceability. |
| `RP07_PHASE_5A2_REGISTRY_AND_DATASET_COMPLETENESS_CONTRACT_AUDIT.md` | F04/F07 | EXISTS | audit completeness registry و dataset. |
| `RP07_PHASE_5B1_PROTECTED_LEVEL_IDENTITY_AND_PENDING_EVALUATION_DECISIONS.md` | F04 | EXISTS | identity سطح محافظت‌شده و تصمیم‌های pending evaluation. |
| `RP07_PHASE_5B2_MODEL_QUALIFICATION_AND_C1_C2_EVIDENCE_CONTRACT.md` | F04/F07 | EXISTS | model qualification و evidence C1/C2. |
| `RP07_PHASE_5B3B_CANONICAL_HASH_RECIPE_CATALOG.md` | F04 | EXISTS | فهرست canonical recipeهای hash. |
| `RP07_PHASE_5B3_CROSS_CONTRACT_FREEZE_AND_SCHEMA_INTEGRATION_DECISIONS.md` | F04 | EXISTS | تصمیم‌های freeze بین‌قراردادی و schema integration. |
| `RP07_PHASE_5B4A_CROSS_RECORD_SEMANTIC_RESOLVER_DESIGN.md` | F04/F07 | EXISTS | طراحی resolver معنایی cross-record. |
| `RP07_PHASE_5B4B_SOURCE_BUNDLE_AND_CONTRACT_ARTIFACT_RESOLUTION.md` | F04/F05 | EXISTS | resolution source bundle و contract artifact. |
| `RP07_PHASE_5B4C_MODEL_EVIDENCE_LINEAGE_AND_H1_PROJECTION.md` | F04/F05 | EXISTS | lineage شواهد مدل و H1 projection. |
| `RP07_PHASE_5B4D_CONSUMPTION_LIFECYCLE_AND_TEMPORAL_CONFORMANCE.md` | F04 | EXISTS | conformance زمانی و lifecycle مصرف. |
| `RP07_PHASE_5B4E_CONTEXT_FINDING_SCOPE_AND_STATUS_ISOLATION.md` | F04/F07 | EXISTS | scope finding و جداسازی status در context. |
| `RP07_PHASE_5B4F_QUALIFICATION_TIME_AND_SCOPE_CONFORMANCE.md` | F04 | EXISTS | qualification time و scope conformance. |
| `RP07_PHASE_5B4G_CONTEXT_EVENT_CLOSURE_AND_BUNDLE_PINNING.md` | F04/F05 | EXISTS | context event closure و pinning bundle. |
| `RP07_PHASE_5B4_CROSS_RECORD_SEMANTIC_RESOLVER_CONTRACT.md` | F04/F07 | EXISTS | قرارداد resolver معنایی cross-record. |
| `RP07_PHASE_5_SPECIALIST_SEMANTIC_VALIDATION_ARCHITECTURE.md` | F04/F07 | EXISTS | معماری validation معنایی تخصصی. |
| `RP07_SCHEMA_GAP_ANALYSIS.md` | F04/F07 | EXISTS | gap analysis قراردادها و schemaها. |
| `SOURCE_EVIDENCE_FOUNDATION_DECISIONS.md` | F04/F05 | EXISTS | تصمیم‌های foundation برای source evidence. |
| `STRUCTURAL_BREAK_EVENT_CONTRACT.md` | F04 | EXISTS | قرارداد رویداد structural break. |
| `STRUCTURAL_DECISION_CONSOLIDATION_REGISTER.md` | F04/F02 | EXISTS | register تجمیع تصمیم‌های ساختاری. |
| `STRUCTURAL_TRANSITION_CROSS_CONTRACT_CONSISTENCY_AUDIT.md` | F04/F07 | EXISTS | audit سازگاری cross-contract برای transitionها. |
| `STRUCTURAL_TRANSITION_DECISION_PROPOSALS.md` | F04/F02 | EXISTS / PROPOSAL | پیشنهادهای تصمیم transition؛ تصویب‌نشده را normative نکن. |
| `STRUCTURAL_TRANSITION_STATE_MACHINE_CONTRACT.md` | F04 | EXISTS | قرارداد state machine انتقال ساختاری. |
| `SWING_CONFIRMATION_CONTRACT.md` | F04 | EXISTS | قرارداد تأیید Swing. |
| `SWING_CONFIRMATION_DECISION_PROPOSALS.md` | F04/F02 | EXISTS / PROPOSAL | پیشنهادهای تصمیم swing confirmation. |

> تعداد 48 فایل در این بخش باید با tree snapshot تطبیق داده شود. هر فایل proposal باید در ارجاعات مصرف‌کننده با برچسب non-normative باقی بماند تا زمان تصویب.

### 4.6 Validation documentation — `docs/08_VALIDATION/` (10 فایل)

| Path | Family | Status | مسئولیت |
|---|---|---|---|
| `CISD_REFERENCE_MODEL_COVERAGE_MATRIX.md` | F06/F07 | EXISTS | ماتریس پوشش مدل مرجع؛ پوشش برنامه‌ریزی‌شده را از coverage واقعاً آزموده‌شده جدا می‌کند. |
| `CISD_REFERENCE_MODEL_REVIEW.md` | F06/F07 | EXISTS | گزارش review مدل مرجع؛ نباید وجود مدل کامل را صرفاً از عنوان نتیجه گرفت. |
| `LOCAL_VALIDATION_BRIDGE.md` | F07/F10 | EXISTS / CANONICAL BRIDGE | مرجع ابزارهای validation محلی و نحوه استفاده؛ LOC باید از این bridge reuse کند و validator موازی نسازد. |
| `RP07_PHASE_5A_INVARIANT_TRACEABILITY_MATRIX.md` | F03/F07 | EXISTS | traceability invariantهای Phase 5A. |
| `RP07_PHASE_5B4_IMPLEMENTATION_VALIDATION.md` | F07 | EXISTS | گزارش پیاده‌سازی/اعتبارسنجی Phase 5B4؛ نتیجه فقط به commit و scope مندرج در گزارش مربوط است. |
| `RP07_PHASE_5B6_INCREMENT_2_EVIDENCE_INTEGRITY.md` | F05/F07 | EXISTS | مستند Increment 2 برای Evidence Integrity. |
| `RP07_PHASE_5B6_RP01_SOURCE_SWING_IMPLEMENTATION.md` | F05/F07 | EXISTS | مستند پیاده‌سازی RP-01 source/swing. |
| `RP07_PHASE_5_INVARIANT_TRACEABILITY_MATRIX.md` | F03/F07 | EXISTS | traceability invariantهای Phase 5. |
| `RP07_SCHEMA_VALIDATION_EVIDENCE_20261121.md` | F07/F13 | EXISTS | evidence گزارش‌شده schema validation با تاریخ در نام؛ دامنه همان گزارش ملاک است. |
| `RP07_TYPED_REFERENCE_INVENTORY_AND_SEMANTIC_GAP_AUDIT.md` | F04/F07 | EXISTS | inventory typed reference و audit شکاف‌های معنایی؛ مرجع وضعیت gapها و targetهای unresolved در دامنه RP-07. |

### 4.7 Local Control Center specification — `docs/09_LOCAL_CONTROL_CENTER/` (3 فایل)

| Path | Family | Status | مسئولیت |
|---|---|---|---|
| `PRODUCT_REQUIREMENTS.md` | F10 | EXISTS / APPROVED PRODUCT BASELINE | اهداف محصول LOC، navigation، repository manager، safe update، build/validation، evidence، امنیت و فازهای توسعه. |
| `LOC-0_SPECIFICATION_AND_ACCEPTANCE.md` | F10/F03 | EXISTS / CANONICAL SPECIFICATION | قرارداد LOC-0، requirements traceability، threat model، trust boundaries، registry/manifest/report و acceptance gates؛ specification gate است، نه executable prototype. |
| `LOC-1_IMPLEMENTATION_PLAN.md` | F10/F14 | EXISTS / NOT YET IMPLEMENTED | طرح اجرایی prototype مصنوعی PowerShell 7 + Python؛ مسیر فایل‌های آینده، pinning، run lifecycle و acceptance. LOC-1 plan وجود دارد ولی پیاده‌سازی آن را اثبات نمی‌کند. |

### 4.8 Asset — `docs/assets/` (1 فایل)

| Path | Family | Status | مسئولیت |
|---|---|---|---|
| `QUANTFORGE_FUTURE_SYSTEM_VISION.svg` | F01/F13 | EXISTS | دارایی بصری چشم‌انداز سیستم؛ نمای مفهومی است و نباید از آن وضعیت اجرایی اجزا استنتاج شود. |

### 4.9 CISD validation implementation — `tools/cisd-validation/` (34 فایل)

| Path | Family | Status | مسئولیت |
|---|---|---|---|
| `README.md` | F07 | EXISTS | راهنمای ابزارهای validation و قراردادهای اجرای آن‌ها. |
| `Run-CISDReferenceTests.ps1` | F07 | EXISTS | runner مرجع تست‌های CISD؛ دامنه واقعی اجرا باید از گزارش خروجی خوانده شود. |
| `audit_phase5a_traceability.py` | F07 | EXISTS | ابزار audit traceability برای Phase 5A. |
| `build_c1_c2_e2e_smoke_bundle.py` | F07 | EXISTS | ساخت smoke bundle برای مسیر end-to-end C1/C2. |
| `build_cross_record_ready_smoke_bundle.py` | F07 | EXISTS | ساخت bundle مثبت cross-record READY. |
| `cross_record_blocked_smoke_bundle.json` | F07 | EXISTS / FIXTURE | fixture منفی/blocked برای resolver cross-record. |
| `cross_record_resolver.py` | F07 | EXISTS | resolver معنایی cross-record؛ validator است نه reference trading engine. |
| `evidence_hash_contract.py` | F04/F07 | EXISTS | پیاده‌سازی hash contract برای evidence artifactها. |
| `evidence_hash_known_answer_vectors.json` | F07 | EXISTS / FIXTURE | known-answer vectors برای hash tests. |
| `evidence_schema_smoke_cases.json` | F07 | EXISTS / FIXTURE | نمونه‌های مثبت/منفی smoke برای evidence schema. |
| `identity_contract.py` | F04/F07 | EXISTS | helper/contract منطق identity. |
| `identity_smoke_bundle.json` | F07 | EXISTS / FIXTURE | fixture smoke برای identity. |
| `reference_model.py` | F06/F07 | EXISTS | ابزار/مدل مرجع در دامنه تستی تعریف‌شده؛ وضعیت و coverage آن باید از review و test evidence خوانده شود، نه از نام فایل. |
| `requirements-identity.txt` | F14 | EXISTS | dependency pin/constraint برای مسیر identity. |
| `requirements-schema.txt` | F14 | EXISTS | dependencyهای schema validation؛ محیط اجرا باید مطابق راهنمای local bridge باشد. |
| `rp01_evidence_integrity.py` | F05/F07 | EXISTS | specialist validator برای evidence integrity در RP-01. |
| `rp01_source_correction.py` | F05/F07 | EXISTS | specialist validator برای SourceCorrection. |
| `rp01_source_swing.py` | F05/F07 | EXISTS | specialist validator برای source/swing در RP-01. |
| `semantic_smoke_bundle.json` | F07 | EXISTS / FIXTURE | fixture semantic smoke. |
| `schema_smoke_cases.json` | F07 | EXISTS / FIXTURE | fixtureهای مثبت/منفی schema validation. |
| `test_cross_record_resolver.py` | F07 | EXISTS | آزمون resolver cross-record، شامل رفتارهای مثبت و منفی تعریف‌شده. |
| `test_evidence_hash_contract.py` | F07 | EXISTS | تست hash contract و known-answer vectors. |
| `test_identity_contract.py` | F07 | EXISTS | تست identity contract. |
| `test_phase5a_traceability_audit.py` | F07 | EXISTS | تست audit traceability Phase 5A. |
| `test_phase5b5_c1_c2_e2e.py` | F07 | EXISTS | تست end-to-end smoke مربوط به C1/C2. |
| `test_rp01_evidence_integrity.py` | F07 | EXISTS | تست specialist evidence integrity. |
| `test_rp01_source_correction.py` | F07 | EXISTS | تست specialist SourceCorrection. |
| `test_rp01_source_swing.py` | F07 | EXISTS | تست specialist source/swing. |
| `test_validate_semantics.py` | F07 | EXISTS | تست semantic validation. |
| `tests/test_reference_model.py` | F06/F07 | EXISTS | تست‌های مدل مرجع در زیرپوشه tests. |
| `validate_evidence_schema.py` | F07 | EXISTS | اعتبارسنج schema evidence و smoke cases. |
| `validate_identity.py` | F07 | EXISTS | validator هویت. |
| `validate_schema.py` | F07 | EXISTS | validator schemaهای CISD؛ مرجع اجرا از Local Validation Bridge. |
| `validate_semantics.py` | F07 | EXISTS | validator معنایی CISD؛ نباید با LOC دوباره پیاده‌سازی شود. |

### 4.10 Local Validation Bridge implementation — `tools/local-validation/` (12 فایل)

| Path | Family | Status | مسئولیت |
|---|---|---|---|
| `README_FA.md` | F07/F10 | EXISTS | راهنمای فارسی sync/validation محلی، prerequisiteها و گردش‌کار اجرا. |
| `Run-LocalValidation.ps1` | F07/F10 | EXISTS | orchestrator موجود local validation؛ wrapper مرکب است و نباید بدون تحلیل side effect به‌عنوان job عمومی LOC اجرا شود. |
| `Run-Phase4FIdentityValidationWithClipboard.ps1` | F07 | EXISTS | runner validation هویت Phase 4F با capture گزارش/clipboard. |
| `Run-Phase5AClosureValidationWithClipboard.ps1` | F07 | EXISTS | runner validation closure مربوط به Phase 5A. |
| `Run-Phase5B3ValidationWithClipboard.ps1` | F07 | EXISTS | runner integrated validation Phase 5B3. |
| `Run-Phase5B4ValidationWithClipboard.ps1` | F07 | EXISTS | runner validation Phase 5B4. |
| `Run-Phase5B5ValidationWithClipboard.ps1` | F07 | EXISTS | runner validation Phase 5B5. |
| `Run-Phase5B_RP01EvidenceIntegrityValidationWithClipboard.ps1` | F07 | EXISTS | runner RP-01 Evidence Integrity. |
| `Run-Phase5B_RP01SourceSwingValidationWithClipboard.ps1` | F07 | EXISTS | runner RP-01 Source/Swing. |
| `Run-SchemaValidationWithClipboard.ps1` | F07 | EXISTS | runner schema/semantic report capture؛ نام legacy ممکن است دامنه واقعی را کامل منعکس نکند. |
| `Sync-Repository.ps1` | F14/F10 | EXISTS | safe repository synchronization؛ state-changing و باید با policy خود اجرا شود. |
| `compile_ea.py` | F09/F07 | EXISTS / BLOCKED UNTIL EA SOURCE | adapter/ابزار compile؛ وجود آن به معنی وجود EA source یا اجرای موفق compile نیست. |

### 4.11 Project progress — `tools/project-progress/` (2 فایل)

| Path | Family | Status | مسئولیت |
|---|---|---|---|
| `render_progress.py` | F01/F13 | EXISTS | renderer مدل پیشرفت canonical به خروجی نمایشی README. |
| `test_render_progress.py` | F07 | EXISTS | تست renderer پیشرفت. |

---

## 5. فهرست فایل‌های آینده و ساختار هدف

این بخش **catalog برنامه‌ریزی‌شده** است، نه ادعای وجود فایل‌ها. فایل‌های جدید فقط با یک work package، مالک canonical، dependency، acceptance criteria و تصمیم ایجاد می‌شوند. پیش از ساخت هر مسیر باید tree و Knowledge Index دوباره بررسی شوند تا فایل موجود دوباره ساخته نشود.

### 5.1 خانواده F01 — Governance, Product & Architecture

| Planned path | Status | نقش/محتوا | وابستگی و معیار پذیرش |
|---|---|---|---|
| `docs/00_CONTROL_CENTER/QUANTFORGE_PRODUCT_MASTER_SPECIFICATION_FA.md` | EXISTS / APPROVED BASELINE v0.4.0 | تعریف محصول، users/actors، capabilities، scope، non-goals، release boundaries و معیار موفقیت | مرجع canonical تعریف محصول؛ پنج تصمیم اولیه QF-PROD-001..005 مصوب هستند |
| `docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_PRODUCT_CHARTER_FA.md` | EXISTS / APPROVED PRODUCT / TECHNICAL DIRECTION v1.1.1 / FOUNDATION SHELL ACCEPTED; FEATURE IMPLEMENTATIONS NOT IMPLEMENTED | هویت محصول Workbench، هفت capability domain، boundaries و lifecycle | مرجع canonical قابلیت‌ها و مرزهای Workbench؛ implementation status جداگانه evidence می‌شود |
| `docs/00_CONTROL_CENTER/QUANTFORGE_SYSTEM_ARCHITECTURE_FA.md` | EXISTS / TECHNICAL ARCHITECTURE BASELINE v0.4.0 / NOT IMPLEMENTED AS A COMPLETE SYSTEM | معماری منطقی/فیزیکی، لایه‌ها، component boundaries، data flow، trust boundaries، deployment و technology decisions | مشتق از Product Master v0.4.0؛ مکمل Workbench Charter v1.1.0 و مرجع canonical معماری فنی هدف |
| `docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_SIX_STAGE_BUILD_PLAN_FA.md` | EXISTS / OWNER APPROVED v1.0.1 / STAGE 1 IN PROGRESS; WB1-M01 ACCEPTED | برنامهٔ اجرایی شش‌مرحله‌ای Workbench، خروجی قابل مشاهدهٔ هر مرحله، Missionهای مرحلهٔ اول، Acceptance Gates و Arena delivery boundaries | مکمل Charter و System Architecture؛ جایگزین Roadmap P0–P9 یا مرجع معماری نیست |
| `docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_01_FA.md` | EXISTS / TECHNICALLY APPROVED MISSION BRIEF v1.0.0 / READY FOR ARENA DISPATCH / NOT EXECUTED | قرارداد فنی Mission نخست مرحلهٔ ۱؛ پوستهٔ runnable، UI، allowlist، تست، Evidence، stop conditions و ZIP delivery | زیرمجموعهٔ QF-WB-6؛ مجوز اجرایی محدود به همین Mission؛ implementation و acceptance فقط پس از شواهد Arena و بازبینی Alice |
| `docs/00_CONTROL_CENTER/QUANTFORGE_ARENA_THREE_SESSION_BUILD_PROGRAM_FA.md` | EXISTS / HISTORICAL / SUPERSEDED / NOT AN ACTIVE EXECUTION AUTHORIZATION | برنامه تاریخی سه‌جلسه‌ای Arena، M-0003..M-0005 و workflow مبتنی بر GitHub Agent/fork | تصمیم‌های جاری Arena Workspace ZIP Exchange و QF-GOV-002 بر این برنامه تاریخی مقدم‌اند؛ هیچ مأموریتی از وجود این سند مجاز نمی‌شود |
| `docs/00_CONTROL_CENTER/QUANTFORGE_COMPANY_OPERATING_MODEL_AND_LOCAL_EVIDENCE_PIPELINE_FA.md` | EXISTS / APPROVED BASELINE v1.4.3 | نقش‌ها، اختیارات، Workbench، Arena ZIP intake و QF-GOV-002 | مرجع canonical مدل عملیاتی و مستقیم‌سازی توسعه روزمره |
| `docs/00_CONTROL_CENTER/QUANTFORGE_DECISION_REGISTER_FA.md` | EXISTS / ACTIVE v1.14.5 | شناسه‌ها و status تصمیم‌های شرکت/محصول/معماری | Index تصمیم‌ها؛ rationale در اسناد canonical حوزه‌ای می‌ماند |
| `docs/00_CONTROL_CENTER/QUANTFORGE_ARENA_OFFLINE_WORKSPACE_AND_ARTIFACT_EXCHANGE_PROTOCOL_FA.md` | EXISTS / APPROVED WORKFLOW v1.1.0 / IMPLEMENTATION NOT STARTED | ZIP package, quarantine, manifest/hash/path validation و direct integration | مرجع canonical intake/security Arena؛ Arena write/approval/merge authority ندارد |
| همین سند: `QUANTFORGE_FILE_CATALOG_AND_SYSTEM_MAP_FA.md` | IN_PROGRESS در زمان ایجاد / سپس EXISTS | inventory، path ownership، family mapping، status، dependencies، planned file register و lifecycle | باید با tree واقعی و Knowledge Index همگام شود |
| `docs/00_CONTROL_CENTER/QUANTFORGE_ARCHITECTURE_DECISION_LOG.md` | PROPOSED / DEFERRED | فقط در صورت اثبات نیاز به تجمیع معماری؛ در حال حاضر Decision Register و سندهای canonical موجود را duplicate نکند | ایجاد فقط پس از audit ساختار تصمیم‌های فعلی |
| `docs/00_CONTROL_CENTER/QUANTFORGE_RELEASE_GOVERNANCE.md` | PROPOSED | release criteria، artifact signing، promotion، rollback و owner authorization | فقط اگر DEVELOPMENT_AND_VALIDATION_GOVERNANCE پوشش کافی ندهد |

### 5.2 خانواده F02 — Strategy Research & Specification

| Planned path | Status | نقش/محتوا | شرط ایجاد |
|---|---|---|---|
| `docs/03_STRATEGY/CISD_STRATEGY_SPECIFICATION.md` | EXISTS / DRAFT | مرجع فعلی است؛ نسخه دوم موازی ساخته نشود | ارتقا فقط با formal review و approval |
| `docs/03_STRATEGY/CISD_MARKET_STRUCTURE_MODEL.md` | PROPOSED | مدل مفهومی و state semantics بازار در صورت نبود مرجع واحد | ابتدا محتوای RP-02 تا RP-06 و موجودی schemaها reconcile شود |
| `docs/03_STRATEGY/CISD_SIGNAL_AND_SETUP_MODEL.md` | PROPOSED | تعریف setup، signal eligibility و separation بین context/trigger | تا زمانی که استراتژی تصویب نشده صرفاً proposal |
| `docs/03_STRATEGY/CISD_STRATEGY_VERSIONING_AND_CHANGELOG.md` | PROPOSED | تغییرات نسخه‌ای قواعد و compatibility | فقط در صورت نیاز واقعی به تاریخچه نسخه مستقل از Git |

### 5.3 خانواده F03 — Requirements & Acceptance

| Planned path | Status | نقش/محتوا | شرط ایجاد |
|---|---|---|---|
| `docs/04_REQUIREMENTS/CISD_REQUIREMENTS_REGISTER.md` | EXISTS | register فعلی؛ duplicate نشود | فقط توسعه در همان فایل |
| `docs/04_REQUIREMENTS/QUANTFORGE_PRODUCT_REQUIREMENTS.md` | PROPOSED | requirements سطح محصول فراتر از LOC | پس از Product Master و تعیین مالکیت نیازمندی |
| `docs/04_REQUIREMENTS/CISD_ACCEPTANCE_AND_RELEASE_GATES.md` | PROPOSED | تجمیع Gateهای acceptance اگر اسناد فعلی پراکنده و غیرقابل ردیابی باشند | نباید gateهای موجود در LOC-0 و governance را کپی کند |

### 5.4 خانواده F04 — Canonical Contracts & Schemas

| Planned path | Status | نقش/محتوا | شرط ایجاد |
|---|---|---|---|
| `docs/04_SCHEMAS/` schemaهای موجود | EXISTS | مالکیت canonical schemaها | فایل جدید فقط برای artifact contract جدید و مصوب |
| `docs/04_SCHEMAS/SCHEMA_VERSIONING_AND_COMPATIBILITY_POLICY.md` | PROPOSED | versioning، compatibility، deprecation و migration | بررسی نیاز موجود در schema governance قبل از ایجاد |
| `docs/04_SCHEMAS/CANONICAL_EVENT_CATALOG.md` | PROPOSED | index رویدادها و links به payload contracts | فقط index؛ متن schema را کپی نکند |
| `schemas/` در ریشه | DEFERRED | محل مشترک runtime schemas در صورت نیاز tooling/build | تا زمانی که canonical schemaها در docs هستند و import path مشخص نشده، پوشه جدید نساز |

### 5.5 خانواده F05 — Source Data & Evidence Ingestion

| Planned path | Status | نقش/محتوا | شرط ایجاد |
|---|---|---|---|
| `docs/05_DATA_SOURCE/SOURCE_PROVIDER_ADMISSION_POLICY.md` | PROPOSED | معیار پذیرش provider، provenance، coverage، revisions و finality | نام/مسیر نهایی پس از تصمیم؛ SOURCE_ADMISSION grammar نباید حدس زده شود |
| `docs/05_DATA_SOURCE/INSTRUMENT_SPECIFICATION_AND_CALENDAR_POLICY.md` | PROPOSED | instrument metadata، timezone، sessions، calendar closure و local time | با RP07 calendar proposal و source policy همسو شود |
| `docs/05_DATA_SOURCE/HISTORICAL_DATASET_LIFECYCLE.md` | PROPOSED | dataset creation, immutable manifest, correction/revision, retention | پس از مشخص شدن dataset contract |
| `src/quantforge/data/source_registry.py` | PLANNED | provider/source registry runtime | فقط پس از approved interface و تست contract |
| `src/quantforge/data/source_admission.py` | PLANNED | source admission logic | formal grammar و policy body باید approved باشد |
| `src/quantforge/data/canonical_candles.py` | PLANNED | candle revision normalization and point-in-time access | schema، timezone و correction semantics باید کامل باشد |
| `src/quantforge/data/dataset_manifest.py` | PLANNED | dataset provenance/coverage manifest | بر مبنای contract canonical؛ از ساخت schema موازی پرهیز |
| `tests/data/` | PLANNED | source, coverage, calendar, revision tests | positive, negative, adversarial fixtures |

### 5.6 خانواده F06 — Deterministic CISD & Market Core

| Planned path | Status | نقش/محتوا | شرط ایجاد |
|---|---|---|---|
| `src/quantforge/core/events.py` | PLANNED | typed domain events و event envelope adapter | قرارداد event و identity باید stable باشد |
| `src/quantforge/core/market_state.py` | PLANNED | state representation و transitions | state machine normative و traceable |
| `src/quantforge/core/swing_engine.py` | PLANNED | deterministic swing calculations | RP-01 approved semantics و fixtures |
| `src/quantforge/core/break_engine.py` | PLANNED | break reference/confirmation | RP-02 gate |
| `src/quantforge/core/directional_authority.py` | PLANNED | direction resolution | RP-03 gate |
| `src/quantforge/core/protected_structure.py` | PLANNED | protected structure initialization/reversal | RP-04 gate |
| `src/quantforge/core/continuation_engine.py` | PLANNED | BOS/MSS/consumption | RP-05 gate |
| `src/quantforge/core/lifecycle_engine.py` | PLANNED | freshness, invalidation, correction, replay | RP-06 gate |
| `src/quantforge/core/reference_model.py` | PLANNED | end-to-end deterministic reference model | specialist rules validated؛ independent oracle tests |
| `src/quantforge/core/replay.py` | PLANNED | replay and deterministic event reconstruction | correction/ordering/time invariants |
| `tests/core/` | PLANNED | golden vectors, property tests, metamorphic/adversarial tests | no-lookahead، determinism، correction/replay coverage |

**مرز مهم:** فایل فعلی `tools/cisd-validation/reference_model.py` در family validation inventory شده است. مسیر آینده `src/quantforge/core/reference_model.py` صرفاً طرح مقصد است؛ قبل از ایجاد باید معلوم شود آیا همان فایل موجود قابل ارتقاست یا انتقال/migration ارزش دارد. کپی موازی ممنوع.

### 5.7 خانواده F07 — Validation, Testing & Audit

| Planned path | Status | نقش/محتوا | شرط ایجاد |
|---|---|---|---|
| `tools/cisd-validation/` | EXISTS | validatorهای فعلی؛ canonical اجرا و تست در دامنه موجود | ابزارهای موازی نساز |
| `tests/` در ریشه | DEFERRED | تست‌های cross-package فقط در صورت نیاز واقعی به package layout | تست‌های موجود فعلاً کنار ابزار مالک باقی می‌مانند |
| `docs/08_VALIDATION/QUANTFORGE_VALIDATION_STRATEGY.md` | PROPOSED | test pyramid، validator independence، evidence policy | فقط در صورت عدم پوشش کافی در governance و bridge |
| `tools/validation-reporting/` | DEFERRED | reporting مشترک، اگر runnerهای فعلی تکرار واقعی و پرهزینه نشان دهند | ابتدا refactor حداقلی و test |
| `tests/fixtures/` | DEFERRED | shared fixtures cross-module | ownership و fixture versioning مشخص شود |

### 5.8 خانواده F08 — Research, Backtesting & Statistics

| Planned path | Status | نقش/محتوا | شرط ایجاد |
|---|---|---|---|
| `docs/06_RESEARCH/RESEARCH_PROTOCOL.md` | PROPOSED | research question، preregistration، hypothesis falsification و anti-overfit | بعد از stable reference model |
| `docs/06_RESEARCH/BACKTEST_AND_COST_MODEL_SPECIFICATION.md` | PROPOSED | spread، commission، swap، slippage، execution assumptions و fill model | نیازمند data source و broker assumptions شفاف |
| `docs/06_RESEARCH/WALK_FORWARD_AND_OOS_POLICY.md` | PROPOSED | train/validation/test split، sealed OOS و walk-forward | قبل از هر optimization |
| `src/quantforge/research/backtest_engine.py` | PLANNED | event-driven backtest | reference model + execution assumptions validated |
| `src/quantforge/research/cost_model.py` | PLANNED | explicit transaction costs | source/broker-specific input contracts |
| `src/quantforge/research/metrics.py` | PLANNED | return/risk/performance statistics | metric definitions + tests |
| `src/quantforge/research/walk_forward.py` | PLANNED | walk-forward orchestration | OOS governance |
| `src/quantforge/research/robustness.py` | PLANNED | sensitivity, ablation, robustness | protocol and reproducibility |
| `tests/research/` | PLANNED | synthetic known-answer tests and anti-lookahead tests | independent reference cases |

### 5.9 خانواده F09 — MT5 Integration & Expert Advisor

| Planned path | Status | نقش/محتوا | شرط ایجاد |
|---|---|---|---|
| `MQL5/Experts/QUANTFORGE-CISD/QUANTFORGE-CISD.mq5` | PLANNED | EA entry point | مراحل A-D/E و compile gate؛ فعلاً EA source وجود ندارد |
| `MQL5/Include/QUANTFORGE/Domain/` | PLANNED | MQL5 domain types / contracts | قراردادهای cross-language و parity tests |
| `MQL5/Include/QUANTFORGE/Adapters/MT5DataAdapter.mqh` | PLANNED | دریافت/نرمال‌سازی داده MT5 | ابتدا read-only adapter و data quality gate |
| `MQL5/Include/QUANTFORGE/Signals/` | PLANNED | signal detection interfaces | signal از risk و execution جدا بماند |
| `MQL5/Include/QUANTFORGE/Risk/` | PLANNED | risk checks و sizing interfaces | risk specification و tests قبل از سفارش |
| `MQL5/Include/QUANTFORGE/Execution/` | PLANNED | order lifecycle و broker adapter | فقط بعد از owner-approved execution gate |
| `MQL5/Include/QUANTFORGE/Persistence/` | PLANNED | state persistence/recovery | restart/reconciliation contract |
| `MQL5/Include/QUANTFORGE/UI/` | PLANNED | chart panel و diagnostics | presentation only؛ نباید domain logic را در UI قرار دهد |
| `tests/mt5/` | PLANNED | adapter parity, compile, Strategy Tester smoke | MetaEditor و terminal test evidence |
| `tools/mt5/` | DEFERRED | automation scripts برای compile/test/export | allowlist و threat model |

MQL5 EA و MT5 integration در وضعیت فعلی شروع نشده‌اند. وجود `tools/local-validation/compile_ea.py` فقط ابزار compile adapter را نشان می‌دهد، نه EA source یا compile success.

### 5.10 خانواده F10 — Local Control Center

**تصمیم معماری جاری:** LOC-0 specification موجود است؛ LOC-1 طرح اجرایی synthetic-only است. اولین پیاده‌سازی باید CLI/PowerShell + Python باشد. WPF به مرحله بعد موکول است.

| Planned path | Status | نقش/محتوا | شرط ایجاد |
|---|---|---|---|
| `tools/local-control-center/Run-LocalControlCenter.ps1` | PLANNED / LOC-1 | PowerShell 7 entry point/process supervisor | LOC-1 plan؛ explicit invocation |
| `tools/local-control-center/loc_contracts.py` | PLANNED / LOC-1 | generic LOC contracts helper؛ registry/params/manifest/task result | هیچ CISD domain rule در این ماژول کپی نشود |
| `tools/local-control-center/registry/jobs.json` | PLANNED / LOC-1 | versioned exact allowlist | script hash + source commit pin |
| `tools/local-control-center/schemas/job-registry.schema.json` | PLANNED / LOC-1 | closed registry schema | Draft 2020-12 و positive/negative tests |
| `tools/local-control-center/schemas/run-manifest.schema.json` | PLANNED / LOC-1 | run evidence manifest schema | manifest machine-readable source of truth |
| `tools/local-control-center/schemas/task-request.schema.json` | PLANNED / LOC-1 | structured task request | closed schema، no arbitrary command/path |
| `tools/local-control-center/schemas/task-result.schema.json` | PLANNED / LOC-1 | task result contract | status/exit/artifact consistency |
| `tools/local-control-center/jobs/synthetic_evidence_check.py` | PLANNED / LOC-1 | تنها job مجاز prototype | deterministic، synthetic-only، no network/MT5 |
| `tools/local-control-center/fixtures/synthetic/` | PLANNED / LOC-1 | deterministic synthetic JSON/binary inputs | بدون حساب/داده واقعی |
| `tools/local-control-center/tests/` | PLANNED / LOC-1 | Python contract و Windows PowerShell integration tests | acceptance suite و fail-closed negatives |
| `tools/local-control-center/README.md` | PLANNED / LOC-1 | setup/run/output/troubleshooting | commandها دقیق و reproducible |
| `apps/local-control-center/` | DEFERRED / LOC-5 | C#/WPF GUI shell | فقط بعد از پذیرش CLI/operations |
| `apps/local-control-center/QUANTFORGE.ControlCenter.sln` | DEFERRED / LOC-5 | WPF solution | GUI implementation gate |
| `apps/local-control-center/src/` | DEFERRED / LOC-5 | UI/presentation components | هیچ domain/validation duplication |
| `apps/local-control-center/tests/` | DEFERRED / LOC-5 | UI/integration tests | automation و accessibility requirements |

#### LOC-1 invariants که باید همراه فایل‌ها حفظ شوند

- PowerShell 7؛ بدون fallback خاموش به Windows PowerShell 5.1.
- Python از isolated interpreter مشخص؛ بدون global-Python fallback و بدون auto-install.
- فقط job ID/version ثبت‌شده؛ executor enum و path دقیق.
- sequential default؛ stop-on-failure و prerequisite gates.
- script SHA-256 pin و `script_source_commit` با two-commit pinning برای جلوگیری از self-reference.
- اجرای process با structured arguments؛ بدون shell command concatenation یا user-supplied executable path.
- stdout/stderr capture هم‌زمان، exit code، timeout، cancellation و process-tree termination.
- output root خارج repository در:
  `%LOCALAPPDATA%\QUANTFORGE-CISD\local-control-center\runs`
- manifest authoritative؛ report.md projection؛ checksum sidecar non-self-referential.
- fail-closed برای unknown/malformed/ambiguous/timeout/incomplete/tampered.
- no WPF، MT5، broker، Strategy Tester، GitHub export یا live trading در LOC-1.
- LOC-1 sandbox سیستم‌عامل نیست؛ باید unelevated اجرا شود و محدودیت شبکه/دسترسی بیش‌ازحد ادعا نشود.

### 5.11 خانواده F11 — Risk, Execution & Operational Safety

| Planned path | Status | نقش/محتوا | شرط ایجاد |
|---|---|---|---|
| `docs/07_EXECUTION/RISK_MODEL_SPECIFICATION.md` | PROPOSED | account/equity risk، sizing، limits، drawdown و exposure | strategy + instrument contract + cost model |
| `docs/07_EXECUTION/ORDER_LIFECYCLE_AND_RECONCILIATION.md` | PROPOSED | order state machine، retries، partial fills، broker reconciliation | پیش از هر execution implementation |
| `docs/07_EXECUTION/FAILSAFE_AND_KILL_SWITCH_POLICY.md` | PROPOSED | fail-closed، global stop، disconnect، stale data و emergency response | safety review و owner approval |
| `src/quantforge/risk/pre_trade_checks.py` | PLANNED | deterministic pre-trade controls | risk spec approved + tests |
| `src/quantforge/execution/order_state.py` | PLANNED | platform-neutral order lifecycle model | order contract approved |
| `tests/risk/` | PLANNED | boundary, overflow, exposure, failure tests | independent negative cases |

هیچ‌یک از این مسیرها در snapshot مبنا موجود نیستند؛ اجرای live به‌طور پیش‌فرض بسته است.

### 5.12 خانواده F12 — Shadow, Paper & Monitoring

| Planned path | Status | نقش/محتوا | شرط ایجاد |
|---|---|---|---|
| `docs/08_OPERATIONS/SHADOW_AND_PAPER_PROTOCOL.md` | PROPOSED | Shadow/Paper، evidence، acceptance و stop criteria | reference model + risk + platform adapters |
| `docs/08_OPERATIONS/INCIDENT_AND_RECOVERY_RUNBOOK.md` | PROPOSED | incident classes، response، recovery و audit | operational threat model |
| `src/quantforge/operations/monitoring.py` | PLANNED | health/latency/staleness metrics | telemetry contracts |
| `src/quantforge/operations/reconciliation.py` | PLANNED | internal vs platform state reconciliation | order lifecycle contract |
| `tests/operations/` | PLANNED | failure injection و recovery | simulated incidents |

### 5.13 خانواده F13 — Evidence, Reports & Knowledge

| Planned path | Status | نقش/محتوا | شرط ایجاد |
|---|---|---|---|
| `docs/08_VALIDATION/` | EXISTS | مالک گزارش‌های validation و audit | هر report باید commit/scope/limitations داشته باشد |
| `docs/00_CONTROL_CENTER/QUANTFORGE_CISD_CURRENT_SESSION_HANDOFF_FA.md` | EXISTS | snapshot جاری | به‌روزرسانی فقط هنگام تغییر پایدار |
| `docs/00_CONTROL_CENTER/QUANTFORGE_CISD_SESSION_HANDOFF_LOG_FA.md` | EXISTS | append-only transfer metadata | فقط انتقال واقعی |
| `docs/00_CONTROL_CENTER/PROJECT_PROGRESS_MODEL.json` | EXISTS | source of truth برای progress | وزن/Gateها فقط از این مدل |
| Local evidence root | EXISTS BY POLICY / OUTSIDE GIT | گزارش‌ها، manifests، logs، hashes | مسیرهای دقیق در LOC specification و local bridge |
| `docs/08_VALIDATION/EVIDENCE_RETENTION_AND_EXPORT_POLICY.md` | PROPOSED | retention، redaction، export classification | فقط اگر governance فعلی پوشش کافی ندارد |

### 5.14 خانواده F14 — CI, Release & Developer Tooling

| Planned path | Status | نقش/محتوا | شرط ایجاد |
|---|---|---|---|
| `.github/workflows/` | DEFERRED | CI برای schema/test/lint و documentation checks | threat review، permission minimization و owner-approved policy |
| `pyproject.toml` | PROPOSED | Python package/tooling config | پس از تعیین package boundaries و dependency policy |
| `ruff.toml` یا تنظیمات lint در pyproject | PROPOSED | lint/static quality | انتخاب یک محل canonical؛ نه دو تنظیم موازی |
| `mypy.ini` یا تنظیم type checking | PROPOSED | static typing checks | پس از تثبیت Python module architecture |
| `tools/release/` | DEFERRED | packaging, checksums, release manifests | release governance و owner approval |
| `CHANGELOG.md` | PROPOSED | release-level user-facing changes | فقط در صورت نیاز نسخه‌گذاری محصول؛ Git history و Decision Register جایگزین معنایی آن نیستند |

---

## 6. Dependency Map و ترتیب ساخت

### 6.1 ترتیب وابستگی محصول

| Gate/Phase | ورودی لازم | خروجی | چیزی که هنوز مجاز نیست |
|---|---|---|---|
| G0 Governance | authority، source of truth، change policy | کنترل پایدار توسعه | انتشار main بدون مجوز |
| G1 Strategy & Requirements | strategy rules، source refs، requirement IDs | specification قابل‌آزمون | پیاده‌سازی قواعد مبهم |
| G2 Source & Contracts | source admission، identity، calendar، schema، lineage | canonical data/evidence | backtest با داده فاقد provenance |
| G3 RP-01..RP-06 | contracts و invariants | specialist validators و reference semantics | ادعای هسته کامل بدون coverage |
| G4 Deterministic Reference Model | specialist semantics و replay | end-to-end deterministic model | نتیجه‌گیری سودآوری |
| G5 Research & Statistics | model، datasets، costs، OOS protocol | empirical evidence | tuning روی sealed OOS |
| G6 MT5 Integration | validated model و platform contract | read-only adapter سپس signal-capable EA | سفارش زنده |
| G7 Risk/Shadow/Paper | execution/risk contracts | non-live operational evidence | عبور خودکار به live |
| G8 Release Review | فنی + آماری + امنیت + عملیات | release eligibility recommendation | live authorization بدون مالک |

### 6.2 Dependency graph

```mermaid
flowchart TD
  G0[Governance & Authority] --> G1[Strategy & Requirements]
  G1 --> G2[Source Evidence & Contracts]
  G2 --> G3[RP-01 to RP-06 Validation]
  G3 --> G4[Deterministic Reference Model]
  G4 --> G5[Research & Statistical Evaluation]
  G5 --> G6[MT5 Adapter & EA]
  G6 --> G7[Risk / Shadow / Paper]
  G7 --> G8[Independent Release Review]
  G8 --> G9[Explicit Owner Authorization]
  G0 --> LOC0[Local Control Center LOC-0]
  LOC0 --> LOC1[LOC-1 Synthetic CLI]
  LOC1 --> LOC2[Evidence Hardening]
  LOC2 --> LOC3[Read-only MT5 Adapter]
  LOC3 --> LOC4[Explicit Evidence Export]
  LOC4 --> LOC5[WPF Shell]
  LOC5 --> LOC6[Research / Tester Adapters]
```

LOC roadmap مسیر عملیاتی جدا اما مکمل است. LOC نمی‌تواند Gateهای دامنه معاملاتی را جایگزین کند.

### 6.3 دو مسیر که نباید با هم اشتباه شوند

- **CISD product path:** semantics -> data -> reference model -> research -> MT5 -> risk/operations.
- **Local Control Center path:** requirements/threat model -> synthetic CLI -> manifest/evidence -> read-only adapters -> explicit export -> WPF.

LOC-1 می‌تواند پیش از کامل‌شدن EA ساخته شود، زیرا prototype آن synthetic-only است؛ اما حق ندارد اجرای EA یا اعتبار استراتژی را ادعا کند.

---

## 7. ماتریس مالکیت canonical و جلوگیری از duplication

| موضوع | Canonical owner | اسنادی که فقط ارجاع می‌دهند |
|---|---|---|
| Boot / per-response checkpoint | `AI_START_HERE_AND_OPERATING_PROTOCOL_FA.md` | Handoff، README، این Catalog |
| نقشه دانش و deduplication | `QUANTFORGE_CISD_PROJECT_KNOWLEDGE_INDEX_FA.md` | سایر indexها |
| وضعیت فعلی و next action | `QUANTFORGE_CISD_CURRENT_SESSION_HANDOFF_FA.md` | پاسخ اتاق، README |
| تاریخچه انتقال | `QUANTFORGE_CISD_SESSION_HANDOFF_LOG_FA.md` | Handoff جاری |
| تصمیم‌های پایدار | `QUANTFORGE_DECISION_REGISTER_FA.md` + سند rationale canonical؛ تصمیم‌های محصول QF-PROD در Product Master | Handoff، Catalog |
| تعریف محصول، outcomes و scope | `QUANTFORGE_PRODUCT_MASTER_SPECIFICATION_FA.md` | System Architecture، Catalog، Handoff، Decision Register |
| معماری فنی سیستم، components، interfaces و deployment | `QUANTFORGE_SYSTEM_ARCHITECTURE_FA.md` | Engineering Architecture & Roadmap، Product Master، LOC specifications، Catalog، Handoff |
| معماری کلان/roadmap | `QUANTFORGE_CISD_ENGINEERING_ARCHITECTURE_AND_ROADMAP_FA.md` | Product Master، System Architecture، Catalog |
| روش اجرای WB1-M04 و مرز Agentها | `QF-WB1-M04-EXECUTION-ADDENDUM-001.md` | فقط روش تحویل مهندسی Mission v0.1.0؛ ۲۲ AC و ۲۶ مسیر immutable؛ Owner Approval Record و Decision Register مرجع اختیار هستند |
| مدل عملیاتی/LOC | `QUANTFORGE_COMPANY_OPERATING_MODEL_AND_LOCAL_EVIDENCE_PIPELINE_FA.md` | LOC requirements/plan |
| قواعد CISD | `docs/03_STRATEGY/` و تصمیم‌های RP مربوط | requirements، code، report |
| requirements | `docs/04_REQUIREMENTS/` و traceability مربوط | strategy، test report |
| schema/contracts | `docs/04_SCHEMAS/` | validator README، report |
| validation evidence | `docs/08_VALIDATION/` و local evidence root | Handoff فقط خلاصه |
| اجرای local | `tools/local-validation/` و در آینده LOC registry/runner | UI آینده |
| وزن progress | `PROJECT_PROGRESS_MODEL.json` | README rendered output |
| LOC acceptance | `LOC-0_SPECIFICATION_AND_ACCEPTANCE.md` | LOC-1 plan، future app |

اگر مالکیت یک موضوع مبهم شد، ابتدا Knowledge Index و Decision Register اصلاح/تکمیل شوند؛ فایل جدید صرفاً برای رفع ابهام ایجاد نشود.

---

## 8. وضعیت واقعی پروژه در snapshot مرجع Merge Commit #13

### 8.1 تأییدشده در ساختار مخزن

- Governance، Knowledge Index، Handoff، Decision Register و Architecture/Roadmap وجود دارند.
- Strategy Specification وجود دارد اما DRAFT / NOT APPROVED است.
- Requirements register و traceability اسناد وجود دارند.
- خانواده گسترده schema و RP-07 contractها وجود دارند.
- ابزارهای Python validation و PowerShell local validation موجودند.
- LOC Product Requirements و LOC-0 specification وجود دارند.
- LOC-1 implementation plan وجود دارد، اما خودش تصریح می‌کند که implementation هنوز انجام نشده است.
- مسیر EA source در tree مبنا وجود ندارد.
- مسیرهای `src/`، `MQL5/`، `apps/`، `tests/` در ریشه در tree مبنا وجود ندارند.
- مسیرهای آینده در بخش 5 صرفاً طرح و catalog هستند.

### 8.2 ادعاهایی که این snapshot ثابت نمی‌کند

- تکمیل همه قواعد CISD یا تصویب Strategy Specification.
- تکمیل همه RP-01..RP-06.
- وجود reference model end-to-end production-ready.
- وجود dataset تاریخی پذیرفته‌شده و point-in-time clean.
- سودآوری، robustness یا آمادگی تجاری استراتژی.
- وجود EA، compile موفق، Strategy Tester، demo/broker validation یا live readiness.
- وجود LOC-1 executable prototype، WPF desktop app یا اجرای موفق synthetic acceptance.
- وجود CI pipeline فعال یا release package.

### 8.3 وضعیت گیت‌ها

| Area | Status | Next evidence needed |
|---|---|---|
| Governance & source of truth | ACTIVE / EXISTS | حفظ consistency و Handoff |
| Strategy specification | DRAFT / NOT APPROVED | حل ambiguity، formal review و approval |
| Requirements/traceability | EXISTS / INCREMENTAL | تکمیل trace به invariants و acceptance |
| RP-07 contracts | SUBSTANTIAL / INCREMENTAL | رفع gapهای باقیمانده و conformance |
| RP-01 source/swing | IMPLEMENTED IN PART / reported aggregate evidence exists | بررسی آخرین validation report و branch HEAD تازه |
| RP-02..RP-06 | CONTRACT/DECISION WORK EXISTS; completion must be assessed per Gate | specialist validation و evidence هر RP |
| Reference Model | PARTIAL TOOLING / NOT CLAIMED COMPLETE | coverage review و end-to-end deterministic replay |
| Historical research | NOT_STARTED AS FULL ENGINE | accepted dataset، cost model، protocol |
| MT5/EA | NOT_STARTED | مراحل بالادستی + separate adapter/compile gate |
| Risk/Execution | NOT_SPECIFIED AS COMPLETE | formal spec و independent tests |
| Shadow/Paper | NOT_STARTED | EA + risk + monitoring |
| LOC-0 | SPECIFIED; documentation gates reviewed | هیچ‌کدام از اینها LOC executable نیست |
| LOC-1 | PLANNED / NOT IMPLEMENTED | synthetic-only CLI implementation and Windows acceptance |
| WPF | DEFERRED | LOC-1 accepted and UI requirements |
| CI/Release | LIMITED / NOT ESTABLISHED AS FULL PIPELINE | policy, workflows, security review |

---

## 9. File Lifecycle و قواعد ایجاد/تغییر

### 9.1 پیش از ساخت فایل جدید

1. مسیر و نام در tree واقعی branch بررسی شود.
2. Knowledge Index برای canonical owner بررسی شود.
3. Decision Register و اسناد معماری/requirements مرتبط خوانده شوند.
4. مشخص شود فایل جدید یک مفهوم مستقل دارد یا duplicate یک سند موجود است.
5. برای فایل، حداقل metadata ثبت شود: ID، Version، Status، Owner، Scope، Parent/Source، Dependencies و Acceptance.
6. status مناسب تعیین شود؛ PLANNED با IMPLEMENTED یا VALIDATED اشتباه نشود.
7. فایل جدید یا تغییرات مرتبط در یک بسته منسجم مستقیماً روی `assistant/direct-development` اضافه و Commit شود؛ PR روزمره برای شاخه توسعه ایجاد نمی‌شود. PR به `main` فقط با اجازه صریح Taha برای release candidate مجاز است.

### 9.2 Metadata پیشنهادی برای اسناد canonical جدید

```yaml
document_id: QF-<DOMAIN>-<SEQUENCE>
version: 0.1.0
status: DRAFT
created: YYYY-MM-DD
owner: <canonical owner>
scope: <bounded scope>
parent_documents:
  - <path>
dependencies:
  - <path-or-contract-id>
approval_authority: <role>
acceptance_criteria:
  - <testable criterion>
```

این metadata template الزام retroactive برای بازنویسی همه اسناد فعلی نیست؛ برای فایل‌های جدید و تغییرات ساختاری استفاده شود.

### 9.3 تغییر نام یا جابه‌جایی فایل

- مسیرهای فعلی حفظ شوند مگر migration با دلیل مشخص تصویب شود.
- در rename، تمام markdown links، references در Python/PowerShell، CI، manifests و Handoff بررسی شوند.
- حذف فایل تاریخی فقط پس از اثبات supersession و نبود reference انجام شود.
- شماره‌گذاری فعلی `04_REQUIREMENTS` و `04_SCHEMAS` تکراری است؛ فعلاً تغییر نکند. اصلاح احتمالی نیازمند migration مستقل، link audit و work package با تغییر مستقیم روی شاخه توسعه است؛ branch جدا یا PR روزمره ایجاد نمی‌شود.

### 9.4 تعریف Done برای یک فایل/ماژول

- مالک canonical روشن است.
- منبع و dependency مشخص‌اند.
- محتوا با decision/requirement مرتبط trace می‌شود.
- acceptance criteria قابل آزمون‌اند.
- status واقع‌گرا و شواهد مناسب دارد.
- لینک‌های داخلی و ارجاعات معتبرند.
- فایل با سند موجود دیگر تضاد یا duplication ندارد.
- در صورت کد: tests اجرا شده‌اند و report commit دقیق را مشخص می‌کند.
- در صورت contract: positive، negative و compatibility cases مشخص‌اند.

---

## 10. ریسک‌های معماری و کنترل‌های لازم

| Risk | پیامد | کنترل |
|---|---|---|
| Catalog drift | فایل یا وضعیت اشتباه معرفی می‌شود | tree inventory مجدد در هر بسته ساختاری |
| Specification/code drift | implementation با rule متفاوت می‌شود | canonical ownership + traceability |
| Duplicate validators | نتایج متناقض و maintenance cost | reuse Local Validation Bridge |
| Validator به‌جای reference engine | validation code به‌اشتباه موتور معاملاتی تلقی می‌شود | separation of concerns و مستقل‌بودن oracle |
| Proposal به‌عنوان قانون | semantics ساختگی و false PASS | status labeling و authority review |
| Lookahead/data leakage | backtest غیرواقعی | point-in-time data، replay و OOS governance |
| Hash بدون provenance | integrity اشتباه با authenticity اشتباه گرفته می‌شود | lineage، source admission و trust model |
| AI runtime dependency | build/run به سرویس خارجی وابسته می‌شود | deterministic local-first tooling؛ بدون AI dependency |
| Unbounded local execution | command/script injection و تخریب فایل | allowlisted jobs، fixed executors، least privilege |
| MT5 integration زودهنگام | کدنویسی بر پایه semantics ناپایدار | مراحل A تا E پیش از F |
| Live execution زودهنگام | ریسک سرمایه و کنترل ناکافی | default closed، risk gate و owner authorization |
| Excessive file proliferation | اسناد تکراری و maintenance debt | create-file review و canonical owner |

---

## 11. راهنمای استفاده از این سند برای عامل مهندسی آینده

هر عامل/اتاقی که پروژه را ادامه می‌دهد باید:

1. ابتدا `AI_START_HERE_AND_OPERATING_PROTOCOL_FA.md` را بخواند.
2. سپس Knowledge Index و Current Session Handoff را بخواند.
3. HEAD واقعی branch را بررسی و تغییرات بعد از Handoff را مطالعه کند.
4. این File Catalog را برای شناخت path ownership و خانواده‌ها بخواند.
5. سند canonical موضوع کار را باز کند؛ به توضیح کوتاه این Catalog اکتفا نکند.
6. status فایل را از tree و شواهد به‌روز کند؛ متن snapshot را حقیقت دائمی فرض نکند.
7. یک work package فعال و bounded نگه دارد.
8. در هر تغییر ساختاری، Catalog و Knowledge Index را در همان بسته یا checkpoint هماهنگ کند.
9. در پایان هر پاسخ مرتبط، PER-RESPONSE CHECKPOINT را اجرا کند.
10. هرگز فایل آینده را موجود، test نوشته‌شده را اجراشده، یا تست اجراشده را PASS اعلام نکند.

### ترتیب مطالعه بر اساس نوع مأموریت

| مأموریت | اسناد شروع |
|---|---|
| هر کار جدید | AI Start Here -> Knowledge Index -> Handoff -> HEAD |
| Strategy/CISD rules | Strategy Specification -> RP decisions -> requirements/traceability -> invariants |
| schema/identity/evidence | schemaهای مرتبط -> schema gap audit -> validation matrix -> tests |
| validator implementation | Local Validation Bridge -> ابزار/تست موجود -> acceptance report |
| LOC-1 | Company Operating Model -> Decision Register -> Product Requirements -> LOC-0 -> LOC-1 plan |
| معماری کل محصول | Engineering Architecture/Roadmap -> Company Operating Model -> Product Master (پس از ایجاد) -> System Architecture (پس از ایجاد) |
| MT5/EA در آینده | Strategy/Reference Model gates -> MT5 contracts -> Risk/Execution specs -> compile/test policy |
| research/backtest | source admission + dataset contracts -> reference model -> cost/OOS protocol |

---

## 12. به‌روزرسانی و کنترل نسخه این Catalog

این سند یک فایل زنده است؛ اما تغییراتش باید مبتنی بر تغییر واقعی باشد.

### Triggerهای به‌روزرسانی

- ایجاد، حذف، rename یا move هر فایل.
- تغییر canonical owner یک موضوع.
- تغییر status یک ماژول از PLANNED به IMPLEMENTED یا VALIDATED.
- تصویب/رد یک proposal که در نقشه آینده اثر دارد.
- تغییر dependency graph یا release gate.
- ایجاد family جدید یا تغییر مرز خانواده‌ها.
- اصلاح شمارش snapshot یا branch/HEAD مبنای موجودی.

### فیلدهای اجباری برای هر تغییر عمده

- تاریخ و commit مبنا
- مسیر/شناسه تغییرکرده
- status قبل و بعد
- دلیل تغییر
- تصمیم/requirement مرتبط
- dependencyها
- evidence یا acceptance
- migration/compatibility impact
- owner/reviewer

### تاریخچه نسخه

| Version | Date | Change |
|---|---|---|
| 0.1.0 | 2026-11-25 | ایجاد baseline اولیه بر اساس tree پیش از افزودن Catalog؛ 130 فایل و 14 خانواده معنایی. |
| 0.2.0 | 2026-11-25 | ممیزی پس از Merge PR #13؛ snapshot به Merge Commit `65b1325fabf99686c63444dca2c943956d6dfaa9` ارتقا یافت؛ موجودی 131 فایل/13 پوشه/144 entry شد و خود Catalog نیز به inventory افزوده شد. |
| 0.3.0 | 2026-11-25 | ثبت Product Master Specification به‌عنوان سند canonical جدید در خانواده F01 و ماتریس مالکیت؛ baseline شمارش 131 فایل همچنان snapshot تاریخی PR #13 است و این نسخه آن را بازنویسی نمی‌کند. |
| 0.4.0 | 2026-11-25 | ثبت وضعیت APPROVED BASELINE برای Product Master v0.2.0 و مالکیت تصمیم‌های محصول QF-PROD-001..005؛ baseline شمارش 131 فایل همچنان snapshot تاریخی PR #13 است. |
| 0.5.0 | 2026-11-25 | ثبت System Architecture v0.1.1 به‌عنوان مرجع canonical معماری فنی و اصلاح مسیر/status Product Master؛ snapshot موجودی 131 فایل همچنان baseline تاریخی PR #13 است. |
| 0.5.1 | 2026-11-25 | همگام‌سازی نسخه System Architecture به v0.1.2 و Product Master به v0.2.1 در Catalog؛ inventory count همچنان snapshot تاریخی PR #13 است. |
| 0.5.2 | 2026-11-25 | همگام‌سازی نسخه System Architecture به v0.1.3 پس از اصلاح مرجع Decision Register؛ inventory count همچنان snapshot تاریخی PR #13 است. |
| 0.6.0 | 2026-11-26 | ثبت فایل ریشه `00_QUANTFORGE_NEXT_ROOM_PROMPT_FA.md` در inventory؛ شمارش 131 فایل/13 پوشه همچنان baseline تاریخی commit `65b1325...` است و برای ادعای تعداد جاری، Tree کامل باید جداگانه refresh شود. |

---

## 13. جمع‌بندی اجرایی

- **مخزن در snapshot مرجع Merge Commit #13:** 131 فایل قابل ردیابی؛ شامل خود این Catalog.
- **خانواده‌های معنایی هدف:** 14 خانواده.
- **مرکز ثقل فعلی:** Governance، Strategy/Requirements، Canonical Schemas، RP-07 contracts، Validation tooling و LOC-0/LOC-1 design.
- **بزرگ‌ترین مسیر مهندسی بعدی:** تکمیل semantic gates و deterministic reference model؛ سپس research/statistics؛ سپس MT5/EA و Risk/Operations.
- **زیرسیستم orchestration محلی:** LOC-1 synthetic CLI تحت معماری Workbench؛ implementation هنوز NOT IMPLEMENTED؛ بدون arbitrary shell یا GitHub export.
- **اصل محصول:** سیستم باید deterministic، evidence-driven، modular، testable، auditable و fail-closed باشد.
- **اصل انتشار:** هیچ PASS فنی به‌تنهایی مجوز سودآوری، انتشار یا معامله زنده نیست.

این Catalog نقشه و index است؛ اسناد canonical معرفی‌شده در آن همچنان مرجع جزئیات و تصمیم‌های هر حوزه‌اند.


## 14. Current live inventory refresh — 2026-11-28

### 14.1 Exact source

- Repository: tahanazliyan/QUANTFORGE-CISD
- Branch: assistant/direct-development
- Commit: 1a81f83ec12429cda774a885d576e1d970342d3d
- Tree SHA: ec297842f0dbaad82891f0690ff50c552e9585c4
- Recursive Tree entries: 162
- Blob/file entries: 146
- Directory entries: 16
- Tree truncated: false

The detailed 131-file table in §4 is retained as the historical PR #13 inventory snapshot. The following five net files were added between that snapshot commit and the current baseline:
- 00_QUANTFORGE_NEXT_ROOM_PROMPT_FA.md
- docs/00_CONTROL_CENTER/QUANTFORGE_ARENA_THREE_SESSION_BUILD_PROGRAM_FA.md
- docs/00_CONTROL_CENTER/QUANTFORGE_LOCAL_AGENT_RUNTIME_AND_ZERO_COST_POLICY_FA.md
- docs/00_CONTROL_CENTER/QUANTFORGE_PRODUCT_MASTER_SPECIFICATION_FA.md
- docs/00_CONTROL_CENTER/QUANTFORGE_SYSTEM_ARCHITECTURE_FA.md

Current file-type counts at the PR #30 merge snapshot: 94 Markdown, 10 JSON, 27 Python, 11 PowerShell, 2 TXT, 1 SVG and 1 .gitignore. The baseline report in docs/10_REPOSITORY_GOVERNANCE/EVIDENCE/QF-REPO-001/QF_REPOSITORY_BASELINE_AUDIT.md contains the full path and branch inventory.

### 14.2 Workbench and Arena files

The Workbench Product Charter and Arena Offline Workspace & Artifact Exchange Protocol are introduced by QF-REPO-001. Their paths and ownership are recorded in the updated Knowledge Index. The audit evidence package is snapshot-specific and is not a permanent product specification.

### 14.3 Status discipline

This Catalog is a physical inventory and ownership map. A listed file does not prove its contents are approved, implemented or validated. Workbench and Arena ZIP Exchange remain NOT IMPLEMENTED at this baseline.


### 14.4 QF-REPO-001 documentation package inventory

The QF-REPO-001 feature snapshot adds ten files to the 136-file baseline:
- docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_PRODUCT_CHARTER_FA.md
- docs/00_CONTROL_CENTER/QUANTFORGE_ARENA_OFFLINE_WORKSPACE_AND_ARTIFACT_EXCHANGE_PROTOCOL_FA.md
- docs/10_REPOSITORY_GOVERNANCE/EVIDENCE/QF-REPO-001/QF_REPOSITORY_BASELINE_AUDIT.md
- docs/10_REPOSITORY_GOVERNANCE/EVIDENCE/QF-REPO-001/QF_CANONICAL_DOCUMENT_OWNERSHIP_MATRIX.md
- docs/10_REPOSITORY_GOVERNANCE/EVIDENCE/QF-REPO-001/QF_DOCUMENTATION_CONSISTENCY_AUDIT.md
- docs/10_REPOSITORY_GOVERNANCE/EVIDENCE/QF-REPO-001/QF_DECISION_TRACEABILITY_REPORT.md
- docs/10_REPOSITORY_GOVERNANCE/EVIDENCE/QF-REPO-001/QF_REFERENCE_AND_LINK_VALIDATION_REPORT.md
- docs/10_REPOSITORY_GOVERNANCE/EVIDENCE/QF-REPO-001/QF_REPOSITORY_CHANGELOG.md
- docs/10_REPOSITORY_GOVERNANCE/EVIDENCE/QF-REPO-001/QF_REPOSITORY_INTEGRITY_ACCEPTANCE_REPORT.md
- docs/10_REPOSITORY_GOVERNANCE/EVIDENCE/QF-REPO-001/QF_REPO_001_EVIDENCE_MANIFEST.json

The evidence package is a snapshot-specific audit record. It does not create additional product or architecture authorities.


## Version history — inventory refresh

| Version | Date | Change |
|---|---|---|
| 0.7.0 | 2026-11-28 | Refresh the 131-file historical inventory to the 136-file live baseline and register Workbench/Arena governance ownership. |
| 0.8.0 | 2026-11-28 | Add QF-REPO-001 evidence package and update inventory snapshot to 146 files / 16 directories / 162 entries. |
| 0.9.0 | 2026-11-28 | Record PR #30 feature/base SHAs and the 146-file feature snapshot; this is a pre-merge delivery checkpoint. |
| 0.10.0 | 2026-11-28 | Refresh the PR #30 inventory checkpoint to the third-commit head b3a5c86...; three commits at that historical read. |
| 0.11.0 | 2026-11-28 | Refresh the PR #30 checkpoint to the four-commit head 9c4d1ad...; preserve the 146-file feature inventory. |
| 0.12.0 | 2026-11-28 | Refresh the current integration inventory to PR #30 merge commit 1a81f83...; record 146 blobs, 16 directories, 162 entries, current file types and 29-branch cleanup outcome. |
| 0.13.0 | 2026-11-28 | Repair version-history table structure and add the verified 147-file post-merge synchronization-branch snapshot. |
| 0.14.0 | 2026-11-28 | Refresh the current integration Tree to 151 blobs / 20 directories / 171 entries; record Workbench as primary shell, LOC as subsystem, and QF-GOV-002 direct-integration policy. |
| 0.24.0 | 2026-11-30 | Refresh active F01 canonical-version references and append the exact 086cf315 source inventory: 177 entries / 157 blobs / 20 directories / 3,322,130 blob bytes; exact-SHA Push and PR CI both SUCCESS. |
| 0.25.0 | 2026-11-30 | Refresh the exact pre-Step-2.3 source inventory at 95ec8051: 177 entries / 157 blobs / 20 directories / 3,333,995 blob bytes; register the Step 2.3 design checkpoint. |
| 0.26.0 | 2026-11-30 | Refresh the exact pre-Step-2.4 source inventory at 06524fae: 177 entries / 157 blobs / 20 directories / 3,359,785 blob bytes; register the Step 2.4 design checkpoint. |
| 0.27.0 | 2026-11-30 | Refresh the exact pre-Step-2.5 source inventory at d57f5dfb: 177 entries / 157 blobs / 20 directories / 3,386,696 blob bytes; register the Step 2.5 design checkpoint. |
| 0.28.0 | 2026-11-30 | Refresh the exact pre-Step-2.6 source inventory at 638e4242: 177 entries / 157 blobs / 20 directories / 3,409,851 blob bytes; register the Step 2.6 design checkpoint. |


### 14.5 Historical PR #30 delivery snapshot

Historical delivery checkpoint captured before PR #30 was merged; current lifecycle is recorded in §14.6 and later current-state addenda.

QF-REPO-001 was delivered as PR #30:
- URL: https://github.com/tahanazliyan/QUANTFORGE-CISD/pull/30
- Head branch: audit/qf-repo-001-20261128
- Head SHA at verification: 9c4d1ad1088a94663c62dc000c3958fbb9509099
- Base: assistant/direct-development
- Base SHA at verification: ae6d85dd96cd7856a47ff33eb874c3e2a9a34f29
- State: OPEN, not merged
- GitHub mergeability: true / clean at the latest read
- Reviews and check runs: none
- Effective branch-protection/ruleset enforcement: UNVERIFIED

This is a time-stamped delivery snapshot, not an instruction to merge.


## 14.6 PR #30 post-merge inventory and branch governance — 2026-11-28

### Integration snapshot

- Repository: tahanazliyan/QUANTFORGE-CISD.
- Branch: assistant/direct-development.
- Commit: 1a81f83ec12429cda774a885d576e1d970342d3d (PR #30 merge commit).
- Tree: ec297842f0dbaad82891f0690ff50c552e9585c4.
- Tree response: truncated=false; 162 total entries; 146 blobs/files; 16 directory entries; 2,986,076 bytes across blobs.
- File types: 94 Markdown, 10 JSON, 27 Python, 11 PowerShell, 2 TXT, 1 SVG and 1 .gitignore.
- All 10 JSON files fetched from this merge Tree parsed successfully. JSON parsing does not prove schema semantics or runtime behavior.

### Branch-ref cleanup checkpoint

- 29 obsolete branch refs were deleted after an exact SHA snapshot, 13 ancestor checks, 16 merged-PR checks and a live open-PR safeguard.
- The post-delete API read returned exactly three retained long-lived refs:
  - assistant/direct-development @ 1a81f83ec12429cda774a885d576e1d970342d3d
  - main @ 2cfe5ce1151132b0f4874fb70b87c3206d8543ca
  - arena/mission-1-foundation @ bd3de8d379b81a5872c2315ef863c2641a031dd1
- PR #1 and PR #2 remain OPEN and target main; neither was altered. main was not modified.
- A temporary branch audit/qf-repo-001-postmerge-20261128 was created for the historical follow-up synchronization PR #31. It was automatically removed after PR #31 was fast-forwarded into assistant/direct-development and is not a current branch.

### PR #30 lifecycle

- PR #30: CLOSED / MERGED on 2026-11-28 at 05:37:11 UTC.
- Base: assistant/direct-development @ ae6d85dd96cd7856a47ff33eb874c3e2a9a34f29.
- Head: audit/qf-repo-001-20261128 @ 03d1b4cb28a72247cc16f1f8b09615a00e99b7f2.
- Merge commit: 1a81f83ec12429cda774a885d576e1d970342d3d.
- The signed merge commit was verified by GitHub as valid.
- The earlier §14.5 PR OPEN/unmerged fields and version-history entries 0.9.0–0.11.0 are historical snapshots captured before merge. They are not current lifecycle state.

### Current limitations

- Effective branch-protection/ruleset enforcement remains UNVERIFIED because GitHub API reads returned 403. No security setting was changed.
- Full semantic review, Markdown anchor validation and external URL reachability remain incomplete.
- Workbench and Arena ZIP importer remain NOT IMPLEMENTED.
- The detailed post-merge evidence is in QF_REPO_001_POST_MERGE_VERIFICATION.md.

## 14.7 Historical post-merge synchronization review-branch inventory — 2026-11-28

- Branch: audit/qf-repo-001-postmerge-20261128.
- Verified branch checkpoint: 9bfe6889b5c80d52c61289e598aa4beb1029082e.
- Parent integration commit: 1a81f83ec12429cda774a885d576e1d970342d3d.
- Recursive Tree SHA at this checkpoint: f31cfbec16901fa3a7b5f3552dc6ead89c8c9ff6.
- Tree response: truncated=false; 163 entries; 147 blobs/files; 16 directory entries; 3,007,880 blob bytes.
- File types: 95 Markdown, 10 JSON, 27 Python, 11 PowerShell, 2 TXT, 1 SVG and 1 .gitignore.
- The one-file increase over the PR #30 merge snapshot is the new QF_REPO_001_POST_MERGE_VERIFICATION.md report. No runtime source, schema or validator file was added.
- This was a temporary review-branch snapshot, not the canonical integration inventory. The source branch was removed after PR #31 fast-forward integration; this section is historical only.

## 14.8 Current integration inventory and branch policy — 2026-11-28

### Exact source snapshot
- Repository: tahanazliyan/QUANTFORGE-CISD.
- Branch: assistant/direct-development.
- Commit: e20d0b2adb54833316b44fd24d565a8e2a08e910.
- Tree SHA: c2b603ded2ebad22f900c0f0b017915699ca8157.
- Recursive Tree: truncated=false; 171 total entries; 151 blobs/files; 20 directory entries; 3,074,172 blob bytes.
- File types: 96 Markdown, 10 JSON, 29 Python, 11 PowerShell, 2 TXT, 1 YAML, 1 SVG and 1 .gitignore.
- Branch refs: assistant/direct-development (routine development), main (owner-controlled release baseline), arena/mission-1-foundation (historical). Exactly three refs were returned.
- main: 2cfe5ce1151132b0f4874fb70b87c3206d8543ca; unchanged.
- PR #1 and PR #2 remain OPEN and target main; neither was modified. PR #31 is CLOSED / MERGED by fast-forward, with its temporary review branch removed.

### QF-GOV-002 current repository workflow
- Routine engineering, documentation, tests, tooling and accepted Arena package changes are committed directly to assistant/direct-development.
- No routine task/feature/mission/audit/review-package branch or PR to assistant/direct-development is created.
- Alice performs internal technical/adversarial review before commit; push-triggered repository-quality CI checks the exact SHA.
- QF-GOV-001 is limited to explicitly authorized exceptional PRs. A PR to main requires Taha's explicit release-candidate authorization, successful exact-SHA Check and explicit owner release approval.
- Branch-protection and Rulesets server-side enforcement remain UNVERIFIED due GitHub API 403 responses; no security settings were changed.

### Repository-quality checkpoint
- Run #46125210837 passed on commit e20d0b2adb54833316b44fd24d565a8e2a08e910.
- Scanned: 96 Markdown; 17 local Markdown/HTML targets; 0 missing paths; 0 invalid anchors; 0 raw HTML href/src attributes present; 28 external HTTP(S) references counted but not fetched; 10 JSON; 15 unit tests passed.
- Workbench application and Arena ZIP importer remain NOT IMPLEMENTED. The inventory records files and workflow evidence; it does not claim complete product behavior or trading validation.

The PR #30 and PR #31 snapshots in §§14.5–14.7 remain historical evidence. Section 14.8 is the e20d0b2... checkpoint; §14.9 supersedes it with the latest live Tree at e5581770....

## 14.9 — Latest live inventory checkpoint — 2026-11-28

### Exact source snapshot
- Repository: tahanazliyan/QUANTFORGE-CISD (Private).
- Branch: assistant/direct-development.
- Commit: e5581770a62253d03e019168e4393f9afee85429.
- Parent: bf3385622962d712e8d6a1a83e623650e2682eee.
- Tree SHA: ecd7470da7d2e0853a43e23326f7c6997feabae7.
- Recursive Tree: truncated=false; 171 entries; 151 blobs/files; 20 directory entries; 3,101,815 blob bytes.
- File types: 96 Markdown, 10 JSON, 29 Python, 11 PowerShell, 2 TXT, 1 YAML, 1 SVG and 1 .gitignore.
- Branch refs: assistant/direct-development @ e5581770a62253d03e019168e4393f9afee85429; main @ 2cfe5ce1151132b0f4874fb70b87c3206d8543ca; arena/mission-1-foundation @ bd3de8d379b81a5872c2315ef863c2641a031dd1.
- PR #1 and #2 remain OPEN and target main; PR #31 is CLOSED / MERGED by fast-forward. No new branch or PR was created for this checkpoint.

### Repository-quality Checkpoint
- Push run 46127940146 and existing PR #2 run 46127944462 both completed SUCCESS on the exact source SHA.
- Result: 96 Markdown files; 17 local Markdown/HTML targets; 0 missing targets; 0 invalid local anchors; 0 raw HTML href/src attributes; 10 JSON parsed; 17 unit tests passed.
- External HTTP(S) occurrences: 111 counted by the Validator. This is not a deduplicated unique-URL count and the Validator does not fetch external references.
- Workbench application and Arena ZIP importer remain NOT IMPLEMENTED. This inventory does not establish runtime, strategy or trading validation.

This §14.9 supersedes §14.8 as the latest inventory snapshot. Earlier inventory records remain historical and must not be rewritten as though they were captured at this commit.

## 14.10 — Continuity package direct-integration checkpoint — 2026-11-28

- Exact integration commit: 35342e4dcf7ce2da29eba78646fe642695bd6ae1.
- Parent: e5581770a62253d03e019168e4393f9afee85429.
- Commit Tree SHA: 3da7f0ed54d6b004e7869491636aa1c40d671cd8.
- Seven existing documentation/navigation/evidence files were updated directly on assistant/direct-development; no new branch or PR was created.
- Post-commit recursive inventory: 171 entries; 151 blobs/files; 20 directories; 3,117,280 blob bytes; truncated=false. File counts remain 96 Markdown, 10 JSON, 29 Python, 11 PowerShell, 2 TXT, 1 YAML, 1 SVG and 1 .gitignore.
- Push run 46134639632 and existing PR #2 run 46134643782 both completed SUCCESS on the exact commit; 17 unit tests passed, with 0 missing local targets and 0 invalid anchors.
- External HTTP(S) target count at this exact commit: 113 occurrences; not deduplicated and not fetched.

This section records the continuity checkpoint commit. The File Catalog's current inventory snapshot is not a claim that the product runtime or Arena ZIP importer has been implemented.

## 14.11 — Deduplicated URL inventory and current integration snapshot — 2026-11-28

- Exact source commit: 7185d5a6e7c89bf9afb8a1eb255652f6cbeff36d.
- Commit Tree SHA: 259b93cb900ffd8fbdf8a43f9c98d593e3e33af8.
- Recursive Tree: 173 entries; 153 blobs/files; 20 directories; 3,132,763 blob bytes; truncated=false.
- File types: 96 Markdown, 10 JSON, 31 Python, 11 PowerShell, 2 TXT, 1 YAML, 1 SVG and 1 .gitignore.
- Branches: assistant/direct-development @ 7185d5a6e7c89bf9afb8a1eb255652f6cbeff36d; main @ 2cfe5ce1151132b0f4874fb70b87c3206d8543ca; arena/mission-1-foundation @ bd3de8d379b81a5872c2315ef863c2641a031dd1.
- PR #1 and #2 remain OPEN and target main; PR #31 is CLOSED / MERGED. No routine branch or PR was added.
- New offline external URL inventory: 112 occurrences; 80 unique resource URLs after fragment removal. Source-file mapping is emitted in the repository-quality Action log; no URLs were fetched by this script.
- Latest exact-SHA Check runs 46135392718 (push) and 46135396096 (existing PR #2) both SUCCESS; 19 tests passed.

This section supersedes earlier current inventory checkpoints without rewriting the historical snapshots.

## 14.12 — Second-pass audit source inventory — 2026-11-28

- Exact source commit: 2ee47170d6c67e00a86933dad3b20a864b3ceb2f.
- Tree SHA: c44484d5fd051f5664e7ab6ea222d780b2e8547f.
- Recursive Tree: 173 entries; 153 blobs/files; 20 directories; 3,152,424 blob bytes; truncated=false.
- File types: 96 Markdown, 10 JSON, 31 Python, 11 PowerShell, 2 TXT, 1 YAML, 1 SVG and 1 .gitignore.
- Three long-lived branches: assistant/direct-development, main and historical arena/mission-1-foundation. PR #1/#2 remain OPEN to main; PR #31 CLOSED / MERGED.
- The exact external URL inventory is 112 occurrences / 80 unique resources; per-URL results are stored in QF_EXTERNAL_URL_AUDIT_RESULTS.json.
- QF-REPO-001 is READY FOR OWNER DISPOSITION because AC-010 remains BLOCKED / UNVERIFIED. No Workbench or Arena ZIP importer implementation is claimed.

## 14.13 — Final second-pass package inventory — 2026-11-28

- Exact tested commit: 84376fa4f4dfdad6b0ba514f97ad4d13e3f20f67.
- Tree SHA: 8ef61448a6cae34d01ef93127def85a23a0e18cd.
- Recursive Tree: 174 entries; 154 blobs/files; 20 directories; 3,219,607 blob bytes; truncated=false.
- File types: 96 Markdown, 11 JSON, 31 Python, 11 PowerShell, 2 TXT, 1 YAML, 1 SVG and 1 .gitignore.
- New QF-REPO-001 evidence: QF_EXTERNAL_URL_AUDIT_RESULTS.json; 80 unique resource URLs, 112 occurrences, all individually classified.
- Exact-SHA Push and existing PR #2 repository-quality Checks both SUCCESS; 19 tests passed.
- QF-REPO-001 remains READY FOR OWNER DISPOSITION / NOT COMPLETE while AC-010 is BLOCKED / UNVERIFIED.

## 14.14 — QF-REPO-001 Owner disposition and closure — 2026-11-28

- Owner record: `docs/10_REPOSITORY_GOVERNANCE/EVIDENCE/QF-REPO-001/QF_REPO_001_OWNER_DISPOSITION_2026-11-28.md` (Evidence ID QF-REPO-001-EV-09).
- Acceptance Report: `docs/10_REPOSITORY_GOVERNANCE/EVIDENCE/QF-REPO-001/QF_REPOSITORY_INTEGRITY_ACCEPTANCE_REPORT.md`, §17.
- Owner instruction: `AC-010 OWNER-DISPOSITION: ACCEPTED WITH LIMITATION`.
- QF-REPO-001 status: COMPLETE WITH OWNER-ACCEPTED LIMITATION.
- AC-010 is OWNER-DISPOSITIONED / ACCEPTED LIMITATION; server-side Branch Protection / Rulesets enforcement remains UNVERIFIED. No GitHub security setting, plan, visibility or permission changed.
- This record adds audit evidence only; no Workbench, Arena ZIP importer, strategy, trading, broker or account implementation/authorization is implied.

## 14.15 — Repository stewardship proposals — 2026-11-28

| File | Role | Status |
|---|---|---|
| `docs/00_CONTROL_CENTER/QUANTFORGE_REPOSITORY_HYGIENE_STANDARD_FA.md` | QF-REPO-002; proposed canonical standard for structure, lifecycle, dependency hygiene, quality gates and maintenance cadence | DRAFT / OWNER APPROVAL REQUIRED |
| `docs/00_CONTROL_CENTER/QUANTFORGE_NEXT_EXECUTION_ROADMAP_FA.md` | Two-layer execution sequencing: detailed rationale plus compressed dependency-driven work packages P0–P9 | DRAFT / OWNER REVIEW REQUIRED |

این اسناد جایگزین Product Master، System Architecture، Company Operating Model یا roadmap دامنه‌ای نمی‌شوند؛ اولی استاندارد بهداشت مخزن را پیشنهاد می‌کند و دومی ترتیب اجرایی را از اسناد مصوب استخراج می‌کند.


## 14.16 — Post-Roadmap reference refresh inventory — 2026-11-30

### Exact source snapshot

- Repository: `tahanazliyan/QUANTFORGE-CISD`.
- Branch: `assistant/direct-development`.
- Source HEAD: `086cf3156f8b125b2ccc88efddf85cf34c1be889`.
- Tree SHA: `f963abca7a126f5867d8e294627e174d0ad97ad4`.
- Recursive Tree: 177 entries; 157 blobs/files; 20 directory entries; 3,322,130 blob bytes; `truncated=false`.
- File types: 99 Markdown, 11 JSON, 31 Python, 11 PowerShell, 1 YAML, 1 SVG, 2 TXT and 1 `.gitignore`.
- `main`: `2cfe5ce1151132b0f4874fb70b87c3206d8543ca`; observed refs: `assistant/direct-development`, `main`, `arena/mission-1-foundation`.
- PR #1: OPEN / UNMERGED (`arena/mission-1-foundation` → `main`). PR #2: OPEN / UNMERGED (`assistant/direct-development` → `main`), head at this source SHA.
- Exact-SHA Push Run #54 (`46438244190`) and existing PR #2 Run #55 (`46438259464`) both completed SUCCESS.
- Branch summary returned `protected=false`; detailed Branch Protection read returned 403 and Rulesets read returned 403 (GitHub Pro or public visibility required). Effective server-side enforcement remains UNVERIFIED.
- Product Master v0.4.0, Workbench Charter v1.1.0, System Architecture v0.4.0, Company Operating Model v1.4.3 and Decision Register v1.14.5 are the current upstream baselines.
- QF-REPO-001 remains COMPLETE WITH OWNER-ACCEPTED LIMITATION. QF-REPO-002 v0.1.0 remains DRAFT / OWNER APPROVAL REQUIRED. Next Execution Roadmap v0.1.1 remains DRAFT / OWNER REVIEW REQUIRED.
- The active CISD design next action is Authority & Calendar Closure Checklist Stage 2 / Step 2.3. This is design-only; no schema, resolver, hash recipe or executable implementation follows automatically.
- Workbench and Arena ZIP importer remain NOT IMPLEMENTED; CISD Strategy Specification remains DRAFT / NOT APPROVED; MT5 READ_ONLY; Demo NOT AUTHORIZED; LIVE DISABLED / LOCKED / NOT AUTHORIZED.

This is the fully read-back source snapshot immediately before the post-086 documentation closeout commit. Earlier inventory sections remain immutable historical snapshots; this section supersedes them for the observed 2026-11-30 source baseline.


## 14.17 — Pre-Step-2.3 design checkpoint inventory — 2026-11-30

- Repository: `tahanazliyan/QUANTFORGE-CISD`.
- Branch: `assistant/direct-development`.
- Exact source HEAD: `95ec805120a0688facbf7e31aaeea9d2c47dbc6a`.
- Tree SHA: `1fc2fc428244f6c499c07caf1ddb582ebfc12533`.
- Recursive Tree: 177 entries / 157 blobs / 20 directories / 3,333,995 blob bytes; `truncated=false`.
- File types: 99 Markdown, 11 JSON, 31 Python, 11 PowerShell, 1 YAML, 1 SVG, 2 TXT and 1 `.gitignore`.
- `main` remains `2cfe5ce1151132b0f4874fb70b87c3206d8543ca`; PR #1 and #2 remain OPEN / UNMERGED.
- Push Run `46443989290` and existing PR #2 Run `46444005254` both completed SUCCESS on exact source HEAD `95ec8051...`.
- The source checkpoint contains the post-086 continuity closeout. The Step 2.3 documentation package adds design material to existing documents only; no new file or schema is introduced.
- Current upstream baselines and owner gates remain unchanged: Product Master v0.4.0; Workbench Charter v1.1.0; System Architecture v0.4.0; Company Operating Model v1.4.3; Decision Register v1.14.5; Roadmap v0.1.1 / DRAFT / OWNER REVIEW REQUIRED; QF-REPO-002 v0.1.0 / DRAFT / OWNER APPROVAL REQUIRED.
- Effective GitHub Branch Protection / Rulesets enforcement remains UNVERIFIED.
- Step 2.3 is design-only; no implementation, tests, schema or progress Gate are claimed.

This is the exact pre-change inventory for the Step 2.3 documentation package. Earlier sections remain historical snapshots.


## 14.18 — Pre-Step-2.4 design checkpoint inventory — 2026-11-30

- Repository: `tahanazliyan/QUANTFORGE-CISD`.
- Branch: `assistant/direct-development`.
- Exact source HEAD: `06524fae6b49b2bf654ca3347be0b60945ee6ad7`.
- Tree SHA: `fe0b748686f17dd036828a268a1ecf1f7ff9abfa`.
- Recursive Tree: 177 entries / 157 blobs / 20 directories / 3,359,785 blob bytes; `truncated=false`.
- File types: 99 Markdown, 11 JSON, 31 Python, 11 PowerShell, 1 YAML, 1 SVG, 2 TXT and 1 `.gitignore`.
- `main` remains `2cfe5ce1151132b0f4874fb70b87c3206d8543ca`; PR #1 and #2 remain OPEN / UNMERGED.
- Push Run `46446325139` and existing PR #2 Run `46446335547` both completed SUCCESS on exact source HEAD `06524fae...`.
- Step 2.3 Lifecycle and Step 2.4 Scope Applicability are recorded as design reviews only; no schema, resolver or executable implementation was changed.
- Product Master v0.4.0; Workbench Charter v1.1.0; System Architecture v0.4.0; Company Operating Model v1.4.3; Decision Register v1.14.5 remain the current upstream baselines.
- Roadmap v0.1.1 remains DRAFT / OWNER REVIEW REQUIRED; QF-REPO-002 v0.1.0 remains DRAFT / OWNER APPROVAL REQUIRED.
- Effective GitHub Branch Protection / Rulesets enforcement remains UNVERIFIED.

This is the exact pre-change inventory for the Step 2.4 documentation package. Earlier sections remain historical snapshots.


## 14.19 — Pre-Step-2.5 design checkpoint inventory — 2026-11-30

- Repository: `tahanazliyan/QUANTFORGE-CISD`.
- Branch: `assistant/direct-development`.
- Exact source HEAD: `d57f5dfb990a5760e2416baf4135e377aa47431f`.
- Tree SHA: `de54ebc4807ad22a8e5537bb057eb337422d903a`.
- Recursive Tree: 177 entries / 157 blobs / 20 directories / 3,386,696 blob bytes; `truncated=false`.
- File types: 99 Markdown, 11 JSON, 31 Python, 11 PowerShell, 1 YAML, 1 SVG, 2 TXT and 1 `.gitignore`.
- `main` remains `2cfe5ce1151132b0f4874fb70b87c3206d8543ca`; PR #1 and #2 remain OPEN / UNMERGED.
- Push Run `46447331074` and existing PR #2 Run `46447344954` both completed SUCCESS on exact source HEAD `d57f5dfb...`.
- Steps 2.3 Lifecycle and 2.4 Scope Applicability are design reviews only; Step 2.5 is the next bounded design package. No schema, resolver, implementation or validation gate is inferred from this source snapshot.
- Product Master v0.4.0; Workbench Charter v1.1.0; System Architecture v0.4.0; Company Operating Model v1.4.3; Decision Register v1.14.5 remain current upstream baselines.
- Roadmap v0.1.1 remains DRAFT / OWNER REVIEW REQUIRED; QF-REPO-002 v0.1.0 remains DRAFT / OWNER APPROVAL REQUIRED.
- Effective GitHub Branch Protection / Rulesets enforcement remains UNVERIFIED.

This is the exact pre-change inventory for the Step 2.5 documentation package. Earlier sections remain historical snapshots.


## 14.20 — Pre-Step-2.6 design checkpoint inventory — 2026-11-30

- Repository: `tahanazliyan/QUANTFORGE-CISD`.
- Branch: `assistant/direct-development`.
- Exact source HEAD: `638e424213e70641f41f8d9b3b32dfaecc94b801`.
- Tree SHA: `acd492e766c7347f89a7953bec3a8d47e4a5dd24`.
- Recursive Tree: 177 entries / 157 blobs / 20 directories / 3,409,851 blob bytes; `truncated=false`.
- File types: 99 Markdown, 11 JSON, 31 Python, 11 PowerShell, 1 YAML, 1 SVG, 2 TXT and 1 `.gitignore`.
- `main` remains `2cfe5ce1151132b0f4874fb70b87c3206d8543ca`; PR #1 and #2 remain OPEN / UNMERGED.
- Push Run `46448572979` and existing PR #2 Run `46448585537` both completed SUCCESS on exact source HEAD `638e4242...`.
- Step 2.5 Local-Time Grammar is complete as design review only. Step 2.6 is the next bounded design package; no schema, resolver or tzdb runtime implementation is implied.
- Product Master v0.4.0; Workbench Charter v1.1.0; System Architecture v0.4.0; Company Operating Model v1.4.3; Decision Register v1.14.5 remain current upstream baselines.
- Roadmap v0.1.1 remains DRAFT / OWNER REVIEW REQUIRED; QF-REPO-002 v0.1.0 remains DRAFT / OWNER APPROVAL REQUIRED.
- Effective GitHub Branch Protection / Rulesets enforcement remains UNVERIFIED.

This is the exact pre-change inventory for the Step 2.6 documentation package. Earlier sections remain historical snapshots.


## 14.21 — QF-WB-6 approved build-plan registration — 2026-11-30

- Pre-change repository: `tahanazliyan/QUANTFORGE-CISD`; branch `assistant/direct-development`.
- Exact source HEAD before this documentation package: `e67ac9dc266a134c4df10fd0652f7ca1fab27f59`.
- Pre-change recursive inventory: 177 entries / 157 blobs / 20 directories; `truncated=false`.
- `main` remains `2cfe5ce1151132b0f4874fb70b87c3206d8543ca`; PR #1 and PR #2 remain OPEN / UNMERGED.
- Added canonical plan `QUANTFORGE_WORKBENCH_SIX_STAGE_BUILD_PLAN_FA.md`, QF-WB-6-001 v1.0.0, OWNER APPROVED / IMPLEMENTATION NOT STARTED.
- This is a documentation-only planning increment. No application source, Schema, CISD validator, MT5 adapter, broker integration or repository security setting is changed.
- Stage 1 is READY TO START; WB1-M01 is the first bounded Mission to be specified. Workbench runtime and Arena ZIP importer remain NOT IMPLEMENTED.
- QF-REPO-001 remains COMPLETE WITH OWNER-ACCEPTED LIMITATION; effective Branch Protection / Rulesets enforcement remains UNVERIFIED.
- The recursive inventory for the resulting commit must be re-read after integration; the counts above are the exact parent snapshot, not the post-commit inventory.


## 14.22 — WB1-M01 Mission Brief registration — 2026-11-30

- Pre-change HEAD: `515cce14abcc783b729c4db3d3dc6e6da9c86531`; Tree: `459cc35a80a671869f87dd42f0449fbcdac0aff4`.
- Parent inventory: 178 entries / 158 blobs / 20 directories / 3,464,120 blob bytes; `truncated=false`.
- Added `QUANTFORGE_WORKBENCH_STAGE_1_MISSION_01_FA.md`, QF-WB1-M01-001 v1.0.0, TECHNICAL MISSION CONTRACT / READY FOR ARENA DISPATCH / EXECUTION NOT STARTED.
- Added exact create-only file allowlist, twelve acceptance criteria, Windows launch commands, test and screenshot evidence, ZIP manifest expectations and security stop conditions.
- No Workbench source code, executable test, UI runtime, ZIP importer or Arena dispatch was performed by this documentation change.
- The current Mission dispatch SHA must be read again from the live branch after this commit; the parent SHA above is a pre-change snapshot, not an Arena dispatch SHA.


## 14.23 — Root Arena directory registration — 2026-12-01

- Added `Arena/README.md` as the root directory entry for controlled Arena delivery records.
- Purpose is limited to the index and approved/sanitized post-review records; it is not an intake, quarantine, extraction or execution folder.
- Raw Arena ZIPs, unreviewed PAYLOADs, rejected packages and raw logs remain outside Canonical in accordance with the Arena Offline Exchange Protocol.
- The Arena Agent must run without GitHub repository connection and return a session Workspace ZIP for Alice's independent review.
- This directory creation does not represent Arena dispatch, code execution, package receipt or Mission acceptance.

## 14.24 — WB1-M01 Package 003 accepted payload inventory — 2026-12-02

WB1-M01 disposition: **ACCEPTED**. Package 003 archive: 437,103 bytes; SHA-256 `a9fd9cabfd18c25831f526f5f18913f8d33e6a8894e4bb373fb52c6e7462d150`. All payload paths, sizes and SHA-256 values were checked against the actual ZIP members.

| # | Path | Bytes | SHA-256 |
|---:|---|---:|---|
| 1 | `pyproject.toml` | 359 | `52d827cd300fdb1fbb3feeae108fdaae42d5ef1539ed52903b1500173bd709bf` |
| 2 | `src/quantforge_workbench/__init__.py` | 1216 | `9f25601d69ee153f8cb57a92b566b06f68eb1df787142638169dda230614393b` |
| 3 | `src/quantforge_workbench/__main__.py` | 396 | `10a54435c4dec103625562b914b431dd32080d32cac79dae5c8bdba8880c75c2` |
| 4 | `src/quantforge_workbench/app.py` | 1846 | `4bcb9f3f94b232e715415368015cfab46bf8923cc58e37eb2acf52c73f6a41c1` |
| 5 | `src/quantforge_workbench/domain/__init__.py` | 390 | `541ad8a9cce4185d81944b08c4832fc972dfb5465ef715b02514c1d1fe695c9b` |
| 6 | `src/quantforge_workbench/domain/capability_registry.py` | 6385 | `53ef96a35a1837cf18c554871a4e74936eb17297d8ab9733b0edd6339913bdd7` |
| 7 | `src/quantforge_workbench/ui/__init__.py` | 413 | `220c50dd5c4e12264720bcc899afc13003435d1dc8d87e00de79652f3b3854fd` |
| 8 | `src/quantforge_workbench/ui/main_window.py` | 16367 | `9803eaef77dfe78015cfe8652414671f78d75103ab356b4ec3e4672188f52e2b` |
| 9 | `src/quantforge_workbench/ui/navigation.py` | 2004 | `43c6b44acb8b80365e18f5cfa7957fefb8c4a7b73bb67820b7a0317635c4f89f` |
| 10 | `src/quantforge_workbench/ui/pages/__init__.py` | 352 | `7000d86661deac77dafcb0af254f46029332eb279cda513e01cb989e7321b85b` |
| 11 | `src/quantforge_workbench/ui/pages/dashboard_page.py` | 3961 | `7bc735b53fc788a9077880eee192b9493511a980879494d1027afdd207fcdc34` |
| 12 | `src/quantforge_workbench/ui/pages/module_placeholder_page.py` | 2591 | `76697844b3e4df169384cca240630a0aec1d92ddf4b0cd764c9f943df3452904` |
| 13 | `src/quantforge_workbench/ui/pages/system_status_page.py` | 3678 | `129c3045690eea542a0fcea8668d6d5cc7b18e08f099c143404fc3b342340624` |
| 14 | `tests/__init__.py` | 139 | `6a36365ad104e385e55bffae25b27c140de1d746a1c0b6fa07bc9b98171d4542` |
| 15 | `tests/workbench/__init__.py` | 176 | `84e2c033a0316873f4db8aed1686d3f9e75d9b8821f32a15f36e25443fae0d14` |
| 16 | `tests/workbench/test_capability_registry.py` | 3047 | `c79983a372eb53538589a3eee1ad452773e8e8f4dd06e355c233b7aa3ad1cdf8` |
| 17 | `tests/workbench/test_ui_smoke.py` | 38951 | `7beeadb3e985fedb469527dfb246908789a9764eeac9c76e5a7dbc51080f6c2c` |

Scope is 17 create-only additions; no delete, rename or out-of-allowlist path. The Python package and tests are the accepted Foundation Shell. Seven capability-domain feature implementations and the Arena ZIP importer remain NOT IMPLEMENTED. Arena/Linux evidence: 41/41 tests; Arena AC-010 NOT EXECUTED; separate Project Owner Windows GUI verification; Alice static AST review of 16 Python files (no Qt runtime rerun in Alice's environment). Raw ZIP, screenshots and raw test logs are not Canonical inventory files. Sanitized closeout: `Arena/approved/WB1-M01/QF-WB1-M01-PKG-003-CLOSEOUT-2026-12-02.md`.


## 14.25 — WB1-M01 Package 003 Canonical integration — 2026-12-03

- Integration commit: `c54726a1f53b5c19239d40e734726d9dd59566ff`; exact parent: `c4fa3cfb2baed56e38b193edf0b34868a20dc4ec`.
- Branch: `assistant/direct-development`; GitHub live ref read-back matched the commit SHA. Commit scope: 28 files (17 payload additions, 10 documentation modifications, one sanitized closeout record).
- Package source identity remains `QF-ARENA-PKG-WB1-M01-003.zip`, 437,103 bytes, SHA-256 `a9fd9cabfd18c25831f526f5f18913f8d33e6a8894e4bb373fb52c6e7462d150`; payload inventory is detailed in §14.24.
- [Repository Quality CI Run #80](https://github.com/tahanazliyan/QUANTFORGE-CISD/actions/runs/47086011229) completed SUCCESS on the exact integration SHA: repository validator and 19 validator unit tests passed. This is not a Workbench runtime/UI test result.
- `main` was observed at `2cfe5ce1151132b0f4874fb70b87c3206d8543ca` and did not contain the integration commit. Existing PR #2 remains OPEN / UNMERGED; its head follows the development branch automatically. No PR merge is authorized by this record.


## 14.26 — WB1-M02 Mission Contract — 2026-12-03

- Canonical path: `docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_02_FA.md`; Document ID `QF-WB1-M02-001`, v1.0.0.
- Status at registration (historical checkpoint): **TECHNICAL MISSION CONTRACT / READY FOR ARENA DISPATCH / EXECUTION NOT STARTED**.
- Objective: extend Dashboard and System Status with local, read-only runtime diagnostics and an evidence-derived health summary; keep capability status separate.
- Diagnostics cover Python support, installed Workbench/PySide6 metadata, Qt/PySide compatibility and capability-registry invariants only. They must not infer storage, job, repository, market, broker or network health.
- No new third-party dependencies, SQLite, background workers, persistence, network, telemetry, MT5, broker or order operations.
- Design-time checkpoint `5a426b0a834e389a965dfed84cdffbf161a4ad92` predates this documentation update and is not a valid dispatch baseline. At dispatch, source and target-base SHA must both equal the current live branch SHA.
- Exact five-path allowlist, 13 acceptance criteria, Windows GUI evidence and ZIP/quarantine rules are in the Mission Brief. Execution is NOT STARTED; no implementation or test PASS is claimed.

## 14.27 — WB1-M02 Package 002 accepted implementation and closeout — 2026-12-03

- Mission: WB1-M02 — Dashboard & System Status / Local Runtime Diagnostics; disposition **ACCEPTED / INTEGRATED**.
- Package: `QF-ARENA-PKG-WB1-M02-002`; archive SHA-256 `008dbe7f98c782c2642973ed99e006516bae7b392a60f5cbab4e403674bd3b89`.
- Baseline / implementation parent: `2856378bec75e5d40d20acf8ddac78c35f5be974`; code commit `6c930c4cae5273bb0504eb4644cc6bba8fdf0308`; first documentation commit `b64f16d95f89db990e35f194b8036c37c5e6579d`.
- Exactly five implementation paths were integrated (2 CREATE + 3 MODIFY). The archive contained 24 regular files; `SHA256SUMS` verified 23/23 entries; all five payload manifest hashes and baseline blobs matched. No dependency or `pyproject.toml` change.
- Acceptance: 13/13 AC PASS; Windows 10 build 19045 x64; Python 3.14.7; PySide6/Qt 6.12.0; `pip check` clean; full Windows unittest suite 135/135 PASS (exit 0); genuine GUI exit 0; Owner-confirmed manual Refresh on both pages and Alice-reviewed screenshots.
- Sanitized closeout: `Arena/approved/WB1-M02/QF-WB1-M02-PKG-002-CLOSEOUT-2026-12-03.md`. Raw ZIP, screenshots and logs remain outside Canonical.
- NIT-001 (whitespace-only `label`/`detail` hardening) remains non-blocking and is not included in this package.
- Stage 1 remains IN PROGRESS; seven capability domains remain NOT IMPLEMENTED; PySide6 distribution/license review remains OPEN; MT5 READ_ONLY; Demo NOT AUTHORIZED; LIVE DISABLED / LOCKED / NOT AUTHORIZED.


## 14.28 — WB1-M03 Job Center technical draft — 2026-12-03

- Canonical path: docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_03_FA.md; Document ID QF-WB1-M03-001, v1.0.0.
- Status: **TECHNICAL DRAFT / READY FOR OWNER REVIEW / NOT DISPATCHED / EXECUTION NOT STARTED**.
- Purpose: define the bounded first Job Center page and one in-process Workbench task that reuses the accepted M02 diagnostics collector.
- Proposed implementation boundary: one immutable registered task, one Qt worker, one active run, typed immutable JobRun records and a maximum 50-record session-only in-memory history.
- No SQLite, persistent history, Event/Audit Log, PowerShell/LOC-1 process execution, subprocess, arbitrary scripts, scheduler, queue, Git/network or MT5/broker/order behavior.
- Exact ten-path source/test allowlist and 16 acceptance criteria are owned by the Mission Brief. The job-status/Runtime-Health distinction is mandatory.
- The File Catalog's earlier physical inventory snapshot remains historical; this new Mission Brief is a subsequent canonical document addition and does not retroactively alter that snapshot.
- WB1-M03 is awaiting explicit Owner approval; no implementation or execution is claimed. Current status: Current Session Handoff §75; QF-WB-6 §12.


## 14.29 — WB1-M03 Job Center — Owner-approved Arena dispatch — 2026-12-03

- Canonical path: QUANTFORGE_WORKBENCH_STAGE_1_MISSION_03_FA.md; Document ID QF-WB1-M03-001, v1.0.1.
- Status: **OWNER APPROVED / READY FOR ARENA DISPATCH / EXECUTION NOT STARTED**.
- Taha approved the bounded Job Center scope on 2026-12-03. Approval does not constitute implementation or acceptance.
- Scope: one in-process Runtime Diagnostics task, one dedicated Qt worker, one active run, immutable typed records and 50-record session-only history.
- Exact ten-path allowlist, 16 ACs, thread lifetime, failure semantics and non-goals belong to the Mission Brief §§3–13.
- Arena must return one immutable ZIP, with source and target-base SHA both equal to the exact live branch HEAD at dispatch. Alice reviews independently before integration.
- M04 persistence/Event/Audit and LOC-1 process execution remain separate; no M03 execution or implementation is yet claimed.


## 14.30 — WB1-M03 Job Center — Owner accepted / AC-016 verified — 2026-12-08

- Canonical Mission Brief: `docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_03_FA.md`; Document ID `QF-WB1-M03-001`, v1.0.2; status **OWNER ACCEPTED / MISSION CLOSED**.
- Sanitized closeout: `Arena/approved/WB1-M03/QF-WB1-M03-CLOSEOUT-2026-12-08.md`.
- Final package: `QF-ARENA-PKG-WB1-M03-001-R2-TESTFIX.zip`; SHA-256 `49cd014d0433d789bcd49d42fe4e6dde6d635a7229aa4738bbf748657b83bab3`.
- AC-016 Windows evidence: 205/205 tests PASS, pip check PASS, real GUI exit 0, manual Run confirmed, Job PASSED, Runtime Health HEALTHY. Alice independently checked the FIX1 bridge artifact and screenshot hashes.
- Source/evidence artifact: bridge run `47890436842`, artifact ID `16091613216`; evidence report and images are preserved in the artifact, not copied as raw evidence into Canonical.
- The ten-path M03 payload is **NOT YET INTEGRATED**. Its seven CREATE and three MODIFY paths remain an explicit pending engineering action; do not inventory those source files as present in the live repository until exact-SHA read-back confirms them.
- Stage 1 remains IN PROGRESS; WB1-M04 NOT STARTED; seven capability domains NOT IMPLEMENTED; PySide6 distribution/license review OPEN. MT5 READ_ONLY; Demo NOT AUTHORIZED; LIVE DISABLED / LOCKED / NOT AUTHORIZED.

## 14.31 — WB1-M03 Job Center — exact-scope payload integrated — 2026-12-08

- Canonical Mission Brief: `docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_03_FA.md`; Document ID `QF-WB1-M03-001`, v1.0.3; status **OWNER ACCEPTED / MISSION CLOSED; PAYLOAD INTEGRATED**.
- Sanitized closeout: `Arena/approved/WB1-M03/QF-WB1-M03-CLOSEOUT-2026-12-08.md`, updated with integration provenance.
- Final implementation package: `QF-ARENA-PKG-WB1-M03-001-R2-TESTFIX.zip`; SHA-256 `49cd014d0433d789bcd49d42fe4e6dde6d635a7229aa4738bbf748657b83bab3`.
- Integration commit: [`eaa70e7abe3d942e7317561f0cc1d5f671fb2d53`](https://github.com/tahanazliyan/QUANTFORGE-CISD/commit/eaa70e7abe3d942e7317561f0cc1d5f671fb2d53) on `assistant/direct-development`; parent `b128c913896d5c98ed1468e54ecc52a1cf170280`; exactly seven CREATE and three MODIFY paths. GitHub commit read-back confirms the exact ten-file inventory.
- The seven created source/test files and three modified source/test files are now present in the canonical development tree. Windows validation: 205/205 tests PASS before commit; exact-SHA Repository Quality Push and PR checks both SUCCESS.
- M02 Arena incoming inbox: 14 pre-existing untracked files were preserved and SHA-256 verified; not part of the M03 commit. 23 generated Python .pyc files were moved to a reversible backup outside the repository; no generated bytecode is inventoried as source.
- `main` remains unchanged at `2cfe5ce1151132b0f4874fb70b87c3206d8543ca`. No main promotion/release.
- Stage 1 remains IN PROGRESS; WB1-M04 NOT STARTED; seven capability domains NOT IMPLEMENTED; PySide6 distribution/license review OPEN. MT5 READ_ONLY; Demo NOT AUTHORIZED; LIVE DISABLED / LOCKED / NOT AUTHORIZED.
- §14.30 remains an accurate pre-integration acceptance snapshot; this §14.31 is the latest implementation inventory checkpoint.

## 14.32 — Root Next-Room Prompt v1.20.0 and transition inventory — 2026-12-08

- Root path: `00_QUANTFORGE_NEXT_ROOM_PROMPT_FA.md`; Document ID `QF-NEXT-ROOM-PROMPT-001`; version **1.20.0**; status **ACTIVE NAVIGATION / CONTINUATION PROMPT**.
- The prompt replaces the stale 2026-11-28 snapshot that incorrectly described the repository as Private, listed four instead of seven Workbench capability domains, and directed the successor to the pre-Workbench QF-REPO-001 external-URL audit as its immediate next action.
- Current prompt binds the successor to Current Session Handoff §80, Knowledge Index §28, AI Start Here v1.3.0 and live GitHub re-verification before any write.
- Latest full live Tree snapshot at `331cc5e0a5be163d6c107ab7845ceb807067d3d2`: 241 entries / 203 blobs / 38 tree entries / 4,462,967 bytes; `truncated=false`.
- Stage 1 and Stage 2 of the three-stage room-transfer process are COMPLETE; Stage 3 prompt/handoff package is recorded in this version. No M04 execution or `main` release is authorized.
- This is a navigation/continuity entry; all technical and governance meanings remain owned by their canonical documents.

## 14.33 — WB1-M04 review and OpenCode pilot inventory — 2026-12-09

- Exact audited source snapshot before this documentation commit: `assistant/direct-development` HEAD `9e98b80289dcc95ad6f6d850b5795a41c6f59a71`; Tree SHA `95a9858342930fbf96579a95db0ed83c1bac7b17`; 244 entries / 206 blobs / 38 tree entries / 4,549,910 bytes / `truncated=false`.
- Current canonical M04 Mission Brief: `docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md`, QF-WB1-M04-001 v0.1.0; Owner approved; 20 CREATE + 6 MODIFY paths.
- Packages 005 and 006 are external uploaded artifacts, not present in the GitHub tree. Both remain unaccepted and unintegrated. R006 documentation/manifest findings are pending correction in requested R007. Package payload files are not tracked as Workbench source.
- The owner-reported OpenCode installation is not in the repository tree. At the audited HEAD there is no `opencode.json`, `opencode.jsonc`, `.opencode/`, root `AGENTS.md`, custom OpenCode agent or skill. This inventory fact is scoped to the audited GitHub Tree, not the Owner's uninspected local working copy.
- New governance proposal: `docs/00_CONTROL_CENTER/QUANTFORGE_OPENCODE_ENGINEERING_WORKFLOW_PILOT_FA.md` (DRAFT / PROPOSED / NOT APPROVED).
- New root `AGENTS.md` gives project-specific agent instructions but is not a technical permission boundary; effective OpenCode permissions must be configured and tested separately.


## 14.34 — OpenCode external integration checklist and decision — 2026-12-09

- New canonical checklist: `docs/00_CONTROL_CENTER/QUANTFORGE_OPENCODE_EXTERNAL_INTEGRATION_CHECKLIST_FA.md`, QF-OPENCODE-INTEGRATION-001 v0.1.0.
- Related canonical architecture: System Architecture v0.5.0 §24; Decision Register v1.14.8 QF-INT-001 and updated QF-AGENT-008; OpenCode Pilot v0.2.0.
- Updated control/navigation references: AI Start Here v1.3.1, AGENTS.md, Knowledge Index v4.19.0, Current Session Handoff v1.85.0, Root Prompt v1.20.9 and README.
- Scope is documentation/decision/checklist only: no project OpenCode config, MCP server, Agent, Skill, Workbench source, MT5 adapter or Workbench IPC code was created or activated.
- Baseline before this documentation update: `assistant/direct-development` HEAD `381605d39e64f7f728a113015eb628d689177f9b`; Tree `daa4db8c438ced807e9515707c0c4156843eab36`; 246 entries / 208 blobs / 38 tree entries / `truncated=false`.
- OpenCode v2.5.0 and local Git identity were verified by Owner-run read-only diagnostics. MCP servers: none configured; plugins: none found; effective least-privilege policy: NOT CONFIGURED / NOT VALIDATED.
- QF-INT-001 is design-authorized, implementation-gated. Internet, MT5 and Workbench MCP activation remain NOT EXECUTED. MT5 READ_ONLY; Workbench GUI thread retains SQLite ownership; M04 scope unchanged.
- Arena remains the approved ZIP producer; no workforce-model replacement or product runtime AI dependency is authorized.


## 14.35 — Owner-approved OpenCode execution method for WB1-M04 and current inventory — 2026-12-10

- Owner decision: Taha approved the replacement of Arena ZIP-only production with the constrained local OpenCode workflow for WB1-M04. Canonical method record: `docs/00_CONTROL_CENTER/QF-WB1-M04-EXECUTION-ADDENDUM-001.md`, QF-WB1-M04-EXEC-ADD-001 v1.0.0.
- The original Mission Brief `QF-WB1-M04-001 v0.1.0` and Owner-approved technical scope remain unchanged: 22 ACs; exact 26-path allowlist (20 CREATE + 6 MODIFY). The live pre-sync tree confirms 20/20 CREATE absent and 6/6 MODIFY present; no M04 implementation source/test file exists.
- Owner Approval Record is now v1.1.0; Decision Register v1.14.9 / QF-AGENT-009; Company Operating Model v1.4.7; Development & Validation Governance §19; OpenCode Engineering Workflow v0.3.0; AI Start Here v1.4.0; Knowledge Index v4.20.0; continuation prompt v1.21.1; Current Session Handoff v1.87.0.
- OpenCode v2.5.1 local agent roles: qf-planner read-only/default, qf-implementer exact 26-path edit exceptions only, qf-reviewer read-only. Reported runtime probes: one permitted edit PASS, one out-of-scope denial PASS, shell denial PASS, nested permitted-path create PASS; read-only-agent write probe INCONCLUSIVE. All 26 paths and higher-priority host-policy enforcement are not individually verified.
- Local OpenCode config files remain local/untracked, not in the Canonical Tree: `opencode.jsonc` and `.opencode/agents/qf-{planner,implementer,reviewer}.md`. Do not stage or commit these files.
- Arena package revisions 005/006 remain UNTRUSTED / NOT ACCEPTED / NOT INTEGRATED. Revision 007 is no longer a prerequisite for this route; future Arena-originated artifacts remain optional and untrusted.
- Four inspected Python interpreters lacked PySide6. Dedicated Workbench Python 3.14.7 / PySide6 6.12.0 environment, `pip check` and fresh full Workbench test baseline remain BLOCKED / NOT EXECUTED. M04 implementation has not started.
- Baseline immediately before this documentation sync: development HEAD `3a15e132ef005598df8cf1ed3fa16308dd2e6a48`; Tree `4af76b5ddd33e40998e888dd544d9189363db388`; 247 entries / 209 blobs / 38 tree entries; `truncated=false`.
- Exact pre-sync source validation: Repository Quality Push Run #189 and PR Check Run #190 both SUCCESS on the exact parent SHA. `main` remains `2cfe5ce1151132b0f4874fb70b87c3206d8543ca`; PR #1/#2 remain OPEN / UNMERGED; branch summaries report `protected=false`; Rulesets list was empty, so effective server protection remains UNVERIFIED.
- The method-decision sync was read back at HEAD `bb7af2c0314b84b82c65b385ab8ae114f0c2b821`, Tree `b4cfbbb8c7bf3194858202e9c06aacda55036f65`: 248 entries / 210 blobs / 38 trees, `truncated=false`. Its compare report confirmed exactly 14 changed paths (one CREATE + 13 MODIFY) and no source/test changes. The current continuity update modifies only existing documentation files.
- No source implementation, dependency, DB migration, M04 test, AC acceptance, main release or broker/MT5/Demo/LIVE authorization is part of this inventory update. Stage 1 remains IN PROGRESS.


## 14.36 — Documentation read-back, exact-SHA CI and baseline artifact — 2026-12-10

- Method-decision documentation commit: `bb7af2c0314b84b82c65b385ab8ae114f0c2b821`; parent `3a15e132ef005598df8cf1ed3fa16308dd2e6a48`; exact tree `b4cfbbb8c7bf3194858202e9c06aacda55036f65`; 248 entries / 210 blobs / 38 tree entries; `truncated=false`.
- Exact-SHA Repository Quality Push Run #191 (`48596116014`) and PR Check Run #192 (`48596135588`) both completed SUCCESS. Markdown relative targets/anchors, JSON syntax, offline external URL inventory and repository-quality validator unit tests passed.
- The method-decision commit added one canonical document and modified 13 existing files; no `src/` or `tests/` path changed. Exact M04 allowlist baseline remained 20/20 CREATE absent and 6/6 MODIFY present.
- Local baseline script: `QF-M04-WORKBENCH-BASELINE.ps1`; SHA-256 `dd6af7a4b917c16ae53b03e8b6317567d5f40974f1a4f16308b5f5cc860ed7d7`; expected HEAD `bb7af2c0314b84b82c65b385ab8ae114f0c2b821`. Script prepared only; NOT EXECUTED.
- Workbench Python 3.14.7 / PySide6 6.12.0 dedicated environment and fresh tests remain BLOCKED / NOT EXECUTED; no implementation or M04 AC is accepted.
- The documentation continuity sync that records this entry changes the Handoff, continuation prompt and Catalog only; it creates no new tracked file and does not change application or test source.
- `main` remains `2cfe5ce1151132b0f4874fb70b87c3206d8543ca`; PR #1/#2 remain OPEN / UNMERGED; effective Rulesets/branch protection remain UNVERIFIED.

## 14.37 — Continuity CI and remote-aware Workbench baseline runner — 2026-12-10

- Continuity commit: `f9a8d2b0da4cf89f88b2474a387af37de2973b83`; parent `bb7af2c0314b84b82c65b385ab8ae114f0c2b821`; tree `2e2eebdd4e5eb5aa66752b2c3e39c908ceb6a6c6`; 248 entries, `truncated=false`.
- Exact-SHA Repository Quality Push Run #193 (`48597079455`) and PR Check Run #194 (`48597096355`) both SUCCESS on `f9a8d2b0da4cf89f88b2474a387af37de2973b83`.
- Final local artifact `QF-M04-WORKBENCH-BASELINE.ps1` SHA-256: `6cd39a3df1279e035de33d97203e2d7ce069607a8c5b5218a6b0d902ff845179`.
- The script compares local HEAD with the current `origin/assistant/direct-development` SHA via read-only `git ls-remote`; no hardcoded commit is embedded. It preserves the four local OpenCode untracked files, stops on unknown workspace changes, rechecks M04's exact path allowlist and executes the Python/PySide/pip/test baseline without Git write operations.
- The script is not part of Canonical Git and has not been run. Python/PySide environment and fresh Workbench baseline remain BLOCKED / NOT EXECUTED.
- This continuity update is documentation-only; no application, test or M04 allowlist source file is modified.

## 14.38 — Final baseline operator tools and exact-SHA CI — 2026-12-10

- Latest pre-sync continuity commit: `31f526be4a8960b410b7feff77b289f98a3755f4`; tree `5835b356a3feb48485a7030a3968d3d74e25673a`; 248 entries; `truncated=false`.
- Exact-SHA Push Run #195 (`48597724982`) and PR Check Run #196 (`48597741108`) both SUCCESS on `31f526be4a8960b410b7feff77b289f98a3755f4`.
- Safe fast-forward helper: `QF-SAFE-FAST-FORWARD-DEV.ps1`, SHA-256 `714a142e55f558a2516d67cc5f4e5855dc86a21861a575c9dc4cb3b73fb6284e`. It preserves four known untracked OpenCode files and only fast-forwards a clean branch.
- Baseline runner: `QF-M04-WORKBENCH-BASELINE.ps1`, SHA-256 `6cd39a3df1279e035de33d97203e2d7ce069607a8c5b5218a6b0d902ff845179`. It checks local HEAD against live origin, prepares Python 3.14.7 / PySide6 6.12.0 venv, pip-checks and runs Workbench + repository quality unit tests.
- Both scripts are local operator artifacts, not tracked/committed. Neither has been executed; no local sync, environment setup, PySide install or test pass is claimed.
- This documentation sync modifies only Handoff, continuation prompt and File Catalog. No application/test source, M04 allowlist path or main branch is changed.

## 14.39 — WB1-M04 pre-implementation Workbench baseline PASS — 2026-12-10

- Owner-run safe fast-forward: **PASS**; local `assistant/direct-development` advanced from `3a15e132ef005598df8cf1ed3fa16308dd2e6a48` to exact remote HEAD `751da2128562deb71ef1aab3e3cb66a9d0dc896b`. The four local OpenCode policy files remained untracked and preserved.
- Owner-run baseline script: `QF-M04-WORKBENCH-BASELINE-v2.ps1`, SHA-256 `0AF7CD5594F80A1E4B845A3B4A7669F439D06455BA2F8AE4E1F95D03B2B224A3`; execution report timestamp `2026-12-10T20:56:19.7933068+03:30`, exit code 0.
- Environment verified: Python 3.14.7 x64; PySide6 6.12.0; Qt 6.12.0; SQLite 3.50.4; `pip check` clean.
- Exact M04 structural preflight: 20/20 CREATE paths absent; 6/6 MODIFY paths present.
- Existing Workbench regression suite: 205/205 PASS; Repository Quality unit suite: 19/19 PASS; total 224/224; both test process exit codes and final script exit code were 0.
- Log path on the Owner's Windows system: `C:\Users\a\Downloads\QF-Transfer-Logs\QF-M04-WORKBENCH-BASELINE-20261210-205619\QF-M04-WORKBENCH-BASELINE.log`. Qt font/size-hint warnings were printed during offscreen tests, but no test failed.
- This is a pre-implementation regression baseline only. It does not claim that any M04 AC passed, that M04 source or migration exists, or that AC-020's genuine GUI restart test has been performed. The exact 22-AC / 26-path Mission scope remains unchanged; source implementation remains NOT STARTED.
- No physical repository inventory entry was added by this checkpoint. The continuity update modifies existing documentation only; local operator scripts and four OpenCode project-policy files are not tracked Canonical files.
- Next action: read-only `qf-planner` prepares the bounded plan; Alice independently reviews it before qf-implementer source edits. Re-run the exact-HEAD baseline before the first source edit after the continuity commit advances the branch.



## 14.40 — OpenCode Session archive publication and WB1-M04 Planner review — 2026-12-11

- Publication commit: `3eeb4d780ff8a4525a6974151d5a27607c04bfcd`; parent `8b1b2e1862d4d6b330f264f936d31b98a26fc9c0`; exact two-file diff; remote read-back PASS.
- New published files:
  - `docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-11/session-5858aa06-0169-49d5-9103-44b83cc28a00.md` — 11,213 lines; normalized archive SHA-256 `51990e45cb8587f0ec19e17d5f78725cd59a1954bd7593c6c97246b0d3494f36`.
  - `docs/00_CONTROL_CENTER/QF-OPENCODE-ENGINEERING-EFFICIENCY-BACKLOG.md` — SHA-256 `8623c1b97888909398b950986d64f3daeeef5467cb6110755ca2dca5aa4ee5fd`.
- Exact-SHA CI on publication commit: Push Run `48740114613` SUCCESS; PR Check Run `48740123527` SUCCESS.
- The Planner final plan is in the published Session archive beginning at line 10,344. Its 22-row AC matrix and 26-path per-file plan were reviewed against Mission v0.1.0 and current M03 source. No source/tests/config path changed in the publication.
- Alice review disposition: **CONDITIONAL / NOT APPROVED FOR IMPLEMENTATION** until the SQL constant-validation regex, schema-v1/M03 shape alignment, initial PREPARED-write failure semantics, storage-status vocabulary, and DiagnosticsSnapshot codec dependency direction are corrected/clarified. Full findings and bounded A1–A6 interpretations are in Current Session Handoff §96 and the Efficiency Backlog §16.
- M04 remains NOT STARTED; no AC accepted. Previous 224-test baseline is valid at parent source SHA `751da212...`; re-run against exact live HEAD before first Source Edit.
 

## 14.41 — 2026-12-15 — QF-AGENT-010 manual MVP and new-room continuity

- Four relevant Session archives: session-11b8b600-7250-4a30-a9ce-65afa7d1877f.md (initial workforce bootstrap), session-c5ed017b-fb64-48ab-911a-7fdb3832aab3.md (technical audit), session-c051b19d-6d2b-4054-8908-4571ac749124.md (superseded four-file proposal), and session-ce1756cf-40cb-401e-9408-4571ac749124.md (current exact two-file manual MVP candidate).
- Canonical workforce document: QF-AGENT-010-CONTROLLED-AUTONOMOUS-ENGINEERING-WORKFORCE.md v0.2.1. The broad target remains Owner-decided; the interim two-file candidate is human-mediated, NOT INSTALLED and NOT OPERATIONALLY ACTIVE.
- Exact candidate global paths: ~/.config/opencode/agents/qf-orchestrator.md and ~/.config/opencode/commands/qf-deliver.md. They are not repository files. Existing primary project agents qf-planner, qf-implementer, qf-reviewer are manually selected by the Operator; no automatic subagent delegation is used.
- M04 controls unchanged: QF-AGENT-009 active only for WB1-M04; 22 ACs; exact 26-path allowlist (20 CREATE + 6 MODIFY); four recorded M04 config hashes preserved; no change to project opencode.jsonc or its three existing project agent definitions.
- Latest exact-HEAD Repository Quality run at f7c9fc4: Run 49609411760 FAILED at relative Markdown/JSON validation due to 104 missing relative Markdown targets; 0 invalid anchors and 0 invalid JSON. Inventory and validator-unit-test steps were skipped. This is Session-archive link debt; it must not be reported as a Workbench code/test failure.
- Latest tree baseline at f7c9fc4: 276 entries (235 blobs / 41 trees), truncated=false. This documentation update modifies existing files only.
- main and PR #2 remain Owner-controlled; no PR action or main update was made. Local checkout remains UNVERIFIED after remote advancement and requires collision-checked fast-forward.

## 14.42 — 2026-12-15 — Local Sync v4 and exact-HEAD CI diagnosis

- Exact source HEAD before this continuity package: `346976d7b76586e2aab28e44f57d4f0505733cf1`; Tree SHA `60e64e87ef52322c911a7f0d09c1a7869d7d22ed`.
- Recursive Tree: 276 entries = 235 blobs + 41 tree entries; 19,007,328 blob bytes; `truncated=false`.
- Tracked file inventory by extension: 145 Markdown, 11 JSON, 58 Python, 11 PowerShell, 3 ZIP, 2 TXT, 2 YAML, 1 SVG, 1 TOML and 1 `.gitignore`.
- Owner-provided Local Sync v4 report confirms exact local/remote HEAD parity at 346976d, fast-forward-only, 13 incoming paths, no collision, tracked/index CLEAN, 16 Untracked and 20 Ignored unchanged, exit code 0. Windows log: `C:\Users\a\Downloads\QF-Transfer-Logs\QF-AGENT-010-LOCAL-SYNC-v4-20261215-214022.log`; the log was not directly read in this session.
- Repository Quality Run `49610643730` on exact HEAD 346976d FAILED with 104 archived-session relative link findings, 0 invalid anchors and 0 invalid JSON; inventory and unit tests were SKIPPED.
- Run `49609411760` on parent `f7c9fc4...` has the same 104 exact source/destination/resolved findings. The current docs-only commit itself is therefore not the origin of these defects.
- Remediation is split: preserve archive text and repair the 102 actual link destinations; then fix the empty-label Markdown parser false positive (`QSpan<const`) with a focused unit test in a separate technical commit. No CI gate is relaxed.
- This inventory is a parent-tree checkpoint; do not claim the resulting post-commit Tree byte count until GitHub read-back of the new SHA.


## 14.43 — 2026-12-15 — Repository Quality remediation and exact-SHA PASS

- Exact source HEAD before this catalog refresh: `805793f62230b307748689c7cd9987c49d883ba4`.
- Recursive Tree SHA: `8d0897f95803b81943f8ca4038c199d0a6a8b44a`; 276 entries = 235 blobs + 41 tree entries; 19,015,545 blob bytes; `truncated=false`.
- Tracked file inventory: 145 Markdown, 11 JSON, 58 Python, 11 PowerShell, 3 ZIP, 2 TXT, 2 YAML, 1 SVG, 1 TOML and 1 `.gitignore`.
- Documentation/archive link correction commit: `fdfb9c91804389c2578b311f01d2bf12d2f35c2b`; nine existing Markdown files, 102 destination corrections, no archive content deletion.
- Validator correction commit: `805793f62230b307748689c7cd9987c49d883ba4`; exactly two existing paths changed (validator + regression tests); non-empty Markdown link labels enforced.
- Exact-SHA Repository Quality Run #259 (`49615354978`) completed SUCCESS: 145 Markdown, 109 relative targets, 0 missing, 0 invalid anchors, 11 JSON parsed / 0 invalid; offline inventory 216 unique URLs; 20/20 validator unit tests PASS.
- These results are repository-quality evidence only. Workbench runtime and WB1-M04 ACs remain outside this check.
- Owner-provided Local Sync v4 last verified Local HEAD 346976d. Remote compare to 805793f is 2 commits ahead / 0 behind; local HEAD/status now require another guarded sync. The 16 Untracked and 20 Ignored counts are the last known inventory at 346976d, not a fresh post-sync result.


## 14.44 — 2026-12-16 — QF-AGENT-010 two-file Global MVP installation and WF-004 evidence

- Canonical workforce source: `QF-AGENT-010-CONTROLLED-AUTONOMOUS-ENGINEERING-WORKFORCE.md` v0.2.2.
- Exactly two Global files were installed outside the repository: `%USERPROFILE%\\.config\\opencode\\agents\\qf-orchestrator.md` (SHA-256 `332E265A1F56583E8A8D2F8440B726D67C86ED977AC8495BF80A12022D0EFEE9`) and `%USERPROFILE%\\.config\\opencode\\commands\\qf-deliver.md` (SHA-256 `67643E023E95C61006E9C7C0711E23FCE2C43B189AC66DD9EBC9B94B61638B22`).
- The Owner-run installation report verified four frozen M04 hashes, project Git status and global `opencode.jsonc` unchanged.
- The slash-command smoke test routed to `qf-orchestrator` in the current TUI and performed no Mission/tool operation.
- WF-004A positive read/glob probe: PASS; six recursive paths returned, one root README read only.
- WF-004B configuration-level Permission matrix: 13/13 PASS. It is a PowerShell simulation of ordered last-match selection, not runtime denial evidence.
- WF-004C Agent discovery: PASS via `opencode debug agents`; the result exposes permissions but no `tools` property.
- Runtime-denial tests and negative Mission intake remain NOT EXECUTED. The installed manual MVP is not yet operationally accepted; automatic delegation remains disabled.
- This entry updates the catalog status only; it does not add/remove repository files or change the M04 allowlist. The parent Tree checkpoint for this package is recorded in the catalog header; re-read the resulting Tree after publication.
