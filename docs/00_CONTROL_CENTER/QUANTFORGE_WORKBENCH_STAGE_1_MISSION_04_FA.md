# QUANTFORGE Workbench — Stage 1 / Mission 04

- Document ID: QF-WB1-M04-001
- Version: 0.1.0
- Status: **DRAFT / OWNER REVIEW REQUIRED / NOT APPROVED / NOT DISPATCHED**
- Parent program: QF-WB-6-001 v1.0.7 — OWNER APPROVED / ACTIVE
- Previous Mission: WB1-M03 — OWNER ACCEPTED / MISSION CLOSED / PAYLOAD INTEGRATED
- Technical authority and Mission design: Alice, CTO / Chief Architect
- Product Owner and final authority: Taha
- Execution producer: Arena Workspace (only after explicit Owner approval; ZIP delivery only)
- Repository: `tahanazliyan/QUANTFORGE-CISD`
- Routine development branch: `assistant/direct-development`
- Draft source baseline reviewed: `5f89e836e881698945eae01a59b33fdc2d4933f8`
- Target platform: Windows 10 Pro 22H2 x64; Python `>=3.11,<3.15`; PySide6 `6.12.0` / Qt Widgets
- Canonical technical parent: System Architecture v0.4.0 / QF-ARCH-003

> **Approval gate:** This document is a technical proposal for Owner review. It does not authorize Arena dispatch, implementation, database migration, schema changes, local machine modification, release or any trading operation. Before dispatch, the exact current development HEAD must be re-read and pinned; the source baseline above is a draft-review snapshot only.

---

## 1. Mission objective

Extend the accepted Workbench Foundation Shell and Job Center with the minimum real local persistence foundation needed by Stage 1:

1. SQLite-backed operational state and persisted Job history.
2. A fixed, typed and non-sensitive Settings registry with a working Settings dialog.
3. An operational append-only Event/Audit Log with a read-only viewer.
4. Startup recovery for interrupted Job runs.
5. Explicit storage-health and failure behavior that never silently falls back to memory-only operation.

This Mission completes the persistence slice that WB1-M03 deliberately excluded. It must preserve the approved Local-first Modular Monolith and keep SQLite behind Python Core/application interfaces. PySide6 remains presentation only.

## 2. Evidence-backed starting point

The following facts were independently inspected at the draft source baseline:

- `src/quantforge_workbench/job_controller.py` owns Job lifecycle transitions and an in-memory history list capped at 50 records.
- `JobController` consumes worker signals on the GUI thread. The diagnostics worker executes the fixed M02 collector and receives no UI object.
- `src/quantforge_workbench/ui/pages/job_center_page.py` explicitly tells the operator that history is session-only and is not persisted.
- `src/quantforge_workbench/app.py` currently assembles the QApplication and main window but has no persistence service composition.
- `pyproject.toml` currently requires only `PySide6==6.12.0` as a runtime dependency. Python's standard-library `sqlite3` module is sufficient; this Mission proposes no new third-party dependency.
- No Workbench SQLite, Settings, operational Event/Audit or Migration implementation exists in the inspected Tree.
- System Architecture §8.5 and QF-ARCH-003 select SQLite for operational state, configuration metadata and Job history; versioned filesystem artifacts remain authoritative for large/immutable evidence.

M03's accepted in-memory lifecycle contract remains the behavioral baseline. M04 must not rewrite M03's terminal-state semantics, diagnostics collection or single-worker execution model.

## 3. Proposed architecture

### 3.1 Local database location and ownership

- Windows database path: `%LOCALAPPDATA%\QUANTFORGE\Workbench\workbench.sqlite3`.
- The database, WAL and SHM files must remain outside the Git working tree and outside Arena packages.
- The application composition layer creates one SQLite connection on the GUI/application thread. The default SQLite `check_same_thread=True` protection remains enabled.
- All database calls, repository operations, settings writes and audit writes execute on the GUI thread. The diagnostics worker must never receive the SQLite connection, a repository object or any UI/service object.
- Do not store large datasets, market-data files, reports, screenshots or immutable evidence bytes in SQLite. Store only operational relational records and references when a future approved contract requires them.

