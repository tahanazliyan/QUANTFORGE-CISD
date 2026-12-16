# QUANTFORGE — Decision Register (Company, Product & Architecture)

- Document ID: QF-DECISION-REGISTER-001
- Version: 1.16.1
- Status: ACTIVE
- Last updated: 2026-12-16

## Canonical rule

This register is an index of decision IDs, not a duplicate specification. Full rationale and scope live in their respective canonical sources: the Company Operating Model for company/operations decisions and the Product Master Specification for product decisions.

| Decision ID | Short title | Status | Canonical source |
|---|---|---|---|
| QF-ORG-001 | Taha Owner / Alice technical authority / bounded non-authoritative AI tools | DECIDED / UPDATED | Company Operating Model §2 |
| QF-ORG-002 | AI Workforce / Local Operations / Knowledge & Evidence pillars | DECIDED | Company Operating Model §3 |
| QF-ORG-003 | Arena as substantial bounded engineering/research executor | SUPERSEDED for active repository engineering | Company Operating Model §§2, 7; QF-AGENT-009 |
| QF-ORG-004 | Alice architecture owner and reviewer; no agent self-approval | DECIDED | Company Operating Model §§2, 7; QF-AGENT-009 |
| QF-LOC-001 | Windows Local Control Center over existing scripts | SUPERSEDED | Company Operating Model §5 |
| QF-LOC-002 | Python + PowerShell first; WPF later | SUPERSEDED | Company Operating Model §§5–6 |
| QF-LOC-003 | No local AI model or AI API dependency | DECIDED | Company Operating Model §§3, 5 |
| QF-LOC-004 | Initial MT5 integration read-only | DECIDED | Company Operating Model §5.3 |
| QF-EVD-001 | Structured reports and reproducibility manifest | DECIDED | Company Operating Model §5.4 |
| QF-EVD-002 | Explicit allowlisted GitHub delivery to canonical integration branch | DECIDED | Company Operating Model §5.5 |
| QF-SEC-001 | Sanitized task-scoped Arena inputs; no secrets/raw exports | DECIDED | Company Operating Model §7 |
| QF-HIST-001 | ChatGPT export recovery paused; leave artifacts untouched | DECIDED | Company Operating Model §§1, 8 |
| QF-GOV-001 | Alice handles explicitly authorized exceptional PR lifecycle within owner boundaries | DECIDED | Company Operating Model §11; Development & Validation Governance §16 |
| QF-GOV-002 | Direct routine integration on assistant/direct-development; no routine task branches or PRs; push CI and owner-controlled main release | DECIDED | Company Operating Model §12; Development & Validation Governance §18 |
| QF-SEC-002 | Arena executes only from a dedicated identity's personal fork; upstream staging accepts PRs reviewed/merged by Alice | SUPERSEDED | Company Operating Model §7; Current Session Handoff §16 |
| QF-AGENT-001 | Engineering-agent MVP must use free/open-source self-hosted tooling; no paid subscription, Cloud Agent or paid model API without separate owner approval | SUPERSEDED | Local Agent Runtime & Zero-Cost Policy §§2, 5 |
| QF-AGENT-002 | OpenHands Agent Canvas + Agent Server with per-conversation isolated Docker execution is the local runtime candidate; Rootless WSL2 compatibility remains unverified | SUPERSEDED | Local Agent Runtime & Zero-Cost Policy §§3–4, 7 |
| QF-AGENT-003 | Agent hosting and LLM inference are independent; zero API cost requires local inference and no Cloud fallback | SUPERSEDED | Local Agent Runtime & Zero-Cost Policy §§2, 5 |
| QF-AGENT-004 | Local Agent execution begins in offline Patch Mode; no GitHub credential or direct write path is provided to the Agent | SUPERSEDED | Local Agent Runtime & Zero-Cost Policy §§3.3, 8–9 |
| QF-AGENT-008 | Historical OpenCode technical pilot | SUPERSEDED for active engineering delivery by QF-AGENT-009 | Handoff §90; QF-AGENT-009 |
| QF-AGENT-005 | Official all-in-one Agent Canvas Docker image requiring --privileged is rejected; Agent execution must not receive Docker Socket | SUPERSEDED | Local Agent Runtime & Zero-Cost Policy §3.4 |
| QF-AGENT-006 | Frontend-only Canvas + trusted host Agent Server using per-conversation Docker runtime is the revised local candidate; WSL Rootless/AppArmor compatibility is unverified | SUPERSEDED | Local Agent Runtime & Zero-Cost Policy §§3.3–3.6 |

