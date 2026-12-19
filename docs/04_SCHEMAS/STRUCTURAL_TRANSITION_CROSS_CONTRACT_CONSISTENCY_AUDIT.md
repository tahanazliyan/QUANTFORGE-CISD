# Structural Transition Cross-Contract Consistency Audit

- Audit ID: QF-CISD-CROSS-CONTRACT-AUDIT-001
- Version: 0.1.0
- Status: AUTHOR SELF-REVIEW ONLY / NOT_APPROVED
- Branch: assistant/direct-development
- Audit date: 2026-11-21
- Scope: Swing Confirmation, Structural Break, Structural Transition, HTF Structural Bias, Market Structure Event Lifecycle, shared event schema, semantic invariants and reference-model coverage.
- Authority: This audit identifies compatibility gaps and proposes resolutions. It does not approve strategy semantics or authorize implementation.

## 1. Executive Assessment

The structural design documents share several sound architectural principles: immutable evidence, explicit source lineage, point-in-time availability, closed-bar break predicates, separation of raw breaks from MSS/BOS roles, and conservative handling of unordered OHLC evidence.

However, the structural domain is **NOT IMPLEMENTATION-READY**. The principal blockers are semantic rather than syntactic:

1. Structural Transition and HTF Bias reuse the same state vocabulary without a schema-level domain discriminator or distinct record contract.
2. Structural Break / HTF swing selection currently proposes the latest eligible swing, while Structural Transition proposes a protected swing selected relative to a controlling structural anchor. These are not equivalent predicates.
3. HTF direction transition can be triggered by an opposite qualifying break under a general swing-selection rule, while Structural Transition requires a break of the active protected level for a reversal.
4. First-direction initialization and protected-level construction are not yet jointly defined; the current transition contract risks requiring a protected level that can only be established after the transition.
5. The JSON Schema and invariant document do not yet represent StructuralBreakEvent, StructuralTransitionSnapshot/Event, BOS role, MSS role or lifecycle event records.

The existing contracts should remain proposal-only until these blockers are resolved through explicit, versioned decisions.

## 2. Scope and Method

The following eleven repository artifacts were inspected from `assistant/direct-development`:

1. `docs/04_SCHEMAS/SWING_CONFIRMATION_CONTRACT.md`
2. `docs/04_SCHEMAS/SWING_CONFIRMATION_DECISION_PROPOSALS.md`
3. `docs/04_SCHEMAS/STRUCTURAL_BREAK_EVENT_CONTRACT.md`
4. `docs/04_SCHEMAS/STRUCTURAL_TRANSITION_STATE_MACHINE_CONTRACT.md`
5. `docs/04_SCHEMAS/STRUCTURAL_TRANSITION_DECISION_PROPOSALS.md`
6. `docs/04_SCHEMAS/HTF_STRUCTURAL_BIAS_CONTRACT.md`
7. `docs/04_SCHEMAS/HTF_STRUCTURAL_BIAS_DECISION_PROPOSALS.md`
8. `docs/04_SCHEMAS/MARKET_STRUCTURE_EVENT_LIFECYCLE_CONTRACT.md`
9. `docs/04_SCHEMAS/CISD_EVENT_INVARIANTS.md`
10. `docs/04_SCHEMAS/CISD_EVENT_CONTRACTS.schema.json`
11. `docs/08_VALIDATION/CISD_REFERENCE_MODEL_COVERAGE_MATRIX.md`

Method:
- Read current branch versions and inspected contract sections, decision summaries, state vocabularies, lifecycle definitions, temporal rules, schema definitions and coverage work packages.
- Compared semantic authority, object identity, selection predicates, state domains, temporal constraints and implementation/validation coverage.
- Findings are classified as BLOCKER, HIGH, MEDIUM, LOW or INFO.
- Recommendations are proposals only. No unresolved policy has been silently selected.
- This is author self-review, not independent review or strategy-owner approval.

## 3. Contract Dependency Graph

```mermaid
flowchart TD
  C[Candle snapshots and source revisions]
  S[Swing Confirmation]
  L[Liquidity Level / purpose-scoped consumption]
  B[Structural Break Event]
  T[Structural Transition State Machine]
  M[BOS / MSS role records]
  H[HTF Bias Snapshot]
  Q[Model Qualification]
  I[Append-only lifecycle, correction and invalidation]
  J[JSON Schema and semantic invariants]
  R[Reference Model and deterministic tests]

  C --> S
  S --> L
  S --> B
  B --> T
  T --> M
  B --> M
  T --> H
  B --> H
  M --> Q
  H --> Q
  C --> I
  S --> I
  L --> I
  B --> I
  T --> I
  M --> I
  H --> I
  I --> J
  S --> J
  B --> J
  T --> J
  M --> J
  H --> J
  J --> R
  I --> R
```

