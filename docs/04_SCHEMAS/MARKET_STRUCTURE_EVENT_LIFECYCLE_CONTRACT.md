# Market Structure Event Lifecycle Contract

- Contract ID: QF-CISD-MSTRUCT-LIFECYCLE-001
- Version: 0.2.0
- Status: DECIDED BASELINE / RP-01 THROUGH RP-06 INTEGRATED / IMPLEMENTATION PENDING
- Branch: assistant/direct-development
- Scope: lifecycle, dependency lineage, temporal eligibility, consumption, supersession and invalidation of market-structure evidence
- Related:
  - `docs/04_SCHEMAS/SWING_CONFIRMATION_CONTRACT.md`
  - `docs/04_SCHEMAS/SWING_CONFIRMATION_DECISION_PROPOSALS.md`
  - `docs/04_SCHEMAS/HTF_STRUCTURAL_BIAS_CONTRACT.md`
  - `docs/04_SCHEMAS/HTF_STRUCTURAL_BIAS_DECISION_PROPOSALS.md`
  - `docs/04_SCHEMAS/CISD_EVENT_INVARIANTS.md`
  - `docs/04_SCHEMAS/CISD_EVENT_CONTRACTS.schema.json`

## 1. Purpose

Define a deterministic, point-in-time lifecycle for structural evidence and its consumers. The contract connects confirmed swing pivots, liquidity levels, structural-break events, MSS roles and HTF bias snapshots without collapsing distinct concepts into one mutable state.

The lifecycle must preserve:
- immutable source and event history;
- event-time versus knowledge/availability-time separation;
- explicit dependency lineage;
- one-time consumption semantics where an approved rule requires it;
- deterministic invalidation and supersession propagation;
- replay of both as-known-at-the-time and corrected-data histories;
- prevention of duplicate or falsely independent evidence.

This document is a design proposal. It does not approve the unresolved Swing or HTF decisions, define an unapproved protected-swing model, or authorize implementation.

## 2. Non-Goals and Authority Boundaries

This contract does not:
- redefine the seven-candle Swing geometry or approve Swing D1-D4;
- decide which swing is relevant when multiple eligible swings exist;
- finalize structural-break selection, protected swing semantics, or break consumption policy;
- define a new CISD, Sweep, Displacement or FVG predicate;
- infer intrabar ordering from OHLC;
- make MSS an independent second confirmation when it shares a source break;
- define trade entry, risk, order execution or position-management behavior;
- permit HTF evidence to retroactively qualify an earlier LTF decision.

The parent Swing and HTF contracts remain authoritative for their own proposed domains and remain PROPOSED / NOT_APPROVED. If this lifecycle contract conflicts with a future approved parent contract, the conflict must be resolved through an explicit versioned change; consumers must not silently choose one interpretation.

## 3. Core Lifecycle Principles

### 3.1 Immutable event, append-only lifecycle

An emitted event is an immutable fact about what the system observed or derived under a particular contract, source revision and availability context.

A lifecycle change does not mutate the original event payload. It appends a separate event that references the affected event:
- consumption;
- supersession;
- invalidation;
- correction;
- re-evaluation;
- conflict resolution, if later approved.

A material change in source data, policy, contract version, evaluation cutoff or derived result creates a new identity/versioned record.

### 3.2 Event time and availability time

Every event must distinguish:
- `event_time`: when the represented market occurrence happened;
- `confirmation_time`: when the required market-time confirmation completed, where applicable;
- `availability_time`: when all required source data and computation inputs were actually available to the system;
- `recorded_time`: when the event was durably recorded, if persistence timing is separately measured.

No consumer may use an event before its availability time. A market event may have occurred earlier than the system could know it. A late-arriving source or repaired data must never be backdated into an earlier decision.

### 3.3 Evidence is not state

A Swing, LiquidityLevel, StructuralBreakEvent and MSS event are evidence records with distinct identities and predicates. An HTF Bias Snapshot is a derived, point-in-time state projection over eligible evidence.

A mutable `current_bias` value, chart annotation or dashboard display is never the source of truth. The source of truth is the immutable evidence and the versioned evaluation snapshot.

### 3.4 No inferred chronology

OHLC bars do not establish the order in which a candle's High and Low occurred. A dual-pivot candle or a candle that appears to cross both structural sides cannot be chronologically resolved from OHLC alone. Tick-based ordering is usable only when authoritative ordered tick evidence and an approved policy explicitly permit it.

