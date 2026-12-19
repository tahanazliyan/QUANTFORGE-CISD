# QUANTFORGE — نقشهٔ اجرایی بعدی و مسیر بلوغ محصول

- Document ID: QF-NEXT-EXECUTION-ROADMAP-001
- Version: 0.1.4
- Status: DRAFT / OWNER REVIEW REQUIRED
- Date: 2026-11-28
- Last updated: 2026-12-08
- Project Owner: Taha
- Technical Authority: Alice, CTO / Chief Architect
- Repository: `tahanazliyan/QUANTFORGE-CISD`
- Canonical path: `docs/00_CONTROL_CENTER/QUANTFORGE_NEXT_EXECUTION_ROADMAP_FA.md`
- Upstream authorities: Product Master v0.4.0 (APPROVED BASELINE), Workbench Charter v1.1.3 (APPROVED PRODUCT / TECHNICAL DIRECTION; WB1-M03 MISSION ACCEPTED AND PAYLOAD INTEGRATED; REMAINING CAPABILITY DOMAINS NOT IMPLEMENTED), System Architecture v0.4.0 (TECHNICAL ARCHITECTURE BASELINE; NOT IMPLEMENTED AS A COMPLETE SYSTEM), Company Operating Model v1.4.3 (APPROVED BASELINE), Decision Register v1.14.5 (ACTIVE), Development & Validation Governance §18 / QF-GOV-002, Arena Offline Exchange Protocol v1.1.0 (APPROVED WORKFLOW / IMPLEMENTATION NOT STARTED)
- Companion policy proposal: QF-REPO-002 v0.1.0 — Repository Hygiene Standard (DRAFT / OWNER APPROVAL REQUIRED)

> **وضعیت:** این نقشه، پیشنهاد ترتیب اجرای کارهای بعدی است. تا زمان تأیید مالک، برنامهٔ اجرایی مصوب یا مجوز شروع هیچ مأموریت جدیدی محسوب نمی‌شود.

---

## 1. Current repository baseline — 2026-11-30

این snapshot وضعیت زندهٔ مخزن در زمان بازبینی این نسخه را ثبت می‌کند. این بخش صرفاً baseline مقایسه است و به‌تنهایی هیچ مرحله، مأموریت، Release یا مجوز عملیاتی را فعال نمی‌کند.

- Branch: `assistant/direct-development`
- Source HEAD: `f3b6927f389d0cda6f26b1f9cd7d2c73b091896f`
- Tree: `271ab3c2713b2dbc8f3f3369e05a223e650182b7`; 177 entries / 157 blobs / 20 directories / 3,315,162 bytes; `truncated=false`.
- File inventory by type: 99 Markdown, 11 JSON, 31 Python, 11 PowerShell, 1 YAML, 1 SVG, 2 TXT and `.gitignore`.
- `main`: `2cfe5ce1151132b0f4874fb70b87c3206d8543ca` (unchanged; owner-controlled release baseline).
- Branches observed: `assistant/direct-development`, `main`, and historical `arena/mission-1-foundation`.
- PR #1: OPEN / UNMERGED (`arena/mission-1-foundation` → `main`). PR #2: OPEN / UNMERGED (`assistant/direct-development` → `main`). PR #31: CLOSED / MERGED into `assistant/direct-development`.
- QF-REPO-001: COMPLETE WITH OWNER-ACCEPTED LIMITATION. Effective server-side Branch Protection / Rulesets enforcement remains UNVERIFIED; owner acceptance is not a technical PASS.
- Repository Quality CI on this exact HEAD: Push Run #52 (ID `46436048794`) and existing PR #2 Run #53 (ID `46436063334`) both completed SUCCESS. Push job `141908192388`; PR job `141908241665`.
- Push Run #52 checks: 99 Markdown files; 23 local Markdown/HTML targets; 0 missing targets; 0 invalid anchors; 0 raw HTML href/src targets; 11 JSON files valid; 19 repository-quality unit tests passed. Offline external-resource inventory counted 118 HTTP(S) targets and made no network requests; this does not establish external URL reachability.
- QF-REPO-002 v0.1.0: DRAFT / OWNER APPROVAL REQUIRED.
- This Next Execution Roadmap: v0.1.1; DRAFT / OWNER REVIEW REQUIRED. The version/reference and source-snapshot refresh does not change the proposed execution sequence or approve this Roadmap.
- Workbench executable application and Arena ZIP importer: NOT IMPLEMENTED.
- CISD Strategy Specification: DRAFT / NOT APPROVED.
- MT5: READ_ONLY; Demo: NOT AUTHORIZED; LIVE: DISABLED / LOCKED / NOT AUTHORIZED.
- Before any future execution, re-read the live branch HEAD, source docs, PRs and exact-SHA checks; this snapshot becomes historical after the next commit.

