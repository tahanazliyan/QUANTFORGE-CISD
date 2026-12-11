# CISD Event Contract Invariants

- Version: 0.2.0
- Status: DRAFT / NOT_APPROVED
- Companion schema: CISD_EVENT_CONTRACTS.schema.json
- RP-07 domain payload decision: docs/04_SCHEMAS/RP07_PHASE_4B_SOURCE_AND_SWING_PAYLOAD_CONTRACTS.md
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

1. Every event family declares its applicable market/event-time fields in its typed payload; availability time is separate and is not interchangeable with market time. The common envelope does not invent a universal event_time.
2. No decision may consume an event before its availability time.
3. Parent Setup lineage must be acyclic.
4. Child events must not silently change parent identity after creation.
5. Duplicate event detection must be deterministic for identical source data and configuration.
6. A later event may invalidate or supersede an earlier candidate but must not rewrite the earlier event record.
7. All timestamps are normalized to UTC for persistence; original source timezone metadata may be retained separately.
8. Legacy numeric payloads retain their explicit compatibility semantics. New source/structural domain prices use canonical decimal strings and exact decimal/tick arithmetic; binary floating-point epsilon is prohibited.
9. Every rejection and invalid state must preserve machine-readable reason codes.
10. A valid event contract does not authorize a trade; Risk Authorization and Execution contracts remain separate.

## 11. SOURCE_CANDLE_REVISION

1. Logical candle identity is the exact tuple of source/feed identity, canonical instrument identity, timeframe and bar open time.
2. A source revision is immutable. A material OHLC or instrument-specification change creates a new revision; overwrite is prohibited.
3. Exactly one revision identity form is present: provider-issued revision ID or locally assigned monotonic observation revision.
4. Bar open time precedes bar close time, and both boundaries conform to the referenced versioned market/session calendar.
5. A revision used by Swing confirmation must represent a closed candle; forming/current bars are ineligible.
6. OHLC envelope relations are exact: High >= max(Open, Close), Low <= min(Open, Close), and High >= Low.
7. Every OHLC price and tick size is a canonical positive decimal; tick alignment is checked against the historical instrument-specification snapshot using exact decimal arithmetic.
8. Content hash recomputes from the contract-defined canonical revision content. Identical logical key/revision/hash is idempotent; conflicting content under the same immutable identity is quarantined.
9. OBSERVED_RECEIPT requires envelope availability_time and payload source_received_time. SIMULATED_BAR_CLOSE requires explicit availability_assumption_ref. UNKNOWN must not carry fabricated availability_time or pass point-in-time eligibility.
10. Source/feed, instrument, timeframe, calendar and source-lineage references must resolve consistently.

## 12. SOURCE_CORRECTION

1. Original and corrected revision IDs are distinct and resolve to the same logical candle key and source/feed lineage.
2. Original and corrected content hashes differ for a material correction.
3. The corrected revision exists as a separately persisted immutable source revision.
4. Correction reason and provenance are required and resolvable; untrusted or ambiguous corrections are quarantined.
5. OBSERVED_RECEIPT requires the correction's observed receipt timestamp and envelope availability; availability cannot be backdated.
6. A correction never mutates the original source revision, prior Swing, structural event, qualification, decision or consumption record.
7. Directly affected Swing windows are identified by exact source revision membership. Only actual dependent descendants whose predicate inputs changed are invalidated/re-evaluated.
8. Corrected-dataset outputs use a distinct dataset/replay lineage; AS_KNOWN_AT_TIME history remains reproducible.
9. Missing, cyclic or ambiguous dependency lineage fails closed for the affected projection boundary; unrelated descendants are not invalidated by time-range heuristics.

## 13. SWING_CONFIRMATION

