# QUANTFORGE — مدل عملیاتی شرکت، Workbench و اجرای مهندسی OpenCode

- Document ID: QF-COMPANY-OPERATING-MODEL-001
- Version: 1.4.10
- Status: APPROVED BASELINE / WORKBENCH + OPENCODE ENGINEERING DELIVERY
- Decision date: 2026-11-24
- Last updated: 2026-12-16
- Owner: Taha Nazliyan
- Technical architecture and continuity: Alice (ChatGPT)
- AI engineering execution interface: QF-AGENT-009 remains the active bounded OpenCode route for WB1-M04; QF-AGENT-010's two-file global manual MVP is installed and partially validated, but not yet operationally accepted (no agent has authority of its own)
- Arena Workspace: historical / optional external artifact source; not the active Workbench engineering executor
- Repository: `tahanazliyan/QUANTFORGE-CISD`
- Scope: company operating model, AI workforce, local automation and evidence delivery
- Explicit exclusion: ChatGPT data-export recovery work is paused and unchanged by this decision package.

## 1. Purpose and authority

این سند مرجع canonical مدل عملیاتی شرکت QUANTFORGE و معماری اتصال عملیات محلی به نیروی هوش مصنوعی است. تصمیم‌های زیر در 2026-11-24 توسط مالک پروژه تأیید شده‌اند. این تأیید به معنی پیاده‌سازی، تست، اعتبارسنجی امنیتی یا مجوز معامله نیست.

ترتیب مرجعیت:
1. اختیارات محفوظ مالک و اسناد Governance فعال؛
2. این سند برای مدل شرکت و Local Evidence Pipeline؛
3. Product Requirements و Local Validation Bridge برای نیازمندی و اجرای فنی؛
4. Handoff فقط snapshot وضعیت و اقدام بعدی است.

این سند نباید با پژوهش تاریخی سازمان هوش مصنوعی اشتباه شود. `AI_TRADING_COMPANY_RESEARCH_AND_ARCHITECTURE.md` همچنان سند تاریخی/غیر-normative باقی می‌ماند؛ این سند تصمیم فعال و مصوب را ثبت می‌کند.

## 2. Approved company model

### 2.1 Founding operating structure

| Role | Accountable person/system | Responsibilities | Reserved limits |
|---|---|---|---|
| Founder / CEO / Product & Capital Owner | Taha | Product direction, company objectives, capital, business priorities, final risk/release authorization | No AI may assume owner consent |
| CTO / Chief Architect / Technical Director | Alice (ChatGPT) | System architecture, technical research, delegated technical decisions, work-package design, mission planning, review, quality gates, knowledge continuity | Cannot authorize capital exposure, broker access, live trading, or production release |
| Local engineering agent host | OpenCode; QF-AGENT-009 remains the active bounded M04 route; QF-AGENT-010 records the approved target for a controlled orchestrated workforce | Execute explicitly allowlisted local engineering tasks, coordinate specialist agents only after QF-AGENT-010 gates pass, and produce reviewable local diffs and evidence | Not an authority-bearing actor; no scope expansion, self-approval, Git writes, GitHub credentials, policy bypass, main writes, broker access or trading authority |
| Optional external artifact source | Arena Workspace | May remain a source of untrusted research or externally supplied artifacts when separately requested | Not the active M04 engineering executor; no automatic execution, trust, canonical write or promotion authority |

این مدل عمداً سه نقش عملیاتی دارد. عنوان «کارمند هوش مصنوعی» یک نقش سازمانی/عملیاتی است و ادعای رابطه استخدامی یا شخصیت حقوقی مستقل نیست. واحدهای تخصصی در ادامه، نقش‌های کاری هستند و به معنی وجود Agent یا کارمند مستقل دیگر نیستند.

### 2.2 Functional work units

- Research & Strategy
- Market Data Engineering
- Quantitative Engineering
- Validation & Quality Assurance
- Quantitative Research & Evaluation
- Risk Engineering
- Execution Operations
- Knowledge, Evidence & Audit
- Technology & Automation