| QF-WB-001 | QUANTFORGE Workbench is the primary Windows desktop product with seven bounded capability domains in one Modular Monolith | APPROVED | Workbench Product Charter §§1–2 |
| QF-WB-002 | Python Core, PySide6 UI subject to license review, MQL5 adapter, PowerShell 7 support, SQLite operational state and versioned filesystem artifacts | DECIDED | Workbench Product Charter §3; System Architecture |

| QF-ARENA-008 | Historical/optional Arena ZIP artifact intake and quarantine protocol | RETAINED / OPTIONAL INPUT ONLY | Arena Offline Workspace & Artifact Exchange Protocol; not the active M04 engineering delivery route |
| QF-SEC-003 | Arena ZIPs are untrusted; quarantine, secure extraction, manifest/hash/path checks and Alice review precede direct integration; no auto-execution | DECIDED | Arena Offline Workspace & Artifact Exchange Protocol §§3–6 |

## Status semantics

Product decision records QF-PROD-001 through QF-PROD-005 were explicitly approved by the Product Owner on 2026-11-25 and remain recorded in Product Master Specification v0.4.0; later versions preserve the approved decisions unless an explicit owner decision changes them.

- DECIDED: owner-approved direction or delegated technical baseline.
- SPECIFIED: all required normative requirements/contracts have been updated.
- IMPLEMENTED: code or executable workflow exists.
- VALIDATED: prescribed tests have passed with recorded evidence.
- SUPERSEDED: replaced by a later decision; retain history.

A DECIDED record is not automatically SPECIFIED, IMPLEMENTED or VALIDATED.

| QF-LOC-005 | LOC-0 defines one allowlisted orchestration/evidence envelope and reuses existing Local Validation Bridge domain validators | DECIDED | LOC-0 Specification §§2–5 |
| QF-LOC-006 | Legacy LOC-1 prototype was PowerShell 7 + Python, synthetic-only, sequential and fail-closed | SUPERSEDED | LOC-0 Specification §§3, 6–8 |