### 3.2 SQLite connection and migration contract

Use the Python standard-library `sqlite3` module only.

Required connection settings:

- `PRAGMA foreign_keys=ON`.
- `PRAGMA journal_mode=WAL`.
- `PRAGMA synchronous=FULL`.
- A finite `busy_timeout` of 5000 ms.
- Parameterized SQL for all data values; never interpolate user-controlled values into SQL.

Use `PRAGMA user_version` as the canonical schema-version marker. Migrations must be ordered, explicit, versioned Python functions and transactional. A failed migration must roll back without leaving a partially-created schema. A database whose schema version is newer than the application supports must be rejected clearly; do not downgrade, overwrite or recreate it.

The initial schema is version 1 and contains only these operational tables:

| Table | Responsibility |
|---|---|
| `job_runs` | Latest valid state for each unique Job run, with typed timestamps and a strictly serialized safe result |
| `settings` | Versioned JSON values for a fixed allowlist of non-sensitive application preferences |
| `audit_events` | Append-only application operational events with stable IDs, UTC timestamps and constrained payloads |

Add the necessary indexes and integrity constraints. Database state changes and their corresponding audit events must be committed in the same transaction.

### 3.3 Job history persistence

- Persist every real Job record, including PREPARED, RUNNING, PASSED, FAILED, BLOCKED and INDETERMINATE; do not persist fabricated or fixture rows.
- The initial PREPARED record plus its audit event must commit successfully before the worker is launched. If that initial write fails, do not start the task.
- Subsequent state changes are persisted by the GUI-thread controller after it consumes the actual worker signal. The state row and matching audit event are one atomic transaction.
- Preserve the M03 transition matrix, one-active-worker guard, real timestamps, monotonic duration, safe error class only and the distinction between Job execution state and Runtime Health.
- Persist the typed `DiagnosticsSnapshot` using an explicit, versioned JSON serializer/deserializer. Do not use `pickle`, dynamic imports, arbitrary object serialization or raw exception messages.
- The database retains all Job runs; there is no automatic pruning or deletion in this Mission. For the current Job Center presentation and in-memory controller, load/display the newest 50 records to preserve the M03 UI/memory bound. Older records remain stored and queryable by the repository layer.
- Terminal Job states are final. Enforce legal transitions in application logic and add database-level guards against terminal-state rewrites and illegal state edges.

### 3.4 Interrupted-run recovery

At successful application startup, inspect persisted PREPARED/RUNNING records left by a prior process. In one transaction:

1. Convert each such record to INDETERMINATE.
2. Set a truthful finish timestamp.
3. Do not invent a duration or a result when the evidence is incomplete.
4. Append a corresponding recovery audit event.
5. Never auto-run, resume or retry an interrupted task.

This prevents a stale RUNNING row from being presented as an active or successful job after restart.

### 3.5 Settings registry and user interface

Settings are a fixed allowlist, not arbitrary key/value storage. Use explicit type/range validation and code-defined defaults.

Initial proposed settings:

| Key | Type / allowed values | Default | Use |
|---|---|---|---|
| `ui.remember_last_page` | Boolean | `false` | Restore the last selected existing navigation page on startup |
| `ui.last_selected_nav_id` | Enum from current `NAV_ITEMS` IDs | `dashboard` | Internal value used only when the prior option is enabled |
| `ui.restore_window_size` | Boolean | `false` | Restore the last valid window size |
| `ui.window_width` | Integer 1024–3840 | 1280 | Internal saved width |
| `ui.window_height` | Integer 640–2160 | 800 | Internal saved height |

The Settings dialog exposes only the two operator preferences (`remember_last_page`, `restore_window_size`). Internal navigation/size values are updated only by application code and are validated against the existing navigation IDs and window bounds.

- Settings changes must persist and append `settings.changed` in one transaction.
- Failed writes must leave the previous persisted setting active and display a clear error.
- No theme, language, custom path, arbitrary command, credential, token, broker/account or secret setting is introduced.
- Provide a `Workbench → Settings` menu action. Do not add a new sidebar navigation item or alter the ten-entry navigation order.

### 3.6 Operational Event/Audit Log

