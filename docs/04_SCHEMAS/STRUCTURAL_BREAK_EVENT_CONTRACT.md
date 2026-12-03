# Structural Break Event Contract

- Contract ID: QF-CISD-STRUCTURAL-BREAK-001
- Version: 0.4.0
- Status: DECIDED BASELINE / RP-01 THROUGH RP-06 INTEGRATED / IMPLEMENTATION PENDING
- Scope: candidate detection, confirmation evidence, identity, eligibility, event ordering and lifecycle of structural-break observations
- Related contracts:
  - `docs/04_SCHEMAS/SWING_CONFIRMATION_CONTRACT.md`
  - `docs/04_SCHEMAS/SWING_CONFIRMATION_DECISION_PROPOSALS.md`
  - `docs/04_SCHEMAS/HTF_STRUCTURAL_BIAS_CONTRACT.md`
  - `docs/04_SCHEMAS/HTF_STRUCTURAL_BIAS_DECISION_PROPOSALS.md`
  - `docs/04_SCHEMAS/MARKET_STRUCTURE_EVENT_LIFECYCLE_CONTRACT.md`
  - `docs/04_SCHEMAS/CISD_EVENT_INVARIANTS.md`
  - `docs/04_SCHEMAS/CISD_EVENT_CONTRACTS.schema.json`

## 1. Purpose

Specify the evidence contract for a structural break of a confirmed market-structure level. The contract establishes what a break observation must reference, what evidence is required, when it becomes available, how duplicate/repeated observations are controlled, and which downstream classifications remain separate decisions.

This document records the raw break evidence baseline under RP-01/RP-02 and its downstream role boundaries under RP-03/RP-04/RP-05. Freshness, expiry, correction propagation and replay lifecycle remain RP-06; implementation remains pending.

## 2. Scope and Authority

In scope:
- strict closed-bar break predicates proposed by the HTF contract;
- exact source-level and source-swing references;
- candidate, confirmation and availability semantics;
- event identity, deduplication and repeated-close handling;
- separation of structural-break evidence from CISD, MSS and HTF Bias;
- conflict, correction, supersession and consumption dependencies;
- deterministic validation requirements.

Out of scope:
- reimplementing the Structural Transition selectors or directional authority;
- independently selecting protected or continuation levels inside the raw break evaluator;
- implementing BOS/MSS role state machines (their semantics are governed by RP-05 and Structural Transition);
- freshness, expiry and correction dependency closure (RP-06);
- trade entry, exit, risk or execution behavior.

The raw break evaluator receives an exact purpose-selected level and emits immutable source evidence. RP-02 controls generic raw break-reference selection; RP-04 controls active protection identity; RP-05 controls continuation/BOS/MSS role semantics. The evaluator MUST NOT substitute one purpose's level for another.

## 3. Terminology

- **Structural level**: a price-bearing, versioned evidence object eligible for structural-break evaluation under an approved policy.
- **Source Swing**: the exact confirmed SwingHigh or SwingLow from which a swing-derived structural level originates.
- **Break candle**: the closed candle whose Close is evaluated against the selected level.
- **Break observation**: a deterministic evaluation result for one break candle, side and source level.
- **StructuralBreakEvent**: an immutable event emitted only when all approved eligibility and break predicates pass.
- **MSS role/event**: a distinct market-structure-shift classification with its own approved predicate and identity. It is not synonymous with every StructuralBreakEvent.
- **Availability time**: earliest time the complete source evidence and derived result were actually available to the system.

## 4. Required Evidence and Eligibility

A structural-break evaluation may proceed only when all of the following are established:

1. Symbol and timeframe of the source level match the break candle's evaluation domain.
2. The source level resolves to an immutable source identity and provenance.
3. If swing-derived, the source Swing is confirmed under an approved Swing contract version.
4. The source Swing and level were available no later than the break evaluation cutoff.
5. The break candle is closed, valid, ordered and belongs to the same symbol/timeframe stream.
6. Price values are normalized to the symbol's Tick Size; no floating-point equality heuristic may replace tick-aware comparison.
7. The selected source level is eligible and not disqualified by an approved lifecycle/consumption policy.
8. The selection policy and version are explicit.

If any required prerequisite is missing, the result is rejected or remains a non-consumable candidate with a stable reason code. The evaluator must not substitute a different swing through an undocumented heuristic.

## 5. Proposed Directional Break Predicates

The following predicates mirror the current HTF contract proposal and require strategy-owner approval.