| QF-LOC-007 | LOC-1 uses the existing isolated schema Python environment and jsonschema dependency; no global-Python fallback or automatic installation | DECIDED | LOC-1 Implementation Plan §3.2 |
| QF-LOC-008 | LOC-1 process launch is PowerShell 7 supervised, fixed-interpreter, structured-argument and no-shell; only exact registry entries execute | DECIDED | LOC-1 Implementation Plan §3.3 |
| QF-LOC-009 | Registry script pins use script_source_commit plus exact SHA-256; the pin commit follows the script commit to avoid self-referential commit identity | DECIDED | LOC-1 Implementation Plan §4 |
| QF-PROD-001 | QUANTFORGE initial product is internal and proprietary; commercialization is out of scope | DECIDED | Product Master Specification §14 |
| QF-PROD-002 | Product delivery is Desktop-first and Local-first; hosted/cloud runtime dependency is deferred | DECIDED | Product Master Specification §14 |
| QF-PROD-003 | Multi-strategy portfolio research and portfolio allocation are excluded from initial scope | DECIDED | Product Master Specification §14 |
| QF-PROD-004 | Operator autonomy is staged and human-controlled; LIVE remains disabled and unauthorized by default | DECIDED | Product Master Specification §14 |
| QF-PROD-005 | Initial users are Founder / authorized internal operators; no external customer or multi-tenant commitment | DECIDED | Product Master Specification §14 |
| QF-ARCH-001 | Initial system style is Local-first Modular Monolith with explicit ports-and-adapters boundaries | DECIDED | System Architecture §3.4 |
| QF-ARCH-002 | Python Core, PySide6 UI subject to license review, PowerShell 7 Windows support and MQL5 platform adapter | DECIDED | System Architecture §3.4 |
| QF-ARCH-003 | SQLite for operational relational state/journal; versioned filesystem artifacts for large datasets and immutable evidence | DECIDED | System Architecture §3.4 |
| QF-ARCH-004 | Use typed in-process interfaces and versioned JSON/structured arguments across process boundaries; no local HTTP service required initially | DECIDED | System Architecture §3.4 |
| QF-ARCH-005 | Former standalone Local Control Center product-shell decision | SUPERSEDED | System Architecture §3.4 |
| QF-ARCH-006 | Initial MT5 adapter is read-only and structurally separate from order/trade APIs | DECIDED | System Architecture §3.4 |
| QF-INT-001 | Optional OpenCode external integration: public Internet research, read-only MT5 observer and read-only Workbench IPC observer; no Workbench AI runtime dependency | DECIDED — DESIGN / IMPLEMENTATION GATED | OpenCode External Integration Checklist; System Architecture §24 |
| QF-AGENT-009 | Owner-approved local OpenCode engineering execution for bounded Workbench Missions; Arena replaced as active M04 engineering executor | OWNER APPROVED / ACTIVE FOR WB1-M04; BASELINE GATES OPEN | QF-WB1-M04-EXEC-ADD-001; OpenCode Engineering Workflow Pilot; Company Operating Model |
| QF-AGENT-010 | Controlled OpenCode engineering workforce; interim two-file human-mediated `/qf-deliver` MVP | OWNER-DECIDED TARGET / TWO-FILE MANUAL MVP INSTALLED / INITIAL DISCOVERY + SMOKE + CONFIG AUDIT PASS / RUNTIME DENIAL PENDING / NOT FULLY OPERATIONALLY ACCEPTED | QF-AGENT-010-CONTROLLED-AUTONOMOUS-ENGINEERING-WORKFORCE.md §§11,14; Company Operating Model §8.2; Current Session Handoff §97.12 |
| QF-WB1-M03-EXEC-001 | Run the fixed M02 diagnostics collector directly in the Workbench GUI/application thread and accept a temporary GUI pause | OWNER-APPROVED DIRECTION / M03-M04 AMENDMENT REQUIRED / NOT IMPLEMENTED | QF-WB1-M03-EXEC-001-DIRECT-GUI-DIAGNOSTICS-DECISION.md |
| QF-ARENA-001 | Arena Workspace is a delegated non-canonical producer; canonical specifications and release authority remain in the private product repository | DECIDED | Workbench Product Charter; Arena Offline Exchange Protocol |
| QF-ARENA-002 | Confidential authority documents may be transferred to Arena only after its execution repository is verified Private and access is least-privilege | SUPERSEDED | Arena Three-Session Build Program §3 |
| QF-ARENA-003 | The implementation attempt is capped at three Arena sessions, M-0003 through M-0005, each delivered through one reviewable PR | SUPERSEDED | Arena Three-Session Build Program §4, §7 |
| QF-ARENA-004 | Research/validation MVP target; unresolved strategy semantics, MT5 write access and LIVE trading remain unauthorized | DECIDED | Product Master; Workbench Product Charter |
| QF-ARENA-005 | Readiness requires reproducible evidence and independent review; unmet criteria remain PARTIAL / NOT READY | DECIDED | Arena Offline Exchange Protocol; Development Governance |
| QF-ARENA-007 | Arena Workspace as primary bounded engineering ZIP producer | SUPERSEDED for active Workbench engineering | Historical decision retained; current M04 delivery is QF-AGENT-009; ZIP intake remains optional/untrusted |


## Version History

