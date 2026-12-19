# QUANTFORGE-CISD — معماری مهندسی و نقشه‌راه توسعه شرکت

- Document ID: QF-CISD-ARCH-ENG-001
- Version: 1.0.6
- Status: DECIDED ARCHITECTURE BASELINE / INCREMENTAL IMPLEMENTATION
- Effective date: 2026-11-26
- Development branch: assistant/direct-development
- Product, capital and release authority: Project owner
- Technical architecture and implementation authority: delegated project technical lead
- Scope: شرکت و مخزن QUANTFORGE-CISD، از تعریف قواعد تا اعتبارسنجی و انتشار کنترل‌شده

## 1. تصمیم اجرایی

QUANTFORGE-CISD یک پروژه مهندسی و پژوهش تخصصی برای تعریف، پیاده‌سازی، ارزیابی و در نهایت عملیاتی‌کردن سامانه معاملاتی مبتنی بر CISD است.

این پروژه در حال حاضر یک **سامانه پژوهش و اعتبارسنجی نرم‌افزاری** است؛ نه سازمان چندعاملی فعال، نه پلتفرم خودمختار هوش مصنوعی و نه اکسپرت آماده معامله.

تصمیم‌های معماری قطعی:

1. **یک منبع حقیقت پایدار:** مخزن GitHub و اسناد نسخه‌بندی‌شده آن مرجع تصمیم‌ها، قراردادها، کد، نقشه‌راه و وضعیت اعتبارسنجی است.
2. **یک مسیر توسعه فعال:** شاخه assistant/direct-development؛ شاخه main خط انتشار محافظت‌شده باقی می‌ماند.
3. **هسته قطعی و شواهد‌محور:** قواعد ساختار بازار، زمان‌مندی، هویت داده و ارزیابی باید با منطق قابل‌آزمون و خروجی بازتولیدپذیر پیاده‌سازی شوند.
4. **تفکیک مسئولیت‌ها:** پژوهش، تعریف قاعده، داده، مهندسی، اعتبارسنجی، ارزیابی آماری، ریسک و اجرا مرزهای جدا دارند.
5. **اعتبارسنجی قبل از توسعه معاملاتی:** ابتدا قراردادها و صحت معنایی RP-01 تا RP-06؛ سپس مدل مرجع؛ سپس پژوهش آماری؛ پس از آن اتصال MT5 و EA.
6. **عدم خودتأییدی:** وجود کد یا عبور از تست‌های محدود، جایگزین ممیزی مستقل و شواهد تجربی نیست.
7. **اختیار انسانی محفوظ:** مالک پروژه اختیار محصول، سرمایه، اتصال حساب واقعی، Merge به main و انتشار نهایی را حفظ می‌کند.

## 2. مأموریت، خروجی و مرز محصول

### مأموریت

ساخت چرخه‌ای که داده بازار را با منشأ و زمان قابل اثبات دریافت کند، قواعد CISD و ساختار بازار را بدون نگاه به آینده بازسازی کند، فرضیه‌های معاملاتی را به آزمایش‌های ابطال‌پذیر تبدیل کند و فقط بر مبنای شواهد کافی به مراحل عملیاتی بعدی برود.

### خروجی‌های اصلی

- مشخصات رسمی و نسخه‌بندی‌شده CISD و مدل‌های معاملاتی.
- قراردادهای داده، شواهد، رویداد، هویت و چرخه عمر.
- مدل مرجع قطعی برای بازسازی ساختار بازار و رویدادها.
- اعتبارسنج‌های تخصصی مستقل برای RP-01 تا RP-06.
- ابزارهای بازپخش تاریخی، آزمایش و گزارش‌گیری بازتولیدپذیر.
- در مراحل بعد، MT5 Data Adapter و Expert Advisor ماژولار.
- فرایند آماری، Shadow/Paper و دروازه انتشار کنترل‌شده.

### خارج از دامنه فعلی

- راه‌اندازی یا نگهداری Hermes، Agent Runtime یا سازمان چندعاملی خودمختار.
- انتخاب یا اتصال Broker و Provider داده پیش از تکمیل معیارهای پذیرش منبع.
- اجرای AutoTrading یا معامله با سرمایه واقعی.
- ادعای سودآوری پیش از ارزیابی آماری مستقل و واقع‌گرایانه.
- توسعه EA موازی با حل‌نشده‌ماندن قواعد ساختار بازار و شواهد منبع.

**تصمیم Hermes:** پروژه Hermes متوقف و از معماری فعال QUANTFORGE-CISD خارج است. هیچ فایل کنترل بیرونی، سرویس، مدل، Agent یا مسیر ابری/محلی Hermes نباید پیش‌نیاز، وابستگی یا مقصد به‌روزرسانی این مخزن باشد. اسناد Hermes صرفاً منبع تاریخی برای استخراج اصول عمومی و غیر اجرایی‌اند.

## 3. مدل عملیاتی شرکت: مسئولیت‌ها، نه Agentهای فرضی

نقش‌های زیر **حوزه‌های مسئولیت و کنترل** هستند. این جدول به معنی نصب، اجرا یا وجود Agentهای مستقل نیست.

| حوزه مسئولیت | خروجی قابل تحویل | اختیار و محدودیت |
|---|---|---|
| مالک محصول و سرمایه | مأموریت، اولویت محصول، سرمایه و مجوز انتشار | تصمیم نهایی درباره سرمایه، حساب زنده و Merge به main |
| رهبری فنی و معماری | نقشه‌راه، تصمیم فنی، یکپارچه‌سازی و نگهداری مخزن | اختیار تفویض‌شده فنی؛ بدون اختیار سرمایه و معامله زنده |
| پژوهش استراتژی | فرضیه‌ها، منابع، تعریف عملیاتی و طراحی آزمایش | فرضیه را به‌جای قاعده تأییدشده معرفی نمی‌کند |
| داده و کیفیت منبع | lineage، پوشش، revision، calendar، availability و پذیرش منبع | حق جعل دریافت، زمان‌بندی یا تکمیل داده را ندارد |
| مهندسی کمی و نرم‌افزار | schema، مدل مرجع، ابزارها، پیاده‌سازی و تست | تغییرات نسخه‌بندی‌شده و قابل بازبینی |
| اعتبارسنجی و ممیزی | آزمون‌های مستقل، counterexample، traceability و گزارش | نتیجه را فقط در دامنه آزموده‌شده تأیید می‌کند |
| آمار و ارزیابی | هزینه، backtest، walk-forward، OOS و robustness | از داده holdout مهروموم‌شده برای tuning استفاده نمی‌کند |
| ریسک و عملیات | محدودیت ریسک، reconciliation، kill switch و آمادگی اجرا | حق توقف مسیر ناایمن؛ بدون اختیار افزایش سرمایه |
| ثبت شواهد و دانش | تصمیم‌ها، گزارش‌ها، خطاها، نسخه‌ها و handoff | تاریخچه append-only؛ بدون بازنویسی پنهانی |

