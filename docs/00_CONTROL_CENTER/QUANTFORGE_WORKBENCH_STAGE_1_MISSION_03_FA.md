# QUANTFORGE Workbench — Stage 1 / Mission 03

- Document ID: QF-WB1-M03-001
- Version: 1.0.3
- Status: **OWNER ACCEPTED / MISSION CLOSED; AC-016 VERIFIED / PASS; PAYLOAD INTEGRATED**
- Parent program: QF-WB-6-001 v1.0.5 — OWNER APPROVED / ACTIVE
- Previous Mission: WB1-M02 — ACCEPTED / INTEGRATED
- Mission authority: Alice, CTO / Chief Architect
- Product Owner and final authority: Taha
- Execution producer: Arena Workspace (bounded execution; ZIP delivery only)
- Repository: tahanazliyan/QUANTFORGE-CISD
- Canonical branch: assistant/direct-development
- Target platform: Windows 10 Pro 22H2 x64 (owner-reported build 19045)
- Python baseline: >=3.11,<3.15
- UI baseline: PySide6 6.12.0 / Qt Widgets
- Design baseline at draft registration: 1eed50e36228d561f6408e2181e4885197efbef0

> **Current disposition (2026-12-08): OWNER ACCEPTED / MISSION CLOSED; AC-016 VERIFIED / PASS; PAYLOAD INTEGRATED.** The technical scope below is the approved Mission contract. Dispatch and execution instructions in earlier sections are retained as historical process records; §17 is the authoritative final acceptance record. No `main` release or trading authorization is implied.

---

## 1. Objective and boundary

Deliver the first truthful Workbench Job Center with one real, bounded, in-process Workbench task and an observable execution lifecycle. The initial production task reuses the accepted WB1-M02 diagnostics collector:

- Job ID: **workbench.runtime_diagnostics**
- Job version: **1.0.0**
- Executor kind: fixed **IN_PROCESS_DIAGNOSTICS**
- Callable: the existing quantforge_workbench.diagnostics.collect_diagnostics
- Parameters: none
- Output contract: one valid immutable DiagnosticsSnapshot

The user must explicitly start the task. The page records the actual run, its state, timestamps, duration and result. No historical or demo rows may be fabricated.

The Job Center is a **cross-cutting Workbench control-plane page**, not an eighth capability domain. It must not be added to or used to mutate the seven-record CAPABILITIES registry. The seven capability cards and statuses remain unchanged.

This Mission is deliberately not a generic process runner, arbitrary task scheduler or implementation of the Local Execution Control (LOC-1) PowerShell supervisor. It provides only the first safe in-process task integration required to prove a real lifecycle in the Workbench UI.

## 2. Required user-visible result

### 2.1 Navigation

Add one first-class Job Center navigation entry immediately after Dashboard. Preserve the relative order and labels of all nine existing entries. The application therefore has ten navigation entries after this Mission:

1. Dashboard
2. Job Center
3. The existing seven capability-domain entries, in their current order
4. System Status

Job Center is not a capability record and must not change the Dashboard's seven-card inventory.

### 2.2 Job Center page

The page must display:

- One registered task: Local Runtime Diagnostics.
- Its stable job ID and version.
- A keyboard-accessible Run diagnostics action.
- A truthful empty state before the first run: No jobs have been run in this session.
- A session-only history of actual run records.
- For each run: run ID, job ID/version, lifecycle state, created/started/finished timestamps, duration, result summary and safe error detail where applicable.
- A clear notice: History is held in memory for this application session only; it is not persisted.

The initial page must not display fabricated queue depth, success rates, throughput, durations, job counts, progress percentages or pre-populated run history. Do not add a progress bar for the short diagnostic task.

### 2.3 Result presentation

The task output is the existing WB1-M02 DiagnosticsSnapshot. Display its overall Runtime Health (HEALTHY, DEGRADED or NOT READY) and derived PASS/UNKNOWN/FAIL counts as a task result, not as the Job lifecycle state.

The distinction is mandatory:

- Job state PASSED means the task ran and returned a structurally valid DiagnosticsSnapshot.
- Runtime Health may independently be HEALTHY, DEGRADED or NOT READY.
- A valid diagnostics run that discovers a failing runtime check is still a successfully executed job; it must show Job PASSED and Runtime Health NOT READY, not hide or rewrite the diagnostic result.
- An execution exception is a Job FAILED.
- A missing, malformed or unverifiable worker result is INDETERMINATE, never PASSED.

