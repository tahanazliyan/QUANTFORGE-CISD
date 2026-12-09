# QUANTFORGE — System Architecture

- Document ID: QF-SYSTEM-ARCH-001
- Version: 0.5.0
- Status: TECHNICAL ARCHITECTURE BASELINE / NOT IMPLEMENTED AS A COMPLETE SYSTEM
- Date: 2026-11-25
- Last updated: 2026-12-09
- Product baseline: `QUANTFORGE_PRODUCT_MASTER_SPECIFICATION_FA.md` v0.4.0 — APPROVED BASELINE
- Technical authority: Alice (delegated CTO / Chief Architect)
- Product, capital, account and release authority: Taha (Product Owner)
- Repository: `tahanazliyan/QUANTFORGE-CISD`
- Canonical path: `docs/00_CONTROL_CENTER/QUANTFORGE_SYSTEM_ARCHITECTURE_FA.md`
- Scope: logical architecture, component boundaries, runtime topology, data flows, contracts, security, deployment, failure handling and technical decision baseline

> **Status notice:** This document defines the target technical architecture derived from the approved Product Master. It is an architecture baseline, not evidence that the target system has been implemented, tested, validated, released or authorized for trading. Existing canonical schemas, specialist validators, LOC specifications, company operating decisions and the CISD Strategy Specification retain their own authority. The CISD Strategy Specification remains DRAFT / NOT APPROVED.

---

## 1. Purpose, Authority and Relationship

### 1.1 Purpose

This document defines how QUANTFORGE is to be structured and how its parts interact. It translates the approved product capabilities and constraints into:
- logical components and responsibilities;
- dependency and interface rules;
- local deployment and execution topology;
- data, evidence and provenance flows;
- security and trust boundaries;
- failure and status semantics;
- implementation sequencing and architecture acceptance.

It does not restate CISD trading rules, duplicate JSON Schemas, replace LOC-0/LOC-1 contracts, or claim implementation status.

### 1.2 Authority

The Product Owner has delegated technical architecture decisions to Alice under the active Technical Decision Authority & Evidence Governance policy. Product scope, commercialization, capital exposure, account access, production release and live-trading authorization remain owner-reserved.

This architecture may decide technical structure within the approved product boundary. It may not expand the product boundary or reinterpret unresolved strategy rules as approved behavior.

### 1.3 Canonical relationship

| Concern | Canonical owner | This document's role |
|---|---|---|
| Product identity, outcomes, scope and approved product decisions | Product Master v0.4.0 | Derives technical structure; does not redefine product intent |
| Stable product/company decisions | Decision Register and the relevant rationale document | Records technical architecture decisions separately |
| Company roles and local operating model | Company Operating Model v1.4.3 | Preserves role, authority and QF-GOV-002 direct-integration boundaries |
| CISD market semantics | CISD Strategy Specification and RP decision/contracts | Treats the current strategy document as DRAFT / NOT APPROVED |
| Data/event schemas and hash recipes | Canonical files under `docs/04_SCHEMAS/` | Consumes existing contracts; no parallel schema authority |
| Specialist validation and local validation | `tools/cisd-validation/`, `tools/local-validation/` | Defines adapters and boundaries; does not duplicate validators |
| Workbench Local Operations subsystem requirements | Product Requirements, LOC-0 and Local Validation Bridge; LOC-1 plan is HISTORICAL / SUPERSEDED | Preserves LOC-0 requirements as subsystem specifications; Workbench remains the primary product shell |
| Engineering sequence and current progress | Engineering Architecture & Roadmap; Progress Model | Maps target components to existing roadmap; does not change Gate weights |
| Current operational state | Current Session Handoff | Handoff remains a snapshot, not architecture authority |

If two documents conflict, follow the active governance hierarchy and the canonical owner of the affected concept. Do not silently resolve a strategy or product conflict inside an implementation.

---

## 2. Architecture Drivers and Approved Constraints

### 2.1 Normative product constraints

The architecture MUST preserve the following Product Owner decisions:

| Decision | Architectural consequence |
|---|---|
| QF-PROD-001 — Internal proprietary platform | No public SaaS, external licensing, customer onboarding or commercial service boundary in the initial architecture |
| QF-PROD-002 — Desktop-first / Local-first | Primary runtime and operator workflows execute locally on Windows; cloud services are not required runtime dependencies |
| QF-PROD-003 — No portfolio allocation in initial scope | No multi-strategy capital allocator, portfolio optimizer or cross-strategy exposure engine in the initial product baseline |
| QF-PROD-004 — Staged, human-controlled autonomy | Read-only precedes signal-only, Shadow and Paper; LIVE remains disabled and unauthorized by default |
| QF-PROD-005 — Founder / authorized internal operator | Single-owner/internal-operator assumptions; no multi-tenant identity or customer-management subsystem |

### 2.2 Existing approved constraints

The architecture MUST also preserve:
- one canonical source of truth in the version-controlled GitHub repository for code, specifications, decisions and reviewed documentation;
- a local execution plane for deterministic research, validation and control workflows;
- no embedded local AI model and no AI API dependency in the QUANTFORGE runtime;
- Hermes and its runtime/provider paths remain excluded;
- Python Core for the primary Workbench application and deterministic domain modules; PowerShell 7 for Windows host orchestration and support;
- PySide6 is the selected desktop UI direction, subject to license/compliance review before distribution;
- initial MT5 integration is read-only;
- no broker login, account control, order submission, order modification, position closure or AutoTrading toggle in the initial integration;
- local evidence outside the Git working tree by default;
- explicit, allowlisted and reviewable GitHub evidence export; no silent or arbitrary publication;
- no arbitrary shell execution or unreviewed dynamic script execution;
- fail-closed behavior on unknown, incomplete, ambiguous, tampered or unauthorized states;
- no technical PASS implies profitability, release eligibility or live authorization.

### 2.3 Architecture quality drivers

The dominant quality attributes are deterministic behavior, temporal correctness, reproducibility, auditability, security, modularity, maintainability and explicit failure visibility. Performance is important but must be measured against defined workloads; no numeric service-level target is invented here.

---

## 3. Architecture Style

### 3.1 Selected style: Local-first Modular Monolith

The initial QUANTFORGE software architecture is a **Local-first Modular Monolith with explicit ports-and-adapters boundaries**.

This means:
- the core research and validation capabilities are organized as strongly separated modules;
- modules are invoked in-process where practical, using typed interfaces and canonical contracts;
- process boundaries are introduced only where they provide meaningful isolation, supervision or platform separation;
- local workflows are orchestrated by explicit command/job entry points;
- platform-specific code is isolated behind adapters;
- evidence artifacts and versioned contracts connect workflows that must remain independently executable or auditable.

This is not a single unstructured application. Module ownership, dependency direction and public interfaces are mandatory.

### 3.2 Why not microservices initially

Microservices, message brokers, service meshes, distributed databases and cloud orchestration would add deployment, networking, authentication, observability and failure complexity without a demonstrated multi-user or distributed-workload requirement. They conflict with the approved Desktop-first / Local-first initial product boundary.

A later distributed execution model may be evaluated only through a separate architecture decision and owner-approved product change.

### 3.4 Delegated technical architecture decisions

The following technical decisions are selected under the active delegated technical authority. They do not change owner-reserved product or capital decisions.

| Decision ID | Technical decision | Rationale / consequence |
|---|---|---|
| QF-ARCH-001 | Use a Local-first Modular Monolith with explicit ports-and-adapters boundaries for the initial product | Keeps modules testable and replaceable without premature distributed-system complexity |
| QF-ARCH-002 | Assign Python to the Workbench Core and deterministic data/research/validation tasks, PySide6 to the desktop UI subject to license review, PowerShell 7 to Windows host support, and MQL5 to MT5 platform integration | Reuses the approved stack and separates platform/presentation concerns |
| QF-ARCH-003 | Use SQLite for operational relational state and journal records; use versioned filesystem artifacts for large datasets and immutable evidence | Separates queryable operational state from immutable, content-addressed artifacts |
| QF-ARCH-004 | Use typed in-process interfaces for Python modules and versioned JSON contracts with structured process arguments across LOC process boundaries; no local HTTP service is required initially | Makes boundaries explicit, inspectable and testable |
| QF-WB-001 | Use Workbench as the desktop shell and workflow coordinator; keep domain engines, validators, risk controls and platform adapters independently testable | Preserves modularity and avoids duplicated domain logic |
| QF-ARCH-006 | Keep the initial MT5 adapter read-only and structurally separate from any order/trade API | Prevents accidental expansion of account or execution capability |