تا زمانی که بار کاری واقعی، معیار کیفیت و مرز دسترسی توجیه نشده، ابزار چندعاملی یا runtime جدید اضافه نمی‌شود. مسئولیت‌های بالا با فرایندها و ابزارهای فعلی پوشش داده می‌شوند.

## 4. معماری منطقی سامانه

وجود یک لایه در نقشه معماری به معنی تکمیل یا پیاده‌سازی آن نیست.

| لایه | مسئولیت | وضعیت هدف |
|---|---|---|
| L0 — Governance | اختیار تصمیم، منابع مرجع، ریسک، تغییرات و انتشار | پایه مستند و فعال |
| L1 — Strategy Specification | CISD، مدل‌ها، بازارساختار، نیازمندی‌ها و تصمیم‌های نسخه‌بندی‌شده | پایه مستند؛ بعضی جزئیات هنوز باز |
| L2 — Source Evidence | دریافت داده خام، مشاهده منبع، capability، calendar، specification و admission | RP-01 در حال تکمیل |
| L3 — Canonical Contracts | schema، envelope، typed identity، hash، lineage و lifecycle | بخش‌های عمده RP-07 پیاده‌سازی و اعتبارسنجی شده‌اند |
| L4 — Deterministic Market Core | Swing، break، direction، protection، BOS/MSS، consumption و replay | اعتبارسنج‌های تخصصی هنوز در حال تکمیل |
| L5 — Validation & Audit | schema، identity، cross-record، context، specialist و adversarial tests | Phase 4 و بعضی Gateهای Phase 5 موفق؛ RP-01 در حال توسعه |
| L6 — Research & Statistics | آزمایش مدل‌ها، هزینه واقعی، ablation، OOS و robustness | پس از تثبیت هسته معنایی |
| L7 — Platform Integration | adapter داده MT5، دریافت کندل، EA و ثبت اجرا | برنامه‌ریزی‌شده؛ هنوز شروع نشده |
| L8 — Controlled Operations | Shadow، Paper، risk interlocks، incident handling و release | برنامه‌ریزی‌شده؛ غیرفعال |

### جریان داده و تصمیم

~~~text
Approved Sources & Policies
          |
          v
Raw Source Bytes -> SourceObservation -> Integrity / Typed Links
          |
          v
Source Admission -> Calendar / Instrument Specification / Revision
          |
          v
Canonical Candle Revisions -> RP-01 Swing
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
Deterministic Reference Model
          |
          v
Historical / Statistical Evaluation
          |
          v
MT5 Adapter & EA -> Shadow -> Paper
          |
          v
Independent Release Review + Explicit Owner Authorization
~~~

هیچ مرحله پایین‌دستی نمی‌تواند خطا یا وضعیت BLOCKED در پیش‌نیاز را به PASS تبدیل کند. مسیر LIVE جدا و به‌صورت پیش‌فرض بسته باقی می‌ماند.

## 5. سلسله‌مراتب منابع و وضعیت حقیقت

ترتیب مرجعیت پروژه:

1. تصمیم‌های صریح DECIDED در اسناد RP و قراردادهای normative.
2. قراردادهای فنی و schemaهای نسخه‌بندی‌شده که آن تصمیم‌ها را پیاده‌سازی می‌کنند.
3. ماتریس Invariant و Requirements Traceability.
4. کد مرجع و اعتبارسنج‌ها؛ کد نمی‌تواند به‌تنهایی یک قانون مفقود را ایجاد کند.
5. تست‌ها و گزارش‌های اجرایی؛ هر گزارش فقط دامنه و Commit آزموده‌شده را ثابت می‌کند.
6. گفتگوها، پیشنهادها، نمونه‌ها و منابع عمومی؛ برای بازیابی زمینه و تولید فرضیه، نه جایگزینی تصمیم مصوب.

وضعیت‌های DECIDED، SPECIFIED، IMPLEMENTED، VALIDATED، EMPIRICALLY_SUPPORTED، RELEASE_ELIGIBLE و OWNER_AUTHORIZED مستقل‌اند. هیچ‌کدام از دیگری به‌صورت خودکار نتیجه نمی‌شود.

## 6. نقشه‌راه اجرایی

### مرحله A — تثبیت حاکمیت و قراردادهای پایه

**وضعیت:** پایه مستند و در حال نگهداری.

خروجی: مرجع تصمیم، مسیر توسعه، قواعد تغییر، RP-01 تا RP-06، schemaهای اصلی و Traceability.

معیار خروج: هر تغییر به منبع/تصمیم، invariant، schema، تست و وضعیت شواهد متصل باشد. Gapهای باز با شناسه مشخص باقی بمانند؛ پنهان یا حدس زده نشوند.

### مرحله B — تکمیل RP-01 Source Evidence & Swing

**وضعیت:** در حال اجرا؛ Phase 5B6.

- Increment 1: Source Admission preflight و هندسه Swing هفت‌کندلی؛ ۲۷/۲۷ تست در Windows در aggregate نهایی RP-01 موفق بوده است.
- Increment 2: SHA-256 از بایت‌های واقعی payload، استفاده از JCS/hash recipes موجود، typed reference resolution و کنترل scope؛ Evidence Integrity پس از review fix با ۱۶/۱۶ تست در aggregate نهایی اعتبارسنجی شده است.
- Increment 3: SourceCorrection endpoint specialist برای Original/Corrected Revision، identity، hash، lineage، logical key و availability/cutoff؛ ۲۰/۲۰ تست در Windows.
- Aggregate جاری RP-01: **۶۳/۶۳** روی Commit `a9ddd3835c72bdeb883ba65b453e9a3f6af5456b`؛ شامل ۲۷ Swing + ۱۶ Evidence Integrity + ۲۰ SourceCorrection. Final marker: `RP01_SOURCE_CORRECTION_SPECIALIST_LOCAL_VALIDATION_PASSED`.
- کارهای باقیمانده در Stage B: SOURCE_ADMISSION policy-body grammar/interpreter، کامل‌بودن Validation Context، provenance/authority، provider finality/receipt و calendar/coverage semantics. گرامر فرضی ممنوع است.