Dashboard and System Status remain unchanged; their WB1-M02 Refresh actions remain synchronous and independent. Do not add implicit cross-page refresh coupling.

## 3. Job definition and lifecycle contract

### 3.1 Immutable definition

The production registry contains exactly one immutable definition:

| Field | Required value |
|---|---|
| job_id | workbench.runtime_diagnostics |
| version | 1.0.0 |
| title | Local Runtime Diagnostics |
| executor_kind | IN_PROCESS_DIAGNOSTICS |
| callable | Existing collect_diagnostics |
| parameter schema | Empty; no user-supplied parameters |
| output type | DiagnosticsSnapshot |
| network capability | false |
| MT5/broker capability | false |
| filesystem-write capability | false |
| subprocess/shell capability | false |

The registry is a fixed, immutable tuple. No dynamic module loading, user-defined callable, script path, shell text, executable path, command string or arbitrary parameter dictionary is accepted.

### 3.2 Run identity and record

Every explicit start creates a fresh unique run ID. A run record is typed and immutable and contains at least:

- run UUID;
- immutable job ID and version;
- lifecycle state;
- timezone-aware local created/started/finished timestamps;
- elapsed duration measured with a monotonic clock;
- typed diagnostics result when available;
- concise safe summary and safe error detail.

Never place exception messages, stack traces, usernames, hostnames, personal paths, environment values or secrets in the visible record. A safe error may identify the exception class only.

### 3.3 Lifecycle states

The production v1 lifecycle is intentionally small:

| State | Meaning |
|---|---|
| PREPARED | Explicit start accepted and a run record created; worker not yet confirmed running |
| RUNNING | The single registered task is executing in its worker thread |
| PASSED | Task completed and its DiagnosticsSnapshot output passed structural/type validation |
| FAILED | The task raised an execution exception; safe failure evidence is retained |
| BLOCKED | Execution was not started because a required precondition failed or another run is still active |
| INDETERMINATE | Worker/result termination or output evidence is incomplete, malformed or inconsistent |

There is no queue. At most one run may be active. A second start request while a run is active is rejected as BLOCKED; it must not start another worker or silently queue work.

CANCELLED and TIMED_OUT are not claimed or exposed as working controls in this Mission. The only production task is short, local and bounded, with no user cancellation action. Future long-running or cancellable jobs require their own explicit timeout/cooperative-cancellation contract before these states or controls are enabled. Never use QThread.terminate().

### 3.4 Retry semantics

No automatic retry. After a terminal result the operator may explicitly start a new run, which receives a new run ID and timestamps. A new run never overwrites or mutates a prior record.

## 4. Execution and thread ownership

- The GUI thread owns WorkbenchMainWindow, the Job Center page, JobController, the in-memory run history and all presentation state.
- Execute the registered callable in one dedicated Qt worker thread using a worker QObject moved to a QThread.
- The worker receives only the fixed registered callable and no UI object or widget reference.
- The worker emits typed success/failure signals. The controller consumes them in the GUI thread and updates immutable run records; all UI updates happen on the GUI thread.
- At most one worker thread may be active. Do not introduce a thread pool, multiple concurrent workers, queue scheduler or background service.
- Keep strong references to the QThread and worker until the thread has actually finished. Connect cleanup to the real thread-finished signal.
- Do not let a worker mutate UI objects, the run-history collection or controller state directly.
- Do not start a job at application import or startup. Only the operator's explicit button click may start it.
- If the user attempts to close the main window while a worker is still active, do not destroy the running QThread or force-terminate it. Reject/defer close with a clear operator message until the bounded task finishes and thread cleanup is confirmed.
- Unexpected worker termination or malformed/missing output is INDETERMINATE; it is not a success.

The worker executes the existing M02 collector exactly once per run. Do not duplicate its checks or alter its aggregation semantics.

## 5. In-memory history and M04 boundary

- Keep at most 50 run records in memory.
- When the bound is reached, evict the oldest terminal record only. Never evict an active record.
- History exists only for the current process lifetime and is lost on normal application close/restart.
- No SQLite, database, filesystem persistence, settings, Event Log, Audit Log, structured append-only event store or history export is included.
- M04 remains the separate Mission for SQLite, settings and Event/Audit Log. M03 must not create a temporary persistence layer that M04 would need to replace.
- The session-only limitation must be visible in the UI and recorded in the Mission Report.

