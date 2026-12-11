# Structural Decision Consolidation Register

- Register ID: QF-CISD-STRUCTURAL-DECISION-CONSOLIDATION-001
- Version: 0.3.0
- Status: ACTIVE WORKING DECISION REGISTER / TECHNICAL RESOLUTION DELEGATED
- Branch: assistant/direct-development
- Date: 2026-11-21
- Parent audit: `QF-CISD-CROSS-CONTRACT-AUDIT-001 v0.1.0`
- Authority: Technical and strategy-semantic resolution is delegated to ChatGPT under `docs/00_CONTROL_CENTER/TECHNICAL_DECISION_AUTHORITY_AND_EVIDENCE_GOVERNANCE.md`. This register records proposals until each is explicitly marked DECIDED; implementation and validation gates remain separate.

## 1. Purpose

This register consolidates the open Swing Confirmation decisions (D1-D4), HTF Structural Bias decisions (D1-D9), Structural Transition decisions (ST-D1-ST-D12), and cross-contract audit findings (F-01-F-14) into one dependency-aware resolution architecture. The project owner has since delegated technical and strategy-semantic decision authority to ChatGPT; individual owner approvals are no longer a prerequisite for routine technical resolution. Each item must still be researched, explicitly decided, specified and validated in sequence.

The register has four purposes:
1. Prevent semantically overlapping proposals from being approved independently with incompatible meanings.
2. Separate decisions that are genuinely shared from decisions that belong to a specific contract or consumer.
3. Define a recommended resolution sequence and acceptance criteria before schema/reference-model work.
4. Preserve strategy-owner authority: every recommendation remains PROPOSED until explicitly approved, rejected or deferred.

This is a governance and specification artifact. It does not silently amend any source contract.

## 2. Governing Design Principles

1. **Evidence before interpretation:** Swing and StructuralBreak records are immutable evidence; state and role records are derived interpretations.
2. **One authority per semantic question:** A single approved policy owns each selection, transition, lifecycle and freshness predicate.
3. **Distinct identities:** Swing, StructuralBreakEvent, StructuralTransition, BOS role, MSS role, HTFBiasSnapshot and lifecycle events are distinct record types.
4. **No hidden selection:** Evaluators receive explicit source IDs and policy versions; they do not select pivots heuristically.
5. **Point-in-time correctness:** A consumer may use only dependencies available by its evaluation cutoff.
6. **No fabricated chronology:** OHLC does not establish intrabar High/Low order.
7. **Append-only history:** Corrections and lifecycle changes append records; they do not mutate historical evidence or decisions.
8. **No double counting:** Multiple semantic roles may reference one source observation, but evidence independence is counted by source identity.
9. **Fail closed on unresolved policy:** Missing lineage, ambiguous ordering or unsupported policy version blocks downstream qualification.
10. **Approval is explicit:** Authoring, committing, self-review or continued development is not strategy-owner approval.

## 3. Domain and Authority Architecture

### 3.1 Canonical domains

| Domain | Canonical record | Authority | Must not be conflated with |
|---|---|---|---|
| Source market data | CandleSnapshot / source revision | Data admission and provenance policy | Derived market event |
| Pivot evidence | SwingPivot | Approved Swing Confirmation contract | Structural direction |
| Raw level break | StructuralBreakEvent | Approved break predicate plus explicit source-selection policy | BOS, MSS or HTF Bias |
| Structural interpretation | StructuralTransitionSnapshot / TransitionEvent | Per-symbol, per-timeframe Structural Transition state machine | Raw break or HTF consumer projection |
| Semantic break role | BOSRole / MSSRole | Role predicate against exact prior state and source break | Independent price observation |
| HTF consumer projection | HTFBiasSnapshot | Approved projection/consumer policy for a specified timeframe and cutoff | Structural Transition record identity |
| Record lifecycle | Consumption / Supersession / Invalidation event | Append-only lifecycle policy | Directional market state |
| Consumer freshness | FreshnessDecision / Eligibility result | Versioned consumer policy | Mutation of historical snapshot |

### 3.2 Canonical authority boundary — RP-03 DECIDED

- Structural Transition is the sole canonical per-symbol/timeframe interpreter of directional structure.
- HTF Bias is a typed projection of the exact immutable StructuralTransitionSnapshot plus explicitly versioned consumer eligibility/freshness metadata.
- HTF Bias MUST NOT independently evaluate raw breaks or publish a competing direction for the same source snapshot/policy version.
- H1 and H4 remain independent state streams; H1 is the mandatory Model C1/C2 directional gate and H4 is secondary context only.

The former alternatives of independent HTF direction engines are rejected by RP-03.

### 3.3 Canonical processing chain

```mermaid
flowchart TD
  A[Versioned Candle Data] --> B[Confirmed Swing Evidence]
  B --> C[Explicit Level Selection Policy]
  C --> D[StructuralBreakEvent]
  D --> E[Structural Transition Evaluator]
  E --> F[Structural State Snapshot]
  D --> G[BOS / MSS Role Assignment]
  F --> H[HTF Bias Projection]
  G --> I[Model Qualification]
  H --> I
  A --> J[Append-only Correction Lineage]
  B --> J
  D --> J
  E --> J
  F --> J
  G --> J
  H --> J
  J --> K[As-known / Corrected Replay]
```

