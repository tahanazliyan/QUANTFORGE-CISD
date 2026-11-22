<div dir="rtl">

# QUANTFORGE-CISD
### شرکت پژوهش، مهندسی و توسعه سامانه‌های معاملاتی هوشمند — Local-First

![QUANTFORGE Future System Vision](docs/assets/QUANTFORGE_FUTURE_SYSTEM_VISION.svg)

> **از فرضیه تا شواهد؛ از شواهد تا تصمیم؛ و از تصمیم تا اجرا، فقط از مسیر کنترل‌شده و قابل‌ممیزی.**

</div>

---

## 1. معرفی و مأموریت

**QUANTFORGE** یک پروژه بلندمدت برای ساخت یک سازمان پژوهش و مهندسی معاملاتی مبتنی بر هوش مصنوعی محلی، داده قابل‌اعتماد، منطق معاملاتی قطعی، اعتبارسنجی مستقل و کنترل ریسک است.

مخزن حاضر، هسته تخصصی **QUANTFORGE-CISD** را نگهداری می‌کند: تعریف دقیق و نسخه‌بندی‌شده مفاهیم CISD و ساختار بازار، قراردادهای داده و رویداد، مدل مرجع قطعی، اعتبارسنجی معنایی و هویتی و در مراحل بعد، پیاده‌سازی و ارزیابی سیستم معاملاتی MT5.

هدف صرفاً ساخت یک Expert Advisor نیست. هدف نهایی، ایجاد یک چرخه پژوهش و توسعه است که بتواند:

1. داده بازار را با منشأ، زمان، نسخه و میزان کامل‌بودن قابل اثبات دریافت و ارزیابی کند.
2. ساختار بازار و رویدادهای CISD را طبق قواعد صریح و بدون نگاه به آینده تشخیص دهد.
3. فرضیه‌های معاملاتی را به آزمایش‌های ابطال‌پذیر تبدیل کند.
4. نتایج را با هزینه‌های واقعی، داده خارج از نمونه و آزمون‌های مقاومتی ارزیابی کند.
5. از خطاها و نتایج گذشته برای بهبود ابزارها، حافظه، مهارت‌ها و فرایندهای عامل‌ها استفاده کند.
6. فقط پس از عبور از دروازه‌های فنی، آماری، امنیتی و ریسک، پیشنهاد ارتقا ارائه دهد.

**وضعیت فعلی:** Phase 4F، Phase 5B3، Phase 5B4 و Phase 5B5 روی Windows اعتبارسنجی محلی موفق داشته‌اند. در Phase 5B5، هر ۱۱ آزمون End-to-End عبور کرده و Bundleهای مستقل C1 و C2 هر دو `CROSS_RECORD_VALIDATION_PASSED` با Qualification برابر `VERIFIED` ثبت کرده‌اند. این تأیید به Fixtureهای قطعی محدود است؛ ممیزی تخصصی RP-01 تا RP-06 و مراحل بعدی هنوز باقی‌اند. محصول معاملاتی نهایی یا سامانه آماده معامله زنده وجود ندارد.

## 2. اصول بنیادین و غیرقابل‌مذاکره

- **Local-First:** معماری نهایی عامل‌های Hermes بر اجرای محلی متکی است. مسیر جایگزین ابری برای مدل‌ها در معماری مصوب این پروژه وجود ندارد.
- **Deterministic Core:** تصمیم‌های ساختاری و اعتبارسنجی حیاتی باید تا حد ممکن قطعی، نسخه‌بندی‌شده، بازتولیدپذیر و مستقل از برداشت آزاد مدل زبانی باشند.
- **Evidence Before Claims:** هیچ ادعای تکمیل، صحت، سودآوری یا موفقیت بدون مدرک متناسب پذیرفته نیست.
- **No Lookahead:** هیچ داده‌ای نباید پیش از زمان واقعی دسترسی‌پذیری‌اش وارد تصمیم تاریخی شود.
- **Append-Only History:** اصلاح داده و تصمیم، تاریخچه را بی‌صدا بازنویسی نمی‌کند؛ نسخه و lineage جدید ایجاد می‌شود.
- **Fail Closed:** ابهام، داده ناقص، هویت نامعتبر یا وضعیت ناشناخته نباید به تأیید ضمنی تبدیل شود.
- **Separation of Duties:** تولید سیگنال، کنترل ریسک، اجرای سفارش و تأیید انتشار مسئولیت‌های جداگانه‌اند.
- **Human Capital Authority:** مالک پروژه اختیار سرمایه، فعال‌سازی معامله زنده و انتشار نهایی را حفظ می‌کند.
- **No Silent Rule Changes:** قواعد پذیرفته‌شده CISD فقط با تصمیم نسخه‌بندی‌شده و ثبت اثر تغییر می‌کنند.
- **No Self-Certification:** عامل تولیدکننده تغییر نمی‌تواند بررسی مستقل همان تغییر را به‌جای تأیید مستقل جا بزند.

## 3. ساختار سازمانی و کارکنان هوش مصنوعی

ساختار زیر **طرح سازمانی هدف** است؛ وجود نقش در این نمودار به معنی نصب یا اجرای مستقل آن Agent در حال حاضر نیست. نقش‌ها باید به‌تدریج و بر اساس نیاز واقعی، ظرفیت سخت‌افزار، مرزبندی دسترسی و معیارهای ارزیابی فعال شوند.