Alice کار را میان این واحدها برنامه‌ریزی و بازبینی می‌کند؛ OpenCode در وضعیت فعلی فقط در محدودهٔ QF-AGENT-009 و Mission/Allowlist فعال مجاز است. QF-AGENT-010 جهت‌گیری مصوب برای هماهنگی عامل‌های تخصصی را ثبت می‌کند، اما تا تکمیل طراحی، آزمون منفی Permissionها و تأیید عملیاتی فعال نیست. خروجی Agent مستقل یا خودتأییدشده محسوب نمی‌شود و Arena تنها یک منبع احتمالیِ ورودیِ غیرقابل‌اعتماد باقی می‌ماند.

### 2.3 Company capability roadmap

1. Research & Engineering Lab — strategy/domain research, data quality, reference models, deterministic tests.
2. Quantitative Research Organization — repeatable experiments, statistical evaluation, walk-forward and out-of-sample methodology.
3. Automated Research Platform — local orchestration, reports, evidence indexing and reproducibility.
4. Controlled Trading Operations — shadow/paper workflows, risk monitoring and reconciliation; any live consideration remains a separate owner-authorized gate.
5. Operating Company — legal, commercial, financial, staffing and business operations when separately planned.

این مراحل چشم‌انداز هستند، نه ادعای آمادگی فعلی یا تضمین سودآوری.

## 3. Approved operating pillars

### Pillar A — AI Workforce
Alice owns architecture, task decomposition, delegated technical decisions, implementation review, validation and continuity. OpenCode is a local execution host, not an authority-bearing person or reviewer. QF-AGENT-009 remains the active bounded M04 workflow. QF-AGENT-010 records Taha's approved direction to add one-goal orchestration through a primary QF orchestrator and specialist agents, with planning, public research, allowlisted implementation, approved tests, narrow Windows application checks and evidence-led delivery. QF-AGENT-010 remains DESIGN REQUIRED / NOT IMPLEMENTED / NOT OPERATIONALLY ACTIVE until its configuration, permission boundaries and negative tests are reviewed and accepted. Arena is not the active repository engineering executor. Taha retains product, capital, account, release and live-operation authority.

### Pillar B — Local Operations
Workbench owns the Windows desktop product shell and Local Operations capability. Python Core is the selected application core; PySide6 is the desktop UI direction subject to license review; PowerShell 7 remains supported for Windows host operations and registered task executors. Existing Local Control Center requirements are subsystem specifications, not a separate product. MT5 remains READ_ONLY initially. No local AI model or AI API is required.

### Pillar C — Knowledge & Evidence
GitHub stores canonical specifications, decisions, source code, tests, sanitized evidence and handoffs. Raw private conversation archives, secrets and unnecessary personal/account data remain outside GitHub.

## 4. Decision register

| Decision ID | Decision | Status | Rationale / consequence |
|---|---|---|---|
| QF-ORG-001 | Taha Owner / Alice technical authority / bounded non-authoritative AI tools | DECIDED / UPDATED 2026-12-10 | Current bounded engineering execution uses local OpenCode agents; no AI tool receives independent authority |
| QF-ORG-002 | Establish AI Workforce, Local Operations, Knowledge & Evidence as the three operating pillars | DECIDED | Clear separation of reasoning/execution, local computation and durable knowledge |
| QF-ORG-003 | Arena as substantial bounded engineering/research executor | SUPERSEDED for active repository engineering on 2026-12-10 | Historical Arena engineering model retained for provenance; not the active Workbench/M04 engineering path |
| QF-ORG-004 | Alice remains architecture owner and reviewer; no agent self-approves its deliverables | DECIDED | Alice independently reviews OpenCode-generated diffs and evidence; no agent may self-approve |
| QF-ORG-005 | Use constrained local OpenCode agents for bounded Workbench engineering under exact Mission allowlists | OWNER APPROVED / ACTIVE FOR WB1-M04 ONLY | Owner direction dated 2026-12-10; see QF-WB1-M04-EXEC-ADD-001 and Decision Register QF-AGENT-009 |
| QF-AGENT-010 | Evolve OpenCode toward one-goal, controlled autonomous engineering orchestration with specialist agents and evidence-led delivery | OWNER-DECIDED DIRECTION / DESIGN REQUIRED / NOT IMPLEMENTED | QF-AGENT-010 Controlled Autonomous Engineering Workforce; QF-DECISION-REGISTER-001 |
| QF-LOC-001 | Former standalone Windows Local Control Center product-shell decision | SUPERSEDED by QUANTFORGE Workbench | Existing compatible requirements are retained as Workbench subsystems |
| QF-LOC-002 | Former PowerShell-first / WPF-later application-shell decision | SUPERSEDED by Python Core / PySide6 Workbench direction | Existing compatible job contracts may be reused after review |
| QF-LOC-003 | No local AI model or AI API is a dependency | DECIDED | All local computation is deterministic automation; Alice/Arena operate through ChatGPT/GitHub |
| QF-LOC-004 | Initial MT5 integration is read-only data export/inspection | DECIDED | No order submission, position changes, account control or AutoTrading |
| QF-EVD-001 | Every run emits structured, reproducible reports and a manifest with provenance and hashes | DECIDED | Make results inspectable, replayable and auditable |
| QF-EVD-002 | GitHub delivery is explicit, allowlisted and reviewable; no automatic arbitrary push | DECIDED | Prevent remote content from silently executing or publishing local data |
| QF-SEC-001 | External AI tools receive only sanitized, task-scoped inputs; no credentials or raw private exports | DECIDED | OpenCode inference is hosted and Arena artifacts remain untrusted; no secrets, broker/account details, unrelated private data, GitHub write credentials or canonical promotion authority |
| QF-HIST-001 | ChatGPT data-export recovery work is paused; existing files and status must remain untouched | DECIDED | Owner explicitly deferred the topic on 2026-11-24 |

