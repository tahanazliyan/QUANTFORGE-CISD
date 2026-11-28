# QUANTFORGE — Decision Register (Company, Product & Architecture)

- Document ID: QF-DECISION-REGISTER-001
- Version: 1.14.0
- Status: ACTIVE
- Last updated: 2026-11-28

## Canonical rule

This register is an index of decision IDs, not a duplicate specification. Full rationale and scope live in their respective canonical sources: the Company Operating Model for company/operations decisions and the Product Master Specification for product decisions.

| Decision ID | Short title | Status | Canonical source |
|---|---|---|---|
| QF-ORG-001 | Three-role company model: Taha / Alice / Arena | DECIDED | Company Operating Model §2 |
| QF-ORG-002 | AI Workforce / Local Operations / Knowledge & Evidence pillars | DECIDED | Company Operating Model §3 |
| QF-ORG-003 | Arena as substantial bounded engineering/research executor | DECIDED | Company Operating Model §§2, 7 |
| QF-ORG-004 | Alice architecture owner and reviewer; no self-approval by Arena | DECIDED | Company Operating Model §§2, 7 |
| QF-LOC-001 | Windows Local Control Center over existing scripts | SUPERSEDED | Company Operating Model §5 |
| QF-LOC-002 | Python + PowerShell first; WPF later | SUPERSEDED | Company Operating Model §§5–6 |
| QF-LOC-003 | No local AI model or AI API dependency | DECIDED | Company Operating Model §§3, 5 |
| QF-LOC-004 | Initial MT5 integration read-only | DECIDED | Company Operating Model §5.3 |
| QF-EVD-001 | Structured reports and reproducibility manifest | DECIDED | Company Operating Model §5.4 |
| QF-EVD-002 | Explicit allowlisted GitHub export through branch/PR | DECIDED | Company Operating Model §5.5 |
| QF-SEC-001 | Sanitized task-scoped Arena inputs; no secrets/raw exports | DECIDED | Company Operating Model §7 |
| QF-HIST-001 | ChatGPT export recovery paused; leave artifacts untouched | DECIDED | Company Operating Model §§1, 8 |
| QF-GOV-001 | Alice delegated technical PR review/merge lifecycle within explicit owner boundaries | DECIDED | Current Session Handoff §14 |
| QF-SEC-002 | Arena executes only from a dedicated identity's personal fork; upstream staging accepts PRs reviewed/merged by Alice | SUPERSEDED | Company Operating Model §7; Current Session Handoff §16 |
| QF-AGENT-001 | Engineering-agent MVP must use free/open-source self-hosted tooling; no paid subscription, Cloud Agent or paid model API without separate owner approval | SUPERSEDED | Local Agent Runtime & Zero-Cost Policy §§2, 5 |
| QF-AGENT-002 | OpenHands Agent Canvas + Agent Server with per-conversation isolated Docker execution is the local runtime candidate; Rootless WSL2 compatibility remains unverified | SUPERSEDED | Local Agent Runtime & Zero-Cost Policy §§3–4, 7 |
| QF-AGENT-003 | Agent hosting and LLM inference are independent; zero API cost requires local inference and no Cloud fallback | SUPERSEDED | Local Agent Runtime & Zero-Cost Policy §§2, 5 |
| QF-AGENT-004 | Local Agent execution begins in offline Patch Mode; no GitHub credential or direct write path is provided to the Agent | SUPERSEDED | Local Agent Runtime & Zero-Cost Policy §§3.3, 8–9 |
| QF-AGENT-005 | Official all-in-one Agent Canvas Docker image requiring --privileged is rejected; Agent execution must not receive Docker Socket | SUPERSEDED | Local Agent Runtime & Zero-Cost Policy §3.4 |
| QF-AGENT-006 | Frontend-only Canvas + trusted host Agent Server using per-conversation Docker runtime is the revised local candidate; WSL Rootless/AppArmor compatibility is unverified | SUPERSEDED | Local Agent Runtime & Zero-Cost Policy §§3.3–3.6 |