Authority boundaries:
- Swing Confirmation defines pivot evidence and its availability; it does not define structural direction.
- Structural Break evaluates a supplied eligible source level; it must not secretly select a level.
- Structural Transition interprets ordered break evidence relative to the active structural state and protected levels.
- HTF Bias is a timeframe-specific projection for consumers, not a replacement for raw break or transition records.
- BOS and MSS are semantic roles, not synonyms for a raw StructuralBreakEvent.
- Lifecycle events record consumption, supersession and invalidation without mutating source evidence.
- Schema validates object shape; semantic invariants and reference-model tests validate cross-field and temporal meaning.

## 4. Compatibility Matrix

| Contract / artifact | Intended responsibility | Current compatibility | Required action |
|---|---|---|---|
| Swing Confirmation | Confirmed pivot evidence, 3-left/3-right, source-window integrity | Compatible foundation; decisions D1-D4 remain open | Resolve tie, dual-pivot, gap recovery and correction policy before implementation |
| Swing decision proposals | Deterministic pivot policy candidates | Consistent with parent contract; all unapproved | Preserve proposal status and record owner decision |
| Structural Break | Closed-bar strict Close break against an explicitly supplied source level | Compatible with evidence-first architecture; selection policy unresolved | Define selectable source-level policy interface and its relationship to protected levels |
| Structural Transition | Protected levels, continuation/reversal, BOS/MSS roles and structural states | Partially compatible; conflicts with generic latest-swing HTF selection and initialization details | Resolve findings F-02 to F-04 before state-machine coding |
| Structural Transition proposals | ST-D1..ST-D12 candidate decisions | Useful but not yet reconciled with HTF proposals | Consolidate overlapping decisions into one dependency-ordered decision register |
| HTF Bias | H1/H4 snapshots derived from confirmed structure | Compatible in principle; its directional predicate is broader than protected-level reversal | Define whether HTF Bias consumes Transition snapshots or independently derives a state |
| HTF Bias proposals | D1..D9 candidate decisions | Contains a latest-eligible-swing rule and generic opposite-break persistence | Reconcile with protected-level policy and state-transition contract |
| Event Lifecycle | Immutable records, availability, lineage and purpose-scoped consumption | Strong conceptual compatibility; event-specific state transitions remain incomplete | Define canonical event envelope and separate lifecycle-event types |
| Invariants | Existing CISD, liquidity, HTF and global temporal rules | Incomplete for structural event family | Add structural cross-event invariants after object shapes are approved |
| JSON Schema | Nine existing root event contracts | Does not model the structural event family | Add versioned definitions and root variants after decisions stabilize |
| Coverage Matrix | Tracks reference-model implementation and tests | Correctly reports structural domains as not implemented | Add WP-RM-10 and keep tests NOT_CREATED / NOT_EXECUTED |

## 5. Findings

### F-01 — Structural State and HTF Bias State Share a Vocabulary Without Domain Identity

- Severity: BLOCKER
- Evidence:
  - `STRUCTURAL_TRANSITION_STATE_MACHINE_CONTRACT.md`, Sections 3, 5 and 7.
  - `HTF_STRUCTURAL_BIAS_CONTRACT.md`, Sections 5, 7 and 10.
  - `CISD_EVENT_CONTRACTS.schema.json`, `$defs.HTFBiasSnapshot`.
  - `MARKET_STRUCTURE_EVENT_LIFECYCLE_CONTRACT.md`, Sections 3.3 and 5.2.
- Observation: Structural Transition and HTF Bias both use BULLISH, BEARISH, NEUTRAL, UNKNOWN, STALE, CONFLICTED and INVALIDATED. The transition contract itself warns that mapping the state set into HTFBiasSnapshot requires schema review. The current schema has an HTFBiasSnapshot state field, but no StructuralTransition snapshot type or domain discriminator.
- Risk: A consumer, serializer or analytics layer could mistake a structural-state snapshot for an HTF-bias projection. Shared enum strings do not make the underlying domains semantically interchangeable.
- Proposed resolution: Define separate typed records and explicit discriminators, e.g. `record_type=STRUCTURAL_TRANSITION_SNAPSHOT` versus `record_type=HTF_BIAS_SNAPSHOT`. Shared direction/state enums may be reused only as value vocabularies; they must not erase domain identity. Define whether HTF Bias is derived from a Structural Transition snapshot or independently evaluated from the same immutable evidence.
- Gate: BLOCKS schema design, state projection and Model C integration.

### F-02 — Latest Eligible Swing and Protected Swing Selection Are Not Equivalent