| نقش | مسئولیت اصلی | مرز اختیار |
|---|---|---|
| Founder / Capital Owner | مأموریت، اهداف محصول، تخصیص سرمایه و اجازه انتشار | تنها مرجع انسانی برای سرمایه زنده و فعال‌سازی معامله واقعی |
| Alice / Technical Orchestrator | معماری، تصمیم‌های فنی، نقشه راه، تقسیم کار و یکپارچه‌سازی | اختیار فنی تفویض‌شده؛ بدون اختیار مستقل برای ریسک سرمایه یا معامله زنده |
| Research Director | طراحی پرسش پژوهشی، اولویت‌بندی منابع و آزمایش‌ها | پیشنهاد و پژوهش؛ بدون تأیید مستقل استراتژی |
| Market Data & Quality Agent | کیفیت داده، تقویم، lineage، اصلاحات، پوشش و پذیرش منبع | حق جعل زمان دریافت یا ترمیم بی‌سند داده را ندارد |
| CISD Structure Specialist | قواعد RP-01 تا RP-07، ساختار بازار و قراردادهای معنایی | تغییر قواعد فقط از مسیر تصمیم ثبت‌شده |
| Strategy Hypothesis Agent | تولید فرضیه‌های ابطال‌پذیر و محدوده پارامترها | فقط پیشنهاد؛ بدون تغییر مستقیم نسخه تولیدی |
| Quant Engineering Agent | پیاده‌سازی قطعی، Schema، مدل مرجع و تست‌ها | محیط و شاخه ایزوله؛ بدون دسترسی به اعتبارنامه‌های تولید |
| Backtest & Statistics Agent | هزینه معاملات، Walk-Forward، OOS و تحلیل پایداری | بدون استفاده زودهنگام از داده Holdout مهروموم‌شده |
| Adversarial Reviewer | کشف نشت اطلاعات، نقض قرارداد، خطا و سناریوهای شکست | نقش چالشی مستقل؛ تأیید کار خودش ممنوع |
| Risk Officer Agent | محدودیت ریسک، افت سرمایه، مواجهه، Kill Switch و مجوزپذیری | حق وتوی مستقل؛ عامل سیگنال حق عبور از آن را ندارد |
| Execution Operations Agent | چرخه سفارش، تطبیق اجرا و محیط Shadow/Paper | در مراحل پژوهش فاقد دسترسی معامله زنده |
| Memory & Audit Librarian | ثبت شواهد، تصمیم‌ها، نسخه‌ها، درس‌آموخته‌ها و Traceability | تاریخچه قابل‌ممیزی؛ بدون بازنویسی پنهان |

### چرخه همکاری کارکنان

`Observe → Diagnose → Hypothesize → Specify → Implement → Verify → Evaluate → Red-Team → Shadow → Paper → Review → Promote`

هر تحویل کار باید شامل ورودی‌های مشخص، خروجی نسخه‌بندی‌شده، شناسه شواهد، معیار پذیرش، وضعیت و مسئول بعدی باشد. اختلاف نظرها با شواهد و فرضیه‌های رقیب ثبت می‌شوند؛ تصمیم‌گیری با رأی اکثریت عامل‌ها جایگزین منطق و مدرک نمی‌شود.

## 4. تجسم معماری نرم‌افزار آینده

تصویر ابتدای README یک **طرح مفهومی** از معماری هدف است، نه اسکرین‌شات محصول موجود. اجزای اصلی آن:

1. **Human Governance Layer:** مالک پروژه، اختیار سرمایه و دروازه انتشار.
2. **Local AI Organization:** هماهنگ‌کننده فنی و عامل‌های تخصصی با دسترسی محدود.
3. **Deterministic CISD Core:** دریافت شواهد، تشخیص ساختار، ارزیابی مدل، Replay و Audit.
4. **Research & Validation Layer:** آزمون قطعی، بررسی خصمانه، آمار و گزارش بازتولیدپذیر.
5. **Shadow / Paper Layer:** مشاهده بازار و اجرای شبیه‌سازی‌شده با هزینه و تطبیق.
6. **Controlled Live Boundary:** مسیر معامله زنده که به‌صورت پیش‌فرض غیرفعال است و فقط با مجوز صریح مالک و عبور از تمام دروازه‌ها قابل بررسی خواهد بود.

## 5. نقشه راه کلان

