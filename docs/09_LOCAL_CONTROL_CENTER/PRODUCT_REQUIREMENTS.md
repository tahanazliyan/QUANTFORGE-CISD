# QUANTFORGE Local Control Center — Product Requirements

- Status: APPROVED ARCHITECTURE BASELINE / LOC-0 SPECIFIED / EXECUTABLE IMPLEMENTATION NOT STARTED
- Version: 0.4
- Target platform: Windows 10/11 x64
- Initial implementation: PowerShell 7 orchestration + Python task scripts; C# / WPF is a later GUI shell.
- Relationship to repository: Orchestration/presentation layer over the existing Local Validation Bridge; not a second source of truth or validator.
- Approval boundary: Owner-approved synthetic-first local orchestration only. No MT5 write access, broker/account access, automatic arbitrary Git operations or live trading.

## 1. Product Objective

Provide a local Windows desktop control panel for routine QUANTFORGE development operations: repository selection and inspection, safe synchronization, environment diagnostics, EA compilation, validation execution, and evidence review. Later releases may orchestrate Strategy Tester runs and compare reproducible research results.

The application must expose the existing scripts and documented workflows rather than silently reimplementing their business logic.

## 2. Core Navigation

1. Dashboard — repository/branch/commit state, environment readiness, latest validation status.
2. Repository Manager — register and select local repositories; show origin, current branch, HEAD, working-tree state, upstream divergence, and configured project paths.
3. Updates — inspect remote changes and apply safe fast-forward updates.
4. Build & Compile — discover MetaEditor and compile the configured EA entry point.
5. Validation — run approved local validation and regression tasks.
6. Evidence & Reports — browse JSON reports, compiler logs, hashes, timestamps, and copy a diagnostic bundle.
7. Settings — tool paths, repository registrations, execution policies, and log retention.

## 3. Repository Manager Requirements

- Support multiple explicitly registered local repositories; do not assume every repository is a QUANTFORGE-CISD checkout.
- Each registration stores a local path and expected remote URL. Display the detected remote and require an explicit confirmation before changing it.
- Show branch, HEAD commit, upstream branch, clean/dirty state, ahead/behind counts, and last successful sync.
- Permit opening the repository folder, remote repository page, current branch page, and local report folder.
- Never silently switch branches, rewrite history, delete files, or change remotes.
- Keep protected branches (including `main`) read-only by default in the UI. Branch protection in the application is an additional guard, not a substitute for GitHub-side protection.

## 4. Safe Update Workflow

Provide distinct actions:

### 4.1 Check Updates

Read-only operation:
- Fetch remote metadata without changing the working tree.
- Compare local HEAD with its upstream.
- Display incoming commits and changed-file summaries where available.
- Report whether the update is fast-forwardable, diverged, or blocked.
- Do not checkout, merge, pull, reset, clean, stash, or modify tracked/untracked files.

### 4.2 Update Repository

Before execution:
- Require a clean working tree, unless a future explicitly designed and reviewed workflow supports another state.
- Confirm the selected repository, branch, remote, target commit, and expected operation.
- Reject branch divergence and non-fast-forward updates.
- Use fast-forward-only semantics.
- Re-check repository identity and branch immediately before applying the update.
- Preserve a complete operation log and before/after commit identifiers.

Never use `reset --hard`, `git clean`, implicit stash, force push, automatic merge commits, or automatic branch switching. Never push to a remote as part of Update Repository.

## 5. Build and Validation

