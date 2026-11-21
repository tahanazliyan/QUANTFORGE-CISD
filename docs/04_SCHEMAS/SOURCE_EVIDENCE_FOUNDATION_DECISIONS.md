# QUANTFORGE-CISD — Source Evidence Foundation Decisions

- Document ID: QF-CISD-SOURCE-EVIDENCE-DECISIONS-001
- Version: 1.0.0
- Status: DECIDED / SPECIFICATION INTEGRATION IN PROGRESS
- Work Package: RP-01 — Source Evidence Foundation
- Effective date: 2026-11-21
- Decision authority: ChatGPT under delegated technical decision authority
- Related contracts:
  - `docs/04_SCHEMAS/SWING_CONFIRMATION_CONTRACT.md`
  - `docs/04_SCHEMAS/SWING_CONFIRMATION_DECISION_PROPOSALS.md`
  - `docs/04_SCHEMAS/MARKET_STRUCTURE_EVENT_LIFECYCLE_CONTRACT.md`
  - `docs/04_SCHEMAS/CISD_EVENT_CONTRACTS.schema.json`
  - `docs/04_SCHEMAS/CISD_EVENT_INVARIANTS.md`

## 1. Executive decision

RP-01 establishes the source-evidence rules on which all later market-structure reasoning depends.

The selected baseline is:
1. A SwingHigh or SwingLow must be a unique strict extreme in the existing seven-candle window (3 left, candidate, 3 right).
2. High and Low predicates are evaluated independently; one outside candle may produce two distinct Swing records.
3. An incomplete or discontinuous source window cannot confirm a Swing. After verified repair, the original window may be reevaluated without synthetic candles or backdated availability.
4. Every source candle is an immutable, revision-aware observation with provenance. Historical corrections append revisions and dependent invalidations; they never rewrite what the system previously knew.
5. Every evidence record distinguishes market time from system knowledge/availability time.
6. Historical datasets lacking observed historical receipt times must declare a simulated availability assumption or UNKNOWN availability; they cannot claim exact point-in-time replay.

These are technical baseline decisions under delegated authority. They do not establish profitability, complete implementation, successful tests, or authorization for live trading.

## 2. Evidence reviewed

### 2.1 Platform behavior

- MetaTrader 5 `CopyRates` identifies bar time as the period's opening time and documents the current bar at start position zero. Its copy ordering and data readiness behavior require explicit handling by consumers.
- MQL5 `OnCalculate` documents that a deeper history load or filling historical gaps resets `prev_calculated` to zero, requiring recalculation.
- MetaTrader 5 timeseries documentation describes synchronization and availability limitations; data access may temporarily fail while history is being built or synchronized.
- TradingView's repainting documentation explains that a pivot requiring right-side bars is only recognized after those bars have elapsed, and plotting the pivot back on its origin bar can mislead users about when it became known.

### 2.2 Interpretation boundary

Platform documentation establishes data-access and display behavior; it does not define a universal CISD or ICT swing rule. The 3-left/3-right geometry is a QUANTFORGE project specification, not a claim that all traders use the same pivot definition.

## 3. Decision RP01-D1 — Unique extreme and equal-price ties

**Status: DECIDED**

### Selected rule

For candidate candle (i), evaluate the seven-candle window (i-3) through (i+3), using closed, eligible source candles only.

- SwingHigh: `High[i]` must be strictly greater than every other High in the window.
- SwingLow: `Low[i]` must be strictly less than every other Low in the window.
- If any other candle has the same normalized High, reject only the SwingHigh candidate.
- If any other candle has the same normalized Low, reject only the SwingLow candidate.
- High and Low are evaluated independently.
- Each input price must first pass alignment validation against the tick size applicable to that source candle. Equality comparison uses canonical decimal price representation, not binary floating-point epsilon.
- Do not introduce an ATR or percentage tolerance into Swing identity. Equal High/Low clustering is a separate liquidity algorithm.

