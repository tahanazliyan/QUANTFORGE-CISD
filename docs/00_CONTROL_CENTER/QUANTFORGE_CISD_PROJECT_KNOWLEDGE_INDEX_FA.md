# QUANTFORGE-CISD — فهرست دانش مرجع و قواعد جلوگیری از تکرار

- Document ID: QF-CISD-KNOWLEDGE-INDEX-001
- Version: 4.24.0
- Status: ACTIVE
- Updated: 2026-12-16
- Branch: `assistant/direct-development`

## 1. مأموریت

این سند نقشه راه‌یابی به دانش پایدار پروژه است. هدف آن این نیست که محتوای اسناد دیگر را دوباره بنویسد؛ هدف این است که مشخص کند هر نوع اطلاعات کجا ثبت می‌شود، کدام سند مرجع است و هنگام انتقال بین اتاق‌های ChatGPT چگونه از گم‌شدن یا تکرار اطلاعات جلوگیری می‌شود.

**قاعده پایه:** GitHub منبع حقیقت پایدار پروژه است؛ اتاق‌های گفتگو فقط محیط‌های موقت پژوهش و اجرا هستند.

### 1.1. قاعده جاری توسعه و شاخه‌ها — QF-GOV-002

- تنها شاخه توسعه روزمره `assistant/direct-development` است؛ تغییرات عادی مستقیماً روی همین شاخه Commit می‌شوند.
- برای کارهای عادی task/feature/mission/audit branch یا PR به شاخه توسعه ایجاد نمی‌شود.
- بررسی فنی Alice پیش از Commit انجام می‌شود و GitHub Actions پس از Push روی SHA دقیق Check می‌گیرد.
- `main` شاخه انتشار تحت اختیار مالک است؛ PR به آن فقط پس از اجازه صریح Taha برای release candidate ایجاد می‌شود.
- مرجع canonical: Development & Validation Governance §18، Company Operating Model §12 و Decision Register شناسه QF-GOV-002.

## 2. سلسله‌مراتب اعتبار

1. تصمیم‌های صریح و اسناد normative مصوب پروژه.
2. قراردادها، schemaها و requirements نسخه‌بندی‌شده.
3. ماتریس traceability و invariantها.
4. کد و تست‌های متناظر؛ کد به‌تنهایی قانون مفقود را تصویب نمی‌کند.
5. گزارش‌های واقعی اعتبارسنجی که Commit و دامنه آزموده‌شده را مشخص می‌کنند.
6. تاریخچه مکالمات و پیشنهادها؛ منبع بازیابی زمینه، نه مرجع مستقل تصویب.

مکالمه جدید، خلاصه قدیمی یا handoff نمی‌تواند بدون بررسی، وضعیت یک قاعده یا Gate را ارتقا دهد.

## 3. نقشه اسناد canonical

| نوع اطلاعات | محل canonical | قاعده ثبت |
|---|---|---|
| معماری کلان، مرزبندی لایه‌ها و نقشه‌راه | `docs/00_CONTROL_CENTER/QUANTFORGE_CISD_ENGINEERING_ARCHITECTURE_AND_ROADMAP_FA.md` | فقط تصمیم‌های سطح معماری و ترتیب مراحل |
| معماری فنی canonical، component boundaries، runtime، data flow و security | `docs/00_CONTROL_CENTER/QUANTFORGE_SYSTEM_ARCHITECTURE_FA.md` | مرجع معماری فنی مشتق‌شده از Product Master v0.4.0؛ System Architecture v0.4.0 TECHNICAL ARCHITECTURE BASELINE / NOT IMPLEMENTED AS A COMPLETE SYSTEM؛ جزئیات implementation status همچنان در Handoff و شواهد |
| اتصال‌های بیرونی OpenCode، MCP، اینترنت، MT5 و Workbench | `docs/00_CONTROL_CENTER/QUANTFORGE_OPENCODE_EXTERNAL_INTEGRATION_CHECKLIST_FA.md` | تنها مرجع checklist اجرا و Gateها؛ System Architecture §24 مالک توپولوژی فنی و Decision Register مالک شناسه QF-INT-001 است. طراحی به معنی پیاده‌سازی/فعال‌سازی نیست. |
| روش اجرای مهندسی WB1-M04 با OpenCode | `docs/00_CONTROL_CENTER/QF-WB1-M04-EXECUTION-ADDENDUM-001.md` | مرجع Canonical تغییر روش اجرا؛ Mission v0.1.0، ۲۲ AC و ۲۶ مسیر را تغییر نمی‌دهد. |
| تعریف هویت محصول، مأموریت، outcomes، scope، قابلیت‌ها و lifecycle | `docs/00_CONTROL_CENTER/QUANTFORGE_PRODUCT_MASTER_SPECIFICATION_FA.md` | مرجع canonical تعریف محصول؛ وضعیت فعلی v0.4.0، APPROVED BASELINE؛ پنج تصمیم اولیه محصول در QF-PROD-001..005 تأیید شده‌اند |
| دامنه و هفت حوزه عملیاتی Workbench | `docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_PRODUCT_CHARTER_FA.md` | مرجع canonical capability domains و مرزهای محصول Workbench؛ v1.1.4 APPROVED PRODUCT / TECHNICAL DIRECTION؛ WB1-M03 ACCEPTED / INTEGRATED؛ remaining capability features NOT IMPLEMENTED |
| اختیار تصمیم، حاکمیت شواهد و سلسله‌مراتب مرجعیت | `docs/00_CONTROL_CENTER/TECHNICAL_DECISION_AUTHORITY_AND_EVIDENCE_GOVERNANCE.md` | سیاست‌های اختیار و اعتبار |
| توسعه مستقیم، شاخه انتشار، PRهای استثنایی و اعتبارسنجی | `docs/00_CONTROL_CENTER/DEVELOPMENT_AND_VALIDATION_GOVERNANCE.md` | QF-GOV-002 برای توسعه روزمره؛ QF-GOV-001 فقط برای PR استثنایی مجازشده |
| تعریف استراتژی و قواعد بازار | `docs/03_STRATEGY/` | هر قاعده در سند دامنه‌ای خودش؛ از تکرار در handoff پرهیز شود |
| نیازمندی‌ها و الزامات | `docs/04_REQUIREMENTS/` | شناسه پایدار، معیار پذیرش و منبع |
| schemaها و قراردادهای داده | `docs/04_SCHEMAS/` | ساختار و semantics رسمی هر artifact |
| گزارش پیاده‌سازی و اعتبارسنجی | `docs/08_VALIDATION/` | Commit دقیق، فرمان، محیط، خروجی و محدودیت |
| ممیزی typed reference و شکاف semantics | `docs/08_VALIDATION/RP07_TYPED_REFERENCE_INVENTORY_AND_SEMANTIC_GAP_AUDIT.md` | تفکیک قرارداد، resolver عمومی، specialist و targetهای حل‌نشده |
| راهنمای اجرای محلی | `tools/local-validation/README_FA.md` و runner متناظر | دستور اجرایی واقعی و قابل تکرار |
| بازیابی ۱۸ مکالمه تاریخی CISD | `docs/00_CONTROL_CENTER/QUANTFORGE_CISD_HISTORICAL_CONVERSATION_RECOVERY_FA.md` | کار مستقل و در انتظار دریافت Export |
| فهرست جامع فایل‌ها، خانواده‌ها، مالکیت مسیرها و نقشه وابستگی سیستم | `docs/00_CONTROL_CENTER/QUANTFORGE_FILE_CATALOG_AND_SYSTEM_MAP_FA.md` | inventory و نقشه سیستم؛ statusها و فایل‌های آینده را از فایل‌های واقعاً موجود جدا می‌کند و جایگزین اسناد canonical دامنه‌ای نیست |
| نقشه دانش و قواعد deduplication | همین سند | فقط مسیرها، مرجعیت و سیاست نگهداری |
| وضعیت اجرایی اتاق فعلی | `docs/00_CONTROL_CENTER/QUANTFORGE_CISD_CURRENT_SESSION_HANDOFF_FA.md` | snapshot کوتاه و قابل جایگزینی |
| پرامپت انتقال اتاق جدید | `00_QUANTFORGE_NEXT_ROOM_PROMPT_FA.md` | دستور شروع اتاق بعدی، QF-GOV-002 direct-integration و OpenCode محدود؛ وضعیت زنده باید دوباره از GitHub تأیید شود |
| مدل canonical شاخص پیشرفت مهندسی | `docs/00_CONTROL_CENTER/PROJECT_PROGRESS_MODEL.json` و `tools/project-progress/render_progress.py` | تنها منبع وزن مراحل، Gateها، وضعیت و محاسبه؛ README بلوک تولیدشده را نمایش می‌دهد |
| چک‌لیست Authority و Calendar Closure | `docs/00_CONTROL_CENTER/AUTHORITY_CALENDAR_WORK_PACKAGE_CHECKLIST_FA.md` | تنها مرجع تیک‌زدن مراحل این بسته تا Commit تجمیعی و اعتبارسنجی محلی |
| مدل عملیاتی شرکت، Workbench و OpenCode Engineering | `docs/00_CONTROL_CENTER/QUANTFORGE_COMPANY_OPERATING_MODEL_AND_LOCAL_EVIDENCE_PIPELINE_FA.md` | مرجع فعال نقش‌ها، اختیارات، Workbench، اجرای OpenCode و ورودی‌های اختیاری/غیرقابل‌اعتماد Arena |
| نیروی مهندسی کنترل‌شده و فرمان `/qf-deliver` | `docs/00_CONTROL_CENTER/QF-AGENT-010-CONTROLLED-AUTONOMOUS-ENGINEERING-WORKFORCE.md` | مرجع هدف workforce و MVP دستی دو فایلی؛ Global MVP نصب شده و آزمون‌های اولیه PASS هستند، اما Runtime denial و پذیرش عملیاتی کامل باز است؛ QF-AGENT-009 را تغییر نمی‌دهد. |
| فهرست شناسه‌های تصمیم شرکت و عملیات محلی | `docs/00_CONTROL_CENTER/QUANTFORGE_DECISION_REGISTER_FA.md` | ایندکس شناسه‌های پایدار تصمیم؛ متن و rationale در سند canonical مدل عملیاتی |
| چشم‌انداز تاریخی سازمانی QUANTFORGE | `docs/00_CONTROL_CENTER/AI_TRADING_COMPANY_RESEARCH_AND_ARCHITECTURE.md` §15 | پژوهش تاریخی/غیر-normative؛ در تعارض با مدل عملیاتی جدید، سند مصوب جدیدتر مرجع فعال است |
| تاریخچه انتقال اتاق‌ها | `docs/00_CONTROL_CENTER/QUANTFORGE_CISD_SESSION_HANDOFF_LOG_FA.md` | فقط metadata و ارجاع؛ append-only |

اگر برای یک موضوع سند canonical وجود ندارد، پیش از ساخت فایل جدید، پوشه مربوطه و اسناد موجود بررسی می‌شوند. فایل جدید فقط وقتی ایجاد می‌شود که مرز موضوعی و مالکیت اطلاعات روشن باشد.


## 3.1. نقطه ورود اجباری هوش مصنوعی

- `docs/00_CONTROL_CENTER/AI_START_HERE_AND_OPERATING_PROTOCOL_FA.md`: نقطه ورود همه اتاق‌ها و نسخه‌های دستیار؛ شامل BOOT SEQUENCE، معماری درختی، کنترل پایان هر پاسخ و انتقال اتاق.
- `00_QUANTFORGE_NEXT_ROOM_PROMPT_FA.md` در ریشه مخزن: پرامپت عملیاتی انتقال به اتاق جدید؛ مکمل Entry Protocol است و جایگزین Boot Sequence یا اسناد Canonical نیست.
- این سند باید پیش از Knowledge Index و Handoff در هر اتاق جدید خوانده شود.
- هر پاسخ مرتبط با پروژه باید از PER-RESPONSE CHECKPOINT عبور کند؛ جزئیات در سند نقطه ورود.

## 4. وضعیت‌های ثبت اطلاعات

برای ادعاها و یافته‌های استخراج‌شده از گفتگو از وضعیت‌های زیر استفاده می‌شود:

- `CONFIRMED`: با منبع معتبر و اسناد مصوب سازگار و شواهد کافی دارد.
- `PROPOSED`: پیشنهاد یا فرضیه است و هنوز تصویب نشده.
- `SUPERSEDED`: با تصمیم بعدی جایگزین شده؛ برای ردیابی تاریخی حفظ می‌شود.
- `OPEN`: حل‌نشده یا فاقد اطلاعات کافی.
- `CONFLICT`: منابع یا تصمیم‌ها ناسازگارند و باید حل تعارض شوند.

وضعیت‌های چرخه مهندسی مانند `IMPLEMENTED` و `VALIDATED` جدا از وضعیت اعتبار یک ادعای پژوهشی هستند. ثبت یک قانون در متن به معنی پیاده‌سازی یا عبور از تست نیست.

## 5. قواعد جلوگیری از تکرار

1. هر قاعده، تصمیم یا قرارداد فقط یک محل canonical دارد.
2. README، Knowledge Index و Handoff فقط خلاصه مدیریتی و لینک می‌دهند؛ متن کامل قاعده را کپی نمی‌کنند.
3. Handoff وضعیت فعلی و اقدام بعدی را ثبت می‌کند، نه تاریخچه کامل پروژه را.
4. Handoff Log فقط عنوان اتاق، تاریخ، commit، اسناد تغییرکرده و مقصد بعدی را ثبت می‌کند.
5. اگر یک موضوع در چند اتاق ادامه یافت، شناسه موضوع/تصمیم حفظ می‌شود؛ فایل جدید برای همان محتوا ساخته نمی‌شود.
6. اصلاح یک تصمیم، سند canonical را به‌روزرسانی می‌کند و در صورت نیاز سابقه قبلی را با برچسب SUPERSEDED نگه می‌دارد.
7. قبل از ایجاد هر فایل، نام، موضوع و محتوای اسناد موجود بررسی می‌شود.
8. محتوای خام مکالمه در چند سند کپی نمی‌شود؛ فقط گزاره‌های پالایش‌شده با منبع مکالمه و پیام/زمان ثبت می‌شوند.

## 6. پروتکل شروع و پایان هر اتاق

### شروع اتاق جدید

1. ابتدا `AI_START_HERE_AND_OPERATING_PROTOCOL_FA.md` را بخوان و BOOT SEQUENCE را اجرا کن.
2. این Index را بخوان.
3. Current Session Handoff را بخوان.
4. HEAD واقعی شاخه `assistant/direct-development` را از GitHub بررسی کن.
5. وضعیت آخرین گزارش محلی را از handoff و سند validation بخوان؛ planned را executed فرض نکن.
6. فقط یک work package فعال را ادامه بده.

### پایان هر پاسخ مرتبط با پروژه

1. PER-RESPONSE CHECKPOINT در سند نقطه ورود را اجرا کن.
2. در صورت تغییر پایدار، سند canonical و Handoff را پیش از ارسال پاسخ به‌روزرسانی و Commit/HEAD را تأیید کن.
3. اگر تغییری رخ نداده، از Commit بی‌دلیل خودداری و وضعیت `NO_PERSISTENT_CHANGE` را در پایان پاسخ اعلام کن.

### پایان اتاق / انتقال به اتاق بعدی

1. یافته‌های تأییدشده را در سند canonical مربوط ثبت کن.
2. Current Session Handoff را با HEAD جدید، وضعیت واقعی تست‌ها، blockers و next action جایگزین کن.
3. یک ردیف metadata به Session Handoff Log اضافه کن.
4. لینک سه سند continuity و دستور شروع را در پیام پایانی به کاربر بده.
5. هیچ داده محرمانه یا خام غیرضروری را در GitHub ثبت نکن.

انتقال می‌تواند پیش از رسیدن به حد نهایی context انجام شود؛ شماره اتاق‌ها صرفاً نام‌گذاری است و milestone فنی محسوب نمی‌شود.

## 7. مرز امنیت اطلاعات

این مخزن برای دانش مهندسی پروژه است، نه مخزن اسرار یا آرشیو کامل زندگی شخصی.

**هرگز ثبت نشود:** رمز عبور، API key، access token، private key، recovery code، session cookie، شناسه حساب شخصی، داده پرداخت یا اطلاعات شخصی نامرتبط.

آرشیو کامل Export و فایل خام مکالمات محلی و خصوصی باقی می‌مانند. فقط یافته‌های مرتبط با پروژه پس از پالایش و بررسی در GitHub ثبت می‌شوند.

## 8. وضعیت جاری — 2026-11-23

- Active branch: `assistant/direct-development`
- Latest owner-reported and Safe-Sync-verified RP-01 SourceCorrection validation commit: `a9ddd3835c72bdeb883ba65b453e9a3f6af5456b` (63/63).
- Latest verified remote branch HEAD after progress-model increment and owner-run validation: `91ffbcd3e20615b806889f89b56a4fdee8334fd7` (before the current handoff-only documentation commit).
- Current room reported by owner: «ادامه تحقیق استراتژی CISD (2)».
- Expected next room: «ادامه تحقیق استراتژی CISD (3)».
- Historical Export: requested; archive receipt still requires owner-provided evidence.
- RP-01 SourceCorrection endpoint specialist: IMPLEMENTED and Windows-local-validated 63/63 on `a9ddd3835c72bdeb883ba65b453e9a3f6af5456b`. Typed-reference audit now inventories Provenance and three distinct calendar closure paths, confirms no approved AuthorityEvidence target family in the inspected schema, records CalendarClosure local-time grammar gaps, and maps consumer-to-resolver behavior. See RP07_TYPED_REFERENCE_INVENTORY_AND_SEMANTIC_GAP_AUDIT.md §§3.1–3.2, 4.1–4.2 and 5.1.
- Latest owner-reported RP-01 Evidence Integrity Windows validation: 43/43 passed on commit `68dde4aa7bd074a6bb9fa1e9a835bf8c59034004`.
- Latest owner-reported RP-07 Phase 5B4 Windows implementation validation: 77/77 cross-record tests and all required deterministic smoke gates passed on commit `7f3e1f117c1ed88cd5107e74cff768551508c1c9`; final marker `PHASE5B4_IMPLEMENTATION_VALIDATION_PASSED`.
- Source audit confirms that the RP-01 evidence-integrity preflight is intentionally narrower than the existing Phase 5B-4 `cross_record_resolver.py`. The latter already handles many Dataset Manifest, revision-index, coverage, context-request/context, replay, RP-06 and component-resolution links.
- Implemented and locally validated in RP-07 Phase 5B4: exact parent-manifest resolution, corrected-lineage separation, typed SOURCE_CORRECTION resolution in parent/input lineage, observed-receipt/cutoff checks, and exact Manifest-to-Replay correction-event set reconciliation. Windows validation passed 77/77 tests and all required smoke fixtures. This does not validate SourceCorrection's internal revision endpoints/hashes or provenance trust; those remain separate specialist work.
- The initial Phase 5B4 run discovered 63/77 tests because 14 corrected-manifest tests were nested in an unreachable helper scope. The class-boundary correction was committed as `7f3e1f117c1ed88cd5107e74cff768551508c1c9`.
- The subsequent Windows runner synchronized that exact commit and passed the complete 77/77 cross-record suite, positive Context fixture, Model A/B deterministic qualification fixtures, and empty-bundle fail-closed assertions. Final marker: `PHASE5B4_IMPLEMENTATION_VALIDATION_PASSED` (GeneratedAt `2026-11-23T07:22:20.7602359Z`). This validates the implemented Phase 5B4 scope only. GAP-01 through GAP-12 remain OPEN; no provider, feed or broker is selected; no EA/MT5/live-trading authorization.
- Typed-reference audit and implementation status: `RP07_TYPED_REFERENCE_INVENTORY_AND_SEMANTIC_GAP_AUDIT.md`; RP-01 SourceCorrection specialist passed 20/20 and the aggregate RP-01 runner passed 63/63 on the exact synced commit. Provenance authority and calendar closure target grammars remain OPEN.
- Engineering Roadmap Completion Index model 0.1.0: 19.5% at the current evidence snapshot. Only VALIDATED gates with exact commit evidence earn credit; see PROJECT_PROGRESS_MODEL.json. Owner-run Windows validation passed 6/6 renderer tests and `PROJECT_PROGRESS_README_IN_SYNC` on `91ffbcd3e20615b806889f89b56a4fdee8334fd7`.

---

این سند صرفاً فهرست و سیاست نگهداری دانش است و جایگزین هیچ سند normative یا گزارش اعتبارسنجی نمی‌شود.


### Progress-model validation and current audit note — 2026-11-23

- Owner-run Windows renderer validation: 6/6 unit tests passed; README/model consistency check returned `PROJECT_PROGRESS_README_IN_SYNC`; tested HEAD `91ffbcd3e20615b806889f89b56a4fdee8334fd7`; working tree CLEAN.
- This validates the progress-reporting utility only; it does not close any strategy, source-evidence, provider-finality, EA or MT5 Gate.
- The typed-reference audit retains its historical baseline and now includes a current-HEAD delta addendum. GitHub comparison found 16 commits ahead and 0 behind; no normative RP-07 evidence schema or Phase 4B / Phase 5A-2a..2d contract changed in that interval.
- Candidate standards reviewed but not adopted: W3C VC Data Model v2.0, RFC 7515 JWS and RFC 3161 TSP. See the typed-reference audit §8 for limitations and references.
- Next active package: role-aware Authority Evidence/Provenance contract proposal plus separate Calendar Closure relationship/local-time grammar proposal. Resolver implementation remains blocked pending contract freeze.


### Active execution package — Authority & Calendar Closure

- Canonical step tracker: `AUTHORITY_CALENDAR_WORK_PACKAGE_CHECKLIST_FA.md`.
- Active sequence: Authority Evidence/Provenance proposal, then Calendar Closure/local-time proposal, then Golden Vectors, adversarial review, contract freeze, implementation and local validation.
- No AuthorityEvidence target family, cryptographic suite, hash recipe, closure target family, local-time grammar or resolver behavior is approved yet.
- Resolver/schema implementation remains gated on exact identity, integrity, authority, scope and point-in-time semantics.
- Documentation planning is not a validated engineering Gate; do not change the 19.5% progress index without new Gate evidence.


## 8. Current Authority / Typed Identity design status

- Canonical execution status: `docs/00_CONTROL_CENTER/AUTHORITY_CALENDAR_WORK_PACKAGE_CHECKLIST_FA.md`.
- Authority proposal: `docs/04_SCHEMAS/RP07_AUTHORITY_EVIDENCE_AND_PROVENANCE_CONTRACT_PROPOSAL.md`; Steps 1.1–1.7 are design-complete but PROPOSED / NON-NORMATIVE.
- Typed-reference source audit: `docs/08_VALIDATION/RP07_TYPED_REFERENCE_INVENTORY_AND_SEMANTIC_GAP_AUDIT.md`, §9 records the Step 1.7 addendum.
- Current handoff: `docs/00_CONTROL_CENTER/QUANTFORGE_CISD_CURRENT_SESSION_HANDOFF_FA.md`.
- Next design step: Stage 1 / Step 1.8 — Consumer Integration.
- No schema/resolver implementation, identity tuple, hash recipe, canonicalization, cryptographic suite or trust anchor has been frozen.
- Existing family-specific resolver contracts remain distinct; opaque Authority and Calendar closure references remain unresolved.
- Completion of design documentation does not change PROJECT_PROGRESS_MODEL or any VALIDATED Gate.


## 9. Authority / Consumer Integration checkpoint

- Canonical checklist: `docs/00_CONTROL_CENTER/AUTHORITY_CALENDAR_WORK_PACKAGE_CHECKLIST_FA.md`.
- Authority proposal: `docs/04_SCHEMAS/RP07_AUTHORITY_EVIDENCE_AND_PROVENANCE_CONTRACT_PROPOSAL.md`, Steps 1.1–1.8 complete as PROPOSED / NON-NORMATIVE.
- Typed-reference and semantic-gap audit: `docs/08_VALIDATION/RP07_TYPED_REFERENCE_INVENTORY_AND_SEMANTIC_GAP_AUDIT.md`, §§9–10.
- Current handoff: `docs/00_CONTROL_CENTER/QUANTFORGE_CISD_CURRENT_SESSION_HANDOFF_FA.md`.
- Step 1.8 establishes distinct claim subjects for Registry Artifact publication, Source Capability Profile approval, Dataset Manifest production, Calendar closure evidence and timezone runtime/publisher provenance.
- Manifest producer authority is not blanket source authority; profile finality is not profile approval; Calendar exceptional evidence list membership is not exact ledger-interval proof.
- Legacy identifiers and historical hashes must not be guessed, rewritten or silently reinterpreted. Registry, Manifest and Source Capability Profile hash recipes remain independently versioned.
- Next: Stage 1 / Step 1.9 — Failure Model.
- No Schema/Resolver implementation, test, hash recipe or project validation Gate has changed.


