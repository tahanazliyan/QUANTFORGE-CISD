# QUANTFORGE-CISD Strategy Specification

- Specification ID: QF-CISD-SPEC-001
- Version: 0.2.0
- Status: DRAFT
- Decision status: RECONSTRUCTED / NOT APPROVED
- Source provenance: Reconstructed from prior user-assistant project conversations and retained project context; no authoritative CISD V2/V2.1 source document or complete DEC/REQ registry was recovered.
- Target implementation: MT5 Expert Advisor (EA-first)
- Canonical development branch: `assistant/direct-development`
- Last updated: 2026-11-21

> **Governance warning:** This document consolidates previously discussed rules into an implementable draft. It is not a recovered original strategy document, not a claim of official ICT doctrine, and not authorization for live trading. Every rule below remains subject to traceability, tests, and explicit approval where indicated.

## 1. Purpose and Scope

Define the operational behavior of the QUANTFORGE-CISD strategy models, market-event detection, signal qualification, entry/exit baselines, and research constraints. The document is intended to become the strategy-level source for subsequent requirements, schemas, deterministic tests, and MQL5 implementation.

The first implementation is an Expert Advisor with research and visualization capabilities inside the EA. A standalone indicator is not the primary deliverable.

### 1.1 In scope

- Operational definition of CISD and its Origin.
- Delivery-run state tracking.
- Liquidity level registry and sweep detection.
- Model A, Model B, Model C1, and Model C2.
- Displacement, FVG, HTF bias, and MSS qualification.
- Multi-timeframe data availability and no-lookahead rules.
- Session tagging.
- Entry, stop, target, and baseline risk assumptions.
- Research, execution simulation, and validation constraints.

### 1.2 Out of scope for this specification

- Final MQL5 class design and source implementation.
- Broker-specific contract specifications.
- Final news provider and news-event schema.
- Final DST/session-calendar implementation choice.
- Production slippage/deviation thresholds.
- Live account activation or broker approval.
- Portfolio multi-strategy allocation; governed separately.

## 2. Terminology and Evidence Status

- **CISD:** Change in State of Delivery, used here as an operational price-action event.
- **Origin:** Open price of the first candle in the final unbroken opposing-delivery run that precedes the state change.
- **Delivery Run:** A contiguous sequence of candles with the same directional candle body.
- **Sweep:** A qualified excursion through a previously known liquidity level followed by a close back inside the level within the configured reclaim window.
- **Parent Setup:** The lifecycle container linking liquidity, delivery, CISD, model qualification, signal, and resulting trade.
- **Availability Time:** Earliest timestamp at which a value/event could have been known without future data.
- **Proposed:** Discussed or inferred project decision not yet explicitly approved as a final requirement.

### 2.1 Provenance and confidence convention

- `RECONSTRUCTED_FROM_CONVERSATION`: directly represented in retained project conversation context.
- `INFERRED_FOR_IMPLEMENTATION`: necessary operational interpretation where the original discussion did not fully specify edge behavior.
- `OPEN_DECISION`: cannot be safely finalized from the available evidence.
- Confidence is about fidelity to the retained conversation, not empirical profitability or market validity.

## 3. CISD Core Event

### 3.1 Directional candle classification

For a candle with Open and Close:
- Bullish candle: Close > Open.
- Bearish candle: Close < Open.
- Doji: Close = Open at the symbol's effective price precision.

Doji handling: a doji terminates the current delivery run and is not included in either directional run.

**Provenance:** RECONSTRUCTED_FROM_CONVERSATION. **Confidence:** High.

### 3.2 Bullish CISD

1. Identify the final unbroken run of consecutive bearish candles.
2. The Origin is the Open of the first candle in that run (chronologically earliest candle).
3. Track the run's lowest Low as its current run extreme.
4. A bullish CISD is confirmed only when a fully closed candle has Close strictly above the Origin.
5. A wick above Origin without a qualifying close is not confirmation.

