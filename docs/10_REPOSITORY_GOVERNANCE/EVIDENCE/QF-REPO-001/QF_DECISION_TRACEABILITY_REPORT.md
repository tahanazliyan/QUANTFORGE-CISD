# QF-REPO-001 — Decision Traceability Report

- Evidence ID: QF-REPO-001-EV-04
- Baseline Decision Register: v1.13.0
- Baseline HEAD: ae6d85dd96cd7856a47ff33eb874c3e2a9a34f29

> Historical scope: Sections 1–5 preserve the initial baseline/proposal snapshot. Section 6 is the prior QF-GOV-002 checkpoint; Section 7 below records the current second-pass traceability result. Older PR/fork wording in earlier sections is not current workflow.

## 1. Existing decisions retained

| Decision | Baseline status | Disposition in new architecture |
|---|---|---|
| QF-GOV-001 | DECIDED | Retain Alice's delegated technical PR lifecycle within scope; merge remains subject to verified repository controls. |
| QF-SEC-001 | DECIDED | Retain sanitized, mission-scoped inputs and prohibition on credentials/raw private exports. |
| QF-EVD-002 | DECIDED | Retain allowlisted GitHub export through isolated feature branch and PR. |
| QF-ARENA-001 | DECIDED | Retain Arena as a non-canonical engineering/research producer. |
| QF-ARENA-004 | DECIDED | Retain research/validation boundaries; strategy semantics and live execution remain gated. |
| QF-ARENA-005 | DECIDED | Retain reproducible evidence and independent review requirements. |
| QF-ARENA-007 | DECIDED | Retain Arena-first production role, revised to Arena Workspace ZIP output; Alice remains architect/reviewer. |
| QF-PROD-001..005 | APPROVED | Retain owner-approved product boundaries, including Local-first, staged autonomy and LIVE disabled. |

## 2. Decisions superseded for the current execution model

| Decision | Baseline statement | New status and replacement |
|---|---|---|
| QF-SEC-002 | Dedicated Arena GitHub identity, personal fork and cross-fork PR | SUPERSEDED for current workflow by QF-ARENA-008 and QF-SEC-003. No Arena GitHub write identity is required. |
| QF-ARENA-002 | Private Arena execution repository as prerequisite for authority-pack transfer | SUPERSEDED for current workflow. Arena Workspace receives only scoped non-secret inputs under owner-accepted data boundary. |
| QF-ARENA-003 | Exactly three Arena sessions M-0003..M-0005, each creating its own PR | SUPERSEDED as the active delivery program. Old mission records remain historical; no new session count is authorized by this audit. |
| QF-AGENT-001 | Engineering-agent MVP must be self-hosted/free | SUPERSEDED as an implementation approach because no local Agent Runtime is selected. No new paid subscription/API is authorized by this status change. |
| QF-AGENT-002..007 | OpenHands/Canvas/Server/WSL/Docker runtime candidates and constraints | SUPERSEDED / RETIRED from active roadmap. Retain the source document as historical engineering research. |
| QF-ARCH-005 | Local Control Center as distinct allowlisted orchestrator/presentation layer | SUPERSEDED as a separate product identity; its useful capabilities become Workbench subsystems under QF-WB-001. |

## 3. Initial decisions proposed for registration — historical snapshot

| Proposed ID | Decision | Status |
|---|---|---|
| QF-WB-001 | QUANTFORGE Workbench is the primary Windows desktop product, covering Engineering/Repository Management, Quantitative Research, Trading Operations, and Evidence/Audit/Journal. | APPROVED DIRECTION |
| QF-WB-002 | Select Local-first Modular Monolith, Python Core, PySide6 UI subject to license review, MQL5 platform adapter, PowerShell 7 host support, SQLite operational state/journal and versioned filesystem artifacts. | APPROVED TECHNICAL DIRECTION |
| QF-ARCH-003 | SQLite owns operational relational state and journal records; filesystem owns versioned large datasets and immutable evidence artifacts. | DECIDED |
| QF-ARENA-008 | Arena operates as an isolated Workspace producer that returns a structured ZIP; Workbench performs quarantine, validation and staging; accepted allowlisted files are directly integrated under QF-GOV-002. Exceptional PRs are governed by QF-GOV-001 only. | APPROVED WORKFLOW |
| QF-SEC-003 | Arena ZIPs are untrusted; no credentials; secure extraction, hash/path validation, no auto-execution, isolated feature branch and explicit operator approval are mandatory. | DECIDED |

