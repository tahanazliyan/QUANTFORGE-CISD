# QUANTFORGE — Product Master Specification

- Document ID: QF-PRODUCT-MASTER-001
- Version: 0.4.0
- Status: APPROVED BASELINE
- Created: 2026-11-25
- Product owner and final authority: Taha Nazliyan
- Technical owner: Alice (CTO / Chief Architect)
- Repository: `tahanazliyan/QUANTFORGE-CISD`
- Canonical path: `docs/00_CONTROL_CENTER/QUANTFORGE_PRODUCT_MASTER_SPECIFICATION_FA.md`
- Scope: product definition, value proposition, users, capabilities, lifecycle, product boundaries and acceptance
- Normative relationship: subordinate to owner authority and active governance; upstream product authority for the canonical System Architecture
- Approval rule: Product Owner explicitly approved the five initial-scope product decisions in §14 on 2026-11-25; this version records the approved product baseline. Changes to owner-reserved decisions remain subject to explicit owner approval

> **Document status notice:** Product Owner approved the five initial-scope product decisions recorded in §14 on 2026-11-25. This document is the approved product baseline and remains the product-level authority for the canonical System Architecture. It does not approve CISD strategy semantics, implementation, validation, release, broker/account access or live trading. The approved internal-product scope does not constitute a customer-facing commercial commitment.

---

## 1. Executive Product Definition

### 1.1 Product identity

**QUANTFORGE** is a modular, evidence-driven quantitative research and controlled trading engineering platform. Its purpose is to take a trading hypothesis from explicit definition through data qualification, deterministic modeling, independent validation, statistical evaluation and controlled platform integration—while preserving traceability, reproducibility, safety and human authority at every transition.

The initial domain focus is CISD-based market-structure research. CISD is the first strategy domain, not a permanent limitation on the platform's ability to host separately specified research models in the future.

### 1.2 Product category

QUANTFORGE is not merely:
- a MetaTrader Expert Advisor;
- a chart indicator or signal subscription;
- a backtesting script;
- a generic AI agent framework;
- a broker, exchange or data vendor;
- an autonomous capital-management service.

It is a coordinated product system composed of research, data/evidence, deterministic computation, validation, evaluation, platform integration, operational control and governance capabilities.

### 1.3 Product mission

Convert market hypotheses into reproducible, falsifiable and auditable engineering artifacts, and permit progression toward trading operations only when the relevant technical, empirical, risk and authorization gates have been independently satisfied.

### 1.4 Product vision

Establish a professional quantitative research and engineering environment that can:
1. define trading ideas as versioned, testable specifications;
2. ingest market evidence with source identity, temporal validity and provenance;
3. reconstruct market events deterministically without lookahead;
4. test correctness with independent validators and adversarial cases;
5. evaluate strategy behavior using realistic costs and statistically disciplined experiments;
6. connect validated research outputs to trading platforms through bounded adapters;
7. monitor and reconcile non-live operational workflows before any separately authorized live consideration;
8. preserve a complete, inspectable history of decisions, code, experiments and evidence.

This is a target-state vision, not a claim that all capabilities currently exist.

### 1.5 Product promise

QUANTFORGE promises process integrity, explicit status, reproducibility and evidence traceability. It does **not** promise profitability, a particular win rate, investment returns, uninterrupted availability, broker execution quality or autonomous decision-making.

---

## 2. Product Outcomes and Value

### 2.1 Primary outcomes

| Outcome ID | Desired outcome | Observable evidence |
|---|---|---|
| PO-001 | Strategy rules are explicit and versioned | Approved specifications, decision records and requirement traceability |
| PO-002 | Market inputs are trustworthy and time-correct | Source admission records, lineage, revisions, availability and integrity checks |
| PO-003 | Market events are reproducible | Deterministic reference outputs and replay equivalence |
| PO-004 | Correctness is independently testable | Specialist validators, positive/negative tests and audit reports |
| PO-005 | Strategy performance is evaluated honestly | Cost-aware experiments, baselines, ablation, walk-forward and sealed OOS evidence |
| PO-006 | Platform integration is bounded and observable | Versioned adapters, manifests, logs and explicit operating modes |
| PO-007 | Operational risk is constrained | Risk controls, fail-closed behavior, monitoring, reconciliation and stop mechanisms |
| PO-008 | Project knowledge survives across contributors and sessions | Canonical documents, decision history, manifests, hashes and handoffs |