## 10. Failure Model checkpoint

- Canonical checklist: `docs/00_CONTROL_CENTER/AUTHORITY_CALENDAR_WORK_PACKAGE_CHECKLIST_FA.md`, Steps 1.1–1.9 complete as PROPOSED / NON-NORMATIVE.
- Authority proposal: `docs/04_SCHEMAS/RP07_AUTHORITY_EVIDENCE_AND_PROVENANCE_CONTRACT_PROPOSAL.md`, §18.
- Typed-reference audit: `docs/08_VALIDATION/RP07_TYPED_REFERENCE_INVENTORY_AND_SEMANTIC_GAP_AUDIT.md`, §11.
- Failure outcomes remain orthogonal; no single Boolean conflates integrity, signature, identity, authority, time, resolution and lineage.
- Fail-closed behavior applies to the affected claim and explicit required dependency scope, not automatically to unrelated consumers.
- Next: Stage 1 / Step 1.10 — Proposal Review. No implementation or validation Gate advanced.


## 11. Stage 1 Proposal Review checkpoint

- Proposal Review: complete as review activity only; not a normative approval.
- Authority Proposal: §19 contains AUTH-OPEN-01..AUTH-OPEN-12 and threat-model findings.
- Current schema limitation: `authority_evidence_ref` remains optional opaque `Identifier`; required approval-provenance container does not guarantee a present proof reference.
- Existing Registry Artifact and Dataset Manifest hash recipes remain separate and frozen only within their own contracts.
- Stage 1 status: REVIEWED / EXIT BLOCKED; implementation readiness and contract freeze are not granted.
- Next: Stage 2 / Step 2.1 Calendar closure path semantics.


## 12. Current company vision and Calendar work-package checkpoint — 2026-11-23

- Canonical long-term company vision: `AI_TRADING_COMPANY_RESEARCH_AND_ARCHITECTURE.md` §15.
- Permanent professionalization principle: at every step, improve the quality with which the next step is performed; apply measurable review and evidence to research, engineering, risk, collaboration and management.
- This vision is aspirational. It does not assert legal incorporation, company launch, active staffing, profitable strategies or live-trading authorization.
- Canonical Calendar closure proposal: `docs/04_SCHEMAS/RP07_CALENDAR_CLOSURE_AND_LOCAL_TIME_CONTRACT_PROPOSAL.md`.
- Stage 1 remains REVIEWED / EXIT BLOCKED with AUTH-OPEN-01..12 OPEN.
- Stage 2 is IN_PROGRESS; Step 2.1 is complete as PROPOSED / NON-NORMATIVE design review only.
- Next: Stage 2 / Step 2.2 — Evidence identity and exact interval binding.
- No schema/resolver implementation or validation Gate advanced by this design work.


## 13. Stage 2 / Step 2.2 checkpoint — Evidence identity and exact interval binding

- Canonical checklist: `AUTHORITY_CALENDAR_WORK_PACKAGE_CHECKLIST_FA.md`, Step 2.2.
- Canonical proposal: `docs/04_SCHEMAS/RP07_CALENDAR_CLOSURE_AND_LOCAL_TIME_CONTRACT_PROPOSAL.md`, §13.
- Source/schema audit: `docs/08_VALIDATION/RP07_TYPED_REFERENCE_INVENTORY_AND_SEMANTIC_GAP_AUDIT.md`, §13.
- Three identity layers are distinct: immutable evidence-object identity, exact Calendar/closure claim subject, and consumer-side Ledger interval binding.
- The evidence subject must not embed the hash of a Ledger that contains its reference; Ledger identity/hash/interval are preserved in immutable assessment/audit context to avoid circular hashes.
- Exact interval equality is the candidate safe default; any broader partition rule remains open for Step 2.5.
- Local-time grammar, DST, boundaries and deterministic UTC derivation remain downstream Stage 2 work.
- No target family, typed identity grammar, hash recipe, schema or resolver behavior is approved.
- Stage 1 remains REVIEWED / EXIT BLOCKED; AUTH-OPEN-01..12 remain OPEN. Stage 2 is IN_PROGRESS.
- Next: Stage 2 / Step 2.3 — Closure evidence lifecycle, correction, cancellation and revocation semantics.


## 14. مدل عملیاتی شرکت و Local Evidence Pipeline — 2026-11-24

- تصمیم‌های مصوب مالک با شناسه‌های `QF-ORG-001..004`, `QF-LOC-001..004`, `QF-EVD-001..002`, `QF-SEC-001` و `QF-HIST-001` در `QUANTFORGE_DECISION_REGISTER_FA.md` فهرست شده‌اند.
- مرجع canonical rationale و معماری: `QUANTFORGE_COMPANY_OPERATING_MODEL_AND_LOCAL_EVIDENCE_PIPELINE_FA.md`.
- نیازمندی‌های محصول مصوب برای prototype در `docs/09_LOCAL_CONTROL_CENTER/PRODUCT_REQUIREMENTS.md` §11 افزوده شده‌اند.
- نقش اجرایی گسترده Arena در `DEVELOPMENT_AND_VALIDATION_GOVERNANCE.md` ثبت شده؛ این تغییر به معنی دسترسی مستقل، least-privilege identity یا مجوز انتشار نیست.
- وضعیت اجرا: معماری و نیازمندی DECIDED؛ prototype، manifest schema و MT5 read-only adapter هنوز IMPLEMENTED/VALIDATED نیستند.
- موضوع ChatGPT Data Export با تصمیم مالک PAUSED است؛ اسناد تاریخی آن تغییر نکرده و نباید بدون درخواست صریح دوباره فعال شود.


> HISTORICAL ARCHIVE NOTICE (2026-11-28): Sections 15–27 below are chronological snapshots of the former Local Control Center, Arena GitHub Agent, M-0003..M-0005 and OpenHands/WSL/Docker planning. They are retained for history only and do not provide current execution instructions. The current workflow and source-of-truth documents are listed in §8.

## 15. HISTORICAL — Local Control Center — LOC-0 specification checkpoint — 2026-11-25

- Architecture: QUANTFORGE_COMPANY_OPERATING_MODEL_AND_LOCAL_EVIDENCE_PIPELINE_FA.md §§5–9.
- Product requirements: docs/09_LOCAL_CONTROL_CENTER/PRODUCT_REQUIREMENTS.md; architecture direction APPROVED, LOC-0 contract SPECIFIED / MERGED; LOC-1 implementation NOT STARTED.
- Existing implementation boundary: docs/08_VALIDATION/LOCAL_VALIDATION_BRIDGE.md and tools/local-validation/README_FA.md. These remain the domain-validation adapters for their documented tasks.
- LOC-0 normative specification: docs/09_LOCAL_CONTROL_CENTER/LOC-0_SPECIFICATION_AND_ACCEPTANCE.md; PR #8 merged at e0e1439ea61ff6bed47126e91eff2362d5e0c82d.
- LOC-0 specification: SPECIFIED / MERGED. Executable schemas/tests and synthetic fixture execution remain NOT IMPLEMENTED / NOT EXECUTED.
- Arena M-0003 remains BLOCKED until a dedicated identity and real fork-to-upstream PR route are verified.
- No LOC prototype, MT5 adapter, WPF GUI, broker access or live trading is implemented by this checkpoint.


## 16. HISTORICAL — LOC-0 exit review and LOC-1 implementation plan — 2026-11-25

- LOC-0 canonical specification: docs/09_LOCAL_CONTROL_CENTER/LOC-0_SPECIFICATION_AND_ACCEPTANCE.md.
- LOC-0 AC-001 decision/requirement crosswalk and AC-002 existing-bridge inventory have been reviewed and documented. These close documentation exit gates only, not executable tests.
- LOC-1 implementation plan: docs/09_LOCAL_CONTROL_CENTER/LOC-1_IMPLEMENTATION_PLAN.md.
- LOC-1 remains NOT IMPLEMENTED / NOT EXECUTED. Windows PowerShell integration and synthetic end-to-end execution are still required.
- Existing CISD schema/semantic/specialist validators remain owned by tools/cisd-validation; safe sync and compilation remain owned by tools/local-validation. LOC is orchestration and evidence plumbing only.
- Arena M-0003 remains BLOCKED pending dedicated identity, personal fork and verified cross-fork PR delivery.

## 17. HISTORICAL — File Catalog post-merge inventory audit — 2026-11-25

- PR #13 was merged into `assistant/direct-development`; merge commit: `65b1325fabf99686c63444dca2c943956d6dfaa9`.
- The canonical File Catalog is `docs/00_CONTROL_CENTER/QUANTFORGE_FILE_CATALOG_AND_SYSTEM_MAP_FA.md`, version 0.2.1.
- Its refreshed inventory snapshot is the PR #13 merge commit: 131 tracked files, 13 directory entries, 144 total tree entries; GitHub recursive tree response was not truncated.
- The count includes the Catalog itself. The pre-Catalog baseline of 130 tracked files is historical only.
- The Catalog remains an inventory/navigation/ownership/dependency map. It does not supersede strategy, requirements, schema, validation, governance or architecture source documents.
- Future paths remain non-binding until a separately reviewed implementation/specification change establishes their authority.
- The CISD Strategy Specification remains DRAFT / NOT APPROVED; LOC-1 remains a plan and is not executable implementation.
- No progress-model Gate or validation percentage changes as a result of this documentation audit.


## 18. HISTORICAL — Product Master Specification — owner-approved baseline — 2026-11-25

- Canonical document: `docs/00_CONTROL_CENTER/QUANTFORGE_PRODUCT_MASTER_SPECIFICATION_FA.md`, version 0.2.0.
- Status: APPROVED BASELINE. Product Owner explicitly approved the five initial-scope decisions on 2026-11-25.
- Decision Register v1.5.0 records QF-PROD-001 through QF-PROD-005 as DECIDED; Product Master §14 owns their normative scope and consequences.
- Approved direction: internal proprietary platform; Desktop-first and Local-first; no portfolio allocation in initial scope; staged human-controlled autonomy; Founder / authorized internal operator as initial user.
- Product capability model remains four cooperating groups plus Control Center and cross-cutting Governance & Knowledge.
- CISD remains the initial strategy domain. Its Strategy Specification remains DRAFT / NOT APPROVED and is not promoted by Product Master approval.
- Initial MT5 access remains read-only; no local AI model/API runtime dependency; Hermes remains excluded; LIVE remains default-closed and not authorized.
- System Architecture may now be derived from Product Master v0.2.0, while preserving these decisions and the existing strategy, LOC, security and governance boundaries.
- Approval does not change implementation, tests, strategy semantics, progress Gates, validation, release eligibility, broker/account access or trading authority.


## 19. HISTORICAL — Product Owner approval and architecture authorization — 2026-11-25

- The Product Owner explicitly approved the five proposed initial-scope product decisions.
- Product Master v0.2.1 is the approved product baseline; v0.2.1 only updates its canonical relationship to the System Architecture and does not change approved product scope.
- QF-PROD-001..005 are DECIDED in Decision Register v1.5.0.
- System Architecture work is authorized to proceed from this approved baseline. It must not introduce commercialization, cloud runtime dependency, portfolio allocation, external tenancy or live execution into the initial scope.
- No strategy, implementation, validation, release or trading authorization is implied by Product Master approval.


## 20. HISTORICAL — System Architecture baseline — 2026-11-25

- Canonical document: `docs/00_CONTROL_CENTER/QUANTFORGE_SYSTEM_ARCHITECTURE_FA.md`, version 0.1.3.
- Status: TECHNICAL ARCHITECTURE BASELINE / NOT IMPLEMENTED AS A COMPLETE SYSTEM.
- Derived from Product Master v0.2.1 APPROVED BASELINE; QF-PROD-001..005 remain normative product constraints.
- Technical decisions QF-ARCH-001..006 are recorded as DECIDED in Decision Register v1.6.0 under delegated technical authority.
- Architecture style: Local-first Modular Monolith with explicit ports-and-adapters boundaries; PowerShell 7 orchestration, Python deterministic tasks, MQL5 platform integration, WPF deferred; filesystem evidence/manifests initially; no database or local HTTP service dependency by default.
- Existing L0–L8 layer model, CISD/LOC workstreams, canonical schemas, validation tools and authority boundaries are preserved.
- Initial MT5 access remains read-only; no local AI runtime/API dependency; Hermes excluded; no portfolio allocation or external tenancy in initial scope; LIVE remains disabled and unauthorized.
- The architecture document defines target design only. No implementation, test execution, validation status, progress Gate or trading authorization is changed.


