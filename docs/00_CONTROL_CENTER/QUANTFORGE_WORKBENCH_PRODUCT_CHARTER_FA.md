# QUANTFORGE Workbench — Product Charter

- Document ID: QF-WORKBENCH-CHARTER-001
- Version: 1.1.4
- Status: APPROVED PRODUCT / TECHNICAL DIRECTION; FOUNDATION SHELL ACCEPTED; WB1-M03 MISSION ACCEPTED / PAYLOAD INTEGRATED; REMAINING CAPABILITY DOMAINS NOT IMPLEMENTED
- Date: 2026-12-08
- Product Owner and final authority: Taha
- Technical owner: Alice, CTO / Chief Architect
- Canonical repository: tahanazliyan/QUANTFORGE-CISD
- Canonical path: docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_PRODUCT_CHARTER_FA.md

## 1. Purpose and product identity

QUANTFORGE Workbench is the primary Windows desktop application and operator workspace for the QUANTFORGE product. It provides seven bounded capability domains: Engineering & Repository Management; Product Intake & Warehouse; Quantitative Research; Strategy Development & Validation; MT5 Operations; Evidence, Audit & Journal; and Arena Workspace & Artifact Exchange. These domains are delivered within one coherent Local-first Modular Monolith, not as seven separate products or microservices.

Workbench is the product shell and workflow coordinator. It is not itself a broker, a single monolithic strategy algorithm, or a synonym for the deterministic backtest engine. Domain engines remain independently testable modules behind explicit interfaces and contracts.

## 2. Capability domains

### 2.1 Engineering & Repository Management
- Manage approved local working copies, repository profiles and canonical source identity.
- Fetch, compare, stage, commit and integrate ordinary changes directly on `assistant/direct-development` under QF-GOV-002.
- Do not create routine task, feature, mission, audit or review-package branches, and do not open routine PRs. A temporary branch is an exception requiring Taha's explicit approval, a documented isolation reason and a cleanup point.
- A PR to `main` is created only for an explicitly owner-authorized release candidate; exact-SHA repository-quality checks and explicit owner approval are required before merge.
- Validate documentation, schemas, tests, package integrity and repository synchronization.
- Provide safe update/upgrade workflows with backup, integrity verification, rollback and post-update health checks.
- Never silently overwrite dirty local work or push directly to `main`. Routine integration targets `assistant/direct-development` only after Alice's pre-commit technical review and applicable validation; `main` remains the owner-controlled release baseline.

### 2.2 Quantitative Research
- Manage qualified market-data inputs, source provenance, coverage, revisions, calendars and data-quality evidence.
- Support multi-symbol and multi-timeframe analysis through a versioned Instrument Registry.
- Run deterministic experiments and backtests with explicit assumptions, spreads, commissions, slippage and execution constraints.
- Support walk-forward, out-of-sample, robustness, sensitivity and stress analysis.
- Pin source commit, strategy version, data manifest, configuration, engine version and output hashes for reproducibility.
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

### 2.5 Product Intake & Warehouse
- Register incoming product files, datasets, tools and research assets without modifying the received original bytes.
- Preserve immutable originals and versions; create separate quarantined inspection/extraction copies and separate engineering working copies.
- Record source identity, provenance, intake time, classification, size, SHA-256 and inspection outcome. Hash integrity is not authenticity, authorization, correctness or safety.
- Apply path/size/type checks, secret and unsafe-content inspection, and relevant license/dependency checks before technical qualification.
- Register a product/version only after its qualification requirements and evidence are satisfied. Never silently overwrite an existing version.
- Keep large raw inputs and private datasets outside Git; never auto-execute or auto-promote an intake artifact.
- Detailed lifecycle states, schema contracts, retention and promotion rules require a separate Warehouse architecture specification.

### 2.6 Strategy Development & Validation
- Maintain versioned strategy requirements, terminology, specifications, invariants and acceptance criteria.
- Separate strategy semantics from research execution, platform adapters, risk policy and presentation.
- Require deterministic reference fixtures, positive/negative/boundary tests and independent validation evidence.
- Distinguish software correctness, empirical/statistical support, release eligibility and owner authorization.
- No strategy rule is approved merely because it compiles, backtests or appears in a UI. CISD semantics remain governed by the separate CISD Strategy Specification and its approval status.

### 2.7 Arena Workspace & Artifact Exchange
- Design bounded missions with explicit scope, source SHA, acceptance criteria, test commands, evidence requirements and stop conditions.
- Arena is a non-canonical producer and returns structured ZIP packages; it receives no Canonical write, approval or merge authority and no secrets.
- Quarantine packages before inspection. Validate manifest, source-base identity, hashes, paths, file types and size limits; reject unsafe paths and never auto-execute payloads.
- Alice independently reviews the package, tests, provenance and complete proposed diff. Accepted allowlisted files are integrated directly on `assistant/direct-development` under QF-GOV-002.
- A PR to `main` requires Taha's explicit release-candidate authorization. The Arena exchange protocol remains the canonical owner of package structure and intake security.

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

Workbench orchestrates independently testable capability modules and supporting components:
- Engineering and Repository Management.
- Product Intake and Warehouse.
- Quantitative Research.
- Strategy Development and Validation.
- MT5 Operations and operating-mode controller.
- Evidence, Audit and Journal.
- Arena Workspace and Artifact Exchange.
- Shared risk/authorization gates, persistence adapters and desktop presentation.

These are logical capability boundaries inside the Modular Monolith. They do not mandate separate processes or services.

The presentation layer must not own strategy semantics, persistence rules, risk policy or broker execution logic.

## 6. Product lifecycle and implementation status

