> HISTORICAL ALIGNMENT NOTICE (2026-11-28): This PowerShell/CLI-first LOC-1 implementation plan is retained as historical design input. It is not the selected Workbench application shell. Reuse only compatible job contracts or validation logic after review. The active application direction is Python Core with PySide6 UI, PowerShell 7 host support and the canonical Workbench/Arena protocols.

# QUANTFORGE Local Control Center — LOC-1 Implementation Plan

- Document ID: QF-LOC-1-PLAN-001
- Version: 0.1.0
- Status: HISTORICAL / SUPERSEDED AS PRIMARY APPLICATION PLAN / NOT IMPLEMENTED
- Date: 2026-11-25
- Parent contract: docs/09_LOCAL_CONTROL_CENTER/LOC-0_SPECIFICATION_AND_ACCEPTANCE.md
- Target: Windows 10/11 x64, PowerShell 7, Python task runtime
- Scope: Synthetic-only deterministic CLI prototype

## 1. Purpose and exit boundary

LOC-1 implements the first runnable local evidence pipeline over synthetic fixtures. It proves the execution envelope, provenance, artifact inventory, status derivation and report generation. It does not validate CISD strategy semantics and does not connect to MT5.

LOC-1 is accepted only when the Windows PowerShell 7 integration suite and Python contract tests pass against the same source commit, required artifacts are produced outside the repository, and negative tests demonstrate fail-closed behavior.

## 2. Reconciled source inventory

The existing Local Validation Bridge remains the owner of repository synchronization, CISD schema validation, CISD semantic validation, specialist validators and MetaEditor compilation.

| Existing capability | Existing source | Adapter policy |
|---|---|---|
| Safe repository sync | tools/local-validation/Sync-Repository.ps1 | Separate state-changing job; not called in LOC-1 |
| CISD JSON Schema validation | tools/cisd-validation/validate_schema.py | Reuse unchanged in a future registered adapter |
| CISD semantic validation | tools/cisd-validation/validate_semantics.py and test_validate_semantics.py | Reuse unchanged in a future registered adapter |
| RP-01 source/swing | tools/cisd-validation/rp01_source_swing.py | Future exact-path/hash-pinned adapter |
| RP-01 evidence integrity | tools/cisd-validation/rp01_evidence_integrity.py | Future exact-path/hash-pinned adapter |
| MetaEditor compile | tools/local-validation/compile_ea.py | Deferred until EA source and separate compile gate exist |
| Composite wrappers | Run-LocalValidation.ps1 and Run-SchemaValidationWithClipboard.ps1 | Do not invoke as generic LOC-1 jobs: they sync and/or write clipboard/report state and/or compile |
| Generic LOC orchestration | No existing implementation found | New LOC-specific code |
| Synthetic task | No existing equivalent found | One deterministic, no-network, no-MT5 test job |

LOC-1 does not wrap the composite scripts and does not copy any CISD event or semantic validation rule. Future adapters call exact reviewed modules, not wildcard directories.

## 3. Runtime architecture

### 3.1 Components

All new files are placed under tools/local-control-center/:

- Run-LocalControlCenter.ps1 — user-invoked PowerShell 7 entry point and process supervisor.
- loc_contracts.py — generic LOC registry, parameter, manifest and task-result contract helper; no CISD domain rules.
- registry/jobs.json — versioned exact allowlist.
- schemas/job-registry.schema.json — closed registry contract.
- schemas/run-manifest.schema.json — machine-readable run evidence contract.
- schemas/task-request.schema.json — structured task request contract.
- schemas/task-result.schema.json — task output contract.
- jobs/synthetic_evidence_check.py — only production-allowlisted LOC-1 task.
- fixtures/synthetic/ — deterministic synthetic JSON and binary fixtures.
- tests/ — Python contract tests and Windows PowerShell integration tests.
- README.md — setup, execution, output and troubleshooting.

