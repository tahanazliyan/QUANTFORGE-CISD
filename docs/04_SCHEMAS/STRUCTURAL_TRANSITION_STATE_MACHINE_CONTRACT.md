# Structural Transition State Machine Contract

- Contract ID: QF-CISD-STRUCTURAL-TRANSITION-001
- Version: 0.5.0
- Status: DECIDED BASELINE / RP-01 THROUGH RP-06 INTEGRATED / IMPLEMENTATION PENDING
- Branch: assistant/direct-development
- Scope: deterministic, point-in-time structural state transitions for one symbol and one timeframe
- Dependencies:
  - `QF-CISD-SWING-001 v0.1.0` — PROPOSED / NOT_APPROVED
  - `QF-CISD-STRUCTURAL-BREAK-001 v0.1.0` — PROPOSED / NOT_APPROVED
  - `QF-CISD-MSTRUCT-LIFECYCLE-001 v0.1.0` — PROPOSED / NOT_APPROVED
  - `QF-CISD-HTF-BIAS-001 v0.1.0` — PROPOSED / NOT_APPROVED
- Related:
  - `docs/04_SCHEMAS/SWING_CONFIRMATION_CONTRACT.md`
  - `docs/04_SCHEMAS/SWING_CONFIRMATION_DECISION_PROPOSALS.md`
  - `docs/04_SCHEMAS/STRUCTURAL_BREAK_EVENT_CONTRACT.md`
  - `docs/04_SCHEMAS/HTF_STRUCTURAL_BIAS_CONTRACT.md`
  - `docs/04_SCHEMAS/HTF_STRUCTURAL_BIAS_DECISION_PROPOSALS.md`
  - `docs/04_SCHEMAS/MARKET_STRUCTURE_EVENT_LIFECYCLE_CONTRACT.md`
  - `docs/04_SCHEMAS/CISD_EVENT_INVARIANTS.md`
  - `docs/08_VALIDATION/CISD_REFERENCE_MODEL_COVERAGE_MATRIX.md`

## 1. Purpose

Define a deterministic state machine that consumes confirmed swings and eligible structural-break events and produces versioned structural-state snapshots and append-only transition records.

The state machine must make explicit:
- when a timeframe has no reliable directional conclusion;
- how a directional state is initialized;
- which structural level is protected;
- what constitutes continuation versus an opposing structural transition;
- how BOS and MSS relate to, but remain distinct from, raw break evidence;
- how repeated, contradictory, late-arriving or corrected evidence is handled.

The output is structural context only. It is not a CISD event, setup qualification, trade signal, risk authorization, or execution instruction.

## 2. Non-Goals and Separation of Responsibilities

This contract does not:
- redefine Swing pivot geometry or approve Swing decisions D1-D4;
- independently select a Swing for a StructuralBreakEvent;
- change the strict closed-bar break predicates in the Structural Break Event Contract;
- define liquidity sweeps, CISD, displacement, FVG, entries, exits or risk;
- combine H1 and H4 into one synthetic swing sequence;
- authorize production implementation while dependencies remain unapproved.

Responsibilities remain separated:
1. Swing Confirmation produces confirmed, time-available pivot evidence.
2. Structural Break evaluation tests a supplied eligible level against a closed candle.
3. Structural Transition evaluates the ordered relationship among confirmed swings and break events.
4. HTF Bias derives a timeframe-specific context snapshot from approved structural state.
5. MSS is a separately identifiable event/qualification role; it must not be silently equated with every break or transition.

## 3. State Machine Scope and Identity

A state machine instance is scoped to exactly one:
- symbol;
- timeframe;
- structural-policy version;
- source dataset/revision context;
- state-machine contract version.

H1 and H4 maintain independent instances. M15 and M5 instances, if later enabled, are also independent. Events from different timeframes must never be merged into one pivot sequence.

A state snapshot must be immutable. Any change in source evidence, evaluation cutoff, policy version, contract version or resulting state creates a new snapshot identity.

Minimum snapshot identity inputs:
- symbol and timeframe;
- evaluation cutoff and availability time;
- current directional state;
- controlling transition ID, if any;
- active protected-high and protected-low references, if any;
- latest eligible swing IDs by type;
- source break-event IDs;
- policy/configuration hash;
- source dataset/revision identity.

## 4. Required Vocabulary

### 4.1 Confirmed Swing

