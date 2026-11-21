# Local Validation Bridge — Architecture and Operating Contract

**Status:** ACTIVE — LOCAL SCHEMA VALIDATION BRIDGE EXECUTED  
**Implementation status:** CREATED — FULL LOCAL ORCHESTRATOR EXECUTED ON WINDOWS; SCHEMA PASSED; COMPILE GATE BLOCKED AS EXPECTED BECAUSE EA SOURCE IS NOT YET CREATED  
**Branch:** assistant/direct-development  
**Owner:** Project owner  
**Purpose:** Establish a safe, repeatable path from GitHub source to local MQL5 compilation evidence.

## 1. System boundary

The GitHub repository remains the source of truth for versioned project files. The user's Windows machine is the execution environment for MetaEditor and, later, MT5 Strategy Tester. The dedicated clone is located directly in the selected MT5 terminal's Experts project directory:

`%APPDATA%\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD`

ChatGPT authors and reviews repository changes and analyzes returned evidence; it does not claim direct access to the user's Windows process.

## 2. Components

- Sync-Repository.ps1: clone once, then fetch and fast-forward pull the development branch.
- Run-LocalValidation.ps1: orchestrate synchronization, Draft 2020-12 schema/fixture validation, then MetaEditor compilation.
- validate_schema.py: validate the schema meta-schema, positive fixtures and negative probes using the `jsonschema` dependency.
- compile_ea.py: discover MetaEditor, invoke the compiler, capture logs, hash the source and log, and emit a JSON result.
- Local report directory: %LOCALAPPDATA%\QUANTFORGE-CISD\validation.

## 3. Synchronization invariants

- Only assistant/direct-development is synchronized.
- The origin URL must match tahanazliyan/QUANTFORGE-CISD.
- A dirty working tree blocks synchronization.
- A non-empty non-Git destination is never overwritten.
- No destructive Git command is used.
- No automatic push is performed.
- No credentials or tokens are embedded in source files.
- Existing QUANTFORGE workspaces and repositories outside the selected project directory are out of scope.

## 4. Schema validation and compile contract

The schema validator runs first and blocks compilation on a missing dependency or failed schema/fixture validation. The runner does not install Python packages automatically; it prints the documented pip command when `jsonschema` is missing.

The EA entry point, once implemented, is:

`QUANTFORGE_CISD.mq5` at the repository root. The repository root itself is the selected MT5 Experts project folder.

The runner records:
- repository branch and commit;
- source path and SHA-256;
- MetaEditor executable path;
- compiler process exit code;
- compiler log and log SHA-256;
- start/end timestamps;
- normalized status and findings.

A successful process launch is not sufficient for COMPILE_PASSED. The compiler log must contain a conclusive zero-error summary.

## 5. Status vocabulary

- CREATED: files have been committed to GitHub.
- VALIDATED: a specific automated check has been executed and its output inspected.
- BLOCKED: required local executable, source, or environment is unavailable.
- NOT_EXECUTED: no execution evidence exists.
- COMPILE_PASSED: MetaEditor log confirms zero errors.
- COMPILE_FAILED: MetaEditor reports compile errors.
- COMPILE_INDETERMINATE: process ran but the log did not establish a conclusive result.

No status is upgraded without captured evidence.

## 6. Future desktop application

A Windows desktop application may later provide a GUI over the same narrowly scoped validation operations. It must not duplicate strategy logic or become a second source of truth. Initial app scope may include repository sync, environment checks, compile, report viewing, and explicit export of evidence. Strategy Tester support comes only after its manifest and deterministic execution contract are defined.

Any future EXE must use an allowlisted operation model, bounded filesystem access, explicit user confirmation for each execution, visible logs, and a kill switch. It must not activate AutoTrading, submit orders, or silently execute arbitrary repository scripts.

## 7. Future Strategy Tester adapter

Strategy Tester automation is deliberately deferred. Before implementation, define:
- terminal installation and data-folder discovery;
- tester configuration (.ini) generation;
- exact symbol, timeframe, date range, modelling mode, deposit, leverage, and costs;
- data availability and history-quality manifest;
- deterministic test identity and source commit;
- report extraction and integrity hashes;
- handling of terminal processes, timeouts, and incomplete runs.

No test may silently use different inputs from the approved test manifest.

## 8. Security and operational constraints

The first release does not:
- submit, modify, or close orders;
- log in to or operate a broker account;
- activate AutoTrading;
- run unattended background polling;
- upload local files automatically;
- push commits to GitHub.

Any future background runner must use a narrow job allowlist, explicit local approval policy, bounded filesystem access, execution logs, and a kill switch.

## 9. Current acceptance state

- Repository scripts: CREATED.
- Schema-first validation gate: CREATED; Phase 4B, 4C and 4D Draft 2020-12 validation executed on Windows. Latest Phase 4D result: 103 definitions, 31/31 positive fixtures, 39/39 negative probes; `SCHEMA_VALIDATION_PASSED`.
- Schema fixtures: latest combined suite contains 31 positive fixtures and 39 negative probes; Phase 4D execution PASSED. User-provided report confirms direct validator exit code 0.
- Path configuration: UPDATED in repository; not yet executed on Windows.
- Documentation: CREATED / UPDATED.
- Full Windows `Run-LocalValidation.ps1` orchestration: EXECUTED for Phase 4C. Isolated interpreter identified as `ISOLATED_SCHEMA_VENV`; schema validation PASSED (87 definitions, 24/24 positive fixtures, 31/31 negative probes). Phase 4D direct schema validator separately PASSED (103 definitions, 31/31 positive fixtures, 39/39 negative probes). Compile adapter correctly reported `BLOCKED_SOURCE_NOT_CREATED`; no MetaEditor compile was attempted. The first orchestration run exposed a PowerShell status-mapping defect, now corrected in the development branch.
- Python runtime verification on target PC: Python 3.14.7 and jsonschema 4.26.0 verified in isolated environment.
- MetaEditor compile: BLOCKED_SOURCE_NOT_CREATED / NOT EXECUTED; EA entry-point source is not yet created. The orchestration layer now distinguishes blocked prerequisites from actual compile failure.
- Strategy Tester: NOT IMPLEMENTED.
- Desktop EXE: CONCEPT ONLY / NOT IMPLEMENTED.
- Broker/demo validation: NOT EXECUTED.


## 10. Reproducible report capture

The canonical schema-validation helper is `tools/local-validation/Run-SchemaValidationWithClipboard.ps1`.

It captures command output into a report object, writes the report to `%LOCALAPPDATA%\\QUANTFORGE-CISD\\validation`, and copies the same complete report to the Clipboard with `Set-Clipboard`. Users should paste only the report contents rather than the interactive PowerShell transcript. The report is the evidence artifact; the console transcript is not required.

The helper runs synchronization and the schema validator only. It does not imply semantic validation, MetaEditor compilation, Strategy Tester execution, broker validation, or trading authorization.
