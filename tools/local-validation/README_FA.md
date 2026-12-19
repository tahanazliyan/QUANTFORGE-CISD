# QUANTFORGE-CISD — Local Validation Bridge

**Status:** ACTIVE / RP-01 PHASE 5B6 INCREMENT 2 — WINDOWS VALIDATION PENDING  
**Branch:** assistant/direct-development  
**Purpose:** Safely synchronize the private repository and run the current package-specific Windows validation. MetaEditor compilation is a later, separate gate after the EA source exists.

## Safety rules

1. The repository clone is placed in the dedicated project folder under the selected MT5 terminal's Experts directory.
2. Synchronization is restricted to assistant/direct-development.
3. The scripts never run reset --hard, clean, stash, delete files, or push automatically.
4. A dirty working tree stops synchronization to protect local changes.
5. A non-empty destination that is not the expected Git repository is never overwritten.
6. GitHub credentials are not stored in scripts; use Git Credential Manager or another secure Git credential provider.
7. Compilation is not a strategy backtest, broker validation, or permission to trade.
8. Reports are written outside the repository under LocalAppData so they do not block later pulls.

## Default local path

`%APPDATA%\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD`

This resolves to the user's selected terminal workspace. Optional override:

```powershell
$env:QUANTFORGE_CISD_HOME = "D:\QUANTFORGE_CISD_WORKSPACE"
```

An existing non-empty non-Git directory is left untouched and causes a safe stop. Do not empty the folder manually to force a clone.

## Requirements

- Windows 10/11
- Git for Windows with Git Credential Manager
- Python 3.11 or newer
- `jsonschema` dependency from `tools/cisd-validation/requirements-schema.txt`
- MetaTrader 5 and MetaEditor installed
- Authenticated GitHub access through Git Credential Manager or an equivalent secure method

## Synchronize

First run clones the branch. Later runs fetch and fast-forward pull only. Wrong branch or local changes cause a safe stop.

```powershell
$Repo = Join-Path $env:APPDATA "MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD"
& "$Repo\tools\local-validation\Sync-Repository.ps1" -RepoPath $Repo
```

## Validate the schema and compile the EA

`Run-LocalValidation.ps1` uses the dedicated isolated schema virtual environment, runs the schema validator first, and starts MetaEditor compilation only after schema validation passes. It distinguishes actual compiler failure from blocked prerequisites and indeterminate results. It does not install packages automatically.

Expected EA entry point, once implemented:

`QUANTFORGE_CISD.mq5` at the repository root (the selected Experts project folder).

```powershell
& "$Repo\tools\local-validation\Run-LocalValidation.ps1" -RepoPath $Repo
```

Set MetaEditor explicitly if auto-discovery does not find it:

```powershell
$env:QUANTFORGE_METAEDITOR = "C:\Path\To\metaeditor64.exe"
& "$Repo\tools\local-validation\Run-LocalValidation.ps1" -RepoPath $Repo
```

## Reports

JSON reports and MetaEditor logs are written to:

`%LOCALAPPDATA%\QUANTFORGE-CISD\validation`

Primary states:

- `SCHEMA_VALIDATION_PASSED`
- `SCHEMA_VALIDATION_FAILED`
- `SEMANTIC_UNIT_TESTS_PASSED`
- `SEMANTIC_UNIT_TESTS_FAILED`
- `SEMANTIC_VALIDATION_PASSED`
- `SEMANTIC_VALIDATION_FAILED`
- `SEMANTIC_VALIDATION_BLOCKED`
- `BLOCKED_SCHEMA_DEPENDENCY_MISSING`
- `COMPILE_PASSED`
- `COMPILE_FAILED`
- `COMPILE_INDETERMINATE`
- `BLOCKED_SOURCE_NOT_CREATED`
- `BLOCKED_METAEDITOR_NOT_FOUND`
- `BLOCKED_COMPILER_TIMEOUT`

The compile adapter uses stable process exit codes: `0` passed, `1` actual compile failure, `2` blocked prerequisite, `3` indeterminate result, and `4` internal runner error. The PowerShell orchestrator preserves this distinction in its final status and exit code.

At the current project stage, the EA source file has not yet been created. Therefore BLOCKED_SOURCE_NOT_CREATED is an expected result, not a compiler failure.