| Version | Date | Change |
|---|---|---|
| 1.4.0 | 2026-11-25 | Prior active decision register baseline. |
| 1.5.0 | 2026-11-25 | Register five Product Owner-approved initial-scope product decisions (QF-PROD-001..005); clarify canonical rationale ownership. |
| 1.6.0 | 2026-11-25 | Register six delegated technical architecture decisions (QF-ARCH-001..006) and identify the System Architecture as canonical technical rationale. |
| 1.11.0 | 2026-11-26 | Record zero-cost/open-source engineering-agent requirement, local execution candidate, separate inference/cost boundary and Offline Patch Mode. |
| 1.12.0 | 2026-11-26 | Reject privileged all-in-one Agent Canvas deployment; record revised frontend-only/host-supervisor candidate and WSL AppArmor compatibility risk. |
| 1.13.0 | 2026-11-26 | Correct OpenHands topology to host-run Agent Canvas CLI/outer Control Plane with per-conversation Docker execution; reject unverified frontend-only split as documented upstream path. |
| 1.14.0 | 2026-11-28 | Select QUANTFORGE Workbench and Arena Workspace ZIP exchange; supersede personal-fork/cross-fork and local OpenHands runtime decisions; clarify SQLite operational state plus immutable filesystem artifacts. |
| 1.14.4 | 2026-11-28 | Second-pass alignment: correct QF-ARENA-007 short title to ZIP quarantine/Alice direct integration; confirm QF-GOV-002 routine branch policy and QF-ARENA-008/QF-SEC-003 boundaries. 48 IDs unchanged. |
| 1.14.5 | 2026-11-29 | Align QF-WB-001 with the approved seven-domain Workbench Charter and refresh the canonical Product Master version reference. No new decision ID or implementation status is inferred. |
| 1.14.6 | 2026-12-08 | Record the Project Owner's explicit PUBLIC visibility disposition for `tahanazliyan/QUANTFORGE-CISD`; supersede QF-FIN-001's prior private-by-default clause only for this canonical repository. Other repositories and all sensitive-data prohibitions remain unchanged. |
| 1.14.8 | 2026-12-09 | Record the Owner-authorized limited OpenCode pilot and QF-INT-001 technical design for optional Internet, read-only MT5 and read-only Workbench IPC integration; implementation remains gated and Workbench has no AI runtime dependency. |
| 1.14.9 | 2026-12-10 | Record QF-AGENT-009: Owner-approved constrained OpenCode execution for WB1-M04; supersede Arena as active engineering executor while preserving optional untrusted artifact intake, Mission scope, Alice review and owner-controlled release. |
| 1.15.0 | 2026-12-15 | Register QF-AGENT-010: Owner-decided direction for a controlled one-goal OpenCode engineering workforce, with implementation and security gates not yet passed; register QF-WB1-M03-EXEC-001: Owner-approved direct GUI-thread diagnostics direction, pending canonical M03/M04 amendments and renewed Mission approval. |
| 1.16.0 | 2026-12-15 | Refine QF-AGENT-010 with the Alice-reviewed interim two-file human-mediated MVP; record uninstalled/unverified status, Owner installation gate and unchanged QF-AGENT-009/M04 boundaries. |
| 1.16.1 | 2026-12-16 | Update QF-AGENT-010 to record the installed two-file manual MVP and initial command/discovery/read-only/configuration evidence; runtime denial and full operational acceptance remain pending. |


## QF-ARENA-006 — Historical Arena execution repository privacy checkpoint

**Status:** HISTORICAL / VERIFIED AS OF 2026-11-25; NOT A CURRENT EXECUTION PREREQUISITE.  
**Decision record:** On 2026-11-25, GitHub metadata confirmed the former Arena repository and Canonical repository were Private. This fact is retained for historical traceability only. The current Arena Workspace ZIP workflow does not require a GitHub execution repository, fork, collaborator role or Agent identity.  
**Evidence:** GitHub repository metadata for the former Arena repository and Canonical repository, checked 2026-11-25.  


| QF-FIN-001 | Evidence-led financial objective: research/validation MVP, strategy validation, conditional prop evaluation and reinvestment only from actual withdrawals | DECIDED | Product Master §14; Current Session Handoff |

### QF-FIN-001 — Evidence-led financial objective and paid-tool policy (2026-11-25)

