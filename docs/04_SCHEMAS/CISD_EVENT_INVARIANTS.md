# CISD Event Contract Invariants

- Version: 0.1.0
- Status: DRAFT / NOT_APPROVED
- Companion schema: CISD_EVENT_CONTRACTS.schema.json
- Source specification: docs/03_STRATEGY/CISD_STRATEGY_SPECIFICATION.md

JSON Schema validates object shape and primitive constraints. The following cross-field, temporal, and domain invariants require application-level validators and deterministic tests. A schema-valid object is not automatically a semantically valid trading event.

## 1. CandleSnapshot

1. open_time < close_time.
2. availability_time must be greater than or equal to close_time for a completed candle.
3. high >= max(open, close).
4. low <= min(open, close).
5. high >= low.
6. Every OHLC price must be aligned to the symbol tick size within the configured numeric tolerance.
7. classification must agree with Open/Close after tick-size normalization.
8. is_closed must be true for every candle used to confirm a strategy event.

## 2. DeliveryRun

1. start_time <= end_time <= availability_time.
2. candle_count must be between 1 and 200.
3. A BEARISH run contains only bearish candles; a BULLISH run contains only bullish candles.
4. For BEARISH run, run_extreme is the minimum Low across its member candles.
5. For BULLISH run, run_extreme is the maximum High across its member candles.
6. Origin equals Open of the chronologically first candle in the run.
7. An update to run_extreme within the same run must not mutate Origin.
8. A run marked SUPERSEDED must identify the successor run when that successor is known.
9. A run exceeding the supported scan bound must not produce a normal confirmed CISD event.

## 3. CISDEvent

1. Referenced run_id must resolve to a DeliveryRun with matching symbol, timeframe and direction relationship.
2. confirmation_time must be at or after the end of the referenced delivery run.
3. availability_time must be at or after confirmation_time.
4. confirmation_type must be CLOSED_BAR_CLOSE.
5. For BULLISH event, confirmation_close > origin.
6. For BEARISH event, confirmation_close < origin.
7. Confirmation candle must be closed and its ID must resolve to the exact source candle.
8. The event must not be emitted from a wick-only crossing.
9. Event identity is immutable; corrections are appended as new events rather than rewriting historical event content.

## 4. LiquidityLevel

1. created_time <= availability_time.
2. The level must be available before the penetration_time of any sweep that references it.
3. A CONSUMED level cannot create a second independent confirmed sweep unless an explicit re-arm event/policy permits it.
4. A swing level's availability must include the completion of all three right-side confirmation bars.
5. PDH/PDL and session levels must be calculated from the correct versioned calendar and source interval.
6. Level price and source provenance must remain immutable; lifecycle transitions are appended/audited.

## 5. SweepEvent

1. Referenced level_id must resolve to a level with matching symbol.
2. level availability_time < penetration_time.
3. penetration_time <= reclaim_time <= availability_time.
4. reclaim_bars_elapsed must be between 0 and 3 inclusive.
5. The penetration amount must meet the configured 0.02 × ATR minimum using the ATR snapshot available at penetration time.
6. Reclaim candle must be closed and its Close must be back inside the swept level.
7. For a bullish reversal sweep of sell-side liquidity, price must penetrate below the level and reclaim above/inside it according to the level-side convention.
8. For a bearish reversal sweep of buy-side liquidity, price must penetrate above the level and reclaim below/inside it according to the level-side convention.
9. A sweep cannot be confirmed if reclaim is missing, occurs after the configured window, or uses future data.
10. A confirmed sweep's source prices, timestamps and level identity are immutable.

Note: The exact strict/inclusive boundary convention for a close exactly equal to a level must be explicitly fixed in the implementation test suite before coding.

## 6. DisplacementEvidence

1. candle_range > 0.
2. body_ratio = body_size / candle_range within numeric tolerance.
3. body_size >= 0.8 × ATR snapshot.
4. body_ratio >= 0.60.
5. ATR snapshot must be computed only from data available before the candidate candle.
6. Direction must agree with the linked CISD event.
7. Missing, stale or invalid ATR must not be treated as a passing displacement.

## 7. FVGEvent

1. lower_boundary < upper_boundary.
2. width = upper_boundary - lower_boundary within numeric tolerance.
3. Bullish FVG must satisfy Low[t] > High[t-2].
4. Bearish FVG must satisfy High[t] < Low[t-2].
5. FVG width must be >= 0.05 × the point-in-time ATR snapshot.
6. FVG availability must be after the third candle close that confirms the pattern.
7. For Model C, FVG must be formed after the linked qualifying sweep.
8. For Model C, FVG confirmation must occur no later than three completed bars after CISD confirmation on the configured evaluation timeframe.
9. Mitigation state must not be inferred from bars later than the evaluation timestamp.
10. Mitigation boundary semantics remain OPEN; no production validator may assume touch/midpoint/full-fill until the decision is approved.

## 8. HTFBiasSnapshot

1. as_of_time <= availability_time.
2. Method must be CONFIRMED_MARKET_STRUCTURE.
3. Source swing and break events must have been available by the snapshot's availability_time.
4. Bias must not be derived from an unclosed HTF candle or an unconfirmed swing.
5. Neutral, Unknown, Stale, Conflicted and Invalidated are distinct states.
6. A Model C qualification requires BULLISH bias for BULLISH direction and BEARISH bias for BEARISH direction.

## 9. ModelQualification

1. All referenced event IDs must resolve and share compatible symbol, timeframe relationships and Parent Setup lineage.
2. evaluation_time must not precede the availability_time of any evidence used in the decision.
3. Model A must not require sweep, displacement, FVG or HTF bias as mandatory gates.
4. Model B requires valid sweep and CISD evidence.
5. Model C1 requires Model B evidence, displacement, FVG and aligned HTF bias; MSS is optional.
6. Model C2 requires all C1 evidence plus qualifying MSS.
7. A rejected or invalid decision must include at least one reason code.
8. A qualified decision must include all evidence references required by its model.
9. Configuration and model version must be immutable identifiers; a changed rule creates a new version.

## 10. Global Temporal and Lineage Invariants

1. Every event has an event time and an availability time; these are not interchangeable.
2. No decision may consume an event before its availability time.
3. Parent Setup lineage must be acyclic.
4. Child events must not silently change parent identity after creation.
5. Duplicate event detection must be deterministic for identical source data and configuration.
6. A later event may invalidate or supersede an earlier candidate but must not rewrite the earlier event record.
7. All timestamps are normalized to UTC for persistence; original source timezone metadata may be retained separately.
8. Floating-point comparisons use symbol tick-size normalization or a documented numeric tolerance.
9. Every rejection and invalid state must preserve machine-readable reason codes.
10. A valid event contract does not authorize a trade; Risk Authorization and Execution contracts remain separate.

## 11. Required Validator Test Families

- OHLC envelope and tick alignment.
- Candle classification and doji boundaries.
- Run origin immutability and extreme update.
- 200-candle limit boundaries.
- CISD close-only confirmation.
- Sweep known-before-penetration and reclaim-window boundaries.
- Consumed-level duplicate prevention.
- ATR point-in-time calculation and missing data.
- Displacement ratio and body thresholds.
- FVG geometry, ordering and three-bar post-CISD window.
- Swing three-right-bar availability.
- HTF bias freshness and alignment.
- Model A/B/C1/C2 required-evidence matrix.
- Parent lineage acyclicity and immutable event history.
- UTC/DST conversion and session-boundary fixtures.