**Gate خروج:** تمام تست‌های مثبت/منفی، hash و reference controls، cutoff/availability و پذیرش منبع در دامنه مشخص باید اجرا و گزارش شوند. موارد بدون سند BLOCKED می‌مانند.

### مرحله C — اعتبارسنجی تخصصی RP-02 تا RP-06

به ترتیب وابستگی:

1. RP-02: Break Reference و strict close-based break.
2. RP-03: Directional Authority و transition ordering.
3. RP-04: Protected Structure و initialization/reversal completeness.
4. RP-05: Continuation، BOS، MSS و consumption.
5. RP-06: lifecycle، freshness، correction، dependency invalidation و replay.

**Gate خروج:** هر invariant باید به منبع normative، predicate اجرایی، آزمون مثبت، آزمون منفی، evidence input و نتیجه گزارش‌شده وصل باشد. Ambiguity و evidence gap نباید به PASS تبدیل شوند.

### مرحله D — Deterministic CISD Reference Model

خروجی: اجرای end-to-end و replay قطعی از داده پذیرفته‌شده تا رویدادها، state snapshots و نتیجه مدل.

معیار خروج: تکرارپذیری، عدم lookahead، استقلال از ترتیب ورود داده، مدیریت correction/replay، پوشش invariantها و آزمون‌های adversarial.

### مرحله E — پژوهش تاریخی و ارزیابی آماری

خروجی: پروتکل داده تاریخی، هزینه معامله، baseline، ablation، train/validation/test separation، walk-forward، sealed OOS و تحلیل robustness.

معیار خروج: ارزیابی مستقل روی داده دارای provenance و point-in-time integrity، با spread، commission، swap، slippage و محدودیت اجرای واقع‌بینانه. قبولی فنی به معنی سودآوری نیست.

### مرحله F — MT5 Data Adapter و Expert Advisor

فقط پس از تثبیت قراردادها و مدل مرجع.

خروجی: adapter نسخه‌بندی‌شده و قابل آزمون، جداسازی detection/context/signal/risk/execution/persistence/UI، و حالت‌های RESEARCH و SIGNAL_ONLY پیش از هر قابلیت معاملاتی.

معیار خروج: compile واقعی MetaEditor، آزمون adapter، تطبیق داده با منبع، تست‌های مالی و order lifecycle؛ هرکدام گزارش مستقل.

### مرحله G — Shadow و Paper

- Shadow: مشاهده و ثبت سیگنال بدون ارسال سفارش.
- Paper: ارسال سفارش به محیط آزمایشی با accounting و هزینه‌های واقع‌گرایانه.
- بررسی reconciliation، latency، failure handling، exposure، drawdown و kill switch.

### مرحله H — بررسی انتشار محدود

تنها پس از عبور از Gateهای فنی، آماری، امنیتی و عملیاتی و دریافت مجوز صریح مالک پروژه. این مرحله جزو کار فعلی نیست.

### شاخص پیشرفت نقشه‌راه

وزن مراحل A تا H، Gateهای قابل‌اندازه‌گیری، وضعیت هر Gate و شواهد Commitمحور در فایل canonical زیر نگهداری می‌شوند:

- `docs/00_CONTROL_CENTER/PROJECT_PROGRESS_MODEL.json`
- Renderer: `tools/project-progress/render_progress.py`

README فقط بلوک تولیدشده از این مدل را نمایش می‌دهد. فقط Gateهای VALIDATED با evidence دارای Commit دقیق امتیاز می‌گیرند؛ وضعیت‌های IN_PROGRESS، BLOCKED و NOT_STARTED امتیاز ندارند. این شاخص میزان آمادگی استراتژی، سودآوری یا مجوز انتشار/معامله را نشان نمی‌دهد.

## 7. موانع و عوامل اتلاف وقت که باید حذف شوند

| عامل | چرا اتلاف/ریسک ایجاد می‌کند | تصمیم کنترلی |
|---|---|---|
| بازگرداندن Hermes یا طراحی مجدد Agent Runtime | موضوعی خارج از پروژه فعال و فاقد ارزش برای Gate فعلی | حذف کامل از مسیر توسعه |
| چند مرکز کنترل موازی | وضعیت متناقض و نیاز به همگام‌سازی دستی | GitHub تنها منبع حقیقت |
| تکرار خلاصه‌سازی و ممیزی کامل بدون محرک جدید | مصرف زمان بدون تغییر تصمیم یا کاهش ریسک | گزارش آخرین handoff و audit موجود ابتدا بررسی شود |
| توسعه هم‌زمان RP، EA، مدل محلی و ابزارهای جانبی | افزایش context switching و شکست وابستگی‌ها | یک work package فعال در هر لحظه |
| انتخاب زودهنگام Provider/Broker/Calendar | تحمیل فرض فنی قبل از evidence و requirements | معیار پذیرش منبع ابتدا؛ انتخاب بعداً |
| ساخت Policy Interpreter بدون grammar مصوب | اختراع semantics و تولید PASS کاذب | ابتدا formalization، سپس code |
| تست‌نویسی بدون اجرای محلی | اشتباه گرفتن authored با passed | وضعیت فقط پس از گزارش واقعی تغییر کند |
| تفسیر VERIFIED به‌عنوان سودآوری یا آمادگی اجرا | عبور غیرمجاز از Gate | دامنه هر Qualification صریح ثبت شود |
| Commit برای هر ویرایش کوچک | تاریخچه پرنویز و افزایش زمان بازبینی | Commit تجمیعی در checkpoint محلی |
| ارتقای README به سند جزئیات فنی | تکرار محتوا و drift | README فقط نمای مدیریتی و لینک؛ جزئیات در سند مرجع |

