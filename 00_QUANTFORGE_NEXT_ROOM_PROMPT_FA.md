# QUANTFORGE — پرامپت حرفه‌ای انتقال و ادامه در اتاق جدید

- Document ID: QF-NEXT-ROOM-PROMPT-001
- Version: 1.22.4
- Status: ACTIVE NAVIGATION / CONTINUATION PROMPT
- Updated: 2026-12-16
- Repository: `tahanazliyan/QUANTFORGE-CISD`
- Default / release branch: `main`
- Routine development branch: `assistant/direct-development`
- Snapshot SHA (parent source checkpoint before this 2026-12-16 documentation synchronization; re-read live before work): `a303e16e3700466a793dc03d302b089406d8109a`

> **قاعدهٔ مرجعیت:** این پرامپت فقط بستهٔ انتقال و نقطهٔ شروع است. اسناد Canonical و وضعیت زندهٔ GitHub بر هر متن این فایل مقدم‌اند. SHAها و نتایج CI در این سند snapshot هستند؛ پیش از هر تغییر باید وضعیت زنده دوباره خوانده شود.


 
## 0. وضعیت جاری انتقال — 2026-12-15 (پس از CI PASS روی Exact HEAD)

این Overlay وضعیت زنده در آغاز این بستهٔ مستنداتی را ثبت می‌کند. SHA این سند self-reference نیست؛ پس از انتشار، Ref زنده را دوباره بخوان.

- Repository: `tahanazliyan/QUANTFORGE-CISD`، PUBLIC.
- Parent source HEAD before this documentation synchronization: `assistant/direct-development` @ `a303e16e3700466a793dc03d302b089406d8109a`; parent Tree `61688094339f7dc33b2c715b7695a90c8e52bb0d`, 276 entries, `truncated=false`.
- The post-synchronization development HEAD must be fetched live. Do not treat the parent SHA above as the new HEAD.
- `main`, PR #1 and PR #2 remain owner-controlled; fetch their current live states before any action. Do not merge/close/retarget or change main without Taha's explicit instruction.
- Last Owner-reported Local Sync v7 result: local `assistant/direct-development` @ `bcbeee73977abf524b0519c3c2a38fdd15df2ba9`, clean tracked/index, file-level untracked/ignored inventories preserved at 16/20, exit 0. The branch subsequently advanced through Handoff documentation to `a303e16...`; current local/remote parity is therefore NOT VERIFIED. Do not re-sync without the existing guarded collision checks.
- OpenCode binary: `C:\\Users\\a\\.opencode\\bin\\opencode.exe`; user-reported CLI `v2.5.1`; SHA-256 `D0861603553B7C5D247C7ADE3B012CFADA9214FD3D12B48DC43C64299E33B049`; Authenticode signature previously reported Valid. Refresh only if binary state changes.
- QF-AGENT-010 canonical document v0.2.2: exactly two Global files installed. `qf-orchestrator.md` SHA-256 `332E265A1F56583E8A8D2F8440B726D67C86ED977AC8495BF80A12022D0EFEE9`; `qf-deliver.md` SHA-256 `67643E023E95C61006E9C7C0711E23FCE2C43B189AC66DD9EBC9B94B61638B22`.
- QF-AGENT-010 initial acceptance: slash-command routing PASS; WF-004A read/glob positive PASS; WF-004B PowerShell configuration matrix 13/13 PASS (simulation only); WF-004C `debug agents` discovery PASS. The debug output did not expose a `tools` property. Runtime-denial and negative Mission-intake tests remain NOT EXECUTED; automatic child-agent delegation remains DISABLED.
- Four frozen M04 project configuration hashes were reported unchanged by installation: project `opencode.jsonc`, `qf-planner.md`, `qf-implementer.md`, `qf-reviewer.md`. No project config, Mission scope or M04 file was changed by this two-file install.
- QF-AGENT-009 / WB1-M04 remains separate: Mission v0.1.0, 22 ACs, exact 26-path allowlist; Alice's six plan-review findings and fresh exact-HEAD baseline gate must clear before implementation. No Source Edit, migration, Schema change or AC PASS is implied.
- WF-005 Windows automation and WF-006 public research remain deferred; WF-007 MT5/Workbench adapters gated under QF-INT-001; WF-008 evidence workflow and WF-009 final review/Owner acceptance remain open.
- MT5 READ_ONLY; Signal-only/Shadow sends no orders; Demo NOT AUTHORIZED; LIVE DISABLED / LOCKED / NOT AUTHORIZED.



## 1. مأموریت اتاق جدید