### 3.3 Bearish CISD

1. Identify the final unbroken run of consecutive bullish candles.
2. The Origin is the Open of the first candle in that run (chronologically earliest candle).
3. Track the run's highest High as its current run extreme.
4. A bearish CISD is confirmed only when a fully closed candle has Close strictly below the Origin.
5. A wick below Origin without a qualifying close is not confirmation.

### 3.4 Run lifecycle

- Minimum run length is one candle.
- Origin remains fixed while the same run continues.
- A new more-extreme Low within a bearish run updates its RunExtreme but does not move its Origin.
- A new more-extreme High within a bullish run updates its RunExtreme but does not move its Origin.
- A new directional run after an opposite candle starts a new run and supersedes the previous unconfirmed run candidate.
- A doji breaks the run.
- A run must be evaluated in chronological order using closed candles.
- Maximum scan/run processing bound: 200 candles. If the required run cannot be resolved within the bound, emit `RUN_LIMIT_EXCEEDED`; do not silently truncate and invent an Origin.

**Open implementation detail:** The exact interaction between an already-confirmed CISD and a later new run belongs to Parent Setup lifecycle rules. A new run must not retroactively rewrite a previously emitted immutable event.

### 3.5 Price precision

Use the symbol's actual tick size / trade tick size for price normalization and equality comparisons. Do not assume a fixed number of decimal digits across symbols.

## 4. Strategy Models

The models are independent configurations and must be separately identified in every event, signal, trade, report, and experiment.

### 4.1 Model A — Classic CISD

- CISD is the qualifying event.
- Liquidity sweep is not required.
- No displacement, FVG, or HTF-bias requirement in the baseline definition.
- Stop reference is the delivery-run extreme.
- Model A is the clean baseline used to measure the incremental value of additional filters.

### 4.2 Model B — Liquidity Sweep + CISD

Required sequence:
1. A valid liquidity level exists and was known before the sweep.
2. Price penetrates that level by at least the configured minimum.
3. Price closes back inside the level within the reclaim window.
4. The relevant final delivery run is identified.
5. CISD confirms in the expected reversal direction.
6. The sweep, run, Origin, and CISD are linked to one Parent Setup with immutable event timestamps.

A new more-extreme point in the same delivery run updates its RunExtreme. If a new run begins before CISD confirmation, the previous unconfirmed candidate is superseded according to the run lifecycle.

### 4.3 Model C — Sweep + CISD + Displacement + FVG + HTF Bias

All Model B requirements plus:
- Qualified displacement in the CISD direction.
- A qualifying FVG in the CISD direction.
- HTF structural bias aligned with the trade direction.
- MSS requirement is configurable by submodel:
  - **C1:** MSS is not mandatory.
  - **C2:** MSS is mandatory.

C1 and C2 must be separate model identifiers and separately evaluated. Do not silently treat MSS as required for all Model C experiments.

### 4.4 Ablation and comparison

The contribution of sweep, displacement, FVG, HTF bias, and MSS must be measured through controlled ablation/factorial experiments. A better historical result for a more complex model is not, by itself, evidence that each added filter has independent value.

## 5. Liquidity Framework

### 5.1 Supported liquidity classes

- Previous Day High (PDH) and Previous Day Low (PDL).
- Equal Highs and Equal Lows.
- Session Highs and Session Lows: Asia, London, and previous session.
- Confirmed Swing Highs and Swing Lows.

Each level must have a stable identifier, level type, price, source timeframe, creation time, confirmation/availability time, and lifecycle state.

### 5.2 Confirmed swings

- Swing Left = 3 bars.
- Swing Right = 3 bars.
- A swing becomes available only after the three right-side bars have closed.
- No level may be exposed to the strategy before its availability time.
- Equal High/Low tolerance = 0.05 × ATR(14), using a point-in-time ATR value.

### 5.3 Sweep qualification