Let:
- (C_t) = Close of the fully closed break candle;
- (H_s) = price of the exact selected confirmed SwingHigh;
- (L_s) = price of the exact selected confirmed SwingLow.

Proposed bullish break:
- selected source type is SwingHigh;
- (C_t > H_s), using symbol Tick Size normalization;
- the break candle is closed and available;
- all source eligibility gates in Section 4 pass.

Proposed bearish break:
- selected source type is SwingLow;
- (C_t < L_s), using symbol Tick Size normalization;
- the break candle is closed and available;
- all source eligibility gates in Section 4 pass.

Boundary rules:
- (C_t = H_s) is not a bullish break.
- (C_t = L_s) is not a bearish break.
- A wick-only penetration without qualifying Close is not a break.
- An unclosed candle cannot confirm a break.
- A missing or unconfirmed source Swing cannot be used.
- A break event's availability cannot precede the availability of its source Swing/level and break candle.

These predicates do not determine which of several possible highs/lows is structurally relevant. That is a separate blocking decision.

## 6. Source-Level Selection — RP-02 DECIDED

The evaluator receives an explicit `selected_source_level_id` and exact source Swing ID from the versioned `break_reference_selection_policy`. Normative semantics are defined in `docs/04_SCHEMAS/RP02_BREAK_REFERENCE_DECISIONS.md` (QF-CISD-RP02-BREAK-REFERENCE-001 v1.0.0).

The policy selects the newest eligible confirmed Swing of the required side in the exact symbol/timeframe/source stream, ordered by pivot-candle market time. Confirmation and availability are independent cutoff gates. If the newest eligible Swing is consumed for `STRUCTURAL_BREAK_REFERENCE`, selection returns no eligible reference and MUST NOT fall back to an older Swing.

The evaluator MUST NOT substitute a protected level or continuation level. Those remain separate policies and are deferred to RP-04 and RP-05.

A StructuralBreakEvent may be emitted only when the selector returns `SELECTED` and the strict closed-bar predicate passes.

## 7. Candidate and Confirmation Semantics

Proposed evaluation stages:

1. `INELIGIBLE`: one or more source, time, integrity or policy prerequisites fail.
2. `CANDIDATE`: prerequisites are provisionally satisfied, but the break candle is not yet closed/available or the evaluator has not completed.
3. `CONFIRMED`: the closed-bar predicate and all eligibility checks pass.
4. `REJECTED`: the completed evaluation fails the predicate or integrity checks.

A candidate is not a confirmed event and cannot be consumed by HTF Bias, MSS, model qualification or downstream lifecycle consumers.

A confirmed event is immutable. Later source corrections or approved invalidation rules append separate lifecycle records; they do not rewrite the original event.

Implementations may use a different internal state representation only if the externally observable semantics remain equivalent and versioned.

## 8. Event Identity and Required Payload

A StructuralBreakEvent must carry at least:

- `event_id`;
- `event_type = STRUCTURAL_BREAK`;
- `schema_version`;
- `symbol`, `timeframe`, `direction`;
- `source_level_id`;
- `source_swing_id` when the level is swing-derived;
- `source_swing_contract_version`;
- `break_candle_id` and source candle revision/hash;
- `source_level_price` and `break_close_price`;
- `comparison_operator` and tick-normalized comparison result;
- `event_time` (break candle close time);
- `availability_time`;
- `recorded_time`, where separately measured;
- `selection_policy_id` and version;
- `break_predicate_version`;
- `dataset/source revision identifiers`;
- `parent_event_ids` / explicit lineage references;
- `reason_codes` and provenance.

Event identity must be stable for identical canonical inputs and versions. A different source level, break candle, direction, source revision or policy version must not collide with an unrelated event.

The same candle breaking multiple independently eligible levels produces distinct observations keyed by source-level identity, unless an approved aggregation policy defines otherwise. These observations must not automatically be treated as independent market confirmations.

## 9. Repeated Closes and Duplicate Prevention

Repeated closes beyond the same source level require explicit lifecycle policy.

Under RP-02-D4, a qualifying emitted break consumes the selected Swing for `STRUCTURAL_BREAK_REFERENCE`. Repeated closes cannot reuse that consumed Swing, and the selector must not fall back to an older Swing. Full append-only lifecycle representation and re-arm mechanics remain deferred to RP-05/RP-06.