1. The source window contains exactly seven unique candle revision IDs in canonical market-time order: three left, pivot, three right.
2. The pivot is exactly the fourth source-window member (zero-based index 3); left and right confirmation counts are each exactly three.
3. All seven revisions resolve to the same canonical instrument, timeframe, source lineage and dataset context.
4. All seven bars are closed, valid, strictly ordered and contiguous under the referenced versioned market/session calendar. Legitimate market closures are not gaps.
5. The pivot time is the pivot candle close time. Confirmation time is the close time of the third right-side candle.
6. SwingHigh requires a unique strict maximum High across all seven candles. SwingLow requires a unique strict minimum Low across all seven candles.
7. An equal High rejects only SwingHigh; an equal Low rejects only SwingLow. High and Low predicates are independent.
8. One outside candle may produce two Swing records with distinct IDs and shared source-window identity. OHLC does not establish intrabar order.
9. Pivot price must equal the pivot revision's High for SWING_HIGH or Low for SWING_LOW, using canonical decimal representation and exact tick alignment.
10. Event availability is no earlier than confirmation time, every required source revision's availability and completion of the actual evaluation.
11. A repaired window appends a new evaluation/result; it does not mutate the earlier incomplete/rejected result or backdate availability.
12. A source correction creates corrected-lineage Swing evidence and does not rewrite the original as-known Swing.

## 14. Tagged Domain Event Envelope

1. Every new domain record contains exactly an envelope and its typed payload.
2. event_type is a required, case-sensitive discriminator and selects exactly one corresponding payload schema.
3. Unknown event types and event-type/payload mismatches fail closed.
4. Envelope and payload reject undeclared properties at their respective closed boundaries.
5. OBSERVED_RECEIPT requires availability_time; source revision/correction records also require their corresponding payload receipt timestamp.
6. SIMULATED_BAR_CLOSE requires availability_time and a versioned availability_assumption_ref. It is a research assumption, not evidence of historical receipt.
7. UNKNOWN omits availability_time and cannot satisfy point-in-time eligibility.
8. Derived Swing records require source_lineage_id and dataset_lineage_id. Source ingestion/correction records require source lineage and do not fabricate replay manifests.
9. recorded_at is persistence time and cannot replace source receipt, market time or availability.
10. The envelope contains no mutable universal status or lifecycle_state. Lifecycle, freshness, eligibility and consumption remain separate append-only facts.
11. The nine legacy root records remain independently valid and are not backfilled with unobserved envelope metadata.

## 15. Required Validator Test Families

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
- Swing strict unique-extreme geometry, exact seven-revision window, dual-pivot identity, calendar continuity and availability ordering.
- Source revision immutability, revision identity alternatives, exact decimal/tick alignment and content-hash integrity.
- Source correction same-logical-key checks, provenance, no-backdating and dependency-scoped invalidation.
- Domain-event discriminator/payload matching, availability-basis conditionals, dataset/source lineage and legacy compatibility.
- HTF bias freshness and alignment.
- Model A/B/C1/C2 required-evidence matrix.
- Parent lineage acyclicity and immutable event history.
- UTC/DST conversion and session-boundary fixtures.


## 15. STRUCTURAL_BREAK

1. Exact confirmed Swing and Swing-derived level are required; non-Swing structural sources are excluded from this baseline.
2. Swing, level, break candle and evaluation stream share instrument, timeframe and compatible source/dataset lineage.
3. Break candle is closed, valid and available by cutoff; source Swing/level is confirmed, eligible and available by cutoff.
4. BULLISH requires SWING_HIGH and strict Close > level; BEARISH requires SWING_LOW and strict Close < level.
5. Equality, one-tick-inside and wick-only penetration do not confirm.
6. Use canonical decimal/tick-size arithmetic; binary floating-point epsilon is prohibited.
7. Raw break is evidence only, not automatically BOS, MSS, transition, CISD or trade authorization.
8. Opposing breaks on the same OHLC candle have no inferable order; same-timeframe state becomes CONFLICTED.

## 16. STRUCTURAL_TRANSITION_SNAPSHOT