## 2. بخش اول — گام‌های اجرایی با توضیح و مزیت

### گام 0 — تصویب چارچوب نگهداشت و نقشهٔ اجرا

**اقدام:** بازبینی و تصویب یا اصلاح QF-REPO-002 و همین نقشهٔ اجرایی توسط Taha. سپس ثبت تصمیم در Decision Register و افزودن ارجاع آن به AI Start Here و Development Governance.

**چرا:** قانون نگهداشت فقط وقتی قابل الزام است که دامنه، اختیار، استثنا و معیار پذیرش آن روشن و مصوب باشد.

**مزیت:** جلوگیری از تفسیر شخصی قانون، ایجاد مرجع قابل استناد برای Alice و Arena و جلوگیری از تبدیل پیشنهادها به سیاست بدون اجازهٔ مالک.

**خروجی / Gate:** QF-REPO-002 = ACTIVE / APPROVED؛ شناسه و rationale در Decision Register؛ نسخهٔ نهایی roadmap.

### گام 1 — تثبیت Baseline سلامت مخزن

**اقدام:** یک اسکن سلامت سبک و تکرارپذیر از ساختار، نوع فایل‌ها، اسناد canonical، ارجاعات، dependency manifests، مصنوعات ناخواسته، شاخه‌ها، PRها و Checkهای دقیق تهیه شود. File Catalog به آخرین inventory متصل بماند.

**چرا:** بدون baseline نمی‌توان فهمید کیفیت بهتر شده یا فقط تعداد فایل‌ها/ابزارها افزایش یافته است.

**مزیت:** امکان مقایسهٔ روند رشد، شناسایی فایل‌های orphan، اسناد متعارض، dependencyهای بلااستفاده و تولید گزارش قبل/بعد از هر بسته.

**خروجی / Gate:** Repository Health Snapshot با Tree SHA، inventory، findings، severity و وضعیت VERIFIED / UNVERIFIED. این گزارش نباید ادعای امنیت یا runtime testing خارج از scope داشته باشد.

### گام 2 — تبدیل پاکیزگی به کنترل خودکار تدریجی

**اقدام:** کنترل‌های deterministic فعلی حفظ و در صورت نیاز گسترش یابند: لینک/anchor محلی، JSON syntax، تست‌های ابزار مخزن، تشخیص مسیرهای حساس/مصنوعات ناخواسته و بررسی انطباق فایل‌های جدید با taxonomy. کنترل‌های زبان‌محور فقط با وجود کد و ابزار مناسب اضافه شوند.

**چرا:** پاکیزگی دستی در هر رشد جدید قابل اتکا نیست و خطاهای ساده در تکرار انباشته می‌شوند.

**مزیت:** بازخورد سریع، جلوگیری از regression، کاهش هزینهٔ بازبینی دستی و ثبت وضعیت واقعی روی SHA دقیق.

**خروجی / Gate:** CI کم‌وابستگی، deterministic و قابل توضیح؛ false positive پایین؛ Checkهای دقیق PASS. Lint/type/security tools برای Python، PowerShell و MQL5 به‌صورت مرحله‌ای و پس از ارزیابی هزینه/فایده اضافه شوند، نه یک‌باره.