### 3.3 Dependency rule

Dependencies flow inward toward stable domain contracts:

1. Domain and deterministic core modules MUST NOT depend on UI, PowerShell orchestration, MT5 APIs, GitHub APIs or AI services.
2. Validation modules consume canonical contracts and reference outputs; they MUST NOT silently change domain semantics.
3. Platform adapters translate external data to/from approved contracts; they MUST NOT become the canonical source of strategy rules.
4. The Control Center orchestrates registered operations; it MUST NOT reimplement CISD calculations or validation rules.
5. Reporting and UI are projections of authoritative manifests and canonical outputs; they MUST NOT become independent sources of truth.

---

## 4. System Context

### 4.1 Actors and external systems

| Actor / system | Interaction | Trust assumption |
|---|---|---|
| Taha — Product Owner / authorized operator | Approves product decisions, initiates permitted operations, owns capital and release authorization | Human authority; no AI may infer consent |
| Alice — CTO / Chief Architect | Architecture, technical decisions, mission design, review and continuity | Delegated technical authority only |
| Arena — bounded AI engineering employee | May execute scoped engineering missions after identity and permission gates | Not a product runtime dependency; output is untrusted until reviewed |
| Windows workstation | Hosts local runtime, development tools, MT5 terminal and local evidence | User-controlled endpoint; not an OS sandbox |
| GitHub repository | Stores canonical source, schemas, decisions, documentation and reviewed changes | Repository content is untrusted until reviewed and pinned |
| Existing Local Validation Bridge | Executes existing synchronization, schema, semantic, specialist and compile tasks within their documented scopes | Reuse only by exact reviewed entry point and known side effects |
| MetaTrader 5 terminal | Future read-only market-data export/inspection source | No account or trading authority in the initial adapter |
| Market-data provider | Future source of historical/current data | Not selected; admission and trust must be established before use |
| Calendar/timezone source | Future source of sessions, holidays, DST and instrument-time context | Not selected; unresolved semantics remain explicit |

### 4.2 Control plane versus execution plane

**Control plane**
- GitHub source repository;
- canonical specifications, decisions and schemas;
- Pull Requests and technical review;
- versioned release/validation evidence and handoffs.

**Local execution plane**
- Windows workstation;
- PowerShell 7 supervisor and registered jobs;
- isolated Python runtime;
- deterministic research/validation modules;
- MT5 read-only adapter when separately gated;
- local evidence and dataset storage.

GitHub is not the runtime database for market data or run outputs. Local execution does not silently publish its private evidence to GitHub.

### 4.3 Context diagram

```mermaid
flowchart LR
    Owner[Product Owner / Operator]
    GitHub[GitHub Canonical Repository]
    Desktop[Windows Local Runtime]
    MT5[MT5 Terminal - Read Only]
    Provider[Approved Data Provider - Not Yet Selected]
    Evidence[Local Evidence Store]
    AI[Alice / Arena Engineering Workflow]

    Owner -->|explicit approved commands| Desktop
    AI -->|reviewed source and mission artifacts| GitHub
    GitHub -->|pinned reviewed source| Desktop
    Provider -->|admitted source observations| Desktop
    MT5 -->|read-only exports| Desktop
    Desktop -->|manifests / reports / hashes| Evidence
    Desktop -->|sanitized allowlisted artifacts only| GitHub
```

The diagram describes intended boundaries, not current implementation status or active provider connections.

---

## 5. Logical Architecture and Layer Responsibilities

The architecture retains the established L0–L8 engineering layers. Product capability groups map across them; they are not separate deployable services.

| Layer | Name | Primary responsibility | Key outputs |
|---|---|---|---|
| L0 | Governance & Product Control | Authority, product scope, decisions, risk policy, change and release governance | Approved decisions, policy and traceability |
| L1 | Strategy & Requirements | Strategy hypotheses/specifications, requirements, invariants and acceptance | Versioned strategy and requirement contracts |
| L2 | Source Evidence & Admission | Source observations, acquisition, provenance, source qualification, calendar and instrument context | Admitted, point-in-time-qualified source data |
| L3 | Canonical Contracts & Identity | Typed identities, schema validation, lineage, hashes, revisions and lifecycle contracts | Canonical versioned data/evidence envelopes |
| L4 | Deterministic Market Core | Pure deterministic market-state calculations and event reconstruction | Reference events, state snapshots and replay outputs |
| L5 | Validation & Audit | Independent specialist, contract, cross-record, adversarial and replay checks | Bounded validation results and audit evidence |
| L6 | Research & Statistics | Backtesting, costs, model comparison, ablation, walk-forward and OOS | Reproducible experiment results and statistical reports |
| L7 | Platform Integration | Platform-specific adapters, MT5 data export, later signal/EA integration | Versioned adapter outputs and platform conformance evidence |
| L8 | Controlled Operations | Shadow/Paper monitoring, risk interlocks, reconciliation, incidents and release review | Operational evidence and release eligibility recommendation |

### 5.1 Cross-cutting services

The following concerns span multiple layers and must have one canonical implementation/contract owner each:
- identity and provenance resolution;
- time, availability and point-in-time semantics;
- instrument precision and calendar context;
- configuration and reproducibility;
- evidence manifests and artifact hashing;
- status derivation and failure classification;
- diagnostics and structured logging;
- authorization and security policy.

Cross-cutting does not mean duplicated. Each concept must have one canonical contract and implementation boundary.

### 5.2 Product-level capability and Workbench-domain mapping

The four Product Master capability groups remain the top-level QUANTFORGE product architecture. The seven Workbench domains are application/workflow boundaries mapped onto those groups; they do not create independent products, services or new engineering layers.

**Product Master capability groups**

| Product capability group | Primary layers |
|---|---|
| Research Engine | L1, L2, L3, L4, L6 |
| Data & Evidence Foundation | L2, L3, with evidence services across all layers |
| Validation & Quantitative Evaluation | L5, L6 |
| Platform Integration & Controlled Operations | L7, L8 |
| Governance & Knowledge | L0 and cross-cutting evidence/decision controls |

**Workbench capability domains**

| Workbench domain | Primary layers / boundaries |
|---|---|
| Engineering & Repository Management | L0 governance, repository tooling and controlled integration workflows |
| Product Intake & Warehouse | L2 source admission, L3 identity/contracts, quarantine and artifact storage |
| Quantitative Research | L2–L4 data and deterministic core, L6 experiments/statistics |
| Strategy Development & Validation | L1 specifications, L4 reference behavior, L5 independent validation; empirical evaluation in L6 |
| MT5 Operations | L7 bounded MT5 adapter and L8 operating-mode/authorization controls |
| Evidence, Audit & Journal | Cross-cutting provenance, manifests, audit and journal persistence across L0–L8 |
| Arena Workspace & Artifact Exchange | L0 mission authority, package quarantine/inspection, provenance and controlled integration |

The Workbench desktop shell and local host orchestration coordinate approved workflows across these domains; they are presentation/orchestration concerns, not additional strategy or data-authority layers.

---

## 6. Component Architecture

### 6.1 Governance and specification components

**Responsibilities**
- own product, strategy, requirement and architecture versions;
- resolve authority and approval boundaries;
- maintain canonical decision and requirement traceability;
- define Gate entry/exit evidence;
- prevent implementation from silently filling unresolved semantics.

**Interfaces**
- versioned Markdown specifications and decision records;
- versioned JSON Schemas and typed contracts;
- Git commit and Pull Request identity.

**Constraints**
- conversation context is not a canonical runtime dependency;
- an implementation commit does not approve a rule;
- unresolved CISD strategy decisions remain blocked/provisional as specified by their owner document.

### 6.2 Source Evidence and Admission

**Responsibilities**
- identify source/provider and acquisition method;
- capture immutable source observations and source-byte identity;
- qualify instrument, calendar, coverage, revisions and availability;
- reject incomplete, stale, conflicting or unverifiable inputs;
- expose only admitted data to downstream canonicalization.

**Boundary**
- provider-specific logic belongs in source adapters;
- source admission rules belong in their canonical policy/contract;
- the SOURCE_ADMISSION policy-body grammar/interpreter MUST NOT be invented while its normative grammar remains unresolved.