- Minimum penetration = 0.02 × ATR(14).
- Reclaim is confirmed by a closed candle returning inside the level.
- Reclaim window = maximum 3 candles after the penetration event, measured on the timeframe assigned to the sweep detector.
- A wick-only reclaim is insufficient unless the candle closes back inside.
- Record penetration, reclaim, extreme, and confirmation timestamps separately.
- The liquidity level must have been known before penetration; a level discovered later cannot be backdated into a valid sweep.

### 5.4 Level and episode consumption

- After a valid sweep, the level is marked consumed for the relevant level lifecycle.
- Level consumption and Parent Setup / episode consumption are distinct states.
- A consumed level must not generate repeated independent sweep events unless a separately specified reset/re-arm rule is approved.
- Preserve all relevant level candidates and the reason a particular level was selected; do not discard competing evidence.

**Open decisions:** Exact equal-high/low clustering and level expiry/re-arm rules need formal tests and explicit approval.

## 6. Displacement

Displacement is required for Model C.

For a closed candle:
- `Range = High - Low`
- `Body = abs(Close - Open)`
- `BodyRatio = Body / Range`
- `Body >= 0.8 * ATR(14)`
- `BodyRatio >= 0.60`
- Direction must agree with the CISD direction.
- ATR must be calculated from prior available candles only; the candidate candle must not contaminate its own threshold.
- Zero or invalid range is not a valid displacement.
- Missing or stale ATR data results in an invalid/unknown evaluation, not an assumed pass.

**Provenance:** RECONSTRUCTED_FROM_CONVERSATION. **Confidence:** High.

## 7. Fair Value Gap

FVG is required for Model C.

- Bullish FVG: `Low[t] > High[t-2]`.
- Bearish FVG: `High[t] < Low[t-2]`.
- FVG width must be at least `0.05 * ATR(14)`.
- FVG direction must agree with CISD.
- FVG must occur after the qualifying sweep.
- FVG confirmation must occur no later than 3 closed candles after CISD.
- FVG must be confirmed and available before any entry decision that depends on it.
- Track active and mitigated states independently; mitigation does not erase the historical FVG event.
- ATR is point-in-time and must not use future bars.

**Open decision:** The precise mitigation threshold (touch, midpoint, or full fill) was not finalized. Do not encode one as a production rule without approval.

## 8. Higher-Timeframe Bias and MSS

### 8.1 HTF structural bias

HTF bias is derived from confirmed market structure, not from the most recent HTF CISD.

- Bullish: latest confirmed structural break is bullish.
- Bearish: latest confirmed structural break is bearish.
- Neutral: structure is unresolved or contradictory under the defined structure rules.
- Unknown: insufficient data or no valid structural state.
- Bias must be available as of the evaluation timestamp.
- Structure uses confirmed swings and close-based breaks.
- C requires bias aligned with the candidate direction; Neutral, Unknown, Stale, Conflicted, or Invalidated states do not qualify.

### 8.2 MSS

- Bearish MSS: a closed candle closes strictly below the exact active Protected Low while canonical H1 state is BULLISH; bullish MSS is the mirror: strict close above the exact active Protected High while canonical H1 state is BEARISH.
- The protected-level breach creates an MSS candidate. It becomes accepted only when RP-04 opposite protection completeness and canonical direction transition are accepted.
- A break of a non-protected latest Swing is not MSS.
- MSS does not internally require Displacement/FVG; those remain separate Model C filters.
- C1: MSS optional. C2: accepted, direction-matched H1 MSS is mandatory and must link to the exact H1 transition/bias snapshot.
- Wick-only crossing, equality, unconfirmed/unavailable source and pending-protection MSS are non-qualifying.
- MSS and its source break/HTF update are one source observation for evidence-independence purposes.

## 9. Multi-Timeframe Architecture

### 9.1 Primary configuration