### گام 3 — تثبیت چرخهٔ عمر مستندات و ساختار

**اقدام:** File Catalog و Ownership Matrix مرجع باقی بمانند. اسناد canonical، navigation، evidence و historical از هم تفکیک شوند. اسناد قدیمی فقط با برچسب HISTORICAL/SUPERSEDED و ارجاع به جایگزین مدیریت شوند. پاک‌سازی مسیرها صرفاً بر اساس شواهد ارجاع و مصرف انجام شود.

**چرا:** بخش زیادی از آشفتگی مخزن از تکثیر یک تصمیم در چند فایل یا باقی‌ماندن دستورالعمل‌های قدیمی ناشی می‌شود.

**مزیت:** هر موضوع یک منبع معتبر خواهد داشت؛ جست‌وجو، onboarding، تغییرات آینده و انتقال بین اتاق‌ها ساده‌تر می‌شود.

**خروجی / Gate:** بدون duplicate active source، بدون لینک محلی شکسته، بدون دستور قدیمیِ فعال و بدون حذف تاریخیِ فاقد provenance.

### گام 4 — تکمیل و تصویب CISD Strategy Specification

**اقدام:** قواعد حل‌نشدهٔ CISD به نیازمندی‌های testable تبدیل شوند: تعریف دقیق setup، market structure، IDM، زمان‌بندی، ورود/خروج، invalidation، هزینه/اسپرد، news، timeframe، data assumptions و edge cases. تعارض‌ها با ماتریس تصمیم و مثال‌های مرزی رفع شوند.

**چرا:** Strategy Specification فعلی DRAFT / NOT APPROVED است؛ پیاده‌سازی روی semantics مبهم فقط ابهام را به کد تبدیل می‌کند.

**مزیت:** ایجاد مرجع واحد برای schema، deterministic engine، test fixture و بک‌تست؛ جلوگیری از تغییرات پی‌درپی منطق پس از پیاده‌سازی.

**خروجی / Gate:** Strategy Specification نسخه‌دار، traceable و با تأیید صریح Taha؛ تمام قواعد حیاتی دارای مثال مثبت/منفی و معیار پذیرش باشند.

### گام 5 — تثبیت Contracts، Schemas و Golden Fixtures

**اقدام:** قراردادهای داده و اجرای استراتژی نسخه‌دار شوند: Instrument/Market Data, Strategy Config, Run Manifest, Evidence Manifest, Validation Result و Error/Status Model. برای هر قرارداد fixtureهای مثبت، منفی، مرزی و نسخهٔ ناسازگار تهیه شود.

**چرا:** Workbench و موتور تحقیق باید بر مبنای ورودی/خروجی قطعی و قابل آزمون به هم متصل شوند.

**مزیت:** جلوگیری از اختلاف تفسیر بین Python، PowerShell، MQL5 و Arena؛ امکان validation مستقل و regression test.

**خروجی / Gate:** Schemaهای parse/semantic-valid، fixture suite، versioning و compatibility rules؛ عدم وجود دادهٔ حساس در نمونه‌ها.

### گام 6 — Workbench WB-1: پوسته و مهندسی مخزن/تبادل Arena

**اقدام:** پیاده‌سازی حداقلی Workbench مطابق Charter: shell محلی، Repository Profiles، نمایش وضعیت repo، دریافت ZIP در quarantine، بررسی manifest/hash/path/size/source-base، safe extraction، allowlisted staging، diff review، backup/rollback و evidence manifest. بررسی license و سازگاری PySide6 پیش از توزیع.

**چرا:** این مرحله زیرساخت امن ورود تغییرات، عملیات مخزن و گردش شواهد را فراهم می‌کند، بدون آنکه منطق استراتژی را وارد GUI کند.

**مزیت:** کاهش عملیات دستی پرخطر، جلوگیری از اجرای payload ناشناس، قابلیت تکرار و ممیزی بسته‌های Arena و پایهٔ عملی Workbench.