### 2.2 Value proposition

For the product owner and future authorized operators, QUANTFORGE is intended to reduce:
- ambiguity between a trading idea and an executable rule;
- silent data errors and temporal leakage;
- false confidence caused by incomplete tests or unrealistic backtests;
- duplicated logic across research, validators and platform adapters;
- untraceable changes and irreproducible experiments;
- premature movement from research to capital exposure.

The platform's value is the quality and auditability of the decision process, not the number of indicators, agents, screens or automated trades.

### 2.3 Product success is not equivalent to

- number of files, modules, agents or lines of code;
- a successful compile by itself;
- a passing schema test by itself;
- a profitable isolated backtest;
- a single successful demo trade;
- the existence of an EA or AutoTrading switch;
- a progress percentage without its underlying Gate evidence.

---

## 3. Users, Roles and Authority

### 3.1 Primary operating roles

The approved company model defines three operating roles. These roles describe accountability; they do not imply that every role is implemented as software inside QUANTFORGE.

| Role | Primary responsibility | Product authority boundary |
|---|---|---|
| Taha — Founder / CEO / Product & Capital Owner | Product direction, objectives, priorities, capital and final authorization | Retains final product, capital, account, release-to-production and live-trading authority |
| Alice — CTO / Chief Architect / Technical Director | Technical direction, architecture, delegated technical decisions, work-package design, review and continuity | May make delegated technical decisions; cannot authorize capital exposure, broker/account access, live trading or owner-reserved release decisions |
| Arena — AI Engineering & Research Employee | Execute bounded engineering/research missions and prepare implementation, tests, evidence and PRs | No independent policy authority, no self-approval, no secrets or live credentials, no direct canonical promotion outside the approved delivery path |

Arena is an organizational execution role, not a required runtime component of the QUANTFORGE software. Product operation must not depend on Arena being installed, online or available.

### 3.2 Functional work domains

The product supports work across these domains:
- Research & Strategy
- Market Data Engineering
- Quantitative Engineering
- Validation & Quality Assurance
- Quantitative Research & Evaluation
- Risk Engineering
- Execution Operations
- Knowledge, Evidence & Audit
- Technology & Automation

These are capability domains, not claims that separate autonomous agents or departments currently exist.

### 3.3 Future external users

Support for external customers, teams, tenants, subscription plans, public APIs or multi-user collaboration is **not established** by this specification. Such capabilities require a separate owner-approved business and product decision, including privacy, licensing, support, security and commercial requirements.

---

## 4. Product Capability Model

QUANTFORGE is defined by four cooperating product-level capability groups and a cross-cutting governance/evidence layer. These four groups describe the overall product value architecture; they are distinct from the seven operator-facing Workbench capability domains defined in §19. The Workbench domains map onto these product groups and do not create seven separate products or services.

### 4.1 Research Engine

**Purpose:** Turn strategy hypotheses into explicit, deterministic and experimentally testable models.

Target capabilities:
- versioned strategy specifications and terminology;
- requirements and invariant traceability;
- market-data and source qualification interfaces;
- canonical market-event and state reconstruction;
- deterministic replay and reproducible snapshots;
- model configuration and controlled experiment definitions;
- baseline comparison, ablation and statistical evaluation;
- research reports with explicit scope and limitations.

Initial domain: CISD and its associated market-structure models.

A strategy module may not silently introduce semantics that are absent from or conflict with its approved specification.

### 4.2 Data & Evidence Foundation

**Purpose:** Establish whether an input is identifiable, admissible, temporally valid, internally consistent and suitable for a particular research or operational use.

Target capabilities:
- source registration and source observations;
- source admission and provenance;
- instrument specifications and trading-calendar context;
- raw payload integrity and canonical data contracts;
- revision/correction lineage;
- availability-time and point-in-time controls;
- dataset manifests and input/output identity;
- evidence retention, hashing and reproducibility metadata.

A hash proves byte-level integrity relative to a known digest; it does not by itself prove source authenticity, correctness or authorization.

### 4.3 Validation & Quantitative Evaluation

**Purpose:** Separate software correctness from empirical strategy quality.

Target capabilities:
- schema and contract validation;
- independent specialist validators;
- positive, negative, boundary and adversarial tests;
- cross-record and lifecycle checks;
- deterministic replay comparisons;
- historical backtesting under declared assumptions;
- realistic spread, commission, swap, slippage and execution constraints;
- baseline, ablation and sensitivity studies;
- walk-forward and out-of-sample evaluation;
- robustness and failure analysis.