## Capture Phase 4E validation output automatically

For repeatable local checks, use `Run-SchemaValidationWithClipboard.ps1` instead of copying the PowerShell command history. The historical script name is retained for compatibility; it now runs the complete Phase 4E validation gate.

The helper:
1. synchronizes only the approved development branch using the existing safe sync script;
2. invokes the isolated interpreter at `%LOCALAPPDATA%\QUANTFORGE-CISD\schema-venv\Scripts\python.exe`;
3. runs the Draft 2020-12 schema validator;
4. runs the Phase 4E unit tests;
5. validates `semantic_smoke_bundle.json` and writes a machine-readable JSON report;
6. saves the complete report under `%LOCALAPPDATA%\QUANTFORGE-CISD\validation`;
7. copies that exact report to the Windows Clipboard with `Set-Clipboard`;
8. returns the earliest failed gate's exit code.

Run:

```powershell
& "$Repo\tools\local-validation\Run-SchemaValidationWithClipboard.ps1" -RepoPath $Repo
```

After execution, paste the Clipboard contents into the project conversation. If Clipboard access is unavailable, the report remains in the printed `REPORT_FILE` path. The helper does not run MetaEditor or Strategy Tester; those remain separate validation gates. A semantic pass covers only the Phase 4E invariants implemented in this validator and supplied bundle; it is not strategy qualification or trading authorization.

## Workflow

1. ChatGPT develops on the GitHub development branch.
2. Run local synchronization.
3. Run schema validation; MetaEditor compilation starts only if it passes.
4. Return the JSON report and compiler log to ChatGPT, or publish selected evidence through a separately reviewed process.
5. Analyze errors, update the source, and repeat.
6. Add Strategy Tester automation only after test inputs, data manifests, and deterministic configurations are defined.

## First-time bootstrap

The synchronization script is stored inside the repository, so the first clone must be done once before that script can be invoked:

```powershell
$Repo = Join-Path $env:APPDATA "MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD"
git clone --branch assistant/direct-development --single-branch https://github.com/tahanazliyan/QUANTFORGE-CISD.git $Repo
& "$Repo\tools\local-validation\Sync-Repository.ps1" -RepoPath $Repo
```

If the destination already exists, inspect it first. Do not delete or empty an existing folder to make the clone command succeed. GitHub authentication should be handled by Git Credential Manager; never paste a Personal Access Token into the script or terminal command.


## RP-07 Phase 4F — Canonical identity validation

After the initial repository sync, run:

```powershell
$Repo = Join-Path $env:APPDATA "MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD"
& "$Repo\tools\local-validation\Run-Phase4FIdentityValidationWithClipboard.ps1" -RepoPath $Repo
```

This runner performs the schema and Phase 4E prerequisite gates before JCS conformance/identity tests and the dedicated identity bundle. It installs the pinned RFC 8785 dependency into the existing isolated validation virtual environment if needed. It does not compile the EA or run trading tests.


## RP-01 Phase 5B6 Increment 2 — active local checkpoint

The current checkpoint combines the existing 27-test RP-01 Source/Swing suite with 14 newly authored Evidence Integrity tests. The runner verifies the test count and records the exact repository commit and runtime details.

Run in PowerShell 7:

~~~powershell
$Repo = Join-Path $env:APPDATA "MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD"
& "$Repo\tools\local-validation\Run-Phase5B_RP01EvidenceIntegrityValidationWithClipboard.ps1"
~~~

Expected acceptance:
- Source/Swing suite: 27 tests.
- Evidence Integrity suite: 14 tests.
- Combined count: 41 tests.
- Final marker: RP01_EVIDENCE_INTEGRITY_LOCAL_VALIDATION_PASSED.

These are expected criteria, not a claim that the pending checkpoint has passed. The complete report is stored under:

~~~text
%LOCALAPPDATA%\QUANTFORGE-CISD\validation\RP07-Phase5B-RP01\RP07_Phase5B_RP01_EvidenceIntegrity_Latest.txt
~~~

The runner does not compile an EA, connect to a broker, validate provider finality, run Strategy Tester, or authorize trading. A local validation pass applies only to the implemented RP-01 preflight and integrity/linking checks.

Hermes-specific control-document update utilities have been retired. No local validation script should read or write a separate Hermes control center.