### Rationale

A unique strict extreme gives one deterministic pivot candle. Choosing the first or last candle of a plateau introduces arbitrary time-order bias; emitting multiple same-price pivots creates duplicate structural evidence.

### Rejected alternatives

- First/last equal extreme wins: arbitrary tie-breaking and unstable identity.
- Emit every tied candle: duplicates one price level as multiple independent pivots.
- Merge plateau into a composite pivot: requires a separate multi-candle event model and timing convention, not justified for this baseline.
- Apply a broad tolerance: conflates pivot identity with Equal High/Low clustering and makes behavior instrument/volatility dependent.

### Consequences

A flat plateau may yield no Swing of the tied type. This is intentional. Equal-level liquidity detection remains a separate consumer and may use its own approved tolerance.

## 4. Decision RP01-D2 — Dual-pivot outside candle

**Status: DECIDED**

### Selected rule

Evaluate SwingHigh and SwingLow independently. If the same candidate candle is simultaneously the unique strict maximum High and unique strict minimum Low of the same valid seven-candle window, emit two records:

- one `SWING_HIGH`;
- one `SWING_LOW`.

The records must have different IDs because pivot type is part of identity. They share the candidate candle identity and source-window identity.

### Rationale

Both extremes are valid observed facts. Rejecting both discards information. Choosing one based on candle body/direction adds an unsupported heuristic.

### Rejected alternatives

- Reject both: discards valid range information.
- Prefer candle direction/body: unsupported directional inference.
- Infer High-before-Low or Low-before-High from OHLC: impossible because OHLC does not encode intrabar ordering.
- Require tick data for all baseline Swing detection: unnecessary dependency for a bar-based geometry; ordered tick evidence may be used by a future separately versioned enhancement.

### Consequences

Two Swing records from one candle do not establish an ordered path. Downstream logic must treat same-candle dual-side interactions as unordered unless authoritative ordered tick data and a separately approved policy resolve the sequence.

## 5. Decision RP01-D3 — Data gaps, calendar continuity and recovery

**Status: DECIDED**

### Selected rule

A candidate window is ineligible if any required source candle is missing, duplicated, out of order, unclosed, malformed, or inconsistent with the applicable symbol/timeframe trading calendar.

Continuity is evaluated against a versioned market/session calendar, not by blindly requiring a fixed wall-clock interval. Legitimate weekends, holidays, session breaks and instrument-specific closures are not data gaps.

After a gap is repaired:
1. Preserve the original incomplete/rejected evaluation.
2. Reconstruct the exact expected source sequence from the applicable calendar.
3. Require seven actual, valid, closed source candles with consistent symbol, timeframe and source lineage.
4. Reevaluate the original candidate only when the full window is available.
5. Append a new evaluation result; never mutate the earlier result.
6. Set the new result's availability no earlier than the actual availability of all required source revisions and the completion of the new evaluation.
7. Never insert, interpolate or synthesize OHLC candles.

### Rationale

This allows legitimate recovery without fabricating market evidence or rewriting the system's historical knowledge.

### Rejected alternatives

- Permanently abandon every candidate touching a gap: loses recoverable valid evidence.
- Fill gaps synthetically: may manufacture or erase extrema.
- Substitute the next available bar: changes the defined seven-bar geometry.
- Backdate a repaired result to the nominal third-right-bar close: introduces lookahead into as-known replay.

### Consequences

A recovered Swing may become available materially later than its market pivot and nominal confirmation close. Any historical test that ignores this delay must declare its availability assumption.

## 6. Decision RP01-D4 — Immutable candle revisions and correction lineage

**Status: DECIDED**

### Selected rule

A candle is not a mutable row. It is an immutable source observation/revision.

Canonical logical candle key:
- source/feed identity;
- canonical instrument identity;
- timeframe;
- bar open time.