## 8. اهرم‌های افزایش سرعت و کیفیت

1. یک هدف فعال با معیار خروج مشخص برای هر بسته توسعه.
2. تصمیم‌های فنی توسط مسئول فنی گرفته و مستند شوند؛ پرسش‌های تخصصی غیرضروری به مالک پروژه منتقل نشوند.
3. هر بار فقط فایل‌ها و invariants وابسته به بسته جاری تغییر کنند.
4. از schema، hash helper، resolver، test harness و PowerShell runner موجود استفاده مجدد شود؛ ابزار موازی ساخته نشود مگر دلیل فنی روشن.
5. تغییرات مرتبط تا رسیدن به checkpoint در یک بسته جمع شوند؛ Commit اتمی و قابل بازبینی ایجاد شود.
6. هر checkpoint یک فرمان ثابت، یک گزارش کامل، یک marker نهایی و یک Commit دقیق داشته باشد.
7. خطاها با severity، علت، invariant، file path و reproduction ثبت شوند؛ اصلاحات به‌جای افزودن patchهای پراکنده در همان بسته تجمیع شوند.
8. آزمون‌های قبلاً موفق فقط در صورت تغییر dependency، regression risk یا درخواست audit مجدداً اجرا شوند.
9. پس از هر Gate، handoff کوتاه شامل HEAD، report ID، تست‌ها، open gaps و یک اقدام بعدی باشد.
10. تحقیق وب فقط وقتی انجام شود که منبع/استاندارد/رفتار بیرونی بتواند یک تصمیم جاری را تغییر دهد؛ جست‌وجوی کلی بدون تصمیم مصرف‌کننده متوقف شود.

## 9. پروتکل توسعه، Commit و اعتبارسنجی محلی

1. ابتدا HEAD شاخه توسعه و اسناد/گزارش معتبر بررسی می‌شود.
2. یک بسته تغییر با scope، rationale، فایل‌ها، invariants و معیار پذیرش تعریف می‌شود.
3. تغییرات مرتبط روی assistant/direct-development جمع‌آوری می‌شوند؛ از micro-commit اجتناب می‌شود.
4. قبل از ثبت، diff کامل، وابستگی‌ها، تست‌ها، statusها و خروجی‌های مورد انتظار بازبینی می‌شوند.
5. یک Commit تجمیعی با parent برابر HEAD مشاهده‌شده ساخته می‌شود. به‌روزرسانی شاخه با expected SHA انجام می‌شود؛ force-push و بازنویسی تاریخچه ممنوع است.
6. اسکریپت Sync روی Windows فقط fast-forward می‌کند و باید branch، HEAD و clean working tree را تأیید کند.
7. فرمان اعتبارسنجی همان بسته اجرا می‌شود؛ گزارش کامل ذخیره و در Clipboard کپی می‌شود.
8. گزارش باید Commit آزموده‌شده، محیط، interpreter، command، exit code، تعداد تست، marker، scope و limitation را نشان دهد.
9. فقط پس از بررسی گزارش، بسته VALIDATED تلقی می‌شود. اگر خطا وجود داشت، ابتدا علت‌یابی و سپس بسته اصلاحی بعدی ساخته می‌شود.
10. main تا مجوز صریح مالک پروژه دست‌نخورده می‌ماند.

## 10. وضعیت مستند در زمان بازبینی این نقشه‌راه

- Repository: tahanazliyan/QUANTFORGE-CISD
- Active branch: assistant/direct-development
- Remote HEAD verified at this roadmap snapshot: 7c1ae88869571527dcb86e5cb1d34d43c442435c
- Latest owner-reported RP-01 Windows validation: 63/63 on a9ddd3835c72bdeb883ba65b453e9a3f6af5456b; Safe Sync SYNCED; working tree CLEAN.
- RP-07 Phase 5B4: 77/77 cross-record tests and required deterministic smoke gates passed on 7f3e1f117c1ed88cd5107e74cff768551508c1c9.
- Phase 5B3 prerequisite in the Phase 5B4 runner: 15/15 positive schema cases, 37/37 negative probes, 22/22 JCS/SHA tests.
- Phase 5A traceability audit: 52 invariants, 12 evidence gaps, 42 gap-to-invariant links, 0 findings; gaps remain OPEN.
- Phase 5B5 C1/C2 E2E: 11/11 tests passed for deterministic fixtures only; no specialist RP-01..RP-06 conformance is implied.
- Engineering Roadmap Completion Index model 0.1.0 is defined in PROJECT_PROGRESS_MODEL.json; only commit-specific VALIDATED gates earn credit.
- No market-data provider or broker selected.
- No provider-specific finality grammar or approved source capability profile.
- SOURCE_ADMISSION policy-body grammar remains undefined and must not be invented.
- No MT5 acquisition adapter, EA, Strategy Tester, AutoTrading or live-trading authorization.

این وضعیت یک snapshot نسخه‌بندی‌شده است؛ در شروع هر بسته بعدی، HEAD و آخرین گزارش محلی دوباره بررسی می‌شوند.

## 11. اسناد حاکم

- Technical decision authority: TECHNICAL_DECISION_AUTHORITY_AND_EVIDENCE_GOVERNANCE.md
- Development workflow: DEVELOPMENT_AND_VALIDATION_GOVERNANCE.md
- This architecture and roadmap: QUANTFORGE_CISD_ENGINEERING_ARCHITECTURE_AND_ROADMAP_FA.md
- Normative strategy and structure: RP-01…RP-06 decisions and contracts under docs/04_SCHEMAS
- Specialist validation architecture: RP07_PHASE_5_SPECIALIST_SEMANTIC_VALIDATION_ARCHITECTURE.md
- Invariant traceability: RP07_PHASE_5A_INVARIANT_TRACEABILITY_MATRIX.md
- Engineering Agent workforce/runtime (separate from product runtime): `QUANTFORGE_LOCAL_AGENT_RUNTIME_AND_ZERO_COST_POLICY_FA.md`
- Current RP-01 implementation status: RP07_PHASE_5B6_RP01_SOURCE_SWING_IMPLEMENTATION.md and RP07_PHASE_5B6_INCREMENT_2_EVIDENCE_INTEGRITY.md


## 12. بسته اجرایی فعال — Authority, Provenance و Calendar Closure