| مرحله | هدف | وضعیت |
|---|---|---|
| Foundation & Governance | ساخت مخزن، سلسله‌مراتب منابع، کنترل تغییر و اختیار تصمیم | <strong>Established</strong> |
| RP-01…RP-06 Canonical Contracts | تثبیت قواعد منبع، ساختار، جهت، حفاظت، BOS/MSS و چرخه عمر | <strong>Baseline documented; specialist verification pending</strong> |
| RP-07 Phase 1–3 | تحلیل شکاف، Envelope هویت و Primitiveهای مشترک | <strong>Completed as design baseline</strong> |
| RP-07 Phase 4A–4D | Schema مشترک، Source/Swing، Structural Events، Lifecycle و Replay | <strong>Integrated; local schema validation passed</strong> |
| RP-07 Phase 4E | اعتبارسنجی معنایی بین رکوردها | <strong>Implemented and locally validated</strong> |
| RP-07 Phase 4F | JCS و بررسی هویت Canonical Event | <strong>Implemented and locally validated</strong> |
| RP-07 Phase 5A | ماتریس ردیابی Invariantها و ممیزی ساختاری Traceability | <strong>Locally validated on Windows; 7/7 tests, 0 findings; 12 evidence gaps remain open</strong> |
| RP-07 Phase 5A-2a…2e | Registry، Manifest، Source Admission، Context Resolver و Evidence Reconciliation | <strong>Contracts frozen; Phase 5B-3 evidence schema integration in progress</strong> |
| RP-07 Phase 5B-1/2 | هویت Protected Level، Pending Evaluation و قرارداد C1/C2 | <strong>Decisions frozen; C1/C2 semantic qualification implemented and locally validated through Phase 5B5</strong> |
| RP-07 Phase 5B-3A | Freeze واژگان، Typed Referenceها و مرز سازگاری | <strong>Contract frozen</strong> |
| RP-07 Phase 5B-3B | یازده Hash Recipe مستقل JCS/SHA-256 و Known-Answer Vectors | <strong>Implemented and locally validated</strong> |
| RP-07 Phase 5B-3C | Evidence Schema مستقل و توسعه سازگار ModelQualification/Snapshot | <strong>Implemented and locally validated</strong> |
| RP-07 Phase 5B-4 | Cross-Record Semantic Resolver و Qualification مدل‌های A/B | <strong>Implemented and locally validated</strong> |
| RP-07 Phase 5B-5 | End-to-end Qualification برای C1/C2 با H1 Bias و MSS | <strong>Implemented and locally validated; C1/C2 independently VERIFIED</strong> |
| RP-07 Specialist Validators | اعتبارسنج‌های تخصصی مستقل برای RP-01 تا RP-06 | Planned |
| Deterministic CISD Reference Model | اجرای کامل قواعد و Replay در مدل مرجع | In progress / scope expansion required |
| MT5 Data Adapter & EA | استخراج کنترل‌شده داده و پیاده‌سازی ماژولار Expert Advisor | Planned |
| Historical Research & Statistics | Backtest واقع‌گرایانه، Walk-Forward و OOS | Planned |
| Shadow / Paper | پایش و اجرای آزمایشی بدون سرمایه زنده | Planned |
| Controlled Release Review | ممیزی امنیت، ریسک، بازیابی و مجوز انتشار | Not started |

**نکته:** «قرارداد تعریف شده»، «در Schema ادغام شده»، «کد پیاده‌سازی شده»، «تست محلی موفق» و «اعتبار تجربی» وضعیت‌های متفاوت‌اند. عبور از یک مرحله به معنی تکمیل مراحل بعدی نیست.

## 6. وضعیت فعلی پروژه — Snapshot

**آخرین گزارش اعتبارسنجی محلی:** Phase 5A، `2026-11-22T14:16:59.4907872Z` (UTC)  
**شاخه توسعه:** `assistant/direct-development`  
**Commit تأییدشده:** `cecaddd7e6161d607a779e1ba0216a50a9115bdd`  
**وضعیت Sync در شروع اعتبارسنجی:** `SYNCED`  
**Working Tree در شروع اعتبارسنجی:** `CLEAN`  
**نتیجه Phase 5A:** `PHASE5A_TRACEABILITY_AUDIT_PASSED`  
**Commit مورد ممیزی Phase 5A:** `5d9506f6b9f95200db053eaeaf0735d4ea8a43ff`  
**گزارش محلی:** `%LOCALAPPDATA%\QUANTFORGE-CISD\validation\RP07-Phase5A\RP07_Phase5A_TraceabilityAudit_Latest.txt`  
**آخرین Gate مستقل قبلی:** `PHASE5B5_C1_C2_END_TO_END_VALIDATION_PASSED` در Commit `cecaddd7e6161d607a779e1ba0216a50a9115bdd`

### وضعیت Gateها

| Gate | شواهد و نتیجه |
|---|---|
| Phase 4E / 4F | Schema: ۳۶/۳۶ Positive و ۵۸/۵۸ Negative؛ Phase 4E: ۱۳/۱۳؛ Semantic Bundle: صفر Finding؛ JCS/Identity: ۲۱/۲۱؛ `IDENTITY_VALIDATION_PASSED` |
| Phase 5B3 | Evidence Schema: ۱۵/۱۵ Positive و ۳۷/۳۷ Negative؛ تست‌های JCS/SHA-256: ۲۲/۲۲؛ `PHASE5B3_VALIDATION_PASSED` |
| Phase 5B4 | Resolver: ۶۳/۶۳؛ Context مثبت: ۱ Context و ۱۶ رکورد، صفر Error/Blocker؛ Model A و B هر دو `VERIFIED`؛ Empty Bundle با کدهای مورد انتظار Fail-Closed شد |
| Phase 5B5 | آزمون‌های End-to-End: **۱۱/۱۱**؛ C1 و C2 هر دو مستقل `CROSS_RECORD_VALIDATION_PASSED` و Qualification برابر `VERIFIED`؛ صفر Error/Blocker |
| Phase 5B6 / RP-01 | پیاده‌سازی اولیه Source Admission evidence preflight و بازسازی هندسه Swing هفت‌کندلی؛ **۲۶ آزمون authored**؛ اجرای Windows هنوز در انتظار است؛ سیاست Source Admission و شواهد واقعی منبع هنوز کامل/تأیید نشده‌اند |
| Phase 5A | آزمون‌های Traceability: **۷/۷**؛ Invariantها: ۵۲؛ Gapها: ۱۲؛ لینک‌های Gap↔Invariant: ۴۲؛ Finding: **۰**؛ `PHASE5A_TRACEABILITY_AUDIT_PASSED` |

### شناسه شواهد اعتبارسنجی