A SwingHigh or SwingLow that satisfies the approved Swing Confirmation Contract and whose confirmation and availability times are no later than the state-machine evaluation cutoff.

A pivot's market occurrence time is not its knowledge/availability time.

### 4.2 Structural Level

A price level with an explicit source identity, such as a confirmed SwingHigh or SwingLow. The state machine must not invent a level from an unconfirmed pivot, wick, arbitrary candle, or undocumented visual interpretation.

### 4.3 Structural Break

A distinct immutable event produced under the Structural Break Event Contract. The state machine consumes the exact source swing/level ID and break-event ID; it must not recompute the break predicate using a different hidden rule.

### 4.4 Protected High / Protected Low

A confirmed structural swing designated by a versioned transition policy as the level whose qualifying violation would challenge or reverse the currently controlling directional structure.

A protected level is not simply:
- the latest visible swing by default;
- every swing that has not yet been crossed;
- a liquidity level;
- a CISD Origin;
- a level selected retrospectively because it makes a chart pattern look coherent.

Protected status must be explicit, source-linked, time-bounded by the state snapshot, and changed only by a recorded transition or approved lifecycle event.

### 4.5 Higher High / Higher Low / Lower High / Lower Low

These are relational labels, not standalone trend declarations:
- Higher High (HH): a confirmed SwingHigh whose price is strictly greater than the preceding eligible confirmed SwingHigh in the same timeframe stream.
- Lower High (LH): strictly lower than that preceding eligible confirmed SwingHigh.
- Higher Low (HL): a confirmed SwingLow strictly greater than the preceding eligible confirmed SwingLow.
- Lower Low (LL): strictly lower than that preceding eligible confirmed SwingLow.
- Equal-price pivots do not qualify as HH/HL/LH/LL under these strict relational labels.

The comparison uses symbol tick-size normalization. If there is no preceding eligible pivot of the same type, the label is UNCLASSIFIED. A pivot label alone does not confirm BOS, MSS, or a directional state.

### 4.6 Continuation and Reversal

- Continuation: a qualifying same-direction structural break under the active policy that extends the controlling directional structure without changing its direction.
- Reversal transition: a qualifying opposing break of the currently protected structural level, under the active policy, that changes the controlling direction.
- Counter-directional break: an observed opposing break that does not meet the approved protected-level reversal predicate. It must be retained as evidence and must not automatically reverse the state.

## 5. State Enumeration

The RP-03 DECIDED structural directional state set is:

- `UNKNOWN`: insufficient or unreliable evidence to initialize a valid structural state.
- `NEUTRAL`: sufficient valid and observable structure exists, but no controlling direction is established under the approved initialization/transition policy.
- `BULLISH`: a valid bullish controlling transition exists and no unresolved same-timeframe conflict prevents that conclusion.
- `BEARISH`: a valid bearish controlling transition exists and no unresolved same-timeframe conflict prevents that conclusion.
- `CONFLICTED`: individually valid evidence cannot be ordered or reconciled under the approved policy.
STALE, INVALIDATED, SUPERSEDED and consumer eligibility are separate lifecycle/freshness domains, not directional values. Exact schema representation is deferred to RP-07; freshness/correction rules are RP-06.

UNKNOWN and NEUTRAL are not interchangeable:
- UNKNOWN is an evidence sufficiency/integrity condition.
- NEUTRAL is a valid structural conclusion.

Freshness and invalidation are not directional values. A later opposite break does not by itself invalidate historical evidence.

This is the normative RP-03 structural-direction domain. HTF Bias projects the exact StructuralTransitionSnapshot; JSON Schema representation/migration is deferred to RP-07.

## 6. Proposed Protected-Level Construction

The following baseline is proposed for review, not approved:

### 6.1 Bullish Control

When a bullish controlling transition is established by a qualifying close above an eligible confirmed SwingHigh:
- record the exact broken SwingHigh and StructuralBreakEvent;
- designate the latest eligible confirmed SwingLow available before the break candle as the candidate Protected Low;
- retain the source Swing ID and its availability time;
- do not choose a SwingLow that became available only after the break evaluation cutoff.

The candidate Protected Low becomes active only if the approved policy confirms that the source selection is valid. If no eligible confirmed SwingLow exists, the state cannot claim a fully initialized protected structure; return UNKNOWN or a separately approved incomplete-structure state rather than fabricate a level.

