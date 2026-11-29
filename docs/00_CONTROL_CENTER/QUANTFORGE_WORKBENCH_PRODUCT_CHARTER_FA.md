# QUANTFORGE Workbench — Product Charter

- Document ID: QF-WORKBENCH-CHARTER-001
- Version: 1.0.1
- Status: APPROVED PRODUCT / TECHNICAL DIRECTION; IMPLEMENTATION NOT STARTED
- Date: 2026-11-28
- Product Owner and final authority: Taha
- Technical owner: Alice, CTO / Chief Architect
- Canonical repository: tahanazliyan/QUANTFORGE-CISD
- Canonical path: docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_PRODUCT_CHARTER_FA.md

## 1. Purpose and product identity

QUANTFORGE Workbench is the primary Windows desktop application and operator workspace for the QUANTFORGE product. It unifies engineering and repository lifecycle management, quantitative research, trading-platform integration, controlled trading operations, and evidence/journal management behind one coherent local-first application.

Workbench is the product shell and workflow coordinator. It is not itself a broker, a single monolithic strategy algorithm, or a synonym for the deterministic backtest engine. Domain engines remain independently testable modules behind explicit interfaces and contracts.

## 2. Capability domains

### 2.1 Engineering and Repository Management
- Manage approved local working copies and repository profiles.
- Fetch, compare, stage, commit and integrate ordinary changes directly on `assistant/direct-development` under QF-GOV-002.
- Do not create routine task, feature, mission, audit or review-package branches, and do not open routine PRs. A temporary branch is an exception requiring Taha's explicit approval, a documented isolation reason and a cleanup point.
- A PR to `main` is created only for an explicitly owner-authorized release candidate; exact-SHA repository-quality checks and explicit owner approval are required before merge.
- Import Arena ZIP packages into quarantine; inspect manifests, hashes, paths and source-base identity.
- Validate documentation, schemas, tests, package integrity and repository synchronization.
- Provide safe update/upgrade workflows with backup, signature/hash verification, rollback and post-update health checks.
- Never silently overwrite dirty local work or push directly to `main`. Routine integration targets `assistant/direct-development` only after Alice's pre-commit technical review and applicable validation; `main` remains the owner-controlled release baseline.

### 2.2 Quantitative Research
- Multi-symbol and multi-timeframe analysis through a versioned Instrument Registry.
- Market-data source provenance, coverage, revisions, calendars and data-quality checks.
- Deterministic backtesting with explicit assumptions, transaction costs, spreads, commissions, slippage and execution constraints.
- Walk-forward, out-of-sample, robustness, sensitivity and stress analysis.
- Reproducible experiments with pinned source commit, strategy version, data manifest, configuration, engine version and output hashes.
- Multi-symbol research does not authorize portfolio allocation or cross-strategy capital management.

### 2.3 Trading Operations and MT5
- Connect to the installed MetaTrader 5 terminal through a replaceable, bounded adapter.
- Initial access is READ_ONLY: inspect terminal/build metadata and approved market-data exports only.
- Signal-only and Shadow are separate non-order-submitting modes.
- Paper simulation is distinct from a broker Demo account.
- Broker Demo operation requires a separate profile, explicit operator authorization, risk limits and acceptance evidence.
- LIVE remains DISABLED / LOCKED / NOT AUTHORIZED. No user-interface control may enable it by default or infer authorization from a successful connection or test.

### 2.4 Evidence, Audit and Trade Journal
- Store reproducible run manifests, logs, test outputs, market-data lineage and package provenance.
- Record all relevant opportunities and trades: wins, losses, skipped opportunities, rejected signals, missed setups and rule violations.
- Successful-trade reports are derived views, never the only retained records.
- Preserve immutable source identity and append-only audit history where practical.

## 3. Selected technical architecture

- Local-first Modular Monolith with explicit domain and adapter boundaries.
- Python is the primary application/core language.
- PySide6 is the selected desktop UI direction, subject to a documented license/compliance check before distribution.
- MQL5 is used for MetaTrader-side adapters and Expert Advisor components where separately authorized.
- PowerShell 7 is used for Windows host orchestration and administrative support, not as the primary domain engine.
- SQLite stores operational state, relational metadata, job history and trade-journal records.
- Versioned filesystem artifacts store large datasets, immutable evidence, reports, package payloads and reproducible experiment outputs. SQLite does not replace immutable artifact files.
- Existing CISD schemas, domain validators and Local Validation Bridge are reused; Workbench must not duplicate domain semantics.

## 4. Security and trust boundaries

- No passwords, PATs, API keys, SSH keys, broker credentials, recovery codes or session cookies in Git, ZIP packages, logs or test artifacts.
- Arena output is untrusted data. Import is quarantined, path-validated, hash-checked and never auto-executed.
- Workbench jobs are allowlisted and versioned. No arbitrary shell text, dynamic script body or user-supplied executable path.
- Fail closed on dirty worktrees, stale source base, invalid manifest, path traversal, duplicate paths, hash mismatch, unexpected file types or incomplete evidence.
- No Arena write permission to GitHub Canonical and no automatic merge.
- LIVE remains locked and outside current authorization.

## 5. Component boundaries

Workbench orchestrates independently testable components:
- Repository and Exchange subsystem.
- Data and Instrument subsystem.
- Deterministic CISD / strategy domain engines.
- Backtest and statistical evaluation subsystem.
- MT5 adapter and operating-mode controller.
- Risk and authorization gates.
- Evidence, audit and journal subsystem.
- Desktop presentation layer.

The presentation layer must not own strategy semantics, persistence rules, risk policy or broker execution logic.

## 6. Product lifecycle and implementation status

This charter records an approved product/technical direction. It does not claim that Workbench, its UI, its backtest engine, MT5 adapter, Demo workflow, update mechanism or LIVE controls have been implemented or validated.

Implementation must proceed in dependency order: repository integrity and package exchange; core contracts and persistence; deterministic research and backtest; MT5 read-only; signal/shadow; Demo only after explicit approval; LIVE only after a separate owner-approved product, risk, security and release decision.

## 7. Canonical ownership

This document owns the Workbench product identity, capability domains and product-level boundaries. The Product Master owns overall QUANTFORGE product scope. The System Architecture owns technical decomposition and interfaces. Decision Register owns decision IDs and status. Arena Offline Exchange Protocol owns the ZIP and promotion contract. Development Governance owns Git/PR lifecycle. Knowledge Index and File Catalog are navigation/inventory only.

## 8. Version history

| Version | Date | Change |
|---|---|---|
| 1.0.0 | 2026-11-28 | Establish Workbench as the primary Windows desktop product and define its four capability domains, stack direction, security boundaries and implementation-status constraints. |
| 1.0.1 | 2026-11-29 | Align repository operations with active QF-GOV-002: routine direct integration on assistant/direct-development; branches/PRs are exceptional or owner-authorized release-only. |