**وضعیت:** PLANNED / CONTROL-DOCUMENT BASELINE ESTABLISHED. پیشنهادهای قراردادی این بسته هنوز PROPOSED هستند؛ این بخش به‌تنهایی هیچ Schema، target family یا Resolverی را تصویب نمی‌کند.

چک‌لیست canonical و وضعیت گام‌به‌گام این بسته:
`docs/00_CONTROL_CENTER/AUTHORITY_CALENDAR_WORK_PACKAGE_CHECKLIST_FA.md`

دامنه:
1. تدوین قرارداد مستقل Authority Evidence & Provenance برای تمامیت/اصالت مدرک، اختیار صادرکننده، نقش و Scope، Delegation، Revocation و Point-in-Time.
2. تدوین قرارداد مستقل Calendar Closure Evidence و تعریف روابط سه مسیر فعلی closure reference.
3. formalization زمان محلی، timezone binding، نسخه tzdb، DST fold/gap، بازه نیمه‌باز و تبدیل قطعی UTC.
4. ساخت Golden Vectors، آزمون‌های adversarial و ماتریس سازگاری با قراردادهای موجود.
5. فقط پس از Freeze قراردادها، تعیین تغییرات ضروری Schema/Resolver و آماده‌سازی بسته پیاده‌سازی.
6. یک Commit تجمیعی روی شاخه توسعه و سپس Windows local validation روی همان SHA.

مرزبندی اسناد:
- Checklist تنها مرجع وضعیت گام‌های این بسته است.
- Roadmap دامنه و وابستگی‌های معماری را نگه می‌دارد.
- Handoff فقط وضعیت جاری و اقدام بعدی را خلاصه می‌کند.
- Knowledge Index مسیر و مالکیت اسناد را ثبت می‌کند.
- Governance و AI entrypoint بدون نیاز به تغییر باقی می‌مانند.
- هیچ Gate در PROJECT_PROGRESS_MODEL صرفاً با تکمیل مستندات ارتقا نمی‌یابد.
- GAP-01 تا GAP-12 باز می‌مانند مگر با شواهد و معیار پذیرش مستقل بسته شوند.


## 11. Authority Evidence / Typed Identity work package — current design checkpoint

The Authority/Provenance design sequence has completed Steps 1.1–1.7 as source/schema inventory and PROPOSED / NON-NORMATIVE design work:
- consumer-specific Provenance semantics;
- integrity vs authenticity vs proof-of-existence;
- issuer identity, trust, role and scope;
- delegation and key lifecycle;
- point-in-time and knowledge-cutoff semantics;
- timezone upstream/distribution/runtime publisher provenance;
- typed target and immutable identity dimensions.

Step 1.7 confirms that existing reference types are family-specific. Bare Identifier, RecordReference, ContractReference, RegistryArtifactReference and SourceEvidenceReference do not share one universal identity projection. The opaque authority and Calendar closure references remain unresolved. No generic resolver or new schema family is authorized at this stage.

Next: Step 1.8 Consumer Integration, then Step 1.9 Failure Model and Step 1.10 Proposal Review. Stage 1 completion does not freeze the contract. Calendar Closure/local-time design, golden vectors, adversarial review, contract freeze, implementation and local validation remain downstream gates. No progress-model validation percentage or engineering Gate is advanced by this documentation/design work.


## 12. Authority Evidence / Consumer Integration — Step 1.8 checkpoint

Steps 1.1–1.8 are complete as PROPOSED / NON-NORMATIVE design work. Step 1.8 defines the consumer-specific claim boundaries and compatibility constraints:

- Registry artifact publisher authority is bound to the exact immutable registry artifact. Policy approval is a distinct claim; Calendar market-schedule authority and timezone-data publisher authority are separate subjects.
- Source Capability Profile approval must bind the exact immutable profile, including its feed, adapter, applicability scope and capability declarations. The source finality vocabulary does not authenticate the profile approver.
- Dataset Manifest producer authority concerns issuance of the manifest itself. It does not automatically authenticate each upstream source, feed, observation, registry artifact, revision index, coverage ledger or synchronization assessment referenced by the manifest.
- Calendar closure evidence paths and timezone provenance remain distinct and must be independently scoped and linked.
- Existing opaque identifiers and historical records must not be silently reinterpreted. Legacy records remain readable but cannot be promoted to authority-verified solely from a non-empty identifier or structurally valid Provenance object.
- No legacy data is rewritten in place. No universal reject-all migration rule is adopted; each consumer's eligibility policy must explicitly determine whether unverified legacy evidence is usable, quarantined or blocked.
- Registry, Dataset Manifest and Source Capability Profile each have distinct versioned hash recipes. Changes to their hashed provenance projections require explicit recipe/schema versioning and known-answer tests; old records must continue to be interpreted under their original recipes.
- No Schema, Resolver, hash recipe, cryptographic profile or migration code is changed or approved by this step.

### 12.1 Consumer-to-claim integration matrix

| Consumer / path | Claim subject | Required authority distinction | Integration constraint |
|---|---|---|---|
| `RegistryArtifactBase.provenance` | Exact registry artifact family + ID + version + content hash | `PUBLISH` versus any separate `APPROVE` claim | A generic source pointer is not an issuer credential; Policy approval must not be inferred from publisher identity |
| `SourceCapabilityProfile.approval_provenance` | Exact profile ID + version + content hash under its profile recipe | `APPROVE` profile for exact feed/adapter/scope and validity | Profile finality capability labels do not prove who approved the profile |
| `DatasetManifest.provenance` | Exact manifest ID + version + content hash | Manifest producer authority versus upstream source publisher authority | One manifest-level evidence pointer cannot be assumed to cover every nested source and dependency |
| `CalendarClosure.provenance_ref` | Exact scheduled closure claim within exact Calendar artifact | Calendar schedule publisher/issuer authority | Keep per-closure association; do not merge with exceptional-closure interval evidence |
| `exceptional_closure_evidence_refs[]` | Calendar-level exceptional evidence collection | Issuer authority for the declared exceptional event(s) | List membership alone does not prove exact ledger interval coverage |
| `NonTradingInterval.closure_evidence_ref` | Exact non-trading interval and disposition | Authority for that exceptional closure over the exact UTC interval and applicable calendar/feed/timezone | Required only for `EVIDENCED_EXCEPTIONAL_CLOSURE`; prohibited for `SCHEDULED_CLOSURE` |
| `CalendarTimezone` / tzdb provenance | Exact upstream release, distribution/runtime artifact and runtime binding | Timezone-data publisher versus Calendar publisher | tzdb publisher does not authorize market hours; runtime binding is not proven by release label alone |