| QF-WB-001 | QUANTFORGE Workbench is the primary Windows desktop product with four capability domains | APPROVED | Workbench Product Charter §§1–2 |
| QF-WB-002 | Python Core, PySide6 UI subject to license review, MQL5 adapter, PowerShell 7 support, SQLite operational state and versioned filesystem artifacts | DECIDED | Workbench Product Charter §3; System Architecture |
| QF-ARCH-006 | SQLite owns operational relational state and journal records; filesystem owns versioned large datasets and immutable evidence | DECIDED | System Architecture persistence architecture |
| QF-ARENA-008 | Arena Workspace returns structured ZIP packages; Workbench quarantines, validates, stages and prepares PRs | APPROVED | Arena Offline Workspace & Artifact Exchange Protocol |
| QF-SEC-003 | Arena ZIPs are untrusted; secure extraction, manifest/hash/path checks, no auto-execution and isolated feature-branch promotion are mandatory | DECIDED | Arena Offline Workspace & Artifact Exchange Protocol §§3–6 |

## Status semantics

Product decision records QF-PROD-001 through QF-PROD-005 were explicitly approved by the Product Owner on 2026-11-25 and are reflected in Product Master Specification v0.2.0.

- DECIDED: owner-approved direction or delegated technical baseline.
- SPECIFIED: all required normative requirements/contracts have been updated.
- IMPLEMENTED: code or executable workflow exists.
- VALIDATED: prescribed tests have passed with recorded evidence.
- SUPERSEDED: replaced by a later decision; retain history.

A DECIDED record is not automatically SPECIFIED, IMPLEMENTED or VALIDATED.

| QF-LOC-005 | LOC-0 defines one allowlisted orchestration/evidence envelope and reuses existing Local Validation Bridge domain validators | DECIDED | LOC-0 Specification §§2–5 |
| QF-LOC-006 | First prototype is PowerShell 7 + Python, synthetic-only, sequential and fail-closed; WPF is deferred | DECIDED | LOC-0 Specification §§3, 6–8 |

| QF-LOC-007 | LOC-1 uses the existing isolated schema Python environment and jsonschema dependency; no global-Python fallback or automatic installation | DECIDED | LOC-1 Implementation Plan §3.2 |
| QF-LOC-008 | LOC-1 process launch is PowerShell 7 supervised, fixed-interpreter, structured-argument and no-shell; only exact registry entries execute | DECIDED | LOC-1 Implementation Plan §3.3 |
| QF-LOC-009 | Registry script pins use script_source_commit plus exact SHA-256; the pin commit follows the script commit to avoid self-referential commit identity | DECIDED | LOC-1 Implementation Plan §4 |
| QF-PROD-001 | QUANTFORGE initial product is internal and proprietary; commercialization is out of scope | DECIDED | Product Master Specification §14 |
| QF-PROD-002 | Product delivery is Desktop-first and Local-first; hosted/cloud runtime dependency is deferred | DECIDED | Product Master Specification §14 |
| QF-PROD-003 | Multi-strategy portfolio research and portfolio allocation are excluded from initial scope | DECIDED | Product Master Specification §14 |
| QF-PROD-004 | Operator autonomy is staged and human-controlled; LIVE remains disabled and unauthorized by default | DECIDED | Product Master Specification §14 |
| QF-PROD-005 | Initial users are Founder / authorized internal operators; no external customer or multi-tenant commitment | DECIDED | Product Master Specification §14 |
| QF-ARCH-001 | Initial system style is Local-first Modular Monolith with explicit ports-and-adapters boundaries | DECIDED | System Architecture §3.4 |
| QF-ARCH-002 | PowerShell 7 orchestrates local jobs; Python owns deterministic data/research/validation tasks; MQL5 owns MT5 integration; WPF is deferred | DECIDED | System Architecture §3.4 |
| QF-ARCH-003 | Initial persistence uses versioned filesystem artifacts/manifests; database adoption requires measured justification | DECIDED | System Architecture §3.4 |
| QF-ARCH-004 | Use typed in-process interfaces and versioned JSON/structured arguments across process boundaries; no local HTTP service required initially | DECIDED | System Architecture §3.4 |
| QF-ARCH-005 | Local Control Center is an allowlisted orchestrator/presentation layer and reuses existing domain validators | SUPERSEDED | System Architecture §3.4 |
| QF-ARCH-006 | Initial MT5 adapter is read-only and structurally separate from order/trade APIs | DECIDED | System Architecture §3.4 |
| QF-ARENA-001 | Arena is a delegated, non-canonical implementation workspace; canonical specifications and release authority remain in the private product repository | DECIDED | Arena Three-Session Build Program §§1–2, 7 |
| QF-ARENA-002 | Confidential authority documents may be transferred to Arena only after its execution repository is verified Private and access is least-privilege | SUPERSEDED | Arena Three-Session Build Program §3 |
| QF-ARENA-003 | The implementation attempt is capped at three Arena sessions, M-0003 through M-0005, each delivered through one reviewable PR | SUPERSEDED | Arena Three-Session Build Program §4, §7 |
| QF-ARENA-004 | Three-session target is a locally usable research/validation MVP; unresolved strategy semantics, MT5 write access and LIVE trading remain unauthorized | DECIDED | Arena Three-Session Build Program §§5–6 |
| QF-ARENA-005 | Readiness requires reproducible evidence and independent review; if criteria are unmet after M-0005, report PARTIAL / NOT READY rather than waive gates | DECIDED | Arena Three-Session Build Program §§5, 9 |
| QF-ARENA-007 | Arena is the primary delegated executor for all approved implementation missions; Alice owns architecture, orchestration and independent review; local Windows runs are supporting evidence only | DECIDED | Arena Three-Session Build Program §§1, 4, 7; Current Session Handoff §33 |


