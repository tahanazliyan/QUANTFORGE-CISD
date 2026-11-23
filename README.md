<div dir="rtl">

# QUANTFORGE-CISD
### شرکت پژوهش، مهندسی و اعتبارسنجی سامانه‌های معاملاتی مبتنی بر CISD

![QUANTFORGE Future System Vision](docs/assets/QUANTFORGE_FUTURE_SYSTEM_VISION.svg)

> **از فرضیه تا شواهد؛ از شواهد تا تصمیم؛ و از تصمیم تا اجرا، فقط از مسیر کنترل‌شده و قابل‌ممیزی.**

</div>

## مأموریت مخزن

این مخزن هسته پژوهش و مهندسی QUANTFORGE برای تعریف دقیق CISD و ساختار بازار، مدیریت شواهد داده، مدل مرجع قطعی، اعتبارسنجی تخصصی و در مراحل بعد، ارزیابی آماری و پیاده‌سازی کنترل‌شده MT5 است.

این پروژه در حال حاضر **مرحله مهندسی و اعتبارسنجی** را طی می‌کند؛ EA آماده معامله، Provider منتخب، سیستم Shadow/Paper یا مسیر Live در وضعیت فعال وجود ندارد.

## تصمیم‌های معماری اصلی

- GitHub منبع حقیقت پایدار برای تصمیم‌ها، قراردادها، کد، نقشه‌راه و وضعیت است.
- کد و تصمیم‌های ساختاری باید قطعی، نسخه‌بندی‌شده، قابل بازپخش و بدون lookahead باشند.
- RP-01 تا RP-06 مرجع قواعد دامنه‌ای هستند؛ RP-07 قراردادها، schemaها و اعتبارسنجی را سامان می‌دهد.
- خطا، ابهام، شواهد ناقص و وضعیت ناشناخته fail-closed می‌شوند.
- پژوهش، داده، مهندسی، اعتبارسنجی، آمار، ریسک و اجرا مسئولیت‌های جدا دارند.
- Hermes متوقف شده و خارج از معماری فعال این پروژه است. هیچ Agent Runtime، ابزار یا سند کنترل بیرونی Hermes پیش‌نیاز توسعه نیست.
- شاخه فعال توسعه assistant/direct-development است؛ main تا مجوز صریح مالک پروژه محافظت می‌شود.
- آزمون محلی، انطباق تخصصی، اعتبار تجربی و مجوز انتشار چهار وضعیت متفاوت‌اند.

## معماری و نقشه‌راه مصوب

سند اصلی معماری و نقشه‌راه:

[QUANTFORGE-CISD Engineering Architecture & Roadmap](docs/00_CONTROL_CENTER/QUANTFORGE_CISD_ENGINEERING_ARCHITECTURE_AND_ROADMAP_FA.md)

ترتیب توسعه:

1. تکمیل RP-01 و پذیرش قابل‌اثبات شواهد منبع.
2. اعتبارسنجی تخصصی RP-02 تا RP-06.
3. تکمیل و آزمون end-to-end مدل مرجع قطعی و replay.
4. پژوهش تاریخی، هزینه‌محور، walk-forward و out-of-sample.
5. طراحی MT5 Data Adapter و EA ماژولار.
6. Shadow و Paper؛ سپس فقط پس از ممیزی کامل، بررسی انتشار محدود.

توسعه EA پیش از بسته‌شدن پیش‌نیازهای معنایی و شواهد، مسیر موازی مجاز نیست.

## Snapshot وضعیت — 2026-11-23

| حوزه | وضعیت |
|---|---|
| RP-07 Phase 4E/4F | Gateهای قبلی محلی موفق |
| Phase 5B3/5B4/5B5 | Gateهای قبلی محلی موفق |
| Phase 5B5 C1/C2 | 11/11 آزمون End-to-End؛ فقط Qualification قطعی Fixtureها |
| Phase 5A Traceability | 52 Invariant، 12 Evidence Gap باز، صفر Finding |
| RP-01 Phase 5B6 Increment 1 | 27/27 تست محلی موفق روی Commit 540459e |
| RP-01 Phase 5B6 Increment 2 | baseline پیش از review fix: 41/41؛ اصلاح resolver انجام شده و revalidation محلی 43/43 در انتظار است |
| RP-01 Increment 2 checkpoint | 43 تست مورد انتظار پس از review fix |
| Source Provider / Broker | هنوز انتخاب نشده |
| MT5 Adapter / EA / Strategy Tester | هنوز شروع یا تأیید نشده |
| AutoTrading / Live | غیرفعال و بدون مجوز |

**HEAD فعلی شاخه توسعه:** برای SHA زنده و وضعیت آخرین همگام‌سازی محلی، به [Current Session Handoff](docs/00_CONTROL_CENTER/QUANTFORGE_CISD_CURRENT_SESSION_HANDOFF_FA.md) مراجعه کنید؛ این README عمداً SHA متغیر را تکرار نمی‌کند.

این SHA وضعیت Remote GitHub در زمان آخرین بررسی را مشخص می‌کند؛ وضعیت Working Tree محلی فقط با اجرای Sync و بررسی Git روی Windows قابل تأیید است.

## اقدام فعال بعدی

برای اعتبارسنجی تجمیعی RP-01 Increment 1 و 2، در PowerShell 7 اجرا شود:

~~~powershell
$Repo = Join-Path $env:APPDATA "MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD"
& "$Repo\tools\local-validation\Run-Phase5B_RP01EvidenceIntegrityValidationWithClipboard.ps1"
~~~