## 6. Technical constraints and non-goals

- Continue Python Core + PySide6 Qt Widgets and existing dependencies only.
- Use standard-library dataclasses/enums/UUID/time primitives and existing Qt threading primitives.
- Preserve pyproject.toml, Python range, project version and PySide6==6.12.0.
- No new third-party dependencies.
- No SQLite, persistence, settings, Event/Audit Log, scheduler or Job Center export.
- No PowerShell supervisor, LOC-1/LOC-2 implementation, external script execution, subprocess, shell, os.system, command runner, dynamic code loading or user-provided executable path.
- No network, cloud, telemetry, Git/GitHub, repository scan or Arena package inspection.
- No arbitrary task registration, runtime job-definition mutation, user-defined script or user-supplied task parameters.
- No MT5, broker, account, market data, trading, signal or order-submission behavior.
- Do not add or modify the seven capability-domain registry entries or infer that any capability domain is implemented.
- Do not change Dashboard/System Status diagnostics semantics.
- Do not claim Stage 1 completion, packaging readiness or closure of the PySide6 license/distribution gate.

## 7. Exact file allowlist

| Operation | Exact path |
|---|---|
| CREATE | src/quantforge_workbench/domain/job_models.py |
| CREATE | src/quantforge_workbench/domain/job_registry.py |
| CREATE | src/quantforge_workbench/job_controller.py |
| CREATE | src/quantforge_workbench/ui/pages/job_center_page.py |
| MODIFY | src/quantforge_workbench/ui/navigation.py |
| MODIFY | src/quantforge_workbench/ui/main_window.py |
| CREATE | tests/workbench/test_job_models.py |
| CREATE | tests/workbench/test_job_controller.py |
| CREATE | tests/workbench/test_job_center_page.py |
| MODIFY | tests/workbench/test_ui_smoke.py |

Before implementation, verify every CREATE path does not exist. If any exists, stop; do not overwrite, delete, rename or broaden scope.

No changes to pyproject.toml, diagnostics.py, Dashboard/System Status page files, capability registry, application entrypoints, schemas/validators, governance, CI, unrelated documentation, Git settings or any unlisted file. Any need to expand scope requires a revised contract and explicit review before Arena implementation.

## 8. Acceptance criteria

Report each independently as PASS, FAIL or NOT EXECUTED. Source inspection alone is not PASS.

| ID | Criterion | Required evidence |
|---|---|---|
| WB1-M03-AC-001 | JobDefinition and JobRun records are typed, immutable and validate stable ID/version/state/timestamp invariants. | Unit tests for valid and malformed definitions/records; immutable update behavior. |
| WB1-M03-AC-002 | The production registry contains exactly the single approved diagnostics job. | Registry tests for exact ID/version/executor/callable/output type and immutability. |
| WB1-M03-AC-003 | An explicit Run action invokes the M02 collector exactly once and returns a typed snapshot. | Injected collector call-count test and real collector integration test. |
| WB1-M03-AC-004 | Job lifecycle states and transition rules are truthful and terminal states cannot be rewritten. | Transition matrix tests covering PREPARED, RUNNING, PASSED, FAILED, BLOCKED and INDETERMINATE. |
| WB1-M03-AC-005 | Job PASSED is distinct from Runtime Health. | Test valid snapshots with HEALTHY, DEGRADED and NOT READY; all are successful task executions while the health value remains unchanged. |
| WB1-M03-AC-006 | Worker executes outside the GUI thread and updates UI only through Qt signals handled in the GUI thread. | Thread-identity, signal-delivery, page responsiveness and worker-to-UI isolation tests. |
| WB1-M03-AC-007 | At most one worker is active; a second concurrent start is BLOCKED and never queued. | Race/overlap tests proving one active run and zero second invocations. |
| WB1-M03-AC-008 | Exceptions and malformed/missing worker results cannot become PASSED or crash the UI. | Negative tests for exception, invalid return type, duplicate completion and unexpected termination paths. |
| WB1-M03-AC-009 | History is capped at 50 terminal records and remains memory-only. | Eviction tests; active record is never evicted; no file/SQLite writes; restart begins empty. |
| WB1-M03-AC-010 | Job Center empty state and available task are truthful; no jobs auto-run at import/startup. | UI tests before first run; no fabricated rows; collector call count remains zero until explicit click. |
| WB1-M03-AC-011 | Job Center displays run identity, lifecycle, timestamps, duration, result/health distinction and safe error detail. | UI assertions for PASSED, FAILED, BLOCKED and INDETERMINATE display states. |
| WB1-M03-AC-012 | Active worker lifetime is safe during window close and thread cleanup. | Tests showing close is rejected/deferred while active; no QThread destruction/terminate; cleanup completes after worker exit. |
| WB1-M03-AC-013 | Navigation has ten entries; the nine original entries retain their exact labels and relative order, with Job Center immediately after Dashboard. | Navigation and page-routing regression tests. |
| WB1-M03-AC-014 | M01/M02 UI and diagnostics regressions remain green at 1024 × 640. | Full existing + new unittest suite; Dashboard, System Status, seven capability cards and all prior refresh behavior remain unchanged. |
| WB1-M03-AC-015 | Scope, dependencies and security boundaries match this contract. | Full diff/path inventory, dependency comparison, secret scan and negative scan for subprocess, shell, network, persistence, SQLite, audit, Git, MT5 and order behavior. |
| WB1-M03-AC-016 | Real Windows GUI run is manually verified. | Windows 10 x64 version, Python/PySide6/Qt versions, exact SHA, command, full test count/exit code, GUI exit code, manual Run click and genuine screenshots. |