ادامهٔ QUANTFORGE را با حفظ Governance، معماری مصوب، شواهد، مرزهای عملیاتی و تداوم دانش انجام بده. اتاق جدید باید ابتدا وضعیت واقعی را بازیابی کند، سپس با استفاده از اسناد Canonical و اختیارات تفویض‌شده، کار بعدی را به‌صورت محدود و قابل اعتبارسنجی پیش ببرد.

**هیچ‌یک از مراحل قبلی را دوباره از ابتدا اجرا نکن** مگر شواهد زنده تناقض یا شکست تازه‌ای نشان دهند:
- Stage انتقال ۱ — بررسی مخزن: COMPLETE.
- Stage انتقال ۲ — اصلاح تناقض‌ها، همگام‌سازی اسناد و Integration دقیق WB1-M03: COMPLETE.
- Stage انتقال ۳ — این پرامپت، بستهٔ انتقال و Boot Sequence: آماده و ثبت‌شده در این نسخه.

## 2. Boot Sequence اجباری

پیش از هر تصمیم، اجرا یا تغییر فنی:

1. `docs/00_CONTROL_CENTER/AI_START_HERE_AND_OPERATING_PROTOCOL_FA.md` را کامل بخوان؛ این سند ACTIVE / MANDATORY است.
2. `docs/00_CONTROL_CENTER/QUANTFORGE_CISD_PROJECT_KNOWLEDGE_INDEX_FA.md` را بخوان؛ مرجع راه‌یابی و اولویت اسناد است.
3. `docs/00_CONTROL_CENTER/QUANTFORGE_CISD_CURRENT_SESSION_HANDOFF_FA.md` را بخوان؛ §97.12 مرجع شواهد نصب و آزمون‌های اولیه QF-AGENT-010 در 2026-12-16 است؛ §§97.10–97.11 چک‌پوینت‌های پیش از نصب‌اند و باید تاریخی تفسیر شوند.
4. GitHub را زنده بررسی کن: Repository metadata/visibility، تمام branch refs، آخرین Commitها، recursive Tree با `truncated=false`، PR #1/#2 و Actions مربوط به HEAD جاری. هیچ SHA تاریخی را به‌عنوان HEAD فعلی فرض نکن.
5. این اسناد Canonical را بخوان:
   - QF-AGENT-010 Controlled Autonomous Engineering Workforce v0.2.2 (two-file manual MVP installed; initial checks pass; runtime denial/operational acceptance pending).
   - Product Master Specification.
   - Workbench Product Charter.
   - System Architecture.
   - Company Operating Model & Local Evidence Pipeline.
   - Decision Register.
   - WB1-M04 Execution Method Addendum و Owner Approval Record v1.2.0.
   - OpenCode Engineering Workflow و Decision Register QF-AGENT-009.
   - Arena Offline Workspace & Artifact Exchange Protocol فقط در صورت بررسی ZIP ورودی/تاریخی.
   - Development & Validation Governance، به‌ویژه QF-GOV-002.
6. برای کار Workbench، Six-Stage Build Plan، Mission Brief فعال و closeoutهای مربوط را بخوان.
7. فقط اسناد Strategy، Schema، Requirements و Validation مرتبط با کار بعدی را باز کن؛ اسناد نامرتبط را بی‌دلیل بارگذاری نکن.
8. نبودن فایل یا مدرک را صریح اعلام کن؛ از عنوان، حافظه یا خلاصه برای ساختن محتوای ندیده استفاده نکن.

## 3. نقش‌ها و حدود اختیار

- **Taha — Project Owner / Product Owner / Final Authority:** مالک جهت محصول، دامنه، اولویت‌های کسب‌وکار، سرمایه و ریسک؛ تأیید نهایی Missionهای Owner-reserved؛ مجوز Merge/Release به `main`؛ مجوزهای Broker، Demo و LIVE؛ و تغییرات مهم امنیتی/دسترسی.
- **Alice — CTO / Chief Architect / Delegated Technical Authority:** مسئول معماری، تصمیم‌های فنی تفویض‌شده، طراحی Mission، پیاده‌سازی عادی، تست، Review فنی مستقل، Integration مستقیم روی شاخهٔ توسعه و نگهداری اسناد Canonical تحت QF-GOV-002. برای هر تغییر فنی عادی، تأیید موردی Owner لازم نیست؛ اما اختیارات محفوظ Owner قابل واگذاری ضمنی نیستند.
- **OpenCode — local bounded engineering interface:** برای WB1-M04 به‌صورت Owner-approved و فقط با qf-planner (read-only)، qf-implementer (فقط ۲۶ مسیر Mission) و qf-reviewer (read-only) مجاز است. Shell، Git writes، GitHub credential، MCP، plugins، Skills، external paths، commit، push، PR، merge و main write ممنوع‌اند. Alice معماری، Review مستقل، تست و Commit را انجام می‌دهد.
- **Arena Workspace:** دیگر مجری فعال مهندسی M04 نیست. بسته‌های 005/006 همچنان untrusted و ادغام‌نشده‌اند؛ Revision 007 پیش‌نیاز نیست. هر ورودی Arena در آینده اختیاری و untrusted است و باید قرنطینه/بازبینی شود.

