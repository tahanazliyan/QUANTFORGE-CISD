<div dir="rtl">

# QUANTFORGE-CISD
### شرکت پژوهش، مهندسی و اعتبارسنجی سامانه‌های معاملاتی مبتنی بر CISD

![QUANTFORGE Future System Vision](docs/assets/QUANTFORGE_FUTURE_SYSTEM_VISION.svg)

> **از فرضیه تا شواهد؛ از شواهد تا تصمیم؛ و از تصمیم تا اجرا، فقط از مسیر کنترل‌شده و قابل‌ممیزی.**

</div>

## وضعیت سنجش پیشرفت پروژه

وزن مراحل A تا H، Gateهای قابل‌اندازه‌گیری و شواهد هر Gate در فایل canonical مدل پیشرفت نگهداری می‌شوند. بلوک زیر از همان فایل تولید می‌شود؛ README منبع دوم وضعیت نیست.

<!-- BEGIN GENERATED PROJECT PROGRESS -->
> **شاخص تکمیل اعتبارسنجی‌شده نقشه‌راه مهندسی (Engineering Roadmap Completion Index): 19.5%**
> [████░░░░░░░░░░░░░░░░]
> فقط Gateهای VALIDATED با شواهد دارای Commit دقیق امتیاز می‌گیرند؛ IN_PROGRESS، BLOCKED و NOT_STARTED تا زمان عبور کامل از معیار پذیرش، سهم تکمیل ندارند.

| مرحله | وزن نقشه‌راه | تکمیل Gateهای تأییدشده | وضعیت مرحله | سهم در شاخص کل |
|---|---:|---:|---|---:|
| A — حاکمیت و قراردادهای پایه | 10% | 75% | IN_PROGRESS | 7.5% |
| B — شواهد منبع و Swing در RP-01 | 20% | 60% | IN_PROGRESS | 12.0% |
| C — اعتبارسنجی تخصصی RP-02 تا RP-06 | 20% | 0% | BLOCKED | 0.0% |
| D — مدل مرجع قطعی CISD | 15% | 0% | BLOCKED | 0.0% |
| E — پژوهش تاریخی و ارزیابی آماری | 15% | 0% | BLOCKED | 0.0% |
| F — اتصال MT5 و Expert Advisor | 10% | 0% | BLOCKED | 0.0% |
| G — عملیات Shadow و Paper | 5% | 0% | BLOCKED | 0.0% |
| H — ممیزی مستقل و انتشار محدود | 5% | 0% | BLOCKED | 0.0% |

> مدل: 0.1.0 · وزن مراحل: 100% · مبنای شواهد اولیه: 7c1ae88869571527dcb86e5cb1d34d43c442435c
> این شاخص، میزان آمادگی استراتژی، سودآوری، صلاحیت انتشار یا مجوز معامله زنده را اندازه‌گیری نمی‌کند.
<!-- END GENERATED PROJECT PROGRESS -->

### بازتولید و کنترل همگامی نوار پیشرفت

```powershell
python .\tools\project-progress\render_progress.py --write
python .\tools\project-progress\render_progress.py --check
python -m unittest discover -s tools\project-progress -p "test_*.py" -v
```

مدل مرجع: [PROJECT_PROGRESS_MODEL.json](docs/00_CONTROL_CENTER/PROJECT_PROGRESS_MODEL.json) · ابزار تولید: [render_progress.py](tools/project-progress/render_progress.py).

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

## مدل عملیاتی شرکت و معماری عملیات محلی

مدل فعال و مصوب شرکت، نقش‌های Taha/Alice/Arena، سه ستون AI Workforce / Local Operations / Knowledge & Evidence و معماری Local Evidence Pipeline در این سند ثبت شده است:

[Company Operating Model & Local Evidence Pipeline](docs/00_CONTROL_CENTER/QUANTFORGE_COMPANY_OPERATING_MODEL_AND_LOCAL_EVIDENCE_PIPELINE_FA.md) · [Decision Register](docs/00_CONTROL_CENTER/QUANTFORGE_DECISION_REGISTER_FA.md).

این تصمیم‌ها هنوز به معنی پیاده‌سازی Local Control Center یا MT5 Adapter نیستند. وضعیت اجرایی و اقدام بعدی در Current Session Handoff ثبت می‌شود.