- H1: primary HTF structural bias.
- M15: setup context and liquidity sweep detection.
- M5: CISD, signal qualification, and baseline entry timeframe.

### 9.2 Secondary and research configurations

- H4/H1/M15: secondary structural context.
- M15/M5/M1: fast research configuration.
- M1 is research-only until separately validated and approved.

### 9.3 Temporal integrity

- Only closed bars qualify for confirmed events.
- Record bar open time, bar close time, and event availability time separately.
- HTF data may be used only after the relevant HTF bar has closed and the required confirmation has become available.
- No future-bar references, retrospective confirmation, or repainting.
- Cross-timeframe events must retain lineage and timestamps.
- Nested or correlated events must not be counted as independent evidence without an explicit statistical treatment.

## 10. Sessions and Calendar

Session filtering is OFF in the initial baseline so the strategy's unfiltered behavior can be measured.

Every opportunity and trade must still receive a session tag:
- Asia
- London
- New York
- London/New York overlap
- All / outside configured sessions

- Use UTC as the canonical timestamp basis.
- Local PC time must not define market sessions.
- Daylight Saving Time must be handled through an explicit, versioned timezone/calendar implementation.
- Session boundaries and calendar version must be persisted with test manifests.

**Open decision:** Exact session boundaries, holiday treatment, and DST library/calendar selection require a separately versioned calendar contract.

## 11. Entry Models

### 11.1 E1 — Next Available Market Entry (baseline)

- Submit at the first executable market quote after all signal qualifications and final risk authorization are complete.
- Buy executes against Ask; Sell executes against Bid.
- The next bar open is a reference timestamp/price for analysis, not a guarantee of fill.
- Include spread, slippage, commission, and applicable swap in evaluation.
- No entry may be assumed at a price that was not executable after signal availability.

### 11.2 E2 — Origin Retest

- Place a limit order at the qualifying Origin.
- Validity is bounded by Parent Setup, model, intent, and configuration validity.
- If the Parent Setup is invalidated before fill, cancel the pending order.
- A cancel request is not proof of cancellation; reconcile actual server state.

### 11.3 E3 — FVG Midpoint Retest

- Place a limit order at the 50% midpoint of the qualifying FVG.
- FVG must be confirmed before order placement.
- Validity ends at the earliest applicable Parent, Model, Intent, Configuration, or FVG validity boundary.
- No retrospective fill assumption.

E1 is the baseline. E2 and E3 are comparative research entry models.

## 12. Stop Loss and Targets

### 12.1 Stop reference

For sweep-based Models B/C:
- Buy SL = SweepLow - 0.1 × ATR(14).
- Sell SL = SweepHigh + 0.1 × ATR(14).

For Model A without a sweep:
- Buy SL references the relevant delivery-run low.
- Sell SL references the relevant delivery-run high.

The ATR value and reference event must be snapshotted when the stop is calculated. Exact rounding to tick size and broker stop-distance constraints are implementation/execution requirements.

### 12.2 Targets

- Fixed 2R is the primary baseline target.
- 1R and 3R are comparative research targets.
- Liquidity-based targets are a separate target family and must not be mixed with fixed-R results.
- Partial exits are disabled in the initial baseline.
- Initial Risk is immutable after entry; subsequent risk changes are tracked separately.

## 13. Risk Baseline and Prohibited Behaviors

For research:
- Use fixed 1R normalized risk per trade to compare model behavior.

For future live-design defaults (not authorization):
- Proposed initial risk: 0.25% of Equity per trade.
- Proposed aggregate open-risk cap: 1.00% of Equity.
- Proposed daily loss limit: 1.50%.
- Proposed weekly loss limit: 3.00%.
- Proposed drawdown warning: 3%.
- Proposed risk reduction threshold: 4.5%.
- Proposed hard lock: 6%.

These are proposed governance defaults and require independent review, stress testing, and explicit user approval before any live use.