- The long-term objective is to develop a robust, independently validated trading/research capability that may improve the Product Owner's financial position and may eventually support a prop-firm evaluation and real withdrawals. This is an objective, not a guarantee of profitability, passing an evaluation or receiving withdrawals.
- Immediate engineering priority is canonical governance alignment followed by a separately scoped Workbench implementation mission. The former M-0003..M-0005 three-session program is superseded and does not define the current delivery plan.
- Strategy semantics must be formally resolved and approved before executable strategy claims. CISD remains DRAFT / NOT APPROVED until then.
- GitHub Pro, ChatGPT Pro and paid Arena capabilities are deferred. The Product Owner will reconsider them only after actual funds have been received from a withdrawal and the financial position permits the expense.
- **Repository visibility disposition (2026-12-08):** The Project Owner explicitly reconfirmed and accepted `PUBLIC` visibility for the canonical repository `tahanazliyan/QUANTFORGE-CISD`. This is a repository-specific exception to the prior private-by-default direction; the prior direction remains for any other repository unless separately changed by the Owner. Treat all current and historical Git content in this canonical repository as publicly readable. This disposition does not relax the prohibition on secrets, credentials, broker/account data, raw private conversations or unrelated host details. Any future visibility change remains Owner-reserved.
- No live trading, broker/account access, order execution or profitability claim is authorized by this decision.


## QF-ARENA-007 — Historical Arena ZIP production and Alice direct integration — 2026-11-28

**Status:** HISTORICAL / SUPERSEDED FOR ACTIVE WB1-M04 ENGINEERING ON 2026-12-10.  
**Historical decision:** Arena Workspace was the bounded engineering/research ZIP producer for approved missions. Its artifacts required quarantine, integrity/scope validation and Alice's independent review before direct integration under QF-GOV-002.  
**Current disposition:** Arena is not the active engineering executor for WB1-M04. ZIP intake remains an optional external-artifact protocol; every Arena artifact remains untrusted and inert until separately authorized, quarantined and reviewed.  
**Superseding decision:** QF-AGENT-009 and Addendum QF-WB1-M04-EXEC-ADD-001 v1.0.0. This supersession does not accept or integrate any Arena package.

## QF-AGENT-001..004 — Local Agent Runtime and zero-cost policy — 2026-11-26

- **QF-AGENT-001 — SUPERSEDED (2026-11-28):** The MVP engineering-agent stack must be Free/Open Source and self-hosted. Paid subscriptions, paid model APIs and paid hosted execution remain disabled unless the Product Owner grants separate explicit approval. This is an owner cost constraint, not a claim that hardware/energy costs are zero.
- **QF-AGENT-002 — SUPERSEDED (2026-11-28):** OpenHands Agent Canvas + Agent Server, using a trusted host-side Supervisor and isolated per-conversation Docker execution, is the current local runtime candidate. Rootless Docker under Ubuntu 24.04 WSL2 is preferred for evaluation, not yet validated or installed.
- **QF-AGENT-003 — SUPERSEDED (2026-11-28):** Agent UI/Server hosting is independent from LLM inference. A local Agent Server may still call a paid remote model. To meet the zero-API-cost requirement, inference must be local or otherwise proven free, with no paid Cloud fallback. No LLM has been selected.
- **QF-AGENT-004 — SUPERSEDED (2026-11-28):** Initial local Agent execution uses Offline Patch Mode. The Agent receives no GitHub token, SSH key, Docker Socket, direct push/PR permission or access to unrelated/private host files. A trusted operator reviews and exports allowlisted outputs.

These workforce decisions do not alter QF-LOC-003 or QF-PROD-002: the QUANTFORGE trading/research product does not acquire a runtime dependency on a local LLM or external AI API.


## QF-AGENT-005..006 — OpenHands execution-boundary revision — 2026-11-26

- **QF-AGENT-005 — SUPERSEDED (2026-11-28):** QUANTFORGE will not deploy the all-in-one Agent Canvas Docker image with --privileged to enable the Agent itself to launch child containers. The Docker Socket must not be mounted into any Agent Execution Container. This is a security boundary, not a performance preference.
- **QF-AGENT-006 — SUPERSEDED (2026-11-28):** Evaluate Agent Canvas frontend-only connected to a trusted host-side Agent Server/Supervisor, using the SDK Docker Conversation Runtime to provision one execution container per conversation through the trusted Rootless Docker endpoint. The Agent Server may control the daemon; the Agent process/container may not. Compatibility, authentication, mounts, network controls and resource limits remain untested.
- Docker Rootless on Ubuntu 24.04 WSL is an open compatibility risk because Docker documents AppArmor/user-namespace requirements and Ubuntu on WSL documents AppArmor as not enabled. Do not weaken those kernel/security controls to force installation.
- Docker Desktop remains a conditional fallback only; Windows 10 ESU support eligibility must be established before selecting or installing it.