- Severity: BLOCKER
- Evidence:
  - `HTF_STRUCTURAL_BIAS_DECISION_PROPOSALS.md`, D1.
  - `STRUCTURAL_BREAK_EVENT_CONTRACT.md`, Section 6.
  - `STRUCTURAL_TRANSITION_DECISION_PROPOSALS.md`, ST-D1.
  - `STRUCTURAL_TRANSITION_STATE_MACHINE_CONTRACT.md`, Sections 4.4 and 6.
- Observation: HTF D1 proposes the most recent eligible confirmed swing of the required type before the break. ST-D1 proposes a swing selected relative to the active structural anchor and the controlling leg. The Structural Break contract explicitly requires a caller-supplied selection policy and forbids hidden selection.
- Risk: The same candle close may be classified as a valid generic structural break/HTF direction change but not a protected-level reversal, or vice versa. If both consumers silently use their own selection rules, event lineage will not explain the semantic difference.
- Proposed resolution: Separate and name the two selection purposes:
  1. `break_reference_selection_policy` — selects the level tested by a raw StructuralBreakEvent.
  2. `protected_level_selection_policy` — selects the level whose breach can reverse the controlling Structural Transition state.
  Then explicitly decide whether HTF Bias consumes the approved Structural Transition result or maintains an independent break-selection policy. Never alias the two policies by name alone.
- Gate: BLOCKS StructuralBreak/Transition integration and HTF directional parity.

### F-03 — Reversal Predicate Is Narrower in Structural Transition Than in HTF Direction Persistence

- Severity: BLOCKER
- Evidence:
  - `HTF_STRUCTURAL_BIAS_DECISION_PROPOSALS.md`, D3.
  - `HTF_STRUCTURAL_BIAS_CONTRACT.md`, Sections 4 and 5.
  - `STRUCTURAL_TRANSITION_STATE_MACHINE_CONTRACT.md`, Sections 7.2, 7.3 and 8.
  - `STRUCTURAL_TRANSITION_DECISION_PROPOSALS.md`, ST-D4.
- Observation: HTF D3 says a qualifying opposite structural break changes directional state, while the transition contract says an opposing break of a non-protected level is counter-directional evidence and must not reverse the state. ST-D4 requires the active protected level to be broken for reversal/MSS.
- Risk: HTF Bias and Structural Transition can output opposite directions from the same evidence set, even on the same timeframe.
- Proposed resolution: Make the approved Structural Transition state the authoritative directional structure projection for each timeframe, with HTF Bias consuming that state plus any separately approved freshness/consumer policy; alternatively, explicitly version and justify independent predicates. The first option is recommended for semantic coherence but requires strategy-owner approval.
- Gate: BLOCKS same-timeframe directional consistency and Model C gate implementation.

### F-04 — Initial Direction and Protected-Level Construction Have an Unresolved Dependency Cycle

- Severity: HIGH
- Evidence:
  - `STRUCTURAL_TRANSITION_STATE_MACHINE_CONTRACT.md`, Sections 6 and 7.1.
  - `STRUCTURAL_TRANSITION_DECISION_PROPOSALS.md`, ST-D1 and ST-D2.
  - `STRUCTURAL_BREAK_EVENT_CONTRACT.md`, Sections 6 and 7.
- Observation: ST-D2 requires a valid opposite-side protected swing before the first break can initialize direction. Yet the protected-level construction is described relative to a controlling structural anchor/direction that may not exist before initialization. ST-D4 also separates an MSS candidate from a fully established transition when new-side protection is unavailable.
- Risk: The first directional state may be impossible to initialize under the literal dependency ordering, or the implementation may invent a protected level after seeing the break (lookahead/retroactive designation).
- Proposed resolution: Specify a two-phase initialization contract: (a) pre-transition candidate context and source-level eligibility, then (b) post-break directional state with an explicit protection completeness field such as `protection_status=PENDING` / `COMPLETE`. Preserve the break and MSS candidate even if new-side protection is pending; do not label the structure fully protected until a separately eligible swing is available. This is a design option, not an approved state rule.
- Gate: BLOCKS deterministic initialization and transition table finalization.

### F-05 — Lifecycle State and Evaluation State Are Distinct, but INVALIDATED Is a Collision-Prone Label

- Severity: HIGH
- Evidence:
  - `MARKET_STRUCTURE_EVENT_LIFECYCLE_CONTRACT.md`, Section 5.
  - `HTF_STRUCTURAL_BIAS_CONTRACT.md`, Section 5.7.
  - `STRUCTURAL_TRANSITION_STATE_MACHINE_CONTRACT.md`, Sections 5 and 7.5.
  - `CISD_EVENT_CONTRACTS.schema.json`, lifecycle/status and HTF state enums.