All applicable criteria must PASS before Mission acceptance. AC-016 requires an actual Windows GUI session. If not performed, it remains NOT EXECUTED and Mission acceptance is BLOCKED.

## 9. Required tests and Windows demonstration

Use an already-installed Python version in the declared range; the owner's known environment is Python 3.14.7 with PySide6/Qt 6.12.0. Do not alter or install into the recovered M01 validation environment.

    python --version
    python -m pip check

    $env:QT_QPA_PLATFORM = "offscreen"
    python -m unittest discover -s tests -p "test_*.py" -v
    $testExitCode = $LASTEXITCODE
    Remove-Item Env:QT_QPA_PLATFORM -ErrorAction SilentlyContinue
    if ($testExitCode -ne 0) { exit $testExitCode }

    python -m quantforge_workbench

The interactive GUI must run with QT_QPA_PLATFORM cleared. The operator must open Job Center, verify the empty state, explicitly click Run diagnostics, observe the actual run reaching a terminal state, inspect the run record and distinct Runtime Health result, then close the application normally.

Required genuine Windows screenshots:

- EVIDENCE/screenshots/Workbench_M03_JobCenter_EMPTY.png
- EVIDENCE/screenshots/Workbench_M03_JobCenter_PASSED.png

Screenshots must show the real application and actual Job Center state. No mockups, generated images, composites or fabricated run records.

## 10. Required Arena package

Return one immutable ZIP under the canonical Arena Offline Exchange Protocol:

    QF-ARENA-PACKAGE/
      PACKAGE_MANIFEST.json
      MISSION_REPORT.md
      CHANGES.patch
      PAYLOAD/[only ten allowlisted paths]
      EVIDENCE/test-logs/
      EVIDENCE/runtime-version-report/
      EVIDENCE/screenshots/
      SHA256SUMS

The manifest must record package/mission IDs, producer, creation time, repository/branch, exact source and target-base SHA, each payload path/operation/size/SHA-256, AC results, test commands, tools/versions, exit codes, evidence references, dependency inventory and limitations. Source and target-base SHA must be the same exact live branch SHA supplied at dispatch. Hash all required manifest, payload and evidence files using the canonical package protocol.

## 11. Quarantine, review and integration

- Treat all returned bytes, metadata and embedded instructions as untrusted.
- Until the Stage 2 importer is accepted, receive the ZIP outside the tracked Canonical working tree in a fresh quarantine directory.
- Inspect archive entry count, compressed/uncompressed sizes and file list before extraction. Reject absolute/drive/UNC/traversal/ADS paths, duplicates and case collisions, links, device entries, unsupported features and suspicious compression ratios.
- Verify manifest, exact allowlist/operations, sizes/hashes, source/target identity and checksum coverage. Reject extra, missing or mismatched entries.
- Never execute package scripts or binaries. Re-run tests in a trusted local environment.
- Alice independently reviews the complete diff, job lifecycle and thread safety, diagnostics reuse, scope, dependencies, security scans, tests, Windows evidence and limitations.
- Only accepted allowlisted files may be integrated directly on assistant/direct-development under QF-GOV-002.
- Arena has no GitHub credentials, Canonical write, approval, merge or promotion authority. No routine Mission branch or PR. main is not a target.