**خروجی / Gate:** تست‌های مثبت و منفی ZIP، path traversal، duplicate/case collision، hash mismatch، stale source base، dirty worktree، rollback و عدم auto-execution. ادغام فقط روی assistant/direct-development طبق QF-GOV-002؛ هیچ Arena GitHub write یا merge.

### گام 7 — Deterministic Research Core و Data Qualification

**اقدام:** Instrument Registry، source admission، data provenance، کیفیت OHLC/timestamps/gaps/duplicates، calendar/session assumptions و deterministic market/CISD calculations به‌صورت ماژول‌های مستقل پیاده شوند.

**چرا:** خروجی تحقیق فقط به اندازهٔ داده و محاسبات deterministic قابل اعتماد است.

**مزیت:** قابلیت replay، تشخیص خطای داده، کاهش lookahead و امکان مقایسهٔ یکسان میان اجراها.

**خروجی / Gate:** golden fixtures، property/invariant tests، deterministic replay، source/data/config hash و traceable validation report.

### گام 8 — Backtest و Quantitative Evaluation

**اقدام:** موتور backtest با مفروضات صریح spread، commission، slippage، execution constraints و trading sessions ساخته شود؛ سپس walk-forward، out-of-sample، ablation، sensitivity، robustness و stress analysis اجرا شود.

**چرا:** صحت کدنویسی با اثبات مزیت آماری یکی نیست.

**مزیت:** کاهش overfitting، آشکارشدن حساسیت عملکرد به پارامترها و ایجاد شواهد قابل بازتولید برای تصمیم‌های بعدی.

**خروجی / Gate:** داده و نسخهٔ استراتژی pin شده، run manifests، نتایج OOS/robustness و limitations. هیچ ادعای سودآوری بدون شواهد معتبر مطرح نشود.

### گام 9 — MT5 Read-Only Adapter

**اقدام:** اتصال محدود برای دریافت metadata و export دادهٔ مجاز؛ بررسی build، symbol specification، timeframe، timezone، تاریخچه و انطباق داده. مسیر order/trade API در این فاز وجود نداشته باشد.

**چرا:** دادهٔ واقعی پلتفرم باید قبل از هرگونه عملیات اجرایی با مدل داخلی تطبیق یابد.

**مزیت:** کاهش خطاهای تبدیل، اثبات سازگاری data pipeline و حفظ مرز بدون معامله.

**خروجی / Gate:** read-only evidence و data conformance report؛ عدم دسترسی order، position modification یا AutoTrading.

### گام 10 — Signal-only و Shadow، سپس ارزیابی Paper

**اقدام:** ابتدا تولید سیگنال غیر اجرایی، سپس Shadow با reconciliation و journal کامل؛ Paper فقط با پروتکل مستقل و بعد از عبور از Gateهای داده، استراتژی، ریسک و عملیات.

**چرا:** پیش از هر مجوز مالی باید اختلاف بین مدل، داده و محیط اجرا آشکار شود.

**مزیت:** سنجش رفتار در شرایط عملی بدون ارسال سفارش و ساخت تاریخچهٔ ممیزی قابل بررسی.

**خروجی / Gate:** zero order submission، کامل‌بودن missed/skipped/rejected/invalid signals، reconciliation و incident handling؛ Paper نیازمند تصمیم و مجوز جداگانه است.

### گام 11 — Demo و LIVE: Gateهای مستقل مالک

**اقدام:** Demo و LIVE بخشی از تکمیل خودکار نقشه نیستند. هرکدام به ارزیابی محصول، ریسک، امنیت، سرمایه، بروکر، release و مجوز صریح مستقل Taha نیاز دارند.

**چرا:** موفقیت یک مرحله مجوز مرحلهٔ مالی بعدی نیست.

**مزیت:** حفظ human authority و جلوگیری از فعال‌شدن معامله به علت تکمیل فنی یا تنظیم UI.

**خروجی / Gate:** Demo = NOT AUTHORIZED تا تصمیم مستقل؛ LIVE = DISABLED / LOCKED / NOT AUTHORIZED تا تصمیم مستقل و جداگانه.

---