## 4. Canonical Evidence Objects and Relationships

The following object roles are proposed. They may be implemented as separate event types or as typed records in a shared event envelope, subject to a later schema decision.

| Object | Meaning | Required upstream lineage |
|---|---|---|
| Swing Pivot | Confirmed local high or low | Symbol, timeframe, pivot candle, seven-candle source window, Swing contract version |
| Liquidity Level | Tradable/observable reference level derived from a defined source | Source type and source identity; for swing-derived levels, exact Swing ID |
| Structural Break Event | Closed-bar break of a selected structural level | Exact source Swing/level, break candle, predicate/policy version |
| Swing/Level Consumption Event | Records that a source was consumed for a specific permitted purpose | Exact source identity and consuming event ID |
| MSS Event | A distinct market-structure-shift role/evidence record | Exact selected Swing and break candle; optional shared break-event link |
| HTF Bias Snapshot | Timeframe-specific state at a declared cutoff | Exact eligible Swing and break evidence IDs, policy and contract versions |
| Invalidation Event | Records verified invalidation of prior evidence | Target event ID, cause/correction ID, provenance |
| Supersession Event | Records replacement by a newer version/result | Superseded ID, successor ID when known, reason and effective availability |
| Conflict Event/State | Records unresolved incompatible evidence | All conflicting evidence IDs and deterministic evaluation cutoff |

A derived object must retain the transitive source lineage needed to explain and reproduce its result. A bare price, direction string or mutable pointer is insufficient lineage.

## 5. Proposed Lifecycle States

States describe the lifecycle of an individual record. They must not be conflated with the result of a market-structure evaluation.

### 5.1 Evidence lifecycle

Proposed generic lifecycle labels:
- `CANDIDATE`: prerequisites are incomplete; not consumable.
- `CONFIRMED`: the object's own approved predicate and temporal/data-integrity gates are satisfied.
- `REJECTED`: its predicate or required input-integrity checks failed; retain reason codes.
- `CONSUMED`: a separately recorded, approved consumer has used the object for a defined one-time purpose.
- `SUPERSEDED`: a successor record replaces this record under an explicit version/revision relationship.
- `INVALIDATED`: verified source correction or approved invalidation rule makes the record ineligible.
- `EXPIRED`: an approved time/window policy ended eligibility without asserting that the historical fact was false.

Not every object type supports every state. The object-specific contract must define the allowed transitions. In particular, a later swing does not automatically supersede an earlier swing, and a later opposite-direction break does not automatically mean the earlier break was invalidated.

### 5.2 Evaluation state

HTF bias states remain those in the HTF contract: `BULLISH`, `BEARISH`, `NEUTRAL`, `UNKNOWN`, `STALE`, `CONFLICTED`, `INVALIDATED`.

These are evaluation outputs, not generic lifecycle labels. `UNKNOWN` is not `NEUTRAL`; `CONFLICTED` is not a tie-breaking opportunity; `INVALIDATED` requires a verified cause under an approved policy.

## 6. Proposed End-to-End Lifecycle

### Stage 1 — Source candle admission

1. Admit only source candles that pass symbol/timeframe identity, OHLC envelope, tick alignment, close-state, ordering and calendar-integrity checks.
2. Retain source identity, source revision, provenance, event timestamps and actual availability.
3. Reject or quarantine malformed, duplicated, discontinuous or untrusted source data with machine-readable reason codes.
4. Do not synthesize missing candles.

### Stage 2 — Swing confirmation

1. Evaluate the candidate only under the versioned Swing Confirmation Contract.
2. A candidate is not eligible downstream until all required right-side bars are closed and available.
3. Preserve pivot time, confirmation time and availability time as separate fields.
4. Preserve the exact source window or content-addressed source reference.
5. Apply D1-D4 only after strategy-owner approval; the current proposals are not authorization to implement.

### Stage 3 — Liquidity-level materialization

1. Create a LiquidityLevel record only from a source type permitted by the applicable liquidity contract.
2. A swing-derived level must reference the exact confirmed Swing ID, not merely copy its price.
3. Preserve symbol, timeframe, side/type, price, source identity, source version and availability.
4. Do not merge distinct source levels solely because their prices are equal or near-equal; clustering requires its own approved identity and tolerance policy.
5. Keep level identity immutable. Later clustering, correction or replacement is a separate derived record/event.