The Event/Audit Log is a cross-cutting Workbench operational facility, not the full Evidence, Audit & Journal capability domain and not the CISD market-structure event system.

The initial fixed event types are:

- `application.started`
- `application.closed`
- `settings.changed`
- `job.prepared`
- `job.started`
- `job.blocked`
- `job.finished`
- `job.recovered_indeterminate`

Requirements:

- Each event has a unique event ID, UTC timestamp, fixed event type, entity type/ID, payload schema version and explicitly allowlisted JSON payload.
- No arbitrary free-form user text, raw exception message, traceback, local username, hostname, environment dump, personal path, credential or account identifier may be included.
- Database triggers must reject application-level UPDATE and DELETE against `audit_events`. This is an application-level append-only control, not a claim of cryptographic tamper-proof storage against a local OS administrator.
- The viewer is read-only, reachable from a `Tools → Event/Audit Log` menu action and displays the newest 200 events. All events remain stored; no purge, edit or export control is included.
- A job state transition and its event record must be atomic. A settings change and its event record must be atomic.

### 3.7 Service and presentation boundaries

Proposed dependency direction:

```text
PySide6 UI
  -> Application Services / Ports
      -> Domain models and fixed Settings/Event contracts
      -> SQLite Infrastructure Adapters
          -> Python sqlite3
```

- Add typed application ports for JobRun persistence, Settings and AuditEvent access.
- Construct and inject the services at application startup; importing modules must not open a database or create files.
- Keep SQLite implementation details out of widgets and domain models.
- Add Settings and Event/Audit dialogs to existing menus; do not replace the seven capability pages or mark a full capability domain implemented.
- Expose storage status separately from M02 Runtime Health. Do not change the five M02 diagnostics checks or redefine HEALTHY/DEGRADED/NOT_READY.

### 3.8 Failure and degraded-storage behavior

Fail closed; do not silently revert to in-memory-only mode.

- Database open or migration failure: show a safe startup error and stop application startup with a non-zero exit code. Do not recreate, truncate or downgrade the database.
- Initial PREPARED persistence failure: do not launch the Job worker.
- A later transition/audit transaction failure: preserve the actual in-memory task outcome, mark its persistence state as NOT SAVED, set storage health to DEGRADED, disable subsequent state-changing operations and display a clear warning. Never label an unsaved record as persisted.
- On the next successful startup, any last committed PREPARED/RUNNING row is recovered to INDETERMINATE.
- A settings transaction failure must not report success and must not leave the UI showing an unapplied value as saved.
- No automatic retry, silent repair, memory-only fallback or destructive database reset is allowed.

---

## 4. Exact mission boundary

### 4.1 Included

- One local SQLite operational database and schema version 1.
- Transactional migration bootstrap and explicit storage-health handling.
- Persistence for the existing fixed M03 Job lifecycle and latest-50 UI hydration.
- Startup recovery for interrupted runs.
- Fixed, typed, non-sensitive UI Settings.
- Settings dialog and read-only operational Event/Audit Log dialog.
- Atomic audit writes for application lifecycle, settings changes and Job transitions.
- Automated tests plus real Windows GUI evidence for persistence across restart.

### 4.2 Explicit non-goals

- No CISD market-structure event schema, strategy event, canonical candle, source-admission, Calendar, timezone, provenance or backtest schema changes.
- No market data, dataset warehouse, large artifact bytes, report/screenshot storage or artifact hash service.
- No MT5 terminal, broker/account access, orders, signals, Demo or LIVE behavior.
- No generic Job scheduler, queue, parallel worker, subprocess, shell, PowerShell runner, retry engine, cancellation or timeout feature.
- No arbitrary Settings key, secret manager, credential storage or custom filesystem path setting.
- No audit log edit/delete/export, purge UI, retention job, backup/restore utility, cloud sync, telemetry or network service.
- No multi-user authentication, remote database, database server, microservice or new third-party dependency.
- No Arena ZIP importer or automatic package execution.
- No PySide6 packaging/license closure, installer or Stage 1 exit claim.
- No change to the seven Capability Domain registry definitions/statuses. The Settings and operational Audit dialogs remain cross-cutting application tools; the full Evidence, Audit & Journal domain remains NOT IMPLEMENTED.