## 4. Consolidated Decision Register

Decision IDs below are consolidation-level IDs. They map to existing source decisions and audit findings; they do not replace the source IDs until a formal contract revision is approved.

| Consolidated ID | Decision topic | Source proposals / findings | Recommended resolution | Priority |
|---|---|---|---|---|
| CSD-01 | Typed state domains | HTF D1-D9; ST-D1..D12; F-01, F-05 | Distinct typed StructuralTransitionSnapshot, HTFBiasSnapshot and lifecycle records; shared literals do not imply shared domain | P0 |
| CSD-02 | Level-selection policy separation | HTF D1; ST-D1; Structural Break §6; F-02 | Separate raw break-reference selector from protected-level selector and continuation-level selector; explicit IDs and policy versions | P0 |
| CSD-03 | Directional authority and reversal predicate | HTF D3/D4; ST-D4/ST-D6/ST-D7; F-03 | Prefer Structural Transition as per-timeframe directional authority; HTF Bias projects it; only active protected-level break reverses a controlling state | P0 |
| CSD-04 | Initialization and protection completeness | HTF D9; ST-D1/ST-D2/ST-D4/ST-D8; F-04 | Separate direction candidate from fully protected controlling state; preserve evidence while protection is pending; exact consumer eligibility must be explicit | P0 |
| CSD-05 | Lifecycle vs evaluation state | Lifecycle §5; HTF state enum; ST state enum; F-05 | Use typed fields: lifecycle_status, structural_state, bias_state; invalidation must carry cause and target IDs | P1 |
| CSD-06 | Purpose-scoped consumption and re-arm | HTF D2; ST-D5; Break §9; Lifecycle §6; F-06 | Append-only consumption keyed by source identity + purpose + policy version; re-arm requires distinct eligible source level | P1 |
| CSD-07 | Schema record boundaries | Schema root oneOf; F-07 | Add typed structural definitions/root records only after CSD-01..06 shapes stabilize | P1 |
| CSD-08 | Structural semantic invariants | Invariants document; F-08 | Add cross-event lineage, predicate, availability, role, consumption, conflict and correction invariants after record approval | P1 |
| CSD-09 | UNKNOWN / NEUTRAL observability | HTF D9; ST-D8; Swing D1-D4; F-09 | Define one versioned observability policy with confirmed swing counts/types, integrity and cutoff; 2 highs + 2 lows remains calibration candidate | P1 |
| CSD-10 | Freshness vs historical state | HTF D5; ST-D9; F-10 | Keep historical snapshots immutable; model freshness as consumer eligibility until a calibrated STALE policy is approved | P2 |
| CSD-11 | Canonical temporal contract | Swing availability; Break §14; Lifecycle §3/9; F-11 | Standardize as_of_time, event_time, confirmation_time, availability_time, recorded_time and dataset revision semantics | P1 |
| CSD-12 | Role identity and evidence deduplication | HTF D8; ST-D11; Break §10; F-13 | One raw source break; separate BOS/MSS role IDs; evidence aggregation deduplicates by source observation ID | P1 |
| CSD-13 | Correction dependency closure | Swing D4; HTF D6; ST-D10; Lifecycle §8/9; F-14 | Append-only transitive invalidation over explicit dependency edges; quarantine when lineage is incomplete; separate corrected replay | P1 |

Priority meaning:
- P0: Must be resolved before structural semantics are finalized.
- P1: Must be resolved before schema/invariant implementation is accepted.
- P2: May remain disabled/deferred if the consumer contract explicitly handles absence.

## 5. Detailed Resolution Architecture

### CSD-01 — Typed State Domains

**Recommendation**
- `StructuralTransitionSnapshot` owns `structural_state`.
- `HTFBiasSnapshot` owns `bias_state`.
- Lifecycle records own `lifecycle_status`.
- A record type discriminator is mandatory; a generic `status` field must not carry all three meanings.
- The same enum literals may be reused as vocabulary only where the schema type and record identity remain distinct.

**Options**
A. One shared generic state record — rejected: creates semantic ambiguity.
B. Separate typed records with shared primitive enums — recommended.
C. Separate enums with fully duplicated values — acceptable but adds avoidable maintenance unless future semantics diverge.

**Acceptance criteria**
- Each record has a distinct schema definition and identity namespace.
- A schema-valid HTFBiasSnapshot cannot be deserialized as a StructuralTransitionSnapshot.
- Lifecycle invalidation cannot be interpreted as a market-direction state.

### CSD-02 — Separate Level Selection Policies

**Recommendation**
Three explicitly named policy roles:
1. `break_reference_selection_policy`: selects the source level tested by a raw StructuralBreakEvent.
2. `protected_level_selection_policy`: selects the active level whose violation can reverse the controlling transition.
3. `continuation_level_selection_policy`: selects the eligible same-direction level used for BOS/continuation classification.