### 12.2 Three Provenance consumers — detailed boundary

**A. RegistryArtifactBase.provenance**

The registry artifact already has family-specific identity dimensions (`artifact_type`, `artifact_id`, `artifact_version`, schema version and registry content hash). An Authority claim should bind to that exact subject, not merely to `authority_name` or `source_reference`. A `PUBLISH` claim and a `APPROVE` claim are separate. This distinction is especially material for Policy artifacts, whose contract requires authority/approval provenance. For Calendar artifacts, publisher authority over the calendar body does not prove the authority of the upstream tzdb distribution nor automatically bind each exceptional closure to an exact ledger interval.

**B. SourceCapabilityProfile.approval_provenance**

The subject is the exact immutable Source Capability Profile, including profile ID/version/content hash, source feed, adapter identity/version, applicability scope and declared capabilities. The required outer `approval_provenance` object does not by itself prove an authenticated approver because its `authority_evidence_ref` remains optional and opaque. `APPROVED_ADAPTER_RULE` is a source-finality classification; it is not evidence that a named person or organization approved the profile. Approval validity and point-in-time availability must be checked against the profile subject and scope.

**C. DatasetManifest.provenance**

The manifest producer/publisher claim concerns the exact manifest snapshot and its immutable identity. It is not a blanket attestation of every upstream feed or source observation. The manifest separately references Calendar and Instrument Specification artifacts, policies, Source Revision Index, Coverage Ledger, synchronization evidence and correction records. Each dependency retains its own identity, integrity, authority and eligibility checks. A manifest producer may assert a selection/coverage statement, but that assertion is not a substitute for the underlying evidence or source publisher authority.

### 12.3 Calendar and timezone integration boundaries

- Scheduled closure: `CalendarClosure.provenance_ref` remains attached to that closure record within a particular Calendar artifact.
- Exceptional closure collection: `CalendarArtifactBody.exceptional_closure_evidence_refs[]` remains a Calendar-level set/list; it does not automatically identify an exact ledger interval.
- Interval evidence: `CoverageLedger.non_trading_intervals[].closure_evidence_ref` binds the exact exceptional interval and must be checked against its disposition, interval boundaries, calendar/feed scope and relevant cutoff.
- The relation between the three paths is still an open contract decision. No automatic equivalence, set membership inference or interval derivation is assumed.
- Timezone-data publisher, distribution package publisher, runtime resolver/data binding and market Calendar publisher are four distinct provenance subjects. The runtime must be tied to the exact pinned data source; the Calendar publisher's authority does not establish tzdb authenticity.

### 12.4 Migration and backward-compatibility proposal

1. Preserve all existing records and their original schema/hash recipe interpretation; never rewrite historical content in place.
2. Do not infer target family, version, issuer, approval role or immutable subject from legacy `Identifier`, `authority_name` or `source_reference`.
3. Classify legacy evidence with no resolvable exact authority proof as `UNVERIFIED / LEGACY_UNRESOLVED` at the semantic assessment layer (proposed labels only, not schema enums). Structural validity remains distinct from authority verification.
4. Do not impose one global migration disposition. Each consumer must explicitly decide whether unverified legacy records are accepted for a bounded use, quarantined, or blocked; absence of proof must never be silently upgraded to proof.
5. Introduce future typed references/evidence additively under explicit schema/contract versioning. A dual-read/dual-write bridge is only a candidate; it must be separately reviewed for deterministic conflict handling and must not permit fallback from an invalid typed reference to a legacy alias.
6. Before changing any hashed projection, version the relevant recipe independently: registry artifact, Dataset Manifest and Source Capability Profile have distinct recipes. Do not recalculate old hashes using a new recipe, and do not assume a new Provenance field is outside the old projection.
7. Preserve exact family-specific resolution behavior and dependency lineage. No generic resolver or implicit latest-version lookup is authorized.

### 12.5 Compatibility and acceptance constraints

- Existing valid artifacts remain verifiable under their original schema and hash recipe.
- New typed authority references resolve to exactly one allowed target family and immutable subject.
- A mismatch in family, subject, version, content hash, role, scope or point-in-time eligibility cannot be masked by a legacy identifier.
- Manifest-level authority must not be substituted for upstream source authority; profile approval must not be substituted for provider finality.
- Calendar-level exceptional evidence cannot substitute for exact interval binding.
- tzdb release/package identity cannot substitute for runtime data binding.
- Migration does not mutate historical records and has deterministic handling for duplicate/conflicting legacy identifiers.
- These are proposed acceptance constraints; expected failure states and reason codes are deferred to Step 1.9 and golden vectors to Stage 3.

## 13. Current disposition after Step 1.8

- Steps 1.1–1.8: COMPLETE as design/inventory work, PROPOSED / NON-NORMATIVE.
- Step 1.9 Failure Model: NEXT.
- Step 1.10 Proposal Review: OPEN.
- No Schema, Resolver, migration code, hash recipe, canonicalization or cryptographic implementation was changed or approved.
- No tests were executed; GAP-01 through GAP-12 remain OPEN.


## 12. Authority / Consumer Integration — current design checkpoint

Stage 1 Steps 1.1–1.8 are complete as PROPOSED / NON-NORMATIVE design work. Step 1.8 maps:
- Registry artifact publisher claims separately from Policy approval, Calendar publisher and timezone-data publisher claims;
- Source Capability Profile approval to the exact immutable profile subject, independently of source-finality classification;
- Dataset Manifest producer authority separately from all nested source and dependency evidence;
- scheduled closure provenance, Calendar-level exceptional evidence and exact Coverage Ledger interval evidence as distinct relationships;
- timezone upstream release, distribution publisher, runtime data binding and market Calendar publisher as separate provenance subjects.

Migration rules preserve old records and their original hash recipes. Opaque identifiers are not upgraded by inference. Unverified legacy evidence stays explicitly unverified until exact target, subject, role, scope and time proof are available. No global accept/reject policy is inferred.