**Output**
- source observation and admission evidence linked to exact input artifacts, revisions and point-in-time metadata.

### 6.3 Canonical Data and Contract Layer

**Responsibilities**
- validate existing canonical schemas;
- resolve typed references and identity links;
- preserve exact hash recipes and lineage;
- model candle revisions/corrections and lifecycle;
- expose canonical records to the market core.

**Rules**
- existing schemas under `docs/04_SCHEMAS/` remain authoritative;
- do not create parallel schema files for the same concept;
- byte hashes are computed over exact declared bytes unless a canonicalization recipe explicitly says otherwise;
- provenance, source authenticity, authority and byte integrity are distinct properties;
- event time, observation time, confirmation time and availability time must not be conflated.

### 6.4 Deterministic Market Core

**Responsibilities**
- consume canonical, admitted inputs;
- implement approved RP-01 through RP-06 semantics as deterministic transformations;
- emit typed events and state snapshots;
- support replay, correction handling and dependency invalidation;
- expose pure or side-effect-controlled interfaces.

**Design constraints**
- no network, file-system, UI, MT5 or broker calls inside pure calculation functions;
- time must be explicit input, not read implicitly from wall clock;
- ordering and tie-break behavior must be specified;
- no lookahead: each decision may consume only information available at its evaluation time;
- deterministic replay must account for source corrections and event invalidation;
- an unresolved semantic requirement blocks the dependent behavior.

**Existing-code rule**
The existing `tools/cisd-validation/reference_model.py` and related validators must be inspected before any future package extraction. Reuse, evolve or migrate the existing implementation; do not create a duplicate `src/quantforge/core/reference_model.py` without a documented migration decision.

### 6.5 Validation and Audit

**Responsibilities**
- schema/contract validation;
- specialist RP validators;
- cross-record and lifecycle validation;
- independent reference and replay comparisons;
- positive, negative, boundary and adversarial tests;
- report the exact validated scope and limitations.

**Separation**
- the validator may consume implementation output but cannot be the only oracle for the same logic;
- test fixtures and expected outputs must be versioned;
- a validator PASS is limited to the tested contract and commit;
- validation does not imply empirical performance or release eligibility.

### 6.6 Research and Statistical Evaluation

**Responsibilities**
- define reproducible experiment manifests;
- evaluate Model A/B/C only as specified by the strategy document after its approval;
- use matched opportunities, baseline comparisons and ablation;
- account for spread, commission, swap, slippage, gaps and execution constraints;
- preserve chronological IS/validation/OOS separation and sealed OOS;
- analyze robustness, sensitivity, sample size, uncertainty and selection bias.

**Constraints**
- no tuning on sealed OOS;
- no backtest result without dataset provenance and exact strategy/configuration identity;
- no claim of profitability from technical correctness or a small/selected sample;
- no portfolio allocation across strategies in the initial product baseline.

### 6.7 Platform Integration and MT5 Adapter

**Initial scope**
- export and inspect selected symbol/timeframe/date-range bars;
- collect only required instrument metadata;
- validate ordering, duplicates, gaps, incomplete bars and OHLC invariants;
- preserve source terminal/export method identity without account secrets.

**Prohibited in initial adapter**
- account login or account identity workflows;
- order send/modify/cancel/close methods;
- position control;
- balance/equity management;
- AutoTrading activation;
- broker credentials or trading permissions.

A future signal-capable EA is a separate L7 work package after upstream strategy, contract, validation and reference-model gates. Signal calculation, risk, execution, persistence and UI must remain separate modules. Any execution capability requires new owner-approved requirements and risk/security gates.

### 6.8 Risk and Controlled Operations

**Target responsibilities**
- enforce approved risk limits before any future execution request;
- monitor stale data, feed disconnection, platform health and state drift;
- reconcile expected and observed platform state;
- provide stop/kill mechanisms and incident records;
- preserve a fail-closed state when authorization, account, market or reconciliation inputs are unknown.

**Current boundary**
Risk/operations architecture may be designed as a future capability, but no live execution is authorized. No broker/account adapter or order lifecycle is part of the current initial integration.

### 6.9 Workbench Desktop Presentation and Local Operations

Workbench is the single operator-facing desktop product. The PySide6 presentation layer invokes approved Python application services and registered workflows; it does not own strategy semantics, persistence invariants, validation rules, risk policy or broker operations.

**Responsibility split**
- PySide6: desktop presentation, navigation, operator input and rendering of workflow state/evidence; distribution remains gated on license/compliance review.
- Python Core: application services, domain orchestration, typed in-process interfaces and workflow coordination.
- PowerShell 7: bounded Windows host support, setup/diagnostics, process supervision and approved administrative automation; it is not the primary domain engine or desktop UI.
- Existing LOC-0 contracts, Local Validation Bridge and specialist validators remain reusable subsystem capabilities; no parallel validator or competing Control Center product is created.

**Local workflow constraints**
- Only exact registered job IDs/versions and pinned scripts may execute.
- No arbitrary command, shell fragment, user-supplied executable or script path.
- Preserve synthetic-first deterministic validation, structured manifests, deterministic reports and SHA-256 artifact inventories.
- Evidence roots remain outside the Git working tree by default.
- LOC-1 remains a historical/superseded synthetic-only implementation plan; it is not a mandate for a WPF application or a complete Workbench runtime.
- No automatic package installation, global-Python fallback, privilege elevation or claim that process supervision is an OS sandbox.

---

## 7. Module Boundaries and Dependency Contracts

### 7.1 Logical module map

The following is the target module decomposition, not a claim that all packages currently exist:

| Module | Owns | Must not own |
|---|---|---|
| `governance` | decision/status/approval references | strategy calculations |
| `contracts` | typed models and schema-facing adapters | source acquisition |
| `data.sources` | provider-specific acquisition | canonical strategy semantics |
| `data.admission` | source qualification and provenance | trading signals |
| `data.canonical` | canonical candles/revisions/identity | UI or broker actions |
| `core.market` | deterministic market-state logic | I/O and external APIs |
| `validation` | independent validators and test oracles | authoring normative rules |
| `research` | experiments, backtests, metrics and statistics | source truth mutation |
| `platform.mt5` | MT5 data and later signal adapter | canonical strategy authority |
| `risk` | risk policy evaluation and interlocks | owner authorization |
| `operations` | monitoring, reconciliation and incidents | changing strategy semantics |
| `control_center` | job registry, orchestration and operator presentation | duplicate domain logic |
| `evidence` | run manifests, artifact inventory and provenance | deciding product/strategy authority |

### 7.2 Dependency direction

```mermaid
flowchart TD
  Contracts[Canonical Contracts]
  Data[Data Sources and Admission]
  Core[Deterministic Market Core]
  Validation[Validation and Audit]
  Research[Research and Statistics]
  Platform[Platform Adapters]
  Risk[Risk and Operations]
  Control[Local Control Center]
  Evidence[Evidence and Provenance]

  Data --> Contracts
  Core --> Contracts
  Validation --> Contracts
  Validation --> Core
  Research --> Core
  Research --> Data
  Platform --> Contracts
  Platform --> Core
  Risk --> Contracts
  Risk --> Platform
  Control --> Evidence
  Control --> Validation
  Control --> Research
  Control --> Platform
  Data --> Evidence
  Core --> Evidence
  Validation --> Evidence
  Research --> Evidence
  Platform --> Evidence
  Risk --> Evidence
```

Arrows indicate dependency or artifact consumption, not permission to bypass Gate ordering. Control Center may invoke a job only when its registered prerequisites and scope allow it.

### 7.3 Interface types

| Boundary | Preferred interface | Rationale |
|---|---|---|
| Python module to Python module | Typed function/service interface with immutable input/output models | Low overhead, deterministic and easy to test |
| Process to process in LOC | Versioned JSON request/result contracts and structured process arguments | Supervised, auditable and shell-free |
| Long-running local workflow to evidence | Filesystem artifacts plus versioned manifest | Reproducibility and inspection without a service dependency |
| Research core to MT5 | Versioned file/package contract initially; adapter-specific mapping later | Platform separation and parity testing |
| Operator to local workflow | Workbench PySide6 desktop shell over Python Core services; CLI workflow remains independently testable | UI and CLI invoke the same registered operations; no duplicate domain logic |
| Local evidence to GitHub | External quarantine and allowlist validation, Alice technical review, then direct integration on assistant/direct-development under QF-GOV-002; PR to main only for an owner-authorized release candidate | Prevent accidental disclosure, routine branch/PR proliferation and uncontrolled writes |