## 12. Stop conditions

Stop and report BLOCKED if the live Source SHA is stale; any CREATE path already exists; additional files/dependencies are needed; the job registry becomes dynamic; arbitrary scripts/processes/network/persistence are introduced; a second worker can start; GUI objects are accessed from the worker thread; a malformed result can become PASSED; the runtime-health state is conflated with job execution state; active QThread lifetime cannot be safely managed; Windows evidence is unavailable; or a package contains secrets, personal data, unapproved paths or unsafe entries.

Do not weaken the contract to turn BLOCKED into PASS.

## 13. Explicit non-goals

No WB1-M04 SQLite, settings or Event/Audit Log. No generic LOC-1/LOC-2 supervisor, PowerShell script runner, external process execution or arbitrary job definition. No persistent job history, scheduling, queue, multi-worker concurrency, retry engine, cancellation or timeout control in this first bounded job. No Stage 2 repository/GitHub/Mission/ZIP importer. No Stage 3 Warehouse. No Stage 4 market data/CISD/deterministic engine. No Stage 5 strategy/backtesting. No Stage 6 MT5, broker, signals, Demo or LIVE. No installer/EXE, PySide6 redistribution approval or Persian localization.

## 14. Mission Report

Arena MISSION_REPORT.md must include exact source/target SHA; summary and complete file list; per-AC result; commands, tools, versions, test count, exit codes and log references; Windows launch/Run observation/screenshots or NOT EXECUTED reason; job definition and lifecycle states; thread ownership and cleanup evidence; history-bound evidence; diagnostics health versus job-state distinction; dependency/security results; deviations, failed attempts, risks and next-Mission suggestion without self-authorization.

**Owner approval:** Taha explicitly approved this Mission v1.0.0 technical scope on 2026-12-03. This v1.0.1 record changes status metadata only; the technical scope and 16 acceptance criteria are unchanged. Arena dispatch is authorized only at a freshly pinned live source SHA. Alice's independent technical acceptance remains mandatory before integration.

## 16. Version history

| Version | Date | Change |
|---|---|---|
| 1.0.0 | 2026-12-03 | Initial technical draft for a bounded Job Center, one in-process Runtime Diagnostics job, Qt worker ownership, single-run lifecycle, session-only history and 16 acceptance criteria. |
| 1.0.1 | 2026-12-03 | Recorded explicit Project Owner approval and readiness for Arena dispatch; no technical requirement, file scope or acceptance criterion changed. |
| 1.0.2 | 2026-12-08 | Recorded completion of all 16 ACs, independent AC-016 Windows evidence review and Taha's final Owner acceptance. At that acceptance checkpoint, canonical payload integration remained pending; superseded by v1.0.3. |
| 1.0.3 | 2026-12-08 | Recorded successful exact ten-path integration on assistant/direct-development, remote read-back and exact-SHA Repository Quality CI success. Technical scope, allowlist and 16 ACs are unchanged. |


## 15. Historical owner approval and dispatch authorization — 2026-12-03 (superseded by §17)

- Owner: Taha, Project Owner.
- Decision: **APPROVED** on 2026-12-03 in the current QUANTFORGE continuation.
- Approved artifact: this Mission Brief v1.0.0 technical scope, now recorded as v1.0.1 with status-only metadata update.
- Dispatch: **AUTHORIZED** for Arena ZIP-only bounded execution.
- Historical status note: the `EXECUTION NOT STARTED` and dispatch-readiness statements in this section describe the 2026-12-03 checkpoint only. They were superseded by the completed execution and final acceptance recorded in §17 on 2026-12-08.
- Execution: **NOT STARTED** until Arena accepts the dispatch and begins its work.
- Dispatch source/target SHA: must be re-read from live assistant/direct-development immediately before dispatch; the dispatch manifest must set source_commit_sha and target_base_commit_sha to the same exact SHA.
- Arena must not write to Canonical, access GitHub credentials, self-review, approve or merge. Return one immutable ZIP under Arena Offline Exchange Protocol v1.2.0.
- Alice retains independent review and technical acceptance authority; Taha retains final acceptance and reserved approvals.
- This approval does not authorize M04, LOC-1/LOC-2, arbitrary process execution, persistence, network, MT5, broker, Demo or LIVE behavior.


## 17. Final acceptance and closeout — 2026-12-08