This charter records an approved product/technical direction. WB1-M01 has delivered and accepted the bounded Foundation Shell (application entry point, main window, navigation, capability registry, initial Dashboard, truthful placeholders and read-only System Status). It does not claim that the seven capability-domain feature sets, full Workbench, Arena ZIP importer, backtest engine, MT5 adapter, Demo workflow, update mechanism or LIVE controls are implemented or validated. PySide6 distribution/license review remains open.

Implementation must proceed in dependency order: repository integrity and package exchange; core contracts and persistence; deterministic research and backtest; MT5 read-only; signal/shadow; Demo only after explicit approval; LIVE only after a separate owner-approved product, risk, security and release decision.

## 7. Canonical ownership

This document owns the Workbench product identity, seven capability domains and product-level boundaries. The Product Master owns overall QUANTFORGE product scope and the higher-level four-group product capability model. The System Architecture owns technical decomposition, module boundaries and interfaces. Decision Register owns decision IDs and status. Arena Offline Exchange Protocol owns the ZIP and promotion contract. Development Governance owns Git/PR lifecycle. Knowledge Index and File Catalog are navigation/inventory only.

## 8. Version history

| Version | Date | Change |
|---|---|---|
| 1.0.0 | 2026-11-28 | Establish Workbench as the primary Windows desktop product and define its four capability domains, stack direction, security boundaries and implementation-status constraints. |
| 1.0.1 | 2026-11-29 | Align repository operations with active QF-GOV-002: routine direct integration on assistant/direct-development; branches/PRs are exceptional or owner-authorized release-only. |
| 1.1.0 | 2026-11-29 | Expand the Workbench capability model to seven bounded domains; establish Product Intake & Warehouse, Strategy Development & Validation and Arena Workspace & Artifact Exchange boundaries; clarify single-Modular-Monolith delivery. |

## 9. Implementation acceptance update — 2026-12-02

WB1-M01 delivered and accepted the bounded Foundation Shell only: application entry point, Qt main window, navigation, typed capability registry, initial Dashboard, truthful placeholder pages and read-only System Status. The seven capability-domain feature sets, full Workbench workflows, Arena ZIP importer, backtest/research engines, MT5 adapter, Demo workflow, update mechanism and LIVE controls remain NOT IMPLEMENTED. The PySide6 distribution/license review remains an open release gate. Successful local installation and GUI execution do not establish redistribution permission.

| Version | Date | Change |
|---|---|---|
| 1.1.1 | 2026-12-02 | Record acceptance of the bounded WB1-M01 Foundation Shell; preserve NOT IMPLEMENTED status for capability features and the Arena importer; keep PySide6 distribution/license review open. |


## 10. WB1-M03 Owner-acceptance checkpoint before payload integration — 2026-12-08 (historical snapshot; superseded by §11)

WB1-M03 Job Center & In-Memory Job Lifecycle has been **OWNER ACCEPTED / MISSION CLOSED** by Taha. All 16 Mission acceptance criteria are accepted; AC-016 is **VERIFIED / PASS** based on the exact R2-TESTFIX package and genuine Windows 10 x64 GUI evidence. The Windows run used Python 3.14.7, PySide6/Qt 6.12.0, passed pip check, passed 205/205 tests, exited the GUI with code 0, and recorded Job State PASSED separately from Runtime Health HEALTHY. Alice independently verified the evidence bundle and both screenshot files.

At the moment of this Owner-acceptance checkpoint, the M03 payload had not yet been integrated; its seven CREATE and three MODIFY paths were pending controlled integration on `assistant/direct-development`. The later integration outcome is recorded in §11. The seven Workbench capability-domain feature sets remain NOT IMPLEMENTED; Stage 1 remains IN PROGRESS; PySide6 distribution/license review remains OPEN. MT5 remains READ_ONLY; Demo NOT AUTHORIZED; LIVE DISABLED / LOCKED / NOT AUTHORIZED.

| Version | Date | Change |
|---|---|---|
| 1.1.2 | 2026-12-08 | Record Owner acceptance of WB1-M03 and AC-016 verification; explicitly distinguish Mission acceptance from pending canonical payload integration. |

## 11. WB1-M03 canonical integration update — 2026-12-08

WB1-M03 Job Center & In-Memory Job Lifecycle remains **OWNER ACCEPTED / MISSION CLOSED** and is now **INTEGRATED** into the canonical development branch `assistant/direct-development` by exact-scope commit [`eaa70e7abe3d942e7317561f0cc1d5f671fb2d53`](https://github.com/tahanazliyan/QUANTFORGE-CISD/commit/eaa70e7abe3d942e7317561f0cc1d5f671fb2d53). The commit contains exactly the ten approved Mission paths (seven CREATE and three MODIFY), with no dependency or out-of-scope change. The accepted R2 package SHA-256 is `49cd014d0433d789bcd49d42fe4e6dde6d635a7229aa4738bbf748657b83bab3`. The Owner's Windows test suite passed 205/205 before commit, and GitHub Repository Quality push run #155 plus its PR check both succeeded on the exact commit SHA.

This integration does not complete QF-WB-6 Stage 1. WB1-M04 remains NOT STARTED; the seven capability-domain feature sets and Arena importer remain NOT IMPLEMENTED; PySide6 distribution/license review remains OPEN. `main` remains unchanged; no release or trading authorization is implied. MT5 remains READ_ONLY; Demo NOT AUTHORIZED; LIVE DISABLED / LOCKED / NOT AUTHORIZED.

| Version | Date | Change |
|---|---|---|
| 1.1.3 | 2026-12-08 | Record exact-scope WB1-M03 payload integration and exact-SHA Repository Quality CI success; retain Stage 1 and capability-domain limitations. |
| 1.1.4 | 2026-12-08 | Clarify that §10 is the pre-integration Owner-acceptance snapshot and §11 records the later successful integration, removing an apparent chronology contradiction. |