A technical PASS does not imply statistical support. Statistical support does not imply release eligibility. Neither grants live-trading authorization.

### 4.4 Platform Integration & Controlled Operations

**Purpose:** Connect approved research artifacts to external trading platforms without allowing platform constraints to redefine research semantics.

Target capabilities, gated by upstream readiness:
- versioned platform data adapters;
- MT5 data export and inspection;
- EA signal and visualization modes;
- explicit risk and execution boundaries;
- Shadow and Paper workflows;
- order/position lifecycle observation and reconciliation, only when separately specified;
- monitoring, incident handling and controlled release review.

The first MT5 integration is strictly read-only. Order submission, account control, position modification, AutoTrading activation and live execution are outside the current approved operating boundary.

### 4.5 Control Center

**Purpose:** Provide an operator-facing control surface for approved local workflows, while reusing authoritative scripts, schemas and validators.

Target capabilities:
- repository and environment inspection;
- safe repository synchronization;
- allowlisted build/compile and validation jobs;
- local run orchestration and process supervision;
- evidence and report browsing;
- diagnostics and controlled artifact export;
- desktop presentation through the Workbench PySide6 UI, subject to the selected license/compliance review;
- allowlisted local job orchestration through Python application services and PowerShell 7 host support.

Python Core owns application/domain orchestration; PySide6 is the operator presentation layer; PowerShell 7 provides bounded Windows host administration and process support. PowerShell is not the primary domain engine or desktop UI, and WPF/C# is not the selected Workbench presentation direction.

The Workbench must not duplicate CISD domain logic, become a second source of truth, or expose arbitrary shell execution. Existing LOC specifications and validators remain subsystem contracts under Workbench.

### 4.6 Governance & Knowledge — cross-cutting capability

All capability groups must preserve:
- canonical ownership of decisions and specifications;
- versioned requirements, contracts and code;
- immutable or append-only evidence history where applicable;
- source commit and artifact provenance;
- explicit lifecycle and approval status;
- reviewable changes and bounded permissions;
- fail-closed behavior on unknown or incomplete states;
- human authorization at reserved decision boundaries.

---

## 5. Product Scope

### 5.1 Current product scope

The current QUANTFORGE-CISD project scope includes:
1. CISD strategy research and specification;
2. source evidence, data contracts and temporal integrity;
3. deterministic market-structure and event modeling;
4. independent validation and audit;
5. research and statistical evaluation;
6. eventual MT5 data integration and modular EA;
7. the QUANTFORGE Workbench desktop application, including repository/engineering workflows and bounded local-operations subsystems;
8. knowledge, governance and evidence continuity.

The presence of a capability in this list defines product direction, not implementation status.

### 5.2 Explicitly excluded or deferred

The following are not part of the currently authorized product baseline:
- Hermes, any Hermes runtime, local/cloud model orchestration or Hermes dependencies;
- an embedded local AI model or AI API dependency for the local application;
- an autonomous multi-agent runtime as a product prerequisite;
- arbitrary shell execution or arbitrary execution of downloaded/agent-generated scripts;
- automatic unrestricted Git pushes, merges or publication;
- broker selection, account connection or live credentials before separate approval;
- MT5 write access in the first integration;
- live order placement, position management or AutoTrading activation;
- claims of guaranteed or established profitability;
- public SaaS, multi-tenant hosting, subscriptions or external customer commitments;
- portfolio allocation across multiple strategies, unless separately specified;
- raw private ChatGPT exports or paused historical export-recovery artifacts.

Paused topics remain paused and must not be reactivated by implication.

### 5.3 Future expansion candidates

The following may be evaluated later but are not committed product requirements:
- additional strategy families beyond CISD;
- additional trading platforms or data providers;
- advanced portfolio research;
- external team collaboration;
- customer-facing packaging and licensing;
- hosted or distributed research execution.

Each candidate requires a problem statement, value case, risk assessment, owner decision and compatibility review before entering the committed roadmap.

---

## 6. Product Operating Principles

The following principles are normative for product design and delivery.

### P-001 — Evidence before progression
A workflow may advance only when its required evidence and acceptance conditions are satisfied. A missing prerequisite is BLOCKED or INDETERMINATE, never silently treated as PASS.