- Observation: Lifecycle labels (CANDIDATE, CONFIRMED, REJECTED, CONSUMED, SUPERSEDED, INVALIDATED, EXPIRED) describe an individual record's lifecycle. Structural/HTF states describe a point-in-time market evaluation. The lifecycle contract explicitly distinguishes them, but both domains use INVALIDATED.
- Risk: A generic `status=INVALIDATED` field could ambiguously mean the event record was invalidated, or the state projection's controlling evidence was invalidated. The existing schema already uses status-like enums for individual objects and a separate HTF state enum.
- Proposed resolution: Use separate fields and typed vocabularies, e.g. `lifecycle_status` for an evidence record and `structural_state` / `bias_state` for evaluation outputs. Invalidation must reference a cause event and target record; it must not be inferred from an opposite break.
- Gate: BLOCKS canonical event-envelope/schema field naming.

### F-06 — Consumption Namespace and Re-Arm Semantics Are Not Fully Unified

- Severity: HIGH
- Evidence:
  - `MARKET_STRUCTURE_EVENT_LIFECYCLE_CONTRACT.md`, Sections 5, 6.5 and 10.
  - `STRUCTURAL_BREAK_EVENT_CONTRACT.md`, Sections 9 and 13.
  - `HTF_STRUCTURAL_BIAS_DECISION_PROPOSALS.md`, D2.
  - `STRUCTURAL_TRANSITION_DECISION_PROPOSALS.md`, ST-D5.
- Observation: Lifecycle correctly distinguishes Sweep consumption from structural-break consumption and calls for purpose-scoped consumption. HTF D2 proposes one qualifying break consuming a swing. ST-D5 proposes purpose-specific consumption/re-arm, while the exact namespace relationship and whether one source can be consumed by multiple roles remain unresolved.
- Risk: One consumer may block another valid use of the same swing/level, or repeated closes may create duplicate break/BOS/MSS events.
- Proposed resolution: Model consumption as an append-only record keyed by `source_id + consumer_purpose + policy_version`, with an explicit cardinality/re-arm rule per purpose. Define whether MSS/BOS roles reuse the break's source consumption or are downstream roles of the same consuming event. Do not globally mutate a Swing into a single universal CONSUMED state.
- Gate: BLOCKS idempotent event generation and lifecycle implementation.

### F-07 — Structural Event Objects Are Missing From the Current JSON Schema

- Severity: BLOCKER
- Evidence:
  - `CISD_EVENT_CONTRACTS.schema.json`, `$defs` and root `oneOf`.
  - `STRUCTURAL_BREAK_EVENT_CONTRACT.md`, Sections 8 and 18.
  - `STRUCTURAL_TRANSITION_STATE_MACHINE_CONTRACT.md`, Sections 3, 8 and 16.
  - `MARKET_STRUCTURE_EVENT_LIFECYCLE_CONTRACT.md`, Sections 4 and 11.
- Observation: Current schema contains 14 definitions and nine root record variants: CandleSnapshot, DeliveryRun, CISDEvent, LiquidityLevel, SweepEvent, DisplacementEvidence, FVGEvent, HTFBiasSnapshot and ModelQualification. It has no typed definitions/root variants for SwingPivot, StructuralBreakEvent, StructuralTransitionSnapshot/Event, BOS/MSS role, ConsumptionEvent, SupersessionEvent or InvalidationEvent.
- Risk: These contracts cannot be validated end-to-end; required source IDs, temporal fields, policy versions and event-role links are not schema-enforced.
- Proposed resolution: After F-01 through F-06 and object boundaries are approved, add versioned definitions and root variants for each canonical record type. Avoid prematurely expanding schema around unstable field names.
- Gate: BLOCKS schema-to-reference-model contract tests and structural implementation validation.

### F-08 — Cross-Event Structural Invariants Are Not Yet Specified

- Severity: BLOCKER
- Evidence:
  - `CISD_EVENT_INVARIANTS.md`, Sections 1-11.
  - `STRUCTURAL_BREAK_EVENT_CONTRACT.md`, Section 14.
  - `STRUCTURAL_TRANSITION_STATE_MACHINE_CONTRACT.md`, Section 11.
  - `MARKET_STRUCTURE_EVENT_LIFECYCLE_CONTRACT.md`, Sections 7-10.