Until D2 is approved:
- the event evaluator must not invent a consumption or re-arm policy;
- a repeated qualifying candle may be recorded as a raw evaluation observation in research fixtures, but must not be promoted into an additional independent StructuralBreakEvent without an explicit policy;
- a retry or replay of the same inputs must be idempotent;
- source Swing and level records remain immutable;
- a new swing is not automatically the successor protected swing merely because a break occurred.

Consumption must be an append-only lifecycle event under the Market Structure Event Lifecycle Contract. It must identify the exact source object, purpose, consuming event, policy and availability.

## 10. Structural Break versus MSS

StructuralBreakEvent and MSS are distinct semantic concepts.

StructuralBreakEvent answers: did a closed candle satisfy the approved strict break predicate against an explicitly selected eligible structural level?

MSS answers: does that qualifying structural evidence satisfy the separately approved market-structure-shift classification and transition context?

Therefore:
1. Not every StructuralBreakEvent is automatically MSS.
2. An MSS event must have its own identity, predicate/policy version, source Swing and break candle references, and availability time.
3. If an approved policy allows one StructuralBreakEvent to serve as the source observation for an MSS role, the MSS record must link to that exact event.
4. The shared source observation must count once in evidence-independence, confluence and statistical analyses.
5. A single source break may support both accepted H1 transition/bias update and MSS role when RP-05 predicates pass; it counts once as source evidence and is not two independent confirmations.
6. CISD is also a separate event and cannot be inferred from a structural break.

## 11. Structural Break versus HTF Bias

A StructuralBreakEvent is evidence; HTF Bias is a derived timeframe-specific state snapshot.

A bias evaluator must:
- reference exact StructuralBreakEvent and source Swing IDs;
- consume only evidence available by its `as_of_time`;
- preserve the timeframe-specific evidence lineage;
- retain conflicts rather than silently resolving them;
- create a new immutable snapshot when source evidence, policy, cutoff or contract version changes.

A single qualifying break does not by itself settle the entire state machine until HTF D2, D3, D4 and D9 are approved. In particular, this contract does not decide:
- whether the source Swing is consumed;
- whether a later same-direction break refreshes or changes state;
- what constitutes a valid opposite-direction transition;
- how simultaneous/two-sided or unordered breaks resolve;
- what initialization history is sufficient.

H1 and H4 remain independent streams. Cross-timeframe disagreement is not automatically an intra-timeframe conflict.

## 12. Conflict and Ambiguous Ordering

Proposed safety behavior:
- If one OHLC candle appears to close beyond both an eligible SwingHigh and SwingLow, do not infer which side broke first.
- If source timestamps, candle ordering or availability ordering are ambiguous, do not invent a deterministic market sequence.
- If authoritative ordered tick data exists, it may be retained as additional evidence, but it resolves the event only if a future approved policy explicitly defines tick-based structural-break ordering.
- A late-arriving event with an earlier market event time cannot alter a decision made before its actual availability.
- Conflicts remain explicit and fail closed for directional qualification.

HTF D4 remains the authority for the final same-timeframe state-resolution rule and is not approved.

## 13. Supersession, Invalidation and Corrections

- A later opposite-direction break is not proof that an earlier break was false.
- A newer swing does not automatically supersede an earlier swing.
- A verified source correction may invalidate the affected break event and its dependent MSS/bias/qualification records through append-only lifecycle events.
- The original event and the as-known-at-the-time replay remain immutable.
- A corrected dataset replay receives a distinct dataset/revision identity and actual availability time.
- Missing dependency lineage causes quarantine/fail-closed behavior; it must not be assumed that downstream evidence is unaffected.

Propagation semantics are governed by the Market Structure Event Lifecycle Contract and remain subject to HTF D6 approval.

## 14. Temporal Invariants

1. The break candle must be closed.
2. The source Swing must be confirmed and available by the break evaluation cutoff.
3. The source level must be available by the break evaluation cutoff.
4. `availability_time` must be no earlier than the latest availability of all required source dependencies and the completed evaluation.
5. Break event time is the break candle close time, not the Swing pivot time.
6. No decision may consume the event before its availability.
7. A late-arriving source candle or correction cannot retroactively qualify a prior LTF signal.
8. Source symbol/timeframe relationships must be compatible.
9. All source IDs must resolve and lineage must be acyclic.
10. Tick-size normalization must be deterministic and symbol-specific.

## 15. Stable Reason Codes — Proposal

The following reason-code vocabulary is proposed for deterministic validation; exact enum registration is a schema approval task.

