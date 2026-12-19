# RP-02 — Break Reference Semantics: Decision Record

- Decision Record ID: QF-CISD-RP02-BREAK-REFERENCE-001
- Version: 1.0.0
- Package: RP-02 — Break Reference Semantics
- Status: DECIDED / SPECIFICATION INTEGRATION COMPLETE / IMPLEMENTATION PENDING
- Decision authority: Delegated technical and strategy-semantic authority under QF-CISD-GOV-TECH-AUTHORITY-001
- Prerequisite: RP-01 — Source Evidence Foundation
- Branch: assistant/direct-development

## 1. Executive decision

The raw Structural Break reference is the newest eligible confirmed Swing of the required side in the exact canonical symbol/timeframe/source stream, ordered by the Swing pivot candle's market time. Confirmation and actual availability are independent eligibility gates, not ranking keys.

The selector first identifies the newest eligible Swing and then checks purpose-scoped consumption. If that exact Swing has already been consumed for STRUCTURAL_BREAK_REFERENCE, the selector returns NO_ELIGIBLE_REFERENCE and MUST NOT fall back to an older Swing.

This policy selects only the raw break reference. It does not select or update a Protected High/Low or Continuation Level.

## 2. Decisions

### RP02-D1 — Three independent selectors
**DECIDED.** Maintain three distinct versioned policies:
- break_reference_selection_policy
- protected_level_selection_policy
- continuation_level_selection_policy

The raw selector MUST NOT substitute a protected or continuation level. The latter two policies are not decided by RP-02.

Rationale: raw break detection, protected-level reversal and continuation/BOS are different semantic questions. A universal latest-swing selector would conflate them.

### RP02-D2 — Candidate eligibility
**DECIDED.** A candidate must:
- match exact canonical symbol/instrument, timeframe and source/dataset lineage;
- have the required side (SwingHigh for bullish break; SwingLow for bearish break);
- be confirmed under the effective Swing contract;
- pass RP-01 source-window, calendar, revision, integrity and provenance requirements;
- have confirmation_time no later than the break-candle close/evaluation market-time cutoff;
- have availability_time no later than the actual evaluation cutoff;
- have a pivot candle strictly preceding the break candle;
- not be invalidated or quarantined as of the evaluation cutoff.

Unconfirmed, unavailable, invalid, quarantined or mismatched candidates are excluded. The forming break candle is ineligible; the break candle must independently be closed and valid.

### RP02-D3 — Deterministic ordering
**DECIDED.** Order eligible candidates by pivot_candle_open_time descending. This is the market chronology of the pivot. confirmation_time and availability_time are gates, not ordering keys.

For a valid canonical stream, two distinct same-side Swing identities cannot share one pivot-candle identity. If the maximal pivot time maps to multiple distinct eligible identities, return AMBIGUOUS_SWING_ORDER; never break the tie by insertion order, arrival order, price extremity, database order or lexical ID.

Different pivots at equal prices remain distinct identities; equality does not merge pivots.

### RP02-D4 — Purpose-scoped consumption and no fallback
**DECIDED.** A qualifying emitted StructuralBreakEvent consumes its exact selected Swing for purpose STRUCTURAL_BREAK_REFERENCE. Candidate, rejected or incomplete break evaluations do not consume it.

Consumption is effective only when its append-only fact is available by the evaluation cutoff and belongs to the same source/replay lineage.

The selector first chooses the newest eligible Swing, then checks its consumption status. If consumed, return NO_ELIGIBLE_REFERENCE. Do not search older Swing candidates. A newer eligible confirmed Swing may become the next reference.

Consumption for this purpose does not globally mutate the Swing and does not automatically block independent Sweep, protected-level, continuation-level or other purposes.

The consumption event envelope, persistence/cardinality model and full re-arm lifecycle remain deferred to RP-05/RP-06; RP-02 fixes the selection semantics only.

### RP02-D5 — Point-in-time and no-lookahead
**DECIDED.** Each selection call requires an explicit evaluation context: symbol, timeframe, side, break-candle identity/close time, as_of/evaluation cutoff, dataset/revision identity, contract/policy versions, availability basis and provenance.

No Swing may be selected if confirmation_time or availability_time is later than the applicable cutoff. Pivot time is not proof of historical knowledge.

Live observed processing uses actual source receipt/availability. Historical SIMULATED_BAR_CLOSE is permitted only when declared as an assumption in the data manifest. UNKNOWN availability cannot qualify a point-in-time reference.

Late-arriving Swing evidence, source corrections and revised datasets affect only later as-known evaluations or separately identified corrected-data replays; they never rewrite an earlier decision.

### RP02-D6 — Typed selector outcomes
**DECIDED.** The selector returns an auditable typed result:
- SELECTED: exact Swing ID, side, pivot/confirmation/availability times, normalized price, source revision and policy version.
- NO_ELIGIBLE_REFERENCE: no candidate, or newest eligible candidate already consumed for this purpose.
- AMBIGUOUS_SWING_ORDER: unresolved identity collision at maximal pivot time.
- SOURCE_INTEGRITY_BLOCKED: source lineage/calendar/feed integrity unresolved.
- TEMPORAL_ELIGIBILITY_BLOCKED: cutoff/availability facts missing or inconsistent.

Exact enum/schema field names are deferred to RP-07.

## 3. Normative selection algorithm

