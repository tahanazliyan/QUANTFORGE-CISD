# HTF Structural Bias Contract

- Contract ID: QF-CISD-HTF-BIAS-001
- Version: 0.6.0
- Status: DECIDED BASELINE / RP-02 THROUGH RP-06 INTEGRATED / IMPLEMENTATION PENDING
- Branch: assistant/direct-development
- Scope: point-in-time higher-timeframe directional structure evidence and its use by Model C
- Primary timeframe: H1
- Secondary timeframe: H4
- Swing dependency: QF-CISD-SWING-001 v0.2.0 (DECIDED BASELINE / IMPLEMENTATION PENDING)
- Related:
  - `docs/04_SCHEMAS/SWING_CONFIRMATION_CONTRACT.md`
  - `docs/04_SCHEMAS/CISD_EVENT_INVARIANTS.md`
  - `docs/04_SCHEMAS/CISD_EVENT_CONTRACTS.schema.json`
  - `docs/08_VALIDATION/CISD_REFERENCE_MODEL_COVERAGE_MATRIX.md`

## 1. Purpose and Non-Goals

This contract defines how QUANTFORGE derives a higher-timeframe directional bias from confirmed market structure using only evidence available at the evaluation point in time.

The bias is a projection of the canonical per-timeframe Structural Transition snapshot, not an independently calculated directional state. It is structural context, not an entry signal, trade authorization, risk decision, or execution instruction.

The sole directional authority is the Structural Transition state machine for the same symbol/timeframe. HTF Bias MUST reference its exact immutable StructuralTransitionSnapshot and may add only versioned projection, freshness and consumer-eligibility metadata. It MUST NOT independently recalculate direction from raw Swing/Break events. The latest HTF CISD event is not, by itself, a bias source.

This contract does not define:
- Swing pivot geometry beyond its dependency on the Swing Confirmation Contract.
- Liquidity sweep, CISD, displacement, FVG, or entry semantics.
- Risk allocation or order execution.
- A numeric confluence score.
- Automatic selection or optimization of timeframes.
- A production freshness threshold before the required policy is approved.

## 2. Timeframe Roles

The strategy's current MTF design assigns:
- H1: primary HTF structural-bias timeframe.
- H4: secondary HTF structural-context timeframe.
- M15: setup and liquidity-sweep timeframe.
- M5: CISD, signal and entry-analysis timeframe.
- M1: research-only timeframe.

Each timeframe maintains its own independent structure state and evidence lineage. H1 and H4 observations must not be merged into a synthetic swing sequence.

A snapshot must identify the timeframe it describes. A consumer requiring the primary bias must explicitly request H1. H4 is secondary context and does not silently replace a missing H1 snapshot.

The aggregation policy for disagreement between H1 and H4 is OPEN (see Section 14). Until approved, consumers must preserve both snapshots and must not invent a combined directional result.

## 3. Structural Evidence Dependencies

A structural bias evaluation may consume only:
1. Valid, closed candles for the target symbol and timeframe.
2. Confirmed SwingHigh/SwingLow records from the approved version of the Swing Confirmation Contract.
3. Confirmed structural-break evidence whose source candle is closed and available.
4. Versioned source, calendar, timeframe and contract metadata needed to reproduce the evaluation.

A swing is not eligible merely because its pivot candle occurred in the past. Its confirmation and availability timestamps must be no later than the evaluation cutoff.

The current Swing proposal uses Left=3 and Right=3. Those values are dependencies, not permission to implement while Swing decisions D1-D4 remain unresolved.

Unconfirmed pivots, wick-only penetrations, open candles, future bars, and the latest HTF CISD event alone are ineligible as structural-bias evidence.

## 4. Proposed Structural Break Semantics

The following break predicates are proposed for deterministic review:

- Bullish structural break: a closed candle on the evaluated HTF has Close strictly greater than the price of the relevant confirmed SwingHigh.
- Bearish structural break: a closed candle on the evaluated HTF has Close strictly less than the price of the relevant confirmed SwingLow.
- Equality with the swing price is not a break.
- A wick crossing without a qualifying closed-bar Close is not a break.
- The break candle, swing identity, price, timeframe, close time, availability time and source provenance must be retained.

The raw break reference is selected under the RP-02 versioned `break_reference_selection_policy`: newest eligible confirmed Swing of the required side in the exact symbol/timeframe/source stream, ordered by pivot-candle market time and gated by confirmation/availability at the evaluation cutoff. A consumed newest eligible Swing is not replaced by an older Swing. This raw selector is distinct from protected-level and continuation-level selectors. See `docs/04_SCHEMAS/RP02_BREAK_REFERENCE_DECISIONS.md`.