## 21. HISTORICAL — Arena three-session build program — 2026-11-25

- Canonical execution plan: `docs/00_CONTROL_CENTER/QUANTFORGE_ARENA_THREE_SESSION_BUILD_PROGRAM_FA.md`, version 1.0.0.
- The owner approved a maximum of three substantial Arena implementation sessions: M-0003, M-0004 and M-0005. M-0001 and M-0002 are completed bootstrap/governance missions and are not reused.
- The target is a locally usable research/validation MVP with reproducible build/run/test evidence, not a claim that every L0–L8 future capability or live-trading system can be completed in three sessions.
- `QUANTFORGE-ARENA` was verified Public at program preparation. Do not transfer private Product Master, System Architecture, proprietary strategy or private source materials until the Arena execution repository is verified Private. `QUANTFORGE-CISD` must remain Private.
- Arena Agent identity and effective least-privilege permission must be verified before write-enabled execution; a co-author trailer is not proof of a separate identity.
- Product Master v0.2.1 and System Architecture v0.1.3 remain unchanged and authoritative. CISD Strategy Specification remains DRAFT / NOT APPROVED; initial MT5 integration remains read-only; LIVE remains disabled and unauthorized; no local AI/API or Hermes dependency is permitted.
- Every session delivers one PR, immutable mission evidence and a handoff. Arena does not self-approve or self-merge. Alice independently reviews and any canonical promotion is explicit and allowlisted.
- Final outcome after M-0005 must be `MVP_READY_FOR_INDEPENDENT_ACCEPTANCE`, `PARTIAL_NOT_READY` or `BLOCKED`. No gate may be waived to satisfy the three-session budget.


## 22. HISTORICAL — Arena private workspace verified — 2026-11-25

- GitHub metadata confirms `tahanazliyan/QUANTFORGE-ARENA` is now Private and its default branch remains `arena-staging`.
- `tahanazliyan/QUANTFORGE-CISD` remains Private.
- Repository visibility precondition for transferring the Authority Pack is satisfied.
- The authenticated GitHub identity is `tahanazliyan` with effective Admin permission. No independent least-privilege Arena Agent identity has been verified; do not infer one from a co-author trailer.
- Exact branch protection and ruleset state must be re-fetched before M-0003. No agent may change repository settings, collaborators, rulesets, secrets, canonical repository state, or merge PRs.
- M-0003 is not yet authorized to start until the mission package and source manifest are committed and the live baseline/access checks pass.


## 23. HISTORICAL — Arena Authority Pack and M-0003 mission package — 2026-11-25

- `QUANTFORGE-ARENA` is now verified Private; `QUANTFORGE-CISD` remains Private.
- Arena PR #6 merged the 17-document pinned Authority Pack, source manifest, Arena Build Master Instructions, Work Package Registry and M-0003 mission brief/acceptance/state.
- Arena PR #7 synchronized README and Current State after PR #6 merge.
- Arena staging HEAD after PR #7: `4964e89c3d5a5c3d1a816ad4dabc95d48a88536d`.
- The Authority Pack is pinned to canonical source commit `8dbab2b2c57125deeb71281dedfaf77d458ec1dc`; all 17 target file blob SHA-1 values were verified against source.
- M-0003 Agent execution remains NOT STARTED. M-0003 is ready for start-of-mission preflight, not yet verified as executing.
- Remaining preflight: fresh branch-protection/Ruleset check, actual Agent identity/permission check, and canonical source HEAD comparison.
- No runtime tests or product implementation are claimed by the Authority Pack setup.


## 24. HISTORICAL — Arena Authority Pack refresh and M-0003 start readiness — 2026-11-25

- Arena PR #8 merged the updated Authority Pack Handoff v1.28.6 and refreshed the source manifest to canonical source commit `1128f6c7140c65652c7c9bf54320f39e06ba11d1`.
- Arena PR #9 recorded the PR #8 merge and current staging snapshot. Verified Arena staging HEAD at that time: `482559ac6bc9f0d7ba0ca0903d1b8b0e0c199560`.
- M-0003 Mission Brief and Mission State carry the same source pin. M-0003 remains NOT_STARTED.
- Arena repository is Private; canonical repository is Private.
- The GitHub permission lookup for collaborator `arena-agent` returned `none`; the authenticated owner identity `tahanazliyan` has Admin permission. No separate least-privilege Agent identity is demonstrated.
- Remaining M-0003 start preflight: verify live staging branch protection/Ruleset and confirm the Arena session's actual connected identity and permission. No settings/permission changes are authorized as part of M-0003.
- Three-session cap remains M-0003..M-0005; local research/validation MVP target; strategy remains DRAFT / NOT APPROVED; MT5 read-only; LIVE unauthorized.


## 25. HISTORICAL — Local Agent Runtime and zero-cost policy — 2026-11-26

- Canonical document: `docs/00_CONTROL_CENTER/QUANTFORGE_LOCAL_AGENT_RUNTIME_AND_ZERO_COST_POLICY_FA.md`, version 0.1.0.
- Scope: engineering-agent execution infrastructure, zero-cost requirement, OpenHands candidacy, local LLM/inference boundary, WSL2/Rootless Docker preflight and security controls.
- Owner requirement: Free/Open Source self-hosted tooling; no paid subscription or paid model API in the MVP without separate approval.
- Runtime: OpenHands Agent Canvas + Agent Server is a CANDIDATE only. Docker per-conversation isolation is the proposed execution boundary; Rootless Docker compatibility in WSL2 is UNVERIFIED.
- Host status: Ubuntu-24.04 is registered as WSL2 but Stopped; VirtualMachinePlatform is Disabled; Docker and OpenHands are not installed. System modifications remain NOT APPROVED / NOT PERFORMED.
- Local model: NOT SELECTED / NOT BENCHMARKED. A locally hosted Agent does not imply locally hosted inference or zero API cost.
- No product architecture decision is changed: QF-LOC-003 and QF-PROD-002 remain intact. The local coding-agent workbench is not the trading product runtime.
- No M-0003 start, Arena repository write, GitHub permission change or security bypass is authorized by this infrastructure checkpoint.


## 26. HISTORICAL — WSL storage and OpenHands runtime/security revision — 2026-11-26

- Canonical runtime document: `docs/00_CONTROL_CENTER/QUANTFORGE_LOCAL_AGENT_RUNTIME_AND_ZERO_COST_POLICY_FA.md`, version 0.2.0.
- Ubuntu storage: verified at `D:\WSL\Ubuntu-24.04\\ext4.vhdx`, WSL2, 1.37 GB. Drive D had 244.56 GB free and C had 29.96 GB free at the audit. No VHDX move is required.
- OpenHands official all-in-one Agent Canvas image is not accepted for Agent-controlled nested-container workflows because the official guide requires `--privileged` and warns that Rootless Docker does not solve the restriction in that deployment.
- Revised candidate: frontend-only Canvas + trusted host Agent Server/Supervisor + Docker Conversation Runtime per conversation. Docker Socket is restricted to the trusted Supervisor; no Agent Execution Container receives it.
- Rootless Docker on Ubuntu 24.04 WSL remains UNVERIFIED due AppArmor/user-namespace compatibility. Ubuntu on WSL documents AppArmor as not enabled in the WSL kernel. Do not weaken AppArmor or unprivileged-user-namespace restrictions to force installation.
- Docker Desktop is only a conditional fallback while Windows 10 ESU/servicing eligibility remains unverified.
- Ubuntu remains Stopped because VirtualMachinePlatform is Disabled. No feature change/restart, Docker or Agent installation was made. Any such host change requires separate owner approval.
- M-0003 remains BLOCKED / NOT_STARTED; this local-runtime work does not resolve QF-SEC-002.


## 27. HISTORICAL — OpenHands upstream runtime model correction — 2026-11-26

- Current OpenHands README documents Agent Canvas CLI running on the host, with Canvas and the outer Agent Server routing each conversation to its own Docker container. Prerequisites: Node.js 24+, uv, Docker Desktop/Engine.
- The SDK documents a per-conversation Docker runtime where each execution container runs its own internal Agent Server. The outer host Control Plane manages lifecycle and routing.
- Docker daemon authority is therefore required by the trusted host-side Control Plane; it must not be passed to the Agent Execution Container. This is a high-trust boundary.
- Prior "frontend-only Canvas + separate Agent Server" split is superseded as unverified and is not the upstream documented setup.
- The all-in-one Canvas Docker image with --privileged remains rejected.
- Rootless Docker in Ubuntu 24.04 WSL remains UNVERIFIED due AppArmor/user-namespace constraints; no installation or security workaround is approved.
- Canonical runtime policy: v0.2.2. Current Session Handoff: v1.34.0.


## 8. Workbench and Arena canonical ownership — 2026-11-28

| Subject | Canonical owner | Rule |
|---|---|---|
| Workbench product identity and capability domains | QUANTFORGE_WORKBENCH_PRODUCT_CHARTER_FA.md | Primary Workbench product charter; implementation status remains separate. |
| Workbench technical decomposition and stack | QUANTFORGE_SYSTEM_ARCHITECTURE_FA.md | System architecture derives from Product Master and Workbench Charter. |
| Arena ZIP, manifest, quarantine, extraction and promotion | QUANTFORGE_ARENA_OFFLINE_WORKSPACE_AND_ARTIFACT_EXCHANGE_PROTOCOL_FA.md | Sole canonical owner of the Arena artifact-exchange contract. |
| Git, branch, PR, review and validation lifecycle | DEVELOPMENT_AND_VALIDATION_GOVERNANCE.md | Sole owner of repository delivery governance. |
| Decision IDs and statuses | QUANTFORGE_DECISION_REGISTER_FA.md | Register only; rationale remains in the relevant canonical owner. |
| Repository integrity evidence | docs/10_REPOSITORY_GOVERNANCE/EVIDENCE/QF-REPO-001/ | Snapshot-specific evidence package, not a competing policy source. |

The old Arena personal-fork/cross-fork PR model and OpenHands/WSL/Docker local Agent runtime are historical/superseded for the current workflow. The former three-session M-0003..M-0005 program is not an active execution authorization.

The current repository integration branch is assistant/direct-development. The repository default branch is main. These are distinct concepts and must not be conflated.

## 9. Current continuation rule — QF-GOV-002

QF-REPO-001 is COMPLETE WITH OWNER-ACCEPTED LIMITATION. AC-010 does not prove effective server-side Branch Protection / Rulesets enforcement; that state remains UNVERIFIED. Its active compensating controls remain QF-GOV-002 and exact-SHA repository-quality validation. On 2026-11-30 Taha explicitly approved QF-WB-6, so Workbench Stage 1 planning and bounded Mission design may proceed. Arena receives ZIP-only missions with no Canonical write/approval/merge authority. Re-read the live HEAD and inspect exact-SHA CI before every integration. No change to `main`, repository security settings or permissions is implied. Demo and LIVE remain separately owner-gated.

## 16. Repository Hygiene و نقشهٔ اجرای بعدی

- استاندارد پیشنهادی بهداشت، ساختار و نگهداشت مخزن: [QF-REPO-002](QUANTFORGE_REPOSITORY_HYGIENE_STANDARD_FA.md). وضعیت فعلی: DRAFT / OWNER APPROVAL REQUIRED؛ تا تصویب مالک، الزام‌آور نیست.
- نقشهٔ دو بخشی گام‌های بعدی: [Next Execution Roadmap](QUANTFORGE_NEXT_EXECUTION_ROADMAP_FA.md). این نقشه برنامهٔ پیشنهادی است و جایگزین Product Master یا Engineering Roadmap نیست.
- QF-REPO-002 مالک lifecycle، structure، dependency hygiene، quality gates و maintenance cadence مخزن است.
- Next Execution Roadmap فقط ترتیب اجرای بین‌دامنه‌ای را خلاصه می‌کند؛ Product Master، Workbench Charter، System Architecture، Company Model و domain specifications همچنان مرجع جزئیات و acceptance criteria هستند.
- پس از تأیید صریح Taha، QF-REPO-002 باید در Decision Register ثبت و به AI Start Here و Development & Validation Governance متصل شود.


