# QUANTFORGE — پرامپت حرفه‌ای انتقال و ادامه در اتاق جدید

- Document ID: QF-NEXT-ROOM-PROMPT-001
- Version: 1.20.9
- Status: ACTIVE NAVIGATION / CONTINUATION PROMPT
- Updated: 2026-12-09
- Repository: `tahanazliyan/QUANTFORGE-CISD`
- Default / release branch: `main`
- Routine development branch: `assistant/direct-development`
- Snapshot SHA (latest verified pre-continuity commit; re-read live before work): `381605d39e64f7f728a113015eb628d689177f9b`

> **قاعدهٔ مرجعیت:** این پرامپت فقط بستهٔ انتقال و نقطهٔ شروع است. اسناد Canonical و وضعیت زندهٔ GitHub بر هر متن این فایل مقدم‌اند. SHAها و نتایج CI در این سند snapshot هستند؛ پیش از هر تغییر باید وضعیت زنده دوباره خوانده شود.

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
3. `docs/00_CONTROL_CENTER/QUANTFORGE_CISD_CURRENT_SESSION_HANDOFF_FA.md` را بخوان؛ به‌ویژه §87 برای آخرین Commit/CI و pin قبل از Arena، §85 برای Owner approval و Mission Brief v0.1.0.
4. GitHub را زنده بررسی کن: Repository metadata/visibility، تمام branch refs، آخرین Commitها، recursive Tree با `truncated=false`، PR #1/#2 و Actions مربوط به HEAD جاری. هیچ SHA تاریخی را به‌عنوان HEAD فعلی فرض نکن.
5. این اسناد Canonical را بخوان:
   - Product Master Specification.
   - Workbench Product Charter.
   - System Architecture.
   - Company Operating Model & Local Evidence Pipeline.
   - Decision Register.
   - Arena Offline Workspace & Artifact Exchange Protocol.
   - Development & Validation Governance، به‌ویژه QF-GOV-002.
6. برای کار Workbench، Six-Stage Build Plan، Mission Brief فعال و closeoutهای مربوط را بخوان.
7. فقط اسناد Strategy، Schema، Requirements و Validation مرتبط با کار بعدی را باز کن؛ اسناد نامرتبط را بی‌دلیل بارگذاری نکن.
8. نبودن فایل یا مدرک را صریح اعلام کن؛ از عنوان، حافظه یا خلاصه برای ساختن محتوای ندیده استفاده نکن.

## 3. نقش‌ها و حدود اختیار

- **Taha — Project Owner / Product Owner / Final Authority:** مالک جهت محصول، دامنه، اولویت‌های کسب‌وکار، سرمایه و ریسک؛ تأیید نهایی Missionهای Owner-reserved؛ مجوز Merge/Release به `main`؛ مجوزهای Broker، Demo و LIVE؛ و تغییرات مهم امنیتی/دسترسی.
- **Alice — CTO / Chief Architect / Delegated Technical Authority:** مسئول معماری، تصمیم‌های فنی تفویض‌شده، طراحی Mission، پیاده‌سازی عادی، تست، Review فنی مستقل، Integration مستقیم روی شاخهٔ توسعه و نگهداری اسناد Canonical تحت QF-GOV-002. برای هر تغییر فنی عادی، تأیید موردی Owner لازم نیست؛ اما اختیارات محفوظ Owner قابل واگذاری ضمنی نیستند.
- **Arena Workspace — Engineering & Research Producer:** فقط مأموریت محدود دریافت می‌کند و ZIP تحویل می‌دهد. دسترسی نوشتن Canonical، GitHub approval، self-review، Merge یا Release ندارد. هیچ ZIP یا Payload بدون اعتبارسنجی و Review نباید اجرا یا ادغام شود.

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

## 5. آخرین خط مبنای زندهٔ مخزن — snapshot 2026-12-08