- `SOURCE_LEVEL_MISSING`
- `SOURCE_SWING_MISSING`
- `SOURCE_SWING_UNCONFIRMED`
- `SOURCE_NOT_AVAILABLE_AT_CUTOFF`
- `SOURCE_SYMBOL_MISMATCH`
- `SOURCE_TIMEFRAME_MISMATCH`
- `SOURCE_ALREADY_CONSUMED`
- `BREAK_CANDLE_UNCLOSED`
- `BREAK_CANDLE_INVALID`
- `BREAK_CANDLE_OUT_OF_ORDER`
- `BREAK_NOT_CONFIRMED`
- `BREAK_EQUALITY_NOT_CROSS`
- `WICK_ONLY_CROSS`
- `AMBIGUOUS_EVENT_ORDER`
- `DUAL_SIDE_BREAK_CONFLICT`
- `DUPLICATE_EVENT`
- `SOURCE_PROVENANCE_UNTRUSTED`
- `DEPENDENCY_LINEAGE_INCOMPLETE`
- `POLICY_VERSION_MISSING`
- `SELECTION_POLICY_UNAPPROVED`

Reason codes are descriptive proposals, not a finalized schema enum.

## 16. Required Deterministic Test Families

After the relevant decisions and contract are approved:

### Predicate boundaries
- Bullish close one tick above SwingHigh confirms under the supplied source selection.
- Bearish close one tick below SwingLow confirms under the supplied source selection.
- Equality does not confirm.
- One tick inside does not confirm.
- Wick-only penetration does not confirm.
- Unclosed candle cannot confirm.

### Source eligibility
- Missing source Swing/level rejected.
- Unconfirmed Swing rejected.
- Source unavailable at evaluation cutoff rejected.
- Symbol/timeframe mismatch rejected.
- Source candle invalid, duplicate or out of order rejected.
- Consumed source behavior follows the approved D2 policy.

### Identity and replay
- Same canonical inputs and versions yield stable identity.
- Different source level or break candle yields distinct identity.
- Retry/replay does not duplicate an event.
- Reprocessing with a new source revision creates a separately linked version.

### Lifecycle and semantics
- Source event remains immutable after consumption.
- Opposite break does not invalidate the earlier event by itself.
- Repeated closes follow the approved consumption/re-arm policy.
- MSS role links to the source break and is not double-counted.
- StructuralBreak is not automatically a CISD event or MSS.
- Corrected source invalidation propagates to true dependents only.

### Conflict and temporal behavior
- Same candle dual-side ambiguity is not ordered from OHLC.
- Late-arriving data cannot retroactively qualify earlier decisions.
- H1/H4 evidence remains in separate timeframe streams.
- As-known replay and corrected-dataset replay remain distinct and deterministic.

## 17. Blocking Decisions

The following remain explicitly unresolved:

- Swing D1-D4: DECIDED and integrated by RP-01.
- HTF D1 — raw source Swing selection: RESOLVED BY RP-02.
- HTF D2 — raw selector consumption/no-fallback DECIDED BY RP-02; semantic purpose/epoch consumption and re-arm DECIDED BY RP-05; serialization RP-07 and correction propagation RP-06.
- HTF D3 — direction transition: RESOLVED BY RP-03/RP-04/RP-05.
- HTF D4 — same-timeframe conflict and ordering: RESOLVED BY RP-03.
- HTF D5 — freshness threshold for downstream Bias, not the break predicate itself.
- HTF D6 — correction/invalidation propagation approval.
- HTF D7 — H1/H4 relationship: RESOLVED BY RP-03.
- HTF D8 — shared StructuralBreak/MSS role identity and C2 gate behavior: RESOLVED BY RP-05.
- HTF D9 — initialization requirements: RESOLVED BY RP-04.
- Whether non-swing liquidity sources may be used as structural levels.
- Exact event identity canonicalization and schema field names.
- Tick-data policy for resolving ambiguous intra-candle ordering.

No implementation may infer unresolved decisions from this contract; only the explicitly recorded RP-01/RP-02 decisions are normative.

## 18. Acceptance Gates and Status

Current status:
- Specification: DECIDED BASELINE / RP-01 AND RP-02 INTEGRATED.
- Consistency review: AUTHOR SELF-REVIEW ONLY; independent review NOT_COMPLETED.
- Swing D1-D4: DECIDED / INTEGRATED.
- HTF D1: RESOLVED; HTF D2 selector-facing semantics DECIDED.
- HTF D3-D9 and non-swing structural-level eligibility: DEFERRED TO RP-03/RP-06 as applicable.
- JSON Schema changes: DEFERRED TO RP-07.
- Reference-model implementation: NOT_STARTED.
- Tests: NOT_CREATED.
- Local test execution: NOT_EXECUTED.
- MQL5 implementation: NOT_STARTED.