## Version History

| Version | Date | Change |
|---|---|---|
| 1.4.0 | 2026-11-25 | Prior active decision register baseline. |
| 1.5.0 | 2026-11-25 | Register five Product Owner-approved initial-scope product decisions (QF-PROD-001..005); clarify canonical rationale ownership. |
| 1.6.0 | 2026-11-25 | Register six delegated technical architecture decisions (QF-ARCH-001..006) and identify the System Architecture as canonical technical rationale. |
| 1.11.0 | 2026-11-26 | Record zero-cost/open-source engineering-agent requirement, local execution candidate, separate inference/cost boundary and Offline Patch Mode. |
| 1.12.0 | 2026-11-26 | Reject privileged all-in-one Agent Canvas deployment; record revised frontend-only/host-supervisor candidate and WSL AppArmor compatibility risk. |
| 1.13.0 | 2026-11-26 | Correct OpenHands topology to host-run Agent Canvas CLI/outer Control Plane with per-conversation Docker execution; reject unverified frontend-only split as documented upstream path. |


## QF-ARENA-006 — Arena execution repository made private

**Status:** VERIFIED / IMPLEMENTED  
**Decision:** `QUANTFORGE-ARENA` may receive the versioned confidential Authority Pack only after GitHub metadata confirms Private visibility. On 2026-11-25, GitHub metadata independently confirmed `QUANTFORGE-ARENA` is Private and `QUANTFORGE-CISD` remains Private. This resolves the repository-visibility precondition only; it does not establish a separate least-privilege Arena Agent identity or verify current branch rules.  
**Evidence:** GitHub repository metadata for `tahanazliyan/QUANTFORGE-ARENA` and `tahanazliyan/QUANTFORGE-CISD`, checked 2026-11-25.  


| QF-FIN-001 | Evidence-led financial objective: research/validation MVP, strategy validation, conditional prop evaluation and reinvestment only from actual withdrawals | DECIDED | Arena Three-Session Build Program §12; Current Session Handoff |

### QF-FIN-001 — Evidence-led financial objective and paid-tool policy (2026-11-25)