### Stage 4 — Structural-break evaluation

1. Evaluate a break only on a closed candle and only against a source level/swing that was eligible and available at the evaluation cutoff.
2. Retain the exact source swing/level ID, break candle ID, direction, timeframe, strict comparison result, policy version and availability.
3. Equality is not a break and wick-only crossing is not a break under the current HTF proposal.
4. Selection among multiple eligible swings and the break/consumption transition remain blocked by HTF decisions; no undocumented selection heuristic is permitted.
5. A structural-break event is not a CISD event. Shared market data does not merge their identities.

### Stage 5 — Consumption

1. Consumption is an explicit event, not an in-place mutation of the source Swing or LiquidityLevel.
2. Every consumption event must identify the consumer, purpose, source ID, consuming event ID, timeframe, direction and availability.
3. Consumption is scoped: consuming a liquidity level for a Sweep is not automatically the same as consuming a swing for a structural break.
4. A source may not generate a second independent event for the same one-time purpose unless an approved re-arm/reuse policy explicitly permits it.
5. Separate consumption domains must not accidentally block one another. For example, a Sweep-consumed liquidity level and a break-consumed structural swing require explicit policy on whether they share one consumption namespace or independent purpose-scoped namespaces.
6. The exact structural-break consumption behavior is unresolved until HTF D2 is approved. This document does not settle it.

### Stage 6 — MSS role assignment

1. MSS remains a distinct event/qualification concept with its own event identity and explicit predicate.
2. An MSS record must reference its exact source swing and break candle, plus its availability and policy version.
3. If the same underlying structural break is allowed to serve both a bias-update role and MSS role, both records must explicitly link to the shared source break.
4. Shared source evidence is one underlying observation, not two independent confirmations. It must be counted once in confluence scores, evidence counts and statistical independence analysis.
5. Whether the same break may satisfy both roles remains subject to HTF D8 approval. No automatic equivalence is authorized here.

### Stage 7 — HTF Bias snapshot

1. Evaluate each timeframe independently; H1 and H4 must not be merged into a synthetic swing/break sequence.
2. Declare an explicit `as_of_time`, evaluation policy/version and timeframe.
3. Consume only source evidence whose availability is no later than the evaluation cutoff.
4. Retain all referenced source Swing IDs, structural-break IDs, break candle IDs, conflict references and reason codes.
5. Snapshot availability must be no earlier than the latest availability of any dependency.
6. A late HTF event may affect only snapshots and decisions made at or after its actual availability.
7. H1/H4 aggregation remains blocked until its separate policy is approved. H4 must not silently replace missing H1.

### Stage 8 — Downstream qualification

1. Model qualification references immutable evidence IDs and exact HTF snapshot ID.
2. A qualification's evaluation time cannot precede the availability of any evidence it uses.
3. A later correction or newly available event does not rewrite an earlier qualification.
4. Re-evaluation under corrected data or a new policy creates a new qualification identity and dataset/configuration lineage.
5. Model C1/C2 requirements remain defined by the strategy contracts; this lifecycle document does not alter them.

## 7. Event Identity and Deduplication

Every event identity must be deterministic for identical canonical inputs and contract/policy versions. Identity material should include, as applicable:
- event type and direction;
- symbol and timeframe;
- exact source event IDs and source revision/hash;
- event/break candle ID;
- consumer purpose for consumption records;
- contract and policy versions;
- dataset/replay version where source revision affects the result.

Deduplication rules:
1. Reprocessing the same source set under the same versions must not create a second logically identical event.
2. A retry or persistence replay must be idempotent.
3. Two records with different semantic roles (for example, StructuralBreak and MSS) may have distinct IDs but must carry explicit shared-source links when they derive from one observation.
4. Two different pivot types on one outside candle, if permitted by approved Swing policy, are distinct records; neither implies intrabar order.
5. Price equality alone is not event identity.
6. A new source revision, policy version or corrected dataset is not a duplicate of the original knowledge-time event; it is a separately versioned evaluation with explicit lineage.

## 8. Supersession and Invalidation Propagation

### 8.1 Supersession

Supersession means a newer record replaces an earlier record for a defined projection or dataset version. It does not assert that the earlier record was invalid given what was known then.

