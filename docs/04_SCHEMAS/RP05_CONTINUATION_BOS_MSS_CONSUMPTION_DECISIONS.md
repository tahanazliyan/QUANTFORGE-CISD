# RP-05 — Continuation, BOS, MSS & Consumption: Decision Record

- Decision Record ID: QF-CISD-RP05-CONTINUATION-ROLES-CONSUMPTION-001
- Version: 1.0.0
- Package: RP-05 — Continuation, Roles and Consumption
- Status: DECIDED / SPECIFICATION INTEGRATION COMPLETE / IMPLEMENTATION PENDING
- Decision authority: Delegated technical and strategy-semantic authority under QF-CISD-GOV-TECH-AUTHORITY-001
- Prerequisites: RP-01 through RP-04
- Branch: assistant/direct-development
- Date: 2026-11-21

## 1. Executive decision

RP-05 completes same-direction continuation semantics and structural role/lifecycle rules without changing RP-03 directional authority or RP-04 protected-level initialization.

A BOS is a same-direction, closed-bar break of the exact eligible continuation level that extends the controlling structural extreme. It creates a continuation role and a new immutable same-direction structural snapshot; it does not flip direction. The continuation selector is independent from raw break-reference and protected-level selectors.

A BOS may replace active protection only when a newer, confirmed, available, same-lineage opposite-side Swing exists in the strict interval after the broken continuation Swing pivot and before the break candle, and that candidate strengthens protection (bullish: strictly higher Protected Low; bearish: strictly lower Protected High). If no strengthening candidate exists, the BOS remains valid and the existing active protection is retained. It is never weakened or cleared by an ordinary continuation event.

An MSS is the role assigned to a qualifying closed-bar break of the exact active Protected Level against the controlling direction. A raw break of a non-protected opposite Swing is not MSS. The protected-level breach is retained as an MSS candidate, but it becomes an accepted MSS role and reverses the canonical direction only when RP-04's opposite protection-completeness gate passes. If that gate fails, the current evaluation is UNKNOWN/pending under RP-04; the candidate cannot satisfy Model C2.

Consumption is immutable, append-only, purpose-scoped and state-epoch-scoped. A consumed level is never re-armed by time, retest, reclaim or repeated closes. A new distinct eligible Swing identity is the baseline re-arm mechanism.

## 2. Decisions

### RP05-D1 — Continuation-level selector and eligibility
**DECIDED.**

The selector is a separate versioned `continuation_level_selection_policy`; it does not reuse the raw break-reference selector or protected-level selector.

For BULLISH state:
1. Resolve the latest accepted bullish controlling transition / continuation snapshot and its exact break-candle identity and controlling continuation extreme.
2. Candidate must be a confirmed SwingHigh in the same canonical symbol, timeframe, source/replay lineage and admitted source segment.
3. Candidate pivot candle time must be strictly after the break candle of the latest accepted bullish controlling/continuation event.
4. Candidate price must be strictly greater than the prior controlling bullish break-reference price after tick-size normalization; this ensures a genuine structural extension rather than a break of a lower high.
5. Candidate confirmation and actual availability must be no later than the current break-evaluation cutoff.
6. Candidate must pass RP-01 integrity/continuity and must not be consumed for `CONTINUATION_BOS` in the active state epoch.
7. Rank eligible candidates by pivot-candle market time; choose the newest.
8. If multiple distinct eligible identities share maximal pivot time, return AMBIGUOUS_CONTINUATION_LEVEL and fail closed.
9. If the newest eligible candidate is already consumed, return NO_ELIGIBLE_CONTINUATION_LEVEL; do not fall back to an older candidate.

For BEARISH state, mirror the rule: confirmed SwingLow, pivot strictly after the latest accepted bearish controlling/continuation break candle, price strictly lower than the prior controlling bearish break-reference price, same availability/integrity gates, and newest eligible pivot-time candidate.

Confirmation/availability are eligibility gates, not ranking keys. No ATR, candle-body, displacement, visual-prominence, minimum-distance or discretionary filter is part of continuation-level identity. Displacement remains a separate strategy feature.

A continuation StructuralBreakEvent used for BOS must reference the exact Swing ID returned by this selector. A generic raw break against a different Swing cannot be relabelled as BOS.