No local HTTP service, message broker or separate database server is required by the initial architecture. SQLite is an embedded local database, not a separately operated database server.

---

## 8. Data Architecture and Evidence Model

### 8.1 Data zones

| Zone | Content | Mutability policy |
|---|---|---|
| Z1 — Raw Source | Exact acquired provider/export bytes and acquisition metadata | Immutable; corrections create new observations |
| Z2 — Source Evidence | Source observations, admission results, calendar/instrument references | Append-only/versioned |
| Z3 — Canonical Data | Normalized candle revisions and typed references | Versioned; never silently overwrite prior revisions |
| Z4 — Derived Domain Events | Swings, breaks, direction, protected structure, BOS/MSS, lifecycle events | Deterministic and replayable |
| Z5 — Research Outputs | Experiments, backtests, metrics, model comparisons | Immutable per run/configuration |
| Z6 — Platform Observations | MT5 export snapshots and later shadow/paper observations | Immutable per capture/run |
| Z7 — Run Evidence | Manifest, report, logs, checksums and artifact inventory | Append-only per run |

The zones are logical. They do not require seven databases or seven physical directories.

### 8.2 Canonical data flow

```mermaid
flowchart TD
  Source[Approved Source / MT5 Read-only Export]
  Raw[Raw Source Bytes]
  Observation[SourceObservation + Provenance]
  Admission[Source Admission + Calendar + Instrument Context]
  Canonical[Canonical Candle Revisions]
  RP01[RP-01 Swing]
  RP02[RP-02 Break]
  RP03[RP-03 Direction]
  RP04[RP-04 Protection]
  RP05[RP-05 BOS / MSS / Consumption]
  RP06[RP-06 Lifecycle / Replay]
  Validators[Specialist Validators + Cross-record Audit]
  Model[Deterministic Reference Model]
  Research[Historical Research / Statistics]
  Platform[MT5 Adapter / Signal-only EA - Future]
  Evidence[Manifests / Reports / Hashes]

  Source --> Raw --> Observation --> Admission --> Canonical
  Canonical --> RP01 --> RP02 --> RP03 --> RP04 --> RP05 --> RP06
  RP01 --> Validators
  RP02 --> Validators
  RP03 --> Validators
  RP04 --> Validators
  RP05 --> Validators
  RP06 --> Validators
  Validators --> Model --> Research --> Platform
  Raw --> Evidence
  Observation --> Evidence
  Admission --> Evidence
  Canonical --> Evidence
  Validators --> Evidence
  Model --> Evidence
  Research --> Evidence
  Platform --> Evidence
```

The current Strategy Specification is a reconstructed draft. The diagram shows intended processing order and does not authorize implementation of unresolved CISD semantics.

### 8.3 Temporal and point-in-time requirements

Every data/event interface that can affect a decision must preserve the relevant timestamps, including as applicable:
- source event time;
- source observation/receipt time;
- confirmation time;
- availability/known-at time;
- processing/run time;
- correction/revision time.

A consumer may use a record only when it was available under the declared point-in-time rule. Replay must reproduce the knowledge state at the historical evaluation time. No module may use future confirmation or later corrections as if they were known earlier.

Calendar, timezone, DST and session semantics remain governed by their canonical proposals/contracts. No timezone or session assumption may be silently hard-coded to close an unresolved decision.

### 8.4 Identity, lineage and hashing

- Use existing typed identity and reference contracts.
- Record exact source artifact identity, revision, hash recipe and lineage.
- Do not confuse a hash with authenticity, authorization, correctness or confidentiality.
- Avoid cyclic hash dependencies. If an artifact is hashed by a manifest that it itself references, define a non-circular recipe or external sidecar.
- Hash exact bytes unless the canonical contract explicitly specifies canonical serialization.
- Any correction produces a new immutable revision and triggers dependent-event invalidation/replay according to RP lifecycle contracts.

### 8.5 Storage strategy

**Initial persistence strategy:** use SQLite as the embedded local relational store for operational state, configuration metadata, job history and trade/opportunity journal records, alongside versioned filesystem artifacts and immutable run directories. This implements QF-ARCH-003 without introducing a separately operated database server or distributed persistence infrastructure.

- Canonical source, code, schemas and approved specifications remain in Git.
- SQLite stores queryable operational records and references to artifacts; it is not the authority for immutable artifact bytes.
- Run evidence, immutable outputs and private market datasets remain outside the Git working tree by default.
- Large datasets, raw inputs, reports, package payloads and immutable evidence remain versioned filesystem artifacts, identified by exact paths/manifests and content hashes.
- LOC evidence root is fixed by LOC-1 at `%LOCALAPPDATA%\QUANTFORGE-CISD\local-control-center\runs`.
- Dataset roots are configurable local paths; retention, backup and storage-format policies must be specified before production research workloads.
- No separate database server, distributed database, object-storage service or cloud backup is a required initial dependency. Any additional persistence technology requires measured workload evidence and an architecture decision.

---

## 9. Runtime and Deployment Architecture

### 9.1 Initial deployment topology

One authorized operator runs the initial product on a Windows 10/11 x64 workstation.

```text
Windows Workstation
|
+-- QUANTFORGE Source Workspace
|   +-- Git working tree (reviewed source and canonical contracts)
|   +-- Python isolated environments
|   +-- PowerShell 7 tools
|   +-- Existing Local Validation Bridge
|
+-- Local Execution Plane
|   +-- PowerShell 7 Supervisor (LOC-1)
|   +-- Exact Job Registry
|   +-- Fixed Python Interpreter / Registered Tasks
|   +-- Existing CISD Validators (later registered adapters)
|   +-- Research / Reference Model modules (gated future work)
|
+-- Local Private Storage (outside Git)
|   +-- local-control-center/runs/
|   +-- datasets/ (configured; policy to be finalized)
|   +-- exports/ (only when explicit export workflow is approved)
|
+-- MetaTrader 5 Terminal
    +-- Read-only export/inspection path (LOC-3, separately gated)
    +-- No order/trade/account-control interface in initial adapter
```

The diagram describes target deployment. Current LOC-1 executable files, Research Engine packages and MT5 adapter are not implemented merely because they appear here.

### 9.2 Runtime responsibilities

| Runtime | Responsibility | Initial status/boundary |
|---|---|---|
| PowerShell 7 | Operator entry point, preflight, process supervision, timeout/cancellation, evidence assembly | LOC-1 target; synthetic-only |
| Python isolated interpreter | Contracts helper, deterministic tasks, validation/research modules | Existing isolated environment; no global fallback or auto-install for LOC-1 |
| MQL5 / MetaTrader 5 | Future read-only export and later signal/EA integration | No trading capability in initial adapter |
| PySide6 | Selected desktop presentation layer for Workbench; distribution subject to license/compliance review | UI does not own strategy semantics, risk or execution logic |
| GitHub | Canonical source, PR review, decisions and approved sanitized artifacts | Not runtime data store |
| AI assistants | Bounded engineering/research support outside product runtime | No runtime dependency |

### 9.3 Dependency policy

- Pin runtime and dependency versions for reproducible runs.
- Reuse existing isolated schema Python environment and approved `jsonschema>=4.22,<5` dependency where LOC-1 specifies it.
- Missing interpreter/dependency returns BLOCKED; no silent fallback or package installation.
- No AI SDK, cloud inference SDK, Hermes component or cloud service is required by the runtime.
- Network access is disabled by contract for LOC-1. Future data-provider access requires an explicit adapter, source policy, threat review and allowlisted network behavior.

### 9.4 Configuration

Configuration is versioned and explicit:
- product/module version;
- strategy/model version;
- dataset/source identity;
- instrument and timeframe;
- calendar/timezone reference;
- execution/research assumptions;
- run profile and registered job version.

Secrets are not stored in repository configuration or run manifests. Environment-specific sensitive values must be handled through an approved secure mechanism outside the initial LOC-1 workflow.

---

## 10. Local Control Center Architecture

### 10.1 Role in the whole system

The Local Control Center is a reusable local-operations subsystem within Workbench, not a separate operator-facing product shell. The Workbench PySide6 UI is the desktop presentation layer; Python Core coordinates approved workflows and PowerShell 7 provides bounded Windows host support. LOC contracts and registered jobs remain independently testable and do not own the Workbench UI.