- Detect Git, Git Credential Manager, Python, MetaEditor, and the selected MT5 terminal path.
- Show detected executable paths and versions; allow user correction.
- Invoke only allowlisted, version-controlled local scripts with structured arguments.
- Do not execute arbitrary commands, scripts, or binaries merely because they appear in remote repository content.
- Show the exact approved operation before starting; support cancellation where technically safe.
- Provide an explicit allowlisted `Run CISD Reference Tests` action invoking `tools/cisd-validation/Run-CISDReferenceTests.ps1`; show the result and link the JSON/log evidence.
- Provide a separate `Validate CISD JSON Schemas` action invoking `tools/cisd-validation/validate_schema.py`; report a missing optional dependency as BLOCKED, not FAILED or PASSED.
- Distinguish CREATED, VALIDATED, REVIEWED, APPROVED, BLOCKED, and NOT_EXECUTED.
- A process exit code alone must not establish a successful compile; inspect the compiler result/log.
- Keep reports outside the Git working tree by default.

## 6. Evidence and Diagnostics

- Retain timestamped JSON reports and relevant logs.
- Record repository URL, branch, commit, working-tree state, tool versions, command profile, result status, and hashes of relevant inputs/outputs.
- Provide copy/export of a diagnostic summary with secrets and credential material excluded.
- Do not collect passwords, tokens, account identifiers, or trading-account data.
- Clearly distinguish local validation from broker/demo/live execution evidence.

## 7. Future Strategy Tester Workflows

Later phases may add:
- Versioned Test Manifests (symbol, timeframe, date range, model/configuration, data source, execution profile, seed, and test build).
- Launch and monitor MT5 Strategy Tester jobs.
- Store test artifacts outside the source tree and index them by manifest and source commit.
- Compare runs only when their manifests are compatible.
- Produce reproducible reports for IS/validation/OOS and prevent accidental OOS reuse.
- No automatic promotion of a model or configuration to live trading.

This phase is NOT part of the initial desktop application release.

## 8. Security and Execution Boundaries

- No AutoTrading enablement, order placement, account control, or live position management.
- No arbitrary remote command execution.
- The local application must not automatically push, create/merge PRs or write protected branches. Any future evidence-export workflow is separate, explicit and allowlisted. Alice's QF-GOV-001 PR authority is governed outside this application.
- No destructive filesystem cleanup.
- Explicit user confirmation for local job execution and every state-changing local operation.
- Least-privilege filesystem access, operation audit trail, and a global execution stop control.
- Treat repository files and remote metadata as untrusted input.
- The GUI is an orchestration and presentation layer; the scripts, schemas, manifests, and repository remain authoritative.

## 9. Delivery Phases

- Phase 0 / LOC-0 — requirements traceability, threat model, versioned job registry, manifest/report contracts and positive/negative acceptance tests using synthetic fixtures.
- Phase 1 — Read-only dashboard, repository registration, environment diagnostics, and Check Updates.
- Phase 2 — Confirmed fast-forward Update Repository, Local Validation Bridge integration, and one-click CISD Reference Tests / JSON Schema validation.
- Phase 3 — Compile and validation history, evidence browser, diagnostic export.
- Phase 4 — Strategy Tester job manifests, execution, and result comparison.
- Phase 5 — Optional research workflow integrations, subject to separate review.

## 10. Acceptance Principles

- A dirty working tree blocks Update Repository without modifying local content.
- A diverged branch is reported and never force-reconciled.
- Check Updates is read-only with respect to the working tree.
- Every state-changing operation displays its target and records before/after state.
- A failed or indeterminate operation is never reported as successful.
- The CISD Reference Tests action invokes only the version-controlled allowlisted runner and retains its JSON/log evidence outside the source tree.
- The JSON Schema action validates the Draft 2020-12 schema plus positive and negative smoke cases; missing dependencies are reported as BLOCKED.
- No UI action can bypass Risk, Execution, or Live-activation governance in the EA project.


---

## 11. Approved architecture decisions — 2026-11-24

The company operating model and Local Evidence Pipeline baseline are approved by the project owner. This section records the requirements delta; the canonical rationale and architecture are maintained in:

`docs/00_CONTROL_CENTER/QUANTFORGE_COMPANY_OPERATING_MODEL_AND_LOCAL_EVIDENCE_PIPELINE_FA.md`