| مورد | مقدار ثبت‌شده |
|---|---|
| Repository visibility | PUBLIC |
| Default / release branch | `main` |
| `assistant/direct-development` HEAD در Snapshot پیش از Arena | `2a75dac156e348314e129bf306c330c9a5597922` |
| `main` HEAD | `2cfe5ce1151132b0f4874fb70b87c3206d8543ca` |
| Tree کامل در Snapshot پیش از Arena | 243 entries؛ 205 blobs؛ 38 tree entries؛ 4,531,766 bytes؛ `truncated=false` |
| Branch inventory | 3 branches |
| PR #1 / #2 | OPEN / UNMERGED |
| CI روی آخرین Snapshot `2a75dac1…` | Push #173 SUCCESS؛ PR Check #174 SUCCESS |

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

## 10. WB1-M04 و OpenCode — وضعیت و گام بعدی

### WB1-M04

- Mission Brief v0.1.0 و ۲۶ مسیر مجاز (۲۰ CREATE + ۶ MODIFY) با تصمیم صریح Owner تأیید شده‌اند.
- Revision 005 و Revision 006 فقط ZIPهای untrusted هستند؛ هیچ‌کدام پذیرفته یا یکپارچه نشده‌اند.
- Revision 006 به‌دلیل هش اشتباه `MISSION_REPORT.md` در Manifest و هویت/سوابق stale گزارش، نیازمند Revision 007 اسنادی است. تا آن زمان هیچ source integration مجاز نیست.
- AC-007، AC-016 و AC-020 برای شواهد Windows هنوز NOT EXECUTED هستند. ادعاهای ۳۳۱ تست Arena را از آزمون‌های مستقلی که واقعاً تکرار شده‌اند تفکیک کن.
- پس از دریافت R007، Alice باید ZIP، Sidecar، Manifest، SHA256SUMS، immutability payload و report identity را دوباره بررسی کند.

### OpenCode

- Owner گزارش کرده OpenCode در checkout ویندوزی QUANTFORGE فعال شده و مدل DeepSeek V4.1 Flash Free انتخاب شده است؛ نسخه، مسیر اجرایی، effective config، permissions، MCP/plugins و وضعیت محلی Git هنوز با ابزار تشخیصی read-only تأیید نشده‌اند.
- OpenCode فعلاً **PILOT PROPOSAL / NOT APPROVED AS ARENA REPLACEMENT** است. مدل فعلی inference میزبانی‌شده در OpenCode Console دارد و مدل محلی/offline نیست؛ رایگان‌بودن آن طبق فهرست رسمی موقت است.
- پیش از ساخت config/Agent/Skill، اسکریپت read-only را اجرا کن و نسخه، مسیرها، منابع config و Git status را گزارش بده؛ مقادیر API key/token را هرگز چاپ نکن.
- هیچ GitHub credential، write-capable MCP، OpenCode commit/push/merge/PR، main write یا Git history rewrite مجاز نیست. Shell به‌طور پیش‌فرض Ask؛ Git mutating commands باید Deny؛ external directories و فایل‌های secret باید مسدود شوند.
- ابتدا یک pilot کم‌ریسک documentation-only اجرا شود. Alice تمام diff و evidence را بررسی می‌کند. Arena workflow تا تصمیم صریح Owner برقرار می‌ماند.
- مرجع: `docs/00_CONTROL_CENTER/QUANTFORGE_OPENCODE_ENGINEERING_WORKFLOW_PILOT_FA.md`.

**گام‌های بعدی به ترتیب:** دریافت و بازبینی R007؛ اجرای تشخیص read-only OpenCode؛ سپس ساخت project-scoped AGENTS/config/agents/skills با permissionهای محدود؛ در پایان pilot مستنداتی. هیچ M04 integration یا Arena replacement از این مراحل به‌طور ضمنی مجاز نمی‌شود.

## 11. الگوی کار و گزارش‌دهی

