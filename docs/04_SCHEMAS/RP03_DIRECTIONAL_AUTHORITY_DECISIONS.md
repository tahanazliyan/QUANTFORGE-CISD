# RP-03 — Directional State Authority: Decision Record

- Decision Record ID: QF-CISD-RP03-DIRECTIONAL-AUTHORITY-001
- Version: 1.0.0
- Package: RP-03 — Directional State Authority
- Status: DECIDED / SPECIFICATION INTEGRATION COMPLETE / IMPLEMENTATION PENDING
- Decision authority: Delegated technical and strategy-semantic authority under QF-CISD-GOV-TECH-AUTHORITY-001
- Prerequisites: RP-01 Source Evidence Foundation; RP-02 Break Reference Semantics
- Branch: assistant/direct-development

## 1. Executive decision

Structural Transition is the sole canonical authority for directional market structure within one symbol/timeframe stream. HTF Bias is a derived, immutable projection of that exact Structural Transition snapshot plus explicitly versioned consumer eligibility/freshness metadata. HTF Bias MUST NOT independently re-evaluate raw breaks or maintain a competing directional state.

H1 and H4 remain independent state streams. H1 is the mandatory primary directional gate for Model C1/C2. H4 is secondary context only: it neither replaces missing H1 nor overrides/vetoes a valid H1 direction by default. H1/H4 disagreement is cross-timeframe context, not same-timeframe structural conflict.

A counter-directional break of a non-protected Swing is evidence only and does not reverse the controlling direction. A direction reversal requires an eligible closed-bar break of the active Protected Level under the versioned transition policy. Exact protected-level selection and protection-completeness/initialization mechanics remain RP-04 dependencies.

## 2. Decisions

### RP03-D1 — Canonical directional authority
**DECIDED.** Structural Transition owns the canonical per-symbol, per-timeframe directional state and transition history. HTF Bias consumes the exact immutable StructuralTransitionSnapshot ID and may add only separately typed projection/consumer metadata. It cannot independently select raw Swing references, independently interpret raw breaks, or publish a conflicting direction for the same source snapshot/policy version.

Rejected: HTF Bias independently flips on any latest opposite Swing break; two independent directional engines with apparently equivalent state enums; treating CISD as a substitute for structural transition evidence.

### RP03-D2 — Direction versus lifecycle/freshness domains
**DECIDED.** The canonical structural directional domain is UNKNOWN, NEUTRAL, BULLISH, BEARISH, CONFLICTED.

- UNKNOWN: insufficient, unavailable or unreliable evidence for a valid conclusion.
- NEUTRAL: sufficient valid structure is observable but no controlling direction is established.
- CONFLICTED: valid same-timeframe evidence cannot be deterministically ordered/reconciled.

STALE, INVALIDATED, SUPERSEDED and consumer eligibility are not directional values. They belong to separately typed lifecycle/freshness/eligibility domains. A source correction does not mean the market direction changed; a stale snapshot does not mean the market became neutral or reversed. Exact JSON Schema representation and migration are deferred to RP-07; freshness thresholds and correction propagation remain RP-06.

### RP03-D3 — Direction transition authority
**DECIDED.**
- A raw StructuralBreakEvent is evidence, not a directional transition by itself.
- In BULLISH, a bearish break of a non-protected SwingLow is counter-directional evidence and MUST NOT reverse direction.
- In BEARISH, a bullish break of a non-protected SwingHigh is counter-directional evidence and MUST NOT reverse direction.
- An accepted reversal requires a strict closed-bar break of the currently active Protected Low (BULLISH to BEARISH) or Protected High (BEARISH to BULLISH), with exact source IDs and effective protected-level/transition policy.
- A same-direction break is not automatically BOS or a protected-level update; continuation/BOS and re-arm semantics remain RP-05.
- A protected-level break is reversal evidence/candidate; final acceptance remains subject to RP-04 protected-level identity, initialization and protection-completeness gates. No undocumented fallback level is permitted.

A later opposite break never rewrites an earlier transition. A valid transition appends a new transition linked to its predecessor and exact source break.