- Observation: The invariant document currently defines CandleSnapshot, DeliveryRun, CISDEvent, LiquidityLevel, SweepEvent, DisplacementEvidence, FVGEvent, HTFBiasSnapshot, ModelQualification and global temporal/lineage rules. It does not yet define structural break, swing, protected-level, transition, BOS/MSS-role, purpose-scoped consumption or correction-propagation invariants.
- Risk: Schema-valid structural records could violate source eligibility, protected-level continuity, one-time consumption, shared-source deduplication, or correction lineage.
- Proposed resolution: Add dedicated invariant sections only after typed records are settled. At minimum cover source-symbol/timeframe equality; confirmed/available swing eligibility; close-only strict break predicate; protected-level provenance; transition predecessor/successor lineage; role-to-source break linkage; no double counting; purpose-scoped consumption; acyclic dependencies; availability ordering; correction invalidation closure; and deterministic replay.
- Gate: BLOCKS semantic validation and claims of structural correctness.

### F-09 — NEUTRAL Initialization Threshold Is Inconsistent in Specificity

- Severity: MEDIUM
- Evidence:
  - `STRUCTURAL_TRANSITION_DECISION_PROPOSALS.md`, ST-D8.
  - `HTF_STRUCTURAL_BIAS_DECISION_PROPOSALS.md`, D9.
  - `HTF_STRUCTURAL_BIAS_CONTRACT.md`, Sections 5.3 and 14.
  - `SWING_CONFIRMATION_CONTRACT.md`, Sections 2 and 4.
- Observation: ST-D8 proposes a minimum of two confirmed SwingHighs and two confirmed SwingLows before NEUTRAL can be emitted. HTF D9 only says sufficient valid confirmed swing context and a qualifying break for directional initialization; it does not define whether the ST-D8 minimum applies to HTF bias or whether NEUTRAL shares that threshold.
- Risk: The same timeframe/data may be NEUTRAL in one evaluator and UNKNOWN in another. A minimum count may also be met by swings whose availability times do not precede the evaluation cutoff.
- Proposed resolution: Define a single versioned `structure_observability_policy` per timeframe, including required swing types/counts, source integrity and availability cutoff. Treat ST-D8's 2+2 count as a candidate only; test its opportunity and warm-up impact before approval.
- Gate: Blocks stable UNKNOWN/NEUTRAL parity.

### F-10 — Freshness Policy Is Deferred but State and Consumer Semantics Need Separation

- Severity: MEDIUM
- Evidence:
  - `HTF_STRUCTURAL_BIAS_DECISION_PROPOSALS.md`, D5.
  - `STRUCTURAL_TRANSITION_DECISION_PROPOSALS.md`, ST-D9.
  - `HTF_STRUCTURAL_BIAS_CONTRACT.md`, Sections 5.5 and 14.
  - `STRUCTURAL_TRANSITION_STATE_MACHINE_CONTRACT.md`, Section 7.5.
- Observation: HTF D5 proposes completed-bar-count freshness but defers numeric thresholds. ST-D9 recommends no automatic STALE transition in v1 and says a consumer may reject an old historical snapshot under an explicit consumer freshness requirement. The contract state vocabularies nevertheless include STALE.
- Risk: A historical state may be mutated to STALE merely because time elapsed, or a consumer rejection may be misreported as a market-state transition.
- Proposed resolution: Keep historical snapshots immutable and valid for their as-of time. Represent consumer freshness separately (e.g. `freshness_decision` / `consumer_eligibility`) until a versioned policy explicitly authorizes a STALE evaluation state. Do not emit STALE from an unapproved threshold.
- Gate: Blocks production freshness behavior, but not historical snapshot persistence.

### F-11 — Temporal Rules Are Conceptually Aligned but Need One Canonical Cutoff Contract

- Severity: MEDIUM
- Evidence:
  - `SWING_CONFIRMATION_CONTRACT.md`, Section 4.
  - `HTF_STRUCTURAL_BIAS_CONTRACT.md`, Section 6.
  - `STRUCTURAL_BREAK_EVENT_CONTRACT.md`, Section 14.
  - `STRUCTURAL_TRANSITION_STATE_MACHINE_CONTRACT.md`, Section 11.
  - `MARKET_STRUCTURE_EVENT_LIFECYCLE_CONTRACT.md`, Sections 3.2 and 9.
- Observation: The documents consistently separate pivot/event/confirmation/availability/recorded times and prohibit lookahead. HTF Bias additionally distinguishes `as_of_time` from snapshot `availability_time`. The cross-contract rule is not yet centralized for every record and consumer, especially when data repair or delayed computation means a result becomes available after its market-time cutoff.
- Risk: Implementations may compare a source's availability against the wrong timestamp, or use snapshot availability as though it were the logical evaluation cutoff.
- Proposed resolution: Define canonical semantics:
  - `as_of_time`: market-data/evaluation cutoff; every consumed dependency must be available by this cutoff.
  - `availability_time`: earliest actual time the complete derived record could be consumed; it cannot precede any dependency's availability or computation completion.
  - `recorded_time`: durable persistence time, if separately measured.
  - Late evidence may affect only later evaluations; corrected replay uses a distinct dataset/replay identity.
  Add cross-event tests for delayed source arrival, delayed computation and repaired history.