---

## 5. Acceptance criteria

Each criterion must be reported as PASS, FAIL or NOT EXECUTED with direct evidence.

| ID | Acceptance criterion | Required evidence |
|---|---|---|
| WB1-M04-AC-001 | The production database is created only at the approved local application-data path, outside the repository. | Runtime path report and negative check proving the DB/WAL/SHM files are not under the Git worktree. |
| WB1-M04-AC-002 | SQLite uses the pinned stdlib implementation and required connection pragmas; all DB calls remain on the GUI/application thread. | Runtime probe, thread-identity tests and source/dependency inventory. |
| WB1-M04-AC-003 | Schema version 1 is applied transactionally and future/unknown schema versions fail closed. | Fresh-database, repeated-start, injected migration-failure and newer-user_version tests. |
| WB1-M04-AC-004 | The three tables, indexes, constraints and migration marker match the approved schema contract. | Schema introspection report and negative constraint tests. |
| WB1-M04-AC-005 | Settings accept only the fixed keys and typed/ranged values; invalid keys, types and values are rejected. | Positive, negative and boundary tests for every setting. |
| WB1-M04-AC-006 | Settings changes and corresponding audit events commit atomically and survive restart. | Save/reload GUI flow, event query and injected rollback test. |
| WB1-M04-AC-007 | The Settings dialog provides working last-page and window-size preferences without expanding navigation. | Windows GUI evidence and exact ten-entry navigation regression. |
| WB1-M04-AC-008 | Every actual Job run is persisted with a unique ID, fixed job/version identity, state, aware timestamps, duration where valid and safe result/error data. | Repository tests for all six Job states and typed DiagnosticsSnapshot round-trip. |
| WB1-M04-AC-009 | Job state changes preserve the exact M03 transition matrix and terminal-state finality. | Transition matrix tests plus database-trigger negative tests. |
| WB1-M04-AC-010 | The PREPARED record is committed before a worker starts; an initial persistence failure prevents execution. | Fault-injection test proving the collector call count remains zero when the insert fails. |
| WB1-M04-AC-011 | A Job state transition and its audit event are one atomic transaction. | Injected audit-write failure proves the transaction rolls back and no false persisted terminal state is reported. |
| WB1-M04-AC-012 | All Job rows remain stored while the UI/controller displays no more than the latest 50 rows. | More-than-50-run test; verify older DB rows remain present and no automatic deletion occurs. |
| WB1-M04-AC-013 | On startup, stale PREPARED/RUNNING rows become INDETERMINATE with no fabricated result/duration and a recovery event. | Simulated interrupted-process fixture and restart recovery tests. |
| WB1-M04-AC-014 | The Event/Audit Log records only fixed, allowlisted event types/payloads and uses UTC-aware timestamps. | Positive/negative payload validation and timestamp round-trip tests. |
| WB1-M04-AC-015 | Audit rows reject UPDATE/DELETE through the application database contract. | Trigger tests; documentation explicitly avoids claiming protection from a local administrator. |
| WB1-M04-AC-016 | The read-only Event/Audit viewer shows the newest 200 events and cannot edit, delete or export them. | UI test and genuine Windows screenshot/manual inspection. |
| WB1-M04-AC-017 | Database operations never run in the Qt worker thread; workers receive no database/service/UI references. | Thread-identity and worker-isolation tests; source review. |
| WB1-M04-AC-018 | Startup, Job persistence and settings-write failures are visible and fail closed; there is no silent memory-only fallback. | Fault-injection tests and manual failure-state observation. |
| WB1-M04-AC-019 | M01/M02/M03 behavior and the existing 205-test suite remain regression-clean; no diagnostic semantics or capability status is silently changed. | Full unittest report with exact count/exit code, baseline comparison and capability/navigation assertions. |
| WB1-M04-AC-020 | The application remains runnable on the declared Windows/Python/PySide6 baseline and persists a Job across application restart. | Genuine Windows 10 x64 report, Python/PySide6/Qt versions, `pip check`, test output, GUI launch, explicit Run diagnostics, normal close/restart and observed restored record. |
| WB1-M04-AC-021 | No new runtime dependency, network/process execution, secret collection, repository write or trading capability is introduced. | Dependency diff, secret scan, negative source scan and complete changed-path inventory. |
| WB1-M04-AC-022 | Storage status remains separate from M02 Runtime Health and no full Capability Domain is marked implemented. | UI assertions and capability-registry diff review. |