### P-002 — Determinism and reproducibility
Equivalent declared inputs, versions and configuration should produce equivalent canonical outputs. Any permitted nondeterminism must be identified, bounded and recorded.

### P-003 — No lookahead
Research and event reconstruction must use only information available at the evaluation time. Availability time, confirmation time and event time must not be conflated.

### P-004 — Separation of concerns
Strategy semantics, data admission, canonical contracts, validation, statistical research, platform integration, risk and execution have explicit boundaries and independently reviewable responsibilities.

### P-005 — One canonical owner per concept
Each normative concept has one canonical document or contract. Indexes and handoffs point to the owner; they do not fork its meaning.

### P-006 — Fail closed
Unknown identity, invalid schema, missing provenance, hash mismatch, stale data, unresolved semantics, unexpected paths, timeout or incomplete evidence must not be interpreted as success.

### P-007 — Human authority is explicit
AI systems and automated workflows cannot infer consent for product changes, capital exposure, account access, production release or live trading.

### P-008 — Reuse before duplication
Existing validators, schemas, runners and evidence contracts are reused where appropriate. New parallel engines require a documented technical justification.

### P-009 — Secure by boundary
Least privilege, task-scoped inputs, allowlists, sanitized evidence and explicit export review are default controls.

### P-010 — Status honesty
PLANNED, DECIDED, SPECIFIED, IMPLEMENTED, EXECUTED, PASSED, VALIDATED, EMPIRICALLY_SUPPORTED, RELEASE_ELIGIBLE and OWNER_AUTHORIZED are distinct states.

### P-011 — Modular evolution
The product should permit independently testable modules and replaceable platform adapters without introducing premature distributed-system complexity.

### P-012 — No performance promises without evidence
Any performance statement must identify dataset, period, instrument, timeframe, costs, execution assumptions, methodology and limitations.

---

## 7. Product Lifecycle and Release Gates

Product capabilities follow a gated lifecycle. The exact technical implementation of each gate belongs to the System Architecture and relevant domain specifications.

| Gate | Product stage | Required exit evidence | Not granted by this gate |
|---|---|---|---|
| G0 | Governance & product definition | Authority, scope, canonical ownership and change controls | Strategy correctness or release authority |
| G1 | Strategy & requirements | Reviewed strategy specification, requirements, invariants and traceability | Implementation correctness |
| G2 | Data & contracts | Admissible source, canonical schemas, lineage and temporal guarantees | Correct market semantics |
| G3 | Specialist validation | Independent positive/negative tests and bounded validation reports | End-to-end model completeness |
| G4 | Deterministic reference model | Replay, determinism, lifecycle and no-lookahead evidence | Profitability |
| G5 | Quantitative research | Cost-aware baselines, ablation, walk-forward, sealed OOS and robustness evidence | Broker readiness or live authority |
| G6 | Platform integration | Adapter/EA conformance, compilation and platform-specific test evidence | Risk approval or live authorization |
| G7 | Shadow / Paper operations | Monitoring, reconciliation, incident and operational evidence | Permission to use real capital |
| G8 | Release review | Independent technical, empirical, security and operational review | Owner authorization |
| G9 | Explicit owner authorization | Recorded owner decision for the exact environment, account, scope and operating limits | Unlimited or permanent authority |

No downstream gate may bypass a blocked upstream gate. Passing one gate does not imply that another gate has passed.

### 7.1 Separate status dimensions

The product must track at least these independent dimensions:
- specification and decision status;
- implementation status;
- test execution status;
- validation status;
- empirical/statistical status;
- security and operational readiness;
- release eligibility;
- owner authorization.

A single progress percentage must not collapse these dimensions into an ambiguous overall claim.

---

## 8. Product Modes and Operating Boundaries

The following mode model is a product-level target. Detailed state machines and interfaces belong in the System Architecture and platform specifications.

| Mode | Purpose | Permitted behavior | Prohibited implication |
|---|---|---|---|
| RESEARCH | Explore and specify hypotheses | Offline analysis, deterministic model development, visualization | No trade signal or execution authority implied |
| VALIDATION | Test correctness and contracts | Controlled fixtures, replay, automated tests and audit | No empirical profitability claim |
| BACKTEST | Evaluate historical behavior | Reproducible simulation with declared data/cost assumptions | No guarantee of future performance |
| SIGNAL_ONLY | Emit non-executing candidate signals | Signal calculation and diagnostic output under approved specification | No order placement |
| SHADOW | Observe live market inputs without sending orders | Compare expected behavior with observed market conditions | No broker-side trade action |
| PAPER | Simulated or broker-designated non-live workflow | Controlled simulation and operational rehearsal | No real-capital exposure; ambiguity about the environment blocks operation |
| LIVE | Real order execution | Only under a separately approved and explicitly activated operating policy | Never enabled by default or by technical success alone |