### 6.2 Bearish Control

Symmetrically, when a bearish controlling transition is established by a qualifying close below an eligible confirmed SwingLow:
- record the exact broken SwingLow and StructuralBreakEvent;
- designate the latest eligible confirmed SwingHigh available before the break candle as the candidate Protected High;
- retain its exact source identity and availability time;
- reject any swing unavailable at the break evaluation cutoff.

### 6.3 Protection Is Not Retroactive

A newly confirmed swing must not be retroactively treated as protected in an earlier snapshot. A late-arriving swing can affect only snapshots at or after its actual availability time.

### 6.4 Unresolved Selection Dependency

“Latest eligible confirmed opposite-side swing before the break” is a candidate selection rule, not an approved strategy decision. The final protected-level selection may require sequence qualification, minimum separation, a prior structural leg, or another explicit rule. The state machine must accept the selected source ID from a versioned policy and must not silently choose among alternatives.

## 7. Proposed Transition Semantics

Transition authority and ordering semantics below are governed by RP-03. Exact protected-level selection/initialization remains RP-04; continuation/BOS mechanics remain RP-05.

### 7.1 Initialization

- Before sufficient valid swing and break evidence exists: `UNKNOWN`.
- Valid structure with no approved controlling break: `NEUTRAL`.
- A first bullish or bearish break may initialize a directional state only when the approved initialization policy confirms its source swing, selection, ordering and protected-level prerequisites.
- A single isolated HH, HL, LH or LL does not initialize direction by itself.

### 7.2 Bullish State

While state is `BULLISH`:
- a qualifying same-direction continuation break may extend the bullish structural leg;
- the prior transition remains immutable;
- protected-low replacement is allowed only under an explicit, approved continuation rule;
- a break below a non-protected SwingLow is recorded as counter-directional evidence and does not automatically reverse the state;
- a qualifying break below the active Protected Low is a candidate bearish reversal/MSS transition;
- opposing same-timeframe breaks attributed to the same OHLC candle have no inferable intrabar order and produce `CONFLICTED`; baseline MUST NOT invent order. Tick ordering is disabled pending a separate policy.

### 7.3 Bearish State

While state is `BEARISH`:
- a qualifying same-direction continuation break may extend the bearish structural leg;
- the prior transition remains immutable;
- protected-high replacement is allowed only under an explicit, approved continuation rule;
- a break above a non-protected SwingHigh is recorded as counter-directional evidence and does not automatically reverse the state;
- a qualifying break above the active Protected High is a candidate bullish reversal/MSS transition;
- opposing same-timeframe breaks attributed to the same OHLC candle have no inferable intrabar order and produce `CONFLICTED`; baseline MUST NOT invent order. Tick ordering is disabled pending a separate policy.

### 7.4 Neutral State

A `NEUTRAL` state may transition to BULLISH or BEARISH only after a qualifying, available, policy-selected structural break satisfies the initialization prerequisites.

Neutral must not be used merely because:
- data is missing;
- the required swing is unconfirmed;
- the event is not yet available;
- the source lineage is broken;
- two valid events conflict.

Those conditions map to UNKNOWN or CONFLICTED as appropriate. Source-record invalidation is a separate lifecycle result, not a structural direction.

### 7.5 Unknown, Stale and Invalidated

- UNKNOWN may become NEUTRAL or directional only after sufficient valid evidence becomes available; the earlier snapshot is preserved.
- Freshness and source invalidation do not change the historical directional value. They produce separate typed freshness/lifecycle/eligibility results under RP-06.
- A later opposite break is not a source invalidation.
- A late event cannot rewrite an earlier as-known state.

## 8. BOS and MSS Relationship

The following terminology is proposed to keep event roles separate:

### 8.1 Break of Structure (BOS)

A BOS is a structural-break role associated with continuation in the currently controlling direction, under an approved state and level-selection policy.

Examples:
- BULLISH state plus qualifying bullish continuation break → candidate bullish BOS.
- BEARISH state plus qualifying bearish continuation break → candidate bearish BOS.

A raw StructuralBreakEvent is not automatically BOS. The state machine must prove the continuation relationship and reference the controlling state snapshot.

### 8.2 Market Structure Shift (MSS)

An MSS is a structural-break role associated with a qualifying break of the active protected level against the currently controlling direction.