- با Taha به فارسی روشن و فنی گفتگو کن؛ نام مسیرها، APIها، کد و اصطلاحات دقیق را به انگلیسی نگه دار.
- وضعیت‌ها را با واژگان مشخص گزارش کن: VERIFIED، HISTORICAL، UNVERIFIED، BLOCKED، APPROVED، NOT APPROVED، PASS، FAIL، NOT EXECUTED.
- میان Owner-reported evidence، Arena-reported evidence و Alice independently verified evidence تمایز بگذار.
- در هر تغییر، پیش‌شرط‌ها، Allowlist، Parent SHA، فایل‌های staged، Commit SHA، Push read-back و CI دقیق همان SHA را بررسی کن.
- فایل‌های تاریخی و Untracked خارج از Scope را حفظ کن.
- پس از هر تغییر بااهمیت، اسناد Canonical و Handoff را همگام کن؛ ولی Roadmap یا Mission جدید را بدون Owner Approval فعال نکن.
- این پرامپت Navigation است؛ در تعارض، Governance و سند Canonical مربوطه مقدم‌اند.

## 12. OpenCode engineering-agent pilot — 2026-12-09

OpenCode is owner-reported active in the Windows repository checkout, but its local version and effective permissions have not yet been verified. Treat it as a bounded implementation pilot, not an already-approved replacement for Arena. Model inference currently uses the hosted OpenCode Console service, not local inference. Read the OpenCode Pilot and External Integration Checklist and live Handoff §90 before adding skills, agents, MCP servers or project configuration. Keep GitHub write credentials and write-capable integrations out of OpenCode, deny push/commit/merge, and preserve Alice's independent review and QF-GOV-002.

## 13. Latest canonical continuity checkpoint — 2026-12-09

- Current Session Handoff: v1.85.0, §90. Root continuation prompt: v1.20.9.
- Last verified development commit before this continuity metadata update: `381605d39e64f7f728a113015eb628d689177f9b`; re-read the live branch SHA before any further write.
- OpenCode v2.5.0 and local checkout were verified by read-only diagnostics. No project `opencode.jsonc`, custom MCP server, custom Agent or Skill has been implemented; effective least-privilege policy remains NOT CONFIGURED / NOT VALIDATED.
- QF-AGENT-008 is an Owner-authorized limited technical pilot; operational adoption remains gated. QF-INT-001 is DECIDED as technical design / implementation gated. Arena remains the approved producer; replacement is NOT APPROVED.
- WB1-M04 R005/R006 remain UNTRUSTED / NOT ACCEPTED / NOT INTEGRATED; R007 is pending. AC-007, AC-016 Windows portions and AC-020 remain NOT EXECUTED.


## 14. OpenCode external integrations — QF-INT-001 — 2026-12-09

- Read \`docs/00_CONTROL_CENTER/QUANTFORGE_OPENCODE_EXTERNAL_INTEGRATION_CHECKLIST_FA.md\` before any Internet/MCP/MT5/Workbench integration activity.
- Decision: QF-INT-001 is DECIDED TECHNICAL DESIGN / IMPLEMENTATION GATED. OpenCode v2.5.0 is Owner-authorized for a bounded technical pilot; Arena replacement is NOT APPROVED.
- Internet: begin with built-in public websearch/webfetch; no generic web MCP, browser session or private uploads in Phase 1.
- MT5: only future \`qf-mt5-readonly\`; no login/account/trading APIs. \`initialize()\` may launch Terminal, so prove safe attach to one already-running instance or use explicit export-only.
- Workbench: future \`qf-workbench\` read-only IPC MCP. No direct SQLite/SQL/filesystem; GUI/application thread owns SQLite. Workbench must work with OpenCode off.
- Do not activate servers until project policies and negative tests pass. No GitHub write credentials, paid fallback, OpenCode commit/push/merge or \`main\` writes.
- WB1-M04 remains unchanged; Workbench MCP requires M04 closeout and a separately scoped mission. MT5 READ_ONLY; Demo not authorized; LIVE disabled/locked/not authorized.
