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

**وضعیت فعلی:** Phase 5B3 با موفقیت روی Windows اعتبارسنجی شده است. توسعه Phase 5B4 (Cross-Record Semantic Resolver) روی شاخه توسعه در جریان است و هنوز اعتبارسنجی محلی نشده؛ محصول معاملاتی نهایی یا سامانه آماده معامله زنده وجود ندارد.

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
| RP-07 Phase 5A | ماتریس ردیابی Invariantها و ممیزی Registry/Dataset | <strong>Contract/audit baseline established</strong> |
| RP-07 Phase 5A-2a…2e | Registry، Manifest، Source Admission، Context Resolver و Evidence Reconciliation | <strong>Contracts frozen; Phase 5B-3 evidence schema integration in progress</strong> |
| RP-07 Phase 5B-1/2 | هویت Protected Level، Pending Evaluation و قرارداد C1/C2 | <strong>Decisions frozen; opt-in schema integration authored; semantic validator pending</strong> |
| RP-07 Phase 5B-3A | Freeze واژگان، Typed Referenceها و مرز سازگاری | <strong>Contract frozen</strong> |
| RP-07 Phase 5B-3B | یازده Hash Recipe مستقل JCS/SHA-256 و Known-Answer Vectors | <strong>Catalog, implementation and tests authored; Windows validation pending</strong> |
| RP-07 Phase 5B-3C | Evidence Schema مستقل و توسعه سازگار ModelQualification/Snapshot | <strong>Schema and fixtures authored; Windows validation pending</strong> |
| RP-07 Specialist Validators | اعتبارسنج‌های تخصصی مستقل برای RP-01 تا RP-06 | Planned |
| Deterministic CISD Reference Model | اجرای کامل قواعد و Replay در مدل مرجع | In progress / scope expansion required |
| MT5 Data Adapter & EA | استخراج کنترل‌شده داده و پیاده‌سازی ماژولار Expert Advisor | Planned |
| Historical Research & Statistics | Backtest واقع‌گرایانه، Walk-Forward و OOS | Planned |
| Shadow / Paper | پایش و اجرای آزمایشی بدون سرمایه زنده | Planned |
| Controlled Release Review | ممیزی امنیت، ریسک، بازیابی و مجوز انتشار | Not started |

**نکته:** «قرارداد تعریف شده»، «در Schema ادغام شده»، «کد پیاده‌سازی شده»، «تست محلی موفق» و «اعتبار تجربی» وضعیت‌های متفاوت‌اند. عبور از یک مرحله به معنی تکمیل مراحل بعدی نیست.

## 6. وضعیت فعلی پروژه — Snapshot