The existence of a mode in this table is not evidence that the mode is implemented or authorized. LIVE remains disabled by default and outside current authorization.

---

## 9. Data, Evidence and Trust Requirements

At product level, any consequential research or operational result must be traceable to:
- source identity and acquisition method;
- exact input artifact or dataset identity;
- applicable instrument and calendar context;
- source revision/correction lineage where relevant;
- event, observation, confirmation and availability times where applicable;
- canonical schema/contract versions;
- strategy/model and configuration versions;
- source code commit and tool/runtime versions;
- execution command/profile and environment;
- output artifacts, hashes, logs and report;
- warnings, limitations, failure states and acceptance scope.

Sensitive material must not be included merely to improve traceability. Secrets, credentials, account identifiers, raw private conversation exports and unnecessary personal data remain excluded from GitHub and ordinary evidence bundles.

Evidence is not self-authenticating. Provenance, authority, source trust and integrity are separate properties and must be represented separately.

---

## 10. Product Quality Attributes

These are product-level quality objectives. Numeric service levels and measurable thresholds must be specified only when a concrete workflow and operating environment justify them.

| Attribute | Required product behavior |
|---|---|
| Correctness | Rules and transformations are explicit, testable and traceable |
| Determinism | Canonical results are reproducible for declared inputs and versions |
| Temporal integrity | No future information is used before its availability time |
| Auditability | Decisions, runs, inputs and outputs can be inspected |
| Security | Least privilege, allowlists, sanitization and explicit authority boundaries |
| Reliability | Failures are visible; partial or ambiguous work is not reported as success |
| Maintainability | Clear module boundaries, canonical ownership and limited duplication |
| Portability | Platform-specific logic is isolated behind explicit adapters; actual support is declared |
| Performance | Runtime and resource use are measured against defined workloads, not guessed |
| Usability | Operators can understand state, risk, prerequisites and next action without hidden side effects |
| Extensibility | New strategies and adapters can be added through independent specifications and contracts |
| Recoverability | Runs and operations retain enough metadata to diagnose, reproduce or safely resume where supported |

---

## 11. Product Interfaces and External Dependencies

### 11.1 Current known interfaces

- GitHub repository and pull-request workflow for canonical source, decisions, documentation and reviewed changes.
- Local Windows environment for development and controlled validation.
- Python and PowerShell tooling for deterministic local workflows.
- MetaTrader 5 as a future platform integration target; initial data access is read-only.
- Local evidence storage outside the Git working tree by default.

### 11.2 Not yet selected or approved

- Market-data vendor/provider;
- broker, trading server or account;
- news provider;
- final calendar/timezone provider and implementation;
- external storage, hosting or cloud infrastructure;
- customer identity, authentication or billing provider.

These dependencies must be selected through explicit requirements, acceptance criteria, security review and owner approval. Product Master does not select them by assumption.

### 11.3 AI independence

The QUANTFORGE local software product must remain operable without an embedded AI model or AI API. ChatGPT and Arena may support engineering workflows under the approved company operating model, but they are not runtime dependencies of deterministic research, validation or local control workflows.

Hermes is stopped and excluded from the active product architecture.

---

## 12. Product Roadmap

The roadmap is capability-oriented. It does not replace the engineering roadmap, RP work plans or LOC specifications.

| Product stage | Focus | Exit evidence |
|---|---|---|
| S0 — Product & Governance Foundation | Product definition, authority, scope and canonical documentation | Owner-approved Product Master and traceable requirements |
| S1 — Strategy & Contract Foundation | CISD semantics, requirements, data contracts and evidence identity | Approved strategy/requirements and contract gates |
| S2 — Deterministic Research Core | Source admission, market core, specialist validation and replay | Deterministic reference model with bounded validation evidence |
| S3 — Quantitative Research | Backtest protocol, costs, ablation, OOS and robustness | Reproducible empirical evaluation |
| S4 — Platform Data Integration | Read-only MT5 data adapter and data conformance | Verified export/inspection evidence |
| S5 — Signal & Operator Workflows | Signal-only EA capabilities and local control workflows | Compile, integration and operator acceptance evidence |
| S6 — Shadow & Paper Operations | Monitoring, reconciliation, incidents and operational rehearsal | Stable non-live operational evidence |
| S7 — Release Assessment | Independent review of technical, statistical, security and operational readiness | Release eligibility recommendation |
| S8 — Owner-authorized deployment | Exact deployment scope and explicit owner decision | Recorded, bounded authorization |