These decisions do not change QF-AGENT-001's no-paid-tools rule or QF-LOC-003/QF-PROD-002 product runtime separation.


## QF-AGENT-007 — Historical OpenHands host control-plane topology — 2026-11-26

- **Status: SUPERSEDED (2026-11-28); retained as historical architecture research.**
- Current upstream OpenHands documentation describes the supported multiple-Docker-sandboxes path as host-run Agent Canvas CLI + outer Agent Server/Control Plane + a separate Docker execution container for each Conversation. The host-side Control Plane routes requests and manages container lifecycle.
- The outer Control Plane necessarily has authority to call the Docker Engine/daemon. This is a high-trust host privilege and must be isolated to the trusted operator/service account. No Docker Socket, Docker CLI credentials or daemon authority may be exposed inside Agent Execution Containers.
- The prior proposed "frontend-only Canvas + independently hosted Agent Server" topology is superseded as an unverified split, not treated as the upstream documented installation path.
- The all-in-one Agent Canvas Docker image requiring `--privileged` for nested container creation remains REJECTED.
- Official documented prerequisites for the host-run CLI path include Node.js 24+, uv and Docker Desktop/Engine. Rootless Docker on Ubuntu 24.04 WSL remains an open compatibility risk; no host changes or installs are approved by this decision.
- References: OpenHands README multiple Docker sandboxes; OpenHands Software Agent SDK Agent Server Docker Conversation Runtime; Agent Server architecture/security docs.


## QF-WB-001 — QUANTFORGE Workbench

**Status:** APPROVED PRODUCT / TECHNICAL DIRECTION; IMPLEMENTATION NOT STARTED

Workbench is the primary Windows desktop product with seven bounded capability domains: Engineering & Repository Management; Product Intake & Warehouse; Quantitative Research; Strategy Development & Validation; MT5 Operations; Evidence, Audit & Journal; and Arena Workspace & Artifact Exchange. These are logical modules within one Local-first Modular Monolith, not separate products or microservices. Product details and capability boundaries are owned by the Workbench Product Charter. The Product Master remains the owner of overall product scope.

## QF-WB-002 — Workbench technology direction

**Status:** DECIDED; implementation and license validation pending

Python Core, PySide6 desktop UI (subject to license/compliance review before distribution), MQL5 platform adapter, PowerShell 7 Windows support, SQLite operational state/journal and versioned filesystem artifacts. This is a Local-first Modular Monolith, not a microservices deployment.

## QF-ARCH-003 — Partitioned persistence

SQLite stores operational relational state, metadata, job history and trade-journal records. Versioned filesystem artifacts store large datasets, immutable evidence, reports and experiment outputs. This clarifies rather than replaces the existing filesystem-artifact integrity rules. QF-ARCH-006 remains the separate decision that the initial MT5 adapter is read-only.

## QF-ARENA-008 — Offline Workspace and controlled artifact exchange

Arena Workspace is a non-canonical producer that returns a structured ZIP. Workbench performs quarantine, manifest/hash/path validation, safe extraction and external staging. Alice reviews and directly integrates accepted allowlisted content on assistant/direct-development under QF-GOV-002. Arena receives no GitHub write credentials and cannot approve, merge or promote its own work.

## QF-SEC-003 — Untrusted Arena package boundary

All Arena ZIP content is untrusted. No secrets or credentials; reject unsafe paths and archive features; verify manifest, file size and SHA-256; never auto-execute payloads; keep candidates in external quarantine/staging until operator authorization and Alice review, then integrate accepted allowlisted files directly on assistant/direct-development. A temporary Git branch is an owner-approved exception only.

## Supersession record — 2026-11-28