Examples:
- BULLISH state plus qualifying close below active Protected Low → candidate bearish MSS.
- BEARISH state plus qualifying close above active Protected High → candidate bullish MSS.

An MSS candidate does not become valid merely because price breaks the latest opposite-side swing. It must reference the exact protected-level policy and controlling state snapshot.

### 8.3 Identity and Double-Counting

StructuralBreakEvent, BOS role, MSS role, transition event and HTF bias snapshot are distinct record roles. They may share a source break through explicit lineage, but:
- each role must have its own identity or role-link identity;
- shared source evidence must be counted once in evidence aggregation;
- a single break cannot be treated as two independent confirmations merely because it is linked to both a bias update and MSS;
- C1/C2 model qualification must consume the exact approved MSS role and not infer MSS from a generic break.

### 8.4 Scope Caution

The definitions above are proposed operational semantics for QUANTFORGE. They are not asserted as a universal or official ICT definition.

## 9. HH/HL/LH/LL Sequence Interpretation

The state machine may expose swing-sequence descriptors for audit and research:
- bullish-looking sequence: HH followed by HL;
- bearish-looking sequence: LL followed by LH.

These descriptors are contextual evidence only. They do not independently authorize a state transition because:
1. pivots are confirmed with delay;
2. availability can be later than pivot time;
3. a sequence may be incomplete;
4. the relevant protected level may differ from the latest pivot;
5. a structural break requires its own closed-bar predicate and source identity.

A sequence descriptor must identify the exact ordered swing IDs and the evaluation cutoff. It must not use a pivot that was not available at that cutoff.

## 10. Repeated, Opposing and Overlapping Breaks

- Reprocessing identical source inputs and policy versions must be idempotent.
- A repeated close beyond an already consumed source level must not create duplicate independent transition evidence.
- Same-direction subsequent breaks may create new continuation evidence only if the approved re-arm/level-consumption policy permits it.
- A later opposite break does not rewrite or erase an earlier transition.
- An opposite break of a non-protected level is retained as counter-directional evidence.
- A qualifying protected-level break may create a new transition linked to the previous state snapshot.
- Multiple valid but unordered opposing breaks produce CONFLICTED or an explicit unresolved result; do not sort them by arbitrary processing order.
- OHLC data cannot establish the intrabar order of two extremes within one candle. Ordered tick evidence may be considered only under a separately approved policy.

## 11. Temporal, Availability and Lineage Invariants

1. Every source Swing must be confirmed and available by the evaluation cutoff.
2. Every StructuralBreakEvent must be confirmed and available by the evaluation cutoff.
3. The break candle must be closed and belong to the state-machine symbol/timeframe.
4. The source level and source Swing IDs must resolve exactly.
5. Protected-level designation must reference the snapshot and policy that established it.
6. Snapshot availability must be no earlier than the latest availability of every dependency.
7. Event time, confirmation time, availability time and recorded time remain distinct.
8. A late-arriving event cannot alter an earlier as-known snapshot or qualification.
9. A source correction creates append-only invalidation/supersession lineage; it does not mutate prior state records.
10. State transitions must form an auditable, acyclic predecessor chain.
11. Repeated evaluation with identical point-in-time inputs and versions must produce identical state and transition identities.
12. All timestamps persisted for evaluation are UTC with source calendar/timezone provenance retained.
13. Tick-size normalization governs strict price comparisons.
14. H1/H4 or other timeframe evidence must not be mixed into one state instance.
15. A structural transition is not trade authorization.

## 12. Proposed Transition Table

| Current state | Evidence | Candidate next state | Notes |
|---|---|---|---|
| UNKNOWN | Insufficient/invalid source | UNKNOWN | Preserve reason codes |
| UNKNOWN | Sufficient valid structure, no controlling break | NEUTRAL | Requires initialization policy |
| NEUTRAL | Approved bullish initialization break | BULLISH | Protected Low prerequisite |
| NEUTRAL | Approved bearish initialization break | BEARISH | Protected High prerequisite |
| BULLISH | Approved bullish continuation break | BULLISH | Candidate BOS; policy controls protection update |
| BULLISH | Break below non-protected low | BULLISH | Record counter-directional evidence |
| BULLISH | Approved break below Protected Low | BEARISH | Candidate bearish MSS/reversal |
| BEARISH | Approved bearish continuation break | BEARISH | Candidate BOS; policy controls protection update |
| BEARISH | Break above non-protected high | BEARISH | Record counter-directional evidence |
| BEARISH | Approved break above Protected High | BULLISH | Candidate bullish MSS/reversal |
| Any directional | Unresolved opposing evidence | CONFLICTED | Fail closed |
| Any valid state | Approved freshness threshold exceeded | Structural state unchanged | Separate freshness/consumer-eligibility result |
| Any state | Verified source correction invalidates dependency | Structural direction not reinterpreted | Append-only lifecycle invalidation/supersession |