Decision register: `docs/00_CONTROL_CENTER/QUANTFORGE_DECISION_REGISTER_FA.md`.

### 11.1 Approved direction

- Three operating pillars: AI Workforce, Local Operations, Knowledge & Evidence.
- Three primary roles: Taha (Founder/CEO/Product & Capital Owner), Alice (CTO/Chief Architect/Technical Director), Arena (AI Engineering & Research Employee).
- Arena may perform substantial bounded engineering and research work through mission briefs, acceptance criteria, sanitized inputs, tests and PR delivery.
- No local AI model or AI API is a dependency of the local application.
- First implementation candidate: PowerShell 7 orchestration + Python task scripts; C#/WPF is a later GUI shell.
- First MT5 integration is read-only data export/inspection.
- GitHub publication is a separate explicit allowlisted export, never an automatic arbitrary push.

### 11.2 Additional first-prototype requirements

The first prototype must:
- execute only registered job IDs and versioned scripts from an explicit allowlist;
- execute tasks sequentially unless a future dependency declaration explicitly permits safe parallel execution;
- support synthetic fixtures without MT5 or account access;
- capture stdout, stderr, exit code, timeout, timestamps and per-task status;
- produce a machine-readable JSON run manifest plus human-readable Markdown report;
- hash inputs and outputs using SHA-256 and verify hashes before export;
- record source commit, branch, environment and tool versions;
- keep reports outside the Git working tree by default;
- classify missing prerequisites as BLOCKED and ambiguous results as INDETERMINATE;
- reject unexpected output paths and exclude secrets/personal/account data;
- require explicit review before any artifact is copied to a GitHub delivery branch.

### 11.3 Explicitly out of scope for first prototype

- Arbitrary shell command entry or execution of unreviewed repository scripts.
- Broker login, account control, order placement, modification or closure.
- AutoTrading activation or live trading.
- Automatic Git push, PR creation/merge without a separate approved workflow.
- Strategy Tester automation.
- WPF GUI implementation before the CLI/PowerShell prototype is accepted.
- Raw ChatGPT export ingestion or upload; the historical export-recovery work remains paused and untouched.

### 11.4 Status

This is an approved product/architecture direction, not a completed implementation. Detailed threat model, job schema, report schema and acceptance tests are required in LOC-0 before Arena receives implementation authority.


## 12. LOC-0 status and authority clarification — 2026-11-25

- Product/architecture direction is APPROVED; LOC-0 specification and acceptance contract are SPECIFIED and merged. Executable implementation and fixture execution remain NOT STARTED / NOT EXECUTED.
- LOC-0 is the specification and acceptance-contract gate. LOC-1 is the first executable PowerShell/Python prototype using synthetic fixtures.
- Existing Local Validation Bridge scripts remain authoritative for their documented CISD validation tasks. LOC-0 defines an orchestration envelope; it must not clone schema, semantic or CISD domain logic.
- Canonical LOC-0 specification: docs/09_LOCAL_CONTROL_CENTER/LOC-0_SPECIFICATION_AND_ACCEPTANCE.md.
- The former top-level PROPOSED status is superseded. Further LOC-1 implementation details remain gated by the synthetic prototype acceptance cycle.
- The local app has no implicit permission to push/merge GitHub changes. Alice's QF-GOV-001 delegated technical PR workflow is a separate governance process.


## Workbench subsystem alignment — 2026-11-28

The former Local Control Center requirements are retained as a bounded Workbench subsystem, principally repository orchestration, safe job execution, validation and evidence workflow. They do not define the Workbench desktop shell or override its selected Python Core / PySide6 architecture.

The Workbench UI must call allowlisted application services. It must not embed arbitrary PowerShell execution or duplicate the CISD domain validators. The Arena ZIP import, quarantine and promotion workflow is governed by the Arena Offline Workspace & Artifact Exchange Protocol.

Status remains specification-only unless a commit-bound implementation and test report proves otherwise.
