# RP-04 — Protected Structure & Initialization: Decision Record

- Decision Record ID: QF-CISD-RP04-PROTECTED-STRUCTURE-001
- Version: 1.0.0
- Package: RP-04 — Protected Structure & Initialization
- Status: DECIDED / SPECIFICATION INTEGRATION COMPLETE / IMPLEMENTATION PENDING
- Decision authority: Delegated technical and strategy-semantic authority under QF-CISD-GOV-TECH-AUTHORITY-001
- Prerequisites: RP-01, RP-02 and RP-03
- Branch: assistant/direct-development
- Date: 2026-11-21

## 1. Executive decision

A Protected Level is the confirmed opposite-side Swing anchoring the structural leg from which the exact controlling break was launched. It is not the newest Swing of that type anywhere in the stream, not the raw Break Reference, and not a continuation target.

For a bullish break of a selected SwingHigh, select the Protected Low from confirmed, point-in-time-eligible SwingLow records whose pivot candle occurs strictly after the broken SwingHigh pivot candle and strictly before the break candle. Select the newest eligible candidate by pivot-candle market time. Bearish selection is the exact mirror.

The first controlling directional state is accepted only when both the exact raw break event and its complete Protected Level are established. If a break exists but its required protection anchor cannot be established, emit a pending/incomplete transition evaluation and publish UNKNOWN for the current evaluation with an explicit reason. Do not invent a level, fall back to an unrelated Swing, or retain a direction whose active protection has already been broken.

Initialization is non-circular: RP-02 selects the raw break; RP-04 independently selects its protection anchor from a strictly bounded pre-break interval; the state machine publishes a direction only after both are available.

## 2. Decisions

### RP04-D1 — Protected-level selector and anchor interval
**DECIDED.**

For a bullish StructuralBreakEvent:
1. Resolve its exact source SwingHigh and break candle.
2. Collect confirmed SwingLow records in the same canonical symbol, timeframe, source/replay lineage and admitted source segment.
3. Require candidate pivot time strictly later than the broken SwingHigh pivot time.
4. Require candidate pivot time strictly earlier than the break candle open time.
5. Require candidate confirmation and actual availability no later than the break evaluation cutoff.
6. Exclude RP-01-invalid, quarantined, incomplete, corrected-away or otherwise ineligible records.
7. Select the candidate with the greatest pivot-candle market time.

For a bearish StructuralBreakEvent, mirror the rule: exact source SwingLow; candidates are SwingHighs strictly after the broken SwingLow pivot candle and strictly before the break candle; select the newest eligible pivot-time candidate.

The selector returns one of: SELECTED, NO_ELIGIBLE_PROTECTED_SWING, AMBIGUOUS_PROTECTED_SWING, TEMPORAL_ELIGIBILITY_BLOCKED. Exact serialized enum names are deferred to RP-07.

No ATR, percentage-distance, candle-body, subjective visual prominence, minimum retracement-depth or discretionary clean-swing filter is introduced. These would change the strategy and require a separately versioned evidence-backed decision.

### RP04-D2 — Exact identity, ordering and source isolation
**DECIDED.**

- Protected selection is a separate protected_level_selection_policy; it MUST NOT reuse or mutate break_reference_selection_policy or continuation_level_selection_policy.
- Candidate ranking uses pivot-candle market time, never confirmation latency, arrival order, database order, event ID or processing order.
- Confirmation and availability are hard eligibility gates, not ranking keys.
- If multiple distinct eligible candidate identities share the maximal pivot time, selection is ambiguous and fails closed; do not choose by ID or price.
- Candidate, broken Swing and break event must share exact symbol/timeframe and compatible source/replay lineage. Silent provider mixing is prohibited.
- Retain exact Swing ID, source candle/revision identity, price, pivot time, confirmation time, availability time, policy version and selector outcome.
- No fallback to an older candidate is allowed when the newest eligible candidate is ambiguous or invalid.