1. Validate evaluation context, closed break candle, source lineage and explicit policy versions.
2. Collect Swing records matching exact symbol, timeframe and required side.
3. Exclude unconfirmed, unavailable, post-cutoff, pivot-at/after-break, invalidated, quarantined or RP-01-invalid records.
4. If no candidates remain, return NO_ELIGIBLE_REFERENCE.
5. Find maximal pivot_candle_open_time.
6. If multiple distinct eligible identities share that maximal time, return AMBIGUOUS_SWING_ORDER.
7. Select the exact newest Swing.
8. If consumed for STRUCTURAL_BREAK_REFERENCE by a consumption fact available at cutoff, return NO_ELIGIBLE_REFERENCE; do not fall back.
9. Otherwise return SELECTED with full lineage.
10. The Structural Break evaluator applies its strict closed-bar predicate to that exact selection; the selector itself does not emit a break.

Identical canonical inputs, cutoff, source/replay lineage and policy versions must yield identical results.

## 4. Selector boundary

| Concern | Raw break reference | Protected level | Continuation level |
|---|---|---|---|
| Purpose | Raw strict break observation | Level whose violation challenges controlling structure | Same-direction continuation/BOS |
| Policy | break_reference_selection_policy | protected_level_selection_policy | continuation_level_selection_policy |
| RP-02 status | DECIDED | DEFERRED TO RP-04 | DEFERRED TO RP-05 |
| Consumption | STRUCTURAL_BREAK_REFERENCE | Separate purpose/policy | Separate purpose/policy |
| Substitution | Prohibited | Prohibited | Prohibited |

## 5. Cross-contract integration

- RP-01 defines Swing identity, confirmation, source integrity, revision lineage and availability.
- StructuralBreakEvent consumes the exact selector output; its evaluator does not select internally.
- Structural Transition owns controlling directional state and protected-level semantics, subject to RP-03/RP-04.
- HTF Bias cannot invent another raw Swing-selection heuristic.
- H1/H4 and all other timeframe streams remain independent.
- StructuralBreak, MSS, BOS, CISD and HTF Bias remain distinct records/roles; shared source observations are not independent evidence.
- Strict Close > SwingHigh / Close < SwingLow, equality rejection, wick-only rejection and closed-bar requirements are unchanged.
- No entry, risk, execution, AutoTrading or live authorization follows from RP-02.

## 6. Evidence and rationale

1. RP-01 separates pivot occurrence from confirmation and actual availability. RP-02 therefore uses pivot time for market chronology and separately gates confirmation/availability.
2. MQL5 documents that CopyRates position zero is the current bar and that copied elements are physically arranged oldest-first. The implementation must exclude the forming bar and normalize physical array order explicitly.
3. TradingView documents that pivots can be detected only after subsequent bars elapse; plotting them back on the pivot candle can mislead users about when the pivot became knowable.
4. Event-time processing distinguishes when an event occurred from when it arrived/was processed; late events must not silently rewrite earlier point-in-time decisions.

References:
- MQL5 CopyRates: https://www.mql5.com/en/docs/series/copyrates
- MQL5 Timeseries: https://www.mql5.com/en/docs/series
- TradingView Repainting: https://www.tradingview.com/pine-script-docs/concepts/repainting/
- Apache Flink Timely Stream Processing: https://nightlies.apache.org/flink/flink-docs-stable/docs/concepts/time/

These sources support data-access and temporal-integrity constraints; they do not establish a universal trading definition of the structurally relevant Swing. The latest-eligible raw-reference policy is a QUANTFORGE design decision selected for determinism, point-in-time reproducibility and selector separation.

## 7. Alternatives rejected

| Alternative | Status | Reason |
|---|---|---|
| Most extreme historical Swing | REJECTED | Can select stale levels unrelated to the current raw sequence |
| Latest visible/chart Swing | REJECTED | May be unconfirmed or unavailable at the historical cutoff |
| Latest confirmation/arrival time as ranking key | REJECTED | Makes feed latency and arrival order determine market structure |
| Protected Swing as universal raw reference | REJECTED | Conflates raw break with reversal semantics |
| Fallback to older unconsumed Swing | REJECTED | Reuses stale levels and can create repeated breaks |
| Global consumption across purposes | REJECTED | Violates purpose-scoped lifecycle |
| Merge equal-price pivots | REJECTED | Price equality is not source identity |

## 8. Deferred items

- Protected High/Low selection and initialization — RP-04.
- Continuation-level selection and BOS role semantics — RP-05.
- Full consumption event representation, cardinality, persistence and re-arm lifecycle — RP-05/RP-06.
- Directional authority, transition ordering and H1/H4 projection — RP-03.
- Freshness and correction dependency closure — RP-06.
- JSON Schema and semantic invariants — RP-07.
- Reference model and deterministic tests — RP-08.
- Independent review, local execution and empirical validation — not completed.
- Tick-level ordering of ambiguous intrabar events — deferred; OHLC cannot establish intrabar sequence.
- Empirical profitability/optimality of this selector — not claimed.

## 9. Acceptance status

- RP01 dependency: SATISFIED by recorded decisions/specification.
- RP02-D1 through RP02-D6: DECIDED.
- Structural Break and HTF raw-selection specification integration: UPDATED.
- HTF D1: RESOLVED.
- HTF D2 selector-facing consumption/no-fallback semantics: DECIDED; full lifecycle implementation deferred.
- Protected selector: DEFERRED TO RP-04.
- Continuation selector: DEFERRED TO RP-05.
- JSON Schema/invariants: DEFERRED TO RP-07.
- Reference model: NOT_STARTED.
- Structural tests: NOT_CREATED.
- Local Windows execution: NOT_EXECUTED.
- Independent review: NOT_COMPLETED.
- Empirical validation: NOT_PERFORMED.
- Live authorization: NOT_GRANTED.
