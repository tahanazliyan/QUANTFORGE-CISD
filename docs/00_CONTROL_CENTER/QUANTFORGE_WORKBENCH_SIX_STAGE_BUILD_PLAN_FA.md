# QUANTFORGE Workbench — نقشهٔ ساخت شش‌مرحله‌ای

- Document ID: QF-WB-6-001
- Version: 1.0.8
- Status: OWNER APPROVED / ACTIVE EXECUTION PLAN; STAGE 1 IN PROGRESS; WB1-M01 AND WB1-M02 ACCEPTED / INTEGRATED; WB1-M03 OWNER ACCEPTED / CLOSED / PAYLOAD INTEGRATED; WB1-M04 OWNER APPROVED / MISSION v0.1.0 ACCEPTED / ARENA ZIP-ONLY DISPATCH AUTHORIZED AFTER FINAL SOURCE PIN / IMPLEMENTATION NOT STARTED
- Approval authority: Taha, Project Owner
- Approval date: 2026-11-30
- Technical owner: Alice, CTO / Chief Architect
- Execution producer: Arena Workspace (bounded mission execution; ZIP delivery only)
- Canonical repository: `tahanazliyan/QUANTFORGE-CISD`
- Canonical path: `docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_SIX_STAGE_BUILD_PLAN_FA.md`
- Development branch: `assistant/direct-development`

> **وضعیت دقیق:** مالک طرح شش‌مرحله‌ای را در 2026-11-30 تأیید کرده است. این تأیید، برنامهٔ ساخت را فعال می‌کند؛ اما هیچ قابلیت نرم‌افزاری را پیاده‌سازی‌شده، تست‌شده یا منتشرشده اعلام نمی‌کند. وضعیت هر Mission و هر Gate باید با شواهد مستقل ثبت شود.

---

## 1. هدف و تصمیم اجرایی

هدف این برنامه ساخت یک نرم‌افزار دسکتاپ واحد، محلی و قابل‌استفاده به نام **QUANTFORGE Workbench** است. محصول باید از همان مرحلهٔ اول قابل اجرا و قابل مشاهده باشد و در هر Mission قابلیت‌های واقعی به همان برنامه اضافه شوند.

**قاعدهٔ محصول:** شش مرحله، شش نرم‌افزار جداگانه نیستند. خروجی هر مرحله نسخهٔ تکامل‌یافتهٔ همان Workbench است. ساخت یک رابط تصویری بدون منطق واقعی، یا تولید مجموعه‌ای از فایل‌های کد بدون اجرای قابل مشاهده، تحویل قابل‌قبول محسوب نمی‌شود.

### 1.1 مرجعیت و عدم جایگزینی اسناد

این سند برنامهٔ اجرایی ساخت Workbench را مالک است؛ اما جایگزین یا اصلاح‌کنندهٔ خاموش اسناد زیر نیست:

- Product Master v0.4.0 — مرجع دامنه و هدف کلی محصول.
- Workbench Product Charter v1.1.4 — مرجع هویت Workbench و هفت Capability Domain.
- System Architecture v0.4.0 — مرجع معماری فنی، مرز ماژول‌ها، داده و امنیت.
- Company Operating Model v1.4.4 — مرجع نقش‌ها، اختیارات و مدل همکاری.
- Arena Offline Workspace & Artifact Exchange Protocol v1.2.1 — مرجع ساختار ZIP، قرنطینه، اعتبارسنجی و تبادل.
- Development & Validation Governance §18 / QF-GOV-002 — مرجع اجباری تحویل عادی روی شاخهٔ توسعه.
- Decision Register — مرجع شناسه و وضعیت تصمیم‌ها.

Roadmap موجود `QUANTFORGE_NEXT_EXECUTION_ROADMAP_FA.md` همچنان سند مستقل P0–P9 با وضعیت خودش است. QF-WB-6 آن را حذف، بازنویسی یا به‌طور ضمنی تصویب نمی‌کند.

## 2. اصول معماری و کنترل کیفیت