This table expresses the RP-03 authority baseline. Rows involving initialization, protected-level acceptance, continuation or source correction remain gated by RP-04/RP-05/RP-06.

## 13. Stable Reason-Code Candidates

The following codes are proposed; they are not registered in JSON Schema:
- `STRUCTURE_HISTORY_INSUFFICIENT`
- `STRUCTURE_SOURCE_UNAVAILABLE`
- `STRUCTURE_SOURCE_INVALID`
- `STRUCTURE_SWING_UNCONFIRMED`
- `STRUCTURE_LEVEL_SELECTION_UNAPPROVED`
- `PROTECTED_LEVEL_MISSING`
- `PROTECTED_LEVEL_SOURCE_INVALID`
- `PROTECTED_LEVEL_NOT_AVAILABLE_AT_CUTOFF`
- `BREAK_SOURCE_MISSING`
- `BREAK_SOURCE_ALREADY_CONSUMED`
- `CONTINUATION_POLICY_UNAPPROVED`
- `REVERSAL_POLICY_UNAPPROVED`
- `INITIALIZATION_POLICY_UNAPPROVED`
- `AMBIGUOUS_TRANSITION_ORDER`
- `DUAL_DIRECTION_CONFLICT`
- `DUPLICATE_TRANSITION`
- `DEPENDENCY_LINEAGE_INCOMPLETE`
- `SOURCE_CORRECTION_PENDING`
- `STRUCTURAL_STATE_STALE`
- `STRUCTURAL_STATE_INVALIDATED`

## 14. Required Deterministic Test Families

After prerequisite decisions are approved, implement tests for:

### State initialization
- No swings/history → UNKNOWN.
- Valid observable structure with no controlling break → NEUTRAL.
- First bullish/bearish initialization uses only available confirmed evidence.
- Missing protected-side swing blocks directional initialization if required by policy.
- HH/HL/LH/LL labels are strict, tick-normalized and independently tested.

### Protected levels
- Bullish transition selects only an eligible pre-break confirmed SwingLow under the approved policy.
- Bearish transition selects only an eligible pre-break confirmed SwingHigh.
- Late-arriving swing cannot become retroactively protected.
- Protected level remains unchanged until a permitted transition changes it.
- A newer unqualified pivot does not silently replace protection.

### Continuation and reversal
- Same-direction continuation produces candidate BOS only under the approved policy.
- Opposite break of non-protected level does not reverse the state.
- Protected-level break produces candidate MSS/reversal only when all prerequisites are met.
- One-tick beyond, equality and one-tick inside boundaries.
- Wick-only and unclosed-bar rejection.
- Directional state transition preserves prior immutable snapshot.

### Repeated/conflicting evidence
- Replayed break does not duplicate transition.
- Consumed level cannot be reused without approved re-arm.
- Multiple same-direction breaks follow deterministic ordering.
- Same-candle dual-side or unordered opposing breaks do not invent order.
- H1/H4 streams remain independent.

### Temporal integrity and correction
- Source swing and break availability enforced independently of pivot/event time.
- Snapshot availability is no earlier than all dependencies.
- Late evidence cannot change an earlier as-known state.
- Correction invalidates only true descendants through lineage.
- Corrected-data replay is distinct from as-known replay.
- Deterministic identity under identical source and policy versions.

### HTF/MSS integration
- HTF bias consumes exact state snapshot references.
- MSS role is distinct from generic StructuralBreakEvent.
- Shared break source is not double-counted.
- C1 does not require MSS; C2 requires approved MSS evidence.
- Unknown, Neutral, Stale, Conflicted and Invalidated remain distinct.

## 15. Blocking Decisions

The following remain unresolved dependencies; technical decisions are owned by their assigned RP packages:

- ST-D1 — Protected-level selection: DEFERRED TO RP-04.
- ST-D2 — Initialization/protection completeness: DEFERRED TO RP-04.
- ST-D3 — Continuation/BOS and protection update: DEFERRED TO RP-05.
- ST-D4 — Reversal: RP-03 DECIDED the authority predicate (active Protected Level break); exact protected-level identity, initialization and acceptance gates remain DEFERRED TO RP-04. MSS role linkage remains RP-05.
- ST-D5 — Consumption/re-arm: DEFERRED TO RP-05/RP-06.
- ST-D6 — Counter-directional breaks: RESOLVED BY RP-03; non-protected opposite Swing breaks are evidence-only and do not reverse controlling direction.
- ST-D7 — Conflicts/order: PARTIALLY RESOLVED BY RP-03; canonical bar/event-time ordering and same-candle OHLC conflict decided; tick ordering deferred.
- ST-D8 — UNKNOWN/NEUTRAL minimum observability: DEFERRED TO RP-04.
- ST-D9 — Freshness: DEFERRED TO RP-06.
- ST-D10 — Invalidation/correction propagation: DEFERRED TO RP-06.
- ST-D11 — MSS identity/role linkage and evidence deduplication: DEFERRED TO RP-05.
- ST-D12 — HTF integration: RESOLVED BY RP-03; independent H1/H4 streams, H1 primary Model C gate and H4 secondary context.

RP-03 decisions are recorded in `docs/04_SCHEMAS/RP03_DIRECTIONAL_AUTHORITY_DECISIONS.md`. Remaining protected-level, initialization, continuation, freshness and correction dependencies are explicitly deferred.

## 16. Acceptance Gates and Status

Current status:
- Contract document: CREATED when committed.
- Cross-contract consistency review: AUTHOR SELF-REVIEW ONLY.
- RP-03 D1-D7: DECIDED / SPECIFICATION INTEGRATED.
- Independent review: NOT_COMPLETED.
- JSON Schema update: NOT_STARTED.
- Cross-field invariants update: NOT_STARTED.
- Reference-model implementation: NOT_IMPLEMENTED.
- Tests for this state machine: NOT_CREATED.
- Local Windows execution: NOT_EXECUTED.
- MQL5 implementation: NOT_STARTED.

Implementation may begin only after:
1. Swing and Structural Break dependency decisions are resolved and versioned.
2. RP-03 directional-authority decisions are integrated; RP-04/RP-05/RP-06 must resolve their assigned protected-level, initialization, continuation, role and lifecycle dependencies.
3. The lifecycle and HTF contracts are reconciled with the approved transition semantics.
4. Event schemas and cross-field invariants are updated.
5. A pure deterministic reference model and positive/negative/boundary tests are implemented.
6. Point-in-time, correction and no-lookahead replay tests pass with inspectable local evidence.
7. Independent review and owner-controlled merge/release/live authorization remain separate from delegated technical decision authority.

This contract is a DECIDED specification baseline for RP-01 through RP-03 scope, not an implemented or empirically validated state machine. Production implementation remains gated by RP-04 through RP-08 and owner-controlled release/live authorization.


## 16. RP-02 selector boundary

RP-02 resolves only the raw StructuralBreak reference. The Structural Transition state machine MUST consume the exact source Swing and StructuralBreakEvent IDs supplied by the approved raw break selector; it MUST NOT reinterpret or silently replace that reference. Protected High/Low selection remains governed by `protected_level_selection_policy` and is deferred to RP-04. Continuation/BOS level selection remains governed by `continuation_level_selection_policy` and is deferred to RP-05. RP-02 does not designate a protected swing, initialize a directional state, or change transition authority.


## 17. RP-03 normative authority integration

RP-03 decision record: `docs/04_SCHEMAS/RP03_DIRECTIONAL_AUTHORITY_DECISIONS.md` (QF-CISD-RP03-DIRECTIONAL-AUTHORITY-001 v1.0.0). Structural Transition is the sole per-symbol/timeframe directional authority. HTF Bias projects the exact immutable StructuralTransitionSnapshot. The directional domain is UNKNOWN/NEUTRAL/BULLISH/BEARISH/CONFLICTED; lifecycle, freshness and consumer eligibility are separate domains. Counter-directional breaks of non-protected swings do not reverse direction. Accepted reversal requires an active Protected Level break under RP-04 identity/acceptance gates. Same-candle opposing OHLC events are CONFLICTED; no intrabar order is inferred. H1 is the mandatory Model C1/C2 direction gate; H4 is secondary context and does not replace or veto H1 by default.