Prohibited:
- Martingale.
- Grid.
- Averaging down.
- Hedging as a recovery mechanism.
- Duplicate entries for the same consumed opportunity.
- Automatic risk escalation after losses.

Initial EA deployment mode must be non-live (RESEARCH / SIGNAL_ONLY / PAPER_TRADING). AUTO_TRADING remains disabled until separately approved through the project governance gates.

## 14. Signal and Opportunity Lifecycle Constraints

- Detection events do not submit orders.
- Model evaluation does not size positions.
- Signal qualification does not bypass Risk Authorization.
- Execution does not reimplement CISD detection.
- One Parent Setup links the relevant sweep, delivery run, CISD, displacement, FVG, HTF evidence, model instance, signal, intent, order, and trade.
- Event records are immutable; corrections are appended as new audit events.
- A consumed opportunity must not silently produce repeated entries.
- Competing candidates require deterministic resolution and explicit rejection reasons.
- A no-trade decision is a first-class recorded outcome.

Detailed lifecycle state machines belong in separate requirements and schemas.

## 15. Execution and Backtest Integrity

- Tick data with Bid/Ask is the preferred source for intrabar event ordering and execution simulation.
- OHLC-only simulation cannot establish the true order of intrabar events.
- If SL and TP are both touched in one OHLC bar and tick ordering is unavailable, apply the conservative policy: SL first.
- A gap through SL fills at the first executable price, not at the theoretical stop price.
- Limit-order simulation must not assume a fill worse than the limit price; actual broker/server behavior is authoritative for live execution.
- Partial fills, order filling policy, pending-order cancellation, and unknown submission states must be modeled explicitly.
- Unknown submission/cancellation outcomes require reconciliation; never blindly submit duplicates.
- Historical data gaps must be distinguished from actual market gaps.
- Simulated costs and observed costs must be separately identified.

## 16. Research and Validation Protocol

- Model A is the baseline comparator.
- B, C1, and C2 are separately versioned configurations.
- Compare models on matched opportunities where possible.
- Evaluate both opportunity-level qualification and trade-level outcomes.
- Use chronological IS / validation / OOS partitions.
- Do not reuse OOS results for iterative tuning.
- Use walk-forward and parameter-stability analysis.
- Report sample size, effective sample size where applicable, confidence intervals, costs, slippage, drawdown, MFE/MAE, and R-multiples.
- Address multiple testing, selection bias, and probability of backtest overfitting.
- Preserve data provenance, strategy version, configuration hash, execution profile, and random seed where applicable.
- Historical performance is not a guarantee of future performance.

## 17. Required Event Evidence

At minimum, retain:
- Symbol, timeframe, tick size, and source data identity.
- Bar open/close and availability timestamps.
- Delivery direction, run start/end, Origin, RunExtreme, and run length.
- CISD direction, confirmation close, and confirmation timestamp.
- Liquidity level ID/type/price and its known-at timestamp.
- Sweep penetration, extreme, reclaim, and confirmation timestamps.
- ATR value and calculation window.
- Displacement metrics and decision.
- FVG boundaries, width, creation and confirmation times, mitigation state.
- HTF bias state, source swing/break IDs, and availability time.
- MSS evidence where applicable.
- Model ID/version and every qualification/rejection reason.
- Entry model, quote side, requested/filled prices, costs, and execution outcome.
- Initial risk, stop, target, realized result, and normalized R.

## 18. Open Decisions and Blocking Questions

The following must remain explicitly unresolved until supported by evidence or approved decisions:

1. Authoritative source recovery: original CISD V2/V2.1 and complete DEC/REQ registries remain unavailable.
2. Broker and symbol contract specifications, including tick size/value, volume step, minimum stops, commission, swap, and filling modes.
3. Exact session boundaries, holidays, and DST calendar source/version.
4. News provider, event taxonomy, timestamp reliability, and stale-data behavior.
5. Maximum allowed slippage/deviation and stress profiles.
6. Exact FVG mitigation definition and re-arm policy.
7. Liquidity equal-high/low clustering, expiry, and reset/re-arm rules.
8. Exact HTF structure swing/break invalidation and conflict-resolution details.
9. Precise Parent Setup expiry/supersession rules across multiple overlapping sweeps and CISD candidates.
10. Data-source quality thresholds and missing/stale tick behavior.
11. Whether weekend positions are held or closed; the current research proposal is HOLD_THROUGH_CLOSE with explicit gap-risk accounting, not an approved live policy.
12. Final live risk limits and emergency liquidation policy.

An unresolved item must not be filled by a developer's unstated assumption. If an implementation requires a provisional behavior, it must be labeled, isolated behind configuration, tested, and reported as provisional.

## 19. Implementation and Approval Gates

No strategy implementation is considered validated solely because the EA compiles.

Required progression:
1. Reconcile this reconstructed draft against any newly recovered source material.
2. Convert each rule into uniquely identified requirements with provenance and status.
3. Define JSON Schemas / MQL5 contracts and invariants.
4. Create deterministic unit, boundary, regression, and failure-injection tests.
5. Validate no-lookahead and event replay behavior.
6. Implement shared strategy core and MT5 adapter.
7. Compile with the user's actual MetaEditor and preserve compiler logs.
8. Run deterministic historical tests and independent reference checks.
9. Run demo/paper validation.
10. Obtain explicit user approval before any live activation.

### 19.1 Current status

- Specification document: CREATED.
- Source provenance: RECONSTRUCTED_FROM_CONVERSATION.
- Specification review: NOT_REVIEWED.
- User approval: NOT_APPROVED.
- Requirements/schema/test traceability: NOT_CREATED.
- MQL5 EA source: NOT_CREATED.
- Local Windows Bridge validation: NOT_EXECUTED (awaiting user-run report).
- Broker/demo/live validation: NOT_EXECUTED.

## 20. Change Control

Changes to strategy semantics must:
- Identify the affected section and requirement(s).
- State whether the change is a correction, clarification, or new hypothesis.
- Preserve the previous rule and rationale in decision history.
- Include test impact and expected behavior changes.
- Never silently change historical model definitions or overwrite prior experiment configurations.



## 21. RP-05 structural MSS clarification — 2026-11-21

The MSS rule in Section 8.2 is technically clarified by RP-05 decision record QF-CISD-RP05-CONTINUATION-ROLES-CONSUMPTION-001 v1.0.0. MSS references the exact active Protected Level, not the latest arbitrary confirmed Swing. An MSS candidate becomes accepted only with RP-04 protection-complete reversal acceptance. C2 requires accepted direction-matched H1 MSS linked to the exact H1 transition/bias snapshot; C1 remains MSS-optional. Displacement and FVG remain separate Model C filters.

This clarification does not change this reconstructed strategy document's overall status: DRAFT / NOT_APPROVED. It does not authorize production implementation, AutoTrading, live deployment or risk changes.


## 22. RP-06 lifecycle and point-in-time eligibility clarification — 2026-11-21

The strategy's structural evidence and model qualifications are subject to RP-06 (QF-CISD-RP06-LIFECYCLE-FRESHNESS-REPLAY-001 v1.0.0). Lifecycle, freshness and consumer eligibility are separate dimensions. No global numeric freshness TTL is approved; missing/unapproved required freshness policy fails closed. Corrections are append-only and affect only proven dependency descendants. As-known and corrected-dataset replay remain separate. Late evidence cannot retroactively qualify a prior decision.

Model A/B do not gain a new HTF directional gate from RP-06. Model C1 requires eligible canonical H1 bias; Model C2 additionally requires the exact accepted direction-matched H1 MSS linked to the H1 transition used by the bias gate. H4 remains secondary context. This clarification does not approve the overall strategy specification, thresholds, execution behavior or live trading.