A supersession event must identify:
- target/superseded event ID;
- successor event ID, when available;
- reason code;
- source/policy/dataset version;
- effective availability time;
- provenance and causal parent event ID.

A newer Swing does not by itself supersede an older Swing. A later bias snapshot may supersede the latest-view projection while the older snapshot remains valid for historical replay.

### 8.2 Invalidation

Invalidation requires a verified cause, such as:
- a trusted source correction that changes a required source candle;
- an approved integrity rule proving a dependency invalid;
- another explicit invalidation trigger defined by a versioned parent contract.

A later opposite-direction break is a state transition candidate, not evidence that the earlier break was false. It must not be represented as source invalidation by default.

### 8.3 Dependency propagation

When a source event is invalidated:
1. Resolve its direct dependents using explicit lineage edges.
2. Mark affected derived records for invalidation/re-evaluation by appending lifecycle events; do not mutate their original payloads.
3. Continue transitively through structural breaks, MSS role records, HTF snapshots and ModelQualification records.
4. Distinguish records that are invalid under the corrected dataset from records that were valid as-known-at-the-time.
5. Recompute only under a distinct corrected source/dataset version and preserve the correction's actual availability.
6. If dependency lineage is incomplete, quarantine the affected projection and fail closed for new consumers; do not assume unaffected.
7. Do not retroactively cancel, alter or rewrite a previously recorded trade decision in the historical audit. Any operational response to an active position requires a separate approved risk/management policy.

## 9. Replay and Point-in-Time Semantics

At minimum, replay must distinguish:
- `AS_KNOWN_AT_TIME`: reproduce only source revisions and events available by each historical decision cutoff;
- `LATEST_CORRECTED_DATASET`: evaluate a separately identified corrected dataset using its own source revision manifest.

The replay manifest must retain:
- source provider and source revision identifiers;
- dataset manifest/hash;
- contract and policy versions;
- calendar/timezone version where relevant;
- deterministic ordering rule;
- evaluation cutoff and availability-time behavior.

A corrected replay must not overwrite the as-known replay. Identical manifests and versions must produce deterministic event identities and ordering. Wall-clock time must not influence historical event eligibility.

## 10. Ordering and Conflict Handling

1. Within a symbol/timeframe stream, process eligible source events by deterministic market/event ordering while preserving actual availability.
2. When event time is equal or source order is ambiguous, use only an explicitly approved tie policy; otherwise produce an unresolved/conflicted result.
3. Arrival order must not be mistaken for market-event order.
4. A later-arriving event with an earlier event time cannot rewrite decisions already made before its availability.
5. Same-candle two-sided breaks cannot be ordered from OHLC.
6. H1 and H4 disagreement is cross-timeframe disagreement, not an intra-timeframe conflict.
7. Exact same-timeframe conflict resolution remains subject to HTF D4 and is not finalized here.

## 11. Required Data and Audit Fields

Each event envelope should carry, where applicable:
- `event_id`, `event_type`, `schema_version`;
- `symbol`, `timeframe`, `direction`;
- `event_time`, `confirmation_time`, `availability_time`, `recorded_time`;
- `source_event_ids`, `source_candle_ids`, `source_revision_ids`, `source_hashes`;
- `parent_event_ids` and explicit dependency/role links;
- `contract_version`, `policy_version`, `dataset_version`;
- `lifecycle_state`, `reason_codes`;
- `supersedes_event_id`, `invalidates_event_id`, or `consumes_event_id` only when applicable;
- correction provenance and causal event identity.

These are design requirements, not a finalized JSON Schema. The existing schema must not be changed until object boundaries, required fields and decision dependencies are approved.

## 12. Failure and Fail-Closed Behavior

Reject or quarantine a lifecycle operation when:
- a referenced event ID does not resolve;
- symbol/timeframe/source relationships are incompatible;
- a dependency was unavailable at the consumer's evaluation cutoff;
- a required source candle is unclosed, missing, duplicated or invalid;
- source provenance or correction provenance is untrusted;
- a duplicate consumption violates an approved one-time policy;
- a cycle is detected in the dependency graph;
- an event ordering cannot be established under the approved deterministic policy;
- a correction requires downstream propagation but lineage is incomplete.

A failure must return stable machine-readable reason codes and preserve the rejected evaluation for audit. It must not silently drop evidence, invent ordering, or downgrade UNKNOWN/CONFLICTED to a directional state.