### RP04-D3 — Protection completeness and directional acceptance
**DECIDED.**

A directional transition is protection-complete only when:
- the triggering StructuralBreakEvent is confirmed, eligible and available by cutoff;
- the exact raw Break Reference is retained;
- the opposite-side Protected Level is selected by RP04-D1;
- every dependency passes RP-01 source-integrity and point-in-time checks;
- the transition and snapshot preserve complete lineage.

A raw break alone is not sufficient to publish BULLISH or BEARISH. A candidate Protected Level is not active until the complete transition is accepted.

Active protection invariant:
- BULLISH requires exactly one active Protected Low and no active Protected High.
- BEARISH requires exactly one active Protected High and no active Protected Low.
- NEUTRAL and UNKNOWN have no active directional Protected Level.
- CONFLICTED cannot authorize a directional consumer or publish an active protection as directionally controlling.

Exact nullable fields and schema representation are deferred to RP-07.

### RP04-D4 — Non-circular initialization
**DECIDED.**

1. RP-02 selects the raw break reference and emits the exact StructuralBreakEvent.
2. RP-04 selects the opposite-side protection anchor from the bounded interval between the source Swing pivot and break candle.
3. The state machine validates both records and their availability.
4. If complete, it appends the first controlling transition and publishes BULLISH or BEARISH.
5. If incomplete, it retains the break evidence and emits a protection-pending evaluation; it does not publish a directional state.

The selector does not ask which Swing is protected by an existing trend during first initialization. It derives the anchor directly from the exact break's source Swing and pre-break market sequence.

### RP04-D5 — Missing protection after initialization or reversal
**DECIDED.**

When a qualifying break violates the active Protected Level:
- the prior directional snapshot remains immutable;
- the break is retained as reversal evidence;
- select the opposite-side anchor using RP04-D1, with the broken active Protected Swing as the temporal boundary;
- if a complete new anchor is available, append the reversal transition and publish the opposite direction;
- if no eligible anchor exists, the current evaluation is UNKNOWN with reason PROTECTION_INCOMPLETE_AFTER_PROTECTED_BREAK; append a pending transition evaluation linked to the prior snapshot and break;
- if candidate identity/order is ambiguous or source integrity fails, remain fail-closed with a specific reason.

The engine MUST NOT keep the old direction as currently valid after its active Protected Level has been broken. It also MUST NOT claim the opposite direction before new opposite protection is complete. Historical snapshots are not rewritten.

The pending evaluation is not a BOS/MSS role and does not itself authorize a model or consumer. RP-05 governs role classification and evidence deduplication.

### RP04-D6 — UNKNOWN versus NEUTRAL observability
**DECIDED.**

A versioned structure_observability_policy determines whether the source stream is sufficiently observable to conclude NEUTRAL.

Baseline minimum:
- at least two distinct eligible confirmed SwingHigh identities;
- at least two distinct eligible confirmed SwingLow identities;
- all four available by the evaluation cutoff;
- valid source lineage and calendar-aware continuity for the admitted observation segment;
- no unresolved same-timeframe conflict or source-integrity blocker.

If the baseline minimum is not met, state is UNKNOWN with a stable insufficiency/integrity reason. If the minimum is met and no accepted controlling transition exists, state is NEUTRAL.

The 2+2 minimum is selected as a conservative deterministic observability floor because it permits at least one same-side relational comparison for both pivot types. It is NOT claimed to be statistically optimal, a universal market law, or an empirically validated trading filter. It is versioned and may be recalibrated only through a later evidence-backed policy revision.

No arbitrary maximum age, ATR threshold or wall-clock timeout is added in RP-04. The source segment and continuity are explicit; consumer freshness thresholds remain RP-06.

### RP04-D7 — Point-in-time, correction and immutability
**DECIDED.**