LOC-0/LOC-1 and the CISD RP roadmap are execution workstreams that contribute to these product stages. Their own canonical documents remain authoritative for detailed acceptance and implementation.

---

## 13. Product Acceptance and Definition of Done

The Product Master acceptance criteria are:
1. product identity, mission, target outcomes and scope are explicit;
2. approved company roles and authority limits are represented accurately;
3. capability groups and their boundaries are defined without claiming nonexistent implementation;
4. current scope, exclusions and deferred candidates are unambiguous;
5. lifecycle gates distinguish correctness, empirical evidence, release eligibility and owner authorization;
6. data/evidence, security, AI-independence and fail-closed principles are explicit;
7. product-level requirements do not contradict active governance, Company Operating Model, Product Requirements, Strategy Specification or Engineering Roadmap;
8. unresolved business/product decisions are listed rather than silently decided;
9. the canonical System Architecture derives components and interfaces from this document without changing its approved product intent.

### 13.1 Product-level acceptance criteria

| ID | Acceptance criterion | Verification method |
|---|---|---|
| PM-AC-001 | QUANTFORGE is defined as a research-to-controlled-operations platform, not only an EA | Document review |
| PM-AC-002 | CISD is identified as the initial strategy domain; future strategy support is not falsely claimed as implemented | Scope review |
| PM-AC-003 | Four capability groups and cross-cutting governance/evidence are defined | Coverage review |
| PM-AC-004 | Taha/Alice/Arena responsibilities match the approved company model | Cross-document review |
| PM-AC-005 | Local software has no AI runtime/API dependency | Constraint review |
| PM-AC-006 | Initial MT5 boundary remains read-only | Constraint review |
| PM-AC-007 | LIVE is default-closed and requires explicit owner authorization | Governance review |
| PM-AC-008 | Technical correctness and empirical performance are separate | Gate review |
| PM-AC-009 | Evidence and provenance requirements cover consequential results | Coverage review |
| PM-AC-010 | Product roadmap does not imply implementation or validation | Status audit |
| PM-AC-011 | No conflict with canonical Strategy Specification, LOC Product Requirements or Engineering Roadmap | Traceability review |
| PM-AC-012 | Product decisions reserved to the owner remain open until explicitly decided | Owner review |
| PM-AC-013 | The seven Workbench capability domains are defined in the Workbench Charter and mapped to the four product-level capability groups without creating duplicate product/service boundaries | Cross-document architecture review |

---

## 14. Owner-Approved Initial Product Decisions — 2026-11-25

The Product Owner explicitly approved all five decisions below on 2026-11-25. They define the initial product baseline and are normative for System Architecture derivation.

| Decision ID | Approved decision | Scope and interpretation |
|---|---|---|
| QF-PROD-001 | QUANTFORGE begins as an internal, proprietary platform | Commercialization, external licensing and customer-facing commitments are not in the initial product scope; any later transition requires a separate owner decision |
| QF-PROD-002 | Product delivery is Desktop-first and Local-first | The initial operator experience and core workflows are local on Windows; hosted/cloud components are deferred unless a demonstrated need, threat model and explicit owner decision justify them |
| QF-PROD-003 | Multi-strategy portfolio research and portfolio allocation are excluded from the initial scope | Initial research focuses on a strategy at a time; preserve clean extension boundaries, but do not implement portfolio allocation as part of the initial baseline |
| QF-PROD-004 | Operator autonomy is staged and human-controlled | Progression begins with read-only, then may advance through signal-only, Shadow and Paper after their gates; LIVE order authority is not granted and remains disabled by default |
| QF-PROD-005 | The initial user is the Founder / authorized internal operator | No external customer profile, multi-tenant model, subscription or external service commitment is included in the initial baseline |

### 14.1 Consequences for System Architecture