QF-SEC-002, QF-ARENA-002 and QF-ARENA-003 are SUPERSEDED for the prior Arena Workspace execution model. QF-AGENT-001..007 are retired from the active local-runtime roadmap; no OpenHands, WSL/Docker Agent runtime or local LLM is selected. QF-ARENA-001, QF-ARENA-004, QF-ARENA-005, QF-SEC-001, QF-EVD-002, QF-GOV-001 (exception-only) and QF-GOV-002 (routine direct integration) remain applicable within their current boundaries. QF-ARENA-007 is historical and superseded for active WB1-M04 engineering by QF-AGENT-009. Historical records are retained; supersession does not imply implementation.

## QF-AGENT-008 — Historical OpenCode project-local technical pilot — 2026-12-09

- **Status: HISTORICAL / SUPERSEDED FOR ACTIVE WB1-M04 ENGINEERING DELIVERY BY QF-AGENT-009.** This pilot established the initial OpenCode technical evaluation and QF-INT-001 external-integration design. It did not authorize Arena replacement at that time.
- The 2026-12-09 local baseline and OpenCode v2.5.0 diagnostics remain historical. They must not be used as evidence for the later v2.5.1 configuration, current branch HEAD or current effective permissions.
- OpenCode inference was reported through the hosted OpenCode Console route, not local inference. No paid fallback, billing or auto-recharge is authorized.
- The current M04 execution-method decision is separately recorded in QF-AGENT-009 and QF-WB1-M04-EXEC-ADD-001 v1.0.0. QF-INT-001 remains a separate external-integration design and is not activated by QF-AGENT-009.
- Historical reference: `QUANTFORGE_OPENCODE_ENGINEERING_WORKFLOW_PILOT_FA.md` v0.2.0 and Handoff §90. Current controls are in the v0.3.0 workflow and Handoff §91.

## QF-INT-001 — OpenCode optional external integration — 2026-12-09

- **Status: DECIDED TECHNICAL DESIGN / IMPLEMENTATION GATED / NOT IMPLEMENTED.** The Owner authorized a bounded design and controlled pilot for three independent channels: (1) public Internet research through OpenCode built-in websearch/webfetch; (2) a local `qf-mt5-readonly` MCP server exposing only sanitized, bounded market-data observation; and (3) a local `qf-workbench` MCP server using versioned Windows IPC to read Workbench application-service projections.
- Workbench remains a Local-first Modular Monolith. OpenCode/MCP is an optional external developer/operator adapter, not a Workbench runtime dependency. No local HTTP/TCP service or microservice is introduced. Workbench continues to own the SQLite connection on its GUI/application thread; MCP must not open the database or issue arbitrary SQL.
- MT5 remains structurally READ_ONLY. No login/account/balance/equity/position/order or AutoTrading tools. Because official MT5 `initialize()` can launch Terminal if needed, direct attachment must prove it cannot start/switch a Terminal; otherwise use explicit export-only. Direct MCP observations are not canonical research datasets until admitted through the manifest/validation pipeline.
- The initial Workbench MCP is read-only and returns only fixed status, bounded Job/Audit projections, approved non-sensitive Settings and health. No write-capable tools in v1. Workbench MCP implementation is gated on WB1-M04 acceptance/closeout and a separate mission; M04 scope/allowlist is unchanged.
- OpenCode uses hosted inference for the currently reported model; never send secrets/private or account data. Deny unreviewed MCP/plugins/Skills, GitHub writes and destructive Git commands. Actual config and negative enforcement tests remain pending.
- Canonical execution checklist: `docs/00_CONTROL_CENTER/QUANTFORGE_OPENCODE_EXTERNAL_INTEGRATION_CHECKLIST_FA.md`; technical topology: System Architecture §24.
- This external-integration decision does not activate or expand QF-AGENT-009, change the M04 technical Mission, authorize Arena execution, broker/account access, Demo, LIVE, `main`, GitHub settings or release.


## QF-AGENT-009 — Owner-approved bounded OpenCode engineering execution — 2026-12-10

