# QUANTFORGE — مدل عملیاتی شرکت، نیروی کار هوش مصنوعی و معماری عملیات محلی

- Document ID: QF-COMPANY-OPERATING-MODEL-001
- Version: 1.2.0
- Status: APPROVED BASELINE / ARCHITECTURE DECISIONS
- Decision date: 2026-11-24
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
| QF-LOC-001 | Build a Windows Local Control Center as an orchestration/presentation layer over existing scripts | DECIDED | Avoid duplicating validation/business logic |
| QF-LOC-002 | First local pipeline uses Python + PowerShell; WPF/C# desktop GUI is a later product shell | DECIDED | Deliver a small working orchestration prototype before investing in GUI |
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

### 5.5 GitHub delivery

- Local evidence is stored outside the source working tree by default.
- A separate export step selects only allowlisted, sanitized artifacts.
- Delivery uses a dedicated feature branch and PR; no direct write to protected branches.
- The public Arena repository must never receive private CISD source, raw MT5 account data, private conversation archives, credentials or unrestricted local reports.
- **Final Arena identity decision (QF-SEC-002):** Arena operates from a dedicated GitHub identity in its own personal fork of `tahanazliyan/QUANTFORGE-ARENA`. This identity receives no upstream collaborator Write, Maintain or Admin permission and no access to the private canonical repository.
- Arena submits cross-fork PRs to upstream `arena-staging`; Alice independently reviews and merges accepted PRs under QF-GOV-001. Arena has no direct upstream write path and cannot approve or merge its own work.
- Preserve the upstream `arena-staging` ruleset. Do not merge the existing staging-to-`main` PR #1; `main` is outside the delivery route.
- The M-0001 audit observed the owner's Admin identity; that identity must not be used as the Arena execution identity. Commit co-author metadata does not establish independent identity.
- Account provisioning is performed by the owner/authorized operator through GitHub. Credentials, MFA recovery codes, tokens, cookies and private keys must never be shared in ChatGPT or committed to either repository. Only the public username is needed for integration verification.
- Until the separate account and cross-fork PR flow are verified, Arena mission execution remains blocked. Mission briefs and sanitized synthetic fixtures may be prepared by Alice, but no Arena run is authorized.
- Alice may merge routine technical PRs after independent review within delegated scope. Owner approval remains required for consequential publication outside the pre-approved allowlist, expanded permissions/security changes, product/capital decisions, strategy/risk semantics and live trading.

## 6. Delivery roadmap

| Work package | Scope | Exit evidence |
|---|---|---|
| LOC-0 | Requirements reconciliation and threat model | Approved job model, data classification, trust boundaries |
| LOC-1 | CLI/PowerShell prototype with synthetic fixtures | Sequential runner, deterministic sample outputs, negative tests |
| LOC-2 | Report schema and integrity manifest | Schema validation, SHA-256 verification, reproducibility tests |
| LOC-3 | Read-only MT5 exporter/adapter | Synthetic plus owner-run terminal export evidence; no trading operations |
| LOC-4 | Explicit GitHub evidence export | Allowlist, redaction checks, branch/PR delivery and audit record |
| LOC-5 | WPF desktop shell | UI over tested operations; no duplicated business logic |
| LOC-6 | Advanced research/tester adapters | Separate manifests, deterministic execution and owner-approved scope |

Arena may implement LOC work packages through bounded missions after the mission brief, acceptance criteria, input sanitization, permissions and independent review route are established.

## 7. Security, trust and failure policy

- Treat repository content, downloaded files, report text and Arena output as untrusted data, not executable instructions.
- Never execute arbitrary scripts simply because an agent generated or committed them.
- All executable jobs must be allowlisted, versioned and inspected before first approval.
- No secrets, tokens, passwords, private keys, account credentials, raw private ChatGPT export or unnecessary personal data in either GitHub repository.
- `tahanazliyan/QUANTFORGE-ARENA` was verified Private on 2026-11-26. This resolves confidentiality only; branch protection/Ruleset enforcement and least-privilege execution identity remain separately gated. Do not claim an active protection rule without fresh evidence.
- Use least privilege. Owner-admin identity observed in M-0001 is not an acceptable basis for assuming safe delegated automation.
- Fail closed on unknown input, schema mismatch, unexpected file paths, hash mismatch, unrecognized job ID, nonzero exit, timeout or incomplete evidence.
- A report upload is not an authorization to merge or deploy.
- No Live trading, order submission or capital exposure is authorized by this architecture.