- Gate: Blocks point-in-time replay certification until centralized and tested.

### F-12 — Structural Test Coverage Is Correctly Absent, but the Schema/Invariant Gap Is Not Yet a Dedicated Work Package

- Severity: HIGH
- Evidence:
  - `CISD_REFERENCE_MODEL_COVERAGE_MATRIX.md`, WP-RM-07, WP-RM-08 and WP-RM-09.
  - `CISD_EVENT_INVARIANTS.md`, Sections 10-11.
  - `CISD_EVENT_CONTRACTS.schema.json`, root `oneOf`.
- Observation: Coverage Matrix correctly records Swing, Structural Break, Structural Transition, HTF Bias and MSS as not implemented/not tested. WP-RM-09 notes schema/invariants are not updated. There is no dedicated work package for the cross-contract audit findings and schema/invariant closure.
- Risk: Cross-contract decisions may be resolved piecemeal without a traceable gate tying decisions to schema, invariants, reference model and tests.
- Proposed resolution: Add WP-RM-10 for this audit, with explicit dependencies on WP-RM-01/02/07/08/09. Track each finding to a decision ID, schema change, invariant, reference-model function, tests and execution evidence.
- Gate: Required for traceable closure; does not itself authorize implementation.

### F-13 — Shared Source Evidence Must Remain Distinct From Semantic Roles

- Severity: HIGH
- Evidence:
  - `STRUCTURAL_BREAK_EVENT_CONTRACT.md`, Section 10.
  - `HTF_STRUCTURAL_BIAS_CONTRACT.md`, Section 9.
  - `STRUCTURAL_TRANSITION_STATE_MACHINE_CONTRACT.md`, Section 8.
  - `STRUCTURAL_TRANSITION_DECISION_PROPOSALS.md`, ST-D11.
  - `MARKET_STRUCTURE_EVENT_LIFECYCLE_CONTRACT.md`, Sections 4 and 7.
- Observation: The documents consistently distinguish StructuralBreakEvent, BOS, MSS, transition and HTF Bias, and permit explicit shared-source lineage. However, exact identity/cardinality and evidence-counting rules are distributed across HTF D8 and ST-D11 and are not represented in the schema or invariants.
- Risk: One price break could be counted multiple times as independent confirmations, or an MSS role could be inferred from a generic break without satisfying the protected-level predicate.
- Proposed resolution: Keep one immutable raw StructuralBreakEvent as the source observation. Emit separate role records only when each role predicate is independently satisfied; each role links to the exact source break and controlling state snapshot. Evidence aggregation deduplicates by source observation identity, while categorical Model C2 qualification checks the existence of an approved MSS role.
- Gate: Blocks Model C2 and evidence-score implementation.

### F-14 — Correction Propagation Is Aligned in Principle but Lacks a Canonical Dependency-Closure Rule

- Severity: HIGH
- Evidence:
  - `SWING_CONFIRMATION_DECISION_PROPOSALS.md`, D4.
  - `HTF_STRUCTURAL_BIAS_DECISION_PROPOSALS.md`, D6.
  - `STRUCTURAL_TRANSITION_DECISION_PROPOSALS.md`, ST-D10.
  - `MARKET_STRUCTURE_EVENT_LIFECYCLE_CONTRACT.md`, Section 8.
- Observation: All proposals support append-only corrections, immutable as-known history and a distinct corrected-data replay. They differ in the exact affected-descendant scope and how incomplete lineage is handled.
- Risk: A correction may invalidate only a direct swing while leaving dependent breaks, roles, transitions, bias snapshots or qualifications consumable; alternatively, overly broad invalidation may discard unaffected evidence.
- Proposed resolution: Define correction impact as the transitive dependency closure from the corrected source revision, constrained by explicit dependency edges and evaluation dataset/version. If lineage is incomplete, quarantine affected projections and fail closed for new consumers. Preserve original as-known replay and generate a distinct corrected replay.
- Gate: Blocks correction-safe replay claims.

## 6. State and Lifecycle Vocabulary Registry

| Domain | Vocabulary | Meaning | Must not be interpreted as |
|---|---|---|---|
| Structural Transition | UNKNOWN, NEUTRAL, BULLISH, BEARISH, CONFLICTED, STALE, INVALIDATED | Structural evaluation result | Event lifecycle |
| HTF Bias | BULLISH, BEARISH, NEUTRAL, UNKNOWN, STALE, CONFLICTED, INVALIDATED | Timeframe-specific bias projection | Raw break or lifecycle status |
| Event lifecycle | CANDIDATE, CONFIRMED, REJECTED, CONSUMED, SUPERSEDED, INVALIDATED, EXPIRED | Lifecycle of an individual record | Market direction |
| Structural role | BOS, MSS | Classification/role over a source break and state context | Raw StructuralBreakEvent |
| Consumer freshness | Not yet canonically defined | Whether a valid historical snapshot meets a consumer's freshness requirement | Historical state mutation |