- The long-term objective is to develop a robust, independently validated trading/research capability that may improve the Product Owner's financial position and may eventually support a prop-firm evaluation and real withdrawals. This is an objective, not a guarantee of profitability, passing an evaluation or receiving withdrawals.
- Immediate engineering priority remains completion of the existing three-session local research/validation MVP: M-0003, M-0004 and M-0005.
- Strategy semantics must be formally resolved and approved before executable strategy claims. CISD remains DRAFT / NOT APPROVED until then.
- GitHub Pro, ChatGPT Pro and paid Arena capabilities are deferred. The Product Owner will reconsider them only after actual funds have been received from a withdrawal and the financial position permits the expense.
- Keep repositories Private; do not make them public or bypass security/governance requirements to avoid subscription costs.
- No live trading, broker/account access, order execution or profitability claim is authorized by this decision.


## QF-ARENA-007 — Arena-first execution reaffirmed (2026-11-26)

**Status:** DECIDED  
**Decision:** Arena is the primary delegated execution workforce for approved QUANTFORGE engineering and research implementation work, including the three-session M-0003 → M-0004 → M-0005 program. Alice remains responsible for architecture, mission design, technical decisions, orchestration, independent review and permitted GitHub lifecycle operations. User-local Windows/Python execution is supporting or independent validation only when genuinely required; it must not become the default replacement for Arena delivery. Arena must not approve or merge its own work.  
**Rationale:** The Product Owner explicitly reaffirmed that future implementation work should be completed by Arena. The previous M-0003 stop was caused by unresolved branch-protection and session-branch preconditions, not by a decision to abandon Arena.  
**Constraints:** This decision does not waive any security, branch-protection, identity, review, snapshot, source-authority or mission acceptance gate. Both repositories remain Private. No paid upgrade, public visibility change, security downgrade or governance bypass is authorized. M-0003 remains BLOCKED until its mandatory preconditions are genuinely resolved; M-0004/M-0005 remain gated by prior mission review and merge.  
**Evidence:** Product Owner instruction in the QUANTFORGE continuation room dated 2026-11-26; current Arena and Canonical GitHub state must be freshly re-verified before execution.


## QF-AGENT-001..004 — Local Agent Runtime and zero-cost policy — 2026-11-26

- **QF-AGENT-001 — DECIDED:** The MVP engineering-agent stack must be Free/Open Source and self-hosted. Paid subscriptions, paid model APIs and paid hosted execution remain disabled unless the Product Owner grants separate explicit approval. This is an owner cost constraint, not a claim that hardware/energy costs are zero.
- **QF-AGENT-002 — PROPOSED:** OpenHands Agent Canvas + Agent Server, using a trusted host-side Supervisor and isolated per-conversation Docker execution, is the current local runtime candidate. Rootless Docker under Ubuntu 24.04 WSL2 is preferred for evaluation, not yet validated or installed.
- **QF-AGENT-003 — DECIDED:** Agent UI/Server hosting is independent from LLM inference. A local Agent Server may still call a paid remote model. To meet the zero-API-cost requirement, inference must be local or otherwise proven free, with no paid Cloud fallback. No LLM has been selected.
- **QF-AGENT-004 — DECIDED:** Initial local Agent execution uses Offline Patch Mode. The Agent receives no GitHub token, SSH key, Docker Socket, direct push/PR permission or access to unrelated/private host files. A trusted operator reviews and exports allowlisted outputs.

These workforce decisions do not alter QF-LOC-003 or QF-PROD-002: the QUANTFORGE trading/research product does not acquire a runtime dependency on a local LLM or external AI API.


## QF-AGENT-005..006 — OpenHands execution-boundary revision — 2026-11-26

- **QF-AGENT-005 — DECIDED:** QUANTFORGE will not deploy the all-in-one Agent Canvas Docker image with --privileged to enable the Agent itself to launch child containers. The Docker Socket must not be mounted into any Agent Execution Container. This is a security boundary, not a performance preference.
- **QF-AGENT-006 — PROPOSED:** Evaluate Agent Canvas frontend-only connected to a trusted host-side Agent Server/Supervisor, using the SDK Docker Conversation Runtime to provision one execution container per conversation through the trusted Rootless Docker endpoint. The Agent Server may control the daemon; the Agent process/container may not. Compatibility, authentication, mounts, network controls and resource limits remain untested.
- Docker Rootless on Ubuntu 24.04 WSL is an open compatibility risk because Docker documents AppArmor/user-namespace requirements and Ubuntu on WSL documents AppArmor as not enabled. Do not weaken those kernel/security controls to force installation.
- Docker Desktop remains a conditional fallback only; Windows 10 ESU support eligibility must be established before selecting or installing it.

