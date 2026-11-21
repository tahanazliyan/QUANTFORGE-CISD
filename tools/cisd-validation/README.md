# CISD Deterministic Reference Tests

Status: DRAFT / RESEARCH ONLY / NOT APPROVED

This folder contains a dependency-free Python reference implementation used to test a subset of reconstructed CISD rules. It is not the production EA, does not connect to MT5, does not place orders, and does not validate profitability.

## Run

From the repository root:

```powershell
python -m unittest discover -s tools/cisd-validation/tests -p "test_*.py" -v
```

The tests use only the Python standard library.

## Current coverage

- Candle direction and doji classification using tick-size normalization.
- OHLC envelope validation.
- Delivery-run consistency, Origin and RunExtreme.
- 200-candle run bound.
- Closed-candle CISD confirmation; wick-only and equality cases.
- Sweep penetration, reclaim and three-bar window.
- Displacement body-size/body-ratio gates.
- Bullish and bearish FVG geometry and minimum width.

## Important limitations

- This is a small independent reference oracle, not yet a complete implementation of every strategy requirement.
- It does not yet implement swing-point confirmation, equal-level clustering, HTF bias, MSS, session calendars/DST, Parent Setup lifecycle, FVG mitigation, or trade execution.
- ATR timeframe/source and several other semantics remain open in the strategy specification.
- These tests do not validate JSON Schema conformance. Schema validation is a separate gate.
- Any disagreement between this reference model and the approved strategy specification must be resolved before either implementation is treated as authoritative.