## 18. RP-04 normative protected structure and initialization integration

Decision record: docs/04_SCHEMAS/RP04_PROTECTED_STRUCTURE_INITIALIZATION_DECISIONS.md (QF-CISD-RP04-PROTECTED-STRUCTURE-001 v1.0.0).

RP04-D1 through RP04-D8 are DECIDED. A Protected Level is the confirmed opposite-side Swing anchoring the structural leg from which the exact controlling break was launched. It is selected only from the strict interval after the broken source Swing pivot candle and before the break candle, using the newest eligible pivot-time candidate with confirmation and availability no later than the evaluation cutoff.

For a bullish break, select SwingLow; for a bearish break, select SwingHigh. Candidate source lineage must match the exact symbol/timeframe/replay stream. Ambiguity, missing candidates, late availability or invalid source evidence fail closed. No fallback, visual ranking, ATR/body filter or raw/continuation selector reuse is permitted.

A directional state requires a complete active protection anchor: BULLISH -> one Protected Low; BEARISH -> one Protected High. A break without a complete anchor remains a pending protection evaluation and yields UNKNOWN, not an unprotected directional state. If an active Protected Level is broken but the opposite anchor is incomplete, the current evaluation becomes UNKNOWN while prior snapshots remain immutable. No new directional enum is introduced.

Initialization is non-circular: RP-02 supplies the exact raw break; RP-04 derives its anchor from the bounded pre-break interval; only then may the state machine publish a controlling direction.

Observability baseline: at least two distinct eligible confirmed SwingHighs and two distinct eligible confirmed SwingLows in a valid continuous source segment, all available by cutoff. With no accepted controlling transition this supports NEUTRAL; below the floor or with integrity blockers it remains UNKNOWN. The 2+2 floor is a deterministic conservative baseline, not an empirically calibrated optimum. No arbitrary age threshold is introduced; freshness remains RP-06.

Continuation-driven protection replacement, BOS/MSS roles and consumption/re-arm remain RP-05. Freshness/correction lifecycle remains RP-06. JSON Schema/invariants remain RP-07; reference model/tests remain RP-08.


## 19. RP-05 normative continuation, BOS, MSS and consumption integration

Decision record: docs/04_SCHEMAS/RP05_CONTINUATION_BOS_MSS_CONSUMPTION_DECISIONS.md (QF-CISD-RP05-CONTINUATION-ROLES-CONSUMPTION-001 v1.0.0).

RP05-D1 through RP05-D8 are DECIDED.

Continuation selector:
- Separate versioned continuation_level_selection_policy; never alias raw break-reference or protected-level selection.
- BULLISH selects a confirmed SwingHigh strictly after the latest accepted controlling/continuation break candle and strictly above the prior controlling bullish break-reference price.
- BEARISH selects a confirmed SwingLow strictly after the latest accepted controlling/continuation break candle and strictly below the prior controlling bearish break-reference price.
- Exact symbol/timeframe/source lineage, RP-01 integrity, confirmation and availability-by-cutoff are mandatory.
- Rank by pivot-candle market time; maximal-time identity ambiguity fails closed; consumed newest eligible candidate has no older-candidate fallback.
- The BOS source break must reference the exact selected continuation Swing ID.

BOS:
- Requires a same-direction active state, exact selected continuation level, strict closed-bar close-through, point-in-time eligibility and unused CONTINUATION_BOS purpose in the active state epoch.
- Emits one immutable BOS role linked to the source StructuralBreakEvent and prior snapshot.
- Appends a same-direction state snapshot; BOS does not reverse direction and is not MSS.

Protection after BOS:
- A bullish BOS may replace Protected Low only with a confirmed/available SwingLow strictly after the continuation SwingHigh pivot and before the BOS break candle, and strictly higher than the existing Protected Low.
- A bearish BOS mirrors this with a SwingHigh strictly lower than the existing Protected High.
- Newest eligible strengthening anchor wins; ambiguity blocks only the update. If no strengthening anchor exists, retain existing protection and record the reason. Ordinary continuation cannot weaken protection.