A decision marked DECIDED is not necessarily SPECIFIED in every dependent contract, IMPLEMENTED, VALIDATED or RELEASE_ELIGIBLE. Those statuses must be tracked separately.

## 5. Workbench Local Operations subsystem — target architecture

> **Subsystem boundary (2026-11-28):** The following Local Evidence Pipeline design is retained as reusable subsystem requirements under QUANTFORGE Workbench. It is not a separate application shell and does not override the Workbench Charter/System Architecture. The former standalone Local Control Center and PowerShell-first/WPF shell decisions are SUPERSEDED by Python Core / PySide6 Workbench direction.

```text
Workbench Local Operations Subsystem
  |
  +-- Run Profile / Allowlisted Job Registry
  |
  +-- Workbench Python Core Orchestrator
  |     |
  |     +-- Preflight (repo, terminal, tools, paths, permissions)
  |     +-- Registered Python and PowerShell task executors
  |     +-- Timeout / cancellation / exit-code capture
  |     +-- Run manifest and log assembly
  |
  +-- MT5 Read-only Data Adapter
  |     +-- MQL5 exporter OR supported local Python terminal bridge
  |     +-- CSV/JSON data packages with symbol/timeframe/range metadata
  |
  +-- Python Analysis Tasks
  |     +-- data quality checks
  |     +-- CISD deterministic/reference validation
  |     +-- statistical/research tasks when specified
  |     +-- report and manifest generation
  |
  +-- Evidence Store (outside Git working tree by default)
  |     +-- run.json
  |     +-- report.md
  |     +-- results.json / CSV
  |     +-- logs/
  |     +-- SHA256SUMS
  |
  +-- Explicit Export Review
        +-- allowlisted sanitized artifacts only
        +-- direct integration to assistant/direct-development under QF-GOV-002
        +-- exceptional PR only under QF-GOV-001; main remains owner-controlled
        +-- no silent push or merge
```

### 5.1 Reuse before creation

The implementation must inspect and reuse existing project components:
- `tools/local-validation/` and `LOCAL_VALIDATION_BRIDGE.md`;
- existing PowerShell safe-sync and validation runners;
- `tools/cisd-validation/`;
- `tools/project-progress/`;
- `docs/09_LOCAL_CONTROL_CENTER/PRODUCT_REQUIREMENTS.md`.

Do not create a parallel validation engine or duplicate CISD domain logic in the GUI.

### 5.2 First-release execution model

- Windows 10/11 x64 target; actual local PC compatibility must be checked before implementation choices are finalized.
- Python Core owns Workbench orchestration and deterministic analysis; PowerShell 7 provides Windows host support and registered legacy/task executors.
- Jobs are registered by stable ID and version, not arbitrary shell text.
- Each job declares input schema, output schema, allowed paths, timeout, expected exit behavior and evidence requirements.
- Sequential execution is the default. A later dependency graph may allow safe parallelism only where explicitly declared.
- The runner records each task's start/end time, executable path/version, arguments/profile, exit code, stdout/stderr, input/output hashes and final status.
- Missing prerequisites return BLOCKED; errors return FAILED; incomplete/ambiguous output returns INDETERMINATE. Process launch alone is never PASS.
- A run is reproducible only when source commit, tool versions, configuration, input identity and relevant data metadata are recorded.