A single implementation may share code, but each policy has its own identity, version, input constraints and output source ID. Policy aliasing requires explicit approval.

**Options**
A. One universal latest-swing selector — rejected as default because it collapses different semantic questions.
B. Three independent selectors — recommended, with common eligibility primitives.
C. One selector with a mode parameter — possible implementation detail only if externally visible policy identity and tests remain distinct.

**Acceptance criteria**
- Every break/role record stores the exact selected source ID and policy ID/version.
- Evaluator does not select or substitute a source level.
- Tests prove cases where the raw break reference differs from the active protected level.

### CSD-03 — Directional Authority and Reversal

**DECIDED BY RP-03 — QF-CISD-RP03-DIRECTIONAL-AUTHORITY-001 v1.0.0**
Structural Transition is the sole canonical directional state for each symbol/timeframe. HTF Bias projects the exact immutable StructuralTransitionSnapshot and adds only explicitly versioned consumer eligibility/freshness metadata. A reversal requires a closed-bar strict break of the active protected level; a break of a non-protected opposite Swing is counter-directional evidence only. Exact protected-level selection and acceptance gates remain RP-04.

**Options resolved**
A. HTF Bias independently flips on any latest eligible opposite Swing break — REJECTED.
B. Structural Transition owns direction; HTF Bias projects it — SELECTED.
C. Two independent directional state machines — REJECTED for baseline.

**Acceptance criteria**
- Same-timeframe structural direction and HTF directional projection cannot disagree absent a named projection override/invalidity reason.
- Non-protected counter-directional break does not reverse the controlling state.
- H1/H4 disagreement is cross-timeframe context, not same-timeframe CONFLICTED.

### CSD-04 — Initialization and Protection Completeness

**Problem**
ST-D2 requires an opposite-side protected candidate before direction initialization, while the anchor/leg used by ST-D1 may depend on an already established controlling transition. This can create a circular prerequisite.

**Recommended option for review: two-phase initialization**
1. Evaluate a candidate initialization break against an explicitly selected eligible raw break reference.
2. If all break prerequisites pass but no eligible opposite-side protection candidate exists, retain an immutable `InitializationCandidate` with `protection_status=PENDING`; do not publish it as a fully protected controlling state.
3. When a valid opposite-side swing becomes available, a later evaluation may produce a new state snapshot referencing the candidate and the newly available protection; never backdate protection.
4. If the required candidate never becomes available or lineage fails, the candidate remains non-consumable/blocked according to an approved expiry policy.
5. Downstream Model C HTF qualification must reject a state whose protection completeness does not meet the approved gate.

**Important distinction**
This is not approval to introduce a new public directional state. The owner must choose whether the external representation is:
- `INITIALIZATION_PENDING` as a separate evaluation status;
- a typed candidate record plus no directional state;
- or a directional snapshot with `protection_status=PENDING` and strict consumer ineligibility.

The first two options are safer against consumers treating an incompletely protected direction as final. The exact choice remains OPEN.

**Acceptance criteria**
- No protected level is selected using evidence unavailable at the original break cutoff.
- Candidate and accepted transition have distinct identities.
- Pending protection cannot pass the Model C gate.
- Delayed swing availability changes only later snapshots.

### CSD-05 — Lifecycle and Evaluation Vocabulary

**DECIDED BY RP-03**
Structural direction is a separate typed domain from record lifecycle, freshness and consumer eligibility. Directional values are UNKNOWN, NEUTRAL, BULLISH, BEARISH and CONFLICTED. STALE, INVALIDATED and SUPERSEDED are lifecycle/freshness outcomes, not directional values. Exact field names, schema migration and invalidation cause/target structure remain RP-06/RP-07.

**Acceptance criteria**
- No generic status field is used to mix lifecycle and direction.
- Invalidation of a source record does not automatically mean the market is directionally INVALIDATED.
- Opposite break alone is not an invalidation cause.

### CSD-06 — Purpose-Scoped Consumption

**Recommendation**
Represent consumption as an append-only record with:
- source_record_id;
- consumer_purpose (e.g. STRUCTURAL_BREAK_REFERENCE, PROTECTED_LEVEL_REVERSAL, CONTINUATION_BOS);
- consuming_event_id;
- policy_id/version;
- event_time and availability_time;
- replay/dataset identity.

A source may be eligible for more than one purpose only where the approved cardinality policy permits it. Re-arm requires a distinct eligible source record; price returning through a level does not silently reactivate it.

**Acceptance criteria**
- Repeated closes beyond the same consumed source do not create independent duplicate events.
- Replaying identical inputs is idempotent.
- One purpose's consumption does not accidentally block unrelated permitted consumers.

### CSD-07 / CSD-08 — Schema and Invariants

Do not expand the JSON Schema until CSD-01 through CSD-06 record boundaries are stable. After approval, schema work should model at least:
- SwingPivot;
- StructuralBreakEvent;
- StructuralTransitionSnapshot and transition/candidate event;
- BOSRole and MSSRole (or a typed role-link record);
- HTFBiasSnapshot as a distinct projection;
- ConsumptionEvent;
- SupersessionEvent and InvalidationEvent.