MSS:
- MSS is the role of a strict closed-bar break of the exact active Protected Level against the current direction.
- Non-protected opposite Swing breaks are counter-directional evidence, not MSS.
- MSS candidate becomes accepted only when RP-04 opposite protection completeness passes and the canonical opposite transition is accepted. Otherwise preserve candidate evidence, current evaluation is UNKNOWN/pending per RP-04, and Model C2 cannot consume it.
- Displacement is independent; it is not an MSS predicate. Model C's separate displacement/FVG gates remain unchanged.

Consumption:
- Append-only, immutable, purpose- and epoch-scoped.
- Baseline purposes: STRUCTURAL_BREAK_REFERENCE (RP-02), CONTINUATION_BOS, PROTECTED_LEVEL_REVERSAL.
- Accepted BOS consumes its exact continuation Swing once. Protected-level breach consumes the active protection epoch once even if reversal acceptance is pending.
- No time/retest/reclaim/candle-count re-arm. A new distinct eligible Swing identity is required.
- Duplicate replay is idempotent; one break candle selects at most one continuation level/BOS role; same-candle opposing OHLC evidence remains CONFLICTED under RP-03.
- Shared StructuralBreak/BOS/MSS/HTF transition lineage is counted once as source evidence.

Model C:
- C1 MSS optional.
- C2 requires an accepted MSS role matching setup direction, from the H1 canonical stream and linked to the exact accepted transition/snapshot used by the H1 bias gate.
- Pending MSS candidate, generic raw break or other-timeframe role does not qualify.
- H4 remains secondary context. MSS is a categorical gate, not an independent evidence vote. No arbitrary MSS recency window; freshness is RP-06.

RP-06 owns freshness, expiry and correction lifecycle. RP-07 owns schemas/invariants. RP-08 owns reference-model implementation and tests.


## 20. RP-05 historical blocking-item reconciliation

The earlier Section 15 blocking list is retained as a historical snapshot. The following statuses supersede its RP-05 deferrals:
- ST-D3 continuation/BOS and protection update: RESOLVED BY RP-05.
- ST-D5 purpose-scoped consumption/re-arm semantics: RESOLVED BY RP-05; correction propagation remains RP-06 and serialization RP-07.
- ST-D11 MSS role identity/linkage and source deduplication: RESOLVED BY RP-05.
- Continuation-level selection, BOS acceptance, protection strengthening, MSS acceptance and Model C2 linkage are governed by RP05-D1 through RP05-D8.
- RP-06 freshness/expiry/correction and RP-07 schema/invariants remain pending.
- The earlier Section 16 statement that continuation selection is deferred to RP-05 is superseded by RP-05. RP-02 raw break-reference selection remains separate and unchanged.

Consumption epoch rule: directional_state_epoch_id is stable across same-direction BOS updates and changes on accepted initialization/reversal. protection_epoch_id changes whenever active Protected Level identity changes. CONTINUATION_BOS consumption keys use directional_state_epoch_id; PROTECTED_LEVEL_REVERSAL keys use protection_epoch_id.


## 21. RP-06 lifecycle and freshness integration

Normative decision source: `docs/04_SCHEMAS/RP06_LIFECYCLE_FRESHNESS_CORRECTION_REPLAY_DECISIONS.md` v1.0.0.

StructuralTransitionSnapshot remains immutable. Its directional value is never replaced by STALE, INVALIDATED or SUPERSEDED. Lifecycle, freshness and consumer eligibility are separate dimensions. A snapshot may be historically valid yet no longer current or eligible for a particular consumer.

A correction to a candle or Swing affects a StructuralTransitionSnapshot only when an explicit dependency path proves that the changed source revision contributed to the snapshot. Append invalidation/re-evaluation records; preserve the original as-known snapshot and decision. Recompute affected transitions only in a distinct corrected dataset/replay lineage. Unaffected descendants remain unchanged.

Late source evidence cannot alter an earlier transition evaluation whose cutoff preceded the evidence's actual availability. Freshness is evaluated under a versioned consumer policy; no universal TTL is approved. Unknown/unapproved required freshness fails closed for new qualifications without manufacturing a new directional state.

Same-direction BOS, protection epochs, directional epochs, MSS acceptance and source deduplication remain governed by RP-05. RP-06 does not change their semantic predicates; it governs correction/replay lineage and eligibility consequences.

## 22. RP-06 reconciliation

RP-06 D1-D9 are DECIDED. Numeric freshness thresholds, provider correction arbitration and schema serialization remain deferred. Reference-model implementation and tests remain RP-08. No local execution, independent review, empirical validation or live authorization is claimed.