| مورد | Report ID |
|---|---|
| Phase 5B4 Positive Context | `qf-cisd-cross-record:sha256:ef9e57c047daed6d0ea2b6dc4bb7fa59aae2a2bb7220f57de0d5b05faab05100` |
| Phase 5B4 Model A | `qf-cisd-cross-record:sha256:ab0488a81992273709e2ed1a3ef1355d17a5dd74ebc589045c40e08cb2c4ed58` |
| Phase 5B4 Model B | `qf-cisd-cross-record:sha256:d9a697e6b09f5d8d9b36d597bf8d5264092453146bf546523d9827adbb02f81e` |
| Phase 5B4 Empty Bundle (expected blocked) | `qf-cisd-cross-record:sha256:292dfd3c865af378d3376a7a9883cdd810135863860f47caa03e802d5f90f0fc` |
| Phase 5B5 Model C1 | `qf-cisd-cross-record:sha256:1536db26d94a2710c33895ff2afb63027ec77a6f21d5069927e0d316f796d895` |
| Phase 5B5 Model C2 | `qf-cisd-cross-record:sha256:beb8b6009c81b8c188e596029163c8dcad98f7812065d8a89e67eec8098e6e4c` |

**معنای تأیید:** Gateهای Phase 5B5 صحت مسیرهای اعتبارسنجی قطعی و Qualification Fixtureهای C1/C2 را نشان می‌دهند. Gate جدید Phase 5A فقط ساختار Traceability، پوشش ۵۲ Invariant و اتصال ۱۲ Gap را ممیزی می‌کند. `VERIFIED` در Phase 5B5 به معنی تأیید مستقل انطباق متخصص‌ها، مزیت آماری استراتژی یا مجوز استفاده معاملاتی نیست؛ ممیزی Phase 5A نیز هیچ‌یک از ۱۲ Gap را نمی‌بندد.
## 7. وضعیت توسعه: Phase 5B4 و Phase 5B5 تأییدشده؛ RP-01 در حال پیاده‌سازی

### Phase 5B4 — Cross-Record Semantic Resolver

**وضعیت:** `PHASE5B4_IMPLEMENTATION_VALIDATION_PASSED`

اعتبارسنجی Windows در Commit `cecaddd7e6161d607a779e1ba0216a50a9115bdd` با موفقیت تکرار شد:

- تست‌های Resolver: ۶۳/۶۳.
- Context مثبت: `CROSS_RECORD_VALIDATION_PASSED`، یک Context، ۱۶ رکورد، صفر Error و Blocker.
- Model A و Model B: هر دو `VERIFIED` در Smoke Fixtureهای قطعی.
- Empty Bundle: `CROSS_RECORD_VALIDATION_BLOCKED` با کدهای مورد انتظار `CONTEXT_REQUEST_REQUIRED` و `VALIDATION_CONTEXT_REQUIRED`.
- اسناد کنترل HERMES در اجرای پیش‌نیاز Phase 5B4 با Backup و Verification به‌روزرسانی شدند.

### Phase 5B5 — C1/C2 End-to-End Qualification

**وضعیت:** `PHASE5B5_C1_C2_END_TO_END_VALIDATION_PASSED`

اصلاحات Fixture در Commit `cecaddd7e6161d607a779e1ba0216a50a9115bdd` اعمال شدند و گزارش محلی نهایی همه معیارهای پذیرش را تأیید می‌کند:

| کنترل | نتیجه |
|---|---:|
| Phase 5B4 Resolver regression | ۶۳/۶۳ |
| C1/C2 End-to-End unit tests | **۱۱/۱۱** |
| Model C1 full resolver | `CROSS_RECORD_VALIDATION_PASSED` |
| C1 Qualification | `VERIFIED`؛ صفر Finding |
| Model C2 full resolver | `CROSS_RECORD_VALIDATION_PASSED` |
| C2 Qualification | `VERIFIED`؛ صفر Finding |
| Error / Blocker در مسیرهای مثبت | **۰ / ۰** |

**Report IDهای مستقل:**

- C1: `qf-cisd-cross-record:sha256:1536db26d94a2710c33895ff2afb63027ec77a6f21d5069927e0d316f796d895`
- C2: `qf-cisd-cross-record:sha256:beb8b6009c81b8c188e596029163c8dcad98f7812065d8a89e67eec8098e6e4c`

**دارایی‌های اصلی Phase 5B5:**

- `tools/cisd-validation/build_c1_c2_e2e_smoke_bundle.py`
- `tools/cisd-validation/test_phase5b5_c1_c2_e2e.py`
- `tools/local-validation/Run-Phase5B5ValidationWithClipboard.ps1`
- `tools/local-validation/Update-HermesControlCenter-Phase5B5.ps1`

### حدود اعتبار نتیجه

این تأیید فقط رفتار Resolver و Qualificationهای Fixture قطعی C1/C2 را پوشش می‌دهد. موارد زیر هنوز تأیید نشده‌اند:

- انطباق کامل و مستقل Specialistهای RP-01 تا RP-06؛
- اعتبار تجربی قواعد روی داده تاریخی مستقل و Point-in-Time کارگزار؛
- کامپایل EA، اجرای Strategy Tester، Backtest آماری و Walk-Forward؛
- Shadow/Paper execution، اتصال Broker یا مجوز AutoTrading/live.

### گام بعدی مصوب

