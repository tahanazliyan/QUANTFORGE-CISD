# CISD Deterministic Reference Tests

Status: DRAFT / RESEARCH ONLY / NOT APPROVED

This folder contains a dependency-free Python reference implementation used to test a subset of reconstructed CISD rules. It is not the production EA, does not connect to MT5, does not place orders, and does not validate profitability.

## Run from PowerShell

From the repository root:

```powershell
.\tools\cisd-validation\Run-CISDReferenceTests.ps1
```

Or run the Python test suite directly:

```powershell
python -m unittest discover -s tools/cisd-validation/tests -p "test_*.py" -v
```

The tests use only the Python standard library. The PowerShell runner stores timestamped log and JSON summary files outside the repository at:

`%LOCALAPPDATA%\QUANTFORGE-CISD\validation`

It copies the diagnostic summary to the Clipboard.

## Current coverage

The current test module contains 35 authored test methods. This is a test inventory count, not a claim that the tests have passed. Review findings and known limitations are recorded in [CISD Reference Model Review](../../docs/08_VALIDATION/CISD_REFERENCE_MODEL_REVIEW.md).

- Candle direction and doji classification using tick-size normalization.
- OHLC envelope and tick alignment validation.
- Delivery-run consistency, Origin and RunExtreme.
- Mixed tick-size rejection and 200-candle run bound.
- Closed-candle CISD confirmation; wick-only and equality cases.
- Sweep penetration, reclaim and three-bar window.
- Displacement body-size/body-ratio gates.
- Bullish and bearish FVG geometry and minimum width.

## JSON Schema validation

Install the optional dependency once:

```powershell
python -m pip install -r tools/cisd-validation/requirements-schema.txt
```

Then validate the Draft 2020-12 schema and smoke fixtures:

```powershell
python tools/cisd-validation/validate_schema.py
```

The validator checks the Draft 2020-12 schema, fifteen positive fixtures (nine legacy records plus six new domain-event records), and twenty-two negative probes that must be rejected. These are authored cases; they are not claimed as executed until a local validation report is captured.

## Important limitations

- This is a small independent reference oracle, not yet a complete implementation of every strategy requirement.
- It does not yet implement swing-point confirmation, equal-level clustering, HTF bias, MSS, session calendars/DST, Parent Setup lifecycle, FVG mitigation, or trade execution.
- ATR timeframe/source and several other semantics remain open in the strategy specification.
- The reference-model unit tests do not validate JSON Schema conformance. The separate schema validator is implemented, but execution on the target Windows environment remains NOT_EXECUTED.
- PowerShell execution on the user's Windows machine has not yet been performed; the script is CREATED, not locally VALIDATED.
- Any disagreement between this reference model and the approved strategy specification must be resolved before either implementation is treated as authoritative.