## 3. بخش دوم — نسخهٔ فشرده، فنی و وابستگی‌محور

این نسخه، همان ترتیب بخش اول را به مسیر اجرای کم‌ابهام تبدیل می‌کند:

| ID | Work Package | ورودی لازم | خروجی قابل پذیرش | Gate |
|---|---|---|---|---|
| P0 | **Repository Stewardship** — QF-REPO-002 + baseline + CI hygiene | Owner approval + current repo snapshot | policy baseline, inventory, deterministic quality gates | G0: policy approved; exact-SHA CI pass |
| P1 | **CISD Specification Freeze** | active requirements, unresolved semantics | approved strategy spec, decision traceability, edge-case matrix | G1: Taha approval |
| P2 | **Contract & Fixture Layer** | P1 semantics + architecture boundaries | versioned schemas, golden fixtures, compatibility/error model | G2: schema + fixture suite pass |
| P3 | **Workbench WB-1 / Repository Exchange** | QF-GOV-002, Arena protocol, P0 baseline | desktop shell, repository profiles, quarantine/import, validation, safe sync, rollback, manifests | G3: positive + negative security tests |
| P4 | **Deterministic Core** | P1 + P2 + qualified data | Instrument Registry, data admission, deterministic market/CISD core, replay | G4: invariants + deterministic replay |
| P5 | **Validation & Quant Research** | P4 + pinned datasets/configs | backtest, costs, OOS, walk-forward, ablation, robustness, evidence | G5: reproducible statistical report |
| P6 | **MT5-RO Adapter** | P4/P5 contracts and source qualification | metadata/data export, conformance report | G6: read-only proof; no order API |
| P7 | **Signal / Shadow** | P5 + P6 + risk controls | non-executing signals, reconciliation, journal, incident evidence | G7: zero order submission |
| P8 | **Demo Evaluation** | P7 + separate product/risk/security package | bounded Demo assessment only | G8: explicit Taha authorization |
| P9 | **LIVE Release Assessment** | all prior evidence + independent release/risk/security review | eligibility recommendation and bounded release package | G9: separate explicit owner decision; default LOCKED |

### Critical path

`P0 → P1 → P2 → P4 → P5 → P6 → P7`

`P3` یک مسیر زیرساختی Workbench است که پس از P0 آغاز می‌شود و می‌تواند مستقل از تکمیل semantics دامنه پیش برود؛ اتصال آن به موتور تحقیق از طریق contractهای P2 انجام می‌شود.

`P8` و `P9` با عبور خودکار از Gate قبلی فعال نمی‌شوند و مجوز مستقل می‌خواهند.

## 4. ترتیب پیشنهادی شروع از همین وضعیت

1. بازبینی/تصویب QF-REPO-002 و این Roadmap توسط Taha.
2. اجرای P0 با baseline موجود؛ فقط اصلاح gapهای واقعی، بدون بازآرایی انبوه.
3. شروع P1 برای رفع ابهام CISD و تبدیل قواعد به acceptance tests.
4. پس از تأیید P1، اجرای P2؛ مسیر P3 را با scope محدود Workbench/Repository Exchange تعریف کن.
5. پیش از هر P4، Gateهای P1 و P2 باید PASS باشند.

## 5. کنترل دامنه و توقف

- این Roadmap هیچ مأموریت Arena، تغییر Branch، PR، release، Demo یا LIVE را خودکار مجاز نمی‌کند.
- روش توسعه روزمره همچنان QF-GOV-002 است؛ کار عادی مستقیم روی `assistant/direct-development`.
- `main` owner-controlled باقی می‌ماند؛ PRهای #1 و #2 با این برنامه merge نمی‌شوند.
- Workbench، Arena ZIP importer و CISD runtime/backtest همچنان NOT IMPLEMENTED تا زمان وجود commit و evidence واقعی.
- CISD Strategy تا Gate P1 همچنان DRAFT / NOT APPROVED.
- MT5 READ_ONLY؛ Demo NOT AUTHORIZED؛ LIVE DISABLED / LOCKED / NOT AUTHORIZED.
- در هر Gate، نتیجهٔ ناقص `PARTIAL` یا `BLOCKED` باقی می‌ماند؛ عبور با فرض یا صرفاً ایجاد فایل مجاز نیست.