1. One immutable snapshot belongs to one instrument/timeframe stream and one source/dataset/replay lineage.
2. Direction is UNKNOWN, NEUTRAL, BULLISH, BEARISH or CONFLICTED; lifecycle/freshness/eligibility are not direction values.
3. HTF Bias projects this exact snapshot and cannot independently reevaluate raw breaks.
4. Directional snapshots require accepted controlling break, complete active opposite-side protection, directional_state_epoch_id and protection_epoch_id.
5. UNKNOWN, NEUTRAL and CONFLICTED do not publish active directionally controlling protection.
6. Same-direction BOS preserves direction and directional_state_epoch_id; accepted initialization/reversal changes the directional epoch.
7. protection_epoch_id changes only when active Protected Level identity changes.
8. Same-candle unordered opposing breaks produce CONFLICTED; no ordering by OHLC, arrival time or arbitrary tie-break.
9. Snapshot availability follows every dependency and evaluation completion.

## 17. BOS_ROLE

1. BOS uses exact newest eligible continuation Swing from RP05-D1, same instrument/timeframe/source lineage.
2. Direction must match pre-state; bullish uses selected SWING_HIGH and strict Close above it; bearish is the mirror.
3. Source break must identify the same Swing and break candle; another raw break cannot be relabelled BOS.
4. No prior CONTINUATION_BOS consumption for that Swing in active directional epoch.
5. Accepted BOS preserves direction and directional epoch, creates a new snapshot and consumes exact Swing once.
6. Protection replacement follows RP05-D3 strengthening-only strict interval; absent candidate retains prior protection; ambiguity fails closed.
7. BOS is not MSS and is not independent source evidence.

## 18. MSS_CANDIDATE and MSS_ROLE_ACCEPTED

1. MSS candidate requires strict closed-bar break of exact active Protected Level against controlling direction.
2. Candidate links protected level/Swing, protection epoch, source break, break candle and pre-break snapshot.
3. Non-protected opposite Swing, inactive protection, equality and wick-only breach are not MSS.
4. Protected-level breach consumes PROTECTED_LEVEL_REVERSAL once even if opposite protection is pending.
5. Pending/incomplete RP-04 protection retains candidate but emits no accepted MSS and cannot satisfy C2.
6. Accepted MSS links exact candidate, pre-break snapshot and accepted opposite-direction transition snapshot.
7. Displacement is independent, not an MSS predicate.
8. C1 does not require MSS; C2 requires eligible direction-matched accepted H1 MSS linked to exact H1 bias transition.
9. A source break shared by transition and MSS counts once.

## 19. CONSUMPTION_RECORDED

1. Consumption is append-only, immutable and purpose-scoped.
2. CONTINUATION_BOS key uses exact Swing + purpose + directional_state_epoch_id.
3. PROTECTED_LEVEL_REVERSAL key uses exact Protected Level + purpose + protection_epoch_id.
4. STRUCTURAL_BREAK_REFERENCE follows RP-02, not RP-05 epoch semantics.
5. Duplicate consumption is idempotent; one object may be consumed for distinct purposes when each predicate passes.
6. No time/retest/reclaim/repeated-close/manual re-arm; a new eligible Swing identity is required.
7. Corrections do not erase history; corrected replay uses separate consumption lineage.


## 20. LIFECYCLE_TRANSITION

1. Lifecycle is an append-only fact scoped to one exact subject reference.
2. LifecycleState is limited to CANDIDATE, CONFIRMED, REJECTED, SUPERSEDED and INVALIDATED.
3. EXPIRED, CONSUMED, STALE and ELIGIBLE are not lifecycle states.
4. A first state may have no predecessor; every later transition links the exact predecessor lifecycle record and prior state.
5. Permitted transitions are validated by the subject-family lifecycle contract and exact policy version; no universal state machine is inferred.
6. SUPERSEDED is not deletion. INVALIDATED requires a causal invalidation record.
7. A correction or conflict appends new lifecycle/invalidation facts; it never rewrites prior history.

## 21. FRESHNESS_ASSESSMENT