1. **یک Local-first Modular Monolith:** یک برنامهٔ دسکتاپ با ماژول‌های مستقل و مرزهای روشن؛ نه Microservices و نه هفت محصول جدا.
2. **Python Core:** منطق برنامه، هماهنگی دامنه‌ها و سرویس‌های کاربردی در Python.
3. **PySide6 Widgets:** لایهٔ Presentation؛ UI مالک منطق استراتژی، قواعد ریسک، داده یا اجرای بروکر نیست.
4. **SQLite:** وضعیت عملیاتی، تنظیمات، Job History و Metadata رابطه‌ای.
5. **Artifact Storage:** فایل‌های Dataset، خروجی آزمایش، شواهد و بسته‌ها به‌صورت فایل‌های نسخه‌دار و Hash‌شده؛ SQLite جایگزین فایل Immutable نیست.
6. **PowerShell 7:** فقط برای راه‌اندازی، نظارت و عملیات محدود Windows؛ نه موتور اصلی Domain و نه محل اجرای Shell دلخواه.
7. **Offline-first:** اجرای هستهٔ Workbench به Cloud، AI API یا سرویس آنلاین وابسته نیست.
8. **Fail-closed:** وضعیت ناشناخته، داده ناقص، Manifest نامعتبر، Hash ناهماهنگ یا مجوز نامشخص باید متوقف شود؛ نه اینکه با حدس ادامه دهد.
9. **Truthful UI:** ماژول پیاده‌سازی‌نشده صریحاً `NOT IMPLEMENTED` نمایش داده می‌شود. هیچ دادهٔ Fixture به‌عنوان دادهٔ زنده معرفی نمی‌شود.
10. **Evidence-first:** هر تحویل دارای Source SHA، فهرست فایل‌های تغییرکرده، تست، نتیجه، محدودیت‌ها و سناریوی Demo است.

### 2.1 خط مبنای فنی رابط دسکتاپ

