# QUANTFORGE — مدل عملیاتی شرکت، Workbench و تبادل بسته‌های Arena

- Document ID: QF-COMPANY-OPERATING-MODEL-001
- Version: 1.3.0
- Status: APPROVED BASELINE / WORKBENCH AND ARENA EXCHANGE DIRECTION
- Decision date: 2026-11-24
- Last updated: 2026-11-28
- Last updated: 2026-11-28
- Owner: Taha Nazliyan
- Technical architecture and continuity: Alice (ChatGPT)
- AI execution workforce: Arena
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
| AI Engineering & Research Employee | Arena | Execute bounded missions; implement approved tools/modules; research; write docs/tests; analyze supplied fixtures; prepare evidence and PRs | No independent policy authority, no direct canonical promotion, no secrets/live credentials, no live execution |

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

Alice می‌تواند کار را میان این واحدها برنامه‌ریزی کند؛ Arena می‌تواند مأموریت‌های محدود و قابل تحویل در آن‌ها اجرا کند. استقلال سازمانی یا بازبینی مستقل ساختگی ایجاد نمی‌شود.

### 2.3 Company capability roadmap

1. Research & Engineering Lab — strategy/domain research, data quality, reference models, deterministic tests.
2. Quantitative Research Organization — repeatable experiments, statistical evaluation, walk-forward and out-of-sample methodology.
3. Automated Research Platform — local orchestration, reports, evidence indexing and reproducibility.
4. Controlled Trading Operations — shadow/paper workflows, risk monitoring and reconciliation; any live consideration remains a separate owner-authorized gate.
5. Operating Company — legal, commercial, financial, staffing and business operations when separately planned.

این مراحل چشم‌انداز هستند، نه ادعای آمادگی فعلی یا تضمین سودآوری.

## 3. Approved operating pillars

### Pillar A — AI Workforce
Alice owns architecture, task decomposition, delegated technical decisions, review and continuity. Arena is the execution employee for bounded, evidence-producing missions. Owner retains product, capital, account, release and live-operation authority.

### Pillar B — Local Operations
A Windows Local Control Center orchestrates approved local scripts and accesses the user's installed MT5 terminal in read-only mode for the first release. No local AI model and no AI API are required.

### Pillar C — Knowledge & Evidence
GitHub stores canonical specifications, decisions, source code, tests, sanitized evidence and handoffs. Raw private conversation archives, secrets and unnecessary personal/account data remain outside GitHub.

## 4. Decision register

| Decision ID | Decision | Status | Rationale / consequence |
|---|---|---|---|
| QF-ORG-001 | Adopt the three-role company model: Taha / Alice / Arena | DECIDED | Explicit owner acceptance on 2026-11-24 |
| QF-ORG-002 | Establish AI Workforce, Local Operations, Knowledge & Evidence as the three operating pillars | DECIDED | Clear separation of reasoning/execution, local computation and durable knowledge |
| QF-ORG-003 | Arena may execute substantial bounded engineering/research work, not merely documentation | DECIDED | Increase throughput while retaining review, PR and acceptance gates |
| QF-ORG-004 | Alice remains architecture owner and reviewer; Arena does not approve its own deliverables | DECIDED | Avoid self-approval and preserve technical control |
| QF-LOC-001 | Former standalone Windows Local Control Center product-shell decision | SUPERSEDED by QUANTFORGE Workbench | Existing compatible requirements are retained as Workbench subsystems |
| QF-LOC-002 | Former PowerShell-first / WPF-later application-shell decision | SUPERSEDED by Python Core / PySide6 Workbench direction | Existing compatible job contracts may be reused after review |
| QF-LOC-003 | No local AI model or AI API is a dependency | DECIDED | All local computation is deterministic automation; Alice/Arena operate through ChatGPT/GitHub |
| QF-LOC-004 | Initial MT5 integration is read-only data export/inspection | DECIDED | No order submission, position changes, account control or AutoTrading |
| QF-EVD-001 | Every run emits structured, reproducible reports and a manifest with provenance and hashes | DECIDED | Make results inspectable, replayable and auditable |
| QF-EVD-002 | GitHub delivery is explicit, allowlisted and reviewable; no automatic arbitrary push | DECIDED | Prevent remote content from silently executing or publishing local data |
| QF-SEC-001 | Arena receives only sanitized, task-scoped inputs; no credentials or raw private exports | DECIDED | Public Arena repository and previously observed owner-admin GitHub identity require least-privilege controls |
| QF-HIST-001 | ChatGPT data-export recovery work is paused; existing files and status must remain untouched | DECIDED | Owner explicitly deferred the topic on 2026-11-24 |

