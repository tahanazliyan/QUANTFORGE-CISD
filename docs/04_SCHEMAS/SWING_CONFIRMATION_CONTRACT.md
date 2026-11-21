# Swing Confirmation Contract

- Contract ID: QF-CISD-SWING-001
- Version: 0.3.0
- Status: DECIDED BASELINE / RP-01 THROUGH RP-06 INTEGRATED / RP-07 PAYLOAD INTEGRATED / REFERENCE MODEL PENDING
- Branch: assistant/direct-development
- Scope: confirmed swing-high and swing-low evidence for liquidity levels and market structure
- Related:
  - `docs/04_SCHEMAS/CISD_EVENT_INVARIANTS.md`
  - `docs/04_SCHEMAS/CISD_EVENT_CONTRACTS.schema.json`
  - `docs/08_VALIDATION/CISD_REFERENCE_MODEL_COVERAGE_MATRIX.md`

## 1. Purpose and Non-Goals

Define a deterministic, point-in-time contract for confirming swing pivots without lookahead. This contract does not define Equal High/Low clustering, market-structure break semantics, liquidity consumption, or trade entry rules.

A swing is structural evidence only. Its existence does not authorize a trade.

## 2. Existing Strategy Parameters

The project strategy notes specify:

- Left confirmation bars: 3.
- Right confirmation bars: 3.
- A pivot is unavailable until all three right-side candles have closed.
- Only completed candles may participate.
- No lookahead and no retroactive availability.

These parameters are carried forward without changing their values.

## 3. Normative Pivot Geometry

For a candidate candle at index `i`, inspect the seven-candle window:

- Left set: `i-3, i-2, i-1`.
- Candidate: `i`.
- Right set: `i+1, i+2, i+3`.

Normative swing-high predicate:

`High[i] > High[j]` for every other candle `j` in the seven-candle window.

Normative swing-low predicate:

`Low[i] < Low[j]` for every other candle `j` in the seven-candle window.

Strict inequalities are the selected tie policy: if another candle shares the candidate's normalized High or Low, reject only the corresponding pivot type. This avoids silently selecting one candle from a plateau.

A candle may satisfy both strict predicates. If so, emit two distinct Swing records with a shared source window; do not infer intrabar order from OHLC.

## 4. Temporal Contract

The following timestamps are distinct:

- `pivot_time`: close time of the candidate candle.
- `confirmation_time`: close time of the third right-side candle (`i+3`).
- `availability_time`: no earlier than the latest availability timestamp among the seven source revisions, `confirmation_time`, and completion of the actual evaluation. A repaired or late-arriving dependency must never be backdated.

A swing must not be emitted before all seven candles are closed and their data is available. The pivot must never be backdated as if it were known at `pivot_time`.

The event's source window is immutable and must retain the seven source candle IDs or an equivalent content-addressed source reference.

## 5. Input Integrity

A candidate window is eligible for evaluation only when:

1. All seven revisions belong to the same canonical instrument, timeframe, and declared source/feed lineage.
2. All seven candles are closed.
3. Candle open/close times are strictly ordered.
4. Each candle's OHLC envelope and tick alignment are valid.
5. The sequence is contiguous according to the timeframe's bar calendar.
6. No source candle revision is duplicated; provider switching or fallback creates a distinct dataset/source lineage rather than silently mixing feeds.
7. All source timestamps and availability timestamps are normalized to UTC for persistence.

If a bar is missing, duplicated, out of order, unclosed, or from a different symbol/timeframe, the validator must not emit a confirmed pivot from that window. It must return a machine-readable rejection reason. After verified repair, reevaluate only the complete original window using actual candles; preserve the earlier evaluation and never backdate availability. No synthetic candle may be inserted.

## 6. Identity and Immutability

A pivot identity must be deterministic for identical source candle revision IDs, canonical instrument, timeframe, pivot type, source/dataset lineage, and contract version.

Once emitted, the pivot record is immutable. A later data correction must be represented as a correction/supersession event with provenance; it must not silently rewrite the original event.

The pivot record should retain:

- pivot ID
- symbol
- timeframe
- pivot type (`SWING_HIGH` or `SWING_LOW`)
- pivot price
- pivot candle ID
- left/right confirmation counts
- source window candle IDs or source hash
- pivot time
- confirmation time
- availability time
- contract version
- validation state / reason codes

## 7. Proposed State Model

- `CANDIDATE`: center candle has sufficient left context but right confirmation is incomplete.
- `CONFIRMED`: all seven source candles are closed, available, contiguous and satisfy the selected strict predicate.
- `REJECTED`: window or pivot predicate fails.
- `INVALIDATED`: later verified source correction invalidates the previously emitted evidence; retain original event and append correction.
- `SUPERSEDED`: a later lifecycle rule explicitly supersedes the pivot. This state must not be inferred merely because a newer pivot appears.

Only `CONFIRMED` pivots may be consumed by downstream LiquidityLevel or Market Structure logic.

## 8. Required Deterministic Tests

The following tests are required for the selected baseline:

1. Strict swing-high detection.
2. Strict swing-low detection.
3. No confirmation before the third right-side close.
4. Availability time is not earlier than the latest source availability.
5. Equal-high plateau rejection under strict tie policy.
6. Equal-low plateau rejection under strict tie policy.
7. Dual high/low outside candle according to approved policy.
8. Unclosed source candle rejection.
9. Missing bar / timeframe discontinuity rejection.
10. Duplicate and out-of-order source candle rejection.
11. Mixed symbol/timeframe rejection.
12. Tick misalignment and invalid OHLC rejection.
13. Deterministic pivot identity for identical inputs.
14. No retroactive availability after replay.
15. Source correction appends a new audit event without mutating prior evidence.

## 9. Decision Status — RP-01 Resolved

The former proposal-only D1-D4 blocking list is superseded by the normative RP-01 decisions in Section 11 and `SOURCE_EVIDENCE_FOUNDATION_DECISIONS.md`.

- D1 strict unique extrema and independent tie rejection: DECIDED.
- D2 independent dual-pivot outside candle: DECIDED.
- D3 calendar-aware gap handling and repair reevaluation: DECIDED.
- D4 immutable source revisions and correction lineage: DECIDED.
- D5 temporal availability basis and no-backdating: DECIDED.

No strategy-owner approval is implied beyond the delegated technical decision authority recorded in RP-01. Implementation, schema validation, reference-model tests and local execution remain separate evidence gates.

## 10. Implementation and Acceptance Gate

This contract is a decided semantic baseline. It is not evidence that the reference model or production engine is implemented.

Acceptance requires:

- strict seven-candle predicates and tie behavior implemented exactly;
- source revision, calendar, tick-size and lineage integrity enforced;
- availability and correction/replay invariants enforced;
- deterministic positive, negative and boundary tests created and passing;
- full JSON Schema and semantic validation;
- local execution evidence and independent review.

## 11. RP-01 Resolution — Normative Baseline (v0.2.0)

The decisions in `docs/04_SCHEMAS/SOURCE_EVIDENCE_FOUNDATION_DECISIONS.md` are normative for this contract and supersede conflicting proposal-only wording in earlier versions.

### 11.1 D1 — Unique strict extrema

- SwingHigh requires the candidate High to be strictly greater than every other High in the seven-candle window.
- SwingLow requires the candidate Low to be strictly less than every other Low in the seven-candle window.
- An equal High rejects only SwingHigh; an equal Low rejects only SwingLow.
- Validate each price against the tick size applicable to that candle. Compare canonical decimal prices, not binary floating-point epsilon.
- Equal High/Low clustering remains a separate liquidity feature.

### 11.2 D2 — Independent dual-pivot evaluation

High and Low predicates are independent. One candle may emit both a SwingHigh and SwingLow when it is simultaneously the unique strict maximum High and unique strict minimum Low. The two records have distinct IDs and a shared source-window identity. No OHLC-derived intrabar ordering is permitted.

### 11.3 D3 — Calendar-aware gap handling

- Evaluate continuity against a versioned symbol/session calendar.
- Legitimate market closures are not missing bars.
- Missing, duplicate, out-of-order, unclosed or malformed source windows cannot confirm a Swing.
- After verified repair, reevaluate only the complete original seven-candle window using actual candles.
- Preserve the earlier incomplete/rejected evaluation; append the new result.
- Never synthesize candles or backdate availability.

### 11.4 D4 — Revision-aware source history

Each candle is an immutable source observation/revision. Its logical key is source/feed identity, canonical instrument identity, timeframe and bar open time. A new content revision never overwrites an earlier observation.

Corrections append source-revision and correction records, invalidate only affected Swing windows and their true dependent descendants, and produce a separately versioned corrected-data replay. The original as-known replay remains reproducible. A seven-candle window must not silently mix source providers.

### 11.5 D5 — Availability basis

Source and derived evidence distinguish event time, confirmation time, source-received time, availability time, recorded time and evaluation cutoff.

Every dataset declares `OBSERVED_RECEIPT`, `SIMULATED_BAR_CLOSE` or `UNKNOWN` availability basis. Simulated bar-close availability is an explicit research assumption, not proof of historical receipt. Unknown availability cannot qualify a point-in-time decision. Live decisions require actual current source availability.

### 11.6 MQL5 implementation constraints

- The current/forming bar at CopyRates start position zero is ineligible for Swing confirmation.
- Normalize CopyRates array ordering explicitly.
- Incomplete history retrieval is unavailable data, not a valid empty window.
- History reload/gap repair triggers deterministic revalidation.
- Preserve raw broker/server timestamps and explicit timezone/calendar conversion provenance.
- Historical tick-size/specification snapshots are required; current symbol properties must not be blindly projected backward.

### 11.7 Implementation boundary

The JSON Schema is intentionally unchanged in RP-01. Schema, invariant and reference-model changes are deferred to RP-07 after the dependency-ordered semantic packages are resolved. Tests must be authored before implementation is considered complete; local test execution remains a separate evidence gate.