1. Prefer a local Windows desktop operating model and local evidence storage; do not introduce cloud infrastructure as a required runtime dependency.
2. Treat external integrations as explicit adapters with bounded permissions and replaceable interfaces.
3. Do not introduce portfolio aggregation, capital allocation across strategies or multi-tenant/customer isolation into the initial architecture.
4. Model operating modes and authorization boundaries explicitly; read-only is the initial MT5 access boundary.
5. Keep LIVE execution outside the initial authorized operating scope. Any future consideration requires separate product, risk, security and owner authorization.
6. Preserve extension points where inexpensive and non-disruptive, but do not build deferred capabilities speculatively.

These decisions are approved initial-scope constraints, not claims that the corresponding capabilities have been implemented or validated.

---

## 15. Canonical Document Ownership and Relationships

| Concern | Canonical owner | Product Master relationship |
| Workbench product capabilities and desktop application boundary | QUANTFORGE_WORKBENCH_PRODUCT_CHARTER_FA.md | Defines Workbench identity and capability domains; does not replace overall Product Master scope |
|---|---|---|
| Product identity, outcomes, scope and capability model | This Product Master | Primary source |
| Company roles and Local Evidence Pipeline decisions | `QUANTFORGE_COMPANY_OPERATING_MODEL_AND_LOCAL_EVIDENCE_PIPELINE_FA.md` | Inherits approved authority and operating constraints |
| Engineering layers and CISD delivery roadmap | `QUANTFORGE_CISD_ENGINEERING_ARCHITECTURE_AND_ROADMAP_FA.md` | Supplies existing engineering baseline; detailed architecture is not duplicated |
| Local Control Center functional requirements | `docs/09_LOCAL_CONTROL_CENTER/PRODUCT_REQUIREMENTS.md` | Specialized product requirements for LOC |
| CISD trading semantics | `docs/03_STRATEGY/CISD_STRATEGY_SPECIFICATION.md` | Initial strategy domain; remains DRAFT / NOT APPROVED |
| Decisions and their rationale | Decision Register and referenced canonical decision documents | Product Master records implications, not duplicate rationale |
| File inventory and physical/semantic map | `QUANTFORGE_FILE_CATALOG_AND_SYSTEM_MAP_FA.md` | Navigation and file lifecycle only |
| System architecture | `QUANTFORGE_SYSTEM_ARCHITECTURE_FA.md` | Technical architecture derived from this approved Product Master; must preserve QF-PROD-001..005 and must not claim implementation |
| Current operational state and next action | Current Session Handoff | Snapshot only; not a product specification |

This document does not supersede specialized requirements, schemas, strategy rules, governance or evidence contracts.

---

## 16. Change Control

- Product scope, customer model, business model, capital exposure, account access, live operation and release authority are owner-reserved.
- Technical structure, module boundaries and implementation choices may be refined by the delegated technical owner when they do not alter reserved product decisions or approved constraints.
- Any change to an approved company role, AI authority boundary, MT5 access level, evidence publication boundary or live-trading restriction requires the appropriate explicit approval and canonical decision update.
- Every normative change must identify its source decision, impacted requirements, dependent documents and migration/compatibility consequences.
- Product Master changes must be reflected in the Knowledge Index and Handoff when they alter canonical ownership, project state or next action.

---

## 17. References

1. `AI_START_HERE_AND_OPERATING_PROTOCOL_FA.md`
2. `QUANTFORGE_CISD_PROJECT_KNOWLEDGE_INDEX_FA.md`
3. `QUANTFORGE_CISD_CURRENT_SESSION_HANDOFF_FA.md`
4. `QUANTFORGE_DECISION_REGISTER_FA.md`
5. `QUANTFORGE_COMPANY_OPERATING_MODEL_AND_LOCAL_EVIDENCE_PIPELINE_FA.md`
6. `QUANTFORGE_CISD_ENGINEERING_ARCHITECTURE_AND_ROADMAP_FA.md`
7. `docs/09_LOCAL_CONTROL_CENTER/PRODUCT_REQUIREMENTS.md`
8. `docs/03_STRATEGY/CISD_STRATEGY_SPECIFICATION.md`
9. `QUANTFORGE_FILE_CATALOG_AND_SYSTEM_MAP_FA.md`
10. `QUANTFORGE_SYSTEM_ARCHITECTURE_FA.md` — technical architecture derived from this Product Master; product intent remains governed here.

---

## 18. Version History