Future changes to Registry, Manifest and Source Capability Profile hashed projections require their own versioned recipe and known-answer tests. No existing recipe may be silently reused or changed.

Next: Stage 1 / Step 1.9 — Failure Model. No implementation, test, progress percentage or VALIDATED Gate is advanced by this design checkpoint.


## 14. Step 1.9 — Failure Model checkpoint

Stage 1 Step 1.9 is complete as PROPOSED / NON-NORMATIVE design work. The model separates verification axes (integrity, signature, identity, authorization, temporal eligibility, resolution and lineage), defines candidate failure-code families, and limits failure propagation to explicit required dependency edges and the affected consumer scope. Consumer-specific failure consequences are documented for Registry artifacts, Source Capability Profiles, Dataset Manifests, Calendar closure evidence and timezone runtime binding.

Candidate reason codes and dispositions are not frozen enums. Step 1.10 must review precedence, required/optional evidence, code stability, audit payload, threat model and acceptance criteria. No Schema, Resolver, hash recipe, canonicalization, cryptographic suite, migration code or tests changed. Next: Step 1.10 Proposal Review.


## 15. Stage 1 Proposal Review disposition

Stage 1 Steps 1.1–1.10 have completed design/inventory/review activities. This is not a normative contract freeze. The review found the current schema still exposes an optional opaque `Provenance.authority_evidence_ref`, while the `SourceCapabilityProfile.approval_provenance` container is required but its inner proof pointer is optional. Existing Registry Artifact and Dataset Manifest JCS/SHA-256 recipes remain family-specific and must not be reused for new Authority families by assumption.

Twelve implementation-blocking decisions AUTH-OPEN-01..AUTH-OPEN-12 and additional adversarial threat cases are registered in the Authority Proposal. Stage 1 is therefore REVIEWED / EXIT BLOCKED. Next: Stage 2 / Step 2.1 Calendar closure path semantics, design-only. Contract Freeze, Schema changes, Resolver changes and implementation remain unauthorized until their own gates pass.


## 16. Long-term company vision and continuous professionalization

The canonical long-term organizational vision and its staged realization are recorded in:
`docs/00_CONTROL_CENTER/AI_TRADING_COMPANY_RESEARCH_AND_ARCHITECTURE.md`, §15.

The governing principle is: **at every step, improve the quality with which the next step will be performed.** Apply it to strategy research, engineering, data governance, risk, team collaboration and company management. This is an aspirational target, not evidence that incorporation, staffing, profitability or live-trading readiness has already been achieved.

### 16.1 Stage 2 / Step 2.1 — Existing Calendar closure path semantics

**Status:** COMPLETE AS DESIGN REVIEW ONLY; PROPOSED / NON-NORMATIVE.

- The three current Calendar/Coverage Ledger reference paths have been inventoried separately.
- Their claim granularities, producer/consumer responsibilities, non-equivalence, orphan/missing/conflicting linkage cases, audit requirements and Stage 3 vector families are documented in `docs/04_SCHEMAS/RP07_CALENDAR_CLOSURE_AND_LOCAL_TIME_CONTRACT_PROPOSAL.md`.
- The schema and existing Phase 5A-2a/2b/2c contracts were inspected; no schema, resolver, hash recipe or executable code was changed.
- Local-time grammar, timezone/DST endpoint policy, interval boundary and deterministic UTC derivation remain downstream Stage 2 work.
- Stage 1 remains REVIEWED / EXIT BLOCKED; AUTH-OPEN-01..12 remain open and must be resolved before the later contract-freeze gate.

Next: Stage 2 / Step 2.2 — Evidence identity and exact interval binding.


## 17. Stage 2 / Step 2.2 — Evidence identity and exact interval binding

**Status:** COMPLETE AS DESIGN REVIEW ONLY; PROPOSED / NON-NORMATIVE.

- The current schema structures were re-inspected for immutable Registry/Calendar references, Calendar closure entries, CoverageScopeIdentity, CoverageLedger and NonTradingInterval.
- The design separates immutable evidence-object identity, exact closure-claim subject identity and consumer-side Ledger interval binding.
- The evidence subject binds to exact Calendar identity/version/hash and closure/event identity, interval, timezone and applicability scope; exact local-to-UTC proof remains dependent on later Stage 2 local-time work.
- A critical acyclic-hash rule was added: the evidence object's signed/hashed subject must not include the hash of a Ledger that itself references the evidence. Ledger identity/hash/interval belong in consumer-side immutable assessment/audit context.
- Exact interval equality is the candidate safe default; broader partitioning remains unresolved for Step 2.5.
- Stage 3 vector families now include identity ambiguity/mutation, subject mismatch, interval/timezone/scope mismatch, cutoff, duplicate evidence, circular-hash and deterministic replay cases.
- No Schema, Resolver, hash recipe, cryptographic implementation, migration or executable code changed. No local validation was run.

Stage 1 remains REVIEWED / EXIT BLOCKED with AUTH-OPEN-01..12 OPEN. Stage 2 remains IN_PROGRESS.

Next: Stage 2 / Step 2.3 — Closure evidence lifecycle, correction, cancellation and revocation semantics.


## Workbench integration update — 2026-11-28

QUANTFORGE Workbench is the primary desktop product and the operator-facing integration shell for the CISD engineering roadmap. This document remains the canonical owner of CISD-specific engineering dependencies, specialist phases and technical work packages. It does not own the Workbench product charter or the overall System Architecture.

The CISD deterministic core, schemas, validators and reference model remain independently testable domain components. Workbench orchestrates them; it does not duplicate their semantics. Research/backtest, MT5 integration and trading operations remain gated by the relevant strategy, data, validation, risk and owner-authorization requirements.

Arena delivery now uses Arena Workspace ZIP packages and the canonical Arena Offline Workspace & Artifact Exchange Protocol. The old Arena personal-fork/cross-fork workflow and the three-session M-0003..M-0005 program are historical/superseded for current execution. No new Arena mission starts automatically from this roadmap update.


## 18. Stage 2 / Step 2.3 — Closure evidence lifecycle design checkpoint

**Status:** COMPLETE AS DESIGN REVIEW ONLY; PROPOSED / NON-NORMATIVE.