### 3.2 Interpreter and dependencies

- Orchestration requires PowerShell 7; no silent fallback to Windows PowerShell 5.1.
- Python tasks use the existing isolated interpreter at %LOCALAPPDATA%\QUANTFORGE-CISD\schema-venv\Scripts\python.exe.
- No global-Python fallback and no automatic package installation.
- Reuse jsonschema>=4.22,<5 from tools/cisd-validation/requirements-schema.txt. If the isolated environment or dependency is absent, return BLOCKED.
- LOC schemas are new orchestration contracts. Reusing the jsonschema library does not reuse or duplicate CISD domain validation.

### 3.3 Process launch

- Registry selects only a fixed executor enum and repository-relative script path.
- PowerShell resolves the interpreter from the approved runtime profile and the script from the validated registry entry.
- Launch through System.Diagnostics.ProcessStartInfo with UseShellExecute=false and ArgumentList entries; never concatenate shell command text or accept a user-supplied executable/script path.
- Capture stdout/stderr concurrently, record exit code and timestamps, enforce per-job timeout, terminate the process tree on timeout, and prevent downstream jobs after any non-PASSED prerequisite.
- Task output is data, never orchestration instructions.
- LOC-1 is not an OS sandbox. Run unelevated with reviewed code and synthetic fixtures. No-network is a code/dependency contract, not a claim of OS-level network isolation.

## 4. Registry and script pinning

Each job is resolved by the exact pair job_id + version. Duplicate or unknown pairs fail closed. The registry declares executor, script path, script SHA-256, script_source_commit, closed parameter schema, input/output allowlists, timeout, output budget, network_access=false, requires_mt5=false, sequential mode and evidence requirements.

### Non-circular pinning procedure

A commit cannot contain a registry that embeds its own final commit SHA without a self-reference problem. Use this two-step procedure:

1. Commit reviewed script bytes and fixtures.
2. In a subsequent commit, add/update the registry entry with the script SHA-256 and script_source_commit pointing to the earlier commit that introduced those exact bytes.

At runtime:
- Verify script_source_commit is a valid 40-hex commit and an ancestor of the checked-out repository commit.
- Recompute exact script byte SHA-256 immediately before launch and compare it with the registry.
- Record actual run HEAD separately as manifest.repository.commit.
- Any mismatch blocks launch. Never auto-update a pin.
- Hash the registry file at runtime and record its SHA-256 in the manifest.

## 5. Run lifecycle

1. Require explicit invocation of the PowerShell entry point and exact job ID/version.
2. Verify OS, PowerShell version, approved Python interpreter and jsonschema availability.
3. Verify repository origin, branch, HEAD and working-tree policy; no automatic sync, checkout or Git mutation.
4. Load and validate registry; reject duplicate entries and unknown jobs.
5. Validate parameters against the selected job's closed schema.
6. Resolve paths, reject traversal/reparse points, and prove output root is outside the Git working tree.
7. Acquire a single-run lock using an exclusive file handle; fail if another process owns it.
8. Create a unique run directory under %LOCALAPPDATA%\QUANTFORGE-CISD\local-control-center\runs.
9. Write PREPARED then RUNNING manifest states before process launch.
10. Recheck script hash immediately before launch; launch with structured arguments.
11. Capture bounded stdout/stderr, timeout/cancellation and exit code.
12. Inventory outputs; reject undeclared files, unexpected file types and path escapes.
13. Hash exact input/output bytes using SHA-256 and validate task result/final manifest schemas.
14. Derive final status from all gates; generate report.md from the manifest.
15. Write SHA256SUMS.txt as a non-self-referential sidecar covering manifest and report.
16. Release the lock. No GitHub export or repository write is performed.

The manifest is the machine-readable source of truth. report.md is its deterministic projection. If they disagree, the run is INDETERMINATE. The checksum sidecar is not included in its own hash list.

## 6. Filesystem and evidence policy

