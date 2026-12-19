# CISD Reference Model — Code Review Record

- Review version: 0.1.1
- Status: CODE_REVIEWED / TEST_EXECUTION_PENDING
- Branch: assistant/direct-development
- Scope: tools/cisd-validation/reference_model.py and tests/test_reference_model.py
- Strategy authority: docs/03_STRATEGY/CISD_STRATEGY_SPECIFICATION.md
- This review is not independent third-party validation and does not approve the trading strategy.

## 1. Review finding and correction

### Finding RM-001 — Confirmation candle color was incorrectly used as a CISD gate

The initial reference implementation required a bullish confirmation candle body for bullish CISD and a bearish confirmation candle body for bearish CISD.

That extra condition is not present in the reconstructed strategy specification. The actual rule is based on the close of a completed candle relative to the DeliveryRun Origin:

- Bearish delivery run: bullish CISD if the completed Close is strictly above Origin.
- Bullish delivery run: bearish CISD if the completed Close is strictly below Origin.
- Confirmation candle body direction is irrelevant.
- A doji confirmation candle can qualify if its Close is strictly beyond Origin.
- Equality with Origin does not qualify.
- Wick-only crossing does not qualify.

**Disposition:** Corrected in the reference model. Regression tests were added for bearish-body bullish confirmation, bullish-body bearish confirmation, and doji-close confirmation.

## 2. Additional input-integrity correction

The confirmation candle is now validated for:
- OHLC envelope consistency.
- Positive tick size.
- Tick-size price alignment.
- Matching tick size with the referenced DeliveryRun.
- Closed-candle status.

Regression tests cover invalid OHLC and unaligned confirmation prices.

## 3. Current deterministic test inventory

The test file currently contains 35 test methods covering:

- Candle classification and OHLC/tick validation.
- DeliveryRun direction, Origin, RunExtreme, doji termination, contiguity, tick-size consistency and 200-bar bound.
- CISD strict close-only confirmation, independent of confirmation candle color.
- Sweep penetration/reclaim and reclaim-window boundaries.
- Displacement body-size and body-ratio thresholds.
- Bullish and bearish FVG geometry and minimum width.

The count is the number of authored test methods. It is not a test-pass count.

## 4. Review status

| Activity | Status |
|---|---|
| Source inspection | CODE_REVIEWED |
| CISD confirmation rule correction | CREATED |
| Regression tests | CREATED |
| Python syntax validation in repository environment | NOT_EXECUTED |
| Unit test execution on user's Windows | NOT_EXECUTED |
| JSON Schema Draft 2020-12 validation | NOT_EXECUTED |
| Independent review | NOT_PERFORMED |
| Strategy approval | NOT_APPROVED |

## 5. Known limitations and next required work

1. The reference model is intentionally partial; it is not the complete strategy engine.
2. Liquidity reclaim equality semantics remain unresolved and must not be silently fixed by implementation.
3. Swing tie-handling, swing availability, HTF structure conflict resolution and MSS need explicit deterministic contracts before coding.
4. ATR calculation source/timeframe and point-in-time availability need a separately tested implementation.
5. FVG mitigation semantics remain open.
6. Model A/B/C1/C2 evidence qualification and Parent Setup lineage are not yet implemented in this reference model.
7. Session/DST, MTF availability, event persistence and execution are outside the current test harness.

## 6. Gate

The current files may proceed to local execution only as a research reference test harness. No claim of successful execution, strategy validity, profitability, EA compilation, or broker validation is made by this review.