## 10. هم‌ترازی جاری اسناد و وضعیت P0-B — 2026-11-29

این بخش checkpoint جاری است؛ بخش‌های تاریخ‌دار قدیمی‌تر در ادامه/بالای سند، تاریخچه‌اند و نباید به‌عنوان وضعیت زنده تفسیر شوند.

- Product Master v0.4.0: APPROVED BASELINE؛ مرجع سطح بالای محصول.
- Workbench Product Charter v1.1.0: APPROVED PRODUCT / TECHNICAL DIRECTION؛ هفت حوزه عملیاتی Workbench را تعریف می‌کند؛ IMPLEMENTATION NOT STARTED.
- System Architecture v0.4.0: TECHNICAL ARCHITECTURE BASELINE؛ هنوز به‌عنوان یک سیستم کامل پیاده‌سازی نشده است.
- تفکیک دامنه: چهار گروه سطح‌بالای Product Master با هفت حوزه عملیاتی Workbench یکسان نیستند؛ هفت حوزه، ماژول‌های یک Modular Monolith هستند، نه هفت محصول یا microservice.
- QF-REPO-001: COMPLETE WITH OWNER-ACCEPTED LIMITATION؛ AC-010 از نظر enforcement سمت GitHub همچنان UNVERIFIED است و نباید technical PASS نامیده شود.
- QF-REPO-002 v0.1.0: DRAFT / OWNER APPROVAL REQUIRED؛ Next Execution Roadmap v0.1.0: DRAFT / OWNER REVIEW REQUIRED. هیچ‌یک Policy فعال یا مجوز اجرای Mission نیست.
- P0-B synchronization scope: README، همین Knowledge Index، File Catalog و Current Session Handoff؛ وضعیت زنده شاخه و CI باید پیش از هر write بعدی دوباره بررسی شود.
- Baseline زنده پیش از این بسته: 04fe5ecb2312d58f65773e19ce621a60fdaa1516 روی assistant/direct-development.


## 11. P0-B final synchronization checkpoint — 2026-11-30

### Current source snapshot
- Pre-update branch HEAD: `f3b6927f389d0cda6f26b1f9cd7d2c73b091896f` on `assistant/direct-development`.
- Tree SHA: `271ab3c2713b2dbc8f3f3369e05a223e650182b7`; recursive inventory: 177 entries / 157 blobs / 20 directories / 3,315,162 bytes; `truncated=false`.
- File inventory: 99 Markdown, 11 JSON, 31 Python, 11 PowerShell, 1 YAML, 1 SVG, 2 TXT and `.gitignore`.
- `main`: `2cfe5ce1151132b0f4874fb70b87c3206d8543ca`; three refs remain `assistant/direct-development`, `main`, `arena/mission-1-foundation`. PR #1 and #2 remain OPEN / UNMERGED; PR #31 is CLOSED / MERGED.
- Exact-SHA Push Run #52 (`46436048794`) and existing PR #2 Run #53 (`46436063334`) both SUCCESS on this source HEAD. Push validation: 99 Markdown, 23 local targets, 0 missing targets, 0 invalid anchors, 11 valid JSON, 19 unit tests; 118 external HTTP(S) targets inventoried offline without network requests. Detailed evidence is in Current Session Handoff §61.

### Canonical document alignment
- Product Master v0.4.0: APPROVED BASELINE.
- Workbench Product Charter v1.1.0: APPROVED PRODUCT / TECHNICAL DIRECTION; IMPLEMENTATION NOT STARTED.
- System Architecture v0.4.0: TECHNICAL ARCHITECTURE BASELINE; not implemented as a complete system.
- Company Operating Model v1.4.3: APPROVED BASELINE.
- Decision Register v1.14.5: ACTIVE.
- This Knowledge Index: v3.7.0. File Catalog: v0.23.0. Current Session Handoff: v1.59.0. Next Execution Roadmap: v0.1.1 (DRAFT / OWNER REVIEW REQUIRED).
- AI Start Here v1.3.0 was reviewed; its boot sequence, mandatory evidence discipline and QF-GOV-002 routine direct-development branch remain current. No edit was warranted.

### P0-B disposition and residual follow-up
- P0-B documentation synchronization is **COMPLETE WITH DOCUMENTED FOLLOW-UP** for the defined scope: README, Knowledge Index, File Catalog and Current Session Handoff.
- Historical snapshots are retained as history and explicitly labeled; they are not current status evidence.
- QF-REPO-002 v0.1.0 remains DRAFT / OWNER APPROVAL REQUIRED. Next Execution Roadmap v0.1.1 remains DRAFT / OWNER REVIEW REQUIRED.
- Next Execution Roadmap v0.1.1 now cites the current upstream baselines (Product Master v0.4.0, Workbench Charter v1.1.0, System Architecture v0.4.0, Company Operating Model v1.4.3, Decision Register v1.14.5 and Arena Exchange Protocol v1.1.0) and the exact source snapshot at `f3b6927f389d0cda6f26b1f9cd7d2c73b091896f`. Its stages, acceptance criteria and Gates are unchanged. The Roadmap remains DRAFT / OWNER REVIEW REQUIRED and grants no execution authorization.
- QF-REPO-001 remains COMPLETE WITH OWNER-ACCEPTED LIMITATION; effective Branch Protection / Rulesets enforcement remains UNVERIFIED.
- Workbench and Arena ZIP importer remain NOT IMPLEMENTED; CISD Strategy Specification remains DRAFT / NOT APPROVED; MT5 READ_ONLY; Demo NOT AUTHORIZED; LIVE DISABLED / LOCKED / NOT AUTHORIZED.


## 12. Post-086 continuity checkpoint — 2026-11-30

- Latest read-back source checkpoint: `assistant/direct-development` @ `086cf3156f8b125b2ccc88efddf85cf34c1be889`; Tree `f963abca7a126f5867d8e294627e174d0ad97ad4`; 177 entries / 157 blobs / 20 directories / 3,322,130 blob bytes; `truncated=false`.
- Exact-SHA Repository Quality: Push Run #54 and existing PR #2 Run #55 both completed SUCCESS on `086cf315...`. `main` remains `2cfe5ce1151132b0f4874fb70b87c3206d8543ca`; PR #1/#2 remain OPEN / UNMERGED.
- P0-A is CLOSED. P0-B is COMPLETE WITH DOCUMENTED FOLLOW-UP; its defined README/Index/Catalog/Handoff synchronization is complete and the Roadmap v0.1.1 source-reference refresh is complete.
- Product Master v0.4.0, Workbench Charter v1.1.0, System Architecture v0.4.0, Company Operating Model v1.4.3 and Decision Register v1.14.5 remain the current upstream baselines.
- This Knowledge Index is v4.2.0; File Catalog is v0.28.0; Current Session Handoff is v1.64.0; Roadmap is v0.1.1 / DRAFT / OWNER REVIEW REQUIRED; QF-REPO-002 is v0.1.0 / DRAFT / OWNER APPROVAL REQUIRED.
- **Latest CISD design dispositions:** Stage 2 / Steps 2.3 — Closure Evidence Lifecycle, 2.4 — Scope Applicability, 2.5 — Local-Time Grammar and 2.6 — Timezone Binding — COMPLETE AS DESIGN REVIEW ONLY / PROPOSED / NON-NORMATIVE; see Calendar Closure Proposal v0.5.0 §§15–18 and canonical checklist §§15–18.
- **Next active CISD design action:** `AUTHORITY_CALENDAR_WORK_PACKAGE_CHECKLIST_FA.md`, Stage 2 / Step 2.7 — DST Fold/Gap Semantics. Design only; no Schema, Resolver, hash recipe or code implementation is authorized by this step.
- Stage 1 remains REVIEWED / EXIT BLOCKED with AUTH-OPEN-01..12 OPEN; Stage 2 remains IN_PROGRESS; Stages 3–6 remain NOT_STARTED.
- Workbench/Arena ZIP importer are NOT IMPLEMENTED; CISD Strategy Specification remains DRAFT / NOT APPROVED; MT5 READ_ONLY; Demo NOT AUTHORIZED; LIVE DISABLED / LOCKED / NOT AUTHORIZED.
- Effective GitHub Branch Protection / Rulesets enforcement remains UNVERIFIED under the current API access limitations.

The preceding dated checkpoints remain historical. Use the live branch HEAD and the dedicated work-package checklist before any later write or status change.


## 13. Stage 2 / Step 2.3 disposition — 2026-11-30

- Canonical design: `docs/04_SCHEMAS/RP07_CALENDAR_CLOSURE_AND_LOCAL_TIME_CONTRACT_PROPOSAL.md`, v0.2.0 §15.
- Canonical execution checklist: `docs/00_CONTROL_CENTER/AUTHORITY_CALENDAR_WORK_PACKAGE_CHECKLIST_FA.md`, v1.1.0 §§4, 10 and 15.
- CISD engineering roadmap: v1.0.3 §18.
- Step 2.3 is COMPLETE AS DESIGN REVIEW ONLY; PROPOSED / NON-NORMATIVE. The design separates evidence-object lifecycle, closure-claim lifecycle, authority/trust status and consumer assessment; preserves append-only lineage and point-in-time semantics; and defines proposed Coverage Ledger/replay impacts.
- External references reviewed: RFC 5545; W3C Verifiable Credentials Data Model v2.0; W3C Bitstring Status List v1.0; RFC 3161. These are comparison sources only; no external status, identity, signature or timestamp scheme is adopted.
- AUTH-OPEN-08..12 remain open where applicable. No Schema, Resolver, hash recipe, canonicalization, migration, executable code, local test or project progress Gate was changed.
- Next: Stage 2 / Step 2.5 — Local-Time Grammar. Stage 2 remains IN_PROGRESS; Stages 3–6 remain NOT_STARTED.


## 14. Stage 2 / Step 2.4 disposition — 2026-11-30

- Canonical design: `docs/04_SCHEMAS/RP07_CALENDAR_CLOSURE_AND_LOCAL_TIME_CONTRACT_PROPOSAL.md`, v0.3.0 §16.
- Canonical checklist: `docs/00_CONTROL_CENTER/AUTHORITY_CALENDAR_WORK_PACKAGE_CHECKLIST_FA.md`, v1.2.0 §§4, 10 and 16.
- CISD engineering roadmap: v1.0.4 §19.
- Step 2.4 is COMPLETE AS DESIGN REVIEW ONLY; PROPOSED / NON-NORMATIVE. It separates applicability scope, artifact effective interval and knowledge/availability; defines candidate exact matching; and records unresolved schema/identity gaps.
- Existing RegistryScope has optional feed/venue/instrument/class/timeframe/domain fields, but the schema does not define a distinct `market_id`; `domain` is not assigned Market semantics. Single/plural forms and instrument-ID/class combinations remain unresolved.
- ISO 10383 MIC and ISO 10962 CFI are comparison references only; no MIC/CFI adoption, identifier migration, provider/venue selection or schema change.
- AUTH-OPEN-01..12 remain open where recorded. No Schema, Resolver, hash recipe, migration, executable code, local tests or project progress Gate changed.
- Next: Stage 2 / Step 2.5 — Local-Time Grammar. Stage 2 remains IN_PROGRESS; Stages 3–6 remain NOT_STARTED.


## 15. Stage 2 / Step 2.5 disposition — 2026-11-30

- Canonical design: `docs/04_SCHEMAS/RP07_CALENDAR_CLOSURE_AND_LOCAL_TIME_CONTRACT_PROPOSAL.md`, v0.4.0 §17.
- Canonical checklist: `docs/00_CONTROL_CENTER/AUTHORITY_CALENDAR_WORK_PACKAGE_CHECKLIST_FA.md`, v1.3.0 §§4, 10 and 17.
- CISD engineering roadmap: v1.0.5 §21.
- Step 2.5 is COMPLETE AS DESIGN REVIEW ONLY; PROPOSED / NON-NORMATIVE. It separates recurring session wall time (`HH:mm`), date-aware local civil closure endpoints (candidate `YYYY-MM-DDTHH:mm:ss`) and canonical UTC instants.
- Local values inherit timezone only from the exact immutable parent Calendar. No floating-time, host-timezone, local offset or `Z` inference is permitted. Source precision must not be silently rounded/truncated.
- RFC 5545, RFC 3339 and RFC 9557 were reviewed as non-adopted references. RFC 5545 fold/gap defaults are not adopted.
- No Schema, Resolver, hash recipe, migration, executable code, local test or project progress Gate changed.
- Next: Stage 2 / Step 2.6 — Timezone Binding. Stage 2 remains IN_PROGRESS; Stages 3–6 remain NOT_STARTED.