- Owner decision: `APPROVED — ACCEPT WB1-M03 MISSION`; Mission disposition: **OWNER ACCEPTED / MISSION CLOSED**.
- R2 package: `QF-ARENA-PKG-WB1-M03-001-R2-TESTFIX.zip`; SHA-256 `49cd014d0433d789bcd49d42fe4e6dde6d635a7229aa4738bbf748657b83bab3`.
- R2 changed only `tests/workbench/test_ui_smoke.py` relative to R1-DOCFIX; the style-aware scrollbar assertion is the sole payload delta. No runtime source or dependency changed in R2.
- AC-016: **VERIFIED / PASS**. Windows 10 x64 Build 19045; Python 3.14.7; PySide6/Qt 6.12.0; pip check exit 0; 205 tests, exit 0; real GUI exit 0; manual Run diagnostics click confirmed; Job State PASSED; Runtime Health HEALTHY.
- Alice independently verified the bridge artifact, R2 source archive hash, all 51 package checksum records, report/log consistency, and both original screenshots. Screenshot hashes: EMPTY `d4ca8822cdb2aa094905e6a914ba7eb3329fcff154d1bec9e340d265f160c6f0`; PASSED `eb240b32fb120066970511eb82090723d55fc349c517643afad5e239753f87d7`.
- Sanitized canonical closeout: `Arena/approved/WB1-M03/QF-WB1-M03-CLOSEOUT-2026-12-08.md`.
- At the time of this Owner acceptance checkpoint, the ten-path R2 payload had not yet been integrated. The subsequent controlled integration, remote read-back and exact-SHA CI outcome are recorded in §18. No change to `main` is authorized or performed.
- WB1-M04 remains NOT STARTED. Stage 1 remains IN PROGRESS; all seven capability domains remain NOT IMPLEMENTED. PySide6 distribution/license review remains OPEN. MT5 READ_ONLY; Demo NOT AUTHORIZED; LIVE DISABLED / LOCKED / NOT AUTHORIZED.

## 18. Canonical payload integration and exact-SHA CI — 2026-12-08

- Integration disposition: **INTEGRATED / VERIFIED** on canonical development branch `assistant/direct-development`.
- Accepted source package: `QF-ARENA-PKG-WB1-M03-001-R2-TESTFIX.zip`; SHA-256 `49cd014d0433d789bcd49d42fe4e6dde6d635a7229aa4738bbf748657b83bab3`.
- Integration commit: [`eaa70e7abe3d942e7317561f0cc1d5f671fb2d53`](https://github.com/tahanazliyan/QUANTFORGE-CISD/commit/eaa70e7abe3d942e7317561f0cc1d5f671fb2d53); parent `b128c913896d5c98ed1468e54ecc52a1cf170280`.
- Commit inventory: exactly the ten paths in §7 — seven CREATE and three MODIFY; no other path. The ten staged/committed Git blobs were independently checked against the R2 payload. Sixteen unchanged baseline payload records were verified before application.
- Windows pre-commit verification: Python 3.14.7 x64, PySide6 6.12.0, Qt 6.12.0; `pip check` exit 0; full unittest suite 205/205, exit 0.
- Push exit code 0; live GitHub development branch read-back matched `eaa70e7abe3d942e7317561f0cc1d5f671fb2d53`.
- Repository Quality Push Run #155: [48069369385 — SUCCESS](https://github.com/tahanazliyan/QUANTFORGE-CISD/actions/runs/48069369385); PR Check [48069382760 — SUCCESS](https://github.com/tahanazliyan/QUANTFORGE-CISD/actions/runs/48069382760); both run head SHAs exactly match the integration commit.
- The 14 pre-existing M02 Arena inbox files remained intact and SHA-256 matched; 23 generated Python bytecode files were moved to reversible external backup and hash/size verified. Neither group entered the M03 commit.
- `main` remains unchanged at `2cfe5ce1151132b0f4874fb70b87c3206d8543ca`; no release or merge to `main` was performed or authorized.
- Mission acceptance and Stage completion remain distinct: WB1-M03 is OWNER ACCEPTED / CLOSED / INTEGRATED; QF-WB-6 Stage 1 remains IN PROGRESS; WB1-M04 remains NOT STARTED. Seven capability domains remain NOT IMPLEMENTED; PySide6 distribution/license review remains OPEN. MT5 READ_ONLY; Demo NOT AUTHORIZED; LIVE DISABLED / LOCKED / NOT AUTHORIZED.