### 10.2 LOC delivery stages

| Stage | Architecture responsibility | Gate |
|---|---|---|
| LOC-0 | Requirements, threat model, job registry, manifest/report contract and acceptance design | SPECIFIED; AC-001/AC-002 reviewed |
| LOC-1 | Synthetic-only CLI, PowerShell supervisor, Python contracts helper, deterministic fixtures and fail-closed tests | NOT IMPLEMENTED / NOT EXECUTED |
| LOC-2 | Harden manifest/report validation, hashes, artifact inventory and reproducibility | After LOC-1 acceptance |
| LOC-3 | MT5 read-only data adapter | Separate security and data-conformance gate |
| LOC-4 | Explicit allowlisted, sanitized GitHub evidence export | Separate export authorization and rejection tests |
| LOC-5 | Workbench PySide6 desktop presentation over accepted local operations | After CLI workflow acceptance and PySide6 license/compliance review |
| LOC-6 | Advanced research/tester adapters | Separate requirements and approval |

### 10.3 Job execution contract

Each executable job is identified by immutable `job_id + version` and declares:
- fixed executor enum;
- exact repository-relative script path;
- script SHA-256 and `script_source_commit`;
- closed parameter schema;
- input/output allowlists;
- timeout and output budget;
- network and MT5 capability flags;
- sequential/dependency behavior;
- expected exit codes and required evidence.

The user may select an approved job and typed parameters. The user may not supply arbitrary executable paths, shell text or dynamic script bodies.

### 10.4 Process supervision

The PowerShell supervisor:
1. verifies OS/runtime/repository prerequisites;
2. validates registry and parameters;
3. resolves paths and checks containment/reparse points;
4. acquires a single-run lock;
5. creates a unique run directory outside Git;
6. writes PREPARED/RUNNING manifest states;
7. rechecks script pin immediately before launch;
8. launches fixed interpreter with structured arguments and no shell;
9. captures stdout/stderr, exit code, timestamps, timeout and cancellation;
10. inventories and hashes declared outputs;
11. validates result/manifest/report contracts;
12. derives final status and releases the lock.

LOC-1 is not an OS sandbox. It must run unelevated with reviewed scripts and synthetic fixtures. Its no-network rule is a code/dependency contract, not an OS-level isolation claim.

### 10.5 Evidence output

The manifest is authoritative; `report.md` is a deterministic human-readable projection. A non-self-referential checksum sidecar covers the manifest and report.

Required run identity includes:
- run UUID;
- job ID/version and pinned script identity;
- repository URL, branch, exact commit and working-tree state;
- OS/runtime/tool versions;
- sanitized parameters;
- input/output inventory and SHA-256;
- task order, timestamps, exit codes and status;
- warnings, limitations, failure details and export eligibility.

The evidence root remains outside the Git working tree. No LOC-1 GitHub export occurs.

---

## 11. MT5 Integration Architecture

### 11.1 Adapter-first design

MT5 is an external platform boundary, not the owner of canonical strategy semantics. Data must be normalized into approved contracts before research/core consumption.

Initial read-only flow:

```text
MetaTrader 5 Terminal
        |
        | Explicit user-selected export
        v
Read-only Export Adapter
        |
        v
CSV / JSON Package + Export Manifest
        |
        v
Schema / Time / OHLC / Gap / Duplicate Validation
        |
        v
Canonical Data Admission
        |
        v
Research / Replay (only after upstream gates)
```

### 11.2 Initial read-only adapter capabilities

- selected symbol, timeframe and date-range export;
- bars as the default data unit; tick export only when a specific requirement justifies it;
- instrument metadata where available: digits, point, tick size/value, volume constraints if relevant to a later approved test;
- explicit timestamp and timezone/session assumptions;
- incomplete-current-bar handling;
- duplicate, ordering, gap and OHLC validation;
- sanitized terminal/export provenance.

### 11.3 Forbidden capabilities in initial adapter

The adapter MUST NOT expose:
- login/account management;
- balance/equity or private account identifiers unless separately approved for a later risk workflow;
- trade request or order send;
- order modify/cancel/close;
- position modify/close;
- AutoTrading enable/disable;
- broker credential retrieval.

The read-only adapter should be structurally incapable of invoking trade operations, not merely hide them behind a UI toggle.

### 11.4 Future EA separation

After strategy specification approval, canonical contract completion, deterministic reference-model validation and research gates, a future EA may be decomposed into:
- platform data adapter;
- canonical contract mapper;
- strategy detection/context;
- signal eligibility;
- risk evaluation;
- execution adapter (not initially authorized);
- persistence/recovery;
- diagnostics/UI.

The EA must not combine signal detection, risk approval and order submission in one untestable function. Any execution module remains disabled and requires separate owner-approved authorization and risk/security gates.

---

## 12. Security Architecture and Trust Boundaries

### 12.1 Trust zones

| Zone | Description | Required control |
|---|---|---|
| TZ-0 Owner workstation | Human operator and local Windows environment | Least privilege; no elevation by default; explicit operator actions |
| TZ-1 GitHub source/control plane | Remote code, docs, schemas, PRs and artifacts | Review, exact commit pinning, protected branches and sanitized publication |
| TZ-2 Local orchestrator | PowerShell supervisor and registered tasks | Allowlist, script hash pin, structured args, timeout, output cap and sequential stop-on-failure |
| TZ-3 Local evidence store | Private datasets, manifests, logs and outputs | Outside Git, path confinement, access control, integrity and privacy classification |
| TZ-4 MT5 terminal | Read-only export source in initial scope | No account/trading API exposure to the adapter |
| TZ-5 External providers | Future data/calendar/news providers | Not trusted by default; explicit admission and provenance checks |
| TZ-6 Arena execution boundary | Separate bounded engineering identity/fork, if later verified | No private canonical repo access or upstream write; Alice review; identity gate currently remains a prerequisite |

### 12.2 Threat controls

- treat repository files, external data, task output and agent output as untrusted data;
- pin scripts and source commits; verify immediately before execution;
- reject unknown job IDs, versions, paths, parameters and output artifacts;
- reject traversal, symlink/junction/reparse-point escape and undeclared files;
- capture and sanitize untrusted stdout/stderr before Markdown rendering;
- use timeouts, output caps, cancellation and single-run locking;
- never read or copy credential stores, browser profiles or MT5 account secrets from LOC-1;
- do not store secrets in GitHub, manifests or ordinary reports;
- keep private data and raw conversation exports outside GitHub;
- use explicit export allowlists and redaction checks;
- preserve least privilege and prohibit arbitrary shell execution;
- distinguish integrity from confidentiality and authenticity.

### 12.3 Residual risk

PowerShell and Python running under the user's Windows account are not an OS sandbox. An approved malicious script could still act with that user's permissions. Hash pinning proves the executed bytes match the reviewed pin; it does not prove that the code is safe. A stronger isolation boundary requires a separate Windows sandbox/AppContainer/container threat model and approval.

---

## 13. Failure Model and Status Semantics

### 13.1 Run/job statuses

The architecture uses the LOC contract's statuses where applicable:

| Status | Meaning | Required behavior |
|---|---|---|
| PREPARED | Inputs and prerequisites accepted; process not yet started | Not a success; no export |
| RUNNING | Task executing | Capture evidence; bounded runtime |
| PASSED | All required tasks, schemas, hashes and evidence gates passed | May proceed only to the next authorized workflow gate |
| FAILED | Required execution/assertion/integrity check failed | Stop dependent work; preserve failure evidence |
| BLOCKED | Prerequisite, permission, registry, path or runtime check prevented execution | No unsafe fallback |
| INDETERMINATE | Result/evidence is incomplete, ambiguous or inconsistent | Treat as non-success; no export/progression |
| CANCELLED | Explicit user cancellation | Preserve partial evidence; never mark PASSED |
| TIMED_OUT | Bounded execution exceeded timeout | Terminate process tree; stop downstream tasks |

For research/validation workflows, domain-specific statuses may add detail but may not weaken the fail-closed semantics.

### 13.2 Failure handling rules

1. A missing prerequisite is BLOCKED, not FAILED or PASS.
2. A substantive assertion or integrity failure is FAILED.
3. Incomplete, conflicting or unverifiable evidence is INDETERMINATE.
4. Timeout/cancellation prevents downstream jobs.
5. No automatic retry is allowed unless the job is explicitly declared idempotent and retry policy is bounded and recorded.
6. A retry creates a new attempt identity; it does not overwrite prior evidence.
7. No fallback provider, timezone, strategy rule, path or executable is silently substituted.
8. Any state that could permit unintended capital exposure fails closed.

