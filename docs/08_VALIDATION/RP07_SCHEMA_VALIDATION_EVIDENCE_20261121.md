# RP-07 Phase 4B — Schema Validation Execution Evidence

- Evidence ID: `QF-CISD-RP07-SCHEMA-VALIDATION-EVIDENCE-20261121-001`
- Date: 2026-11-21
- Branch: `assistant/direct-development`
- Scope: JSON Schema Draft 2020-12 meta-schema validation and repository smoke fixtures/probes
- Validator: `tools/cisd-validation/validate_schema.py`
- Schema: `docs/04_SCHEMAS/CISD_EVENT_CONTRACTS.schema.json`
- Runtime: Python 3.14.7 (Windows; isolated virtual environment)
- Dependency: `jsonschema 4.26.0`

## 1. Environment

The schema dependency was installed into the isolated environment:

`%LOCALAPPDATA%\\QUANTFORGE-CISD\\schema-venv`

No global Python package installation was required. The dependency installation completed successfully, including `jsonschema`, `jsonschema-specifications`, `referencing`, `rpds-py`, and `attrs`.

## 2. Executed result

User-provided local console output:

```text
Definitions: 72
Positive cases: 15/15
Negative probes rejected: 22/22
SCHEMA_VALIDATION_PASSED
```

The validator's successful exit marker was returned twice in the captured console output. This record counts one successful validator execution, not two independent runs.

## 3. What this establishes

- The installed `jsonschema` implementation selected the validator from the schema's declared dialect and successfully checked the schema itself.
- All 15 repository positive fixtures were accepted.
- All 22 authored negative probes were rejected.
- The validator process reached `SCHEMA_VALIDATION_PASSED`.

## 4. What this does not establish

- Cross-record semantic invariants are not yet executable or proven by this schema run.
- Reference-model unit tests have not been established as passing by this evidence.
- MQL5 source compilation is not established; the EA entry-point source has not yet been created.
- No Strategy Tester, broker/demo, empirical performance, or live-trading validation is implied.
- This run does not establish that the top-level PowerShell orchestration script works end-to-end; it invoked the schema validator directly from the isolated virtual environment.

## 5. Next gate

Integrate isolated-environment discovery into `Run-LocalValidation.ps1`, then run the complete local validation orchestrator. The schema gate must remain first and must block compilation on failure. The runner must not silently install dependencies or modify the user's global Python environment.

After that, proceed to the next dependency-ordered RP-07 structural-event payload contract, while retaining semantic validation and reference-model work as explicit later gates.