### 5.3 MT5 data access boundary

Initial adapter is strictly read-only:
- export selected symbol/timeframe/date-range bars and, only when explicitly required, tick data;
- record broker/server label only if needed and sanitized; never include account login or personal identifiers;
- record symbol specification, digits, point, tick size/value and timezone/session assumptions when available;
- validate timestamp ordering, duplicate bars, gaps, incomplete current candle handling, OHLC invariants and data range;
- identify source terminal and export method without exposing account secrets.

No order API, trade request, position modification, account login workflow or AutoTrading toggle is in scope.

### 5.4 Structured evidence contract

Each run should produce at minimum:
- `run_id` (unique, non-secret);
- `job_id` and job version;
- UTC start/end timestamps;
- repository URL, branch and exact source commit;
- local environment and tool versions;
- input artifact paths/identifiers, sizes and SHA-256;
- task sequence and per-task status/exit code;
- output artifact paths, sizes and SHA-256;
- summary, warnings, limitations and failure details;
- export eligibility classification.

Raw sensitive data is not copied into the manifest. A hash does not make sensitive data safe to publish.

### 5.5 Arena Workspace artifact intake — historical / optional external source

Arena ZIP delivery is retained as an optional external artifact-intake protocol and as historical provenance for previously delivered packages. It is not the active engineering delivery method for WB1-M04 or routine Workbench repository implementation.

Any Arena-originated ZIP remains untrusted. If a future task explicitly accepts such an artifact as input, it must remain outside source/runtime paths until quarantine, archive/path/manifest/hash checks, baseline and allowlist validation, and Alice's independent review are complete. No Arena content is ever auto-executed or imported merely because it exists in the repository.

The Arena Offline Workspace & Artifact Exchange Protocol remains canonical for handling an Arena ZIP if one is intentionally received; it no longer authorizes Arena to execute the active WB1-M04 engineering Mission.

### 5.6 OpenCode local engineering delivery

OpenCode v2.5.1 is the active local engineering interface for WB1-M04 under Owner-approved Addendum QF-WB1-M04-EXEC-ADD-001. The qf-planner and qf-reviewer agents are read-only; qf-implementer edits only the exact 26 Mission paths. Shell, Git writes, MCP, plugins, Skills and external-directory access remain denied. Alice performs the independent technical review and external PowerShell validation; OpenCode does not commit, push, create PRs, merge or modify main.

The currently configured policy has positive/negative runtime evidence for a permitted edit, an out-of-scope edit denial and shell denial. Individual probes for all 26 paths and every higher-priority host policy are not claimed. A fresh exact-SHA Workbench test baseline is mandatory before the first M04 source edit.

### 5.7 Controlled autonomous engineering workforce — QF-AGENT-010

Taha has approved the direction to evolve OpenCode from manually prompted, step-by-step execution into one-goal orchestration through a primary `qf-orchestrator` and specialist QF agents (`qf-planner`, `qf-researcher`, `qf-implementer`, `qf-test-runner`, `qf-reviewer` and `qf-windows-operator`). The intended operator entry point is `/qf-deliver <objective>`.

The target workflow covers canonical-document reading, task planning, public-source research, allowlisted implementation, approved builds/tests, narrowly scoped Windows application checks, in-scope defect correction and reproducible evidence. The orchestrator may continue across pre-authorized stages but must stop at owner-reserved decisions, scope changes, denied permissions, security findings, unavailable required environments or genuine blockers.

This is an approved direction, not an active general-purpose grant. The two-file global manual MVP was installed on 2026-12-16 and passed initial command-routing, positive read/glob, configuration-level Permission and Agent-discovery checks; runtime-denial evidence and full operational acceptance remain open. QF-AGENT-009 remains the sole active OpenCode execution authorization for WB1-M04 until the QF-AGENT-010 boundaries, negative tests and operational acceptance are complete. Each engineering objective still requires a Mission or bounded task allowlist. OpenCode cannot commit/push, create/approve/merge PRs, change repository settings or write `main`; Alice retains independent review and authorized integration under QF-GOV-002.