## 16. Stage 2 / Step 2.6 disposition — 2026-11-30

- Canonical design: `docs/04_SCHEMAS/RP07_CALENDAR_CLOSURE_AND_LOCAL_TIME_CONTRACT_PROPOSAL.md`, v0.5.0 §18.
- Canonical checklist: `docs/00_CONTROL_CENTER/AUTHORITY_CALENDAR_WORK_PACKAGE_CHECKLIST_FA.md`, v1.4.0 §§4, 10 and 18.
- CISD engineering roadmap: v1.0.6 §22.
- Step 2.6 is COMPLETE AS DESIGN REVIEW ONLY; PROPOSED / NON-NORMATIVE. It separates exact IANA Zone/Link key, upstream tzdb release, SHA-256 of the exact consumed data artifact, resolver identity/version and TimeRule references.
- IANA release 2026f was released 2026-10-27 and changed future Cuba rules; it is a research snapshot, not the required release for every Calendar.
- Python zoneinfo may use system data or a first-party tzdata fallback; Windows lacks a standard IANA data path. These facts support explicit data pinning and fail-closed loading, but do not select a runtime.
- The schema has no resolver executable/build digest; exact resolver build identity remains a future assessment/run-evidence requirement. No Schema, Resolver, tzdb package, host setting, hash recipe or executable implementation was changed.
- Next: Stage 2 / Step 2.7 — DST Fold/Gap Semantics. Stage 2 remains IN_PROGRESS; Stages 3–6 remain NOT_STARTED.


## 17. QF-WB-6 — Workbench six-stage build program — 2026-11-30

- Canonical plan: [QUANTFORGE Workbench Six-Stage Build Plan](QUANTFORGE_WORKBENCH_SIX_STAGE_BUILD_PLAN_FA.md), Document ID QF-WB-6-001, v1.0.0.
| WB1-M04 Mission Brief — SQLite, Settings & Event/Audit Log | `docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md` | QF-WB1-M04-001 v0.1.0; DRAFT / OWNER REVIEW REQUIRED; proposed scope, allowlist, ACs and dispatch gate. |
- Status: OWNER APPROVED / ACTIVE EXECUTION PLAN; IMPLEMENTATION NOT STARTED.
- Taha approved the six-stage program on 2026-11-30. This is an execution-plan approval, not evidence that any Workbench component has been built or validated.
- The six stages build one evolving Local-first Modular Monolith: Foundation Shell; Engineering & Arena Exchange; Product Warehouse; Quantitative Data Platform; Strategy & Research Studio; MT5 Operations & Product Readiness.
- Every Mission must deliver a real runnable application increment, UI demonstration, exact Source SHA, test evidence and known limitations. Fixture data must be marked `DEMO / FIXTURE DATA`.
- Stage 1 is READY TO START. The first bounded Mission is WB1-M01: Bootstrap, Main Window and Navigation. Detailed Mission contract is the next execution artifact; Arena execution itself remains a ZIP-only handoff.
- The existing Next Execution Roadmap v0.1.1 remains DRAFT / OWNER REVIEW REQUIRED and is not replaced by QF-WB-6.
- QF-REPO-001 remains COMPLETE WITH OWNER-ACCEPTED LIMITATION; effective Branch Protection / Rulesets enforcement is UNVERIFIED. QF-GOV-002 remains mandatory.
- Workbench application and Arena ZIP importer remain NOT IMPLEMENTED. No Runtime Test, UI Test or Stage Gate is claimed by this plan approval.


## 18. WB1-M01 — اولین مأموریت اجرایی Workbench — 2026-11-30

- Mission brief: [QUANTFORGE Workbench Stage 1 Mission 01](QUANTFORGE_WORKBENCH_STAGE_1_MISSION_01_FA.md)، Document ID `QF-WB1-M01-001`، v1.0.0.
- Status: `TECHNICAL MISSION CONTRACT / READY FOR ARENA DISPATCH / EXECUTION NOT STARTED`.
- هدف: اولین پوستهٔ واقعی و قابل اجرای Qt Widgets با `QMainWindow`، Navigation، Dashboard اولیه، هفت صفحهٔ capability با وضعیت صادقانهٔ `NOT IMPLEMENTED` و System Status محلی.
- Dependency pin: `PySide6==6.12.0`; Python `>=3.11,<3.15`; تغییر UI framework در این Mission مجاز نیست.
- File allowlist دقیق، دوازده Acceptance Criteria، تست‌های `unittest`، دستور اجرای Windows و الزامات ZIP/Evidence در Mission Brief تعریف شده‌اند.
- Dispatch Source SHA باید از live ref در زمان تحویل به Arena خوانده شود و با `source_commit_sha` و `target_base_commit_sha` در Manifest عیناً برابر باشد.
- Arena فقط ZIP تحویل می‌دهد؛ تا قبل از Stage 2/Importer، قرنطینه و بررسی بسته دستی و خارج از Worktree است. هیچ Arena write یا routine branch/PR مجاز نیست.
- Arena Dispatch و Code Execution در زمان ثبت این checkpoint انجام نشده‌اند. Workbench executable هنوز `NOT IMPLEMENTED` است.
- WB1-M01 اولین Mission مرحلهٔ ۱ است؛ WB1-M02 تا WB1-M05 و Stage-1 acceptance هنوز اجرا نشده‌اند.


## 19. Arena delivery records — 2026-12-01

- Root directory: [Arena](../../Arena/README.md).
- Purpose: index of reviewed Arena mission deliveries and approved, sanitized records only.
- It is **not** a raw ZIP upload area, quarantine workspace or execution location. Unreviewed ZIPs, PAYLOAD files and rejected packages must remain outside Canonical.
- Approved flow: Arena Agent Mode without GitHub connection → session Workspace ZIP download → attach ZIP to the QUANTFORGE conversation → Alice quarantine/review → only approved sanitized records may be registered under `Arena/`.
- Arena has no GitHub credentials, Canonical write, approval, merge or promotion authority. Routine accepted integration remains governed by QF-GOV-002.
- Current Mission: WB1-M01; ready for dispatch, execution not yet verified.

## 20. WB1-M01 — Foundation Shell delivery and acceptance — 2026-12-02

- Mission `WB1-M01` is **ACCEPTED**. The deliverable is limited to the Foundation Shell; the seven capability-domain feature implementations remain NOT IMPLEMENTED.
- Package `QF-ARENA-PKG-WB1-M01-003.zip`: 437,103 bytes; SHA-256 `a9fd9cabfd18c25831f526f5f18913f8d33e6a8894e4bb373fb52c6e7462d150`; 17/17 payload files matched the Manifest paths, sizes and SHA-256 values.
- Arena/Linux evidence reports 41/41 tests PASS and leaves AC-010 NOT EXECUTED. The Project Owner separately ran and manually checked the real Windows GUI; this owner-side evidence closes AC-010 without rewriting Arena's report.
- Alice's static review parsed all 16 Python files and identified no blocking architecture/scope/dependency defect; Qt runtime was not rerun in Alice's environment (PySide6 unavailable).
- Sanitized record: [WB1-M01 Package 003 Closeout](../../Arena/approved/WB1-M01/QF-WB1-M01-PKG-003-CLOSEOUT-2026-12-02.md). Raw ZIP and raw logs remain outside Canonical.
- Stage 1 remains IN PROGRESS; WB1-M02 is next planned but NOT STARTED. Arena ZIP importer remains NOT IMPLEMENTED. PySide6 distribution/license review remains open.
- No Stage 1 completion, release, Demo or LIVE trading authorization is implied.


## 21. WB1-M01 — Canonical integration checkpoint — 2026-12-03

- WB1-M01 Package 003 was integrated and pushed to `assistant/direct-development` in commit `c54726a1f53b5c19239d40e734726d9dd59566ff`, with exact parent `c4fa3cfb2baed56e38b193edf0b34868a20dc4ec`.
- GitHub remote read-back matched the commit SHA and parent; scope is 28 files. The sanitized mission closeout is [Arena/approved](../../Arena/approved/WB1-M01/QF-WB1-M01-PKG-003-CLOSEOUT-2026-12-02.md), with integration provenance in Current Session Handoff §71 and inventory in File Catalog §§14.24–14.25.
- Repository Quality CI Run #80 completed SUCCESS on the exact integration SHA; it validates repository/documentation quality and 19 validator unit tests, not the Workbench runtime/UI suite.
- Stage 1 remains IN PROGRESS; WB1-M02 is NEXT PLANNED / NOT STARTED. Do not infer stage completion, release, Demo or LIVE authorization.


## 22. WB1-M02 — Dashboard and System Status Mission — 2026-12-03

- Canonical Mission Brief: [Workbench Stage 1 / Mission 02](QUANTFORGE_WORKBENCH_STAGE_1_MISSION_02_FA.md), Document ID `QF-WB1-M02-001`, v1.0.0.
- Status at registration (historical checkpoint): **TECHNICAL MISSION CONTRACT READY FOR ARENA DISPATCH / EXECUTION NOT STARTED**.
- Scope: local read-only runtime diagnostics, immutable snapshots, explicit health-state aggregation, Dashboard health summary, System Status detail and working Refresh actions.
- Seven capability-domain states remain separately sourced from the immutable registry. Intentional `NOT IMPLEMENTED` capabilities must not be treated as failed runtime checks.
- No new dependency, SQLite, Job Center, background execution, persistence, network, Git/GitHub, telemetry, MT5 or broker/order integration.
- Arena dispatch must pin `source_commit_sha` and `target_base_commit_sha` to the same live `assistant/direct-development` SHA. The design checkpoint `5a426b0a834e389a965dfed84cdffbf161a4ad92` predates the contract registration.
- ZIP-only delivery, quarantine, independent review and QF-GOV-002 integration rules remain mandatory. At this registration checkpoint, no implementation evidence or Mission acceptance was claimed; see §23 for the subsequent accepted integration.

## 23. WB1-M02 — Package 002 accepted and integrated — 2026-12-03

- WB1-M02 Dashboard & System Status / Local Runtime Diagnostics is **ACCEPTED / INTEGRATED**. Canonical code commit: `6c930c4cae5273bb0504eb4644cc6bba8fdf0308` on `assistant/direct-development`, parent `2856378bec75e5d40d20acf8ddac78c35f5be974`.
- Package: `QF-ARENA-PKG-WB1-M02-002`; SHA-256 `008dbe7f98c782c2642973ed99e006516bae7b392a60f5cbab4e403674bd3b89`; exact five-file scope; no new dependencies.
- All 13 acceptance criteria PASS. Windows 10 build 19045 x64; Python 3.14.7; PySide6/Qt 6.12.0; pip check clean; Windows suite 135/135; GUI exit code 0; Project Owner manually refreshed both pages and Alice reviewed both genuine screenshots.
- Canonical closeout: [WB1-M02 Package 002 Closeout](../../Arena/approved/WB1-M02/QF-WB1-M02-PKG-002-CLOSEOUT-2026-12-03.md). File inventory is recorded in File Catalog §14.27; current status in Current Session Handoff §73.
- NIT-001 remains a non-blocking hardening item. Seven capability domains remain NOT IMPLEMENTED; runtime HEALTHY is not capability or trading readiness.
- QF-WB-6 Stage 1 remains IN PROGRESS. PySide6 distribution/license review remains OPEN; MT5 READ_ONLY; Demo NOT AUTHORIZED; LIVE DISABLED / LOCKED / NOT AUTHORIZED. No M03 execution or main promotion is implied.


## 24. WB1-M03 — Job Center technical draft — 2026-12-03