All criteria applicable to a source package must pass before technical acceptance. AC-020 requires actual Windows GUI execution; CI or source inspection alone cannot satisfy it.

---

## 6. Validation and Windows demonstration

Required baseline:

- Windows 10 Pro 22H2 x64, build 19045 (Owner environment; re-confirm at execution).
- Python `>=3.11,<3.15`; previously evidenced Owner environment: Python 3.14.7 x64.
- PySide6/Qt `6.12.0`.
- Existing isolated Workbench Python environment; do not alter or overwrite the recovered environment.
- `python -m pip check` must exit 0.
- `python -m unittest discover -s tests -p "test_*.py" -v` must exit 0; report the actual count.

Manual GUI scenario:

1. Launch Workbench with a fresh temporary test database; verify startup migration reaches schema version 1.
2. Open Settings, enable last-page and window-size preferences, save and close normally.
3. Relaunch and verify the saved page/size behavior.
4. Open Job Center; explicitly click Run diagnostics once and observe the real state transitions.
5. Close normally and relaunch. Verify that the real Job record and typed result are restored; no task auto-runs.
6. Open Event/Audit Log and inspect application, settings and Job events.
7. Verify the actual production DB path is under `%LOCALAPPDATA%\QUANTFORGE\Workbench\`, not under the repository.
8. Verify ten navigation entries, seven capability statuses and M02 Runtime Health semantics remain unchanged.

Use isolated temporary directories for tests and failure injection. Do not delete, replace or corrupt the Owner's existing local database during testing.

---

## 7. Exact file allowlist

Only the paths below may be changed by the eventual approved Mission package. Verify every CREATE path is absent immediately before implementation. Any additional required path, dependency or schema change is a stop condition and requires revised review.

### CREATE — 20 paths

| Operation | Exact path |
|---|---|
| CREATE | `src/quantforge_workbench/application/__init__.py` |
| CREATE | `src/quantforge_workbench/application/ports.py` |
| CREATE | `src/quantforge_workbench/application/settings_service.py` |
| CREATE | `src/quantforge_workbench/application/workbench_services.py` |
| CREATE | `src/quantforge_workbench/domain/audit_events.py` |
| CREATE | `src/quantforge_workbench/domain/settings.py` |
| CREATE | `src/quantforge_workbench/infrastructure/__init__.py` |
| CREATE | `src/quantforge_workbench/infrastructure/sqlite_database.py` |
| CREATE | `src/quantforge_workbench/infrastructure/sqlite_migrations.py` |
| CREATE | `src/quantforge_workbench/infrastructure/sqlite_job_run_repository.py` |
| CREATE | `src/quantforge_workbench/infrastructure/sqlite_settings_repository.py` |
| CREATE | `src/quantforge_workbench/infrastructure/sqlite_audit_repository.py` |
| CREATE | `src/quantforge_workbench/ui/dialogs/__init__.py` |
| CREATE | `src/quantforge_workbench/ui/dialogs/settings_dialog.py` |
| CREATE | `src/quantforge_workbench/ui/dialogs/audit_log_dialog.py` |
| CREATE | `tests/workbench/test_sqlite_database.py` |
| CREATE | `tests/workbench/test_settings_service.py` |
| CREATE | `tests/workbench/test_job_run_persistence.py` |
| CREATE | `tests/workbench/test_audit_log.py` |
| CREATE | `tests/workbench/test_workbench_services.py` |

### MODIFY — 6 paths

| Operation | Exact path |
|---|---|
| MODIFY | `src/quantforge_workbench/app.py` |
| MODIFY | `src/quantforge_workbench/job_controller.py` |
| MODIFY | `src/quantforge_workbench/ui/main_window.py` |
| MODIFY | `src/quantforge_workbench/ui/pages/job_center_page.py` |
| MODIFY | `tests/workbench/test_job_controller.py` |
| MODIFY | `tests/workbench/test_ui_smoke.py` |

No other file may be changed. In particular: no `pyproject.toml`, `diagnostics.py`, `domain/job_models.py`, capability registry, navigation model, Dashboard/System Status source, CISD schema, validator, CI workflow, GitHub setting, `main` or unrelated documentation changes.

---

## 8. Arena package, quarantine and review contract

This Mission is NOT dispatched. After separate explicit Owner approval:

- Alice must re-read and pin the exact live `assistant/direct-development` HEAD as both source and target-base SHA.
- Arena receives only this approved Mission Brief and the minimum sanitized files required to implement the exact allowlist.
- Arena returns one immutable ZIP under the current Arena Offline Workspace & Artifact Exchange Protocol.
- The package must include a manifest, report, patch, exact payload, test/runtime evidence and SHA-256 sidecar.
- Until Workbench's ZIP importer exists, receive the package outside the tracked repository in a fresh quarantine directory. Inspect archive structure and validate entry counts, paths, operations, sizes, hashes and source-base identity before extraction.
- Never execute Arena scripts or binaries. Re-run tests in the trusted environment.
- Alice reviews the complete diff, tests, SQLite schema/migrations, thread ownership, data minimization, failure handling, dependency/security scans and Windows evidence.
- Accepted allowlisted files are integrated directly on `assistant/direct-development` under QF-GOV-002. No routine task branch or PR is created. `main` is not a target.

Arena has no Canonical write, approval, merge or release authority.

## 9. Stop conditions

Stop and report BLOCKED if:

- the live Source SHA differs from the dispatch pin;
- any CREATE path already exists or any path outside the allowlist is required;
- an external dependency, separate database server, network access or process execution is proposed;
- a worker thread receives a database connection or writes persistence directly;
- terminal Job states can be rewritten, a stale task can be auto-resumed, or a task can auto-run at startup;
- arbitrary setting keys, secret values, credentials, custom paths or free-form executable controls are introduced;
- job persistence and audit writes are not atomic;
- a migration can partially apply, downgrade a newer database or silently recreate a corrupt database;
- audit data can be edited/deleted through the application contract;
- a persistence failure silently falls back to memory-only mode or reports data as saved;
- a result serializer uses pickle/dynamic loading or stores unsafe diagnostics content;
- Windows execution evidence is unavailable;
- any payload includes secret, personal/account data, unsafe archive entry or unapproved file.

---

## 10. Definition of technical completion

The Mission may be recommended for Alice technical acceptance only after:

- all applicable ACs have direct evidence;
- the exact allowlist and complete diff pass independent review;
- the full existing and new test suite passes;
- Windows manual persistence/restart evidence is inspected;
- the package hash/manifest/path checks pass;
- exact-SHA repository-quality CI passes after integration.

Mission closure still requires Taha's explicit acceptance. Successful M04 does not close Stage 1; WB1-M05 and the Stage-1 exit gate remain separate.

## 11. Owner review and authorization

**Current disposition: NOT APPROVED / NOT DISPATCHED.**

The Owner is asked to review and explicitly accept or reject:

1. Mission objective and scope in §§1–4.
2. Proposed database path and schema-v1/migration contract in §3.
3. Fixed Settings registry and operational Event/Audit event set in §§3.5–3.6.
4. Failure/recovery policy and append-only limitations in §3.8.
5. The exact 26-path allowlist in §7.
6. Acceptance criteria WB1-M04-AC-001 through AC-022.

Only after explicit acceptance of this exact version may Alice pin a fresh source SHA and authorize Arena ZIP-only dispatch. Owner approval does not waive Alice's independent technical/package review or any later integration evidence.

Suggested approval record:

`APPROVED — ACCEPT WB1-M04 MISSION v0.1.0`

A scope change requires a new Mission Brief version and renewed review.

## 12. Version history

| Version | Date | Change |
|---|---|---|
| 0.1.0 | 2026-12-08 | Initial technical Mission proposal: SQLite schema/migrations, persisted Job history, typed Settings, operational append-only Event/Audit Log, recovery, failure policy, 22 ACs and an exact 26-path allowlist. DRAFT / OWNER REVIEW REQUIRED; no dispatch or implementation authorized. |
