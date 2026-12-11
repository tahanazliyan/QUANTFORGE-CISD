# Local Validation Bridge — Architecture and Operating Contract

**Status:** ACTIVE — PHASE 5B3 LOCAL VALIDATION PASSED; PHASE 5B4 IMPLEMENTATION AUTHORED / LOCAL VALIDATION PENDING  
**Implementation status:** Phase 5B3 integrated validation passed on Windows at commit `8eef393393a0e3f1d434ec6226fb092a70270b6a`. Phase 5B4 resolver, positive/negative smoke fixtures and runner are authored on `assistant/direct-development`; no Phase 5B4 Windows result is claimed yet. EA compilation remains a separate future gate because the EA source is not yet created.  
**Branch:** assistant/direct-development  
**Owner:** Project owner  
**Purpose:** Establish a safe, repeatable path from GitHub source to local MQL5 compilation evidence.

## 1. System boundary

The GitHub repository remains the source of truth for versioned project files. The user's Windows machine is the execution environment for MetaEditor and, later, MT5 Strategy Tester. The dedicated clone is located directly in the selected MT5 terminal's Experts project directory:

`%APPDATA%\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD`

ChatGPT authors and reviews repository changes and analyzes returned evidence; it does not claim direct access to the user's Windows process.

## 2. Components

- Sync-Repository.ps1: clone once, then fetch and fast-forward pull the development branch.
- Run-LocalValidation.ps1: orchestrate synchronization, Draft 2020-12 schema/fixture validation, Phase 4E semantic unit tests and coherent-bundle validation, then MetaEditor compilation.
- validate_schema.py: validate the schema meta-schema, positive fixtures and negative probes using the `jsonschema` dependency.
- validate_semantics.py: validate typed cross-record references, point-in-time availability, lifecycle/freshness/eligibility consistency, dependency DAG/path integrity, reevaluation references and replay lineage.
- test_validate_semantics.py + semantic_smoke_bundle.json: deterministic unit tests and a coherent multi-event positive bundle.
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

## 4. Schema and semantic validation / compile contract

The validation order is strict: schema meta-validation and fixtures → Phase 4E semantic unit tests → coherent semantic bundle → MetaEditor compilation. Any earlier failure or blocked prerequisite prevents later stages. The semantic validator is report-only and does not repair or mutate events. The schema validator runs first and blocks compilation on a missing dependency or failed schema/fixture validation. The runner does not install Python packages automatically; it prints the documented pip command when `jsonschema` is missing.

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
- Schema fixtures: Phase 5B3 Windows report confirmed Primary Schema 103 definitions, 36/36 positive fixtures and 52/52 negative probes; Evidence Schema 70 definitions, 15/15 positive fixtures and 36/36 negative probes.
- Phase 4E semantic validator, coherent bundle and unit tests: Windows-confirmed in the Phase 5B3 integrated run; 13/13 tests and six-event bundle with zero findings.
- Phase 4F canonical identity: Windows-confirmed in the Phase 5B3 integrated run; 21/21 tests and one-event identity bundle with zero findings.
- Path configuration: UPDATED in repository; not yet executed on Windows.
- Documentation: CREATED / UPDATED.
- Full Windows `Run-LocalValidation.ps1` orchestration: EXECUTED for Phase 4C. Isolated interpreter identified as `ISOLATED_SCHEMA_VENV`; schema validation PASSED (87 definitions, 24/24 positive fixtures, 31/31 negative probes). Phase 4D direct schema validator separately PASSED (103 definitions, 31/31 positive fixtures, 39/39 negative probes). Compile adapter correctly reported `BLOCKED_SOURCE_NOT_CREATED`; no MetaEditor compile was attempted. The first orchestration run exposed a PowerShell status-mapping defect, now corrected in the development branch.
- Python runtime verification on target PC: Python 3.14.7 and jsonschema 4.26.0 verified in isolated environment.
- MetaEditor compile: BLOCKED_SOURCE_NOT_CREATED / NOT EXECUTED; EA entry-point source is not yet created. The orchestration layer now distinguishes blocked prerequisites from actual compile failure.
- Strategy Tester: NOT IMPLEMENTED.
- Desktop EXE: CONCEPT ONLY / NOT IMPLEMENTED.
- Broker/demo validation: NOT EXECUTED.


## 10. Reproducible report capture

The canonical Phase 4E validation helper is `tools/local-validation/Run-SchemaValidationWithClipboard.ps1` (legacy filename retained).

It captures synchronization, schema, semantic unit-test and semantic-bundle output; writes the complete report to `%LOCALAPPDATA%\\QUANTFORGE-CISD\\validation`; and copies the same report to the Clipboard with `Set-Clipboard`. A separate machine-readable semantic JSON report is also written beside it. Users should paste only the text report rather than the interactive PowerShell transcript. The report is the evidence artifact; the console transcript is not required.

The helper does not run MetaEditor compilation or Strategy Tester. Semantic validation does not imply strategy correctness, C1/C2 qualification, broker validation, trading performance, or trading authorization.


## 11. RP-07 Phase 5B-3 validation gate

The new integrated runner is `tools/local-validation/Run-Phase5B3ValidationWithClipboard.ps1`. It first launches the Phase 4F baseline runner in a child Windows PowerShell process. That child performs the safe development-branch sync and then runs the primary Draft 2020-12 schema, Phase 4E semantic tests/bundle and Phase 4F JCS/identity tests/bundle. Only if that prerequisite returns exit code zero does the parent continue.

The Phase 5B-3-specific gates are then:

1. `validate_evidence_schema.py` checks `RP07_EVIDENCE_ARTIFACTS.schema.json` and its positive/negative fixtures with the Draft 2020-12 validator.
2. `test_evidence_hash_contract.py` tests the eleven versioned JCS/SHA-256 evidence content-hash projections.