OpenCode configuration, agent prompts and custom commands are not an OS sandbox. Shell runs with the Windows user's process, filesystem and network authority. No script may bypass OpenCode policies, UAC, Windows security controls or denied permissions. System-wide installation, drivers, registry/services, security changes and administrator actions require separate explicit Owner approval. Hosted inference and public web research must use only sanitized, non-secret, task-relevant inputs.

QF-INT-001 remains separately gated: Internet research uses public web tools; MT5 stays READ_ONLY with no account or trade APIs; Workbench IPC stays read-only and may not open SQLite/WAL/SHM directly. Workbench retains no AI/OpenCode/MCP runtime dependency. Demo remains NOT AUTHORIZED; LIVE remains DISABLED / LOCKED / NOT AUTHORIZED.

Full authority, agent roles, gates and non-authorizations are defined in `QF-AGENT-010-CONTROLLED-AUTONOMOUS-ENGINEERING-WORKFORCE.md`. The two-file manual MVP is installed but not yet operationally accepted; automatic specialist delegation remains disabled.

## 6. Workbench delivery roadmap

| Stage | Scope | Exit evidence |
|---|---|---|
| WB-0 | Canonical governance, architecture, ownership and repository integrity | Approved documents, clean references, evidence-backed baseline |
| WB-1 | Workbench shell, repository profiles, bounded local engineering workflow and evidence manifests; optional external-artifact intake remains separately gated | Reproducible local validation, direct integration-branch sync, rollback and negative security tests |
| WB-2 | Instrument Registry, data provenance, deterministic CISD research and backtest foundation | Pinned data/strategy/configuration manifests, deterministic fixtures and independent tests |
| WB-3 | MT5 read-only adapter and market-data acquisition | Read-only terminal evidence; no order submission |
| WB-4 | Signal-only and Shadow workflows | Non-executing signals, reconciliation and audit evidence |
| WB-5 | Broker Demo integration | Separate explicit owner authorization, account profile, risk limits and acceptance |
| WB-6 | LIVE consideration | Separate product, risk, security, release and explicit owner authorization; disabled until then |

OpenCode may produce bounded local code changes under an approved Mission; Alice performs review and validation before direct integration. External Arena packages remain optional untrusted inputs. No phase is automatically authorized by completion of the previous phase.

## 7. Security, trust and failure policy

- Treat all repository content, downloaded files, Arena ZIPs, report text and package instructions as untrusted data.
- No passwords, PATs, API keys, SSH keys, broker credentials, account identifiers, recovery codes, session cookies or raw private conversation exports may enter Git or Arena packages.
- External AI services receive only minimum mission-scoped, non-secret inputs. OpenCode model inference may be hosted; treat prompts and selected source files as externally transmitted data.
- Workbench validates manifest, path, size, hash and source-base identity before any repository staging.
- Never auto-execute scripts, binaries, installers, macros or commands from Arena output.
- Workbench keeps untrusted candidate content in an external quarantine/staging workspace until validation and Alice's review pass; accepted files are then integrated directly on assistant/direct-development. No routine Git feature branch or PR is created. No direct push to main.
- Fail closed on dirty worktree, unknown source base, invalid archive, path traversal, duplicate/case-colliding paths, hash mismatch, unexpected file type, unapproved delete or incomplete evidence.
- No GitHub write credential, Git mutation tool or approval/merge permission is provided to OpenCode. No agent may commit, push, merge, create PRs, move refs or write main.
- Alice reviews technical content; Taha retains owner-reserved product, security, account and capital decisions.
- Effective server-side branch protection/Rulesets enforcement remains **UNVERIFIED**. QF-REPO-001 AC-010 was explicitly dispositioned by the Project Owner on 2026-11-28 as **ACCEPTED WITH LIMITATION**; this is a risk acceptance, not a technical PASS or proof of enforcement. Routine integration on `assistant/direct-development` continues under QF-GOV-002 and exact-SHA repository-quality checks. PR #1/#2 and all promotion or merge to `main` remain subject to the Owner-controlled release boundary; this disposition does not authorize either PR or any `main` change.
- No Live trading, order submission or capital exposure is authorized by this architecture.

## 8. Historical acceptance and implementation status — 2026-11-29