A structural-break event is distinct from a CISD event and from an MSS event record. They may reference related market data, but their identities, predicates and lifecycle must remain separately auditable.

## 5. Bias State Model

The HTF directional projection mirrors the canonical StructuralTransitionSnapshot state. The directional domain is UNKNOWN, NEUTRAL, BULLISH, BEARISH and CONFLICTED. Freshness and lifecycle outcomes are separate typed fields; exact schema migration is deferred to RP-07.

### 5.1 BULLISH

The referenced same-symbol/timeframe StructuralTransitionSnapshot has `structural_state=BULLISH`; its transition lineage is valid and available by the projection cutoff.

### 5.2 BEARISH

The referenced same-symbol/timeframe StructuralTransitionSnapshot has `structural_state=BEARISH`; its transition lineage is valid and available by the projection cutoff.

### 5.3 NEUTRAL

The available and valid structure is sufficiently observable, but it does not establish a controlling bullish or bearish direction. Neutral is a substantive market-context result, not a synonym for missing data.

### 5.4 UNKNOWN

A reliable state cannot be derived because required history, valid candles, confirmed swings, structural evidence, or provenance is missing or invalid. Unknown must not be treated as Neutral or as permission to pass a directional filter.

### 5.5 Freshness status — separate domain

STALE is a consumer-freshness result, not a directional state. No numeric age threshold is established here; RP-06 owns the policy.

### 5.6 CONFLICTED

Two or more individually valid and available evidence paths produce incompatible structural conclusions for the same evaluated timeframe/snapshot, and the approved resolution policy cannot select one deterministically.

A conflict between H1 and H4 is cross-timeframe disagreement and MUST NOT be represented as an intra-timeframe H1 or H4 CONFLICTED state. RP-03 defines H1 as the primary Model C direction gate and H4 as secondary context only.

### 5.7 INVALIDATED — separate lifecycle domain

INVALIDATED is a record-lifecycle result, not a directional state. A verified source correction appends an invalidation/supersession record; the original snapshot remains immutable. A later opposite-direction break is not invalidation. Propagation is governed by RP-06.

## 6. Snapshot Evaluation and Temporal Integrity

Every evaluation must use an explicit point-in-time cutoff.

Required temporal fields:
- `as_of_time`: the logical market-data cutoff represented by the snapshot.
- `availability_time`: the earliest time at which the complete snapshot and all evidence it references were actually available to the system.
- Source candle open and close times.
- Swing pivot, confirmation and availability times.
- Structural-break candle close and availability times.

Invariants:
1. Every source candle must be closed by the evaluation cutoff.
2. Every source swing and break event must have availability_time <= the snapshot's as_of_time.
3. Snapshot availability_time must be no earlier than the latest availability_time of any referenced dependency.
4. A pivot's pivot_time must never be substituted for its confirmation_time or availability_time.
5. A snapshot must not be backdated to the time of a swing pivot or break candle if its evidence became available later.
6. A late-arriving HTF candle, swing or break may affect only evaluations at or after its actual availability; it must not retroactively qualify an earlier LTF signal.
7. Replay using identical point-in-time inputs, contract versions and configuration must produce identical snapshot identity and state.
8. Timestamps persisted in event records are UTC with source timezone/calendar provenance retained where required.

If an HTF bar is closed according to its nominal interval but its data is not yet available, it is not consumable. Bar close and data availability are separate facts.

## 7. H1/H4 Snapshot Relationship

H1 and H4 StructuralTransitionSnapshots and HTFBias projections are independently computed, versioned and persisted. Neither timeframe borrows swings, breaks or transition state from the other.

Consumers declare timeframe role explicitly: H1 is the mandatory primary directional gate for Model C1/C2; H4 is secondary descriptive context only and does not replace missing H1, override H1 or veto an otherwise eligible H1 direction by default. H1/H4 disagreement is cross-timeframe context, not same-timeframe CONFLICTED. No majority vote, weighted score, synthetic multi-timeframe Swing sequence or automatic H4 veto is baseline. Any future H4 confirmation/veto rule requires a new versioned consumer policy and empirical evaluation.

## 8. Model Qualification Boundaries

The following boundaries preserve existing model definitions:

- Model A: HTF bias is not a mandatory qualification input.
- Model B: HTF bias is not a mandatory qualification input.
- Model C1: requires a valid, available H1 StructuralTransition projection aligned with setup direction, in addition to Model B evidence, Displacement and FVG. MSS is optional.
- Model C2: requires all C1 evidence plus qualifying MSS.
- H4 is context only and does not veto H1 by default.
- NEUTRAL, UNKNOWN and CONFLICTED do not satisfy directional alignment. Freshness/lifecycle ineligibility separately blocks use.
- A missing H1 snapshot must not be silently replaced by H4.
- A late HTF update must not retroactively change a previously recorded qualification decision. A new evaluation may be created with a new evaluation time and evidence set.

A ModelQualification record must reference the exact immutable HTF snapshot used. It must not merely store a free-text direction or a pointer to a mutable "current bias" value.

## 9. MSS Relationship

Market Structure Shift (MSS) remains a separate event/qualification concept from the persistent HTF bias snapshot.

MSS is the semantic role of a strict closed-bar break of the exact active Protected Level against the current canonical Structural Transition direction. A break of a non-protected opposite Swing is counter-directional evidence only; it is not MSS.

An MSS candidate becomes accepted only when RP-04 opposite protection completeness passes and the canonical opposite-direction transition is accepted. A pending candidate cannot satisfy Model C2. Wick-only crossing, equality, unavailable source evidence and non-active/superseded protection do not qualify.

Displacement is not an MSS predicate; it remains a separate Model C feature. One source break may support both the accepted H1 transition/bias update and its MSS role, but it is counted once as source evidence.

C1 may qualify without MSS. C2 requires an accepted, direction-matched H1 MSS role linked to the exact accepted H1 transition and bias snapshot. H4 cannot substitute. Freshness/expiry remains RP-06.

## 10. Snapshot Identity, Immutability and Provenance

A bias snapshot is immutable and versioned. A changed source set, evaluation cutoff, policy, contract version or resulting state creates a new snapshot identity.

At minimum, a production snapshot should retain:
- snapshot_id
- symbol
- timeframe (H1 or H4)
- state
- as_of_time
- availability_time
- method = CONFIRMED_MARKET_STRUCTURE
- source swing ID(s)
- source structural-break event ID(s)
- source candle ID(s), including break candle
- source data provider/source ID and content hash or equivalent provenance
- Swing Confirmation Contract version
- HTF Structural Bias Contract version
- timeframe/calendar definition version
- evaluation/configuration hash
- reason codes and any unresolved/conflict references

The existing JSON Schema currently exposes only a subset of these fields. Schema extension is a follow-up task and must preserve compatibility deliberately; this document does not silently alter the schema.

Corrections must append correction/supersession/invalidation records with provenance. They must not rewrite historical snapshots or previously recorded ModelQualification decisions.

## 11. Failure and Rejection Behavior

The evaluator must fail closed for directional qualification when:
- required history is insufficient;
- source candles are missing, duplicated, out of order, unclosed or invalid;
- a referenced swing is not confirmed or not yet available;
- a break uses a wick rather than a closed-bar Close;
- required source provenance cannot be resolved;
- evaluation inputs contain incompatible symbol/timeframe identities;
- a dependency version is unknown or unsupported.

The result must preserve a machine-readable reason code. It must distinguish a valid NEUTRAL result from UNKNOWN caused by insufficient or invalid evidence.

No fallback to the last known directional state is permitted unless an explicit, approved stale-state policy defines it. No automatic H4 fallback for missing H1 is permitted in this version.

## 12. Required Deterministic Test Families

After the blocking decisions in Section 14 are resolved, the reference model must cover:

1. Bullish close strictly above an eligible confirmed SwingHigh.
2. Bearish close strictly below an eligible confirmed SwingLow.
3. Equality at the swing price is not a break.
4. Wick-only crossing is not a break.
5. Unclosed break candle is rejected.
6. Unconfirmed swing is rejected.
7. Swing confirmation and availability timestamps are enforced independently of pivot time.
8. Missing, duplicate, out-of-order and mixed-timeframe source candles are rejected.
9. Insufficient history produces UNKNOWN, not NEUTRAL.
10. Observable structure without directional conclusion produces NEUTRAL according to the approved rule.
11. Staleness boundary tests at threshold-1, threshold and threshold+1 after freshness policy approval.
12. Conflicting same-timeframe evidence produces the approved deterministic result.
13. H1 and H4 snapshots remain independently identifiable.
14. Missing H1 does not silently fall back to H4.
15. H1/H4 disagreement follows only the approved aggregation policy.
16. Late-arriving HTF evidence cannot change an earlier point-in-time qualification.
17. Identical replay inputs produce identical snapshot identity and state.
18. Snapshot availability is no earlier than every dependency availability.
19. Source correction appends a new audit record without mutating old snapshots.
20. Model A/B qualification does not require HTF bias.
21. Model C1 rejects non-aligned or non-directional bias states.
22. Model C2 requires a qualifying MSS event.
23. MSS wick-only and equality boundaries are rejected.
24. MSS and bias-break event deduplication follows the approved identity/lineage policy.
25. Every failure path emits a stable machine-readable reason code.