- Calendar Closure Proposal v0.2.0 §15 records conceptual lifecycle boundaries for immutable evidence objects, closure claims, authority/trust state and consumer assessments.
- Correction/amendment, prospective or retrospective cancellation, issuer withdrawal, authority/evidence revocation and temporary hold are distinct.
- Append-only predecessor lineage, acyclic graph constraints, fork/conflict handling and point-in-time evaluation are proposed; no "latest wins" or timestamp-only precedence is accepted.
- Coverage Ledger consequences preserve prior immutable versions and limit re-evaluation to affected claims, intervals and true dependency descendants.
- RFC 5545, W3C VC Data Model v2.0, W3C Bitstring Status List v1.0 and RFC 3161 were reviewed as non-adopted reference models.
- AUTH-OPEN-08..12 remain open where applicable. Revocation authority/freshness/history, evidence cardinality, reason-code stability and assessment identity are not resolved by this step.
- No schema, resolver, hash recipe, canonicalization, signature suite, migration, executable code or local test was changed or run. No PROJECT_PROGRESS_MODEL or VALIDATED Gate is advanced.

**Next:** Stage 2 / Step 2.4 — Scope applicability. Stage 2 remains IN_PROGRESS; Stage 1 remains REVIEWED / EXIT BLOCKED. Contract Freeze and implementation remain blocked by their own gates.


## 19. Stage 2 / Step 2.4 — Calendar scope applicability design checkpoint

**Status:** COMPLETE AS DESIGN REVIEW ONLY; PROPOSED / NON-NORMATIVE.

- Calendar Proposal v0.3.0 §16 inventories existing RegistryScope, Calendar body and Dataset CoverageScope surfaces.
- Candidate matching separates source feed, venue/market, canonical instrument or effective-dated class membership, timeframe, Calendar timezone context, artifact effective interval and point-in-time knowledge.
- Exact Calendar family/ID/version/hash resolution precedes scope matching. Zero or multiple eligible matches, missing required dimensions, conflicts, effective gaps or overlaps are blocked at the affected scope.
- Current schema does not define `market_id`; opaque `domain` is not reinterpreted as Market. Single/plural feed and venue forms, instrument-ID/class combinations and absent `effective_to` remain unresolved.
- ISO 10383 MIC and ISO 10962 CFI were reviewed as non-adopted references. No MIC/CFI field, venue mapping, source feed, broker or instrument class authority was selected.
- Timezone remains an immutable Calendar interpretation context; Steps 2.5–2.9 own local-time grammar, tzdb/DST and deterministic UTC derivation.
- AUTH-OPEN-01..12 remain open where recorded. No schema, resolver, identity mapping, hash recipe, migration, executable code, local test or PROJECT_PROGRESS_MODEL Gate changed.

**Next:** Stage 2 / Step 2.5 — Local-time grammar. Stage 2 remains IN_PROGRESS; Stage 1 remains REVIEWED / EXIT BLOCKED. Contract Freeze and implementation remain blocked by their own gates.


## 21. Stage 2 / Step 2.5 — Local-time grammar design checkpoint

**Status:** COMPLETE AS DESIGN REVIEW ONLY; PROPOSED / NON-NORMATIVE.

- Calendar Closure Proposal v0.4.0 §17 distinguishes recurring session wall time (`HH:mm`), date-aware local closure endpoints (candidate `YYYY-MM-DDTHH:mm:ss`) and canonical UTC instants.
- Session windows retain existing minute precision. One-off local closure endpoints use a candidate fixed whole-second civil format; no offset, `Z`, fractional seconds or host-local timezone is inferred.
- Local values are bound to the exact immutable parent Calendar and its CalendarTimezone context; a detached local value is not a globally unique instant.
- Source precision must be preserved; no silent padding, rounding or truncation. Source values that cannot be represented faithfully remain unresolved pending a versioned precision decision.
- RFC 5545, RFC 3339 and RFC 9557 were reviewed as non-adopted references. RFC 5545 fold/gap defaults are not adopted; future-local-time semantics are not replaced with fixed-timestamp serialization.
- Timezone/tzdb binding remains Step 2.6; DST fold/gap Step 2.7; interval/overnight/full-day semantics Step 2.8; deterministic UTC derivation Step 2.9.
- No Schema, Resolver, hash recipe, canonicalization, migration, validator, runtime or trading code changed. No local test or PROJECT_PROGRESS_MODEL / VALIDATED Gate advanced.

**Next:** Stage 2 / Step 2.6 — Timezone binding. Stage 2 remains IN_PROGRESS; Stage 1 remains REVIEWED / EXIT BLOCKED. Contract Freeze and implementation remain blocked by their own gates.


## 22. Stage 2 / Step 2.6 — Exact timezone binding design checkpoint

**Status:** COMPLETE AS DESIGN REVIEW ONLY; PROPOSED / NON-NORMATIVE.

- Calendar Closure Proposal v0.5.0 §18 defines the identity chain: exact Calendar, IANA Zone/Link key, upstream tzdb release, SHA-256 of the consumed immutable timezone-data artifact, resolver ID/version and exact TimeRule references.
- The release label and artifact digest are distinct. If data is transformed/compiled, hash the exact runtime artifact and preserve the source-release derivation; do not claim the upstream archive's hash for different bytes.
- The resolver must explicitly load the pinned artifact. System/host timezone data and latest installed tzdata are not fallback sources.
- The current schema does not hash the resolver executable/build; exact runtime identity must be captured in later Resolution Assessment / Run Manifest evidence. No new schema property is approved here.
- IANA 2026f (released 2026-10-27) is the latest release in this research snapshot, not a universal QUANTFORGE selection. Python zoneinfo data-source behavior is an implementation risk reference only.
- AUTH-OPEN-01..12 remain open where applicable. DST fold/gap semantics are Step 2.7.
- No schema, resolver, artifact, host setting, hash recipe, migration, executable code, local test or PROJECT_PROGRESS_MODEL / VALIDATED Gate changed.

**Next:** Stage 2 / Step 2.7 — DST fold/gap semantics. Stage 2 remains IN_PROGRESS; Stage 1 remains REVIEWED / EXIT BLOCKED. Contract Freeze and implementation remain blocked by their own gates.