Semantic invariants should cover:
- source symbol/timeframe compatibility;
- confirmed/available swing eligibility;
- strict tick-normalized closed-bar break predicate;
- protected-level source and predecessor snapshot;
- transition predecessor/successor lineage;
- BOS/MSS role-to-source-break linkage;
- one-source evidence deduplication;
- purpose-scoped consumption and re-arm;
- acyclic dependency graph;
- availability-time and as-of cutoff ordering;
- correction dependency closure;
- deterministic replay identity.

Schema shape validation alone is not semantic acceptance.

### CSD-09 — UNKNOWN / NEUTRAL Observability

**Recommendation**
Define a versioned `structure_observability_policy` per timeframe. It must specify:
- required source window integrity;
- minimum confirmed SwingHigh/SwingLow types and counts;
- availability cutoff;
- symbol/timeframe continuity;
- unresolved conflict/invalidation handling.

The proposed 2 confirmed highs + 2 confirmed lows remains a candidate calibration point, not a universal truth and not an approved implementation constant.

**Acceptance criteria**
- Incomplete or corrupt data produces UNKNOWN, not NEUTRAL.
- NEUTRAL requires valid observable structure and no controlling direction.
- All required swings are available by the evaluation cutoff.
- H1 and H4 may use separately calibrated policies with explicit versions.

### CSD-10 — Freshness

**Recommendation**
Keep a historical snapshot valid for its own as-of time. Represent whether a consumer may use it through a separate freshness/eligibility decision. Do not emit STALE using an arbitrary timeout. If later research approves bar-count thresholds, version them independently for H1 and H4.

**Acceptance criteria**
- Snapshot content is immutable.
- Consumer rejection does not rewrite the source snapshot.
- No STALE transition without a policy ID/version and calibrated threshold.

### CSD-11 — Canonical Temporal Contract

Proposed field meanings:
- `event_time`: market time of the underlying event (e.g. close time of the break candle).
- `confirmation_time`: time at which the event's confirmation condition is satisfied, where distinct from event time.
- `as_of_time`: market-data/evaluation cutoff used to construct a snapshot.
- `availability_time`: earliest actual time the complete derived record was consumable; cannot precede any dependency's availability or computation completion.
- `recorded_time`: durable persistence time, if separately measured.
- `source_revision_id` / `dataset_version_id`: exact source-data lineage for replay.

**Acceptance criteria**
- Every dependency is available no later than the consuming evaluation cutoff.
- Late evidence cannot qualify an earlier decision.
- Corrected replay has a distinct dataset/replay identity.
- Identical canonical inputs, policy versions and cutoff produce deterministic results.

### CSD-12 — BOS/MSS Roles and Deduplication

**Recommendation**
One raw StructuralBreakEvent remains the source price observation. BOS/MSS role records are separate semantic classifications linked to the exact source break and controlling state snapshot. A single break may satisfy multiple roles only if each predicate passes and the approved policy permits it. Evidence aggregation counts the source break once. C2's MSS requirement is a categorical role gate, not an additional independent vote.

**Acceptance criteria**
- Generic break cannot satisfy MSS without the protected-level predicate.
- Every role references source break and prior state.
- Shared source is counted once in confluence/evidence-independence metrics.
- C1 does not require MSS; C2 requires an approved MSS role.

### CSD-13 — Correction Dependency Closure

**Recommendation**
A verified source correction creates a new source revision and append-only correction record. Determine the transitive dependency closure using explicit lineage edges, then append invalidation/supersession records only for affected descendants. Preserve as-known replay. Corrected replay uses a distinct dataset version. If lineage is incomplete, quarantine affected projections and fail closed for new consumers.

**Acceptance criteria**
- No source or historical decision is mutated.
- Every invalidated descendant has a traceable dependency path to the corrected source.
- Unrelated branches remain valid.
- Missing lineage cannot silently pass.
- As-known and corrected replay are independently reproducible.

## 6. Source Decision Mapping

### 6.1 Swing Confirmation D1-D4

| Source decision | Consolidated mapping | Treatment |
|---|---|---|
| Swing D1 — strict equal-extreme tie handling | CSD-02, CSD-09, CSD-11 | Preserve strict tie-rejection proposal; approval required before pivot implementation |
| Swing D2 — dual-pivot outside candle | CSD-01, CSD-11, CSD-12 | Keep independent High/Low pivot identities; shared source candle does not imply intrabar order |
| Swing D3 — data-gap recovery | CSD-09, CSD-11 | Reject discontinuous source windows; re-evaluate only after valid real bars are available |
| Swing D4 — historical candle corrections | CSD-13 | Preserve revisions and append-only descendant invalidation |

### 6.2 HTF Structural Bias D1-D9