**آخرین اعتبارسنجی محلی تأییدشده:** 2026-11-22  
**Commit محلی در آخرین گزارش کاربر:** `e89c7217a03bfa16c41c7ff446c7fab8d4ed543c` — Working Tree: `CLEAN`  
**شاخه توسعه GitHub:** [assistant/direct-development](https://github.com/tahanazliyan/QUANTFORGE-CISD/tree/assistant/direct-development) — شامل بسته جدید Phase 5B-3 و جلوتر از نسخه محلی است.  
**وضعیت همگام‌سازی:** نسخه محلی هنوز Phase 5B-3 را دریافت نکرده؛ اجرای Windows بسته جدید در انتظار است.

### آخرین شواهد اجرای موفق روی Windows (پیش از بسته Phase 5B-3)

| کنترل | نتیجه ثبت‌شده |
|---|---|
| Sync شاخه توسعه | SYNCED — Exit 0 |
| RFC 8785 dependency | نسخه Pin شده 0.1.4 موجود |
| Draft 2020-12 Schema | 103 definitions |
| Positive schema cases | 31/31 |
| Negative schema probes | 39/39 rejected |
| Phase 4E unit tests | 13/13 passed |
| Phase 4E semantic smoke bundle | 6 events, 0 findings |
| Phase 4F identity tests | 21/21 passed |
| Phase 4F identity smoke bundle | 1 event, 0 findings |
| Final status | `PHASE4F_IDENTITY_VALIDATION_PASSED` |

این شواهد فقط همان کنترل‌های مشخص‌شده را تأیید می‌کند. این موارد هنوز اثبات نشده‌اند:

- تکمیل اعتبارسنجی تخصصی تمام Invariantهای RP-01 تا RP-06؛
- کامل‌بودن تاریخی داده‌های کارگزار یا اثبات Finality آن‌ها؛
- اعتبارسنجی محلی Schemaهای جدید 5B-3 و یازده Hash Recipe افزوده‌شده؛
- اجرای Cross-Record Resolver و Semantic Validatorهای تخصصی Phase 5؛
- کامپایل نهایی EA در MetaEditor؛
- صحت عملکرد در Strategy Tester یا حساب Demo؛
- سودآوری، پایداری آماری یا آمادگی معامله زنده.

### چک‌لیست وضعیت

- [x] توسعه روی شاخه مستقل `assistant/direct-development`
- [x] حفظ جدایی شاخه توسعه از `main`
- [x] اعتبارسنجی محلی Schema فعلی
- [x] تست‌های Phase 4E و Semantic Bundle
- [x] تست‌های Phase 4F و Identity Bundle
- [x] مستندسازی تصمیم‌های Phase 5A-2 و Phase 5B-1/2
- [x] Freeze نام فیلدها، Typed Referenceها و Statusها در Phase 5B-3A
- [x] تعریف یازده Hash Recipe و بردارهای Domain-Separation در Phase 5B-3B
- [x] افزودن پیاده‌سازی اولیه Hash و ۲۲ تست نوشته‌شده
- [x] ادغام Schema مستقل Evidence و توسعه سازگار ModelQualification در Phase 5B-3C
- [x] اجرای اعتبارسنجی یکپارچه Phase 5B-3 روی Windows — `PHASE5B3_VALIDATION_PASSED` در Commit `8eef393393a0e3f1d434ec6226fb092a70270b6a`
- [ ] اعتبارسنجی محلی Phase 5B-4 و بررسی گزارش کامل Resolver
- [ ] تکمیل Semantic Validatorهای تخصصی RP-01 تا RP-06
- [ ] تکمیل و ارزیابی مستقل مدل مرجع
- [ ] ساخت Adapter داده MT5 با شواهد کافی درباره پوشش و زمان
- [ ] پیاده‌سازی و کامپایل مرحله‌ای EA
- [ ] Backtest واقع‌گرایانه و ارزیابی خارج از نمونه
- [ ] Shadow و Paper Trading
- [ ] بررسی نهایی امنیت و ریسک
- [ ] مجوز صریح مالک برای هرگونه معامله زنده

## 7. وضعیت فعلی توسعه: Phase 5B3 تأییدشده / Phase 5B4 در حال توسعه

### Phase 5B3 — تأیید محلی موفق

گزارش یکپارچه‌ای که روی Windows اجرا و دریافت شد، این نتایج را ثبت کرد:

| کنترل | نتیجه |
|---|---:|
| Primary Schema | ۱۰۳ تعریف |
| Fixtureهای مثبت Primary | ۳۶/۳۶ |
| Probeهای منفی Primary | ۵۲/۵۲ |
| Evidence Schema | ۷۰ تعریف |
| Fixtureهای مثبت Evidence | ۱۵/۱۵ |
| Probeهای منفی Evidence | ۳۶/۳۶ |
| Hash Recipe | ۱۱ |
| Hash Unit Tests | ۲۲/۲۲ |
| Phase 4E | ۱۳/۱۳ تست؛ ۶ رویداد و صفر Finding |
| Phase 4F | ۲۱/۲۱ تست؛ ۱ رویداد و صفر Finding |

**نتیجه ثبت‌شده:** `PHASE5B3_VALIDATION_PASSED`  
**Commit تأییدشده:** `8eef393393a0e3f1d434ec6226fb092a70270b6a`

این نتیجه فقط کنترل‌های بالا را تأیید می‌کند؛ اثبات کامل Invariantهای RP-01 تا RP-06، صحت Adapter داده، کامپایل EA، نتایج Strategy Tester یا سودآوری نیست.

### Phase 5B4 — Cross-Record Semantic Resolver

**وضعیت:** پیاده‌سازی و Fixtureها نوشته شده‌اند؛ اعتبارسنجی محلی Windows هنوز اجرا نشده است.

زیرساخت فعلی شامل این موارد است:

- قرارداد ورودی نسخه‌دار `SOURCE_EVENT_BUNDLE` و محاسبه JCS/SHA-256.
- `ContractArtifact` با بررسی Hash دقیق بایت‌های UTF-8.
- Resolver برای Registry، Dataset Manifest، Revision Index، Coverage Ledger، Source Admission، Source Observation و Synchronization.
- بازسازی مستقل وضعیت Validation Context و جلوگیری از پذیرش Context ناقص یا حل‌نشده.
- محاسبه مستقل Status هر Context بر اساس Dependency Closure خودش؛ خطای رکورد نامرتبط وضعیت Context سالم را تغییر نمی‌دهد، اما همچنان در Overall Bundle Status باقی می‌ماند.
- کنترل ProtectedLevel به‌عنوان alias دقیق Swing، زنجیره MSS، تداوم BOS، Protection Epoch و مصرف یک‌باره.
- دروازه‌های اولیه Model A و B و اتصال شواهد ModelQualification به Lineage، Instrument و Cutoff.
- چرخه Consumption مطابق RP-02/RP-05: مصرف Raw Break، مصرف BOS و مصرف ProtectedLevel هنگام ثبت MSS Candidate؛ با تفکیک Market Event Time از Availability و جداسازی کلیدها بر اساس Dataset Lineage. خانواده Policy نیز برای هر Purpose به‌ترتیب از `BREAK_REFERENCE_SELECTOR`، `CONTINUATION_SELECTOR` و `PROTECTED_LEVEL_SELECTOR` resolve می‌شود.
- الزام H1 Bias برای C1/C2 و اتصال MSS پذیرفته‌شده به Snapshot دقیق H1.

**دارایی‌های پیاده‌سازی:**

- `tools/cisd-validation/cross_record_resolver.py`
- `tools/cisd-validation/build_cross_record_ready_smoke_bundle.py`
- `tools/cisd-validation/test_cross_record_resolver.py`
- `tools/cisd-validation/cross_record_blocked_smoke_bundle.json`
- `tools/local-validation/Run-Phase5B4ValidationWithClipboard.ps1`
- `tools/local-validation/Update-HermesControlCenter-Phase5B4.ps1`
- `docs/04_SCHEMAS/RP07_PHASE_5B4_CROSS_RECORD_SEMANTIC_RESOLVER_CONTRACT.md`
- `docs/04_SCHEMAS/RP07_PHASE_5B4B_SOURCE_BUNDLE_AND_CONTRACT_ARTIFACT_RESOLUTION.md`
- `docs/04_SCHEMAS/RP07_PHASE_5B4C_MODEL_EVIDENCE_LINEAGE_AND_H1_PROJECTION.md`
- `docs/04_SCHEMAS/RP07_PHASE_5B4D_CONSUMPTION_LIFECYCLE_AND_TEMPORAL_CONFORMANCE.md`
- `docs/04_SCHEMAS/RP07_PHASE_5B4E_CONTEXT_FINDING_SCOPE_AND_STATUS_ISOLATION.md`
- `docs/04_SCHEMAS/RP07_PHASE_5B4F_QUALIFICATION_TIME_AND_SCOPE_CONFORMANCE.md`
- `docs/04_SCHEMAS/RP07_PHASE_5B4G_CONTEXT_EVENT_CLOSURE_AND_BUNDLE_PINNING.md`

**بسته اعتبارسنجی محلی Phase 5B4:**

پس از همگام‌سازی امن شاخه توسعه، از PowerShell 7 اجرا شود:

```powershell
$Repo = Join-Path $env:APPDATA "MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD"
& "$Repo\tools\local-validation\Run-Phase5B4ValidationWithClipboard.ps1"
```

این Runner ابتدا شاخه `assistant/direct-development` و تمیزبودن Working Tree را کنترل می‌کند؛ سپس Gateهای Phase 5B3 را دوباره اجرا می‌کند که ممکن است شاخه را با Safe Fast-Forward به‌روز کند. پس از آن Branch، HEAD و Working Tree دوباره بررسی می‌شوند و اگر Commit تغییر کرده باشد، Runner از نسخه همگام‌شده خودش دوباره اجرا می‌شود؛ حرکت دوباره شاخه در مرحله Re-entry باعث توقف Fail-Closed خواهد شد. Runner هیچ Push یا عملیات مخرب Git انجام نمی‌دهد. سپس تست‌های Resolver، یک Context مثبت READY، دو مسیر مثبت Model A و Model B و یک Bundle عمداً ناقص با نتیجه مورد انتظار BLOCKED را بررسی می‌کند. مجموعه تست Resolver در وضعیت فعلی ۵۹ تست قابل‌کشف دارد و Runner تعداد اجراشده را دقیقاً کنترل می‌کند؛ بنابراین پیام کلی `OK` بدون اجرای تمام تست‌ها پذیرفته نمی‌شود. پس از موفقیت همه Gateها، دو سند کنترل HERMES با Backup و Verification به‌صورت idempotent به‌روزرسانی می‌شوند.

**معیار خروج:** نشانگر `PHASE5B4_IMPLEMENTATION_VALIDATION_PASSED` و گزارش بدون Error/Blocker برای مسیرهای مثبت. خروجی BLOCKED برای Bundle خالی، رفتار صحیح Fail-Closed محسوب می‌شود.

این Gate هنوز اعتبارسنجی مثبت کامل C1/C2، انطباق تخصصی کامل RP-01 تا RP-06، کامپایل EA یا مجوز معامله را پوشش نمی‌دهد. وضعیت Phase 5B4 تا زمان اجرای Runner و بررسی گزارش واقعی، **AUTHORED / NOT LOCALLY VALIDATED** باقی می‌ماند.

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
│   │   ├── test_cross_record_resolver.py
│   │   └── tests and smoke bundles
│   └── local-validation/                          [EXISTS]
│       ├── Sync-Repository.ps1
│       ├── Run-LocalValidation.ps1
│       ├── Run-Phase4FIdentityValidationWithClipboard.ps1
│       └── Run-Phase5B3ValidationWithClipboard.ps1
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
| [Development & Validation Governance](docs/00_CONTROL_CENTER/DEVELOPMENT_AND_VALIDATION_GOVERNANCE.md) | گردش توسعه مستقیم و اعتبارسنجی |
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