## 4. Governance و قواعد Git

- مخزن Canonical: `tahanazliyan/QUANTFORGE-CISD`؛ مالک پروژه در 2026-12-08 وضعیت **PUBLIC** همین مخزن Canonical را صریحاً تأیید کرد؛ این تصمیم در QF-FIN-001 نسخه‌دار ثبت شده و فقط به همین مخزن محدود است. وضعیت زنده را هنگام Boot دوباره بررسی کن.
- توسعهٔ عادی فقط روی `assistant/direct-development` و طبق QF-GOV-002 انجام می‌شود.
- Branch مخصوص Task و PR عادی ایجاد نکن. تغییرات عادی را با Commit منسجم مستقیم روی شاخهٔ توسعه ثبت کن.
- `main` شاخهٔ Release و تحت کنترل Owner است. بدون دستور صریح Taha آن را تغییر نده، Merge نکن، Release نکن و روی آن Push نکن.
- هیچ Force Push، Reset مخرب، حذف فایل تاریخی، حذف PR یا تغییر Settings/Permissions/Rulesets بدون اختیار صریح Owner انجام نده.
- PR #1 و PR #2 در آخرین بررسی زنده OPEN / UNMERGED بودند و هر دو به `main` هدف می‌گیرند. آن‌ها را بدون تصمیم صریح Owner تغییر، Approve، Close یا Merge نکن.
- سه Branch در آخرین بررسی وجود داشتند: `assistant/direct-development`، `main` و `arena/mission-1-foundation` (تاریخی). Branch inventory را دوباره بخوان.
- GitHub branch API برای branchها `protected=false` گزارش می‌کند؛ **effective Rulesets enforcement همچنان UNVERIFIED** است. QF-REPO-001 با تصمیم Owner «AC-010 OWNER-DISPOSITION: ACCEPTED WITH LIMITATION» بسته شده؛ این وضعیت را Technical PASS معرفی نکن.
- هر ادعای PASS باید به Commit SHA، گزارش، Test output، Action run یا Evidence دقیق متصل باشد. برنامه‌ریزی و وجود فایل معادل اجرای تست نیست.

## 5. آخرین خط مبنای زندهٔ مخزن — snapshot پیش از همگام‌سازی 2026-12-10

| مورد | مقدار ثبت‌شده |
|---|---|
| Repository visibility | PUBLIC |
| Default / release branch | `main` |
| `assistant/direct-development` HEAD پس از Safe Fast-forward و Baseline محلی | `751da2128562deb71ef1aab3e3cb66a9d0dc896b` (parent of this documentation-only update) |
| `main` HEAD | `2cfe5ce1151132b0f4874fb70b87c3206d8543ca` |
| Tree کامل در Baseline زنده | 248 entries؛ `truncated=false` |
| Branch inventory | 3 branches |
| PR #1 / #2 | OPEN / UNMERGED |
| CI روی parent baseline `751da212…` | Push Run #197 SUCCESS؛ PR Check Run #198 SUCCESS |

### Commitهای مهم M03