| Source decision | Consolidated mapping | Treatment |
|---|---|---|
| HTF D1 — raw break-reference Swing selection | CSD-02 | RESOLVED BY RP-02: newest eligible confirmed Swing by pivot-candle market time; confirmation/availability cutoff gates; protected selector remains separate |
| HTF D2 — break consumes swing | CSD-06 | RP-02 DECIDED selector-facing one-time consumption for `STRUCTURAL_BREAK_REFERENCE`; no fallback to older Swing; lifecycle representation/re-arm deferred to RP-05/RP-06 |
| HTF D3 — direction persistence/transition | CSD-03, CSD-04 | RESOLVED BY RP-03: Structural Transition sole directional authority; reversal requires active Protected Level break; acceptance gates RP-04 |
| HTF D4 — same-timeframe conflict | CSD-03, CSD-11 | RESOLVED BY RP-03: canonical bar order; opposing same-candle OHLC evidence -> CONFLICTED; tick ordering deferred |
| HTF D5 — freshness | CSD-10 | Defer numeric thresholds; consumer freshness separate |
| HTF D6 — correction/invalidation | CSD-13 | Align with dependency-closure rule |
| HTF D7 — H1/H4 aggregation | CSD-01, CSD-03 | RESOLVED BY RP-03: independent streams; H1 mandatory Model C gate, H4 secondary context, no fallback/veto |
| HTF D8 — MSS identity/deduplication | CSD-12 | Distinct role, shared source counted once |
| HTF D9 — initialization | CSD-04, CSD-09 | UNKNOWN until sufficient valid evidence; reconcile with protection completeness |

### 6.3 Structural Transition ST-D1-ST-D12

| Source decision | Consolidated mapping | Treatment |
|---|---|---|
| ST-D1 — protected-level selection | CSD-02, CSD-04 | Keep explicit policy and source ID; anchor semantics require approval |
| ST-D2 — initialization | CSD-04, CSD-09 | Replace circular dependency with an explicitly selected pending-protection design only if approved |
| ST-D3 — continuation/BOS | CSD-02, CSD-06, CSD-12 | Separate continuation selector and BOS role; update protection only from available confirmed swing |
| ST-D4 — reversal/MSS | CSD-03, CSD-04, CSD-12 | Protected-level break is reversal candidate; new protection completeness remains explicit |
| ST-D5 — consumption/re-arm | CSD-06 | Purpose-scoped append-only consumption |
| ST-D6 — counter-directional break | CSD-03 | RESOLVED BY RP-03: non-protected opposite break is evidence-only; no reversal |
| ST-D7 — conflict/order | CSD-03, CSD-11 | PARTIALLY RESOLVED BY RP-03: same-candle OHLC conflict; tick order deferred |
| ST-D8 — UNKNOWN/NEUTRAL | CSD-09 | Observability policy; 2+2 remains candidate |
| ST-D9 — STALE/freshness | CSD-10 | No arbitrary stale threshold |
| ST-D10 — correction/invalidation | CSD-13 | Dependency-closure invalidation |
| ST-D11 — MSS identity | CSD-12 | Distinct role and source deduplication |
| ST-D12 — HTF integration | CSD-01, CSD-03 | RESOLVED BY RP-03: independent H1/H4; H1 primary Model C gate; H4 secondary context |

## 7. Cross-Contract Resolution Packages

| Package | Decisions | Prerequisites | Exit condition |
|---|---|---|---|
| RP-01 — Source Evidence Foundation | Swing D1-D4; CSD-09/CSD-11/CSD-13 | Swing contract and data provenance | Pivot identity, confirmation, gaps, corrections and availability approved |
| RP-02 — Break Reference Semantics | CSD-02 and applicable HTF D1/Break §6 | RP-01 | Raw break selector, eligibility and idempotency approved |
| RP-03 — Directional State Authority | CSD-01/CSD-03; HTF D3/D4/D7; ST-D6/ST-D7/ST-D12 | RP-02 | Transition/Bias authority and timeframe projection approved |
| RP-04 — Protected Structure and Initialization | CSD-04; ST-D1/ST-D2/ST-D4; HTF D9 | RP-01/RP-02 | No circular initialization; protection completeness and consumer gates approved |
| RP-05 — Continuation, Roles and Consumption | CSD-06/CSD-12; HTF D2/D8; ST-D3/ST-D5/ST-D11 | RP-03/RP-04 | BOS/MSS role and re-arm semantics approved |
| RP-06 — Lifecycle, Correction and Replay | CSD-05/CSD-10/CSD-13; HTF D5/D6; ST-D9/ST-D10 | RP-01 through RP-05 | Typed lifecycle, freshness and correction semantics approved |
| RP-07 — Schema and Invariant Design | CSD-01 through CSD-13 | RP-01 through RP-06 | Stable record catalog and invariant catalogue approved |
| RP-08 — Reference Model and Test Design | All approved packages | RP-07 | Deterministic test matrix and reference-model contract accepted |

## 8. Decision Priority and Approval Workflow

Recommended order:
1. RP-01: Swing source evidence and temporal integrity.
2. RP-02: raw break reference selection.
3. RP-03: directional authority and HTF projection.
4. RP-04: initialization and protection completeness.
5. RP-05: BOS/MSS roles, consumption and re-arm.
6. RP-06: lifecycle, freshness and correction replay.
7. RP-07: schema and invariants.
8. RP-08: reference model and tests.