### RP05-D2 — BOS classification and accepted continuation
**DECIDED.**

A bullish BOS requires all of:
- current canonical state BULLISH;
- exact eligible continuation SwingHigh selected by RP05-D1;
- strict closed-bar `Close > selected SwingHigh price` under the existing Structural Break Event Contract;
- source and break candle available by the evaluation cutoff;
- exact symbol/timeframe/source lineage;
- no same-candle unresolved opposing break under RP-03;
- no prior `CONTINUATION_BOS` consumption for that Swing in the active state epoch.

A bearish BOS is the exact mirror with BEARISH state, selected SwingLow and strict `Close < selected SwingLow price`.

BOS is not:
- every raw StructuralBreakEvent;
- a break against the current direction;
- a wick-only crossing;
- a break of a lower high during bullish control or a higher low during bearish control;
- a repeated close through an already consumed continuation level.

On acceptance:
- emit one immutable BOS role record linked to the exact StructuralBreakEvent, selected Swing, break candle, prior state snapshot, continuation policy version and evaluation cutoff;
- append a same-direction structural-state update/snapshot;
- retain the same directional value (BULLISH remains BULLISH; BEARISH remains BEARISH);
- update the controlling continuation extreme and last accepted continuation event;
- apply the RP05-D3 protection update result;
- consume the exact continuation Swing for `CONTINUATION_BOS`.

A BOS does not create an MSS and does not change the directional state.

### RP05-D3 — Protected-level replacement after continuation
**DECIDED.**

A valid BOS does not automatically replace active protection.

For bullish BOS:
1. Select potential SwingLow anchors from the strict interval after the selected continuation SwingHigh pivot time and before the BOS break candle open time.
2. Require same symbol/timeframe/source lineage, confirmation and actual availability by the BOS evaluation cutoff, RP-01 integrity and non-quarantined status.
3. Require candidate price strictly greater than the currently active Protected Low after tick-size normalization. Equal or lower candidates cannot weaken protection.
4. Among strengthening eligible candidates, select the newest by pivot-candle market time.
5. If one unambiguous candidate exists, append a protection-update record and make it the active Protected Low in the new immutable same-direction snapshot.
6. If none exists, retain the prior active Protected Low and record `NO_STRENGTHENING_PROTECTED_ANCHOR`.
7. If maximal-time candidate identity is ambiguous, retain prior protection and record `AMBIGUOUS_PROTECTION_UPDATE`; do not choose by ID/price or fall back.

For bearish BOS, mirror the rule with SwingHigh candidates strictly lower than the active Protected High.

A protection update is an append-only state change and must retain old/new protected Swing IDs, BOS ID, selector result, policy version and availability. The old Protected Level is superseded for active control only in the new snapshot; its historical identity and lifecycle remain immutable. Increment protection_epoch_id whenever the active Protected Level identity changes; same-direction BOS does not create a new directional_state_epoch_id.

If the old active Protected Level is itself invalidated by a qualifying opposing close, RP-03/RP-04 reversal handling takes precedence. RP05-D3 must never retain a broken active protection as valid.

### RP05-D4 — MSS predicate and acceptance
**DECIDED.**

MSS is a role of a qualifying break of the exact active Protected Level against the current controlling direction:

- Bearish MSS candidate: current BULLISH state and a valid closed candle with `Close < active Protected Low`.
- Bullish MSS candidate: current BEARISH state and a valid closed candle with `Close > active Protected High`.

Strict inequality, closed-bar, source identity, availability and tick-normalization requirements remain those of the Structural Break Event and RP-01/RP-04.

A wick through the protected level, equality, break of a non-protected opposite Swing, or break against an inactive/superseded protection is not MSS.

The protected-level breach creates an immutable MSS candidate linked to the exact active Protected Level, source Swing, break candle, source break observation and pre-break StructuralTransitionSnapshot. It is an accepted MSS role only when the RP-04 opposite-side protection anchor is complete and the opposite-direction transition is accepted. If RP-04 protection is missing, ambiguous, late or invalid:
- retain the protected-level breach and MSS candidate as evidence;
- publish UNKNOWN/pending for the current evaluation as required by RP-04;
- do not emit an accepted MSS role;
- do not allow the candidate to satisfy Model C2.

MSS is a structural role, not proof that a reversal will be profitable or persistent.