## 13. Required Deterministic Test Families

After the parent decisions and this contract are approved, implement tests for:

### Identity and lineage
- Stable identity for identical inputs and versions.
- Different identity for different semantic event types.
- Explicit shared-source link for StructuralBreak/MSS role reuse.
- Parent/dependency graph acyclicity.
- Missing or incompatible reference rejection.

### Temporal integrity
- No consumer can use evidence before availability.
- Swing pivot time cannot substitute for confirmation/availability.
- Snapshot availability is no earlier than every dependency.
- Late-arriving evidence cannot retroactively qualify an earlier LTF decision.
- Equal event times and ambiguous ordering follow the approved rule.

### Consumption
- Consumption is append-only and preserves the source record.
- Duplicate same-purpose consumption is rejected unless approved re-arm exists.
- Sweep consumption and structural-break consumption remain purpose-scoped.
- One consumed source cannot create a second independent event under the same policy.
- A newer Swing does not automatically consume or supersede an older Swing.

### Structural break and MSS
- Closed-bar strict break only; equality and wick-only cases rejected.
- Unconfirmed/unavailable Swing cannot be broken for a decision.
- One underlying break linked to MSS is not double-counted.
- OHLC dual-extreme cases do not infer intrabar order.
- Same-candle two-sided break follows approved conflict policy.

### Supersession and correction
- Supersession appends a new record and preserves old event.
- Opposite break does not automatically invalidate prior break.
- Corrected source invalidates only actual dependents.
- Transitive invalidation reaches downstream snapshots/qualifications.
- Unaffected dependents remain valid.
- Missing lineage causes quarantine/fail-closed behavior.
- As-known replay remains reproducible after correction.
- Corrected replay uses a distinct dataset version and availability time.

### Determinism and recovery
- Repeated replay of the same manifest yields identical ordered events.
- Retry/persistence replay is idempotent.
- Interrupted lifecycle processing resumes without duplicate consumption or event emission.
- No wall-clock-dependent historical results.

## 14. Blocking Decisions and Dependencies

This contract deliberately does not close the following decisions:

- Swing D1-D4: tie handling, dual-pivot output, data-gap recovery, historical candle correction.
- HTF D1: relevant swing selection.
- HTF D2: break consumption and structural lifecycle.
- HTF D3: directional transition and controlling evidence.
- HTF D4: same-timeframe conflict ordering/resolution.
- HTF D5: freshness threshold.
- HTF D6: invalidation scope and downstream propagation details.
- HTF D7: H1/H4 aggregation.
- HTF D8: shared StructuralBreak/MSS identity and double-counting policy.
- HTF D9: structural initialization.
- Liquidity-level consumption namespace and re-arm semantics.
- Event-envelope schema shape and dependency-edge representation.
- Authoritative source correction trust policy and retention policy.

No implementation may infer an answer from this proposal. The corresponding parent decision must be approved and versioned first.

## 15. Acceptance Gates and Status

This document is `CREATED / PROPOSED / NOT_APPROVED`. Repository creation and self-review do not constitute strategy-owner approval, implementation, schema validation or test execution.

Before implementation:
1. Resolve prerequisite Swing D1-D4 decisions.
2. Resolve HTF D1-D9 decisions that affect event identity, ordering, consumption and state projection.
3. Review liquidity consumption scope and re-arm semantics.
4. Approve this lifecycle contract and its version.
5. Update the event schema and invariants from the approved contract.
6. Implement a pure deterministic lifecycle/reference model.
7. Add positive, negative, boundary, correction, replay and failure-injection tests.
8. Execute tests and schema validation locally on Windows and retain inspectable reports.
9. Establish MQL5 parity only after reference behavior is validated.

Current status:
- Specification: CREATED.
- Repository consistency review: PENDING.
- Strategy-owner approval: NOT_APPROVED.
- Schema changes: NOT_STARTED.
- Reference-model implementation: NOT_IMPLEMENTED.
- Tests for this contract: NOT_CREATED.
- Local test execution: NOT_EXECUTED.
- MQL5 implementation: NOT_STARTED.


## 16. RP-06 normative lifecycle, freshness, correction and replay baseline

Decision authority: `docs/04_SCHEMAS/RP06_LIFECYCLE_FRESHNESS_CORRECTION_REPLAY_DECISIONS.md` (QF-CISD-RP06-LIFECYCLE-FRESHNESS-REPLAY-001 v1.0.0). This section is normative and supersedes conflicting lifecycle/freshness/correction/replay proposals in earlier sections. Earlier text remains for audit history.