For every consolidated decision, the approval record must include:
- `decision_id`;
- exact selected wording/option;
- `APPROVE`, `REJECT` or `DEFER`;
- rationale and rejected alternatives;
- approver role and timestamp;
- effective contract/policy version;
- affected docs/schema/invariants/reference-model/tests;
- migration and replay impact.

No decision is approved by default. The author must not convert these recommendations into production semantics merely by committing subsequent code.

## 9. Explicit Open Questions Requiring Strategy-Owner Resolution

1. Should Structural Transition be the sole directional authority, with HTF Bias as a typed projection?
2. Raw break-reference selection is RESOLVED by RP-02: newest eligible confirmed Swing of the required side by pivot-candle market time, subject to confirmation/availability cutoffs. Protected-level selection remains a separate active-structure policy for RP-04; continuation-level selection remains separate for RP-05.
3. Which external representation should be used while initialization protection is pending: a separate candidate record, an INITIALIZATION_PENDING evaluation status, or a directional snapshot with protection metadata?
4. Can a reversal transition become controlling before a new opposite-side protected level is available, or must it remain a candidate?
5. Is the 2-SwingHigh + 2-SwingLow neutral observability threshold acceptable for research calibration only, and what evidence is required before approval?
6. Should freshness remain consumer-only in v1, with STALE excluded from generated states?
7. Which exact purposes may consume the same Swing/level independently?
8. Which event roles may share one source break, and which Model C metrics must deduplicate it?
9. What trusted source/revision policy authorizes historical corrections?
10. What is the exact fail-closed behavior when a dependency edge is missing?

These questions are intentionally listed as owner decisions. This register does not answer them on the owner's behalf.

## 10. Schema and Reference-Model Readiness Gate

Schema design may begin only when:
- RP-01 through RP-06 have approved semantic boundaries;
- typed record catalog and required fields are stable;
- selection policies are explicit and versioned;
- state/lifecycle/role domains are separated;
- temporal fields and availability semantics are canonical;
- correction and consumption lineage are defined.

Reference-model implementation may begin only when:
- schema draft and semantic invariants are reviewed together;
- transition table is deterministic;
- unresolved cases have explicit blocked/reason outcomes;
- each boundary has positive, negative and exact-boundary fixtures;
- replay and correction cases are included.

Local test execution and schema validation must be separately reported. Authored tests are not execution evidence.

## 11. Implementation Readiness Assessment

| Area | Status |
|---|---|
| Source proposals consolidated | CREATED / REVIEWED |
| Cross-contract mapping | CREATED |
| Directional authority decision | PROPOSED / NOT_APPROVED |
| Raw/protected/continuation selector separation | PARTIALLY DECIDED: raw break selector RP-02 DECIDED; protected RP-04 and continuation RP-05 DEFERRED |
| Initialization/protection-pending design | PROPOSED / NOT_APPROVED |
| Lifecycle and consumption semantics | PARTIALLY DECIDED: raw break-reference purpose/no-fallback RP-02 DECIDED; full lifecycle RP-05/RP-06 DEFERRED |
| BOS/MSS role and deduplication | PROPOSED / NOT_APPROVED |
| Temporal/correction closure | PROPOSED / NOT_APPROVED |
| Schema record catalog | CANDIDATE ONLY |
| JSON Schema changes | NOT_STARTED |
| Invariant changes | NOT_STARTED |
| Reference-model implementation | NOT_STARTED |
| Structural tests | NOT_CREATED |
| Local Windows execution | NOT_EXECUTED |
| Independent review | NOT_COMPLETED |
| Delegated technical decision status | RP-01, RP-02 and RP-03 DECIDED; RP-04 through RP-06 PENDING |

Overall: **RP-01, RP-02 AND RP-03 TECHNICAL DECISIONS RECORDED; RP-04 THROUGH RP-06 REMAIN; SCHEMA/IMPLEMENTATION GATES DEFERRED.**

## 12. Status and Governance

This register is a decision-management artifact. RP-01 through RP-03 decisions are explicitly recorded in their versioned decision records and integrated into the relevant contracts. The register does not supersede those source contracts, authorize schema/reference-model/MQL5 implementation, alter unrelated Model A/B/C requirements, or authorize merge to protected branches, release or live trading.

Status:
- Register: CREATED.
- Source mapping: REVIEWED by author.
- Independent review: NOT_COMPLETED.
- Per-decision technical owner approval: NOT_REQUIRED under delegated authority.
- Technical decisions recorded: RP-01 D1-D5, RP-02 D1-D6 and RP-03 D1-D7.
- Remaining CSD/HTF/Structural Transition decisions: PENDING IN RP-04 THROUGH RP-06.
- Schema/reference-model implementation: DEFERRED TO RP-07/RP-08.


## 11. Delegated authority update — 2026-11-21

The technical decision authority for CSD-01 through CSD-13 is governed by:
`docs/00_CONTROL_CENTER/TECHNICAL_DECISION_AUTHORITY_AND_EVIDENCE_GOVERNANCE.md`.