## 4. Owner-reserved gates

- PySide6 distribution license/compliance check is a pre-distribution gate, not a blocker to the selected architecture direction.
- Arena Workspace capacity (10,000 files / 128.0 MB) is accepted by the owner without additional test; this remains an owner-reported platform assumption.
- Arena Workspace use for non-secret project materials is accepted by the owner. This does not authorize secrets, credentials, broker/account data or unnecessary personal data.
- MT5 READ_ONLY remains the initial integration boundary.
- Signal-only and Shadow remain non-order-submitting modes.
- Demo requires a separate explicit authorization and profile.
- LIVE remains DISABLED / LOCKED / NOT AUTHORIZED.
- No paid subscription or paid model API is approved by this audit.

## 5. Traceability note

Decision status is distinct from specification, implementation, execution, validation and release authorization. No new decision in this report claims implementation or validation.

QF-ARCH-006 remains the separate read-only MT5 adapter decision; it is not the persistence decision. The persistence partition is QF-ARCH-003.

## 6. Current decision register and QF-GOV-002 traceability — 2026-11-28

- Latest Decision Register after second-pass correction: v1.14.4, 48 table rows, 48 unique IDs, 0 duplicates; 33 DECIDED, 13 SUPERSEDED and 2 APPROVED.
- QF-GOV-001 is retained as DECIDED but narrowed to exceptional PRs explicitly authorized by Taha. It no longer requires PRs for routine work.
- QF-GOV-002 is DECIDED / ACTIVE and records direct routine integration on assistant/direct-development; no routine task branches or PRs to the integration branch; internal technical review; push-triggered repository-quality CI; main remains owner-controlled.
- QF-EVD-002 now means explicit allowlisted delivery to the canonical integration branch under QF-GOV-002, not mandatory feature-branch/PR export.
- QF-ARENA-008 and QF-SEC-003 retain the ZIP quarantine, manifest/hash/path/size validation, no-auto-execution and Alice review requirements; accepted allowlisted files are directly integrated on assistant/direct-development.
- QF-SEC-002, old personal-fork/cross-fork PR, and Arena self-promotion are SUPERSEDED for the current Workspace ZIP execution model.
- Decision status remains distinct from implementation, execution, validation and release authorization. No trade semantics, risk boundaries or Live authorization changed.

## 7. Semantic and decision-provenance second pass — 2026-11-28

- QF-GOV-001 remains DECIDED / exceptional PR lifecycle only; QF-GOV-002 remains DECIDED / ACTIVE for routine direct integration on assistant/direct-development.
- QF-EVD-002 means explicit allowlisted direct integration under QF-GOV-002; it does not mandate a feature branch or routine PR.
- QF-ARENA-007 is the current bounded Arena Workspace producer decision: structured ZIP output, Workbench quarantine/validation, Alice review and direct integration. Its register short title was corrected to remove the stale implication of mandatory PR review.
- QF-ARENA-008 and QF-SEC-003 own ZIP structure, trust boundaries, quarantine, hash/path/size checks, no auto-execution and no Arena GitHub write/approval/merge authority.
- QF-SEC-002 and QF-ARENA-002/003 remain SUPERSEDED for the active workflow. Historical personal-fork references in old handoff records are retained only under the Handoff historical-state rule.
- QF-LOC-001/002 are SUPERSEDED by the Workbench shell direction. LOC-0 remains a canonical Local Operations subsystem specification; LOC-1 is HISTORICAL / SUPERSEDED as the primary application plan.
- QF-AGENT-001..007 remain SUPERSEDED / RETIRED from the active roadmap; OpenHands/WSL/Docker are not selected or required.
- Product Master v0.3.0 remains APPROVED BASELINE. System Architecture v0.3.1 remains TECHNICAL BASELINE / NOT IMPLEMENTED AS A COMPLETE SYSTEM. Company Operating Model v1.4.2 remains APPROVED BASELINE. Workbench Charter remains APPROVED PRODUCT DIRECTION / NOT IMPLEMENTED.
- CISD Strategy Specification remains DRAFT / NOT APPROVED. No RP proposal, contract status or validator result confers strategy approval, empirical performance, Demo permission or LIVE authorization.
- Decision Register table: 48 entries / 48 unique IDs / no duplicates; 33 DECIDED / 13 SUPERSEDED / 2 APPROVED. This is decision-index integrity, not a statement that all decisions are implemented or validated.