A specific candle revision additionally carries:
- source revision identifier when the provider supplies one;
- otherwise a locally assigned monotonic observation revision within that logical candle key;
- normalized OHLC and applicable instrument-spec snapshot;
- content hash;
- source provenance;
- source-received/observed time;
- system-recorded time;
- availability basis and data-quality status.

Repeated identical observations may be deduplicated by the canonical key, revision identity and content hash. A changed OHLC or material source metadata creates a new revision; it must not overwrite the prior revision.

When a correction is accepted:
1. Append a correction record with old/new revision references, content hashes, source identity, provenance, reason and actual receipt/availability time.
2. Identify every Swing whose seven-candle source window contains the corrected revision.
3. Append invalidation/supersession records for affected derived evidence and transitively dependent records whose validity changes.
4. Recompute using a distinct corrected dataset/revision lineage.
5. Preserve the original as-known replay exactly as it could have been produced before the correction arrived.
6. Never rewrite an already emitted qualification or trade-decision record.
7. If correction provenance is incomplete, inconsistent or untrusted, quarantine it; do not silently apply it.

A correction to a candle outside a Swing's seven-candle source window must not invalidate that Swing merely because it is nearby in time.

### Source mixing rule

A seven-candle Swing window must use one declared source/feed lineage. Do not silently splice bars from different providers to fill a gap. A fallback feed creates a separately identified dataset lineage and must pass its own calendar, price-scale, session and provenance checks.

### Rationale

This preserves both operational truth (what was known then) and corrected historical truth (what a later source revision reports).

### Rejected alternatives

- In-place historical mutation: destroys point-in-time reproducibility.
- Ignore all corrections: corrupts corrected-data research.
- Retroactively apply corrected values to earlier decisions: lookahead bias.
- Invalidate only the directly affected Swing: leaves descendants based on invalid evidence.
- Mix providers silently: creates hidden discontinuities and ambiguous provenance.

## 7. Decision RP01-D5 — Temporal availability and historical-data epistemology

**Status: DECIDED**

Every source candle and derived evidence record must distinguish:

- `event_time`: market-time location of the bar/pivot.
- `confirmation_time`: market-time completion of the required confirmation, where applicable.
- `source_received_time`: when this source revision was actually observed/received by the ingestion system.
- `availability_time`: earliest time the complete required inputs were available and the event could validly be emitted; never earlier than required source receipt/availability, bar closure and computation completion.
- `recorded_time`: when the event was durably persisted.
- `evaluation_as_of_time`: cutoff used by a consumer/replay.

### Availability basis

Every dataset/replay must declare one of:

- `OBSERVED_RECEIPT`: historical source receipt/availability timestamps are observed and retained.
- `SIMULATED_BAR_CLOSE`: the research harness explicitly assumes a source bar becomes available at its scheduled close. This is a simulation assumption, not proof of historical receipt timing.
- `UNKNOWN`: availability cannot be established.

Rules:
- Live decisions require observed current source availability and completed bars.
- Point-in-time historical claims require `OBSERVED_RECEIPT`, or must be explicitly described as assumption-based.
- `SIMULATED_BAR_CLOSE` is allowed for controlled bar-based research only when declared in the dataset manifest and applied consistently.
- `UNKNOWN` availability cannot qualify an event for a point-in-time decision; fail closed for that evaluation.
- A bulk historical download today must not be represented as if the system received each bar at its historical close unless that is explicitly a simulation assumption.
- A repaired bar's availability cannot be backdated to its original market close.

### Rationale

This prevents a subtle but serious false claim: a dataset may contain a historical value without proving that the system could have known that value at the historical time.

## 8. Source integrity admission rules

A source candle is eligible only if all applicable checks pass:

1. Symbol and timeframe match the declared dataset.
2. Bar open time and expected close boundary are valid under the versioned calendar.
3. The bar is closed; the forming bar is never used for Swing confirmation.
4. OHLC values are finite.
5. `High >= max(Open, Close)`, `Low <= min(Open, Close)`, and `High >= Low`.
6. Each price is aligned to the tick size applicable to that candle's instrument-spec revision.
7. Source ordering and logical candle identity are unambiguous.
8. Duplicate/conflicting revisions are resolved by explicit revision lineage, never arrival-order guessing.
9. Source/feed lineage is known; provider switching is explicit.
10. Availability basis and timestamps are recorded.
11. Calendar continuity is evaluated with a versioned session calendar.
12. Rejected/quarantined inputs retain machine-readable reason codes and are not silently discarded.

A malformed or unavailable input must not be converted into a valid Swing by downstream logic.

## 9. MQL5 ingestion implications

- `CopyRates` position zero is the current, potentially incomplete bar; Swing input must use closed bars only.
- Do not assume the returned physical array order is the same as logical series indexing. Normalize ordering explicitly and bind each record by symbol, timeframe and bar open time.
- Treat `CopyRates` returning -1 or an incomplete count as unavailable data, not as an empty market.
- MQL5 may rebuild history or fill gaps; a history reset/reload must trigger deterministic revalidation of affected windows.
- Persist raw broker/server timestamps and the conversion/calendar metadata used to normalize them to UTC. Do not infer UTC from the local PC clock.
- Preserve symbol tick-size/specification snapshots applicable to the historical bar; current symbol properties must not automatically be assumed to describe all historical periods.

## 10. Implementation contract changes required later

Do not change the JSON Schema in this work package. RP-07 will incorporate the approved semantic decisions into typed schemas.

Expected schema additions/clarifications:
- Candle logical key and revision identity.
- Source/feed identifier and canonical instrument identity.
- Content hash and instrument-spec revision/tick-size provenance.
- Source-received time, recorded time, availability basis and data-quality status.
- Correction record and source-revision lineage.
- Dataset manifest with source identity, calendar version, availability basis and revision policy.
- Swing source-window revision IDs and deterministic identity.
- Explicit rejection/quarantine reason codes.

Expected invariant/test families:
- Strict unique extrema and independent high/low evaluation.
- Dual-pivot identity and no inferred intrabar order.
- Tick alignment and canonical price equality.
- Calendar-aware continuity and missing/duplicate/out-of-order bars.
- Repair re-evaluation without synthetic data or backdated availability.
- Source mixing rejection.
- Revision append-only behavior and dependency-closure invalidation.
- As-known versus corrected replay.
- Unknown/simulated/observed availability gating.
- Deterministic identity and replay across input ordering.

## 11. Limitations and deferred matters

The following are not resolved by RP-01:
- Provider-specific source trust ranking and failover policy beyond the no-silent-mixing rule.
- Exact broker/session calendar registry and historical DST source for every instrument.
- Historical tick-size/specification change source when the broker does not publish archived specifications.
- Correction retention/archival duration.
- Tick-level Swing enhancement.
- Statistical profitability or optimality of the 3/3 pivot geometry.

These are explicitly DEFERRED until source/vendor evidence or a concrete implementation requirement is available. They do not block the deterministic bar-based baseline, provided unknown provenance is handled fail-closed.

## 12. Acceptance and status

- RP01-D1: DECIDED.
- RP01-D2: DECIDED.
- RP01-D3: DECIDED.
- RP01-D4: DECIDED.
- RP01-D5: DECIDED.
- Source admission rules: SPECIFIED.
- Parent Swing contract integration: REQUIRED IN THIS WORK PACKAGE.
- JSON Schema implementation: DEFERRED TO RP-07.
- Reference-model implementation: NOT_STARTED.
- Structural tests: NOT_CREATED.
- Local Windows execution: NOT_EXECUTED.
- Independent review: NOT_COMPLETED.
- Empirical strategy validation: NOT_PERFORMED.

No claim of strategy profitability or live readiness is made.