- Candidate pivot time must be strictly inside the anchor interval; equality at either boundary is ineligible.
- Candidate confirmation and availability must be no later than the break evaluation cutoff.
- A Swing confirmed or received after the break cannot become retroactively protected for that break.
- Late source observations may affect only later snapshots/evaluations.
- Verified corrections create new source and derived lineage; they do not mutate prior Protected Levels or transition snapshots.
- Corrected replay independently reruns selection under its own dataset/revision identity.
- Snapshot availability cannot precede any selected dependency or evaluation completion.
- Identical canonical inputs, cutoff, lineage and policy versions produce deterministic outcomes and transition identities.

### RP04-D8 — Protected-level stability and selector separation
**DECIDED.**

- Active protection remains unchanged through ordinary price movement, counter-directional breaks of non-protected swings, newer unqualified pivots and later data arrival unavailable at the original cutoff.
- It is replaced only by a new accepted structural transition under an explicitly authorized policy.
- Same-direction continuation-driven protection updates are deferred to RP-05; RP-04 does not infer them.
- Full purpose-scoped consumption, re-arm, supersession and correction propagation are governed by RP-05/RP-06.
- The protected selector cannot select a raw Break Reference merely because it is newest, and cannot select a continuation target.

## 3. Normative selector pseudocode

~~~text
select_protected_anchor(break_event, cutoff, policy):
    validate_policy_and_evaluation_context()
    resolve_exact_source_swing_and_break_candle()
    require_same_symbol_timeframe_and_source_lineage()

    if break_event.direction == BULLISH:
        required_type = SWING_LOW
        lower_bound = source_swing.pivot_time
        upper_bound = break_candle.open_time
    else:
        required_type = SWING_HIGH
        lower_bound = source_swing.pivot_time
        upper_bound = break_candle.open_time

    candidates = swings where:
        type == required_type
        lower_bound < pivot_time < upper_bound
        confirmed == true
        availability_time <= cutoff
        source_integrity == eligible
        same_symbol_timeframe_lineage == true

    if candidates is empty:
        return NO_ELIGIBLE_PROTECTED_SWING

    newest_time = max(candidates.pivot_time)
    newest = candidates at newest_time

    if count(distinct newest.swing_id) != 1:
        return AMBIGUOUS_PROTECTED_SWING

    return SELECTED(exact_swing_id, full_lineage, policy_version)
~~~

The bearish selector is symmetric in required Swing type; the temporal interval remains strictly bounded by the broken source Swing and the break candle.

## 4. Initialization and transition table

| Current state | Evidence | Result |
|---|---|---|
| UNKNOWN | Fewer than 2 eligible highs or 2 eligible lows; no integrity-complete observable segment | UNKNOWN |
| UNKNOWN | At least 2 eligible highs and 2 eligible lows; no accepted controlling break | NEUTRAL |
| NEUTRAL | Bullish break + complete Protected Low | BULLISH |
| NEUTRAL | Bearish break + complete Protected High | BEARISH |
| UNKNOWN/NEUTRAL | Directional break but no complete protection anchor | UNKNOWN + pending protection evaluation |
| BULLISH | Opposite break of non-protected SwingLow | BULLISH + counter-directional evidence |
| BEARISH | Opposite break of non-protected SwingHigh | BEARISH + counter-directional evidence |
| BULLISH | Active Protected Low broken + complete new Protected High | BEARISH |
| BEARISH | Active Protected High broken + complete new Protected Low | BULLISH |
| BULLISH/BEARISH | Active protection broken but new protection incomplete | UNKNOWN + pending reversal evaluation |
| Any | Unordered opposing same-timeframe evidence | CONFLICTED |
| Any | Source correction | Append-only invalidation/supersession under RP-06; no mutation |

## 5. Rejected alternatives

