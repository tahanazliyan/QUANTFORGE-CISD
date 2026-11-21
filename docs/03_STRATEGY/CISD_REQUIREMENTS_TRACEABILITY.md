# CISD Requirements and Traceability Register

- Register ID: QF-CISD-REQ-REG-001
- Version: 0.1.0
- Status: DRAFT / NOT_APPROVED
- Source specification: docs/03_STRATEGY/CISD_STRATEGY_SPECIFICATION.md
- Branch: assistant/direct-development
- Date: 2026-11-21

> These REQ identifiers are newly allocated in this initial register. They do not claim to reproduce missing historical identifiers. All requirements remain draft until reviewed and approved. "Reconstructed" describes conversation provenance, not approval.

## Status vocabulary

- RECONSTRUCTED: directly represented in retained project conversation context.
- PROPOSED: engineering interpretation or provisional project baseline.
- OPEN: unresolved and not implementable as a final rule.
- DEFERRED: intentionally outside the current implementation scope.
- NOT_APPROVED: no user approval has been recorded.

## Requirement Register

| Requirement ID | Requirement | Source | Provenance / Status | Verification |
|---|---|---|---|---|
| REQ-CISD-001 | Classify completed candles as bullish, bearish, or doji using symbol-appropriate price precision. | Spec §3 | RECONSTRUCTED | Unit tests for tick-size and doji boundaries |
| REQ-CISD-002 | Bullish CISD uses the first candle Open of the final unbroken bearish run as Origin. | Spec §3.2 | RECONSTRUCTED | Run fixture / Origin assertion |
| REQ-CISD-003 | Bearish CISD uses the first candle Open of the final unbroken bullish run as Origin. | Spec §3.3 | RECONSTRUCTED | Run fixture / Origin assertion |
| REQ-CISD-004 | RunExtreme updates on a more extreme price within the same run while Origin remains fixed. | Spec §3.4 | RECONSTRUCTED | State-transition tests |
| REQ-CISD-005 | Opposite candle or doji terminates the current directional run; a new directional run receives a new Origin. | Spec §3.4 | RECONSTRUCTED | Transition and doji interruption tests |
| REQ-CISD-006 | CISD confirmation requires a completed candle Close strictly across Origin; wick-only penetration is insufficient. | Spec §3.2–3.3 | RECONSTRUCTED | Close-vs-wick boundary tests |
| REQ-CISD-007 | Delivery-run scan is bounded to 200 candles and unresolved runs emit RUN_LIMIT_EXCEEDED. | Spec §3.4 | RECONSTRUCTED | 199/200/201-bar boundary tests |
| REQ-CISD-008 | Model A requires CISD but does not require a liquidity sweep. | Spec §4.1 | RECONSTRUCTED | Model qualification tests |
| REQ-CISD-009 | Model B requires a known liquidity level, qualified penetration, reclaim within three candles, and subsequent CISD. | Spec §4.2, §5 | RECONSTRUCTED | Sweep-to-CISD sequence tests |
| REQ-CISD-010 | Model C requires Model B plus displacement, FVG, and aligned HTF structural bias. | Spec §4.3 | RECONSTRUCTED | Model C gate tests |
| REQ-CISD-011 | C1 treats MSS as optional; C2 requires MSS. | Spec §4.3, §8.2 | RECONSTRUCTED | Paired C1/C2 tests |
| REQ-CISD-012 | Swing levels become available only after three completed right-side bars. | Spec §5.2 | RECONSTRUCTED | Availability-time/no-lookahead tests |
| REQ-CISD-013 | Equal High/Low tolerance is 0.05 × ATR(14), using point-in-time data. | Spec §5.2 | RECONSTRUCTED; ATR timeframe OPEN | Threshold tests after timeframe decision |
| REQ-CISD-014 | Sweep penetration is at least 0.02 × ATR(14), followed by a close back inside within three candles. | Spec §5.3 | RECONSTRUCTED; detector timeframe OPEN | Penetration/reclaim boundary tests |
| REQ-CISD-015 | A liquidity level must be known before the penetration event to qualify as swept. | Spec §5.3 | RECONSTRUCTED | Availability-time tests |
| REQ-CISD-016 | A valid sweep consumes the level lifecycle; level consumption and Parent Setup consumption remain distinct. | Spec §5.4 | RECONSTRUCTED | Lifecycle and duplicate-event tests |
| REQ-CISD-017 | Displacement requires Body >= 0.8 × prior-data ATR(14), BodyRatio >= 0.60, valid range, and aligned direction. | Spec §6 | RECONSTRUCTED; ATR timeframe OPEN | Formula, zero-range and direction tests |
| REQ-CISD-018 | FVG uses the specified three-candle inequalities and minimum width 0.05 × ATR(14). | Spec §7 | RECONSTRUCTED; ATR timeframe OPEN | Bullish/bearish pattern tests |
| REQ-CISD-019 | Model C FVG must form after sweep and be confirmed no later than three closed candles after CISD. | Spec §7 | RECONSTRUCTED | Event-order and expiry tests |
| REQ-CISD-020 | FVG mitigation semantics must remain configurable/unresolved until explicitly decided. | Spec §7 | OPEN | Block mitigation-dependent implementation |
| REQ-CISD-021 | HTF bias derives from confirmed market structure, not latest HTF CISD. | Spec §8.1 | RECONSTRUCTED | Structure-vs-CISD independence tests |
| REQ-CISD-022 | Model C requires aligned, available HTF bias; Neutral/Unknown/Stale/Conflicted/Invalidated states do not qualify. | Spec §8.1 | RECONSTRUCTED | Bias-state qualification matrix |
| REQ-CISD-023 | MSS is a close beyond the latest confirmed swing; C1 optional, C2 mandatory. | Spec §8.2 | RECONSTRUCTED | Close-only and C1/C2 tests |
| REQ-CISD-024 | Primary timeframe configuration is H1 bias, M15 setup/sweep, M5 CISD/signal/entry. | Spec §9 | RECONSTRUCTED | MTF configuration tests |
| REQ-CISD-025 | Confirmed features use closed bars and availability timestamps; no future data or retroactive signal creation. | Spec §9 | RECONSTRUCTED | Deterministic replay / no-lookahead tests |
| REQ-CISD-026 | Session filter is disabled in baseline while every opportunity receives a session tag. | Spec §10 | RECONSTRUCTED | Baseline config and tagging tests |
| REQ-CISD-027 | Canonical event timestamps are UTC and session calendars must be DST-aware and versioned. | Spec §10 | RECONSTRUCTED; calendar source OPEN | DST transition tests after provider selection |
| REQ-CISD-028 | E1 is first executable market quote after signal qualification and final risk authorization; Buy uses Ask and Sell uses Bid. | Spec §11.1 | RECONSTRUCTED | Quote-side and availability tests |
| REQ-CISD-029 | E2 uses Origin retest and E3 uses 50% FVG midpoint as comparative entry models. | Spec §11.2–11.3 | RECONSTRUCTED | Entry-price calculation tests |
| REQ-CISD-030 | Sweep-based SL uses SweepLow - 0.1 ATR for Buy and SweepHigh + 0.1 ATR for Sell. | Spec §12.1 | RECONSTRUCTED; ATR timeframe OPEN | Stop calculation tests |
| REQ-CISD-031 | Model A SL references delivery RunExtreme; exact buffer remains unresolved. | Spec §12.1 | RECONSTRUCTED / OPEN | Block final Model A stop implementation |
| REQ-CISD-032 | Fixed 2R is baseline target; 1R, 3R and liquidity targets are separate research variants. | Spec §12.2 | RECONSTRUCTED | Target calculation and experiment tests |
| REQ-CISD-033 | Initial Risk is immutable; BE, trailing, partial exit and time exit are disabled in baseline. | Spec §12.2–14 | RECONSTRUCTED | Trade-management state tests |
| REQ-CISD-034 | Opposite signal is recorded but does not automatically reverse or close an open trade. | Spec §14 | RECONSTRUCTED | Position-management tests |
| REQ-CISD-035 | Strategy event detection, model evaluation, signal qualification, risk authorization and execution remain separate responsibilities. | Spec §14 | RECONSTRUCTED | Architecture and integration tests |
| REQ-CISD-036 | Tick Bid/Ask is preferred for execution ordering; ambiguous OHLC bars use conservative SL-first handling when both SL and TP are touched. | Spec §15 | RECONSTRUCTED | Tick/OHLC oracle tests |
| REQ-CISD-037 | Gap-through-SL exits use first executable price rather than assumed stop price. | Spec §15 | RECONSTRUCTED | Gap execution tests |
| REQ-CISD-038 | Unknown order submission/cancellation outcomes require reconciliation and must not trigger blind duplicate submission. | Spec §15 | RECONSTRUCTED | Failure-injection tests |
| REQ-CISD-039 | Research compares A/B/C1/C2, entry variants and target variants with OOS separation and multiple-testing controls. | Spec §16 | RECONSTRUCTED | Research protocol review |
| REQ-CISD-040 | Every opportunity/trade preserves model/configuration identity, event lineage, data provenance, and rejection reasons. | Spec §17 | RECONSTRUCTED | Traceability and replay tests |