| Version | Date | Change |
|---|---|---|
| 0.1.0 | 2026-11-25 | Initial consolidated Product Master draft; separates approved operating constraints from owner-reserved product decisions and establishes the baseline for subsequent System Architecture. |
| 0.1.1 | 2026-11-25 | Clarify PAPER-mode fail-closed wording and add non-binding recommendations for the five owner-reserved product decisions. No owner decision is inferred. |
| 0.2.0 | 2026-11-25 | Product Owner approved all five initial-scope decisions; record QF-PROD-001..005, convert §14 recommendations into normative decisions, add architecture consequences and promote document to APPROVED BASELINE. |
| 0.2.1 | 2026-11-25 | Update canonical relationship to the created System Architecture; clarify that Product Master remains the product-level authority and architecture is its technical derivation. No product scope decision changed. |
| 0.4.0 | 2026-11-29 | Reconcile Workbench's seven application capability domains with the four higher-level QUANTFORGE product capability groups; clarify the Product Warehouse boundary and align the Control Center subsystem with Python Core, PySide6 presentation and PowerShell 7 host support. |


## 19. QUANTFORGE Workbench product direction — updated 2026-11-29

The Product Owner has selected QUANTFORGE Workbench as the primary Windows desktop application for the QUANTFORGE product. The Workbench application capability model contains seven bounded domains:

1. **Engineering & Repository Management** — canonical repository workflows, local working-copy integrity, governed synchronization, validation and controlled change integration.
2. **Product Intake & Warehouse** — immutable original intake, quarantine, provenance and classification, technical qualification, version registration and controlled availability to engineering workflows.
3. **Quantitative Research** — qualified market-data use, multi-symbol/multi-timeframe research, deterministic experiments, backtesting and statistical evaluation.
4. **Strategy Development & Validation** — versioned strategy requirements/specifications, reference fixtures, deterministic models, independent validators and acceptance evidence. CISD semantics remain subject to the separate Strategy Specification and its approval gates.
5. **MT5 Operations** — bounded platform integration and staged operating modes under the existing READ_ONLY / Demo-not-authorized / LIVE-locked boundaries.
6. **Evidence, Audit & Journal** — provenance, manifests, reproducibility, append-only audit history and complete opportunity/trade journaling.
7. **Arena Workspace & Artifact Exchange** — bounded mission production, structured ZIP exchange, quarantine and inspection, Alice's independent review and controlled integration.

These are Workbench capability domains within one Local-first Modular Monolith, not seven independently deployed services. Their boundaries must remain independently testable and use explicit contracts. The four product-level groups in §4 remain the higher-level QUANTFORGE product architecture; the seven Workbench domains map onto them rather than replacing them.

**Product Warehouse boundary:** Warehouse is a first-class Workbench domain. Original bytes and versions are preserved immutably; inspection/extraction and working copies are separated from originals; provenance, classification, integrity and technical qualification are recorded before a product is made available to a mission. A matching SHA-256 digest proves byte integrity against a known digest, not authenticity, authority, correctness or safety. No file is automatically executed or promoted. Detailed lifecycle states, data model, contracts, retention and promotion controls remain subject to a dedicated architecture specification and acceptance review; this paragraph does not approve any uncreated schema.

Workbench includes repository synchronization, Arena ZIP exchange, product intake, research and strategy workflows, deterministic backtesting, MetaTrader 5 integration, staged operating modes and complete trade/opportunity journaling. This does not collapse domain engines, the broker adapter, backtest engine, risk controls or Warehouse storage into one unstructured component. They remain independently testable modules behind explicit interfaces.

The Workbench Product Charter is the canonical owner of Workbench identity and capability boundaries. The System Architecture owns technical decomposition. Existing Local Control Center requirements and LOC-0/LOC-1 plans are retained as subsystem specifications or historical implementation plans; they do not define a separate competing product.

The selected technical direction is Local-first Modular Monolith, Python Core, PySide6 desktop UI subject to license/compliance review, MQL5 platform adapter, PowerShell 7 Windows host support, SQLite operational state/journal and versioned filesystem artifacts for datasets and immutable evidence.

Trading boundaries remain unchanged: MT5 begins READ_ONLY; Signal-only and Shadow do not submit orders; Demo requires separate explicit authorization; LIVE remains DISABLED / LOCKED / NOT AUTHORIZED. The existence of these Workbench capability areas is not evidence of implementation or permission to trade.
