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

The current test module contains 56 authored test methods. This is a test inventory count, not a claim that the tests have passed. Review findings and known limitations are recorded in [CISD Reference Model Review](../../docs/08_VALIDATION/CISD_REFERENCE_MODEL_REVIEW.md).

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

The validator checks the Draft 2020-12 schema, thirty-three positive fixtures (legacy records, domain events, and Phase 5B versioned records), and forty-eight negative probes that must be rejected. These are authored cases; they are not claimed as executed until a local validation report is captured.

## Important limitations

- This is a small independent reference oracle, not yet a complete implementation of every strategy requirement.
- It does not yet implement swing-point confirmation, equal-level clustering, HTF bias, MSS, session calendars/DST, Parent Setup lifecycle, FVG mitigation, or trade execution.
- ATR timeframe/source and several other semantics remain open in the strategy specification.
- The reference-model unit tests do not validate JSON Schema conformance. The separate schema validator is implemented, but execution on the target Windows environment remains NOT_EXECUTED.
- PowerShell execution on the user's Windows machine has not yet been performed; the script is CREATED, not locally VALIDATED.
- Any disagreement between this reference model and the approved strategy specification must be resolved before either implementation is treated as authoritative.


## RP-07 Phase 4E cross-record semantic validation

The Phase 4E implementation is separate from the deterministic CISD reference model above.

Run the complete local validation pipeline from PowerShell:

```powershell
$Repo = Join-Path $env:APPDATA "MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD"
& "$Repo\tools\local-validation\Run-SchemaValidationWithClipboard.ps1" -RepoPath $Repo
```

The helper synchronizes the approved development branch, then runs in order:

1. `validate_schema.py` — Draft 2020-12 schema and positive/negative schema fixtures.
2. `test_validate_semantics.py` — semantic unit tests.
3. `validate_semantics.py` — the coherent `semantic_smoke_bundle.json` multi-event bundle.

The text report is saved under `%LOCALAPPDATA%\QUANTFORGE-CISD\validation\RP07_Phase4E_Validation_Latest.txt` and copied to Clipboard. The machine-readable semantic report is saved as `RP07_SemanticValidation_Latest.json` in the same directory.

**Execution status:** implementation and fixtures are committed; target-Windows execution is pending. Do not treat authored tests as passed until the report is inspected.

The initial validator covers generic typed references, dataset isolation, timestamp/availability checks, lifecycle chains, freshness/eligibility, dependency graph and invalidation paths, reevaluation references, and replay manifest consistency. It does not recompute RFC 8785/JCS identities or replace RP-01 through RP-06 structural reference-model tests, C1/C2 qualification, MQL5 compilation, Strategy Tester, broker validation, or trading authorization.


## RP-07 Phase 4F canonical event identity

Phase 4F implements the versioned identity projection and RFC 8785/JCS + SHA-256 verification in a separate gate. It does not alter the Phase 4E validator or its illustrative event IDs.

Run the complete Phase 4E prerequisite and Phase 4F identity pipeline from PowerShell:

```powershell
$Repo = Join-Path $env:APPDATA "MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD"
& "$Repo\tools\local-validation\Run-Phase4FIdentityValidationWithClipboard.ps1" -RepoPath $Repo
```

The runner synchronizes only `assistant/direct-development`, uses the isolated `schema-venv`, installs the hash-pinned `rfc8785==0.1.4` dependency only if absent, then runs schema validation, Phase 4E tests/bundle, Phase 4F tests and the Phase 4F identity smoke bundle. Reports are written to `%LOCALAPPDATA%\QUANTFORGE-CISD\validation` and copied to Clipboard.

**Status:** implementation and authored tests exist; target-Windows execution is pending. Do not claim JCS conformance or event identity verification passed until the complete local report is inspected.


## RP-07 Phase 5B-3 immutable evidence schema and content hashes

Phase 5B-3 keeps the existing 16-branch `DomainEventRecord` union and Phase 4F event identity recipe unchanged. New Registry, Dataset, source-observation/admission/synchronization, and Validation Context records are defined in the separate `docs/04_SCHEMAS/RP07_EVIDENCE_ARTIFACTS.schema.json` Draft 2020-12 schema. New ModelQualification records use an opt-in versioned extension on the existing root record; legacy qualification records remain readable.

The evidence schema validator checks 13 authored positive record fixtures and 36 authored negative probes. The evidence hash module defines eleven separate JCS/SHA-256 content-hash projections. Its 22 unit tests include eleven recipe-domain known-answer vectors, per-family projection allowlist checks, immutable-field inclusion/exclusion, unknown-member rejection, strict JSON input handling, simple-string-set ordering and JSON array-order preservation. Canonical ordering of typed-reference object sets remains a semantic-resolver obligation.

Run the integrated Phase 5B-3 validation from PowerShell:

```powershell
$Repo = Join-Path $env:APPDATA "MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD"
& "$Repo\tools\local-validation\Run-Phase5B3ValidationWithClipboard.ps1" -RepoPath $Repo
```

The runner calls the Phase 4F baseline first (safe branch synchronization, primary schema, Phase 4E and Phase 4F checks), then validates the separate evidence schema and runs the evidence content-hash tests. It saves the complete report to `%LOCALAPPDATA%\QUANTFORGE-CISD\validation\RP07_Phase5B3_Validation_Latest.txt` and copies it to the Clipboard.

**Execution status:** Phase 5B-3 schema fixtures and 22 hash tests are authored and committed; Windows execution of this new batch is pending. Do not mark it locally validated until the resulting report is inspected. Schema validity and content-hash integrity do not replace cross-record semantic verification, RP-01..RP-06 specialists, strategy qualification, MetaEditor compilation, Strategy Tester, broker validation, or trading authorization.