### 13.3 Recovery

Recovery is explicit and evidence-preserving:
- inspect the failed run manifest and logs;
- identify exact source commit, script pin and inputs;
- correct the cause through a reviewed change;
- create a new run ID;
- compare outputs and preserve both attempts;
- never mutate a prior run to appear successful.

---

## 14. Observability, Provenance and Audit

Every consequential workflow must be traceable to:
- source code commit and branch;
- job/profile and version;
- schema/contract versions;
- source/provider and acquisition method;
- input artifact identity, size and SHA-256;
- instrument/timeframe/calendar context;
- strategy/model/configuration identity;
- runtime and dependency versions;
- timestamps and point-in-time cutoffs;
- task order, exit codes, warnings and status;
- output artifact inventory and hashes;
- acceptance scope, limitations and reviewer disposition.

Logs are diagnostic evidence, not a substitute for structured contracts. The manifest is authoritative; human-readable reports are projections. Evidence publication is a separate workflow from evidence creation.

---

## 15. Quality Attributes and Verification Strategy

### 15.1 Required quality properties

| Property | Architecture mechanism | Verification evidence |
|---|---|---|
| Determinism | Pure core functions, explicit inputs/configuration, fixed versions | Repeat-run equivalence and golden vectors |
| Temporal integrity | Explicit availability/confirmation times and point-in-time queries | No-lookahead and historical replay tests |
| Correctness | Canonical contracts, invariants and independent validators | Positive/negative/boundary/adversarial tests |
| Reproducibility | Immutable inputs, commit/runtime/config hashes and manifests | Re-run and artifact-hash comparison |
| Auditability | Append-only evidence and decision/PR traceability | Manifest/report consistency and provenance audit |
| Security | Allowlist, hash pinning, least privilege, path confinement and export review | Threat-driven negative tests |
| Maintainability | Modular monolith, one canonical owner per concept, no duplicate validators | Dependency checks and architecture review |
| Recoverability | Unique run IDs and preserved failed attempts | Failure injection and recovery tests |
| Usability | Explicit modes, status, limitations and operator-confirmed actions | Operator acceptance tests |
| Performance | Profiled workloads and bounded resource budgets | Reproducible benchmark reports |

### 15.2 Test layers

1. Schema/contract tests — required fields, enums, identity, version and compatibility.
2. Unit tests — pure transformations and calculations.
3. Property/metamorphic tests — invariants across generated inputs.
4. Golden-vector tests — known-answer outputs from independent fixtures.
5. Specialist tests — RP-01..RP-06 positive, negative and adversarial cases.
6. Integration tests — source admission to canonical data to deterministic events.
7. Replay tests — correction, ordering, availability and deterministic reconstruction.
8. Research tests — cost accounting, OOS separation and statistical calculation.
9. Platform conformance — MT5 export/data parity and later EA compile/signal parity.
10. Operational tests — timeout, cancellation, stale feed, recovery, reconciliation and kill-switch behavior.
11. Security tests — command injection, path escape, secret leakage, tampering and unauthorized capability attempts.

A test is not PASSED until its exact command, environment, source commit, output and limitation are recorded.

### 15.3 Independence

The author of a component must not be its only oracle. Where no independent reviewer is available, use independent reference calculations, separate validator logic and adversarial fixtures; record the residual independence limitation. High-impact risk, order lifecycle and financial arithmetic require independent review before any future release gate.

---

## 16. Deployment, Update and Release Model

### 16.1 Development deployment

- Commit ordinary implementation, documentation and tests directly to `assistant/direct-development` under QF-GOV-002; do not create routine task branches or PRs to the integration branch.
- Perform Alice's internal technical/adversarial review before each coherent commit; this is not a separately authenticated GitHub Review.
- Verify exact source HEAD and use an expected-SHA fast-forward update. Force-push and history rewrite are prohibited.
- The repository-quality workflow runs on each push to `assistant/direct-development`; inspect the Check Run for the exact SHA and correct failures before calling that checkpoint VALIDATED.
- Preserve `main` as the owner-controlled release baseline. A PR to `main` is created only after Taha explicitly authorizes a release candidate; require a successful Check for the exact candidate SHA and explicit owner release approval before merge.
- A successful integration Check does not imply production release, profitability or trading authorization.

### 16.2 Local runtime deployment

- Runtime setup is documented and version-pinned.
- LOC-1 does not auto-install packages or change Git state.
- Repository synchronization uses the existing Safe Sync workflow as a separately invoked operation.
- The runtime must report missing prerequisites as BLOCKED.
- Evidence directories are not deleted or overwritten automatically.

### 16.3 Release model

Release eligibility requires independent technical, empirical, security and operational review. Owner authorization is a separate final gate. No architecture component may activate LIVE because a build, test, backtest, compile or Shadow/Paper run succeeded.

---

## 17. Architecture Delivery Sequence

The architecture follows the existing CISD and LOC workstreams. It does not create a parallel progress model.

| Sequence | Workstream | Architectural prerequisite | Exit evidence |
|---|---|---|---|
| A | Governance, source and contracts | Product Master approved; authority and canonical ownership established | Traceable decisions, requirements, schemas and source identity |
| B | RP-01 source evidence and swing | Source admission, identity, hash, calendar and typed-reference contracts | Complete specialist tests and source admission evidence |
| C | RP-02 through RP-06 specialist validation | Stable canonical inputs and explicit invariants | Independent specialist validation and adversarial evidence |
| D | Deterministic reference model | RP-01..RP-06 semantics and lifecycle contracts sufficiently closed | Deterministic replay, correction and no-lookahead evidence |
| E | Quantitative research | Reference model and point-in-time datasets | Cost-aware baseline, ablation, walk-forward, sealed OOS and robustness |
| F | MT5 read-only adapter, then signal-capable integration | Approved data contracts and upstream reference/research gates | Data conformance, actual MetaEditor compile and platform evidence |
| G | Shadow/Paper and risk operations | Approved signal model, risk and operational contracts | Monitoring, reconciliation, incident and stop-control evidence |
| H | Release review | Technical, empirical, security and operational gates | Release eligibility recommendation; owner authorization remains separate |

**Parallel but independent LOC path:**

- LOC-0: SPECIFIED; AC-001 and AC-002 reviewed.
- LOC-1: synthetic CLI prototype plan exists; implementation and tests NOT EXECUTED.
- LOC-2 onward remain gated by LOC-1 acceptance.
- LOC does not validate CISD semantics and cannot bypass CISD product gates.

### 17.1 Current implementation reality

At this architecture baseline:
- Product Master: v0.2.1 APPROVED BASELINE.
- Engineering architecture/roadmap: existing canonical baseline remains active.
- LOC-0: SPECIFIED; documentation exit gates AC-001/AC-002 reviewed.
- LOC-1: SPECIFIED / NOT IMPLEMENTED / NOT EXECUTED.
- RP-01 aggregate: last recorded Windows validation 63/63 on its documented commit; later source/contract changes require their own evidence.
- RP-02 through RP-06 and full deterministic reference model: not represented as complete merely by this architecture.
- Research/statistics: not yet authorized to claim strategy performance.
- MT5 data adapter/EA: not implemented by this document; initial MT5 access remains read-only.
- Shadow/Paper/Live: not authorized by this document; LIVE remains disabled.

These are status snapshots and must be refreshed from the latest canonical Handoff and validation evidence before implementation work.

---

## 18. Explicitly Deferred Technical Decisions

The architecture deliberately does not invent decisions where source evidence or requirements are insufficient.

| ID | Deferred decision | Required input before closure |
|---|---|---|
| SAD-001 | Market-data provider and acquisition protocol | Provider evaluation, source quality, licensing, coverage and admission tests |
| SAD-002 | Calendar/timezone/DST provider and final policy | Canonical calendar closure and local-time contracts; unresolved Stage 2 work |
| SAD-003 | Final dataset storage format and retention | Measured data volume, query patterns, correction lifecycle and retention requirements |
| SAD-004 | Database adoption, if any | Benchmarks proving filesystem artifacts are insufficient; migration/replay design |
| SAD-005 | PySide6 Workbench packaging, installer and update mechanism | Accepted operator workflows, PySide6 license/compliance review, signing/integrity requirements, rollback design and threat model |
| SAD-006 | Broker, symbol contract and execution profile | Owner-selected broker/environment, authoritative specifications and separate risk approval |
| SAD-007 | Network-enabled provider permissions | Exact provider adapter, threat model, egress allowlist and owner approval where required |
| SAD-008 | Performance/resource budgets | Representative workloads and measured Windows environment baselines |