- Canonical Mission Brief: QUANTFORGE_WORKBENCH_STAGE_1_MISSION_03_FA.md, Document ID QF-WB1-M03-001, v1.0.0.
- Status: **TECHNICAL DRAFT / READY FOR OWNER REVIEW / NOT DISPATCHED / EXECUTION NOT STARTED**. The six-stage programme is Owner-approved; this Mission-specific contract still requires explicit Taha approval before Arena dispatch.
- Proposed scope: first-class Job Center navigation/page and a single real in-process Workbench task, workbench.runtime_diagnostics v1.0.0, reusing M02's collect_diagnostics.
- The proposed control plane has one Qt worker, at most one active run, immutable typed records and a 50-record in-memory session history. No fake/preloaded runs.
- The job execution state is separate from the returned Runtime Health state. A valid diagnostics snapshot can be Job PASSED while Runtime Health is DEGRADED or NOT READY.
- M03 deliberately excludes SQLite, persistent history, Event/Audit Log, generic LOC-1 process execution, PowerShell, subprocess, arbitrary scripts, scheduler, queue, multiple workers, network, Git, MT5, broker or order behavior. M04 and LOC-1 retain their separate scopes.
- Stage 1 remains IN PROGRESS. WB1-M01 and WB1-M02 are ACCEPTED; WB1-M03 is awaiting Owner review. Canonical status and source checkpoint: Current Session Handoff §75; QF-WB-6 §12.


## 25. WB1-M03 — Job Center owner-approved dispatch — 2026-12-03

- Canonical Mission Brief: QUANTFORGE_WORKBENCH_STAGE_1_MISSION_03_FA.md, Document ID QF-WB1-M03-001, v1.0.1.
- Taha explicitly approved the technical scope on 2026-12-03. Status: **OWNER APPROVED / READY FOR ARENA DISPATCH / EXECUTION NOT STARTED**.
- Approval authorizes only the bounded M03 job: one fixed in-process Runtime Diagnostics task reusing M02, one Qt worker, one active run and up to 50 session-only memory records.
- Runtime Health and job execution state are distinct. SQLite, persistence, Event/Audit, LOC-1/process execution, arbitrary commands, scheduling, queues, network, Git and MT5 are excluded.
- Arena dispatch must pin both source and target-base SHA to the same freshly read live development HEAD. ZIP-only return and Alice independent technical review remain mandatory.
- Stage 1 remains IN PROGRESS; WB1-M03 has not yet been dispatched or implemented. See Current Session Handoff §76 and QF-WB-6 §12.


## 26. WB1-M03 — Job Center accepted / AC-016 verified — 2026-12-08

- Canonical Mission Brief: `QUANTFORGE_WORKBENCH_STAGE_1_MISSION_03_FA.md`, Document ID `QF-WB1-M03-001`, v1.0.2; status **OWNER ACCEPTED / MISSION CLOSED**.
- Owner decision: `APPROVED — ACCEPT WB1-M03 MISSION`.
- Final package: `QF-ARENA-PKG-WB1-M03-001-R2-TESTFIX.zip`; SHA-256 `49cd014d0433d789bcd49d42fe4e6dde6d635a7229aa4738bbf748657b83bab3`.
- AC-016: **VERIFIED / PASS**. Windows 10 Build 19045 x64; Python 3.14.7; PySide6/Qt 6.12.0; pip check exit 0; 205/205 tests exit 0; real GUI exit 0; one manual Run diagnostics click confirmed; Job State PASSED; Runtime Health HEALTHY.
- Alice independently reviewed the bridge artifact, package SHA-256, 51/51 package sidecar records, report/log consistency and the two genuine screenshots. EMPTY SHA-256 `d4ca8822cdb2aa094905e6a914ba7eb3329fcff154d1bec9e340d265f160c6f0`; PASSED SHA-256 `eb240b32fb120066970511eb82090723d55fc349c517643afad5e239753f87d7`.
- Closeout record: `Arena/approved/WB1-M03/QF-WB1-M03-CLOSEOUT-2026-12-08.md`.
- **Mission acceptance is not integration.** The ten-path payload is NOT YET INTEGRATED into `assistant/direct-development`; exact-scope integration, read-back and exact-SHA CI remain pending. `main` is unchanged.
- WB1-M04 remains NOT STARTED; Stage 1 remains IN PROGRESS; seven capability domains remain NOT IMPLEMENTED; PySide6 distribution/license review remains OPEN. MT5 READ_ONLY; Demo NOT AUTHORIZED; LIVE DISABLED / LOCKED / NOT AUTHORIZED.

## 27. WB1-M03 — exact-scope integration verified — 2026-12-08