The repeated literal `INVALIDATED` is acceptable only if the schema preserves typed domain boundaries and cause/target lineage. A shared string enum without domain identity is not sufficient.

## 7. Temporal and Availability-Time Invariants

The following canonical cross-contract rules are proposed for future approval:

1. All source records identify symbol, timeframe and source revision where applicable.
2. A SwingPivot is consumable only after all required source bars are closed, valid and available.
3. A StructuralBreakEvent references an exact confirmed source level and a closed break candle.
4. The break evaluation cutoff cannot precede the source swing's availability.
5. A transition snapshot consumes only break and swing evidence available by its own `as_of_time`.
6. A derived record's `availability_time` is no earlier than the latest availability of its dependencies and actual computation completion.
7. `recorded_time`, if present, records durable persistence and does not substitute for market event or availability time.
8. A late-arriving or repaired source cannot retroactively qualify an earlier decision.
9. Replays with identical source revisions, availability cutoffs, policy versions and deterministic configuration produce identical identities and results.
10. Corrected-data replay is distinct from as-known replay and cannot rewrite historical decisions.
11. H1 and H4 maintain independent source sequences and snapshots; no synthetic cross-timeframe swing ordering is allowed.
12. OHLC does not establish intrabar High/Low order; ambiguous two-sided breaks remain unresolved/CONFLICTED unless an approved authoritative tick-order policy applies.

## 8. Protected-Level, BOS and MSS Semantic Gaps

Before implementation, the decision register must define:

- Whether a raw break source level is always a latest eligible swing or may be a protected swing.
- Whether the protected-level selector is a separate policy from the raw break selector.
- The anchor/leg context used by ST-D1 and how that anchor is initialized.
- Whether an initial directional break can be recorded while protection is pending.
- When a continuation break updates protected High/Low and which confirmed swing becomes the successor.
- Whether a non-protected counter-directional break is evidence-only in every timeframe.
- Whether a protected-level break creates an MSS role, a transition, or both as distinct linked records.
- Whether one source break can satisfy the H1 bias update and Model C2 MSS gate without being counted twice.
- How repeated closes, consumed levels and re-arm are represented without mutating the source swing.
- How a same-candle dual-side break is handled when source pivots themselves share an outside candle.

## 9. HTF Integration

Recommended integration direction for review (not approved):

1. H1 and H4 each maintain independent Structural Transition snapshots.
2. H1 remains the mandatory primary Model C gate; H4 remains secondary context under the existing timeframe hierarchy.
3. HTF Bias should be a consumer-facing projection of the approved per-timeframe structural state, or any independent predicate must be explicitly justified and versioned.
4. H1/H4 disagreement remains cross-timeframe disagreement, not an intra-timeframe CONFLICTED state.
5. Missing H1 must not fall back to H4.
6. A late H1/H4 update cannot retroactively qualify an earlier LTF setup.
7. Freshness is a consumer policy until a threshold is researched and approved; do not invent STALE transitions.
8. Model C2 consumes an approved MSS role; Model C1 does not require MSS.

## 10. Schema and Invariant Coverage Gaps

Current JSON Schema inspection:
- Draft 2020-12.
- 14 `$defs`.
- Nine root `oneOf` record variants.
- Existing HTFBiasSnapshot is present.
- No typed SwingPivot, StructuralBreakEvent, StructuralTransitionSnapshot/Event, BOS role, MSS role or lifecycle event definitions/root variants.
- Existing ModelQualification contains optional `htf_bias_snapshot_id` and `mss_event_id`, but the target record types and their semantic contracts are not yet modeled in this schema.

Current invariant inspection:
- Defines nine existing object families plus global temporal/lineage invariants.
- No dedicated structural swing, break, protected-level, transition, BOS/MSS role, purpose-scoped consumption or correction-closure invariant sections.

No schema or invariant file was changed as part of this audit.

## 11. Blocking Decisions and Severity Summary