### RP05-D5 — Displacement separation and MSS role lineage
**DECIDED.**

Displacement is NOT a mandatory predicate for the structural MSS role itself. MSS asks whether the exact active Protected Level was strictly broken on a closed candle and whether the transition passed RP-04 acceptance. Displacement is an independent price-action feature with its own versioned calculation and Model C requirements.

This decision avoids silently importing inconsistent educational definitions into the structural authority layer. Model C already requires its separately specified Displacement and FVG conditions.

Each MSS role has its own immutable identity and links:
- exact source StructuralBreakEvent (or exact protected-level break observation);
- exact protected Swing/level ID and protection epoch;
- exact pre-break StructuralTransitionSnapshot;
- exact accepted reversal transition/snapshot, if accepted;
- break candle and availability/recorded timestamps;
- selector, transition, MSS-role and source-policy versions.

One source break may support both an accepted StructuralTransition direction update and an MSS role. This is a shared-source relationship, not two independent market observations. Evidence aggregation and statistical independence count the source break once.

### RP05-D6 — Purpose-scoped consumption and re-arm
**DECIDED.**

Consumption is an append-only fact with at least these semantic dimensions (serialized schema fields deferred to RP-07):
- exact source object/Swing/level identity;
- purpose;
- consuming event/role ID;
- active structural state/protection epoch;
- policy version;
- event, availability and recorded times;
- source/replay lineage and reason.

Baseline purposes:
- `STRUCTURAL_BREAK_REFERENCE` — already DECIDED by RP-02.
- `CONTINUATION_BOS` — consumed once when a BOS role is accepted.
- `PROTECTED_LEVEL_REVERSAL` — consumed once when the active protection is strictly breached and an MSS candidate is recorded; the active protection is no longer valid for current directional control even if opposite protection is pending.
- Any future purpose requires a separately versioned policy; no global Swing mutation.

The same Swing may be consumed independently for different purposes when each purpose's predicate passes. One purpose's consumption does not silently block another purpose.

Two epoch identities are distinct: directional_state_epoch_id is created at accepted initialization/reversal and remains stable across same-direction BOS updates; protection_epoch_id changes whenever the active Protected Level identity changes. Consumption key is scoped to exact source identity + purpose + the applicable epoch (CONTINUATION_BOS uses directional_state_epoch_id; PROTECTED_LEVEL_REVERSAL uses protection_epoch_id). Duplicate consumption for the same key is idempotent and cannot create a second independent role.

No time-based, price-reclaim, retest, candle-count or manual automatic re-arm is allowed for the same source Swing identity. Re-arm occurs through a new distinct confirmed eligible Swing identity that satisfies the selector's temporal/price constraints. A correction does not erase consumption; corrected replay receives a distinct dataset/revision lineage and reevaluates from its own immutable facts.

Candidate/rejected evaluations do not consume a continuation level. A protected-level breach consumes that protection epoch even if reversal acceptance is pending, preventing repeated closes from repeatedly generating new MSS candidates.

### RP05-D7 — Repeated, overlapping and conflicting evidence
**DECIDED.**

- One accepted continuation level can produce at most one BOS role in its state epoch.
- Repeated closes beyond a consumed continuation level are duplicate observations, not new BOS events.
- A later new Swing identity can qualify as a new continuation level only under RP05-D1.
- The selector chooses one exact newest eligible level; one break candle does not emit multiple BOS roles for several nested/overlapping levels.
- A raw break that does not match the exact continuation selector output remains raw/counter-directional evidence and is not BOS.
- A break of a non-protected opposite Swing remains counter-directional evidence and is not MSS.
- A qualifying protected-level break creates at most one MSS candidate for that protection epoch.
- Same-candle opposing evidence remains CONFLICTED under RP-03; do not infer intrabar order from OHLC, candle body or arrival sequence.
- Reprocessing identical inputs, cutoff, lineage and policy versions is idempotent.
- Late evidence cannot rewrite earlier snapshots/roles; source corrections follow RP-06 append-only dependency closure.
- Role records, source StructuralBreakEvents and state snapshots remain distinct immutable records.

### RP05-D8 — Model C1/C2 MSS gate
**DECIDED.**