Default evidence root:
%LOCALAPPDATA%\QUANTFORGE-CISD\local-control-center\runs

The root must be outside the canonical repository and any configured source working tree. Run IDs are UUIDs. Artifact paths in the manifest are relative to the run directory only.

Reject absolute output paths, parent traversal, symlinks/junctions/reparse points, resolved paths outside the run root, undeclared outputs, output size over budget, secret-like parameter names and real account/credential data.

The lock uses an exclusive open handle so process termination releases ownership. Stale lock-file contents are not treated as an active lock. No automatic deletion of evidence is performed.

## 7. Initial registry content

Only one production job is enabled in LOC-1:

- job_id: synthetic-evidence-check
- version: 1.0.0
- executor: python
- task: read fixture-valid-01.json and produce deterministic results/summary.json
- network_access: false
- requires_mt5: false
- execution_mode: sequential
- output: results/summary.json
- parameters: fixture_id restricted to the enumerated synthetic fixture

Failure and timeout test doubles are test-harness fixtures, not normal production registry entries. They are launched only by the acceptance test harness from test-controlled temporary directories with exact pinned test code.

## 8. Test design and AC mapping

| Test group | Main criteria |
|---|---|
| Registry/schema tests | LOC-AC-001, 003, 004, 005, 006, 011, 016 |
| Path and filesystem tests | LOC-AC-008, 018 |
| Output inventory/hash tests | LOC-AC-009, 010 |
| Status/report tests | LOC-AC-012, 013 |
| Process lifecycle tests | LOC-AC-007, 014 |
| Privacy and offline tests | LOC-AC-015, 017 |
| Lock/concurrency tests | LOC-AC-019 |
| Export boundary tests | LOC-AC-020: LOC-1 verifies export remains disabled and export_eligibility is LOCAL_ONLY; full allowlisted sanitized export/rejection testing is deferred to LOC-4 |
| Bridge reuse inventory review | LOC-AC-002 |

Negative cases include unknown job/version, duplicate registry key, wrong script hash, unknown parameter, wrong type, shell metacharacter as a value, traversal, absolute path, symlink/junction escape, undeclared output, tampered bytes, missing required evidence, contradictory report status, exit-zero with missing output, task failure, timeout, secret marker, missing isolated runtime, absent jsonschema, concurrent run and repository-local output.

No negative fixture contains a real credential; all markers are fake synthetic strings.

## 9. Implementation sequence

- LOC1-A: finalize schemas, registry contract and deterministic synthetic fixtures.
- LOC1-B: implement loc_contracts.py and Python unit tests.
- LOC1-C: implement the PowerShell 7 process supervisor and Windows integration tests.
- LOC1-D: run the complete suite on Windows 10 with PowerShell 7 and the isolated Python environment; preserve exact command, versions, source commit, test counts, exit codes and generated artifact hashes.
- LOC1-E: independent adversarial review, resolve findings, update Handoff and prepare the technical PR for Alice's merge.

No stage passes merely because its files exist.

## 10. Explicit non-goals and gates

LOC-1 excludes MT5 terminal/data access, broker/account credentials or orders, Strategy Tester/AutoTrading, WPF, GitHub export/push/PR automation, network requests, dynamic package installation, arbitrary command execution and Arena execution while QF-SEC-002 remains unverified.

Arena M-0003 remains BLOCKED. If the identity/fork gate is later satisfied, reconcile the older LOC-0 mission brief with this LOC-1 plan and create an exact new allowlist; the older mission does not authorize LOC-1 implementation.

## 11. Current evidence status

- Architecture and plan: SPECIFIED.
- New executable files: NOT IMPLEMENTED.
- Python contract tests: NOT EXECUTED.
- Windows PowerShell integration: NOT EXECUTED.
- Synthetic end-to-end run: NOT EXECUTED.
- MT5, WPF, broker/account, export and live trading: OUT OF SCOPE.