## 6. منابع و اسناد بالادستی

- Product Master Specification v0.4.0 — APPROVED BASELINE؛ Product Lifecycle and Release Gates §7؛ Product Modes and Operating Boundaries §8.
- Workbench Product Charter v1.1.0 — APPROVED PRODUCT / TECHNICAL DIRECTION؛ seven capability domains §2؛ product lifecycle and implementation status §6.
- System Architecture v0.4.0 — TECHNICAL ARCHITECTURE BASELINE؛ Local-first Modular Monolith §3؛ product/Workbench capability mapping §5؛ module boundaries and dependency contracts §7؛ architecture delivery sequence §17.
- Company Operating Model v1.4.3 — APPROVED BASELINE؛ Workbench delivery roadmap §6؛ QF-GOV-002 direct integration workflow §12؛ Workbench product and architecture direction §14.
- Decision Register v1.14.5 — ACTIVE؛ canonical index of company, Workbench, Arena and architecture decisions.
- Development & Validation Governance — ACTIVE; QF-GOV-002 direct-development rules and routine delivery in §18.
- Arena Offline Workspace & Artifact Exchange Protocol v1.1.0 — APPROVED WORKFLOW / IMPLEMENTATION NOT STARTED؛ end-to-end workflow §2؛ intake/archive security §§4–5؛ staging/promotion §6.
- QF-REPO-001 Acceptance Report and EV-09 Owner Disposition — evidence for COMPLETE WITH OWNER-ACCEPTED LIMITATION; effective Branch Protection / Rulesets enforcement remains UNVERIFIED.
- QF-REPO-002 v0.1.0 — DRAFT / OWNER APPROVAL REQUIRED; supplementary repository-hygiene proposal, not an active policy.

## 7. تاریخچه

| Version | Date | Change |
|---|---|---|
| 0.1.0 | 2026-11-28 | ایجاد نخستین نسخهٔ دو بخشی: نقشهٔ اجرایی تشریحی و مسیر فنی فشرده/وابستگی‌محور. |
| 0.1.1 | 2026-11-30 | همگام‌سازی نسخه و وضعیت اسناد بالادستی؛ جایگزینی Snapshot قدیمی با baseline زنده و شواهد exact-SHA؛ ترتیب مراحل، معیارهای پذیرش و Gateها بدون تغییر باقی ماندند. |

## 8. Workbench execution status note — 2026-12-02 (factual; does not activate this Roadmap)

- WB1-M01 Foundation Shell: **ACCEPTED**. Package 003 contains 17 create-only payload files; archive SHA-256: `a9fd9cabfd18c25831f526f5f18913f8d33e6a8894e4bb373fb52c6e7462d150`.
- Arena's AC-010 remains NOT EXECUTED; separate Project Owner Windows GUI evidence closes that criterion for Mission acceptance.
- QF-WB-6 Stage 1 remains IN PROGRESS; WB1-M02 is NEXT PLANNED / NOT STARTED. The Arena ZIP importer and seven capability-domain feature implementations remain NOT IMPLEMENTED.
- This factual update does not approve, activate or replace this Roadmap. Its status remains **DRAFT / OWNER REVIEW REQUIRED**; QF-WB-6 remains the separate owner-approved build plan.

| 0.1.2 | 2026-12-02 | ثبت وضعیت واقعی پذیرش WB1-M01 و باقی‌ماندن Stage 1 در حال اجرا؛ سند همچنان Draft و نیازمند بررسی مالک است. |


## 9. WB1-M03 factual closeout — 2026-12-08 (pre-integration acceptance checkpoint; see §10 for later integration state)