### RP03-D4 — Same-timeframe ordering and conflict
**DECIDED.**
- Structural events are ordered by canonical timeframe bar sequence / break-candle identity and market event time, not source arrival, processing order, database insertion order, event ID or confirmation latency.
- Events from strictly ordered, distinct closed bars may be evaluated in market sequence, provided each event was available by its own evaluation cutoff and all prerequisites pass.
- Two opposing break events attributed to the same OHLC candle have no inferable intrabar order. The baseline bar-based engine MUST NOT invent order from candle body, wick shape, event arrival or arbitrary tie-break.
- Individually valid opposing evidence for one timeframe/snapshot that cannot be ordered produces CONFLICTED and blocks directional consumers for that snapshot.
- H1/H4 disagreement is not a same-timeframe conflict.
- Tick-level intrabar ordering is not enabled; any future tick-based resolution requires a separately versioned policy and source-integrity contract.
- Repeated identical event processing is idempotent. Late evidence cannot reorder or rewrite an earlier as-known snapshot.

### RP03-D5 — HTF Bias is a projection
**DECIDED.** An HTFBiasSnapshot MUST reference exactly one immutable StructuralTransitionSnapshot from the same symbol, timeframe and source/replay lineage. Its directional value is projected from that snapshot; it must not independently infer direction from a separate raw Swing/Break selector.

Projection may add consumer-specific freshness/eligibility, policy/configuration version, reason codes, evaluation cutoff and source lineage. It may not silently change structural direction. UNKNOWN, NEUTRAL or CONFLICTED source state cannot project to BULLISH/BEARISH. Freshness/invalidation metadata are orthogonal and do not mutate the historical source snapshot.

### RP03-D6 — H1/H4 and Model C
**DECIDED.**
- H1 and H4 each maintain independent Structural Transition and HTF projection streams.
- H1 is the primary and mandatory directional gate for Model C1 and Model C2.
- H4 is secondary descriptive context. It may be recorded/displayed but does not replace missing/invalid H1, override H1, or veto an otherwise eligible H1 direction by default.
- H1/H4 disagreement is cross-timeframe context, not intra-timeframe CONFLICTED.
- No majority vote, weighted confluence score, synthetic multi-timeframe Swing sequence, or automatic H4 veto is baseline.
- Model C1 requires H1 directional state aligned with setup direction, plus existing Model B, Displacement and FVG requirements. Model C2 requires C1 plus its separately governed MSS requirement.
- Model A and Model B do not gain a mandatory HTF gate from RP-03.
- Any future H4 veto/confirmation rule requires a new explicit versioned consumer policy and empirical evaluation.

### RP03-D7 — Point-in-time projection and immutability
**DECIDED.** Structural Transition and HTF projection use only evidence available by their explicit cutoff. Projection availability cannot precede the source snapshot or any added dependency. Late H1/H4 updates create later projections/qualifications; they cannot rewrite prior as-known snapshots or ModelQualification decisions. Identical canonical inputs, cutoff, dataset lineage and policy versions must replay deterministically.

## 3. Normative authority matrix

| Concern | Canonical owner | Rule |
|---|---|---|
| Swing confirmation | Swing Confirmation | RP-01 |
| Raw break reference | Break Reference Selector | RP-02 |
| Directional state | Structural Transition | Sole per-symbol/timeframe authority |
| Protected-level identity | Protected-level selector | RP-04 |
| Continuation/BOS | Continuation selector and role policy | RP-05 |
| Freshness/correction lifecycle | Lifecycle/consumer eligibility policies | RP-06 |
| HTF directional projection | HTF Bias | Exact StructuralTransitionSnapshot projection |
| Model C direction gate | Model qualification | H1 required; H4 context only |

## 4. Baseline transition matrix

| Current structural state | Evidence | Structural result |
|---|---|---|
| UNKNOWN | Insufficient/unreliable evidence | UNKNOWN |
| UNKNOWN | Sufficient valid observable structure, no controlling transition | NEUTRAL only when RP-04 observability/initialization gates pass |
| NEUTRAL | Eligible accepted bullish controlling transition | BULLISH |
| NEUTRAL | Eligible accepted bearish controlling transition | BEARISH |
| BULLISH | Bearish break of non-protected SwingLow | BULLISH + counter-directional evidence |
| BEARISH | Bullish break of non-protected SwingHigh | BEARISH + counter-directional evidence |
| BULLISH | Accepted break of active Protected Low | BEARISH, subject to RP-04 acceptance/protection gates |
| BEARISH | Accepted break of active Protected High | BULLISH, subject to RP-04 acceptance/protection gates |
| Any | Unordered opposing same-timeframe evidence | CONFLICTED |
| Any | Freshness threshold exceeded | Structural direction unchanged; separate freshness/eligibility result |
| Any | Verified source correction | Append-only invalidation/supersession; no directional interpretation implied |