- انتخاب معماری PySide6 پابرجاست؛ برای اولین پوسته از Qt Widgets استفاده می‌شود، نه Qt Quick.
- در تاریخ 2026-11-30، PySide6 6.12.0 آخرین نسخهٔ منتشرشده در PyPI است و بستهٔ Windows x86-64 و Python 3.10+ را ارائه می‌کند. نسخهٔ Qt 6.12 از Windows 10 نسخهٔ 1809 به بعد پشتیبانی می‌کند و مستندات Qt آن را آخرین شاخهٔ دارای پشتیبانی Windows 10 معرفی می‌کنند.
- برای خط مبنای اولیهٔ Windows، `PySide6==6.12.0` انتخاب می‌شود؛ هر ارتقا باید سازگاری Windows، Python، Qt Modules و بسته‌بندی را دوباره بررسی کند.
- PySide6/Qt تحت گزینه‌های LGPLv3، GPLv3 و Commercial عرضه می‌شود. استفاده از Qt در نسخهٔ قابل‌توزیع تا تکمیل License/Compliance Review و ثبت الزامات متناظر مجاز به‌عنوان Release نیست. انتخاب این Binding به‌معنی تعیین نهایی مدل حقوقی توزیع نیست.
- مرجع بررسی: [PySide6 on PyPI](https://pypi.org/project/PySide6/)، [Qt for Python](https://doc.qt.io/qtforpython-6/)، [Qt for Windows](https://doc.qt.io/qtforpython-6/overviews/qtdoc-windows.html)، [Qt Licensing](https://doc.qt.io/qt-6/licensing.html) و [LGPL obligations](https://www.qt.io/development/open-source-lgpl-obligations).

## 3. نقشهٔ شش‌مرحله‌ای

### مرحلهٔ ۱ — Workbench Foundation Shell

**هدف:** ساخت اولین نسخهٔ واقعی، قابل اجرا و قابل مشاهدهٔ برنامه.

قابلیت‌ها و تحویل‌ها:

- Bootstrap برنامه و پنجرهٔ اصلی PySide6.
- Sidebar و Navigation برای هفت حوزهٔ محصول.
- Dashboard با خلاصهٔ وضعیت واقعی ماژول‌ها.
- System Status برای نسخه، محیط، مسیرهای محلی و وضعیت اجزای اجراشده.
- Event/Audit Log برای ثبت رویدادهای عملیاتی.
- SQLite برای Metadata و وضعیت محلی.
- Job Center برای نمایش Jobهای واقعی با وضعیت، زمان، نتیجه و خطا.
- تنظیمات اولیه و مسیرهای ذخیره‌سازی محلی.
- مدیریت خطا و خروج امن برنامه.
- راهنمای اجرا، تست و در پایان مرحله بسته‌بندی Windows پس از بررسی License و روش توزیع.

**نمای قابل مشاهده:** یک Workbench دسکتاپ واحد با Dashboard و صفحات قابل پیمایش؛ بخش‌های تکمیل‌نشده با وضعیت روشن و بدون کنترل‌های نمایشیِ بی‌عمل.

**Gate خروج:** اجرای واقعی روی Windows، Navigation، ذخیره و بازیابی SQLite، ثبت رویداد و خطا، چرخهٔ واقعی Job، تست‌های خودکار و سناریوی Demo موفق روی همان Source SHA.

### مرحلهٔ ۲ — Engineering Hub & Arena Exchange

**هدف:** تبدیل Workbench به مرکز فرماندهی مهندسی و دریافت امن خروجی Arena.

قابلیت‌ها:

- Repository Profiles و مشاهدهٔ Repo، Branch، Commit SHA و Dirty Worktree.
- Repository Health و Read-only Git inspection.
- Diff Viewer و نمایش Scope تغییرات.
- Mission Center و وضعیت Missionها.
- دریافت بستهٔ ZIP از Arena در مسیر Quarantine.
- کنترل Manifest، Source SHA، Hash، مسیر، نوع و حجم فایل؛ رد Path Traversal، مسیر تکراری، فایل غیرمجاز و بستهٔ ناقص.
- نمایش Diff و Evidence پیش از هر Integration.
- ثبت تصمیم Alice و تاریخچهٔ پذیرش/رد.

**Gate خروج:** تست‌های مثبت و منفی واقعی برای ZIP، Path Traversal، Hash Mismatch، فایل تکراری، Source SHA قدیمی، فایل غیرمجاز و جلوگیری از Auto-execution. Workbench یا Arena حق نوشتن مستقیم در Canonical را نمی‌گیرند؛ Integration عادی مطابق QF-GOV-002 است.

### مرحلهٔ ۳ — Product Warehouse & Intake

**هدف:** ورود و مدیریت کنترل‌شدهٔ فایل‌ها، Datasetها، ابزارها و محصولات تحقیقاتی.

قابلیت‌ها:

- Intake و ثبت منبع، زمان دریافت، نوع، اندازه، Classification و SHA-256.
- نگهداری Immutable از Original Bytes و Versionها.
- Quarantine و Inspection روی کپی جداگانه.
- Duplicate Detection.
- تفکیک Original، Inspection Copy و Engineering Working Copy.
- بررسی Secret/Unsafe Content، License و Dependency.
- Qualification و ثبت نتیجهٔ فنی.
- مدیریت نسخه و جلوگیری از Overwrite خاموش.

**Gate خروج:** بازیابی Original byte-for-byte، اثبات Hash، تشخیص ورودی تکراری، Provenance کامل، آزمون مسیرهای مخرب و عدم اجرای خودکار Artifact. Hash به‌تنهایی اصالت، مجوز، صحت یا ایمنی را ثابت نمی‌کند.

### مرحلهٔ ۴ — Quantitative Data Platform & Deterministic Core

**هدف:** ایجاد هستهٔ داده و محاسبات قطعی QUANTFORGE.

قابلیت‌ها:

- Instrument Registry و Source Feed Management.
- Market Data Admission و Data Provenance.
- اعتبارسنجی OHLC، Timestamp، Missing Bars و Duplicate Bars.
- Calendar و Session Management.
- Coverage Ledger و گزارش Data Quality.
- Deterministic Market Structure Engine.
- Replay و بازتولید خروجی یکسان.
- CISD calculations فقط پس از تکمیل قراردادها و Gateهای تخصصی مرتبط.

**Gate خروج:** Golden Fixtures، تست‌های Positive/Negative/Boundary، مرجع محاسبات مستقل و Deterministic Replay. ابهام در Calendar، Authority، Timezone یا Strategy نباید با حدس به منطق Production تبدیل شود. تا بسته‌شدن Gateهای قراردادی، فقط Fixture و نمایش غیرهنجاری مجاز است.

### مرحلهٔ ۵ — Strategy Studio & Quant Research

**هدف:** ساخت محیط نسخه‌دار طراحی، آزمایش و ارزیابی استراتژی‌ها.

قابلیت‌ها:

- Strategy Specification و Version Manager.
- Configuration و Parameter Management.
- Backtest Engine Integration.
- مدل‌سازی Spread، Commission و Slippage.
- Trade/Opportunity Journal.
- Equity Curve، Drawdown، Expectancy، Win Rate و Profit Factor.
- Walk-Forward و Out-of-Sample Evaluation.
- Sensitivity، Robustness و Stress Tests.
- مقایسهٔ نسخه‌ها و ذخیرهٔ Run Manifest، Input Hash و Evidence.

**Gate خروج:** بازتولید نتایج با ورودی‌های Pin‌شده، جداسازی دادهٔ In-sample و Out-of-sample، لحاظ هزینهٔ معامله و گزارش محدودیت‌ها. نتیجهٔ Backtest به‌تنهایی سودآوری یا مجوز اجرای واقعی نیست. CISD Strategy Specification تا زمان Approval مستقل همچنان `DRAFT / NOT APPROVED` باقی می‌ماند.

### مرحلهٔ ۶ — MT5 Operations & Product Readiness

**هدف:** اتصال محدود و قابل‌ممیزی به MetaTrader و آماده‌سازی نسخهٔ قابل‌استفادهٔ Workbench.

قابلیت‌ها:

- MT5 Read-Only Adapter و ثبت Metadata مجاز.
- Symbol Specification و Data Conformance Report.
- Signal-only و Shadow Monitoring؛ بدون ارسال Order.
- Signal Journal، Reconciliation و Incident Management.
- Backup، Restore، Update و Rollback.
- بسته‌بندی، راهنمای نصب، نسخه‌بندی و کنترل سلامت نرم‌افزار.

**Gate خروج:** اثبات Read-only بدون Order API، اثبات عدم ارسال سفارش در Signal/Shadow، آزمون Backup/Restore/Rollback و ممیزی عملیات.

**مرز مالک:** Broker Demo و LIVE جزو تحویل خودکار این شش مرحله نیستند. Demo نیازمند تصمیم و مجوز جداگانه است؛ LIVE همواره `DISABLED / LOCKED / NOT AUTHORIZED` می‌ماند تا تصمیم مستقل و مستند مالک صادر شود.

## 4. نحوهٔ دیدن محصول در طول ساخت

هر Mission باید به یک نسخهٔ جدید و قابل مشاهده از همان برنامه ختم شود؛ نه صرفاً یک PR، مجموعه فایل یا Screenshot ساختگی.

| تحویل اجباری | شواهد مورد انتظار |
|---|---|
| برنامهٔ Runnable | دستور اجرای دقیق و نتیجهٔ واقعی روی Windows |
| UI قابل مشاهده | Screenshot یا Demo واقعی از صفحات اضافه‌شده |
| قابلیت واقعی | سناریوی کلیک/کاربری که رفتار را نشان دهد |
| تست | Test command، تعداد، Exit Code و گزارش شکست‌ها |
| منشأ تغییر | Source SHA، Diff و فایل‌های تغییرکرده |
| محدودیت | فهرست صریح قابلیت‌های اجرا‌نشده و موارد BLOCKED |

- Fixtureها باید با `DEMO / FIXTURE DATA` برچسب بخورند.
- Placeholder می‌تواند Navigation را کامل کند، اما نباید ادعای عملکرد ماژول واقعی داشته باشد.
- صفحهٔ غیرفعال باید هم در ظاهر و هم در منطق، غیرقابل‌اجرا باشد.
- هر مرحله یک نسخهٔ قابل اجرا تحویل می‌دهد؛ در مرحلهٔ اول، اجرای محیط مجازی و دستور اجرای مشخص کافی است. Installer/Distribution پس از License Review انجام می‌شود.

## 5. خردکردن مرحلهٔ اول به Missionهای کوچک

| شناسه | Mission | خروجی قابل مشاهده |
|---|---|---|
| WB1-M01 | Bootstrap، Main Window و Navigation | اولین پنجرهٔ واقعی، Sidebar و صفحات هفت حوزه |
| WB1-M02 | Dashboard و System Status | نمایش صادقانهٔ وضعیت واقعی اجزای برنامه |
| WB1-M03 | Job Center | مشاهدهٔ Jobهای واقعی و چرخهٔ وضعیت آن‌ها |
| WB1-M04 | SQLite، تنظیمات و Event/Audit Log | [Mission Brief v0.1.0 — OWNER APPROVED](QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md)؛ Scope/AC/Allowlist ثابت؛ آماده‌سازی Dispatch ZIP-only پس از Pin نهایی |
| WB1-M05 | Regression، UX، Windows packaging و Stage-1 acceptance | نسخهٔ قابل اجرای تثبیت‌شده و بستهٔ پذیرش |

**قاعدهٔ مرحلهٔ اول:** هر Mission باید برنامه را قابل اجرا نگه دارد. M01 تنها پوسته و Navigation اولیه را می‌سازد؛ M03 و M04 مجاز نیستند قبل از Missionهای وابسته، عملکرد Job یا Persistence را به‌صورت نمایشی جا بزنند.

## 6. مدل اجرای Arena و ادغام Canonical

- Alice هر Mission را با Source SHA، هدف، Allowlist فایل‌ها، Non-goals، Acceptance Criteria، دستور تست، Evidence Manifest و Stop Conditions طراحی می‌کند.
- Arena فقط در محدودهٔ Mission و با ورودی‌های Sanitized کار می‌کند و خروجی را به‌صورت ZIP طبق Arena Offline Exchange Protocol تحویل می‌دهد.
- Arena هیچ GitHub Credential، Canonical Write، Self-approval، Merge یا Release Authority ندارد.
- تا زمانی که Importer مرحلهٔ ۲ ساخته نشده، ZIP دریافتی باید خارج از Worktree و در قرنطینهٔ دستی نگهداری و بررسی شود؛ هیچ Auto-extraction یا Auto-execution مجاز نیست.
- Alice محتوای بسته، Manifest، Hash، Source SHA، مسیرها، Diff و Evidence را مستقل بازبینی می‌کند.
- تغییرات پذیرفته‌شدهٔ عادی فقط مستقیماً روی `assistant/direct-development` و طبق QF-GOV-002 ادغام می‌شوند؛ هیچ routine task/mission branch یا PR ایجاد نمی‌شود.
- `main` تغییر نمی‌کند. PR به `main` تنها برای Release Candidate با اجازهٔ صریح Taha ممکن است.
- شکست CI یا نبود شواهد به معنی توقف و اصلاح است؛ نه پذیرش مشروط بدون ثبت محدودیت.

## 7. هم‌ترازی با Roadmap موجود

این جدول فقط Crosswalk است و هیچ P-Gate را به‌طور ضمنی تصویب یا تکمیل نمی‌کند:

| QF-WB-6 | هم‌پوشانی Roadmap P0–P9 |
|---|---|
| مرحلهٔ ۱ — Foundation | P0 و بخشی از P3 |
| مرحلهٔ ۲ — Engineering/Arena | P3 |
| مرحلهٔ ۳ — Warehouse | پیش‌نیازهای Data Admission در P2/P4 |
| مرحلهٔ ۴ — Data Platform | P1، P2 و P4 |
| مرحلهٔ ۵ — Research | P5 |
| مرحلهٔ ۶ — MT5 Operations | P6 و P7 |

P8 و P9 (Demo/LIVE) بیرون از این برنامه و وابسته به Owner Gateهای مستقل هستند. Roadmap فعلی با وضعیت Draft خود باقی می‌ماند.

## 8. وضعیت فعلی برنامه

| مورد | وضعیت در زمان تصویب |
|---|---|
| برنامهٔ شش‌مرحله‌ای QF-WB-6 | OWNER APPROVED |
| Workbench Product Charter | APPROVED PRODUCT / TECHNICAL DIRECTION |
| System Architecture | TECHNICAL ARCHITECTURE BASELINE |
| Workbench executable application | NOT IMPLEMENTED |
| Arena ZIP importer inside Workbench | NOT IMPLEMENTED |
| مرحلهٔ ۱ | READY TO START |
| WB1-M01 | در حال طراحی تفصیلی؛ اجرا آغاز نشده |
| PySide6 license/distribution review | OPEN GATE قبل از توزیع |
| QF-REPO-001 | COMPLETE WITH OWNER-ACCEPTED LIMITATION |
| Effective Branch Protection / Rulesets | UNVERIFIED؛ QF-GOV-002 و کنترل‌های جبرانی لازم‌الاجرا هستند |
| MT5 Demo | NOT AUTHORIZED |
| LIVE | DISABLED / LOCKED / NOT AUTHORIZED |

## 9. معیار بسته‌شدن هر مرحله

مرحله فقط زمانی CLOSED / ACCEPTED می‌شود که همهٔ موارد زیر برای همان Source SHA وجود داشته باشند:

1. برنامهٔ قابل اجرا و UI واقعی.
2. Acceptance Criteria مرحله با نتیجهٔ تست قابل‌ردیابی.
3. Evidence Manifest با نسخهٔ Runtime، Commit SHA، فرمان‌ها، Exit Codeها و Hash خروجی‌ها.
4. Screenshot/Demo واقعی که قابلیت تکمیل‌شده را نشان دهد.
5. فهرست Known Limitations، خطاهای باز و موارد NOT IMPLEMENTED.
6. Review مستقل Alice و پذیرش Stage Gate توسط مالک برای موضوعات Owner-reserved.

وجود فایل یا موفقیت CI به‌تنهایی مرحله را تکمیل نمی‌کند.

## 10. منابع مرجع

- Workbench Product Charter: `docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_PRODUCT_CHARTER_FA.md`
- System Architecture: `docs/00_CONTROL_CENTER/QUANTFORGE_SYSTEM_ARCHITECTURE_FA.md`
- Company Operating Model: `docs/00_CONTROL_CENTER/QUANTFORGE_COMPANY_OPERATING_MODEL_AND_LOCAL_EVIDENCE_PIPELINE_FA.md`
- Arena Offline Exchange Protocol: `docs/00_CONTROL_CENTER/QUANTFORGE_ARENA_OFFLINE_WORKSPACE_AND_ARTIFACT_EXCHANGE_PROTOCOL_FA.md`
- Development & Validation Governance: `docs/00_CONTROL_CENTER/DEVELOPMENT_AND_VALIDATION_GOVERNANCE.md`
- Next Execution Roadmap (independent Draft): `docs/00_CONTROL_CENTER/QUANTFORGE_NEXT_EXECUTION_ROADMAP_FA.md`

## 11. تاریخچه نسخه

| Version | Date | Change |
|---|---|---|
| 1.0.0 | 2026-11-30 | برنامهٔ شش‌مرحله‌ای Workbench با تأیید مالک ثبت شد؛ مراحل، خروجی‌های قابل مشاهده، Gateها، خردسازی مرحلهٔ اول و مرزهای Arena/Canonical تعریف شدند. |
| 1.0.1 | 2026-12-02 | WB1-M01 Foundation Shell پذیرفته شد؛ Stage 1 همچنان IN PROGRESS است؛ WB1-M02 فقط برنامه‌ریزی شده و شروع نشده است. |
| 1.0.2 | 2026-12-03 | WB1-M02 با 13/13 معیار پذیرش ACCEPTED / INTEGRATED شد؛ M03 فقط به‌صورت پیش‌نویس فنی برای Owner Review آماده شد و هنوز Dispatch/Execution نشده است. |
| 1.0.3 | 2026-12-03 | مالک قرارداد فنی WB1-M03 v1.0.0 را تأیید کرد؛ Mission Brief به v1.0.1 با تغییر وضعیت صرفاً metadata ارتقا یافت و برای Arena ZIP-only Dispatch مجاز شد؛ اجرا هنوز آغاز نشده است. |
| 1.0.4 | 2026-12-08 | WB1-M03 با تصمیم نهایی Owner پذیرفته شد؛ AC-016 شواهد Windows را با PASS گذراند؛ وضعیت Mission به ACCEPTED / CLOSED تغییر کرد. در آن checkpoint، Payload هنوز در شاخه توسعه یکپارچه نشده بود. |
| 1.0.5 | 2026-12-08 | یکپارچه‌سازی دقیق ده مسیر R2 در assistant/direct-development با Commit eaa70e7 تأیید شد؛ Remote read-back و CI دقیق همان SHA موفق‌اند؛ Stage 1 همچنان IN PROGRESS است. |
| 1.0.6 | 2026-12-08 | Cross-reference versions aligned with Workbench Product Charter v1.1.4, Company Operating Model v1.4.4 and Arena Exchange Protocol v1.2.1. WB1-M04 remains NOT STARTED; no new Mission authorization is created. |
| 1.0.7 | 2026-12-08 | Register WB1-M04 Mission Brief v0.1.0 as DRAFT / OWNER REVIEW REQUIRED; record the 22 proposed ACs and exact 26-path allowlist. Stage 1 remains IN PROGRESS; no Arena dispatch or implementation is authorized. |
| 1.0.8 | 2026-12-08 | Taha explicitly accepted the exact WB1-M04 Mission Brief v0.1.0. Record Owner approval and authorize sanitized ZIP-only Arena dispatch after a final live source pin; implementation/integration, database creation and Stage-1 closure remain pending. |

## 12. Current execution status — 2026-12-08

- Stage 1: **IN PROGRESS**; no Stage exit gate or stage completion is claimed.
- WB1-M01 — Foundation Shell: **ACCEPTED**.
- WB1-M02 — Dashboard & System Status / Local Runtime Diagnostics: **ACCEPTED / INTEGRATED**; 13/13 Mission acceptance criteria passed. See the M02 Mission Brief §14 and sanitized Package 002 closeout.
- WB1-M03 — Job Center: **OWNER ACCEPTED / MISSION CLOSED / INTEGRATED**. All 16 ACs are accepted; AC-016 is **VERIFIED / PASS** on the Owner's Windows 10 x64 evidence, independently reviewed by Alice. R2-TESTFIX archive SHA-256: `49cd014d0433d789bcd49d42fe4e6dde6d635a7229aa4738bbf748657b83bab3`. Exact ten-path integration commit: [`eaa70e7abe3d942e7317561f0cc1d5f671fb2d53`](https://github.com/tahanazliyan/QUANTFORGE-CISD/commit/eaa70e7abe3d942e7317561f0cc1d5f671fb2d53) on `assistant/direct-development`; GitHub read-back and exact-SHA Repository Quality push run #155 and PR check both SUCCESS.
- WB1-M04 — SQLite, settings and Event/Audit Log: Mission Brief v0.1.0 **OWNER APPROVED / MISSION ACCEPTED** by Taha on 2026-12-08. Alice is authorized to pin the fresh live source SHA and prepare/supply a sanitized ZIP-only Arena work order. Actual Arena submission and payload delivery are not yet verified; implementation, integration and SQLite/database execution remain **NOT STARTED**.
- Arena ZIP importer, quarantine intake, manifest/hash/path validation, safe extraction and controlled staging remain **NOT IMPLEMENTED**.
- The accepted Mission is closed and its ten-path payload is integrated under QF-GOV-002 on `assistant/direct-development`; exact-scope verification, read-back and exact-SHA CI are complete. This factual update does not change the approved six-stage sequence, complete Stage 1, start M04, or authorize any MT5/Demo/LIVE operation.