- Model C1 does not require MSS; it may retain accepted MSS as optional descriptive evidence.
- Model C2 requires one accepted MSS role whose direction matches the setup direction, whose acceptance transition is the same H1 StructuralTransition stream used by the mandatory H1 bias gate, and whose full evidence was available by the ModelQualification cutoff.
- The C2 MSS role must reference the exact accepted transition/snapshot and the exact pre-transition state snapshot; a generic break, raw break, MSS candidate with pending protection, or role from a different timeframe/source lineage does not qualify.
- Baseline C2 MSS timeframe is H1, matching the primary H1 structural-bias stream. H4 remains secondary context only under RP-03.
- The same source break may be referenced by H1 bias update and MSS role; it is counted once as source evidence. MSS is a categorical model gate, not an additional independent vote.
- Displacement and FVG remain separately required by Model C1/C2. MSS does not substitute for either.
- No arbitrary MSS recency window is introduced here; freshness/consumer age and expiry are RP-06.

## 3. Normative selector pseudocode

~~~text
select_continuation_level(state_snapshot, cutoff, policy):
    require state_snapshot.direction in {BULLISH, BEARISH}
    resolve latest accepted controlling/continuation break candle
    resolve prior controlling break-reference price
    require exact symbol/timeframe/source lineage

    if direction == BULLISH:
        side = SWING_HIGH
        require pivot_time > latest_accepted_break_candle.open_time
        require swing_price > prior_controlling_high
    else:
        side = SWING_LOW
        require pivot_time > latest_accepted_break_candle.open_time
        require swing_price < prior_controlling_low

    require confirmed and available_by(cutoff)
    require RP01 source integrity and calendar continuity
    eligible = candidates satisfying all gates

    if eligible is empty:
        return NO_ELIGIBLE_CONTINUATION_LEVEL

    newest_time = max(eligible.pivot_time)
    newest = eligible at newest_time

    if distinct_identity_count(newest) != 1:
        return AMBIGUOUS_CONTINUATION_LEVEL

    if consumed(newest.id, CONTINUATION_BOS, active_state_epoch, cutoff):
        return NO_ELIGIBLE_CONTINUATION_LEVEL

    return SELECTED(exact_swing_id, full_lineage, policy_version)
~~~

Protection update uses the RP-04 bounded-anchor pattern with the additional strict strengthening constraint against the currently active protection. MSS evaluates the exact active Protected Level identity; it does not call the generic continuation selector.

## 4. Transition/role table

| Current state | Exact evidence | Role/result | Directional result |
|---|---|---|---|
| BULLISH | Eligible higher continuation SwingHigh strictly broken | Bullish BOS | BULLISH; protection may strengthen |
| BEARISH | Eligible lower continuation SwingLow strictly broken | Bearish BOS | BEARISH; protection may strengthen |
| BULLISH | Non-protected SwingLow broken | Counter-directional break | BULLISH |
| BEARISH | Non-protected SwingHigh broken | Counter-directional break | BEARISH |
| BULLISH | Active Protected Low strictly broken; opposite anchor complete | Bearish MSS accepted | BEARISH |
| BEARISH | Active Protected High strictly broken; opposite anchor complete | Bullish MSS accepted | BULLISH |
| BULLISH/BEARISH | Active protection broken; opposite anchor incomplete | MSS candidate / protection pending | UNKNOWN |
| BULLISH/BEARISH | Continuation candidate absent/consumed/ambiguous | No BOS role | Direction unchanged |
| Any | Same-candle opposing evidence unordered | Conflict | CONFLICTED |
| Any | Duplicate source/role replay | Idempotent no-op | No new transition |

## 5. Rejected alternatives