## 5. Cross-contract resolution

- CSD-03: RESOLVED by RP-03.
- CSD-01/CSD-05: direction/lifecycle/freshness domain separation DECIDED; exact schema fields deferred to RP-07.
- HTF D3: RESOLVED at authority/predicate boundary; protected-level mechanics RP-04.
- HTF D4: RESOLVED for canonical bar ordering and same-candle ambiguity.
- HTF D7: RESOLVED: H1 primary mandatory for Model C; H4 secondary context, no fallback/veto.
- ST-D6: RESOLVED: non-protected counter-directional break does not reverse.
- ST-D7: PARTIALLY RESOLVED: OHLC same-candle ambiguity -> CONFLICTED; tick ordering deferred.
- ST-D12: RESOLVED at architecture boundary: independent H1/H4 streams and H1-primary/H4-context.
- Protected-level selection/initialization: RP-04.
- Continuation/BOS/MSS roles and consumption lifecycle: RP-05.
- Freshness/correction: RP-06.
- JSON Schema/invariants: RP-07; reference model/tests: RP-08.

## 6. Evidence and rationale

1. RP-01/RP-02 establish confirmed Swing identity, separate pivot/confirmation/availability times and explicit raw break selection. Directional state is therefore a higher-level interpretation, not a duplicate raw-break detector.
2. MQL5 CopyRates documents that position zero is the current bar and physical copied-array order is oldest-first; implementation must normalize chronology and exclude unclosed bars.
3. TradingView documents that realtime OHLC values are fluid until bar close and pivot scripts can plot confirmed pivots back on earlier bars, misleading users about when they became knowable. This supports closed-bar and point-in-time transitions.
4. Event-time processing distinguishes event occurrence from arrival/processing time. Ordering by arrival makes results depend on latency rather than market sequence.
5. One authoritative per-timeframe state machine prevents HTF Bias and Structural Transition from publishing competing interpretations. H1/H4 are distinct streams, not a synthetic sequence.

References:
- MQL5 CopyRates: https://www.mql5.com/en/docs/series/copyrates
- MQL5 Timeseries: https://www.mql5.com/en/docs/series
- TradingView Repainting: https://www.tradingview.com/pine-script-docs/concepts/repainting/
- Apache Flink Timely Stream Processing: https://nightlies.apache.org/flink/flink-docs-stable/docs/concepts/time/

These sources support data integrity, bar confirmation and event-time consistency. They do not establish a universal ICT/market-structure doctrine. Authority, H1/H4 role and transition semantics are explicit QUANTFORGE decisions.

## 7. Deferred decisions

- RP-04: protected-level selector, structural initialization, protection completeness and exact acceptance/reversal mechanics.
- RP-05: continuation-level selector, BOS/MSS roles, full consumption/re-arm lifecycle and role evidence deduplication.
- RP-06: freshness thresholds, stale consumer policy, source correction/invalidation propagation and replay.
- RP-07: JSON Schema, typed enum migration, field contracts and cross-record invariants.
- RP-08: reference-model implementation and deterministic structural tests.
- Tick-level intrabar ordering: disabled; requires a separate policy.
- Empirical validation of structure definitions and any H4 veto/confirmation enhancement: not performed.

## 8. Acceptance status

- RP03-D1 through RP03-D7: DECIDED.
- Structural Transition authority contract: UPDATED.
- HTF projection and H1/H4 policy: UPDATED.
- CSD-03: RESOLVED.
- HTF D3/D4/D7: RESOLVED within RP-03 scope.
- ST-D6/ST-D12: RESOLVED; ST-D7 partially resolved.
- Protected-level/initialization: DEFERRED TO RP-04.
- Continuation/BOS/MSS mechanics: DEFERRED TO RP-05.
- Freshness/correction lifecycle: DEFERRED TO RP-06.
- JSON Schema/invariants: DEFERRED TO RP-07.
- Reference model: NOT_STARTED.
- Tests: NOT_CREATED.
- Local Windows execution: NOT_EXECUTED.
- Independent review: NOT_COMPLETED.
- Empirical validation: NOT_PERFORMED.
- Live authorization: NOT_GRANTED.