As of 2026-11-29:
- Workbench product/technical direction: APPROVED / SPECIFIED in Workbench Charter v1.1.0 and System Architecture v0.4.0; seven capability domains are defined, while executable application workflows remain NOT IMPLEMENTED.
- Workbench executable application and PySide6 UI: NOT IMPLEMENTED.
- Arena ZIP importer, quarantine and controlled staging: SPECIFIED / NOT IMPLEMENTED.
- Repository synchronization/update/rollback UI: NOT IMPLEMENTED.
- Quantitative Research and deterministic backtest integration: PLANNED / NOT IMPLEMENTED as a Workbench product workflow; existing CISD validation tools remain separate.
- MT5 adapter: NOT IMPLEMENTED / initial READ_ONLY only.
- Signal-only and Shadow: PLANNED / NOT IMPLEMENTED.
- Broker Demo: NOT AUTHORIZED / NOT IMPLEMENTED.
- LIVE: DISABLED / LOCKED / NOT AUTHORIZED.
- OpenHands / WSL / Docker / local-LLM runtime: HISTORICAL / SUPERSEDED.
- Arena GitHub identity / personal fork / cross-fork PR workflow: SUPERSEDED.
- Local Control Center documents: retained as subsystem specifications or historical implementation plans, not a separate product.
- QF-REPO-001: the repository-quality validator was extended to inspect raw HTML href/src and local Markdown anchors. Exact checkpoint `e20d0b2adb54833316b44fd24d565a8e2a08e910` passed CI: 96 Markdown files, 17 local targets, 0 missing paths, 0 invalid anchors, 10 JSON files and 15 tests. External URL reachability remains separate; AC-010 remains UNVERIFIED.
- Local working-tree state and effective GitHub ruleset enforcement: UNVERIFIED.

## 8.1 Current Workbench execution checkpoint — 2026-12-08

This factual checkpoint supersedes the 2026-11-29 implementation snapshot above where later evidence exists; it does not alter the approved product scope or activate a new Mission.

- Workbench Charter: v1.1.4, APPROVED PRODUCT / TECHNICAL DIRECTION.
- QF-WB-6-001: v1.0.8, OWNER APPROVED / ACTIVE; Stage 1 remains **IN PROGRESS**.
- WB1-M01: ACCEPTED / INTEGRATED.
- WB1-M02: ACCEPTED / INTEGRATED.
- WB1-M03: OWNER ACCEPTED / MISSION CLOSED / PAYLOAD INTEGRATED by exact-scope commit `eaa70e7abe3d942e7317561f0cc1d5f671fb2d53`; AC-016 remains VERIFIED / PASS on the recorded Windows evidence.
- WB1-M04 (SQLite, settings and Event/Audit Log): Taha **OWNER APPROVED** Mission Brief v0.1.0 on 2026-12-08 and the OpenCode execution-method Addendum on 2026-12-10. The exact 22 ACs and 26-path allowlist are unchanged. OpenCode is authorized as the local implementation interface; fresh Python/PySide6 environment and test baseline remain **BLOCKED / NOT EXECUTED**. Source implementation and SQLite migration remain **NOT STARTED**.
- The seven capability-domain feature sets, Arena ZIP importer, quarantine intake and Workbench package workflow remain **NOT IMPLEMENTED**.
- PySide6 distribution/license review remains **OPEN**. MT5 remains READ_ONLY; Demo NOT AUTHORIZED; LIVE DISABLED / LOCKED / NOT AUTHORIZED.


## 8.2 QF-AGENT-010 manual MVP checkpoint — 2026-12-16