A decision marked DECIDED is not necessarily SPECIFIED in every dependent contract, IMPLEMENTED, VALIDATED or RELEASE_ELIGIBLE. Those statuses must be tracked separately.

## 5. Local Control Center — target architecture

```text
Windows Local Control Center
  |
  +-- Run Profile / Allowlisted Job Registry
  |
  +-- PowerShell Orchestrator
  |     |
  |     +-- Preflight (repo, terminal, tools, paths, permissions)
  |     +-- Sequential Python task runner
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
        +-- Git branch / PR delivery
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
- PowerShell 7 is the orchestration candidate; Python is the deterministic analysis runtime.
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

### 5.5 Arena Workspace and GitHub delivery

Arena Workspace is a scoped engineering/research producer. It receives sanitized, mission-scoped inputs and returns a structured ZIP package. It does not need a GitHub execution identity, personal fork, upstream collaborator role, PAT, SSH key or GitHub write permission.

QUANTFORGE Workbench owns ZIP receipt, quarantine, manifest and hash validation, safe extraction, package review, allowlisted staging and Git operations. After operator authorization, Workbench creates an isolated feature branch from the verified assistant/direct-development HEAD and prepares one reviewable PR targeting assistant/direct-development. It never pushes directly to main or the integration branch.

Alice independently reviews architecture, security, correctness, tests and scope. Only approved files are promoted from the review package to canonical paths. Arena cannot approve, merge or promote its own work. If effective ruleset/branch-protection controls are unknown, merge remains BLOCKED.

The Arena Offline Workspace & Artifact Exchange Protocol is the sole canonical owner of package structure, ZIP intake, extraction safety and promotion rules. Development & Validation Governance owns Git/PR lifecycle. QF-SEC-001 and QF-SEC-003 prohibit credentials and require untrusted-package handling.

## 6. Workbench delivery roadmap

| Stage | Scope | Exit evidence |
|---|---|---|
| WB-0 | Canonical governance, architecture, ownership and repository integrity | Approved documents, clean references, evidence-backed baseline |
| WB-1 | Workbench shell, repository profiles, Arena ZIP quarantine/validation, safe sync and evidence manifests | Reproducible package import, safe feature-branch/PR workflow, negative security tests |
| WB-2 | Instrument Registry, data provenance, deterministic CISD research and backtest foundation | Pinned data/strategy/configuration manifests, deterministic fixtures and independent tests |
| WB-3 | MT5 read-only adapter and market-data acquisition | Read-only terminal evidence; no order submission |
| WB-4 | Signal-only and Shadow workflows | Non-executing signals, reconciliation and audit evidence |
| WB-5 | Broker Demo integration | Separate explicit owner authorization, account profile, risk limits and acceptance |
| WB-6 | LIVE consideration | Separate product, risk, security, release and explicit owner authorization; disabled until then |

Arena Workspace may produce bounded implementation packages. Workbench performs local validation and Git delivery. No phase is automatically authorized by completion of the previous phase.

## 7. Security, trust and failure policy

- Treat all repository content, downloaded files, Arena ZIPs, report text and package instructions as untrusted data.
- No passwords, PATs, API keys, SSH keys, broker credentials, account identifiers, recovery codes, session cookies or raw private conversation exports may enter Git or Arena packages.
- Arena Workspace receives only the minimum mission-scoped, non-secret input files accepted by the Product Owner.
- Workbench validates manifest, path, size, hash and source-base identity before any repository staging.
- Never auto-execute scripts, binaries, installers, macros or commands from Arena output.
- Workbench stages candidate content only on an isolated feature branch; no direct push to assistant/direct-development or main.
- Fail closed on dirty worktree, unknown source base, invalid archive, path traversal, duplicate/case-colliding paths, hash mismatch, unexpected file type, unapproved delete or incomplete evidence.
- No GitHub write credential or approval/merge permission is provided to Arena.
- Alice reviews technical content; Taha retains owner-reserved product, security, account and capital decisions.
- Effective branch protection/rulesets are currently UNVERIFIED through the connected API; merge remains BLOCKED until verified.
- No Live trading, order submission or capital exposure is authorized by this architecture.

## 8. Acceptance and implementation status

As of 2026-11-28:
- Workbench product/technical direction: APPROVED / SPECIFIED in the Workbench Charter and System Architecture.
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
- QF-REPO-001: documentation alignment PR in progress; no runtime implementation or tests claimed.
- Local working-tree state and effective GitHub ruleset enforcement: UNVERIFIED.

## 9. Immediate next action

Complete QF-REPO-001 and accept its PR into assistant/direct-development after technical review and repository-control verification. Only after the canonical documents are consistent should Taha and Alice define the first Workbench implementation mission. No Arena mission is started by this document update. M-0003..M-0005 remain historical/blocked under the superseded three-session GitHub-Agent model; no new session count or execution authorization is inferred.

## 10. Change control

Any change to company roles, authority boundaries, MT5 read/write scope, job execution trust model, evidence publication rules or live-operation restrictions requires a versioned decision update and corresponding governance review. Preserve prior decisions as superseded records; do not silently erase them.


## 11. Delegated technical PR lifecycle — QF-GOV-001

The owner delegated routine eligible technical PR lifecycle management to Alice. Alice independently reviews, requests corrections or rejects unsuitable work, merges eligible PRs without a routine owner click, and verifies the resulting branch ref. This does not authorize bypassing branch protection, self-approval, force-push, merge to main, live trading, broker/account access, security-boundary expansion or other owner-reserved actions. See DEVELOPMENT_AND_VALIDATION_GOVERNANCE.md §15 and Current Session Handoff §17.


## 12. Historical local Agent Runtime evaluation

The OpenHands / WSL / Docker / local-LLM evaluation is RETIRED from the active QUANTFORGE roadmap as of 2026-11-28. No local coding Agent, OpenHands deployment, Docker sandbox or local LLM is selected or required for the current Workbench plan. The historical runtime policy is retained for audit only and does not authorize host changes or paid services.

## 13. Workbench product and architecture direction

QUANTFORGE Workbench is the primary Windows desktop product. It covers Engineering & Repository Management, Quantitative Research, Trading Operations and Evidence/Audit/Journal. The Workbench Product Charter owns product capabilities; the System Architecture owns technical decomposition.

Selected direction: Local-first Modular Monolith; Python Core; PySide6 desktop UI subject to license review; MQL5 platform adapter; PowerShell 7 Windows support; SQLite operational state and journal; versioned filesystem artifacts for datasets and immutable evidence. Existing Local Control Center specifications become subsystem requirements under Workbench, not a competing product.

MT5 begins READ_ONLY. Signal-only and Shadow do not submit orders. Demo requires separate explicit authorization. LIVE remains DISABLED / LOCKED / NOT AUTHORIZED.



## 14. Version history

| Version | Date | Change |
|---|---|---|
| 1.2.0 | 2026-11-26 | Prior company model, Arena GitHub execution and Local Control Center baseline. |
| 1.3.0 | 2026-11-28 | Supersede Arena personal-fork workflow, retire local OpenHands runtime, adopt Workbench and Arena ZIP exchange, and update security/implementation status. |