These decisions do not change QF-AGENT-001's no-paid-tools rule or QF-LOC-003/QF-PROD-002 product runtime separation.


## QF-AGENT-007 — Corrected OpenHands host control-plane topology — 2026-11-26

- **Status: DECIDED (architecture candidate; deployment NOT APPROVED).**
- Current upstream OpenHands documentation describes the supported multiple-Docker-sandboxes path as host-run Agent Canvas CLI + outer Agent Server/Control Plane + a separate Docker execution container for each Conversation. The host-side Control Plane routes requests and manages container lifecycle.
- The outer Control Plane necessarily has authority to call the Docker Engine/daemon. This is a high-trust host privilege and must be isolated to the trusted operator/service account. No Docker Socket, Docker CLI credentials or daemon authority may be exposed inside Agent Execution Containers.
- The prior proposed "frontend-only Canvas + independently hosted Agent Server" topology is superseded as an unverified split, not treated as the upstream documented installation path.
- The all-in-one Agent Canvas Docker image requiring `--privileged` for nested container creation remains REJECTED.
- Official documented prerequisites for the host-run CLI path include Node.js 24+, uv and Docker Desktop/Engine. Rootless Docker on Ubuntu 24.04 WSL remains an open compatibility risk; no host changes or installs are approved by this decision.
- References: OpenHands README multiple Docker sandboxes; OpenHands Software Agent SDK Agent Server Docker Conversation Runtime; Agent Server architecture/security docs.


## QF-WB-001 — QUANTFORGE Workbench

**Status:** APPROVED PRODUCT / TECHNICAL DIRECTION; IMPLEMENTATION NOT STARTED

Workbench is the primary Windows desktop product and unifies Engineering & Repository Management, Quantitative Research, Trading Operations, and Evidence/Audit/Journal. Product details and capability boundaries are owned by the Workbench Product Charter. The Product Master remains the owner of overall product scope.

## QF-WB-002 — Workbench technology direction

**Status:** DECIDED; implementation and license validation pending

Python Core, PySide6 desktop UI (subject to license/compliance review before distribution), MQL5 platform adapter, PowerShell 7 Windows support, SQLite operational state/journal and versioned filesystem artifacts. This is a Local-first Modular Monolith, not a microservices deployment.

## QF-ARCH-006 — Partitioned persistence

SQLite stores operational relational state, metadata, job history and trade-journal records. Versioned filesystem artifacts store large datasets, immutable evidence, reports and experiment outputs. This clarifies rather than replaces the existing filesystem-artifact integrity rules.

## QF-ARENA-008 — Offline Workspace and controlled artifact exchange

Arena Workspace is a non-canonical producer that returns a structured ZIP. Workbench performs quarantine, manifest and hash validation, safe extraction, allowlisted staging and feature-branch PR preparation. Arena receives no GitHub write credentials and cannot approve, merge or promote its own work.

## QF-SEC-003 — Untrusted Arena package boundary

All Arena ZIP content is untrusted. No secrets or credentials; reject unsafe paths and archive features; verify manifest, file size and SHA-256; never auto-execute payloads; stage only on an isolated feature branch; require operator authorization and Alice review before canonical promotion.

## Supersession record — 2026-11-28

QF-SEC-002, QF-ARENA-002 and QF-ARENA-003 are SUPERSEDED for the current Arena Workspace execution model. QF-AGENT-001..007 are retired from the active local-runtime roadmap; no OpenHands, WSL/Docker Agent runtime or local LLM is selected. QF-ARENA-001, QF-ARENA-004, QF-ARENA-005, QF-ARENA-007, QF-SEC-001, QF-EVD-002 and QF-GOV-001 remain applicable within the revised workflow. Historical decision records are retained; supersession does not imply implementation.