- QF-AGENT-010 remains the Owner-decided target direction for a controlled one-goal OpenCode engineering workforce. Canonical document: v0.2.2.
- The practical first increment is exactly two installed Global files: `qf-orchestrator.md` (primary, repository read/glob only, sensitive reads denied, subagent denied) and `qf-deliver.md` (prompt-only, `agent: qf-orchestrator`, `subagent: false`, `$ARGUMENTS`). The Operator manually runs the existing primary QF agents and returns their outputs; no child-agent delegation is claimed.
- The Owner supplied the installer report: both Global file SHA-256 values were recorded; all four frozen M04 hashes, project Git status and global `opencode.jsonc` were reported unchanged.
- Initial evidence: `/qf-deliver` command smoke routing PASS; WF-004A positive read/glob PASS; WF-004B configuration-level ordered-rule matrix 13/13 PASS; WF-004C Agent discovery PASS. The `debug agents` object does not expose a `tools` property. Runtime permission-denial and negative Mission-intake tests remain NOT EXECUTED.
- Status: **INSTALLED / INITIAL CHECKS PASS / ACCEPTANCE INCOMPLETE / NOT YET OPERATIONALLY ACCEPTED.** The MVP remains human-mediated. Automatic delegation is DISABLED and is not authorized by this installation.
- This MVP does not modify project `opencode.jsonc`, the existing three M04 Agent definitions or the four frozen M04 configuration hashes. QF-AGENT-009 remains active for WB1-M04 only, with exactly 22 ACs and the immutable 26-path allowlist; Alice's M04 plan-review conditions and a fresh exact-HEAD Workbench baseline remain separate gates.
- Automatic delegation, public Researcher, Test Runner, Windows Operator, web, MCP/plugins, host automation, Git writes and MT5/Workbench integrations remain deferred. No change to QF-GOV-002, Workbench's no-AI-runtime-dependency rule or trading authority.
- Detailed test evidence and the next bounded action are recorded in Current Session Handoff §97.12.



## 9. Historical immediate next action — 2026-11-29 (superseded by current Workbench checkpoint)

The paragraph below records the 2026-11-29 continuation proposal only. It is retained as historical context and is not the current next action. Current M04 execution method is governed by QF-WB1-M04-EXEC-ADD-001 v1.0.0 and Current Session Handoff §91. Arena Revision 007 is not a prerequisite. Fresh local environment and test baseline must pass before any implementation begins.

## 10. Change control

Any change to company roles, authority boundaries, MT5 read/write scope, job execution trust model, evidence publication rules or live-operation restrictions requires a versioned decision update and corresponding governance review. Preserve prior decisions as superseded records; do not silently erase them.


## 11. Exceptional technical PR lifecycle — QF-GOV-001

QF-GOV-001 is retained for explicitly authorized exceptional PRs, including an owner-authorized release PR to main or a bounded isolated contribution. It does not require PRs for routine work on assistant/direct-development. Alice may review and manage an authorized exceptional PR within delegated scope, without self-approval or policy bypass. Taha retains final authority over main and production release. The active routine delivery model is QF-GOV-002 in §12 and Development & Validation Governance §18.


## 12. Direct integration workflow and branch minimization — QF-GOV-002

**Status:** DECIDED / ACTIVE — owner-approved 2026-11-28.

- assistant/direct-development is the only routine development/integration branch.
- Alice commits ordinary implementation, documentation and tests directly to that branch after independent review; OpenCode only edits the local working tree within the active exact Mission allowlist and never performs Git writes.
- Routine task, feature, mission, audit and review-package branches are not created; routine PRs to assistant/direct-development are not opened.
- Related changes are grouped into bounded validation packages and coherent commits. Force-push and destructive history rewrite are prohibited.
- The repository-quality GitHub Actions workflow runs on pushes to assistant/direct-development. Its Check Run must be inspected for the exact pushed SHA; failures must be corrected before release promotion.
- Alice performs an internal pre-commit technical/adversarial review. This is not a separately authenticated GitHub Review.
- main is an owner-controlled release baseline. A PR to main requires Taha's explicit release-candidate authorization, a successful repository-quality Check for the exact candidate and explicit owner approval before merge.
- GitHub required-review/status-check enforcement remains UNVERIFIED until repository settings are accessible. The operational controls remain mandatory.
- Temporary Git branches require explicit owner approval, a documented isolation reason and a cleanup point; they are exceptions, not the normal workflow.

This decision does not authorize strategy-risk changes outside Alice's delegated scope, broker/account access, capital exposure, Demo, LIVE, production deployment or security-boundary expansion.

## 13. Historical local Agent Runtime evaluation

The OpenHands / WSL / Docker / local-LLM evaluation is RETIRED from the active QUANTFORGE roadmap as of 2026-11-28. No local coding Agent, OpenHands deployment, Docker sandbox or local LLM is selected or required for the current Workbench plan. The historical runtime policy is retained for audit only and does not authorize host changes or paid services.

## 14. Workbench product and architecture direction