Accordingly:
- ChatGPT is responsible for researching and selecting the best-supported technical/strategy-semantic resolution.
- The former requirement to obtain a separate strategy-owner APPROVE/REJECT/DEFER response for each CSD item is superseded.
- Each item remains PROPOSED until ChatGPT records an explicit DECIDED resolution with evidence, rationale, rejected alternatives, affected contracts and validation requirements.
- A DECIDED item is not automatically IMPLEMENTED, VALIDATED, EMPIRICALLY_SUPPORTED or RELEASE_ELIGIBLE.
- The project owner retains product, capital, live-trading and protected-release authorization.

Current status of this update:
- Delegation recorded: YES.
- CSD-01..CSD-13 individually resolved by this update: NO.
- Schema/reference-model implementation authorized by this update: NO.
- Local tests executed by this update: NO.


## 13. RP-02 resolution update — 2026-11-21

Decision record: `docs/04_SCHEMAS/RP02_BREAK_REFERENCE_DECISIONS.md` (QF-CISD-RP02-BREAK-REFERENCE-001 v1.0.0).

- RP02-D1 through RP02-D6: DECIDED.
- CSD-02: PARTIALLY RESOLVED. Raw `break_reference_selection_policy` is DECIDED. `protected_level_selection_policy` remains DEFERRED TO RP-04. `continuation_level_selection_policy` remains DEFERRED TO RP-05.
- HTF D1: RESOLVED for raw break-reference selection.
- HTF D2: selector-facing purpose-scoped consumption/no-fallback semantics DECIDED; full lifecycle/cardinality/re-arm representation remains DEFERRED TO RP-05/RP-06.
- No JSON Schema, invariant, reference-model, test, MQL5 or live-trading implementation is claimed by this update.
- The former individual owner approval requirement for specialist technical decisions is superseded by the delegated authority policy. Product, capital, live and protected-branch permissions remain owner-controlled.


## 14. RP-03 resolution update — 2026-11-21

Decision record: `docs/04_SCHEMAS/RP03_DIRECTIONAL_AUTHORITY_DECISIONS.md` (QF-CISD-RP03-DIRECTIONAL-AUTHORITY-001 v1.0.0).

- RP03-D1 through RP03-D7: DECIDED.
- CSD-03: RESOLVED. Structural Transition is the sole per-timeframe directional authority; HTF Bias is its projection.
- CSD-01/CSD-05: direction, lifecycle, freshness and consumer eligibility are separate domains; schema field/enum migration remains RP-07.
- HTF D3/D4/D7: RESOLVED within RP-03 scope.
- ST-D6/ST-D12: RESOLVED; ST-D7 PARTIALLY RESOLVED.
- Protected-level selection and initialization: RP-04.
- Continuation/BOS/MSS and full consumption lifecycle: RP-05.
- Freshness/correction lifecycle: RP-06.
- JSON Schema/invariants: RP-07; Reference Model/tests: RP-08.


## 15. RP-04 resolution update — 2026-11-21

Decision record: docs/04_SCHEMAS/RP04_PROTECTED_STRUCTURE_INITIALIZATION_DECISIONS.md (QF-CISD-RP04-PROTECTED-STRUCTURE-001 v1.0.0).

- RP04-D1 through RP04-D8: DECIDED.
- Protected selector: strict bounded anchor interval; newest eligible pivot-time candidate; exact source lineage; no fallback.
- Protection completeness: a directional snapshot requires its active opposite-side protection anchor.
- Initialization: non-circular; raw break from RP-02 plus independently selected RP-04 anchor.
- Missing protection: pending evaluation and UNKNOWN; no fabricated direction or stale-direction retention after active protection breaks.
- Observability: minimum 2 distinct confirmed highs + 2 distinct confirmed lows in a valid source segment; deterministic floor, not empirically calibrated.
- CSD-04: RESOLVED within RP-04.
- CSD-09: RESOLVED for baseline observability semantics; threshold empirical calibration remains open.
- ST-D1/ST-D2/ST-D4: RESOLVED within RP-04; ST-D8 resolved for UNKNOWN/NEUTRAL baseline.
- HTF D9: RESOLVED for initialization/protection completeness.
- Continuation/BOS/MSS and protection replacement on continuation: DEFERRED TO RP-05.
- Freshness/correction lifecycle: DEFERRED TO RP-06.
- JSON Schema/invariants: DEFERRED TO RP-07; reference model/tests: RP-08.
- No local tests, compilation, independent review, empirical validation or live authorization are claimed.


## 16. RP-04 historical open-question reconciliation — 2026-11-21

The earlier Section 9 list is retained as a historical snapshot of unresolved questions at the time it was authored. The following current resolutions supersede the corresponding historical wording:

- Question 1 (Structural Transition sole directional authority / HTF projection): RESOLVED by RP-03.
- Question 2 (raw Break Reference versus protected/continuation selectors): raw selector RESOLVED by RP-02; Protected Level selector RESOLVED by RP-04; continuation selector remains RP-05.
- Question 3 (initialization representation): RESOLVED by RP-04. Protection-pending is an evaluation/transition status, not a new directional enum. If required protection is absent, the current evaluation is UNKNOWN and a pending evaluation record is retained.
- Question 4 (reversal before opposite protection is available): RESOLVED by RP-04. A broken active protection cannot leave the old direction current; without a complete opposite anchor the current evaluation is UNKNOWN/pending, not the new direction.
- Question 5 (minimum neutral observability): RESOLVED for the deterministic baseline by RP-04-D6: two distinct eligible confirmed SwingHighs and two distinct eligible confirmed SwingLows in a valid continuous source segment. This floor is not empirically calibrated and may be revised only through evidence-backed policy versioning.
- Questions 6-10 remain governed by RP-05/RP-06/RP-07 as applicable; no decision is implied beyond the explicit package records.

The decision records RP-01 through RP-04 and the latest contract versions are the current authority. Historical proposal/open-question text is preserved for audit and must not be read as the current unresolved status where superseded by a later decision record.


## 17. RP-05 resolution update — 2026-11-21

Decision record: docs/04_SCHEMAS/RP05_CONTINUATION_BOS_MSS_CONSUMPTION_DECISIONS.md (QF-CISD-RP05-CONTINUATION-ROLES-CONSUMPTION-001 v1.0.0).

- RP05-D1 through RP05-D8: DECIDED.
- CSD-06: RESOLVED for semantic purpose-scoped consumption, idempotency, epoch cardinality and no time/retest-based re-arm; event/schema serialization remains RP-07 and correction lifecycle remains RP-06.
- CSD-12: RESOLVED for BOS/MSS role identity, source-break lineage and shared-source deduplication.
- ST-D3: RESOLVED for continuation selector, BOS predicate and same-direction snapshot update.
- ST-D5: RESOLVED for CONTINUATION_BOS and PROTECTED_LEVEL_REVERSAL consumption purposes and new-identity re-arm.
- ST-D11: RESOLVED for distinct MSS role identity and source evidence deduplication.
- HTF D2: full semantic consumption/re-arm policy RESOLVED within RP-05; serialization and correction propagation remain RP-07/RP-06.
- HTF D8: RESOLVED. Model C2 requires accepted direction-matched H1 MSS linked to exact accepted H1 transition; shared source break counts once.
- Continuation BOS does not automatically replace protection; only a confirmed/available strengthening opposite-side Swing in the RP-04 bounded interval may update it. Otherwise prior protection remains.
- MSS is exact active Protected Level break; non-protected opposite breaks are not MSS. Displacement is independent.
- C1 MSS optional; C2 accepted H1 MSS mandatory.
- RP-06 freshness/expiry/correction lifecycle remains deferred.
- RP-07 JSON Schema/invariants remain deferred.
- RP-08 reference model/tests remain unimplemented.
- No local tests, compilation, independent review, empirical validation or live authorization are claimed.

Historical CSD/ST/HTF proposal text is retained for audit. This RP-05 resolution supersedes earlier statements that continuation, consumption/re-arm or MSS role linkage remained unresolved.


## 11. RP-06 — Lifecycle, Freshness, Correction & Replay resolution

Decision record: `docs/04_SCHEMAS/RP06_LIFECYCLE_FRESHNESS_CORRECTION_REPLAY_DECISIONS.md` (QF-CISD-RP06-LIFECYCLE-FRESHNESS-REPLAY-001 v1.0.0).

- RP06-D1: DECIDED — lifecycle, freshness and consumer eligibility are independent typed dimensions; consumption remains purpose/epoch-scoped.
- RP06-D2: DECIDED — freshness is versioned and scoped by source/instrument/timeframe/evidence/consumer; no universal TTL; missing/unapproved thresholds produce UNKNOWN and fail closed.
- RP06-D3: DECIDED — corrections propagate through exact acyclic dependency edges to actual affected descendants only; preserve original events and unaffected branches.
- RP06-D4: DECIDED — SUPERSEDED is scoped replacement; INVALIDATED requires verified cause and dependency lineage.
- RP06-D5: DECIDED — AS_KNOWN_AT_TIME and CORRECTED_DATASET are separate replay modes with immutable manifests and separate lineage.
- RP06-D6: DECIDED — late data cannot rewrite/qualify earlier decisions; actual availability cutoff controls eligibility.
- RP06-D7: DECIDED — universal source/lineage/freshness gates; A/B no new HTF gate; C1 exact eligible H1; C2 exact eligible H1 plus accepted H1 MSS; H4 secondary.
- RP06-D8: DECIDED — source outage/partial history suspends dependent qualification; recovery requires reconciliation, append-only repair and actual availability.
- RP06-D9: DECIDED — acyclic dependencies, deterministic identities, idempotent correction/replay and fail-closed ambiguity.

Deferred: numeric freshness thresholds; provider-specific correction trust arbitration; retention/archival/compaction; final schema fields/enums; persistence technology; empirical threshold validation. RP-07 owns schema/invariants; RP-08 owns reference model and deterministic tests. No local execution, independent review, empirical validation or live authorization is claimed.