اسکریپت مخزن را به‌صورت امن Sync می‌کند، branch/HEAD/clean working tree را بررسی می‌کند، دو مجموعه تست را اجرا می‌کند، گزارش را ذخیره و در Clipboard کپی می‌کند. marker مورد انتظار پس از عبور واقعی اصلاح رگرسیون:

**RP01_EVIDENCE_INTEGRITY_REVIEW_FIX_LOCAL_VALIDATION_PASSED**

این marker فقط RP-01 source evidence preflight، هندسه Swing و integrity/link checks پیاده‌سازی‌شده را پوشش می‌دهد؛ Policy Interpreter، انطباق کامل RP-01، Provider finality، EA، Strategy Tester یا معامله زنده را تأیید نمی‌کند.

## اصول جلوگیری از اتلاف وقت

- فقط یک بسته توسعه فعال در هر لحظه.
- از تکرار audit و تحقیق بدون تصمیم جدید یا ریسک جدید اجتناب شود.
- از ایجاد ابزار موازی برای قابلیت‌هایی که در مخزن موجود است خودداری شود.
- هیچ قانون یا گرامر مفقودی حدس زده نشود.
- authored به معنی tested نیست؛ committed به معنی validated نیست.
- Commitها تا checkpoint اعتبارسنجی محلی به‌صورت تجمیعی نگه داشته شوند.
- یک گزارش کامل و یک handoff دقیق جایگزین کپی‌کردن پراکنده خروجی‌ها شود.

## نقطه ورود و پروتکل عملیاتی هوش مصنوعی

**شروع اجباری هر اتاق جدید:** [AI Start Here & Operating Protocol](docs/00_CONTROL_CENTER/AI_START_HERE_AND_OPERATING_PROTOCOL_FA.md)

این سند ترتیب راه‌اندازی، معماری درختی دانش، مرز اختیار و کنترل اجباری پایان هر پاسخ پروژه را تعریف می‌کند.

## تداوم دانش و انتقال بین اتاق‌های گفتگو

برای جلوگیری از گم‌شدن تصمیم‌ها یا تکرار پژوهش هنگام انتقال بین اتاق‌های ChatGPT، این سه سند عملیاتی را ببینید:

- [Project Knowledge Index](docs/00_CONTROL_CENTER/QUANTFORGE_CISD_PROJECT_KNOWLEDGE_INDEX_FA.md) — نقشه اسناد مرجع و قواعد جلوگیری از تکرار.
- [Current Session Handoff](docs/00_CONTROL_CENTER/QUANTFORGE_CISD_CURRENT_SESSION_HANDOFF_FA.md) — وضعیت جاری و اقدام بعدی؛ در هر انتقال به‌روزرسانی می‌شود.
- [Session Handoff Log](docs/00_CONTROL_CENTER/QUANTFORGE_CISD_SESSION_HANDOFF_LOG_FA.md) — تاریخچه فشرده انتقال‌ها، بدون کپی محتوای اسناد.

## اسناد مرجع

| سند | کاربرد |
|---|---|
| [Engineering Architecture & Roadmap](docs/00_CONTROL_CENTER/QUANTFORGE_CISD_ENGINEERING_ARCHITECTURE_AND_ROADMAP_FA.md) | معماری شرکت، نقشه‌راه و اولویت‌ها |
| [Development & Validation Governance](docs/00_CONTROL_CENTER/DEVELOPMENT_AND_VALIDATION_GOVERNANCE.md) | گردش‌کار توسعه و Gateهای محلی |
| [Technical Decision Authority](docs/00_CONTROL_CENTER/TECHNICAL_DECISION_AUTHORITY_AND_EVIDENCE_GOVERNANCE.md) | اختیار تصمیم و سلسله‌مراتب شواهد |
| [Historical AI Organization Research](docs/00_CONTROL_CENTER/AI_TRADING_COMPANY_RESEARCH_AND_ARCHITECTURE.md) | پژوهش تاریخی؛ superseded و فاقد runtime مصوب |
| [RP-07 Specialist Validation Architecture](docs/04_SCHEMAS/RP07_PHASE_5_SPECIALIST_SEMANTIC_VALIDATION_ARCHITECTURE.md) | قرارداد لایه اعتبارسنجی تخصصی |
| [RP-07 Phase 5A Traceability](docs/08_VALIDATION/RP07_PHASE_5A_INVARIANT_TRACEABILITY_MATRIX.md) | اتصال Invariantها به شواهد و Gapها |
| [RP-01 Swing Implementation](docs/08_VALIDATION/RP07_PHASE_5B6_RP01_SOURCE_SWING_IMPLEMENTATION.md) | وضعیت Increment 1 |
| [RP-01 Evidence Integrity](docs/08_VALIDATION/RP07_PHASE_5B6_INCREMENT_2_EVIDENCE_INTEGRITY.md) | دامنه Increment 2 |
| [Local Validation Guide](tools/local-validation/README_FA.md) | اجرای محلی روی Windows |

## مرز اختیار و انتشار

- Product, capital, account access, merge to main و live release متعلق به مالک پروژه است.
- تصمیم‌های تخصصی فنی در چارچوب سیاست تفویض اختیار گرفته و مستند می‌شوند.
- main، AutoTrading و سرمایه واقعی تا عبور از Gateها و مجوز جداگانه بسته می‌مانند.
- گزارش‌ها باید Commit دقیق، محیط، فرمان، شمارش تست، نتیجه و محدودیت را نشان دهند.