## 13. Acceptance Gates

This contract may advance only when all applicable gates are evidenced:

- G1: Swing Confirmation Contract D1-D4 are resolved and approved, or the dependency is explicitly versioned with approved behavior.
- G2: Relevant swing-selection and structural-break semantics are approved.
- G3: H1/H4 relationship and Model C alignment policy are approved.
- G4: Freshness and invalidation lifecycle policies are approved.
- G5: Event schema and invariants are updated to represent required immutable evidence and temporal fields.
- G6: Reference model implementation and deterministic positive/negative/boundary tests are added.
- G7: Point-in-time replay and late-data no-retroactivity tests pass.
- G8: Schema validation and semantic validation produce inspectable reports.
- G9: Delegated technical decisions are recorded with evidence and rationale; independent review and owner-controlled release/live authorization remain separate gates.

Until then:
- Contract status: DECIDED SPECIFICATION BASELINE FOR RP-02/RP-03; RP-04/RP-05/RP-06 dependencies and implementation gates remain.
- No production HTF bias implementation is authorized by this document.
- No test is considered executed or passed based solely on authored test definitions.

## 14. Blocking Decisions

The following decisions remain OPEN and require explicit resolution:

- D1 — Swing selection: RESOLVED BY RP-02. Raw break reference uses newest eligible confirmed Swing by pivot-candle market time, subject to point-in-time confirmation/availability and exact stream identity. Protected-level selection remains separate under RP-04.
- D2 — Break lifecycle: selector-facing semantics DECIDED BY RP-02; full purpose/epoch-scoped consumption and no time/retest/reclaim re-arm DECIDED BY RP-05. Event serialization is RP-07; correction propagation is RP-06.
- D3 — Direction transition: RESOLVED BY RP-03/RP-04; Structural Transition is sole authority and reversal requires exact active Protected Level break plus RP-04 protection-completeness acceptance.
- D4 — Same-timeframe conflict: RESOLVED BY RP-03. Canonical bar-sequence/event-time ordering; same-candle opposing OHLC breaks -> CONFLICTED; no arrival-order or candle-shape inference; tick ordering deferred.
- D5 — Freshness: DEFERRED TO RP-06; no arbitrary age threshold.
- D6 — Invalidation: DEFERRED TO RP-06; append-only correction/invalidation dependency closure.
- D7 — H1/H4 relationship: RESOLVED BY RP-03. H1 mandatory primary Model C1/C2 gate; H4 secondary context only; no H4 fallback, override or veto by default; disagreement is cross-timeframe context.
- D8 — MSS identity: RESOLVED BY RP-05; accepted MSS role, H1 C2 gate and shared-source evidence deduplication.
- D9 — Structural initialization: RESOLVED BY RP-04; observability, non-circular initialization and protection completeness.

No implementation may resolve these decisions by undocumented defaults.

## 15. Status and Next Work

Current status:
- Contract document: DECIDED SPECIFICATION BASELINE FOR RP-02/RP-03; RP-04/RP-05/RP-06 dependencies and implementation gates remain.
- RP-01 Swing dependency: DECIDED / SPECIFICATION INTEGRATED.
- RP-02 HTF D1 and selector-facing D2: DECIDED / SPECIFICATION INTEGRATED.
- Remaining design review: NOT_COMPLETED.
- Independent review: NOT_COMPLETED.
- Schema implementation: DEFERRED TO RP-07.
- Reference-model implementation: NOT_STARTED.
- Local test execution: NOT_EXECUTED.

Next work packages:
1. RP-03 — Directional State Authority, transition ordering and H1/H4 projection.
2. RP-04 — Protected Structure and Initialization.
3. RP-05 — Continuation, BOS/MSS roles and full consumption lifecycle.
4. RP-06 — Freshness, correction and replay lifecycle.
5. RP-07 — Schema/invariant design, followed by RP-08 reference model and tests.


## 16. RP-02 source-selection integration

The raw source Swing for the strict break predicate MUST be supplied by the RP-02 versioned selector. This resolves HTF D1's raw-reference selection question only. It does not resolve protected-level selection, continuation-level selection, directional transition, MSS-specific selection, H1/H4 aggregation or initialization. Consumption applies only to `STRUCTURAL_BREAK_REFERENCE`; full lifecycle representation remains deferred.