| Finding | Severity | Main blocker | Closure dependency |
|---|---|---|---|
| F-01 | BLOCKER | Structural state / HTF bias domain identity | Typed record and projection decision |
| F-02 | BLOCKER | Latest swing vs protected swing selector | Swing/Break/Transition selection policy |
| F-03 | BLOCKER | Opposite-break vs protected-level reversal predicate | Unified transition authority decision |
| F-04 | HIGH | Initialization/protection dependency cycle | Initialization and protection completeness policy |
| F-05 | HIGH | Lifecycle vs evaluation state naming collision | Canonical event envelope |
| F-06 | HIGH | Consumption namespace and re-arm | Purpose-scoped lifecycle policy |
| F-07 | BLOCKER | Structural event schema absent | Approved record shapes |
| F-08 | BLOCKER | Structural invariants absent | Approved record semantics |
| F-09 | MEDIUM | UNKNOWN/NEUTRAL observability threshold | Structure observability policy |
| F-10 | MEDIUM | STALE vs consumer freshness | Freshness policy |
| F-11 | MEDIUM | Temporal cutoff not centralized | Canonical temporal contract |
| F-12 | HIGH | No audit closure work package | Coverage traceability |
| F-13 | HIGH | Shared source vs role double-counting | Role identity/deduplication policy |
| F-14 | HIGH | Correction dependency closure | Canonical lineage/invalidation policy |

## 12. Recommended Resolution Order

1. Resolve Swing D1-D4 and lock the confirmed Swing identity/availability contract.
2. Define raw StructuralBreak source selection separately from protected-level selection (F-02).
3. Decide whether Structural Transition is the authoritative directional state and HTF Bias is its projection (F-01/F-03).
4. Resolve initialization and protection-pending semantics (F-04).
5. Consolidate HTF D1-D9 and ST-D1..ST-D12 into one dependency-aware decision register; preserve distinct policy IDs where semantics differ.
6. Approve purpose-scoped consumption, repeated-break and re-arm semantics (F-06).
7. Define BOS/MSS role identity and shared-source evidence deduplication (F-13).
8. Define lifecycle/evaluation field separation and canonical event envelope (F-05).
9. Finalize canonical time/cutoff and correction dependency-closure rules (F-11/F-14).
10. Only then design schema definitions and root variants (F-07).
11. Add structural semantic invariants (F-08).
12. Implement the deterministic reference model and positive/negative/boundary/replay tests.
13. Run local Windows tests and schema validation; retain inspectable reports before claiming PASS.
14. Proceed to MQL5 parity only after reference-model gates are satisfied.

## 13. Implementation Readiness Assessment

| Area | Assessment |
|---|---|
| Architectural separation of evidence, roles, state and lifecycle | REVIEWED / CONCEPTUALLY SOUND |
| Swing confirmation policy | PROPOSED / NOT_APPROVED |
| Structural break source-selection policy | OPEN / NOT_APPROVED |
| Protected-level policy | PROPOSED / NOT_APPROVED |
| Structural transition semantics | PROPOSED / NOT_APPROVED |
| HTF directional consistency | BLOCKED BY F-01/F-02/F-03 |
| Lifecycle and correction closure | PROPOSED / NOT_APPROVED |
| Structural JSON Schema | NOT_IMPLEMENTED |
| Structural semantic invariants | NOT_IMPLEMENTED |
| Structural reference model | NOT_IMPLEMENTED |
| Structural deterministic tests | NOT_CREATED |
| Local Windows test execution | NOT_EXECUTED |
| Independent review | NOT_COMPLETED |
| Strategy-owner approval | NOT_APPROVED |

Overall: **NOT IMPLEMENTATION-READY**. This is a specification/decision-closure phase, not a coding authorization.

## 14. Required Follow-up Work Package

Create `WP-RM-10 — Cross-Contract Consistency and Structural Contract Closure` in the Coverage Matrix.

Required outputs:
- Finding-to-decision traceability register for F-01 through F-14.
- Approved separation of Structural Transition and HTF Bias domains.
- Unified raw-break versus protected-level selection semantics.
- Initialization/protection-pending decision.
- Lifecycle and purpose-scoped consumption semantics.
- Canonical temporal and correction-lineage invariants.
- Approved structural record shapes before schema expansion.
- Structural invariant and test plan.
- Explicit evidence statuses for review, approval, implementation and local execution.

Status:
- Audit document: CREATED.
- Cross-contract review: AUTHOR SELF-REVIEW ONLY.
- Independent review: NOT_COMPLETED.
- Strategy-owner approval: NOT_APPROVED.
- Decisions: PROPOSED / NOT_APPROVED.
- Schema changes: NOT_STARTED.
- Invariant changes: NOT_STARTED.
- Reference-model changes: NOT_STARTED.
- Structural tests: NOT_CREATED.
- Local execution: NOT_EXECUTED.

## 15. Status and Governance

This audit is a consistency analysis, not a strategy decision. Its recommendations must be reviewed and explicitly accepted, rejected or deferred by the strategy owner. No production structural behavior, Model C qualification, trade signal or execution action is authorized by this document.