مرحله بعد، **RP-01 تا RP-06 Specialist Conformity Audit** است: تطبیق هر قرارداد و Invariant با اعتبارسنج مستقل، طراحی آزمون‌های مثبت/منفی و ثبت Gapها. تا بسته‌شدن این ممیزی و Regressionهای وابسته، ارتقای Specialistها انجام نمی‌شود. پس از آن، مسیر MT5 Data Adapter و سپس طراحی اجرای EA بررسی خواهد شد؛ هیچ‌کدام از نتایج فعلی مجوز معامله زنده نیستند.
## 8. ساختار فعلی مخزن و جهت توسعه آن

درخت زیر ترکیبی از مسیرهای موجود و مسیرهای پیشنهادی است. علامت `[EXISTS]` یعنی مسیر در شاخه فعلی مشاهده شده؛ `[PLANNED]` یعنی صرفاً جهت معماری آینده است و نباید آن را فایل یا پوشه موجود فرض کرد.

```text
QUANTFORGE-CISD/
├── README.md                                      [EXISTS]
├── .gitignore                                     [EXISTS]
├── docs/
│   ├── 00_CONTROL_CENTER/                         [EXISTS]
│   │   ├── AI_TRADING_COMPANY_RESEARCH_AND_ARCHITECTURE.md
│   │   ├── ARENA_MISSION_1_BRIEF.md
│   │   ├── DEVELOPMENT_AND_VALIDATION_GOVERNANCE.md
│   │   ├── TECHNICAL_DECISION_AUTHORITY_AND_EVIDENCE_GOVERNANCE.md
│   │   └── SOURCE_RECONCILIATION_REPORT.md
│   ├── 03_STRATEGY/                               [EXISTS]
│   │   ├── CISD_STRATEGY_SPECIFICATION.md
│   │   └── CISD_REQUIREMENTS_TRACEABILITY.md
│   ├── 04_REQUIREMENTS/                           [EXISTS]
│   ├── 04_SCHEMAS/                                [EXISTS]
│   │   ├── CISD_EVENT_CONTRACTS.schema.json
│   │   ├── RP07_EVIDENCE_ARTIFACTS.schema.json
│   │   ├── RP07_PHASE_5B3_CROSS_CONTRACT_FREEZE_AND_SCHEMA_INTEGRATION_DECISIONS.md
│   │   ├── RP07_PHASE_5B3B_CANONICAL_HASH_RECIPE_CATALOG.md
│   │   ├── RP07_PHASE_5B4_CROSS_RECORD_SEMANTIC_RESOLVER_CONTRACT.md
│   │   ├── RP07_PHASE_5B4B_SOURCE_BUNDLE_AND_CONTRACT_ARTIFACT_RESOLUTION.md
│   │   ├── RP07_PHASE_5B4C_MODEL_EVIDENCE_LINEAGE_AND_H1_PROJECTION.md
│   │   ├── RP07_PHASE_5B4D_CONSUMPTION_LIFECYCLE_AND_TEMPORAL_CONFORMANCE.md
│   │   ├── RP07_PHASE_5B4E_CONTEXT_FINDING_SCOPE_AND_STATUS_ISOLATION.md
│   │   ├── RP07_PHASE_5B4F_QUALIFICATION_TIME_AND_SCOPE_CONFORMANCE.md
│   │   └── RP07_PHASE_5B4G_CONTEXT_EVENT_CLOSURE_AND_BUNDLE_PINNING.md
│   │   ├── CISD_EVENT_INVARIANTS.md
│   │   └── RP07_PHASE_* contracts and decisions
│   ├── 08_VALIDATION/                             [EXISTS]
│   │   ├── CISD_REFERENCE_MODEL_COVERAGE_MATRIX.md
│   │   ├── RP07_PHASE_5A_INVARIANT_TRACEABILITY_MATRIX.md
│   │   └── validation evidence and reports
│   ├── 09_LOCAL_CONTROL_CENTER/                   [EXISTS]
│   │   └── PRODUCT_REQUIREMENTS.md
│   └── assets/                                    [EXISTS]
│       └── QUANTFORGE_FUTURE_SYSTEM_VISION.svg
├── tools/
│   ├── cisd-validation/                           [EXISTS]
│   │   ├── reference_model.py
│   │   ├── validate_schema.py
│   │   ├── validate_semantics.py
│   │   ├── validate_identity.py
│   │   ├── validate_evidence_schema.py
│   │   ├── evidence_hash_contract.py
│   │   ├── cross_record_resolver.py
│   │   ├── build_cross_record_ready_smoke_bundle.py
│   │   ├── build_c1_c2_e2e_smoke_bundle.py
│   │   ├── test_cross_record_resolver.py
│   │   ├── test_phase5b5_c1_c2_e2e.py
│   │   └── tests and smoke bundles
│   └── local-validation/                          [EXISTS]
│       ├── Sync-Repository.ps1
│       ├── Run-LocalValidation.ps1
│       ├── Run-Phase4FIdentityValidationWithClipboard.ps1
│       ├── Run-Phase5B3ValidationWithClipboard.ps1
│       ├── Run-Phase5B4ValidationWithClipboard.ps1
│       ├── Run-Phase5B5ValidationWithClipboard.ps1
│       └── Update-HermesControlCenter-Phase5B5.ps1
├── src/                                           [PLANNED]
│   ├── MQL5/                                      [PLANNED]
│   ├── adapters/                                  [PLANNED]
│   └── shared/                                    [PLANNED]
├── research/                                      [PLANNED]
├── experiments/                                  [PLANNED]
├── datasets/                                     [PLANNED]
├── reports/                                      [PLANNED]
└── ops/                                          [PLANNED]
```