## زیرساخت Agent محلی و سیاست هزینه — 2026-11-26

الزام مالک پروژه برای MVP نیروی کار مهندسی هوش مصنوعی: **Free/Open Source، Self-hosted و بدون اشتراک پولی یا Paid Model API** مگر با مجوز جداگانه. اجرای محلی Agent و اجرای محلی مدل زبانی دو موضوع مستقل‌اند؛ نصب Agent محلی به‌تنهایی هزینه Inference را صفر نمی‌کند.

- OpenHands Agent Canvas + Agent Server گزینهٔ ارزیابی‌شونده برای میزبانی محلی است؛ Runtime نهایی هنوز انتخاب یا نصب نشده است.
- Candidate امن: اجرای Agent Canvas CLI و Agent Server بیرونی روی میزبان Ubuntu به‌عنوان Control Plane مورد اعتماد، همراه با Docker Conversation Runtime و Execution Container مستقل برای هر Conversation. Control Plane به Docker endpoint نیاز دارد؛ این امتیاز فقط در میزبان مورد اعتماد می‌ماند و Docker Socket هرگز به Container اجرای Agent داده نمی‌شود.
- Agent نباید به Credentialها، GitHub Write Token، پروفایل Windows یا فایل‌های خارج از Allowlist دسترسی داشته باشد.
- Ubuntu-24.04 روی درایو D و در مسیر D:\WSL\Ubuntu-24.04 قرار دارد؛ VHDX برابر 1.37 GB است و انتقال لازم نیست.
- Ubuntu به دلیل Disabled بودن VirtualMachinePlatform هنوز اجرا نمی‌شود؛ Docker و OpenHands نصب نشده‌اند.
- تصویر یکپارچه Agent Canvas با --privileged برای QUANTFORGE رد شده است. مسیر مستندشده‌ای که اکنون ارزیابی می‌شود: Agent Canvas CLI روی میزبان + Outer Agent Server مورد اعتماد + یک Docker Execution Container برای هر Conversation؛ این مسیر هنوز نصب یا آزموده نشده است. پیش‌نیازهای اعلام‌شده Node.js 24+، uv و Docker Engine/Desktop هستند.
- Rootless Docker در Ubuntu 24.04 روی WSL به دلیل وضعیت AppArmor و Kernel هنوز تأیید نشده؛ محدودیت‌های امنیتی برای رفع خطا غیرفعال نمی‌شوند. Docker Desktop فقط fallback مشروط است.
- هیچ تغییر Windows/WSL/Docker یا هزینه پولی مجاز یا انجام نشده است. M-0003 همچنان BLOCKED / NOT_STARTED است.

مرجع تصمیم و گزارش کامل: [Local Agent Runtime & Zero-Cost Policy](docs/00_CONTROL_CENTER/QUANTFORGE_LOCAL_AGENT_RUNTIME_AND_ZERO_COST_POLICY_FA.md). این زیرساخت نیروی کار توسعه از Runtime محصول معاملاتی جداست و QF-LOC-003 / QF-PROD-002 را تغییر نمی‌دهد.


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
| RP-07 Phase 4E/4F | Gateهای قبلی محلی موفق؛ دامنه هر Gate در اسناد Validation ثبت شده است |
| Phase 5B3/5B4/5B5 | Gateهای قبلی محلی موفق؛ Phase 5B4 cross-record suite برابر 77/77 به‌همراه smoke gateهای مقرر |
| Phase 5B5 C1/C2 | 11/11 آزمون End-to-End؛ Qualification فقط برای Fixtureهای قطعی |
| Phase 5A Traceability | 52 Invariant، 12 Evidence Gap باز؛ صفر Finding در snapshot ممیزی |
| RP-01 Phase 5B6 / Source & Swing | 27/27 تست محلی موفق |
| RP-01 Evidence Integrity | 16/16 تست محلی موفق |
| RP-01 SourceCorrection Specialist | 20/20 تست محلی موفق |
| RP-01 Aggregate | **63/63** روی Commit a9ddd3835c72bdeb883ba65b453e9a3f6af5456b؛ Safe Sync برابر SYNCED و Working Tree برابر CLEAN طبق گزارش مالک |
| RP-01 remaining semantic work | Source Admission policy-body interpretation، provenance authority، provider finality/receipt، calendar/coverage semantics و کامل‌بودن Context همچنان باز هستند |
| Typed Reference Audit | سه مصرف‌کننده Provenance، approval provenance پروفایل منبع، timezone-data provenance و سه مسیر Calendar Closure تفکیک شده‌اند؛ target/authority/hash/time grammar و resolver contract همچنان OPEN |
| Source Provider / Feed / Broker | هنوز انتخاب نشده |
| MT5 Adapter / EA / Strategy Tester | هنوز شروع یا تأیید نشده |
| AutoTrading / Live | غیرفعال و بدون مجوز |