## 17. RP-03 directional authority and projection

Decision record: `docs/04_SCHEMAS/RP03_DIRECTIONAL_AUTHORITY_DECISIONS.md` (QF-CISD-RP03-DIRECTIONAL-AUTHORITY-001 v1.0.0). HTF Bias is a projection of the exact same-symbol/timeframe StructuralTransitionSnapshot; it has no independent directional engine. H1 and H4 remain independent. H1 is the mandatory Model C1/C2 directional gate. H4 is secondary context and does not replace, override or veto H1 by default. Cross-timeframe disagreement is context, not same-timeframe CONFLICTED. STALE/INVALIDATED are separate freshness/lifecycle domains, not directional states. Same-candle opposing OHLC events are CONFLICTED; no intrabar order is inferred.


## 9. RP-04 normative HTF projection boundary

RP-04 decision record: docs/04_SCHEMAS/RP04_PROTECTED_STRUCTURE_INITIALIZATION_DECISIONS.md.

HTF Bias MUST continue to project the exact immutable StructuralTransitionSnapshot under RP-03. It MUST NOT run a second Protected Level selector or independently infer initialization/protection completeness from raw Swing/Break records. The referenced StructuralTransitionSnapshot is the authority for direction and active protection identity. If that snapshot is UNKNOWN, NEUTRAL or CONFLICTED, HTF Bias cannot manufacture BULLISH/BEARISH. Consumer eligibility/freshness remains separately typed and is governed by RP-06. No JSON Schema change is made here.


## 18. RP-05 normative MSS and Model C integration

Decision record: docs/04_SCHEMAS/RP05_CONTINUATION_BOS_MSS_CONSUMPTION_DECISIONS.md (QF-CISD-RP05-CONTINUATION-ROLES-CONSUMPTION-001 v1.0.0).

MSS is the semantic role of a strict closed-bar break of the exact active Protected Level against the current canonical Structural Transition direction. A break of a non-protected opposite Swing is counter-directional evidence only. MSS is not inferred from a generic raw break.

An MSS candidate becomes accepted only when RP-04 opposite protection completeness passes and the canonical opposite-direction transition is accepted. A pending candidate does not qualify Model C2. Displacement/FVG remain independent Model C conditions; displacement is not embedded in the MSS predicate.

A single source break may update the H1 StructuralTransitionSnapshot and support an MSS role, provided both role predicates pass and the role references the exact source break and prior/accepted snapshots. The source break is counted once for evidence-independence/statistical aggregation; MSS is a categorical gate, not a second vote.

Model C1: MSS optional.
Model C2: requires an accepted MSS role matching setup direction, from the H1 canonical stream and linked to the exact accepted transition/snapshot used by the H1 bias gate. H4 remains secondary context and cannot substitute.

RP05 resolves HTF D8 within this scope. RP-06 owns freshness/expiry/correction lifecycle; RP-07 owns schema/invariant representation.


## 19. RP-06 freshness, lifecycle and consumer eligibility

Normative decision source: `docs/04_SCHEMAS/RP06_LIFECYCLE_FRESHNESS_CORRECTION_REPLAY_DECISIONS.md` v1.0.0.

HTF Bias remains an immutable projection of the exact StructuralTransitionSnapshot. Direction and freshness/lifecycle/eligibility are independent. A STALE or SUPERSEDED projection does not create a new directional state; INVALIDATED requires a verified correction/integrity cause and exact dependency lineage.

No universal freshness TTL is approved. H1 bias eligibility is evaluated at the Model C qualification cutoff under a versioned policy. If required freshness is UNKNOWN, STALE or invalidated in the active lineage, Model C1 and C2 are ineligible/pending according to whether the missing dependency can still be resolved. H4 remains secondary context and cannot replace or veto H1 by default.

Model C2 additionally requires the exact accepted H1 MSS role already specified by RP-05; if that required MSS dependency is stale, unknown or invalidated, C2 is ineligible. C1 does not acquire a mandatory MSS requirement. Model A/B do not acquire a new HTF gate from RP-06.

Corrections propagate only through explicit dependencies. Preserve as-known HTF snapshots and qualifications; corrected replay uses a distinct dataset lineage. Late H1/H4 data cannot retroactively qualify an earlier cutoff.

## 20. RP-06 reconciliation

RP-06 D1-D9 are DECIDED. Numeric freshness thresholds and provider-specific correction trust remain deferred. JSON Schema/invariants remain RP-07; reference model/tests remain RP-08.