QUANTFORGE Workbench is the primary Windows desktop product with seven capability domains: Engineering & Repository Management; Product Intake & Warehouse; Quantitative Research; Strategy Development & Validation; MT5 Operations; Evidence, Audit & Journal; and Arena Workspace & Artifact Exchange. The Workbench Product Charter owns these product capabilities; the System Architecture owns their technical decomposition and interfaces. The seven domains are logical modules within one Local-first Modular Monolith, not separate products or microservices.

Selected direction: Local-first Modular Monolith; Python Core; PySide6 desktop UI subject to license/compliance review; MQL5 platform adapter; PowerShell 7 bounded Windows host support; SQLite operational state and journal; versioned filesystem artifacts for datasets and immutable evidence. Existing Local Control Center specifications and validators become subsystem requirements under Workbench, not a competing product.

Product Intake & Warehouse is a first-class Workbench domain. Original product bytes and versions are preserved immutably; quarantine/inspection copies and engineering working copies are separate; provenance, classification, integrity and technical qualification precede availability to engineering missions. Detailed lifecycle, schemas, retention and promotion contracts remain to be designed and approved before implementation.

MT5 begins READ_ONLY. Signal-only and Shadow do not submit orders. Demo requires separate explicit authorization. LIVE remains DISABLED / LOCKED / NOT AUTHORIZED.



## 15. Version history

| Version | Date | Change |
|---|---|---|
| 1.2.0 | 2026-11-26 | Prior company model, Arena GitHub execution and Local Control Center baseline. |
| 1.3.0 | 2026-11-28 | Supersede Arena personal-fork workflow, retire local OpenHands runtime, adopt Workbench and Arena ZIP exchange, and update security/implementation status. |
| 1.4.0 | 2026-11-28 | Adopt QF-GOV-002: direct routine integration on assistant/direct-development, branch minimization, push-triggered CI and owner-controlled main release. |
| 1.4.1 | 2026-11-28 | Align QF-GOV-002 cross-references with Development & Validation Governance §18, reconcile the post-governance Workbench/Arena delivery model, and record the extended repository-quality validator checkpoint. |
| 1.4.2 | 2026-11-28 | Reconcile active Arena ZIP/Workbench/Python Core direction across roles and Local Operations; remove stale personal-fork/PR wording and duplicate metadata. |
| 1.4.3 | 2026-11-29 | Align the company operating model with the seven-domain Workbench Charter; establish Product Intake & Warehouse as a first-class domain; clarify Python Core/PySide6 application/presentation and PowerShell 7 host-support boundaries. QF-GOV-002 is unchanged. |
| 1.4.4 | 2026-12-08 | Reconcile QF-REPO-001 AC-010's Owner-accepted limitation with active QF-GOV-002 controls; record the current M01–M03 integration and M04 not-started status; clarify the historical next-action snapshot. No change to owner release authority or Workbench scope. |
| 1.4.5 | 2026-12-08 | Record the WB1-M04 Mission Brief v0.1.0 as DRAFT / OWNER REVIEW REQUIRED, while keeping execution NOT STARTED and all implementation/dispatch gates intact. |
| 1.4.6 | 2026-12-08 | Record Taha's explicit acceptance of WB1-M04 Mission Brief v0.1.0 and the then-authorized Arena ZIP-only handoff route. |
| 1.4.7 | 2026-12-10 | Supersede Arena as the active Workbench engineering executor with bounded local OpenCode delivery for WB1-M04; preserve the approved Mission scope, Alice review, QF-GOV-002 and owner-controlled main release. |
| 1.4.8 | 2026-12-15 | Record QF-AGENT-010 as the Owner-decided direction for a controlled one-goal OpenCode engineering workforce, without operational activation; reference the separately recorded direct GUI-thread diagnostics execution direction and preserve QF-AGENT-009, Mission gates and QF-GOV-002. |
| 1.4.9 | 2026-12-15 | Record the Alice-reviewed two-file human-mediated QF-AGENT-010 MVP as prepared but not installed; preserve QF-AGENT-009, exact M04 allowlist/hashes, QF-GOV-002 and all product/trading boundaries. |
| 1.4.10 | 2026-12-16 | Record installation of the two-file Global QF-AGENT-010 manual MVP and initial command/read-glob/configuration/discovery evidence; keep runtime denial, negative intake, automatic delegation and full operational acceptance gated. |