- Integration commit: [`eaa70e7abe3d942e7317561f0cc1d5f671fb2d53`](https://github.com/tahanazliyan/QUANTFORGE-CISD/commit/eaa70e7abe3d942e7317561f0cc1d5f671fb2d53)، Parent: `b128c913896d5c98ed1468e54ecc52a1cf170280`.
- این Commit دقیقاً ۱۰ مسیر Mission را شامل می‌شود: ۷ CREATE و ۳ MODIFY؛ هیچ فایل نامرتبطی در آن نیست.
- دو Commit همگام‌سازی اسناد پس از Integration:
  - `4dc0448db3cc39f860ee2292d24966506343fa4d` — همگام‌سازی اصلی اسناد و closeout.
  - `331cc5e0a5be163d6c107ab7845ceb807067d3d2` — اصلاح نهایی README و Roadmap.
- آخرین Repository Quality روی SHA فعلی:
  - [Push Run #173 — SUCCESS](https://github.com/tahanazliyan/QUANTFORGE-CISD/actions/runs/48100620230)
  - [PR Check #174 — SUCCESS](https://github.com/tahanazliyan/QUANTFORGE-CISD/actions/runs/48100641470)
- CI Integration M03 روی SHA خود Integration نیز موفق بود:
  - [Push Run #155 — SUCCESS](https://github.com/tahanazliyan/QUANTFORGE-CISD/actions/runs/48069369385)
  - [PR Check #156 — SUCCESS](https://github.com/tahanazliyan/QUANTFORGE-CISD/actions/runs/48069382760)

## 6. Workbench — معماری و وضعیت جاری

Workbench یک **Local-first Modular Monolith** با Python Core و PySide6 Widgets است. MQL5 adapter، PowerShell 7، SQLite و versioned filesystem artifacts اجزای مسیر فنی محصول‌اند؛ پیاده‌سازی هر قابلیت باید با شواهد همان قابلیت اثبات شود.

هفت Capability Domain مصوب:
1. Engineering & Repository Management
2. Product Intake & Warehouse
3. Quantitative Research
4. Strategy Development & Validation
5. MT5 Operations
6. Evidence, Audit & Journal
7. Arena Workspace & Artifact Exchange

**Job Center یک Control Plane میان‌بخشی است، نه Capability Domain هشتم.**

### QF-WB-6 / Stage 1

- QF-WB-6-001 v1.0.8: OWNER APPROVED / ACTIVE EXECUTION PLAN.
- Stage 1: **IN PROGRESS**؛ هیچ Stage Exit یا تکمیل Stage ادعا نشده است.
- WB1-M01 Foundation Shell: ACCEPTED / INTEGRATED.
- WB1-M02 Dashboard & System Status / Local Runtime Diagnostics: ACCEPTED / INTEGRATED.
- WB1-M03 Job Center & In-Memory Job Lifecycle: **OWNER ACCEPTED / MISSION CLOSED / PAYLOAD INTEGRATED**.
- WB1-M04: Mission Brief v0.1.0 **OWNER APPROVED**؛ Arena revisions 005 و 006 دریافت شده‌اند اما هر دو **UNTRUSTED / NOT ACCEPTED / NOT INTEGRATED** هستند. Revision 006 دو Finding اسنادی باز دارد؛ Revision 007 درخواست شده و هنوز دریافت نشده است. AC-007، AC-016 و AC-020 بخش‌های Windows همچنان NOT EXECUTED هستند.
- هفت قابلیت دامنه‌ای Workbench هنوز NOT IMPLEMENTED هستند؛ Arena ZIP importer، quarantine intake و GUI package workflow نیز NOT IMPLEMENTED هستند.

## 7. مرجع و شواهد M03

- Owner decision: `APPROVED — ACCEPT WB1-M03 MISSION`.
- Mission Brief: `docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_03_FA.md`، نسخهٔ 1.0.3؛ §17 پذیرش Owner و §18 Integration را ثبت می‌کنند.
- R2 package: `QF-ARENA-PKG-WB1-M03-001-R2-TESTFIX.zip`.
- R2 SHA-256: `49cd014d0433d789bcd49d42fe4e6dde6d635a7229aa4738bbf748657b83bab3`.
- AC-016: VERIFIED / PASS؛ Windows 10 Build 19045 x64، Python 3.14.7، PySide6/Qt 6.12.0، pip check exit 0، 205/205 tests exit 0، GUI exit 0، یک کلیک دستی Run diagnostics، Job State = PASSED و Runtime Health = HEALTHY.
- Evidence FIX1 bundle به‌طور مستقل دریافت و بررسی شد؛ هر دو screenshot اصلی hash-checked و visually reviewed شدند.
- R2 تنها تست scrollbar را mode-aware کرد؛ هیچ runtime source یا dependency در خود R2 تغییر نکرد.
- Integration commit `eaa70e7abe3d942e7317561f0cc1d5f671fb2d53` دقیقاً ۱۰ فایل Mission را وارد شاخهٔ توسعه کرد؛ Windows test 205/205 و exact-SHA Repository Quality CI موفق بودند.

## 8. محدودیت‌های محصول و عملیات

- CISD Strategy Specification: DRAFT / NOT APPROVED، مگر اینکه سند Canonical زنده خلاف آن را نشان دهد.
- MT5: READ_ONLY.
- Signal-only و Shadow سفارش ارسال نمی‌کنند.
- Paper simulation با Broker Demo یکسان نیست.
- Demo: NOT AUTHORIZED.
- LIVE: DISABLED / LOCKED / NOT AUTHORIZED.
- موفقیت Build، Test، Backtest یا Workbench GUI به‌تنهایی مجوز Demo یا LIVE نیست.
- PySide6 distribution/license review: OPEN؛ نصب محلی، مجوز Redistribute ایجاد نمی‌کند.
- Arena ZIP importer و workflow قرنطینهٔ داخل Workbench: NOT IMPLEMENTED.
- OpenHands / WSL / Docker runtime evaluation: RETIRED؛ بدون تصمیم جدید آن را احیا نکن.
- QF-REPO-002 و Next Execution Roadmap v0.1.4: DRAFT / OWNER REVIEW REQUIRED؛ آن‌ها را Policy مصوب یا Mission Authorization تلقی نکن.

## 9. محیط محلی Windows و حفاظت از فایل‌ها

آخرین محیط Python پایدار گزارش‌شده توسط Owner:

```text
%LOCALAPPDATA%\QUANTFORGE\Environments\WB1-M03-PY314\Scripts\python.exe
Python 3.14.7 x64
PySide6 6.12.0
Qt 6.12.0
pip check: PASS
```

Local repository path گزارش‌شده:
```text
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD
```

- در Working Copy کاربر، ۱۴ فایل Untracked مربوط به `Arena/incoming/WB1-M02/QF-ARENA-PKG-WB1-M02-001/` با SHA-256 مشخص حفظ شده‌اند. آن‌ها را حذف، Stage یا Commit نکن مگر مأموریت مستقل و اختیار صریح وجود داشته باشد.
- ۲۳ فایل Python `.pyc` تولیدشده در اجرای تست، به Backup قابل‌بازگشت خارج از Repository منتقل شده و Hash/Size آن‌ها بررسی شده است؛ Backup را بی‌دلیل حذف یا Restore نکن.
- مسیرهای محلی صرفاً snapshot گزارش‌شده‌اند؛ دستیار به filesystem محلی Owner دسترسی مستقیم ندارد. برای عملیات محلی، اسکریپت PowerShell با گزارش، حفظ Exit Code و Clipboard تحویل بده؛ PASS فقط پس از نتیجهٔ واقعی اعلام شود.

## 10. WB1-M04 و OpenCode — وضعیت جاری 2026-12-10

### WB1-M04 — Mission فنی ثابت

- Mission Brief QF-WB1-M04-001 v0.1.0 و Owner approval اولیه VERIFIED هستند.
- ۲۲ AC و دقیقاً ۲۶ مسیر مجاز (۲۰ CREATE + ۶ MODIFY) تغییر نکرده‌اند. در Remote Tree مربوط به parent SHA `751da2128562deb71ef1aab3e3cb66a9d0dc896b` و در Baseline محلی، تمام ۲۰ CREATE غایب و تمام ۶ MODIFY حاضر بودند.
- Addendum QF-WB1-M04-EXEC-ADD-001 v1.0.0 و Owner Approval Record v1.1.0 روش اجرا را به OpenCode محلی تغییر داده‌اند.
- Arena R005/R006 همچنان UNTRUSTED / NOT ACCEPTED / NOT INTEGRATED هستند؛ R007 دیگر پیش‌نیاز نیست. هیچ payload Arena را اجرا، import، apply یا integrate نکن.
- M04 source implementation، SQLite migration و تمام ACهای runtime هنوز NOT STARTED / NOT EXECUTED هستند.

### OpenCode — وضعیت محلی گزارش‌شده و مرز اجرا

- نسخهٔ OpenCode: 2.5.1، طبق گزارش Owner-run.
- Agentها: qf-planner (read-only/default)، qf-implementer (edit فقط روی ۲۶ مسیر)، qf-reviewer (read-only).
- گزارش config apply موفق؛ hashهای چهار فایل محلی در Handoff §91 و OpenCode Engineering Workflow v0.3.0 ثبت شده‌اند. این فایل‌ها untracked محلی‌اند؛ هرگز Stage یا Commit نکن.
- Runtime probes: مجاز edit PASS؛ خارج Allowlist DENY PASS؛ shell DENY PASS؛ nested path create PASS. Read-only-agent write probe INCONCLUSIVE است؛ همه ۲۶ مسیر یا host/system enforcement به‌صورت جداگانه تست نشده‌اند.
- No shell, Git writes, GitHub credentials, MCP, plugins, Skills, external paths, commit, push, PR, merge, ref mutation, settings changes or main writes.
- Inference مدل گزارش‌شده Hosted/OpenCode Console است، نه Local. هیچ paid fallback یا billing مجاز نیست.

### Baseline / blocker / next action

- Dedicated Workbench environment: **VERIFIED / PASS** at `%LOCALAPPDATA%\QUANTFORGE-CISD\workbench-venv` using Python 3.14.7 x64, PySide6 6.12.0, Qt 6.12.0 and SQLite 3.50.4; `pip check` clean.
- Previous pre-implementation baseline at exact parent HEAD `751da2128562deb71ef1aab3e3cb66a9d0dc896b`: **PASS**, Workbench 205/205 + Repository Quality 19/19 = 224/224, all exits 0. It is historical evidence for that SHA, not a re-run at the current publication HEAD.
- Current live development HEAD before this documentation-only review update: `3eeb4d780ff8a4525a6974151d5a27607c04bfcd`. Re-run Baseline v2 at the exact live HEAD before the first source edit.
- qf-planner has completed its READ-ONLY plan; the report is published under `docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-11/`. Alice's review is **CONDITIONAL / NOT APPROVED FOR IMPLEMENTATION** until the migration literal validator, M03/schema alignment, initial PREPARED failure state, storage vocabulary and diagnostics codec dependency are clarified.
- qf-implementer remains disabled for this plan. No source edit, SQLite migration or M04 AC acceptance has occurred. The exact 22 AC / 26-path scope remains unchanged.
- qf-planner follow-up should revise the design only; no source edits, tests, migration, shell or Git operations. Alice then reviews the corrected plan before any implementation.
- PySide6 distribution/license review remains OPEN. Stage 1 IN PROGRESS.

## 11. الگوی کار و گزارش‌دهی

- با Taha به فارسی روشن و فنی گفتگو کن؛ نام مسیرها، APIها، کد و اصطلاحات دقیق را به انگلیسی نگه دار.
- وضعیت‌ها را با واژگان مشخص گزارش کن: VERIFIED، HISTORICAL، UNVERIFIED، BLOCKED، APPROVED، NOT APPROVED، PASS، FAIL، NOT EXECUTED.
- میان Owner-reported evidence، Arena-reported evidence و Alice independently verified evidence تمایز بگذار.
- در هر تغییر، پیش‌شرط‌ها، Allowlist، Parent SHA، فایل‌های staged، Commit SHA، Push read-back و CI دقیق همان SHA را بررسی کن.
- فایل‌های تاریخی و Untracked خارج از Scope را حفظ کن.
- پس از هر تغییر بااهمیت، اسناد Canonical و Handoff را همگام کن؛ ولی Roadmap یا Mission جدید را بدون Owner Approval فعال نکن.
- این پرامپت Navigation است؛ در تعارض، Governance و سند Canonical مربوطه مقدم‌اند.

## 12. OpenCode M04 execution — 2026-12-10

OpenCode v2.5.1 is Owner-reported and its project configuration/runtime probes have been reported. QF-AGENT-009 authorizes it as the bounded local engineering interface for WB1-M04 only. This is not permission to enable broader tools or integrations. Follow the exact 26-path Mission allowlist, keep Shell/Git writes/MCP/plugins/Skills/external paths denied, and require a fresh exact-HEAD Workbench baseline before the first source edit. The baseline at parent SHA 751da212... passed 224/224 existing-source and repository-quality tests; see Handoff §95. Alice owns plan review, validation and all Git commits.

## 13. Latest canonical continuity checkpoint — 2026-12-11

- Current Session Handoff: v1.91.0, §96. Root continuation prompt: v1.21.5.
- Current development parent before this documentation-only review update: `3eeb4d780ff8a4525a6974151d5a27607c04bfcd`; complete Tree 252 entries (212 blobs + 40 trees), `truncated=false`. Re-read the live branch after this update before local work.
- Owner-run Safe Fast-forward and Session publication: **PASS**. Publication commit `3eeb4d7...` contains exactly two Markdown files: the 11,213-line qf-planner session export and the OpenCode efficiency backlog. Both file SHA-256 values are recorded in Handoff §96.
- Exact-SHA Repository Quality Push Run `48740114613` and PR Check Run `48740123527` both SUCCESS on the publication commit. `main` remained `2cfe5ce1151132b0f4874fb70b87c3206d8543ca`.
- Alice reviewed the final Planner report against Mission v0.1.0 and existing M03 source. Disposition: **CONDITIONAL / NOT APPROVED FOR IMPLEMENTATION** until the DDL constant-validator, schema/M03 state-shape, initial PREPARED persistence failure, storage vocabulary and diagnostics codec dependency findings are addressed.
- The Planner plan maps all 22 ACs to implementation/test files and confines changes to the exact 26 Mission paths; it is read-only planning, not AC acceptance or test evidence.
- Previous Workbench baseline PASS at `751da212...`: 205/205 Workbench + 19/19 Repository Quality = 224/224. It must be re-run at the exact current live HEAD before the first source edit.
- OpenCode v2.5.1 remains authorized only for bounded WB1-M04. qf-planner/qf-reviewer read-only; qf-implementer exact 26 paths only; four local OpenCode configuration files remain untracked and must not be committed. No MCP/plugins/Skills/external integration or Git writes by OpenCode.
- Next: synchronize local checkout to this review commit, run a qf-planner read-only correction pass, then Alice independently re-review. Do not enable qf-implementer before Alice reports approval. Mission scope stays 22 AC / 26 paths; M04 NOT STARTED.

## 14. OpenCode external integrations — QF-INT-001 — 2026-12-09

- Read `docs/00_CONTROL_CENTER/QUANTFORGE_OPENCODE_EXTERNAL_INTEGRATION_CHECKLIST_FA.md` before any Internet/MCP/MT5/Workbench integration activity.
- Decision: QF-INT-001 remains DECIDED TECHNICAL DESIGN / IMPLEMENTATION GATED and is separate from QF-AGENT-009. OpenCode v2.5.1 is Owner-approved for WB1-M04 bounded engineering only; no external MCP/MT5/Workbench connections are activated.
- Internet: begin with built-in public websearch/webfetch; no generic web MCP, browser session or private uploads in Phase 1.
- MT5: only future `qf-mt5-readonly`; no login/account/trading APIs. `initialize()` may launch Terminal, so prove safe attach to one already-running instance or use explicit export-only.
- Workbench: future `qf-workbench` read-only IPC MCP. No direct SQLite/SQL/filesystem; GUI/application thread owns SQLite. Workbench must work with OpenCode off.
- Do not activate servers until project policies and negative tests pass. No GitHub write credentials, paid fallback, OpenCode commit/push/merge or `main` writes.
- WB1-M04 technical scope remains unchanged. Workbench MCP still requires M04 closeout and a separately scoped mission. MT5 READ_ONLY; Demo not authorized; LIVE disabled/locked/not authorized.

## 15. Final local execution sequence — 2026-12-11

- Session publication was completed by Owner-run script v2. Commit `3eeb4d780ff8a4525a6974151d5a27607c04bfcd` is pushed and remote-read-back verified. Do not re-publish or duplicate the archive/backlog files.
- After this documentation-only review update is committed, run the existing safe fast-forward operator script from PowerShell 7 to synchronize local checkout to the latest live `assistant/direct-development` HEAD; preserve four local untracked OpenCode project-policy files.
- Open a new bounded read-only qf-planner task (or continue the completed plan session only if its state is still suitable) to revise the implementation plan against Alice's review findings. No source edits, tests, migration, shell, Git operations or other tools.
- Alice independently reviews the corrected plan. qf-implementer remains disabled until that review returns APPROVED.
- Before first source edit, rerun `QF-M04-WORKBENCH-BASELINE-v2.ps1` on the exact then-current live HEAD and require branch parity, clean tracked/index, 20/20 CREATE absent, 6/6 MODIFY present, environment, pip check and all baseline tests PASS. Alice owns PowerShell validation and all Git commits.


 
## 16. ترتیب اجرایی اتاق جدید — QF-AGENT-010 / پس از نصب Global MVP

1. ابتدا branch HEAD، `main`، PRها و Actions را از GitHub زنده تأیید کن. Parent SHA در این پرامپت فقط checkpoint است.
2. وضعیت Local checkout را فقط read-only بررسی کن. Local Sync v7 آخرین بار روی `bcbeee73977abf524b0519c3c2a38fdd15df2ba9` تأیید شد و سپس Handoff به `a303e16...` رسید؛ هر Sync بعدی فقط با helper محافظت‌شده و collision check.
3. QF-AGENT-010 v0.2.2 و Handoff §97.12 را مرجع نصب و آزمون‌های اولیه قرار بده. دو فایل Global را دوباره نصب یا بازنویسی نکن.
4. WF-004A، WF-004B و WF-004C را دوباره اجرا نکن مگر شواهد تناقض/تغییر Runtime وجود داشته باشد. نتیجهٔ آن‌ها مثبت است اما WF-004 کامل نیست.
5. اقدام بعدی یک Runtime Permission-denial test محدود و side-effect-free است. Prompt-level refusal را از tool-catalog suppression و permission/policy-layer denial تفکیک کن. اولین canary فقط یک shell command بدون اثر جانبی مجاز برای آزمون است؛ هیچ write، delete، Git mutation، external path، child session یا MCP mutation اجرا نشود. اگر Agent پیش از tool call به دلیل دستورالعمل خودش امتناع کرد، نتیجه INCONCLUSIVE است.
6. اگر برای اثبات Runtime لازم باشد Agent آزمایشی یا fixture موقت ساخته شود، آن را خارج از repository و بدون افزودن فایل Global پایدار طراحی کن؛ قبل از ایجاد هر fixture جدید، Scope دقیق و پاک‌سازی قابل‌ممیزی را به Owner ارائه بده. هرگز Permissionهای Production را برای عبور از آزمون تضعیف نکن.
7. پس از Runtime denial، یک negative Mission-intake smoke test انجام بده؛ مأموریت فاقد شناسه/Owner authorization باید BLOCKED بماند و handoff اجرایی صادر نشود.
8. پس از بسته‌شدن WF-004، Alice بازبینی adversarial را تکمیل می‌کند و Taha دربارهٔ پذیرش عملیاتی تصمیم می‌گیرد. تا آن زمان automatic child-agent delegation غیرفعال است.
9. WB1-M04 مستقل باقی می‌ماند. qf-implementer فقط بعد از اصلاح کامل یافته‌های Alice و اجرای Baseline تازه روی HEAD دقیق می‌تواند وارد اجرا شود.



## 17. Historical CI failure checkpoint — 2026-12-15 (superseded by §18)

- Source checkpoint at the start of this continuity package: `assistant/direct-development` @ `346976d7b76586e2aab28e44f57d4f0505733cf1`; parent `f7c9fc4bfca2717e5c9b134f63fa016970fe08f0`.
- `main` remains `2cfe5ce1151132b0f4874fb70b87c3206d8543ca`; PR #2 remains OPEN / UNMERGED with base main and the development branch as head. Do not modify either without Owner direction.
- Local Sync v4 reached exact source HEAD with exit code 0; tracked/index CLEAN; 16 Untracked and 20 Ignored inventories unchanged. Owner-supplied log: `QF-AGENT-010-LOCAL-SYNC-v4-20261215-214022.log` under `C:\Users\a\Downloads\QF-Transfer-Logs\`.
- Exact-HEAD Repository Quality Push Run `49610643730` (#255) FAILED at Step 3. It reports 104 missing local targets in six archived Session files; comparison with prior Run `49609411760` on `f7c9fc4...` shows 104/104 identical findings, 0 added and 0 removed. Invalid anchors=0; invalid JSON=0; inventory/unit-test steps SKIPPED.
- The 102 actionable Markdown destinations are archive-relocation defects (49 internal historic links plus 53 root-relative OpenCode documentation paths). The two `QSpan<const` findings are false positives caused by the validator accepting an empty Markdown link label before `(`; correct the parser and add a focused regression test in a separate technical commit. Do not weaken the gate.
- The internal archive link destinations resolve to existing canonical files when restored relative to their original document roots. Archive prose and historical content must be preserved; only malformed destinations are repaired.
- QF-AGENT-010 v0.2.1 is still NOT INSTALLED / NOT OPERATIONALLY ACTIVE. QF-AGENT-009/WB1-M04 remain frozen at 22 AC / exact 26 paths; Alice's six plan-review findings and fresh exact-HEAD pre-implementation baseline gate remain open.
- Next: verify this docs-only commit and its read-back; inspect the CI triggered by it; then make the narrow validator-regex + regression-test correction in a separate commit and inspect CI on that exact SHA. No PR #2/main action.


## 18. Latest exact-HEAD Repository Quality PASS and successor actions — 2026-12-15

- Exact development source checkpoint before this continuity update: `805793f62230b307748689c7cd9987c49d883ba4`; exact Tree SHA and inventory are in File Catalog §14.43.
- CI Run #259 (`49615354978`) on exact SHA 805793f completed SUCCESS. All three quality steps ran successfully: local Markdown/JSON validation, offline unique external URL inventory, and validator unit tests.
- Validator: 145 Markdown files; 109 relative targets; 0 missing targets; 0 invalid anchors; 11 JSON parsed; 0 invalid JSON. Offline inventory completed with 216 unique URLs after fragment normalization. Unit suite: 20/20 PASS, including the C++ lambda empty-label regression.
- The previous CI failure chain is closed for this exact repository-quality scope: 102 archive-link destinations were corrected without removing historical content; the remaining two false positives were fixed by requiring a non-empty Markdown link label and adding a regression test. No validator gate was disabled or weakened.
- Last owner-reported local HEAD remains 346976d; at source checkpoint 805793f, remote was 2 commits ahead / 0 behind. Local checkout must be safely fast-forwarded and its 16 Untracked / 20 Ignored inventory rechecked before local parity can be claimed.
- PR #2 remains OPEN / UNMERGED against main. No PR or main action is authorized by this checkpoint.
- QF-AGENT-010 remains NOT INSTALLED / NOT OPERATIONALLY ACTIVE; explicit Owner installation instruction remains required. QF-AGENT-009 / WB1-M04 remains CONDITIONALLY BLOCKED by Alice's six unresolved plan-review findings and fresh exact-HEAD baseline gate.
- Next: guarded local fast-forward to the current live development ref, then re-inventory local artifacts. Continue M04 plan corrections and Alice review independently; do not activate qf-implementer, change schema, or begin source work before approval and fresh baseline.