## Open Decision Register

| Decision ID | Decision required | Blocks |
|---|---|---|
| OPEN-CISD-001 | ATR timeframe/source per feature (equal levels, displacement, FVG, SL) | REQ-CISD-013, 017, 018, 030 |
| OPEN-CISD-002 | Sweep detector timeframe for the three-candle reclaim window | REQ-CISD-014 |
| OPEN-CISD-003 | Equal-level clustering window, tie handling, expiry and re-arm | REQ-CISD-013, 016 |
| OPEN-CISD-004 | FVG mitigation definition and re-arm behavior | REQ-CISD-020 |
| OPEN-CISD-005 | Model A stop buffer | REQ-CISD-031 |
| OPEN-CISD-006 | HTF structure conflict, invalidation and stale-state rules | REQ-CISD-021, 022 |
| OPEN-CISD-007 | Session boundaries, holiday calendar and DST data source | REQ-CISD-027 |
| OPEN-CISD-008 | Broker symbol contract, commission, swap, spread and filling constraints | REQ-CISD-028, 036–038 |
| OPEN-CISD-009 | News provider and stale/missing news-data policy | Risk/Execution requirements |
| OPEN-CISD-010 | Maximum deviation/slippage tolerance | Risk/Execution requirements |
| OPEN-CISD-011 | Parent Setup expiry, supersession and overlapping-candidate arbitration | REQ-CISD-009, 015, 016, 040 |
| OPEN-CISD-012 | Weekend/holiday position policy | Trade-management / execution policy |

## Verification Gate

A requirement is not VALIDATED merely because code exists or compiles. Each requirement must link to:
1. Implementation location.
2. Test ID(s).
3. Test result and execution environment.
4. Evidence artifact/hash.
5. Review status.
6. Approval status where required.

Until those links exist, verification state is NOT_EXECUTED or BLOCKED.

## Current Register Status

- Register: CREATED.
- IDs: newly allocated in this draft.
- Requirement review: NOT_REVIEWED.
- User approval: NOT_APPROVED.
- Schema links: NOT_CREATED.
- Test IDs: NOT_CREATED.
- Implementation links: NOT_CREATED.