The complete report is written to `%LOCALAPPDATA%\QUANTFORGE-CISD\validation\RP07_Phase5B3_Validation_Latest.txt` and copied to Clipboard.

Windows PowerShell orchestration hardening (awaiting target-machine confirmation):
- `Sync-Repository.ps1` temporarily uses non-terminating error preference only around native Git invocation and decides success from Git's actual `$LASTEXITCODE`; this prevents redirected Git stderr from pre-empting exit-code handling.
- The Phase 4F and Phase 5B-3 runners use a shared-pattern native-process capture helper for Git, Python, and child PowerShell invocations. Native stdout/stderr is collected while PowerShell error promotion is temporarily disabled only for the process call; the actual process exit code is then authoritative.
- This distinction matters for Python `unittest`, which normally writes its progress and summary to stderr even when tests pass. Redirecting that stream must not be mistaken for a test failure or interrupt exit-code capture.
- Phase 4F and Phase 5B-3 reports identify the failed orchestration stage and include available invocation/stack details.
- These are diagnostic/orchestration corrections only. They do not change schema semantics or count as validation evidence until the integrated runner passes on Windows.

Current branch-authored expectations are 103 primary-schema definitions with 36 positive fixtures and 52 negative probes; 70 definitions in the separate evidence schema with 15 positive fixtures and 36 negative probes; and 22 evidence-hash unit tests. These are authored test counts, **not execution results**. The integrated Phase 5B-3 Windows run is recorded as passed in the current acceptance state above; this historical note does not replace its captured report.

A Phase 5B-3 pass establishes only these schema and deterministic content-hash gates. It does not prove cross-record references semantically correct, resolve authoritative source/calendar/policy providers, execute RP-01..RP-06 specialist validators, compile the MQL5 EA, run Strategy Tester, establish profitability, or authorize live trading.

## 10. Phase 5B4 Cross-Record Resolver

The Phase 5B4 runner is `tools/local-validation/Run-Phase5B4ValidationWithClipboard.ps1`.

Run it from PowerShell 7 after the normal safe synchronization has completed and the working tree is clean:

```powershell
$Repo = Join-Path $env:APPDATA "MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD"
& "$Repo\tools\local-validation\Run-Phase5B4ValidationWithClipboard.ps1"
```

The Phase 5B4 runner itself does not push Git. Its Phase 5B3 prerequisite performs the established safe synchronization and may fast-forward the local branch. After that prerequisite, Phase 5B4 re-reads branch, HEAD and working-tree state. If the commit moved, it restarts from the newly synchronized runner script; a second movement during re-entry fails closed. Only the stable post-sync commit is tested and recorded in the HERMES control documents. The resolver's consumption lifecycle and timestamp rules are specified in `docs/04_SCHEMAS/RP07_PHASE_5B4D_CONSUMPTION_LIFECYCLE_AND_TEMPORAL_CONFORMANCE.md`. Per-Context finding scope and status isolation are specified in `docs/04_SCHEMAS/RP07_PHASE_5B4E_CONTEXT_FINDING_SCOPE_AND_STATUS_ISOLATION.md`. Qualification evaluation/decision timing and evidence requested-scope rules are specified in `docs/04_SCHEMAS/RP07_PHASE_5B4F_QUALIFICATION_TIME_AND_SCOPE_CONFORMANCE.md`. Context event-closure ordering and the mandatory source-event bundle pin for QUALIFIED decisions are specified in `docs/04_SCHEMAS/RP07_PHASE_5B4G_CONTEXT_EVENT_CLOSURE_AND_BUNDLE_PINNING.md`. It:
1. Re-runs the complete Phase 5B3 prerequisite chain.
2. Runs `test_cross_record_resolver.py` and requires exactly 63 executed tests; a successful exit code with undiscovered tests is rejected.
3. Builds and resolves a positive READY Validation Context bundle.
4. Builds and resolves positive Model A and Model B qualification bundles.
5. Runs the intentionally empty bundle and requires the resolver to return BLOCKED, not PASSED.
6. After all gates pass, safely backs up and updates both HERMES control documents with the verified commit and report IDs; the update is idempotent.

Expected terminal marker on success: `PHASE5B4_IMPLEMENTATION_VALIDATION_PASSED`.

Reports and generated fixtures are written under:

`%LOCALAPPDATA%\QUANTFORGE-CISD\validation\RP07-Phase5B4`

The control-document updater is `tools/local-validation/Update-HermesControlCenter-Phase5B4.ps1`; it creates timestamped backups and verifies both writes. If either control document is absent, the update is reported as skipped rather than inventing a replacement. The 63-test suite includes adversarial checks for MSS-candidate consumption while acceptance is pending, raw-break consumption after bar close, replay-lineage isolation, applicable epoch keys, purpose-specific selector policy family, point-in-time ordering, raw-break Swing polarity and no pre-close availability, dependency-scoped Context status isolation, late event-plane findings in Context closure, mandatory source-event bundle pinning for QUALIFIED decisions, payload-level typed event identity closure, source-event bundle dependency closure, qualification time ordering and requested-scope conformance, including targeted C1/C2 H1/MSS qualification gates. The controlling decision is `docs/04_SCHEMAS/RP07_PHASE_5B4D_CONSUMPTION_LIFECYCLE_AND_TEMPORAL_CONFORMANCE.md`.

This runner validates the implemented Context, Model A/B and fail-closed paths only. It does not claim full C1/C2 positive integration, RP-01..RP-06 specialist conformance, MetaEditor compilation, Strategy Tester performance or trading authorization. The Phase 5B4 local validation status remains NOT_EXECUTED until the user runs this runner and its report is reviewed.

