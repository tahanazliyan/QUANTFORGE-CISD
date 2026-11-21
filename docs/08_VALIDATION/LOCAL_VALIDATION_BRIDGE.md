# Local Validation Bridge — Architecture and Operating Contract

**Status:** PROPOSED  
**Implementation status:** CREATED — NOT YET EXECUTED ON WINDOWS  
**Branch:** assistant/direct-development  
**Owner:** Project owner  
**Purpose:** Establish a safe, repeatable path from GitHub source to local MQL5 compilation evidence.

## 1. System boundary

The GitHub repository remains the source of truth for versioned project files. The user's Windows machine is the execution environment for MetaEditor and, later, MT5 Strategy Tester. ChatGPT authors and reviews repository changes and analyzes returned evidence; it does not claim direct access to the user's Windows process.

## 2. Components

- Sync-Repository.ps1: clone once, then fetch and fast-forward pull the development branch.
- Run-LocalValidation.ps1: orchestrate synchronization and compile execution.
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
- Existing QUANTFORGE workspaces and repositories are outside this tool's scope.

## 4. Compile contract

The compile target is the EA entry point:

MQL5/Experts/QUANTFORGE/CISD/QUANTFORGE_CISD.mq5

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

## 6. Future Strategy Tester adapter

Strategy Tester automation is deliberately deferred. Before implementation, define:
- terminal installation and data-folder discovery;
- tester configuration (.ini) generation;
- exact symbol, timeframe, date range, modelling mode, deposit, leverage, and costs;
- data availability and history-quality manifest;
- deterministic test identity and source commit;
- report extraction and integrity hashes;
- handling of terminal processes, timeouts, and incomplete runs.

No test may silently use different inputs from the approved test manifest.

## 7. Security and operational constraints

The first release does not:
- submit, modify, or close orders;
- log in to or operate a broker account;
- activate AutoTrading;
- run unattended background polling;
- upload local files automatically;
- push commits to GitHub.

Any future background runner must use a narrow job allowlist, explicit local approval policy, bounded filesystem access, execution logs, and a kill switch.

## 8. Current acceptance state

- Repository scripts: CREATED.
- Documentation: CREATED.
- Windows PowerShell execution: NOT EXECUTED.
- Python runtime verification on target PC: NOT EXECUTED.
- MetaEditor compile: NOT EXECUTED.
- Strategy Tester: NOT IMPLEMENTED.
- Broker/demo validation: NOT EXECUTED.

The first user-side run is an environment and synchronization check, not a strategy validation.