ساختار پوشه‌های آینده تا زمان تعریف مالکیت، قرارداد، چرخه عمر و نیاز واقعی ایجاد نمی‌شود. از ایجاد انبوه پوشه‌های خالی یا فایل‌های نمایشی خودداری می‌کنیم.

## 9. چک‌لیست‌های عملیاتی شرکت

### 9.1 پیش از شروع هر کار پژوهشی
- [ ] سؤال پژوهش دقیق و قابل ابطال است.
- [ ] منبع، تاریخ، نسخه و کیفیت شواهد ثبت شده است.
- [ ] واقعیت، فرضیه، برداشت و تصمیم پروژه از هم تفکیک شده‌اند.
- [ ] خروجی مورد انتظار و معیار پذیرش تعریف شده است.
- [ ] محدودیت دسترسی و امنیت ابزارها مشخص است.

### 9.2 پیش از هر تغییر فنی
- [ ] فایل و Commit مبنا دریافت و بررسی شده‌اند.
- [ ] قراردادها و مصرف‌کننده‌های متأثر مشخص‌اند.
- [ ] تغییر با Invariantهای قبلی سازگار است.
- [ ] آزمون مثبت، منفی و Regression متناسب تعریف شده است.
- [ ] تغییر روی شاخه توسعه و در Commitهای منطقی انجام می‌شود.
- [ ] فایل پس از Commit مجدداً دریافت و صحت آن بررسی می‌شود.

### 9.3 پیش از اعلام موفقیت
- [ ] فرمان و محیط اجرا مشخص است.
- [ ] خروجی واقعی تست در دسترس است.
- [ ] تعداد تست‌ها و نتیجه دقیق ثبت شده است.
- [ ] تست‌های اجرا‌نشده با تست‌های موفق اشتباه نشده‌اند.
- [ ] محدودیت‌ها و موارد Blocked ذکر شده‌اند.

### 9.4 پیش از هر ارتقای عامل هوش مصنوعی
- [ ] نسخه Prompt، Skill، Tool و Model ثبت شده است.
- [ ] Benchmark ثابت و Regression Suite اجرا شده‌اند.
- [ ] کیفیت پاسخ و نرخ ادعاهای بدون پشتوانه سنجیده شده است.
- [ ] مجوز ابزار و سطح دسترسی بازبینی شده است.
- [ ] نسخه قبلی و مسیر Rollback حفظ شده‌اند.
- [ ] عامل اجازه تأیید یا انتشار مستقل تغییر خودش را ندارد.

### 9.5 پیش از هرگونه پیشنهاد معامله زنده
- [ ] داده و منبع آن معتبر و Point-in-Time است.
- [ ] اعتبارسنجی ساختاری و معنایی موفق است.
- [ ] نتایج خارج از نمونه و حساسیت به هزینه‌ها بررسی شده‌اند.
- [ ] ریسک، محدودیت مواجهه و Kill Switch مستقل آزموده شده‌اند.
- [ ] Paper/Shadow و تطبیق سفارش‌ها شواهد کافی دارند.
- [ ] مالک پروژه مجوز صریح و جداگانه صادر کرده است.

## 10. اصول رشد و عملکرد کارکنان — Operating Principles

این جملات شعار تزئینی نیستند؛ باید به رفتار، معیار پذیرش و چک‌لیست قابل مشاهده تبدیل شوند.

### برای همه اعضای شرکت
- «کار انجام‌شده مهم است؛ کارِ اثبات‌شده ارزش عملیاتی دارد.»
- «سرعت بدون صحت، فقط سرعت تولید خطاست.»
- «هر ادعا باید مسیر بازگشت به شواهد داشته باشد.»
- «ابهام را پنهان نکن؛ آن را به مسئله‌ای مشخص و قابل حل تبدیل کن.»
- «هر تغییر باید قابل بازبینی، قابل بازتولید و قابل بازگشت باشد.»
- «به‌جای زیاد کار کردن، گلوگاه واقعی را پیدا کن.»
- «خطا را زود آشکار کن؛ هزینه پنهان‌کردنش چند برابر است.»
- «هیچ چک‌لیستی جای فهمیدن دلیل آن کنترل را نمی‌گیرد.»

### برای Alice و عامل‌های پژوهش و مهندسی
- «قبل از پرسیدن از انسان، منابع و شواهد در دسترس را کامل بررسی کن؛ اما هرگز جای خالی شواهد را با حدس پر نکن.»
- «اگر تصمیم فنی در حوزه اختیار تفویض‌شده است، بهترین گزینه را انتخاب کن، دلیلش را ثبت کن و مسئولیت نتیجه را بپذیر.»
- «هرگز از تعداد Agentها، حجم خروجی یا تعداد Commitها به‌عنوان معیار موفقیت استفاده نکن؛ معیار، نتیجه مستقل و قابل‌تأیید است.»
- «هر فرضیه باید امکان شکست‌خوردن داشته باشد؛ فرضیه‌ای که نمی‌توان آن را رد کرد، هنوز آزمایش علمی نیست.»
- «پس از هر تغییر، به دنبال راهی باش که ثابت کند تغییر اشتباه است.»
- «حافظه باید تصمیم‌ها را حفظ کند، نه اینکه خطاهای قدیمی را به حقیقت تبدیل کند.»
- «استقلال در اجرا به معنی استقلال از کنترل و پاسخ‌گویی نیست.»