| Alternative | Status | Reason |
|---|---|---|
| Latest confirmed opposite-side Swing anywhere in history | REJECTED | Not causally tied to the break leg; may select an unrelated pivot |
| Latest Swing before break with no lower temporal bound | REJECTED | Can select a pivot preceding the exact broken reference |
| Use the raw Break Reference as Protected Level | REJECTED | Conflates selector purpose and side |
| Choose the most visually prominent or largest retracement | REJECTED | Subjective and not reproducible |
| Add ATR/percentage/body filters now | REJECTED | Unsupported strategy change |
| Fall back to an older candidate when newest is ambiguous | REJECTED | Hides source ambiguity |
| Publish direction on raw break before protection exists | REJECTED | Creates unprotected directional state |
| Keep old direction after its Protected Level is broken while waiting for new anchor | REJECTED | Retains a direction whose invalidation condition has occurred |
| Add a new directional enum for pending protection | REJECTED | RP-03 directional domain remains canonical; pending is an evaluation status |
| Infer anchor from future-confirmed Swing | REJECTED | Lookahead and hindsight |

## 6. Evidence and rationale

1. ICT/SMC-oriented educational material commonly describes the protected low in bullish structure as the higher low that produced the latest structural break, with the bearish protected high as its mirror. CMC Markets' educational example explicitly ties the protected low to the low preceding the bullish break; other educational sources describe the same origin-of-break relationship.
2. These materials are not a universal formal standard and vary in how they define sweeps, displacement, candle runs and swing hierarchy. QUANTFORGE adopts only the causal anchor concept and defines its own strict selector, interval, eligibility and failure semantics.
3. RP-01 establishes immutable Swing identity, confirmation/availability separation, source integrity and correction lineage. RP-02 establishes the exact raw Break Reference without conflating it with protection. RP-03 requires the active Protected Level to be the sole reversal authority. RP-04 completes that dependency without allowing a directional state to precede its protection.
4. A strict bounded interval and market-time ranking are deterministic and independent of provider latency. A pending outcome avoids fabricating a protection anchor when source history is insufficient.

References:
- CMC Markets Funded, Market Structure: https://cmcmarketsfunded.com/academy/smart-money-concepts/market-structure/
- FundedEnigma, Protected and Relevant Swings: https://www.fundedenigma.com/education/ict-concepts-decoded/ict-protected-relevant-swings
- FundedEnigma, Market Structure: https://www.fundedenigma.com/education/ict-concepts-decoded/market-structure
- MQL5 CopyRates: https://www.mql5.com/en/docs/series/copyrates
- TradingView Repainting: https://www.tradingview.com/pine-script-docs/concepts/repainting/

Educational sources support terminology/context only; they do not prove predictive value or profitability. MQL5/TradingView references support closed-bar and point-in-time implementation constraints, not the efficacy of protected-level rules.

## 7. Deferred items

- RP-05: continuation-level selector, same-direction BOS semantics, protection replacement after continuation, full Swing/level consumption and re-arm lifecycle, MSS role linkage and evidence deduplication.
- RP-06: freshness thresholds, stale consumer policy, correction dependency closure, lifecycle propagation and replay operations.
- RP-07: JSON Schema, typed enum migration, pending-evaluation record shape, required fields and cross-record invariants.
- RP-08: reference-model implementation, deterministic tests and test fixtures.
- Independent review, local Windows execution, MetaEditor/MT5 compilation and empirical validation are not completed.
- No profitability, optimality or live-trading claim is made.

## 8. Acceptance status

- RP04-D1 through RP04-D8: DECIDED.
- Protected-level selector and initialization semantics: SPECIFIED.
- Structural Transition contract: UPDATED.
- HTF Bias projection boundary: UPDATED.
- Consolidation register: UPDATED.
- Reference-model coverage matrix: UPDATED.
- JSON Schema/invariants: DEFERRED TO RP-07.
- Reference model: NOT_STARTED.
- Structural tests: NOT_CREATED.
- Local Windows execution: NOT_EXECUTED.
- Independent review: NOT_COMPLETED.
- Empirical validation: NOT_PERFORMED.
- Live authorization: NOT_GRANTED.