A deferred decision is not an invitation for a developer to choose an undocumented default. Provisional behavior must be isolated, labeled, tested and excluded from claims that require the unresolved property.

---

## 19. Architecture Acceptance Criteria

| ID | Acceptance criterion | Verification |
|---|---|---|
| SA-AC-001 | Architecture derives from Product Master v0.4.0 and Workbench Charter v1.1.0 and preserves QF-PROD-001..005 and QF-WB-001..002 | Cross-document traceability review |
| SA-AC-002 | Local-first Desktop-first deployment is explicit; cloud runtime is not required | Deployment and dependency review |
| SA-AC-003 | Modular Monolith boundaries and dependency direction are explicit | Component/dependency review |
| SA-AC-004 | L0–L8 mapping remains consistent with Engineering Architecture & Roadmap | Layer mapping review |
| SA-AC-005 | Existing validators and canonical schemas are reused; no duplicate domain engine is introduced | Repository inventory and ownership review |
| SA-AC-006 | LOC-0/LOC-1 contracts and restrictions are preserved | LOC cross-reference review |
| SA-AC-007 | Initial MT5 adapter is read-only and structurally excludes trading operations | Interface/security review |
| SA-AC-008 | Data provenance, point-in-time and no-lookahead requirements are explicit | Data-flow and temporal review |
| SA-AC-009 | Evidence is local/private by default and GitHub export is separate/allowlisted | Trust-boundary review |
| SA-AC-010 | Fail-closed status and recovery semantics are explicit | Failure-model review |
| SA-AC-011 | LIVE remains disabled and owner-authorized only | Governance review |
| SA-AC-012 | Current implementation status is separated from target architecture | Status audit |
| SA-AC-013 | Deferred decisions are visible and not silently assumed | Open-decision review |
| SA-AC-014 | Architecture does not approve CISD strategy semantics or alter progress Gates | Strategy/governance review |
| SA-AC-015 | All seven Workbench capability domains have explicit logical boundaries and map to the four Product Master capability groups without requiring seven deployable services | Domain/layer crosswalk and dependency review |

### 19.1 Architecture definition of done

The architecture baseline is ready for technical review when:
1. all required canonical sources have been reconciled;
2. the Product Master decisions are represented without expansion or contradiction;
3. component responsibilities and prohibited dependencies are explicit;
4. data and evidence flows preserve temporal and provenance guarantees;
5. security boundaries and failure semantics are reviewable;
6. existing LOC and CISD validation contracts are reused rather than duplicated;
7. current implementation status and deferred decisions are accurately labeled;
8. the Knowledge Index, File Catalog and Handoff identify this document as the canonical System Architecture owner.

---

## 20. Change Control

- Product scope and QF-PROD decisions remain governed by Product Master and explicit Product Owner approval.
- Technical component boundaries and implementation choices may be refined under delegated technical authority when they do not alter product scope, capital, account, release or live-trading boundaries.
- Any change to MT5 read/write permissions, network egress, secret handling, execution privileges, evidence publication or LIVE boundaries requires the appropriate explicit approval and canonical decision update.
- Strategy semantics remain owned by the Strategy Specification/RP contracts; architecture changes cannot silently approve them.
- Every material change must identify affected decisions, requirements, schemas, modules, tests, evidence and migration/compatibility impact.

---

## 21. References

1. `QUANTFORGE_PRODUCT_MASTER_SPECIFICATION_FA.md` v0.4.0.
2. `QUANTFORGE_WORKBENCH_PRODUCT_CHARTER_FA.md` v1.1.0.
3. `QUANTFORGE_CISD_ENGINEERING_ARCHITECTURE_AND_ROADMAP_FA.md` v1.0.2.
4. `QUANTFORGE_COMPANY_OPERATING_MODEL_AND_LOCAL_EVIDENCE_PIPELINE_FA.md` v1.4.3.
5. `QUANTFORGE_DECISION_REGISTER_FA.md` v1.14.5.
5. `TECHNICAL_DECISION_AUTHORITY_AND_EVIDENCE_GOVERNANCE.md`.
6. `DEVELOPMENT_AND_VALIDATION_GOVERNANCE.md`.
7. `docs/09_LOCAL_CONTROL_CENTER/PRODUCT_REQUIREMENTS.md`.
8. `docs/09_LOCAL_CONTROL_CENTER/LOC-0_SPECIFICATION_AND_ACCEPTANCE.md`.
9. `docs/09_LOCAL_CONTROL_CENTER/LOC-1_IMPLEMENTATION_PLAN.md`.
10. `docs/03_STRATEGY/CISD_STRATEGY_SPECIFICATION.md` — DRAFT / NOT APPROVED.
11. `docs/00_CONTROL_CENTER/QUANTFORGE_FILE_CATALOG_AND_SYSTEM_MAP_FA.md`.
12. `docs/00_CONTROL_CENTER/QUANTFORGE_CISD_CURRENT_SESSION_HANDOFF_FA.md`.

---

## 22. Version History

| Version | Date | Change |
|---|---|---|
| 0.1.0 | 2026-11-25 | Initial System Architecture baseline derived from Product Master v0.2.0; defines local-first modular monolith, L0–L8 mapping, data/evidence flow, LOC and MT5 boundaries, security and failure model. |
| 0.1.1 | 2026-11-25 | Record six delegated technical architecture decisions QF-ARCH-001..006 as the explicit technical baseline. |
| 0.1.2 | 2026-11-25 | Align Product Master references and acceptance traceability to Product Master v0.2.1; no architecture decision changed. |
| 0.1.3 | 2026-11-25 | Align Decision Register reference to v1.6.0; no architecture decision changed. |
| 0.2.0 | 2026-11-28 | Align System Architecture with Workbench Charter v1.0.0, Python Core/PySide6 stack, Arena ZIP exchange, and SQLite operational state plus versioned filesystem artifacts. |
| 0.3.0 | 2026-11-28 | Align repository development and release lifecycle with QF-GOV-002 direct integration; update Arena ZIP promotion, release gates, canonical document references and numbering. |
| 0.3.1 | 2026-11-28 | Synchronize canonical references to Company Operating Model v1.4.2 and Decision Register v1.14.4; clarify LOC requirements as Workbench subsystems and LOC-1 as historical. No component architecture or trading semantics changed. |
| 0.3.2 | 2026-11-29 | Reconcile §8.5 with QF-ARCH-003: SQLite is the embedded operational relational store; versioned filesystem artifacts remain authoritative for immutable/large payloads. Clarify that no separate database server is required. |
| 0.4.0 | 2026-11-29 | Align technical decomposition with the seven Workbench capability domains while retaining the four Product Master groups; replace obsolete WPF presentation direction with PySide6 UI, Python Core and PowerShell 7 host-support boundaries; clarify Warehouse as a first-class domain with detailed contracts deferred. |
| 0.5.0 | 2026-12-09 | Add QF-INT-001 optional OpenCode external-integration boundary: built-in Internet research, read-only MT5 observer and read-only Workbench IPC observer; preserve Local-first Modular Monolith, no AI runtime dependency, no HTTP/TCP service, SQLite GUI-thread ownership and all existing trading gates. |


## 23. QUANTFORGE Workbench architecture — updated 2026-11-29

### 23.1 Product shell and bounded domains

QUANTFORGE Workbench is the primary Windows desktop application. It is the operator-facing shell and workflow coordinator over seven independently testable capability modules:
1. Engineering & Repository Management.
2. Product Intake & Warehouse.
3. Quantitative Research.
4. Strategy Development & Validation.
5. MT5 Operations.
6. Evidence, Audit & Journal.
7. Arena Workspace & Artifact Exchange.

These are logical domains inside one Modular Monolith, not seven separately deployed services. The four Product Master groups remain the higher-level product architecture; the Workbench modules map onto those groups.

The Workbench is not itself the strategy algorithm, deterministic backtest engine, or broker. Domain logic remains in independently testable components. The UI does not own strategy semantics, persistence invariants, risk decisions or broker execution logic.