Implementation gate:
1. Approve/version the required Swing decisions.
2. Approve/version HTF source selection, break lifecycle, transition, conflict, invalidation and MSS decisions.
3. Approve this Structural Break Event Contract.
4. Update the JSON Schema and invariants from approved decisions.
5. Implement a pure deterministic reference evaluator with explicit source selection input.
6. Add boundary, lineage, replay, correction and conflict tests.
7. Execute local validation and retain inspectable reports before MQL5 parity work.


## 19. RP-02 normative integration

The RP-02 selector is the sole authority for raw break-reference selection. The source Swing must be confirmed and available by the evaluation cutoff, belong to the exact symbol/timeframe/source lineage, and precede the break candle. Candidate ordering is by pivot-candle market time, not confirmation/arrival order. A consumed newest eligible reference returns `NO_ELIGIBLE_REFERENCE`; older-reference fallback is prohibited. Protected-level and continuation-level selection remain separate and deferred to RP-04/RP-05.


## 20. RP-05 role and lifecycle integration

RP-05 decision record: docs/04_SCHEMAS/RP05_CONTINUATION_BOS_MSS_CONSUMPTION_DECISIONS.md.

StructuralBreakEvent remains the immutable source observation. BOS and MSS remain separate immutable semantic role records:
- A BOS role must reference the exact continuation Swing selected under continuation_level_selection_policy and the exact source break observation.
- An MSS candidate/accepted role must reference the exact active Protected Level and pre-break StructuralTransitionSnapshot.
- Not every StructuralBreakEvent is BOS or MSS.
- A protected-level break becomes an accepted MSS role only when RP-04 protection completeness and opposite transition acceptance pass. A pending candidate cannot satisfy C2.
- Displacement is not an MSS predicate; it remains an independent Model C feature.
- A source break may support both a state/bias update and MSS role, but source evidence is counted once.
- Consumption is purpose/epoch-scoped and append-only. RP-05 decides CONTINUATION_BOS and PROTECTED_LEVEL_REVERSAL purpose semantics; RP-06 governs correction/lifecycle propagation; RP-07 serializes schemas.
- Model C1 MSS remains optional. Model C2 requires accepted direction-matched H1 MSS linked to the exact H1 transition used by its bias gate.


## 21. RP-05 historical status reconciliation

Earlier Section 7/9/17 statements that full break consumption, MSS linkage, shared H1 bias/MSS use or continuation roles remain undecided are historical snapshots. RP-05 now decides:
- CONTINUATION_BOS and PROTECTED_LEVEL_REVERSAL purpose/epoch-scoped consumption semantics;
- BOS/MSS as distinct immutable roles linked to exact source break evidence;
- accepted H1 MSS may share the source break that updates H1 Structural Transition, with source evidence counted once;
- C2 requires accepted direction-matched H1 MSS; pending candidates and generic raw breaks do not qualify;
- no time/retest/reclaim re-arm; a new eligible Swing identity is required.

RP-06 still owns correction/expiry lifecycle propagation. RP-07 still owns event/schema serialization and cross-record invariants. RP-08 owns reference-model implementation and tests.


## 22. RP-06 correction, freshness and replay integration

Normative decision source: `docs/04_SCHEMAS/RP06_LIFECYCLE_FRESHNESS_CORRECTION_REPLAY_DECISIONS.md` v1.0.0.

A StructuralBreakEvent remains an immutable observation/classification record. Freshness is evaluated separately at each consumer cutoff. STALE does not assert that the historical break was false; INVALIDATED requires a verified correction/integrity cause and an exact dependency path.

A source candle correction propagates only to break events whose exact dependency lineage includes the corrected revision and whose predicate inputs are affected. Preserve the original event and as-known decision. Append invalidation/re-evaluation records and derive corrected outputs in a distinct dataset/replay lineage. A later opposite break is not correction-based invalidation.

Late break evidence cannot be consumed by an earlier cutoff. Unknown/unapproved required freshness blocks new dependent qualifications. Purpose/epoch-scoped consumption remains RP-05 semantics; corrected replay maintains a separate consumption ledger and never deletes original consumption facts.

## 23. RP-06 status

RP-06 D1-D9 are DECIDED. Numeric thresholds, provider correction trust arbitration and schema representation remain deferred. Implementation and deterministic tests remain pending.