| Alternative | Status | Reason |
|---|---|---|
| Every raw same-direction break is BOS | REJECTED | No proof it broke the selected continuation level or extended the controlling extreme |
| Any opposite Swing break is MSS | REJECTED | MSS is tied to exact active Protected Level |
| MSS requires FVG/ATR displacement internally | REJECTED | Conflates separate structural and price-action evidence; Model C has separate gates |
| Every BOS replaces protection unconditionally | REJECTED | May weaken protection or select unavailable/irrelevant pivots |
| BOS is rejected whenever no newer protected anchor exists | REJECTED | Existing active protection remains valid; continuation and protection replacement are separate outcomes |
| Protection may move lower during bullish continuation / higher during bearish continuation | REJECTED | Weakens the controlling structural invalidation boundary without reversal |
| Reuse a consumed continuation level after retest/reclaim/time expiry | REJECTED | Creates repeated roles from one immutable source identity |
| Fallback to an older continuation level when newest eligible is consumed/ambiguous | REJECTED | Violates deterministic newest-candidate/no-fallback policy |
| Count BOS, StructuralBreak and HTF bias update as independent evidence | REJECTED | Same source observation must count once |
| Count MSS role and its source break as two independent confirmations | REJECTED | Role is semantic classification of shared source evidence |
| Accept MSS while RP-04 reversal protection is incomplete | REJECTED | Would qualify Model C2 without accepted canonical transition |
| Add a new directional enum for pending MSS | REJECTED | RP-03 directional domain remains unchanged |

## 6. Evidence and rationale

1. MQL5 market-structure implementation articles illustrate closed-bar break evaluation, swing confirmation latency, explicit event identities and the distinction between a close-through break and a wick sweep. These are implementation examples, not normative strategy standards.
2. Educational sources disagree on whether MSS terminology inherently requires displacement/FVG. QUANTFORGE therefore defines MSS structurally through the exact active Protected Level and keeps displacement as a separately measured feature.
3. RP-02 established the raw break-reference selector and purpose-scoped consumption boundary. RP-03 established the sole directional authority and protected-level reversal predicate. RP-04 established the exact active protection identity and fail-closed initialization. RP-05 completes continuation, role and consumption semantics without changing those authorities.
4. Strict extension beyond the last controlling continuation extreme prevents lower-high breaks in bullish state or higher-low breaks in bearish state from being mislabeled as external continuation BOS.
5. Monotonic protection strengthening prevents ordinary continuation from weakening the active structural invalidation boundary. Retaining the old level when no stronger confirmed anchor exists avoids fabricating a replacement.

References:
- MQL5, Decoding Market Intent: Reading Structure, Liquidity, and Price Behavior: https://www.mql5.com/en/articles/24184
- MQL5, Building a Hierarchical Market Structure Framework: https://www.mql5.com/en/articles/23049
- MQL5, From Novice to Expert: Using Market Structure to Validate RSI Signals: https://www.mql5.com/en/articles/24650
- FX SAM, BOS, CHoCH and MSS: https://www.fxsam.com/mentorships/forex?lang=en&lesson=ict-bos-choch-and-mss
- DT Academy, ICT Market Structure: https://www.thedtterminal.com/academy/ict-market-structure
- TradingView, Repainting: https://www.tradingview.com/pine-script-docs/concepts/repainting/

These sources support implementation constraints and terminology comparisons only. They do not establish universal definitions, predictive validity, optimality or profitability.

## 7. Deferred items

- RP-06: freshness thresholds, stale consumer policy, event/role expiry, correction dependency closure, lifecycle propagation and replay operations.
- RP-07: JSON Schema, typed enums, BOSRole/MSSRole/ConsumptionEvent records, required fields, role linkage and cross-record invariants.
- RP-08: reference-model implementation, deterministic tests and fixtures.
- Independent review, local Windows execution, MetaEditor/MT5 compilation and empirical validation are not completed.
- No profitability, optimality or live-trading claim is made.

## 8. Acceptance status

- RP05-D1 through RP05-D8: DECIDED.
- Continuation selector and BOS semantics: SPECIFIED.
- Protection replacement after continuation: SPECIFIED.
- MSS identity, acceptance and C2 gate: SPECIFIED.
- Purpose-scoped consumption and re-arm semantics: SPECIFIED.
- Structural Transition contract: UPDATED.
- Structural Break Event contract: UPDATED.
- HTF Structural Bias contract: UPDATED.
- CISD strategy specification: CLARIFIED; overall strategy document remains DRAFT / NOT_APPROVED.
- Consolidation register: UPDATED.
- Reference-model coverage matrix: UPDATED.
- JSON Schema/invariants: DEFERRED TO RP-07.
- Reference model: NOT_STARTED.
- Structural tests: NOT_CREATED.
- Local Windows execution: NOT_EXECUTED.
- Independent review: NOT_COMPLETED.
- Empirical validation: NOT_PERFORMED.
- Live authorization: NOT_GRANTED.