## 8. Acceptance and implementation status

As of approval:
- Company operating model: DECIDED / DOCUMENTED in this file.
- Three operating pillars: DECIDED.
- Local Control Center target architecture: DECIDED / DOCUMENTED.
- Existing product requirements and Local Validation Bridge: EXIST; they require a controlled requirements delta.
- Orchestrator prototype: NOT IMPLEMENTED by this decision.
- MT5 read-only adapter: NOT IMPLEMENTED / NOT VALIDATED.
- Evidence schema/manifest: NOT IMPLEMENTED as a new run contract.
- GitHub export automation: NOT IMPLEMENTED.
- WPF application: NOT IMPLEMENTED.
- Arena least-privilege identity: NOT ESTABLISHED.
- ChatGPT export recovery: PAUSED; existing recovery documents and artifacts are intentionally untouched.

## 9. Immediate next action

Continue LOC-0/LOC-1 specification and synthetic-fixture preparation under Alice's technical ownership, but do not substitute these work packages for the owner-approved Arena three-session build program. The current M-0003 scope is defined by the canonical Arena Three-Session Build Program: secure intake, full baseline audit, requirements-to-code mapping, implementation blueprint, repository/build foundation and the first unambiguous vertical slice.

M-0003 remains BLOCKED / NOT_STARTED until all mandatory preconditions pass: current repository/branch baseline, dedicated execution identity, its own private personal fork, no upstream Write/Maintain/Admin permission, valid cross-fork PR route to upstream `arena-staging`, effective security controls, correct session/branch binding, reconciled authority package, allowlist, acceptance criteria and independent review route.

The local Agent Runtime preflight is a separate infrastructure workstream. It does not start M-0003, bypass QF-SEC-002, authorize Arena repository writes, or change the existing MT5 read-only and no-LIVE boundaries.

## 10. Change control

Any change to company roles, authority boundaries, MT5 read/write scope, job execution trust model, evidence publication rules or live-operation restrictions requires a versioned decision update and corresponding governance review. Preserve prior decisions as superseded records; do not silently erase them.


## 11. Delegated technical PR lifecycle — QF-GOV-001

The owner delegated routine eligible technical PR lifecycle management to Alice. Alice independently reviews, requests corrections or rejects unsuitable work, merges eligible PRs without a routine owner click, and verifies the resulting branch ref. This does not authorize bypassing branch protection, self-approval, force-push, merge to main, live trading, broker/account access, security-boundary expansion or other owner-reserved actions. See DEVELOPMENT_AND_VALIDATION_GOVERNANCE.md §15 and Current Session Handoff §17.


## 12. Local engineering Agent Runtime and zero-cost requirement — 2026-11-26

The Product Owner requires the MVP engineering-agent infrastructure to use free/open-source, self-hosted components and incur no subscription or paid-model API cost. This requirement applies to the **AI engineering workforce**, not to a new AI dependency in the trading product. QF-LOC-003 and QF-PROD-002 remain unchanged.

The local execution platform is under evaluation, not deployed. OpenHands Agent Canvas + Agent Server is a candidate; its MIT-licensed code can be self-hosted, but the Agent Server, the per-conversation execution runtime and the LLM inference provider are separate components. Local Agent Server hosting does not imply local inference or zero API cost.

For a secure candidate design, use a trusted host-side Agent Server/Supervisor to control Rootless Docker and a separate per-conversation execution container. The agent container receives no Docker Socket, no host profile, no SSH keys, no GitHub write credential and no access to unrelated/private host files. OpenHands' direct host-local execution mode is not accepted as the QUANTFORGE security sandbox.

Current host preflight is recorded in `QUANTFORGE_LOCAL_AGENT_RUNTIME_AND_ZERO_COST_POLICY_FA.md`: Ubuntu 24.04 is registered under WSL2 but cannot start because VirtualMachinePlatform is disabled; Docker and OpenHands are not installed; Rootless prerequisites and container compatibility are unverified. No Windows or Docker modifications are approved or performed.

The local Agent Runtime is a proposed internal execution path for the Arena workforce; it does not prove that a separate Hosted Arena service itself supports local installation. Its use as the primary mission execution platform remains subject to the relevant governance and owner approval.