**HEAD فعلی شاخه توسعه:** برای SHA زنده و وضعیت آخرین همگام‌سازی محلی، به [Current Session Handoff](docs/00_CONTROL_CENTER/QUANTFORGE_CISD_CURRENT_SESSION_HANDOFF_FA.md) مراجعه کنید؛ این README عمداً SHA متغیر را تکرار نمی‌کند.

این SHA وضعیت Remote GitHub در زمان آخرین بررسی را مشخص می‌کند؛ وضعیت Working Tree محلی فقط با اجرای Sync و بررسی Git روی Windows قابل تأیید است.

## اقدام فعال بعدی

ادامه ممیزی Typed Reference در دو مسیر وابسته:

1. ادامه formalization قرارداد authority/approval برای سه مصرف‌کننده Provenance، به‌ویژه SourceCapabilityProfile؛
2. تعیین provenance مستقل publisher/acquisition برای timezone database؛
3. formalization رابطه سه مسیر Calendar Closure و grammar زمان محلی، DST و تبدیل قطعی به UTC؛
4. تکمیل consumer-to-resolver matrix بدون گسترش fallback عمومی؛
5. به‌روزرسانی مدل پیشرفت فقط پس از دریافت و بررسی شواهد Gate جدید؛ README باید با اجرای renderer از مدل canonical بازتولید شود.

تا زمان تصویب target grammar و قراردادهای Authority/Closure، پیاده‌سازی Resolver جدید ممنوع است.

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

- [پرامپت اتاق بعدی](00_QUANTFORGE_NEXT_ROOM_PROMPT_FA.md) — دستور انتقال کامل برای ادامه پروژه با Arena به‌عنوان مجری اصلی؛ پیش از استفاده با آخرین وضعیت GitHub تطبیق داده شود.

برای جلوگیری از گم‌شدن تصمیم‌ها یا تکرار پژوهش هنگام انتقال بین اتاق‌های ChatGPT، این سه سند عملیاتی را ببینید:

- [Project Knowledge Index](docs/00_CONTROL_CENTER/QUANTFORGE_CISD_PROJECT_KNOWLEDGE_INDEX_FA.md) — نقشه اسناد مرجع و قواعد جلوگیری از تکرار.
- [Current Session Handoff](docs/00_CONTROL_CENTER/QUANTFORGE_CISD_CURRENT_SESSION_HANDOFF_FA.md) — وضعیت جاری و اقدام بعدی؛ در هر انتقال به‌روزرسانی می‌شود.
- [Session Handoff Log](docs/00_CONTROL_CENTER/QUANTFORGE_CISD_SESSION_HANDOFF_LOG_FA.md) — تاریخچه فشرده انتقال‌ها، بدون کپی محتوای اسناد.

## اسناد مرجع

| سند | کاربرد |
|---|---|
| [Engineering Architecture & Roadmap](docs/00_CONTROL_CENTER/QUANTFORGE_CISD_ENGINEERING_ARCHITECTURE_AND_ROADMAP_FA.md) | معماری شرکت، نقشه‌راه و اولویت‌ها |
| [Development & Validation Governance](docs/00_CONTROL_CENTER/DEVELOPMENT_AND_VALIDATION_GOVERNANCE.md) | گردش‌کار توسعه و Gateهای محلی |
| [Local Agent Runtime & Zero-Cost Policy](docs/00_CONTROL_CENTER/QUANTFORGE_LOCAL_AGENT_RUNTIME_AND_ZERO_COST_POLICY_FA.md) | Runtime نامزد Agent محلی، سیاست بدون هزینه پولی و وضعیت Preflight |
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