### برای مالک پروژه و مدیر سرمایه
- «سرمایه برای اثبات فرضیه خرج نمی‌شود؛ برای اجرای مزیتی خرج می‌شود که قبلاً شواهد کافی گرفته است.»
- «اجازه پرسش و نقد آزاد است؛ اجازه عبور از کنترل ریسک خودکار نیست.»
- «تصمیم بزرگ را با هیجان نگیر؛ آن را به معیار، مدرک و حد زیان تبدیل کن.»
- «هدف، ساخت سیستمی است که بدون وابستگی به حافظه و حضور دائمی یک فرد، قابل فهم و قابل اداره باشد.»

### حلقه یادگیری سازمانی
هر جمله یا درس جدید فقط وقتی به این بخش اضافه می‌شود که:
1. یک مسئله یا رفتار واقعی را هدف بگیرد؛
2. به یک اقدام قابل مشاهده تبدیل شود؛
3. با یک معیار یا Checklist قابل ارزیابی باشد؛
4. با اصول امنیت، شواهد و اختیار پروژه تعارض نداشته باشد.

## 11. شاخص‌های عملکرد (KPIs)

**کیفیت پژوهش و معاملات**
- Net Expectancy پس از هزینه‌ها
- Profit Factor و توزیع بازده
- Maximum Drawdown و Tail Loss
- حساسیت به Spread، Commission، Slippage و Latency
- پایداری Walk-Forward و Out-of-Sample
- نرخ False Positive، Missed Setup و خطای طبقه‌بندی

**کیفیت سازمان Agentها**
- نرخ تکمیل صحیح وظایف با بررسی مستقل
- نرخ ادعاهای بدون منبع
- نرخ Regression پس از تغییر Prompt یا Skill
- قابلیت بازتولید خروجی با ورودی یکسان
- نرخ Escalation و Override انسانی
- زمان اجرا، مصرف RAM/CPU/GPU و هزینه منابع
- تعداد تخطی از مجوزها و اقدامات تأییدنشده

تعداد Agent، تعداد پیام، تعداد Commit و تعداد معامله به‌تنهایی KPI موفقیت نیستند.

## 12. اسناد مرجع و مرکزهای کنترل

| سند | کاربرد |
|---|---|
| [AI Trading Company Research & Architecture](docs/00_CONTROL_CENTER/AI_TRADING_COMPANY_RESEARCH_AND_ARCHITECTURE.md) | پژوهش سازمان چندعاملی، نقش‌ها، خودبهبودسازی و امنیت |
| [Technical Decision Authority](docs/00_CONTROL_CENTER/TECHNICAL_DECISION_AUTHORITY_AND_EVIDENCE_GOVERNANCE.md) | مرز اختیار تصمیم‌های فنی و سرمایه |
| [Development & Validation Governance](docs/00_CONTROL_CENTER/DEVELOPMENT_AND_VALIDATION_GOVERNANCE.md) | گردش توسعه، دروازه‌های کیفیت و تحویل پایدار بین نشست‌ها |
| [Arena Mission 1 Brief](docs/00_CONTROL_CENTER/ARENA_MISSION_1_BRIEF.md) | محدوده مأموریت مستندسازی اولیه |
| [CISD Strategy Specification](docs/03_STRATEGY/CISD_STRATEGY_SPECIFICATION.md) | مشخصات استراتژی |
| [CISD Requirements Traceability](docs/03_STRATEGY/CISD_REQUIREMENTS_TRACEABILITY.md) | ارتباط نیازمندی‌ها و شواهد |
| [RP-07 Schema Gap Analysis](docs/04_SCHEMAS/RP07_SCHEMA_GAP_ANALYSIS.md) | شکاف‌های قرارداد و Schema |
| [RP-07 Phase 5 Specialist Architecture](docs/04_SCHEMAS/RP07_PHASE_5_SPECIALIST_SEMANTIC_VALIDATION_ARCHITECTURE.md) | معماری اعتبارسنج‌های تخصصی |
| [Phase 5A Invariant Traceability Matrix](docs/08_VALIDATION/RP07_PHASE_5A_INVARIANT_TRACEABILITY_MATRIX.md) | ردیابی Invariantها |
| [Phase 5B-3 Cross-Contract Freeze](docs/04_SCHEMAS/RP07_PHASE_5B3_CROSS_CONTRACT_FREEZE_AND_SCHEMA_INTEGRATION_DECISIONS.md) | واژگان، ارجاع‌ها و سازگاری قراردادهای جدید |
| [Phase 5B-3B Hash Recipe Catalog](docs/04_SCHEMAS/RP07_PHASE_5B3B_CANONICAL_HASH_RECIPE_CATALOG.md) | Projectionهای مستقل JCS/SHA-256 |
| [RP-07 Evidence Artifact Schema](docs/04_SCHEMAS/RP07_EVIDENCE_ARTIFACTS.schema.json) | Schema مستقل رکوردهای شواهد و Context |
| [Local Validation Guide](docs/08_VALIDATION/LOCAL_VALIDATION_BRIDGE.md) | اجرای اعتبارسنجی محلی |
| [Local Control Center Requirements](docs/09_LOCAL_CONTROL_CENTER/PRODUCT_REQUIREMENTS.md) | نیازمندی‌های مرکز کنترل محلی |
| [Future System Vision](docs/assets/QUANTFORGE_FUTURE_SYSTEM_VISION.svg) | تصویر مفهومی معماری هدف |

## 13. قواعد به‌روزرسانی README

این README یک **Project Landing Page زنده** است و باید پس از هر تغییر مهم در وضعیت پروژه به‌روزرسانی شود.