**Product Intake & Warehouse is a first-class domain boundary.** It owns intake state, original/version identity, quarantine and qualification workflow, provenance/classification records and references to immutable artifacts. Original bytes are never modified in place; inspection and engineering working copies are separate. Detailed lifecycle transitions, schemas, retention, license/security checks and promotion contracts remain an explicit architecture deliverable and must be specified before Warehouse implementation. No intake artifact is auto-executed or automatically promoted.

### 23.2 Selected implementation stack

- Python Core: application services, domain orchestration, research, backtest and validation interfaces.
- PySide6: desktop presentation layer; distribution is gated on a license/compliance review.
- MQL5: MetaTrader-side adapter and Expert Advisor components under separate strategy and trading authorization gates.
- PowerShell 7: bounded Windows host support, setup, process supervision, safe synchronization and administrative automation (not the desktop UI or primary domain engine);
- SQLite: operational relational state, job history, configuration metadata and trade/opportunity journal.
- Versioned filesystem artifacts: large market datasets, immutable evidence, experiment outputs, logs and package payloads.

### 23.3 Persistence boundary — QF-ARCH-003

SQLite is not the storage authority for immutable large artifacts. SQLite stores relational operational state and journal records; filesystem artifacts are versioned, content-hashed and referenced by manifests. A database record must not replace the exact artifact identity, hash or source provenance.

### 23.4 Research and backtest boundaries

Research supports multi-symbol and multi-timeframe analysis, instrument identity, data provenance, deterministic simulation, explicit transaction-cost modelling, walk-forward, out-of-sample and robustness analysis. Multi-symbol research does not authorize portfolio allocation. Backtest results are evidence about declared historical assumptions, not guarantees of future performance.

### 23.5 MT5 operating modes

MT5 begins READ_ONLY. Signal-only and Shadow are non-order-submitting modes. Paper simulation is distinct from a broker Demo account. Demo requires a separate profile, explicit operator authorization, risk limits and acceptance evidence. LIVE remains DISABLED / LOCKED / NOT AUTHORIZED and requires a separate owner-approved product, risk, security and release decision.

### 23.6 Arena exchange integration

Workbench integrates the Arena Offline Workspace & Artifact Exchange Protocol. Arena returns a structured ZIP; Workbench quarantines, validates and extracts the package outside the tracked repository. Alice reviews the package, tests and complete proposed diff; accepted allowlisted files are integrated directly on assistant/direct-development under QF-GOV-002. Arena has no GitHub write credentials, approval, merge or promotion authority. No routine feature branch or PR to assistant/direct-development is created. A PR to main requires Taha's explicit release-candidate authorization. The protocol is the canonical owner of ZIP structure and intake security.

### 23.7 Implementation status

This architecture update is a technical baseline only. Workbench executable application, PySide6 UI, SQLite operational layer, Arena ZIP importer, update/rollback mechanism, integrated research/backtest UI, MT5 adapter, Demo workflow and LIVE workflow are NOT IMPLEMENTED unless separately evidenced. No runtime tests are claimed by this documentation change.


---

## 24. OpenCode external developer integration — QF-INT-001

**Status:** DECIDED TECHNICAL DESIGN / IMPLEMENTATION GATED / NOT A WORKBENCH RUNTIME DEPENDENCY  
**Canonical execution checklist:** \`docs/00_CONTROL_CENTER/QUANTFORGE_OPENCODE_EXTERNAL_INTEGRATION_CHECKLIST_FA.md\`  
**Decision authority:** Taha for product/security/account/release boundaries; Alice for delegated technical design and review.

### 24.1 Boundary and purpose

OpenCode is an optional local developer/operator interface. Its external connections are not Workbench product capabilities, do not create an AI dependency in the Workbench runtime, and do not change the Local-first Modular Monolith. The Workbench must remain fully operable with OpenCode closed, disconnected or uninstalled.

Three channels are designed:

1. public Internet research via OpenCode built-in \`websearch\` and \`webfetch\`;
2. a separate local \`qf-mt5-readonly\` MCP adapter for strictly bounded market-data observation;
3. a separate local \`qf-workbench\` MCP adapter for read-only observation of Workbench application-service projections.

MCP is an optional adapter/process boundary, not a new domain module or distributed Workbench architecture. Local MCP servers should use OpenCode's stdio process transport; no inbound HTTP/TCP service or message broker is introduced.

### 24.2 Internet research

Use built-in OpenCode web tools before considering any third-party MCP. Research is limited to public sources. Browser automation, authenticated user sessions, cookies, private accounts and uploads remain denied in the initial pilot. Search results and web content are untrusted; citations, source dates, version and uncertainty must be retained. No private source, credential, account detail or unrelated workstation data may be transmitted to a hosted model/provider.

### 24.3 MT5 observer adapter

The \`qf-mt5-readonly\` adapter is outside the deterministic core and exposes only an explicit market-data allowlist: sanitized terminal status, approved symbol listing/details, bounded latest ticks and bounded OHLC/timeframe/range data. It must not expose login/account management, account identifiers, balances/equity, positions, order/history data, AutoTrading or any order/trade API.

MetaTrader5 Python \`initialize()\` may launch a Terminal if required. A direct adapter must therefore prove safe attachment to one exact pre-existing Terminal without launch, account switching or login parameters. If that cannot be proven, use the existing explicit user-selected MT5 export flow. No connection success may be treated as authority to trade.

Direct MCP observations are transient and non-canonical. Data for reproducible research must pass through the approved export manifest, schema, timestamp/OHLC/coverage validation and data-admission pipeline before it can become a qualified dataset.

### 24.4 Workbench observer adapter

The \`qf-workbench\` MCP adapter is a separate local stdio process. It may communicate with a running Workbench application only through a fixed, versioned local IPC contract:

\`\`\`text
OpenCode
  -> qf-workbench MCP (local stdio process)
  -> versioned JSON request/response over QLocalSocket
  -> Workbench QLocalServer / Command Gateway
  -> allowlisted Application Service / Port on owning GUI thread
  -> SQLite connection owned by Workbench
\`\`\`

On Windows, Qt \`QLocalSocket\` uses a named pipe. Workbench should set \`QLocalServer.UserAccessOption\` before \`listen()\`, use a fixed endpoint name and enforce strict command/schema validation. This is a local access restriction, not a complete application authentication system.

### 24.5 Shared security and data flow

- Model inference may be hosted. Prompts and tool results are treated as externally transmitted data.
- No GitHub write credentials, PATs, SSH keys, broker/account credentials, browser data or local secrets are supplied to OpenCode/MCP.
- Project-scoped policy must deny unreviewed MCP, plugins and Skills; default shell is Ask; destructive Git and all OpenCode Git-write operations are denied.
- Only exact, reviewed \`qf-*\` MCP servers/Skills may be enabled after their own gates pass.
- Server tool schemas are fixed, typed, bounded and versioned. No generic shell, arbitrary SQL, arbitrary Python, dynamic method dispatch or file-system tools.
- External output is untrusted. Responses and logs are bounded and sanitized. Errors fail closed; no memory-only or alternate data-source fallback.
- The same-user IPC option, stdio transport or a restricted tool list alone is not proof of end-to-end authorization; implementation and negative tests are mandatory.

### 24.6 Implementation gates

1. Complete project-scoped OpenCode policy design and negative tests before enabling any MCP.
2. Enable built-in public Internet research only after provider/data-flow/cost behavior is verified.
3. Implement \`qf-mt5-readonly\` only after a separate bounded mission and the no-launch attachment or explicit-export-only gate.
4. Implement \`qf-workbench\` only after WB1-M04 has been separately accepted/closed and a new mission explicitly allows the required IPC/Application Service changes. M04's scope and 26-path allowlist do not change.
5. Preserve evidence for process identity, versions/hashes, request schemas, test cases, denials, output sanitization, thread ownership and failure behavior.
6. Alice reviews all diffs and evidence. OpenCode cannot self-approve, commit, push, create PRs, merge or release. Taha retains owner-reserved authority.
7. Arena remains the approved bounded ZIP producer until a separate explicit Owner decision changes the Company Operating Model and Decision Register.

**Current implementation status:** no project OpenCode config, custom Agents/Skills, MCP servers, MT5 bridge or Workbench IPC bridge is claimed as implemented by this design update. WB1-M04, Demo and LIVE boundaries are unchanged.