1. Freshness is independent of lifecycle and eligibility.
2. FreshnessState is limited to FRESH, STALE, UNKNOWN and NOT_APPLICABLE.
3. Every assessment binds one subject, exact cutoff, assessment time, versioned policy and the exact evidence IDs considered.
4. No numeric TTL, bar-count threshold, heartbeat interval or latency SLO is implied by this contract.
5. FRESH/STALE conclusions require a resolvable versioned policy; missing policy/evidence or UNKNOWN availability cannot be promoted to FRESH.
6. UNKNOWN is not STALE. NOT_APPLICABLE requires an explicit reason.
7. A later observation or policy version creates a new assessment; it cannot rewrite an earlier point-in-time assessment.

## 22. CONSUMER_ELIGIBILITY_DECISION

1. Eligibility is specific to one consumer, subject/evidence set, policy version and evaluation cutoff.
2. EligibilityDecision is limited to ELIGIBLE, INELIGIBLE and PENDING.
3. Every evidence reference must resolve in the declared dataset/replay lineage and have been available by the decision cutoff.
4. UNKNOWN availability, unresolved lineage, ambiguous dependencies or missing required freshness evidence fail closed and cannot produce ELIGIBLE.
5. PENDING denotes an unresolved prerequisite; it is not a substitute for a known failed/invalid condition.
6. INELIGIBLE and PENDING decisions include reason codes.
7. C1/C2 decisions bind the exact H1 structural snapshot/evidence. C2 additionally binds the exact accepted direction-matched H1 MSS and the H1 transition used by bias. H4 remains secondary context and is not a default veto.
8. Model A/B do not acquire a new mandatory HTF gate through generic eligibility.
9. Eligibility is not trade, risk, order or AutoTrading authorization.

## 23. DEPENDENCY_EDGE_RECORDED

1. Each edge represents one direct dependency between two uniquely resolvable typed records.
2. Direct edges are append-only; transitive closure is computed and is not fabricated as direct edges.
3. The dependency graph is acyclic within each dataset/replay lineage.
4. Self-edges, conflicting duplicate edges, unresolved endpoints, incompatible lineage and cycles are rejected/quarantined.
5. Upstream evidence must be causally available before the downstream evaluation cutoff.
6. EventEnvelope causation/correlation metadata does not replace typed dependency edges.

## 24. INVALIDATION_RECORDED

1. Invalidation identifies one exact target, one causal record and the dependency-edge path proving impact.
2. Invalidation propagates only through proven dependency descendants whose predicate inputs are actually affected.
3. Unrelated descendants are not invalidated by time range, symbol or timeframe heuristics.
4. The original record is never deleted or rewritten.
5. Invalidation time/availability cannot be backdated.
6. STALE does not imply INVALIDATED.
7. Missing, cyclic or ambiguous dependency paths block the affected projection boundary; they do not authorize global invalidation.

## 25. REEVALUATION_RECORDED

1. Reevaluation is a separate append-only record linked to an explicit trigger and exact target set.
2. Prior result/decision IDs remain immutable and resolvable.
3. New results use the correct dataset/replay lineage and cannot backdate availability.
4. Only causally affected descendants are reevaluated.
5. Supersession is explicit; a reevaluation record alone does not assert eligibility or correctness.
6. Duplicate delivery is idempotent; conflicting immutable identity/payload is quarantined.

## 26. REPLAY_MANIFEST

1. ReplayMode is limited to AS_KNOWN_AT_TIME and CORRECTED_DATASET; LIVE_FORWARD is not a replay mode.
2. AS_KNOWN_AT_TIME uses only source revisions and evidence available by its declared historical cutoff.
3. CORRECTED_DATASET declares its exact correction/revision basis and uses a distinct dataset lineage.
4. Corrected replay never rewrites or reuses as-known event identity, decision history or consumption lineage.
5. A changed cutoff, source revision set, correction set, contract or policy version creates a new immutable manifest.
6. Replay-derived records reference the exact manifest and output dataset lineage; source ingestion records do not fabricate replay manifests.
7. Simulated bar-close availability remains an explicit assumption, not proof of historical receipt.
8. Identical canonical source revisions, manifest inputs and contract/policy versions must replay deterministically.