- **Status: OWNER APPROVED / ACTIVE FOR WB1-M04 ONLY / PRE-IMPLEMENTATION GATES OPEN.** Taha accepted Alice's recommendation to replace Arena ZIP-only production with local OpenCode engineering execution for WB1-M04 and instructed project synchronization.
- The approved Mission remains QF-WB1-M04-001 v0.1.0: 22 ACs and the exact 26-path allowlist (20 CREATE + 6 MODIFY). No scope, schema, dependency, acceptance criterion or file path is added.
- OpenCode v2.5.1 is the local agent host. qf-planner and qf-reviewer are read-only; qf-implementer may edit only the 26 exact Mission paths. Shell, Git writes, MCP, plugins, Skills, external paths, credentials and main writes remain denied.
- Owner-run configuration evidence includes PASS for one permitted edit, one out-of-allowlist denial, one shell denial and a nested permitted-path create probe. A read-only-agent write-denial probe remains INCONCLUSIVE because no write tool was exposed. All 26 path-specific probes and higher-priority host-policy enforcement are not claimed.
- A fresh Windows baseline is mandatory before the first source edit. Four inspected Python interpreters had no PySide6; Python 3.14.7 / PySide6 6.12.0 environment and full Workbench baseline remain BLOCKED / NOT EXECUTED. Historical M03 205/205 evidence is not a fresh baseline for the current HEAD.
- OpenCode cannot commit, push, create PRs, merge, move refs, change settings, or write main. Alice independently reviews and validates all diffs; after passing gates Alice may make one coherent direct-development commit under QF-GOV-002 and verify exact-SHA CI.
- Arena packages 005/006 remain UNTRUSTED / NOT ACCEPTED / NOT INTEGRATED. Revision 007 is not required for this route. Any future Arena-originated artifact remains optional untrusted input subject to quarantine.
- This decision does not change QF-INT-001, Workbench's no-AI-runtime-dependency rule, MT5 READ_ONLY, Demo NOT AUTHORIZED or LIVE DISABLED / LOCKED / NOT AUTHORIZED.
- Canonical method record: `docs/00_CONTROL_CENTER/QF-WB1-M04-EXECUTION-ADDENDUM-001.md`.

 
## QF-AGENT-010 — Controlled engineering workforce and interim manual MVP — 2026-12-16

- **Owner-decided target:** A controlled OpenCode engineering workforce with one bounded objective and a reusable `/qf-deliver <objective>` entry point. The command is not blanket Mission authorization.
- **Practical first increment:** Exactly two Global files, `qf-orchestrator.md` and `qf-deliver.md`, are now INSTALLED. They implement human-mediated handoffs only. The Operator manually runs the existing primary Planner/Implementer/Reviewer agents and returns their outputs; the orchestrator does not claim child-agent delegation.
- **Evidence status:** The Owner supplied successful installer read-back hashes and preservation checks; the slash-command smoke test routed to `qf-orchestrator`; WF-004A read/glob positive probe passed; WF-004B configuration-level matrix passed 13/13; WF-004C Agent discovery passed. Runtime-denial testing and negative Mission-intake testing remain NOT EXECUTED. See Handoff §97.12.
- **Operational status:** **INSTALLED / INITIAL CHECKS PASS / ACCEPTANCE INCOMPLETE / NOT YET OPERATIONALLY ACCEPTED.** The `debug agents` output does not expose a `tools` property, and the 13-case PowerShell matrix is not runtime enforcement evidence.
- **Frozen boundaries:** QF-AGENT-009 remains active for WB1-M04 only. Its Mission v0.1.0, 22 ACs and exact 26-path allowlist are unchanged. The four recorded M04 configuration hashes were reported unchanged. No project `opencode.jsonc` or existing QF agent definition changes are part of the manual MVP.
- **Deferred:** Automatic delegation, Researcher, Test Runner, Windows Operator, web research, MCP/plugins, host automation, Workbench/MT5 integrations and trading capability. QF-GOV-002 remains active; OpenCode has no Git-write, release or `main` authority.



Canonical details: [QF-AGENT-010](QF-AGENT-010-CONTROLLED-AUTONOMOUS-ENGINEERING-WORKFORCE.md) and [the exact two-file proposal in the Session archive](SESSION_ARCHIVE/2026-12-15/session-ce1756cf-40cb-401e-9408-4571ac749124.md).