- Canonical Mission Brief: `QUANTFORGE_WORKBENCH_STAGE_1_MISSION_03_FA.md`, Document ID `QF-WB1-M03-001`, v1.0.3; status **OWNER ACCEPTED / MISSION CLOSED; PAYLOAD INTEGRATED**.
- Owner decision remains `APPROVED — ACCEPT WB1-M03 MISSION`; AC-016 remains **VERIFIED / PASS** on the exact R2-TESTFIX package.
- Integrated package: `QF-ARENA-PKG-WB1-M03-001-R2-TESTFIX.zip`; SHA-256 `49cd014d0433d789bcd49d42fe4e6dde6d635a7229aa4738bbf748657b83bab3`.
- Canonical integration commit: [`eaa70e7abe3d942e7317561f0cc1d5f671fb2d53`](https://github.com/tahanazliyan/QUANTFORGE-CISD/commit/eaa70e7abe3d942e7317561f0cc1d5f671fb2d53) on `assistant/direct-development`; parent `b128c913896d5c98ed1468e54ecc52a1cf170280`; exactly 10 allowlisted paths (7 CREATE + 3 MODIFY).
- Windows pre-commit verification: Python 3.14.7 x64, PySide6/Qt 6.12.0, pip check exit 0, 205/205 tests exit 0. Remote push/read-back exact SHA verified.
- Exact-SHA Repository Quality CI: Push Run #155 **SUCCESS** ([https://github.com/tahanazliyan/QUANTFORGE-CISD/actions/runs/48069369385](https://github.com/tahanazliyan/QUANTFORGE-CISD/actions/runs/48069369385)); PR check **SUCCESS** ([https://github.com/tahanazliyan/QUANTFORGE-CISD/actions/runs/48069382760](https://github.com/tahanazliyan/QUANTFORGE-CISD/actions/runs/48069382760)).
- `main` remains unchanged at `2cfe5ce1151132b0f4874fb70b87c3206d8543ca`; no release or promotion is implied.
- WB1-M04 remains NOT STARTED; Stage 1 remains IN PROGRESS; seven capability domains remain NOT IMPLEMENTED; PySide6 distribution/license review remains OPEN. MT5 READ_ONLY; Demo NOT AUTHORIZED; LIVE DISABLED / LOCKED / NOT AUTHORIZED.
- This §27 supersedes §26 only for the current integration state; §26 remains the accurate Owner-acceptance checkpoint before integration.

## 28. Room transition — review and handoff prompt v1.20.0 — 2026-12-08

- Current root continuation prompt: `00_QUANTFORGE_NEXT_ROOM_PROMPT_FA.md`, Document ID `QF-NEXT-ROOM-PROMPT-001`, v1.20.0; navigation/boot aid only, not a replacement for Governance or canonical specifications.
- Latest handoff: `QUANTFORGE_CISD_CURRENT_SESSION_HANDOFF_FA.md` §80; Handoff v1.75.0.
- Handoff Log: `QUANTFORGE_CISD_SESSION_HANDOFF_LOG_FA.md` v1.24.0.
- Stage 1 of room transfer (live repository review): COMPLETE; Stage 2 (contradiction/documentation sync and M03 integration): COMPLETE; Stage 3 (root prompt and room-transition package): COMPLETE after exact-SHA CI on the handoff commit.
- Current pre-handoff development baseline: `331cc5e0a5be163d6c107ab7845ceb807067d3d2`; M03 integration commit `eaa70e7abe3d942e7317561f0cc1d5f671fb2d53`; latest Tree at `331cc5e0a5be163d6c107ab7845ceb807067d3d2`: 241 entries / 203 blobs / 38 tree entries / `truncated=false`.
- WB1-M03: OWNER ACCEPTED / MISSION CLOSED / PAYLOAD INTEGRATED; AC-016 VERIFIED / PASS. WB1-M04 NOT STARTED; Stage 1 IN PROGRESS.
- `main` remains `2cfe5ce1151132b0f4874fb70b87c3206d8543ca`; no release or promotion. Effective Rulesets enforcement remains UNVERIFIED under the Owner-accepted limitation.
- Read the live HEAD and current Canonical documents again at the start of the successor room. The prompt snapshot never substitutes for live verification.


## 29. Owner visibility disposition and current documentation baseline — 2026-12-08

- The Project Owner explicitly reconfirmed `PUBLIC` visibility for the canonical repository `tahanazliyan/QUANTFORGE-CISD`. This applies only to this repository; the prior private-by-default direction remains for other repositories unless separately changed by the Owner.
- Decision authority: QF-FIN-001, versioned in Decision Register v1.14.6. All commits and Git history in the canonical repository must be treated as publicly readable; the ban on secrets, credentials, broker/account data, raw private conversations and unrelated host details is unchanged.
- Arena Offline Workspace & Artifact Exchange Protocol is now v1.2.1; its ZIP immutability, quarantine, validation and no-auto-execution rules are unchanged.
- Company Operating Model is v1.4.4; QF-REPO-001 AC-010 remains OWNER-ACCEPTED WITH LIMITATION, not a technical PASS. Effective Branch Protection / Rulesets enforcement remains UNVERIFIED.
- Workbench Six-Stage Build Plan is v1.0.6 and remains OWNER APPROVED / ACTIVE. Stage 1 is IN PROGRESS; WB1-M01/M02 accepted and integrated; WB1-M03 owner accepted, closed and integrated; WB1-M04 remains NOT STARTED.
- The live baseline before this documentation update was `f0c568e5b76306877ad74b9371a1cdbe2dc8b5e4`. Repository visibility was PUBLIC; branch refs were the three known branches; PR #1 and #2 remained OPEN / UNMERGED targeting `main`; exact-HEAD Repository Quality Push #161 and PR Check #162 were SUCCESS. Recursive Tree: 241 entries, 203 blobs, 38 tree entries, 4,471,282 blob bytes, `truncated=false`.
- No change to `main`, PRs, GitHub settings, permissions, Rulesets, Demo/LIVE authority or M04 execution is authorized by this documentation checkpoint.
- Next technical action for consideration: prepare a bounded WB1-M04 Mission Brief for Owner review. Do not dispatch Arena or implement SQLite/schema/migrations/Event/Audit behavior before the separate explicit Owner approval.



## 30. WB1-M04 — Mission Brief prepared for Owner review — 2026-12-08

- Mission Brief: `docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md`, Document ID `QF-WB1-M04-001`, v0.1.0 — **DRAFT / OWNER REVIEW REQUIRED / NOT APPROVED / NOT DISPATCHED**.
- Parent execution plan: QF-WB-6-001 v1.0.7 — OWNER APPROVED / ACTIVE; Stage 1 remains IN PROGRESS.
- Scope proposed: local SQLite operational persistence and schema versioning; persisted M03 Job history; fixed non-sensitive Settings; operational append-only Event/Audit Log; interrupted-run recovery; visible fail-closed storage behavior.
- Design preserves Python Core / PySide6 presentation separation, GUI-thread-only SQLite access, stdlib sqlite3, no new dependency, no CISD market-event schema changes, no navigation expansion and no trading capability.
- Acceptance criteria: WB1-M04-AC-001 through AC-022. Proposed exact allowlist: 20 CREATE + 6 MODIFY paths.
- Draft source baseline reviewed: `5f89e836e881698945eae01a59b33fdc2d4933f8`. This SHA is historical for draft review only; a new exact live HEAD must be pinned after any Owner approval and before dispatch.
- No implementation, database schema/migration execution, Arena dispatch, ZIP production, application test, local environment change or `main` change was performed in preparing this Mission Brief.
- Next action: Owner reviews and explicitly accepts or rejects the exact v0.1.0 scope. Suggested approval token: `APPROVED — ACCEPT WB1-M04 MISSION v0.1.0`. After approval, Alice will pin a fresh source SHA and prepare ZIP-only Arena dispatch; no automatic approval or dispatch is inferred.



## 31. WB1-M04 Owner acceptance and ZIP-only dispatch authorization — 2026-12-08

- Owner approval record: `docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_OWNER_APPROVAL_FA.md`, Document ID `QF-WB1-M04-AUTH-001`, v1.0.0.
- Taha explicitly accepted the exact `QF-WB1-M04-001` Mission Brief v0.1.0 with the statement: `APPROVED — ACCEPT WB1-M04 MISSION v0.1.0`. The approved Mission Brief artifact is identified by blob SHA `3a8445a6fde958d41a9ad2906f8b550b69392edb`; its 22 ACs and exact 26-path allowlist are unchanged.
- The live pre-authorization source checkpoint was `0961a02fced20dc37ec8d5a8e34f2beace72db90`; recursive Tree had 242 entries and `truncated=false`. All 20 CREATE paths were absent and all 6 MODIFY paths were present. The diff from the earlier design-review source `5f89e836e881698945eae01a59b33fdc2d4933f8` contains only documentation paths and no Workbench code/test changes.
- Authorization: Alice may perform a final live HEAD/path recheck and prepare the approved sanitized Arena ZIP-only work order. Actual Arena upload/dispatch, Arena ZIP receipt, payload execution, code integration and local database/migration execution must each be evidenced separately.
- No changes to `main`, PR #1/#2, repository visibility/settings/permissions, branch rulesets, broker/MT5/Demo/LIVE authority or Stage-1 completion are implied. Stage 1 remains IN PROGRESS; all seven Capability Domains remain NOT IMPLEMENTED.

## 32. WB1-M04 package review and OpenCode pilot — 2026-12-09

- Canonical M04 approval remains `QF-WB1-M04-001 v0.1.0`; its exact 26-path allowlist and 22 ACs are unchanged.
- Arena packages 005 and 006 are **UNTRUSTED / NOT ACCEPTED / NOT INTEGRATED**. R006 has two report/manifest consistency findings; R007 has been requested but is not yet received. Handoff §88 owns the exact review state.
- Windows parts of AC-007, AC-016 and AC-020 remain NOT EXECUTED. Do not infer completion from Arena Linux/headless test reports.
- OpenCode engineering workflow pilot: `QUANTFORGE_OPENCODE_ENGINEERING_WORKFLOW_PILOT_FA.md`, PROPOSED / NOT APPROVED / NOT ACTIVE. It does not change the approved Arena role or QF-LOC-003/QF-PROD-002.
- Root `AGENTS.md` is the project-local OpenCode instruction entrypoint; it does not itself enforce permissions. Actual agent/config/skill permission setup remains gated on a read-only local OpenCode version/configuration diagnostic.
- Current source checkpoint before this documentation commit: `9e98b80289dcc95ad6f6d850b5795a41c6f59a71` / tree `95a9858342930fbf96579a95db0ed83c1bac7b17`. Re-read live refs before any subsequent writes.


## 33. QF-INT-001 — OpenCode Internet / MT5 / Workbench integrations — 2026-12-09

- Canonical decision: QF-INT-001, Decision Register v1.14.8 — DECIDED TECHNICAL DESIGN / IMPLEMENTATION GATED.
- Canonical execution checklist: `docs/00_CONTROL_CENTER/QUANTFORGE_OPENCODE_EXTERNAL_INTEGRATION_CHECKLIST_FA.md`, QF-OPENCODE-INTEGRATION-001 v0.1.0.
- Technical topology: `docs/00_CONTROL_CENTER/QUANTFORGE_SYSTEM_ARCHITECTURE_FA.md` §24. OpenCode is an optional external developer/operator adapter, not a Workbench runtime dependency.
- Channel design: built-in public websearch/webfetch; `qf-mt5-readonly` local stdio MCP with no account/trade APIs; `qf-workbench` local stdio MCP over bounded Windows IPC to Workbench application services, never direct SQLite/SQL.
- Owner-run diagnostic: OpenCode v2.5.0 and PowerShell 7.7.0 verified; local checkout was clean at `381605d39e64f7f728a113015eb628d689177f9b`; zero MCP servers and zero plugins were found. Effective least-privilege policies are not yet configured or validated.
- DeepSeek V4.1 Flash Free is Owner-reported; active session model identity was not independently verified. Inference is hosted, not local. Do not send secrets/private/account data; no paid fallback or auto-recharge.
- MT5 remains READ_ONLY. `initialize()` launch semantics are a hard design gate; no terminal launch/switch/login. If safe attachment cannot be proven, use explicit export-only.
- Workbench remains Local-first Modular Monolith, GUI-thread SQLite ownership unchanged; no HTTP/TCP, microservice, MCP write tool or AI runtime dependency. Workbench MCP waits until M04 closeout and a separate mission.
- Arena remains the approved ZIP producer. Replacement is NOT APPROVED.
- Actual project config, MCP servers, agents, skills, runtime connections and all validation gates remain NOT IMPLEMENTED / NOT EXECUTED until separately evidenced.


## 34. Owner-approved OpenCode execution route for WB1-M04 — 2026-12-10

- Owner accepted the replacement of Arena ZIP-only engineering production with the constrained local OpenCode workflow for WB1-M04.
- Canonical method record: QF-WB1-M04-EXEC-ADD-001 v1.0.0; Owner Approval Record v1.1.0; Decision Register v1.14.9 / QF-AGENT-009.
- Mission Brief v0.1.0 remains immutable: 22 ACs, 20 CREATE paths and 6 MODIFY paths. No technical scope is expanded.
- OpenCode v2.5.1 roles: qf-planner read-only/default; qf-implementer exact 26-path edit scope; qf-reviewer read-only. Shell/Git writes/MCP/plugins/Skills/external paths/main writes denied.
- Owner-run positive/negative runtime evidence is partial. One permitted edit, one out-of-scope denial, shell denial and one nested path create passed; read-only-agent write denial is INCONCLUSIVE; all 26 paths and higher-priority host policies have not been individually verified.
- Arena R005/R006 remain UNTRUSTED / NOT ACCEPTED / NOT INTEGRATED; R007 is no longer a prerequisite. Any future Arena artifact remains optional and untrusted.
- Four inspected Python interpreters lacked PySide6. Dedicated Workbench Python 3.14.7 / PySide6 6.12.0 environment and fresh full test baseline remain BLOCKED / NOT EXECUTED. M04 implementation has not started.
- Before first source edit: fast-forward local checkout to live HEAD; verify clean tracked state and exact 26-path baseline; establish dedicated venv; pass pip check and fresh Workbench tests; re-inspect OpenCode effective policy.
- Stage 1 remains IN PROGRESS. MT5 READ_ONLY; Demo NOT AUTHORIZED; LIVE DISABLED / LOCKED / NOT AUTHORIZED.

 
## 35. QF-AGENT-010 manual MVP, Local Sync v4 and 2026-12-15 continuity

- Canonical target: QF-AGENT-010 v0.2.1; the Owner-decided controlled one-goal OpenCode engineering-workforce direction remains unchanged.
- Interim MVP: two proposed global files (`qf-orchestrator.md` and `qf-deliver.md`) using human-mediated handoffs. Exact content remains in Session archive `session-ce1756cf-40cb-401e-9408-4571ac749124.md`. The two files are PREPARED / NOT INSTALLED / NOT OPERATIONALLY ACTIVE.
- Local Sync v4: **VERIFIED from the Owner-provided execution report**; local `assistant/direct-development` advanced from `9c7c5a6...` to exact remote `346976d7b76586e2aab28e44f57d4f0505733cf1`; fast-forward-only, 13 incoming tracked paths, no collisions, tracked/index CLEAN, 16 Untracked and 20 Ignored inventories unchanged, exit code 0. Log path: `C:\Users\a\Downloads\QF-Transfer-Logs\QF-AGENT-010-LOCAL-SYNC-v4-20261215-214022.log`. The log itself was not directly mounted in this room.
- Live GitHub at the start of this package: development HEAD `346976d7...`; `main` `2cfe5ce1151132b0f4874fb70b87c3206d8543ca`; PR #2 OPEN / UNMERGED, base main, head development. Keep PR/main unchanged.
- Exact-HEAD Run `49610643730` (#255) FAILED: 104 missing relative targets, 0 invalid anchors, 0 invalid JSON; external inventory and unit tests SKIPPED. Compared with prior Run `49609411760`, all 104 source/destination/resolved findings are identical (0 added, 0 removed).
- CI defect classification: 49 internal-link base errors across archived Session reports, 53 root-relative OpenCode documentation links in the 2026-12-15 archive that need absolute documentation URLs, and 2 false-positive `QSpan<const` targets produced by an empty-label parser-regex match. All intended internal targets were verified present in the exact source Tree. Preserve all history; correct paths only.
- The validator false positive should be fixed in a separate technical commit by requiring a non-empty Markdown link label and adding a regression test. Do not weaken the CI gate.
- QF-AGENT-009 / WB1-M04 remain independent and unchanged: Mission v0.1.0, 22 ACs, exact 26-path allowlist, four recorded config hashes, six unresolved Alice plan-review findings and fresh exact-HEAD baseline gate. No implementation handoff, source edit, migration or schema change before clearance.
- Root Next-Room Prompt v1.22.2 and Current Session Handoff v1.94.0 are the navigation/current-state documents for this checkpoint. AI Start Here remains v1.5.0; no content/version change was needed.


## 36. Repository Quality remediation complete — 2026-12-15

- Current verified source checkpoint: `assistant/direct-development` @ `805793f62230b307748689c7cd9987c49d883ba4`; PR #2 OPEN / UNMERGED against main; `main` unchanged at `2cfe5ce1151132b0f4874fb70b87c3206d8543ca`.
- Documentation/archive remediation: commit `fdfb9c91804389c2578b311f01d2bf12d2f35c2b`; 102 Markdown link destinations corrected across four existing Session archives, with history preserved.
- Parser correction and regression test: commit `805793f62230b307748689c7cd9987c49d883ba4`; exactly the validator and its unit test changed. The parser now rejects empty Markdown labels; CI gate remains intact.
- Exact-SHA Repository Quality Run #259 (`49615354978`) PASS: 145 Markdown; 109 relative targets; 0 missing; 0 invalid anchors; 11 JSON / 0 invalid; 216 unique external URLs in the offline inventory; 20/20 unit tests PASS.
- This is Repository Quality PASS only; it is not Workbench or WB1-M04 runtime/AC validation.
- Owner Local Sync v4 last verified local HEAD 346976d. The live remote at 805793f is two commits ahead; current local parity/status is NOT VERIFIED until a collision-checked fast-forward and inventory read-back.
- QF-AGENT-010 v0.2.1 remains NOT INSTALLED; QF-AGENT-009/WB1-M04 remains CONDITIONALLY BLOCKED by six unresolved Alice review findings and the fresh exact-HEAD baseline gate. Keep the two streams independent.
- Current continuation references: Root Prompt v1.22.3; Current Session Handoff §97.8 v1.95.0; File Catalog §14.43 v0.51.0; AI Start Here v1.5.0 unchanged.


## 37. QF-AGENT-010 — global manual MVP installation and partial acceptance — 2026-12-16

- Canonical workforce document advanced to **v0.2.2**. Exactly two Global files were installed on the Owner's Windows OpenCode profile: `qf-orchestrator.md` and `qf-deliver.md`; their SHA-256 values and the preservation of the four frozen M04 hashes are recorded in Current Session Handoff §97.12.
- The `/qf-deliver` smoke test routed to `qf-orchestrator` in a fresh TUI session. It did not execute a Mission, call a tool or launch a child Agent.
- WF-004A: actual `glob` and `read` calls succeeded; recursive glob returned six README paths, but only the workspace-root README was read.
- WF-004B: Owner-run configuration-level ordered-rule simulation returned 13/13 expected outcomes. This is not runtime enforcement evidence.
- WF-004C: `opencode debug agents` confirmed Agent discovery and `primary` mode. Its JSON result did not expose a `tools` property; no complete tool catalog is inferred.
- Runtime denial tests and negative/unauthorized Mission intake remain NOT EXECUTED. The manual MVP is installed but **NOT YET OPERATIONALLY ACCEPTED**. Automatic delegation remains disabled.
- QF-AGENT-009 / WB1-M04 remains independently gated: Mission v0.1.0, 22 ACs, exact 26-path allowlist, four frozen configuration hashes, Alice's outstanding plan-review findings and fresh exact-HEAD baseline requirements remain unchanged.
- Current Handoff §97.12 is the authoritative 2026-12-16 evidence checkpoint. Root continuation prompt v1.22.4; AI Start Here v1.6.0; File Catalog §14.44.