- WB1-M03 Job Center & In-Memory Job Lifecycle: **OWNER ACCEPTED / MISSION CLOSED** by Taha's explicit decision `APPROVED — ACCEPT WB1-M03 MISSION`.
- AC-016: **VERIFIED / PASS**. Windows 10 Build 19045 x64; Python 3.14.7; PySide6/Qt 6.12.0; pip check exit 0; full unittest suite 205/205 exit 0; real GUI exit 0; manual Run diagnostics click confirmed; Job State PASSED; Runtime Health HEALTHY.
- R2-TESTFIX package: `QF-ARENA-PKG-WB1-M03-001-R2-TESTFIX.zip`; SHA-256 `49cd014d0433d789bcd49d42fe4e6dde6d635a7229aa4738bbf748657b83bab3`. Alice independently reviewed the FIX1 evidence bundle and both screenshot files.
- The Mission is accepted, but the ten-path R2 payload is **NOT YET INTEGRATED** into `assistant/direct-development`. Integration, exact-SHA read-back and Repository Quality CI remain a separate pending engineering action. `main` is unchanged.
- QF-WB-6 Stage 1 remains IN PROGRESS; WB1-M04 remains NOT STARTED; seven capability domains remain NOT IMPLEMENTED; PySide6 distribution/license review remains OPEN. MT5 READ_ONLY; Demo NOT AUTHORIZED; LIVE DISABLED / LOCKED / NOT AUTHORIZED.
- This note records the Owner-acceptance facts at the pre-integration checkpoint; §10 records the subsequent successful payload integration. Roadmap status remains **DRAFT / OWNER REVIEW REQUIRED** and no new Mission is activated.

| Version | Date | Change |
|---|---|---|
| 0.1.3 | 2026-12-08 | Record factual WB1-M03 Owner acceptance and AC-016 verification; explicitly preserve pending payload integration and Draft / Owner Review status. |

## 10. WB1-M03 integration checkpoint — 2026-12-08 (factual update only; does not activate this Roadmap)

- WB1-M03 Job Center & In-Memory Job Lifecycle: **OWNER ACCEPTED / MISSION CLOSED**; AC-016 **VERIFIED / PASS**.
- The exact ten-path R2-TESTFIX payload is integrated on `assistant/direct-development` in commit [`eaa70e7abe3d942e7317561f0cc1d5f671fb2d53`](https://github.com/tahanazliyan/QUANTFORGE-CISD/commit/eaa70e7abe3d942e7317561f0cc1d5f671fb2d53); parent `b128c913896d5c98ed1468e54ecc52a1cf170280`; exactly 7 CREATE + 3 MODIFY paths.
- Package SHA-256: `49cd014d0433d789bcd49d42fe4e6dde6d635a7229aa4738bbf748657b83bab3`. The Windows full suite passed 205/205 before commit; runtime was Python 3.14.7 x64 / PySide6 6.12.0 / Qt 6.12.0.
- GitHub push/read-back matched the exact integration SHA. Repository Quality push run #155 and PR check both completed SUCCESS ([push](https://github.com/tahanazliyan/QUANTFORGE-CISD/actions/runs/48069369385); [PR check](https://github.com/tahanazliyan/QUANTFORGE-CISD/actions/runs/48069382760)).
- `main` remains unchanged at `2cfe5ce1151132b0f4874fb70b87c3206d8543ca`. No release, merge to `main`, M04 activation or trading authorization is implied.
- Stage 1 remains IN PROGRESS; WB1-M04 remains NOT STARTED; seven capability domains remain NOT IMPLEMENTED; PySide6 distribution/license review remains OPEN. MT5 READ_ONLY; Demo NOT AUTHORIZED; LIVE DISABLED / LOCKED / NOT AUTHORIZED.
- Roadmap remains **DRAFT / OWNER REVIEW REQUIRED**. This factual update does not approve or activate the Roadmap or authorize a new Mission.

| Version | Date | Change |
|---|---|---|
| 0.1.4 | 2026-12-08 | Record exact-scope WB1-M03 integration, remote read-back and exact-SHA Repository Quality CI success; keep the Roadmap Draft and preserve all Stage 1/product/trading gates. |