### 16.1 Three independent dimensions

Record lifecycle, freshness assessment and consumer eligibility are distinct typed dimensions:
- Lifecycle: CANDIDATE, CONFIRMED, REJECTED, SUPERSEDED, INVALIDATED.
- Freshness: FRESH, STALE, UNKNOWN, NOT_APPLICABLE.
- Consumer eligibility: ELIGIBLE, INELIGIBLE, PENDING.

Consumption is a separate append-only purpose/epoch-scoped fact under RP-02/RP-05, not a lifecycle replacement. EXPIRED is not a universal lifecycle state. Directional states remain governed exclusively by RP-03.

### 16.2 Freshness

Freshness is evaluated at a declared cutoff under a versioned policy scoped by source, instrument, timeframe, evidence class and consumer. No global numeric TTL or bar-count is approved. Missing/unapproved policy or threshold yields UNKNOWN freshness and fail-closed eligibility wherever freshness is required. STALE does not mean historically false or INVALIDATED.

### 16.3 Correction and dependency propagation

Corrections append new source revisions and cause records. They never mutate original candles/events/decisions. Propagation follows exact, explicit, acyclic dependency edges and affects only actual descendants whose predicate inputs changed. Preserve unaffected branches. Missing/cyclic/ambiguous lineage quarantines the affected projection boundary and blocks new consumers. RP-05 consumption history is preserved; corrected replay builds a separate consumption lineage.

### 16.4 Supersession versus invalidation

SUPERSEDED means replaced for a defined projection/scope and preserves historical validity. INVALIDATED requires a verified correction or approved integrity cause and exact causal lineage. A later opposing break, BOS, MSS, Swing or HTF snapshot is not by itself invalidation.

### 16.5 Replay and late data

Replay modes are AS_KNOWN_AT_TIME and CORRECTED_DATASET. Both require immutable manifests containing source revisions/hashes, availability basis, cutoffs, calendar, contract/policy/code versions and deterministic ordering. Corrected replay never overwrites as-known replay. Late data cannot qualify an earlier cutoff or rewrite an earlier decision. UNKNOWN historical availability cannot be represented as observed receipt.

### 16.6 Consumer eligibility

Universal eligibility requires point-in-time availability, source integrity, compatible lineage, no required invalidated dependency, and passing/assessable required freshness. Model A/B do not acquire an H1/H4 gate. Model C1 requires eligible canonical H1 bias; Model C2 additionally requires exact accepted direction-matched H1 MSS linked to the H1 transition used by its bias gate. H4 remains secondary context and cannot substitute or veto by default. Numeric thresholds remain DEFERRED; unknown required freshness fails closed.

### 16.7 Source outage and recovery

Partial/-1/not-ready/unsynchronized MT5 history is DATA_UNAVAILABLE/PENDING, not an empty market. Suspend dependent new qualifications, reacquire and reconcile history, quarantine conflicts, append repaired revisions with actual availability, recompute affected descendants in a distinct evaluation lineage, and restore eligibility only after complete synchronization and assessable freshness. Reconnect alone is insufficient.

### 16.8 Determinism

Dependency graph must be acyclic. Correction propagation, replay and consumer evaluation are deterministic and idempotent under identical manifests and versions. Processing order, retry time and database insertion order must not change semantic results.

RP-06 decisions D1-D9 are DECIDED. Schema serialization remains RP-07; reference model/tests remain RP-08. Local execution and empirical validation have not been performed.

## 17. RP-06 status reconciliation

Earlier Section 14 deferrals concerning Swing/HTF selection, consumption, initialization and MSS linkage are superseded by RP-01 through RP-05. Freshness thresholds, provider-specific correction trust, retention and schema representation remain explicitly deferred as listed in RP06 decision record. This contract is now DECIDED BASELINE / RP-01 THROUGH RP-06 INTEGRATED / IMPLEMENTATION PENDING. Earlier Section 15 approval gates are historical snapshots: routine technical/semantic decisions are delegated under the project governance record, so separate owner approval is not a prerequisite for these RP-06 decisions. This does not approve the overall CISD strategy, authorize implementation in the user's local terminal, approve live trading, or grant release/merge authority.