مواردی که نیازمند بازبینی‌اند:
- تغییر وضعیت یک Phase یا Gate؛
- Commitهای مهم و نتایج اعتبارسنجی محلی؛
- تصمیم معماری یا تغییر نقش کارکنان؛
- اضافه‌شدن پوشه، ماژول یا سند مرجع مهم؛
- تغییر در نقشه راه، مرز امنیت یا اختیار انتشار؛
- ثبت درس‌آموخته‌ای که به رفتار عملیاتی تبدیل شده است.

قواعد نگهداری:
1. تاریخ آخرین Snapshot و Commit تأییدشده ثبت شود.
2. وضعیت‌ها فقط با شواهد تغییر کنند.
3. فایل‌های آرمانی یا Planned به‌عنوان قابلیت موجود معرفی نشوند.
4. جزئیات فنی کامل در سند تخصصی بماند؛ README نقشه راهنما و نمای مدیریتی باشد.
5. تاریخچه تصمیم‌های مهم در اسناد تخصصی و Commitها حفظ شود.
6. به‌روزرسانی README جایگزین Master Context و Execution Checklist محلی HERMES نیست؛ آن دو سند باید جداگانه همگام بمانند.

## 14. مرزهای فعلی اختیار و انتشار

- شاخه کاری فعال: `assistant/direct-development`
- شاخه `main`: خط انتشار محافظت‌شده؛ بدون مجوز صریح تغییر یا Merge نمی‌شود.
- معامله زنده و AutoTrading: غیرفعال و خارج از اختیار مستقل Agentها.
- اتصال به Broker و دسترسی به اعتبارنامه‌ها: فقط پس از طراحی و مجوز جداگانه.
- ابزارها، Skillها و کدهای دانلودشده: ورودی غیرقابل‌اعتماد تا زمان بررسی و آزمون.
- هر عامل دارای ابزار اجرایی باید هویت، مجوز حداقلی، محیط ایزوله، ثبت رویداد و مسیر توقف داشته باشد.

---

<div dir="rtl">

**اصل نهایی QUANTFORGE:** ما فقط یک سیستم تولیدکننده سیگنال نمی‌سازیم؛ سازمانی می‌سازیم که بتواند شواهد را جمع‌آوری کند، تصمیم را توضیح دهد، خطای خود را کشف کند، از تجربه یاد بگیرد و هیچ‌گاه سرعت یا سود احتمالی را بالاتر از صحت، امنیت و کنترل ریسک قرار ندهد.

</div>


### Phase 5B6 — RP-01 Source Evidence & Swing (increment 1)

**وضعیت:** IMPLEMENTATION AUTHORED / TARGET-WINDOWS VALIDATION PENDING

فایل‌های افزوده‌شده:
- `tools/cisd-validation/rp01_source_swing.py`
- `tools/cisd-validation/test_rp01_source_swing.py`
- `tools/local-validation/Run-Phase5B_RP01SourceSwingValidationWithClipboard.ps1`
- `docs/08_VALIDATION/RP07_PHASE_5B6_RP01_SOURCE_SWING_IMPLEMENTATION.md`

دامنه این increment:
- preflight شواهد Source Admission با fail-closed؛
- کنترل OHLC و tick alignment با Decimal؛
- الزام به هفت Revision یکتا و ترتیب 3-left / pivot / 3-right؛
- اتصال جداگانه هر کندل به Calendar و Instrument Specification تاریخی خودش؛
- بازسازی مستقل SwingHigh و SwingLow و پشتیبانی از dual-pivot؛
- محاسبه availability بدون backdating و کنترل cutoff.

**محدودیت مهم:** این مرحله هنوز policy-body interpreter برای SOURCE_ADMISSION، اعتبارسنجی cryptographic raw-payload/admission references، resolver واقعی Calendar/Timezone/Registry، و Adapter منبع واقعی را پیاده‌سازی نمی‌کند. بنابراین preflight فقط وقتی می‌تواند جلو برود که caller نتیجه سیاست دقیق و artifactهای immutable را از مسیر معتبر resolve کرده باشد؛ در غیر این صورت BLOCKED می‌ماند. هیچ Vendor/Feed انتخاب نشده است.

**آزمون‌ها:** ۲۶ تست نوشته شده‌اند؛ تا زمان دریافت گزارش PowerShell، هیچ‌کدام را اجراشده یا Passed اعلام نمی‌کنیم. ۱۲ Evidence Gap همچنان OPEN باقی می‌مانند.


### Phase 5B6 — RP-01 Evidence Integrity & Typed Linking (increment 2)

**وضعیت:** IMPLEMENTATION AUTHORED / TARGET-WINDOWS VALIDATION PENDING

افزوده‌شده:
- `tools/cisd-validation/rp01_evidence_integrity.py`
- `tools/cisd-validation/test_rp01_evidence_integrity.py`
- `tools/local-validation/Run-Phase5B_RP01EvidenceIntegrityValidationWithClipboard.ps1`
- `docs/08_VALIDATION/RP07_PHASE_5B6_INCREMENT_2_EVIDENCE_INTEGRITY.md`

این مرحله از bytes واقعی payload، هش‌های JCS/SHA-256 موجود و ارجاع‌های typed استفاده می‌کند. تست‌ها هنوز روی ویندوز اجرا نشده‌اند؛ وضعیت فقط پس از دریافت گزارش محلی قابل ارتقاست. این لایه جایگزین Policy Interpreter یا Validation Context Resolver کامل نیست.
