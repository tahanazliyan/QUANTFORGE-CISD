# WB1-M04 Revision 8 review

**Session ID:** ses_d87add3d2ffeL0UQhFy9yyaCBU
**Created:** 12/15/2026, 9:39:41 AM
**Updated:** 12/15/2026, 9:46:40 AM

---

## User

QUANTFORGE — FRESH SESSION
TASK: INDEPENDENT WB1-M04 REVISION 8 REVIEW
AGENT: qf-reviewer

STRICT READ-ONLY.
This is a new independent review session.

CANONICAL REPOSITORY:
tahanazliyan/QUANTFORGE-CISD

BRANCH:
assistant/direct-development

PRIMARY REPORT:
docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-11/session-5442f41c-8ce6-4510-b636-76bae7bd6c0a.md

CANONICAL REVIEW INPUTS:
- docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md
- docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_OWNER_APPROVAL_FA.md
- docs/00_CONTROL_CENTER/QF-WB1-M04-EXECUTION-ADDENDUM-001.md
- src/quantforge_workbench/job_controller.py
- tests/workbench/test_job_controller.py

OBJECTIVE:
Perform an independent adversarial technical review of the completed Revision 8 plan.

MANDATORY REVIEW:

1. Verify all 22 ACs and Required Evidence against the canonical Mission.
2. Verify exact 26-path allowlist: 20 CREATE + 6 MODIFY.
3. Review B1, T10 and B3 lifecycle/mailbox semantics.
4. Review B2 custom _DiagnosticsThread.run() design.
5. Specifically inspect the proposed try/finally/return pattern.
   Determine whether it can suppress exceptions and define a safer
   explicit failure/outcome contract.
6. Verify QObject affinity, worker execution context, absence of an
   event loop, QThread.finished ordering and worker deleteLater cleanup.
7. Identify whether the R8 pinned source SHA is stale or unverified.
8. Separate verified facts, historical evidence, user-reported claims,
   assumptions and unexecuted tests.
9. Identify any conflict with M03 lifecycle behavior or Mission scope.
10. Produce a finding list with severity, evidence, and exact remediation.

STRICT PROHIBITIONS:
- No file modifications.
- No Shell or Git writes.
- No commits, pushes, PRs or merges.
- No tests/builds/migrations/GUI execution.
- No MCP, plugins, Skills or external integrations.
- Do not enable qf-implementer.
- Do not authorize implementation.
- Do not change Mission, ACs, paths, schema or dependencies.

The final output must state:
- Technical review verdict.
- All blockers and required corrections.
- Whether Alice's independent approval is still required.
- Implementation remains NOT STARTED and NOT APPROVED.
- qf-implementer remains NOT ENABLED.

This review supplements Alice's authority and does not replace it. 

---

## Assistant

I'll begin by reading the canonical review inputs, then trace the revision 8 plan against them.



**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER"
}
```

Read directory C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER, entries 1-37
SESSION_ARCHIVE\
AI_START_HERE_AND_OPERATING_PROTOCOL_FA.md
AI_TRADING_COMPANY_RESEARCH_AND_ARCHITECTURE.md
ARENA_MISSION_1_BRIEF.md
AUTHORITY_CALENDAR_WORK_PACKAGE_CHECKLIST_FA.md
DEVELOPMENT_AND_VALIDATION_GOVERNANCE.md
PROJECT_PROGRESS_MODEL.json
QF-OPENCODE-ENGINEERING-EFFICIENCY-BACKLOG.md
QF-WB1-M04-EXECUTION-ADDENDUM-001.md
QUANTFORGE_ARENA_OFFLINE_WORKSPACE_AND_ARTIFACT_EXCHANGE_PROTOCOL_FA.md
QUANTFORGE_ARENA_THREE_SESSION_BUILD_PROGRAM_FA.md
QUANTFORGE_CISD_CURRENT_SESSION_HANDOFF_FA.md
QUANTFORGE_CISD_ENGINEERING_ARCHITECTURE_AND_ROADMAP_FA.md
QUANTFORGE_CISD_HISTORICAL_CONVERSATION_RECOVERY_FA.md
QUANTFORGE_CISD_PROJECT_KNOWLEDGE_INDEX_FA.md
QUANTFORGE_CISD_SESSION_HANDOFF_LOG_FA.md
QUANTFORGE_COMPANY_OPERATING_MODEL_AND_LOCAL_EVIDENCE_PIPELINE_FA.md
QUANTFORGE_DECISION_REGISTER_FA.md
QUANTFORGE_FILE_CATALOG_AND_SYSTEM_MAP_FA.md
QUANTFORGE_LOCAL_AGENT_RUNTIME_AND_ZERO_COST_POLICY_FA.md
QUANTFORGE_MASTER_EXECUTION_ROADMAP_2026-12-15.md
QUANTFORGE_NEXT_EXECUTION_ROADMAP_FA.md
QUANTFORGE_OPENCODE_ENGINEERING_WORKFLOW_PILOT_FA.md
QUANTFORGE_OPENCODE_EXTERNAL_INTEGRATION_CHECKLIST_FA.md
QUANTFORGE_OPERATOR_EXECUTION_SAFETY_STANDARD_FA.md
QUANTFORGE_PRODUCT_MASTER_SPECIFICATION_FA.md
QUANTFORGE_REPOSITORY_HYGIENE_STANDARD_FA.md
QUANTFORGE_SYSTEM_ARCHITECTURE_FA.md
QUANTFORGE_WORKBENCH_PRODUCT_CHARTER_FA.md
QUANTFORGE_WORKBENCH_SIX_STAGE_BUILD_PLAN_FA.md
QUANTFORGE_WORKBENCH_STAGE_1_MISSION_01_FA.md
QUANTFORGE_WORKBENCH_STAGE_1_MISSION_02_FA.md
QUANTFORGE_WORKBENCH_STAGE_1_MISSION_03_FA.md
QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md
QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_OWNER_APPROVAL_FA.md
SOURCE_RECONCILIATION_REPORT.md
TECHNICAL_DECISION_AUTHORITY_AND_EVIDENCE_GOVERNANCE.md

**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER\\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md, lines 1-382
1: # QUANTFORGE Workbench — Stage 1 / Mission 04
2: 
3: - Document ID: QF-WB1-M04-001
4: - Version: 0.1.0
5: - Status: **DRAFT / OWNER REVIEW REQUIRED / NOT APPROVED / NOT DISPATCHED**
6: - Parent program: QF-WB-6-001 v1.0.7 — OWNER APPROVED / ACTIVE
7: - Previous Mission: WB1-M03 — OWNER ACCEPTED / MISSION CLOSED / PAYLOAD INTEGRATED
8: - Technical authority and Mission design: Alice, CTO / Chief Architect
9: - Product Owner and final authority: Taha
10: - Execution producer: Arena Workspace (only after explicit Owner approval; ZIP delivery only)
11: - Repository: `tahanazliyan/QUANTFORGE-CISD`
12: - Routine development branch: `assistant/direct-development`
13: - Draft source baseline reviewed: `5f89e836e881698945eae01a59b33fdc2d4933f8`
14: - Target platform: Windows 10 Pro 22H2 x64; Python `>=3.11,<3.15`; PySide6 `6.12.0` / Qt Widgets
15: - Canonical technical parent: System Architecture v0.4.0 / QF-ARCH-003
16: 
17: > **Approval gate:** This document is a technical proposal for Owner review. It does not authorize Arena dispatch, implementation, database migration, schema changes, local machine modification, release or any trading operation. Before dispatch, the exact current development HEAD must be re-read and pinned; the source baseline above is a draft-review snapshot only.
18: 
19: ---
20: 
21: ## 1. Mission objective
22: 
23: Extend the accepted Workbench Foundation Shell and Job Center with the minimum real local persistence foundation needed by Stage 1:
24: 
25: 1. SQLite-backed operational state and persisted Job history.
26: 2. A fixed, typed and non-sensitive Settings registry with a working Settings dialog.
27: 3. An operational append-only Event/Audit Log with a read-only viewer.
28: 4. Startup recovery for interrupted Job runs.
29: 5. Explicit storage-health and failure behavior that never silently falls back to memory-only operation.
30: 
31: This Mission completes the persistence slice that WB1-M03 deliberately excluded. It must preserve the approved Local-first Modular Monolith and keep SQLite behind Python Core/application interfaces. PySide6 remains presentation only.
32: 
33: ## 2. Evidence-backed starting point
34: 
35: The following facts were independently inspected at the draft source baseline:
36: 
37: - `src/quantforge_workbench/job_controller.py` owns Job lifecycle transitions and an in-memory history list capped at 50 records.
38: - `JobController` consumes worker signals on the GUI thread. The diagnostics worker executes the fixed M02 collector and receives no UI object.
39: - `src/quantforge_workbench/ui/pages/job_center_page.py` explicitly tells the operator that history is session-only and is not persisted.
40: - `src/quantforge_workbench/app.py` currently assembles the QApplication and main window but has no persistence service composition.
41: - `pyproject.toml` currently requires only `PySide6==6.12.0` as a runtime dependency. Python's standard-library `sqlite3` module is sufficient; this Mission proposes no new third-party dependency.
42: - No Workbench SQLite, Settings, operational Event/Audit or Migration implementation exists in the inspected Tree.
43: - System Architecture §8.5 and QF-ARCH-003 select SQLite for operational state, configuration metadata and Job history; versioned filesystem artifacts remain authoritative for large/immutable evidence.
44: 
45: M03's accepted in-memory lifecycle contract remains the behavioral baseline. M04 must not rewrite M03's terminal-state semantics, diagnostics collection or single-worker execution model.
46: 
47: ## 3. Proposed architecture
48: 
49: ### 3.1 Local database location and ownership
50: 
51: - Windows database path: `%LOCALAPPDATA%\QUANTFORGE\Workbench\workbench.sqlite3`.
52: - The database, WAL and SHM files must remain outside the Git working tree and outside Arena packages.
53: - The application composition layer creates one SQLite connection on the GUI/application thread. The default SQLite `check_same_thread=True` protection remains enabled.
54: - All database calls, repository operations, settings writes and audit writes execute on the GUI thread. The diagnostics worker must never receive the SQLite connection, a repository object or any UI/service object.
55: - Do not store large datasets, market-data files, reports, screenshots or immutable evidence bytes in SQLite. Store only operational relational records and references when a future approved contract requires them.
56: 
57: ### 3.2 SQLite connection and migration contract
58: 
59: Use the Python standard-library `sqlite3` module only.
60: 
61: Required connection settings:
62: 
63: - `PRAGMA foreign_keys=ON`.
64: - `PRAGMA journal_mode=WAL`.
65: - `PRAGMA synchronous=FULL`.
66: - A finite `busy_timeout` of 5000 ms.
67: - Parameterized SQL for all data values; never interpolate user-controlled values into SQL.
68: 
69: Use `PRAGMA user_version` as the canonical schema-version marker. Migrations must be ordered, explicit, versioned Python functions and transactional. A failed migration must roll back without leaving a partially-created schema. A database whose schema version is newer than the application supports must be rejected clearly; do not downgrade, overwrite or recreate it.
70: 
71: The initial schema is version 1 and contains only these operational tables:
72: 
73: | Table | Responsibility |
74: |---|---|
75: | `job_runs` | Latest valid state for each unique Job run, with typed timestamps and a strictly serialized safe result |
76: | `settings` | Versioned JSON values for a fixed allowlist of non-sensitive application preferences |
77: | `audit_events` | Append-only application operational events with stable IDs, UTC timestamps and constrained payloads |
78: 
79: Add the necessary indexes and integrity constraints. Database state changes and their corresponding audit events must be committed in the same transaction.
80: 
81: ### 3.3 Job history persistence
82: 
83: - Persist every real Job record, including PREPARED, RUNNING, PASSED, FAILED, BLOCKED and INDETERMINATE; do not persist fabricated or fixture rows.
84: - The initial PREPARED record plus its audit event must commit successfully before the worker is launched. If that initial write fails, do not start the task.
85: - Subsequent state changes are persisted by the GUI-thread controller after it consumes the actual worker signal. The state row and matching audit event are one atomic transaction.
86: - Preserve the M03 transition matrix, one-active-worker guard, real timestamps, monotonic duration, safe error class only and the distinction between Job execution state and Runtime Health.
87: - Persist the typed `DiagnosticsSnapshot` using an explicit, versioned JSON serializer/deserializer. Do not use `pickle`, dynamic imports, arbitrary object serialization or raw exception messages.
88: - The database retains all Job runs; there is no automatic pruning or deletion in this Mission. For the current Job Center presentation and in-memory controller, load/display the newest 50 records to preserve the M03 UI/memory bound. Older records remain stored and queryable by the repository layer.
89: - Terminal Job states are final. Enforce legal transitions in application logic and add database-level guards against terminal-state rewrites and illegal state edges.
90: 
91: ### 3.4 Interrupted-run recovery
92: 
93: At successful application startup, inspect persisted PREPARED/RUNNING records left by a prior process. In one transaction:
94: 
95: 1. Convert each such record to INDETERMINATE.
96: 2. Set a truthful finish timestamp.
97: 3. Do not invent a duration or a result when the evidence is incomplete.
98: 4. Append a corresponding recovery audit event.
99: 5. Never auto-run, resume or retry an interrupted task.
100: 
101: This prevents a stale RUNNING row from being presented as an active or successful job after restart.
102: 
103: ### 3.5 Settings registry and user interface
104: 
105: Settings are a fixed allowlist, not arbitrary key/value storage. Use explicit type/range validation and code-defined defaults.
106: 
107: Initial proposed settings:
108: 
109: | Key | Type / allowed values | Default | Use |
110: |---|---|---|---|
111: | `ui.remember_last_page` | Boolean | `false` | Restore the last selected existing navigation page on startup |
112: | `ui.last_selected_nav_id` | Enum from current `NAV_ITEMS` IDs | `dashboard` | Internal value used only when the prior option is enabled |
113: | `ui.restore_window_size` | Boolean | `false` | Restore the last valid window size |
114: | `ui.window_width` | Integer 1024–3840 | 1280 | Internal saved width |
115: | `ui.window_height` | Integer 640–2160 | 800 | Internal saved height |
116: 
117: The Settings dialog exposes only the two operator preferences (`remember_last_page`, `restore_window_size`). Internal navigation/size values are updated only by application code and are validated against the existing navigation IDs and window bounds.
118: 
119: - Settings changes must persist and append `settings.changed` in one transaction.
120: - Failed writes must leave the previous persisted setting active and display a clear error.
121: - No theme, language, custom path, arbitrary command, credential, token, broker/account or secret setting is introduced.
122: - Provide a `Workbench → Settings` menu action. Do not add a new sidebar navigation item or alter the ten-entry navigation order.
123: 
124: ### 3.6 Operational Event/Audit Log
125: 
126: The Event/Audit Log is a cross-cutting Workbench operational facility, not the full Evidence, Audit & Journal capability domain and not the CISD market-structure event system.
127: 
128: The initial fixed event types are:
129: 
130: - `application.started`
131: - `application.closed`
132: - `settings.changed`
133: - `job.prepared`
134: - `job.started`
135: - `job.blocked`
136: - `job.finished`
137: - `job.recovered_indeterminate`
138: 
139: Requirements:
140: 
141: - Each event has a unique event ID, UTC timestamp, fixed event type, entity type/ID, payload schema version and explicitly allowlisted JSON payload.
142: - No arbitrary free-form user text, raw exception message, traceback, local username, hostname, environment dump, personal path, credential or account identifier may be included.
143: - Database triggers must reject application-level UPDATE and DELETE against `audit_events`. This is an application-level append-only control, not a claim of cryptographic tamper-proof storage against a local OS administrator.
144: - The viewer is read-only, reachable from a `Tools → Event/Audit Log` menu action and displays the newest 200 events. All events remain stored; no purge, edit or export control is included.
145: - A job state transition and its event record must be atomic. A settings change and its event record must be atomic.
146: 
147: ### 3.7 Service and presentation boundaries
148: 
149: Proposed dependency direction:
150: 
151: ```text
152: PySide6 UI
153:   -> Application Services / Ports
154:       -> Domain models and fixed Settings/Event contracts
155:       -> SQLite Infrastructure Adapters
156:           -> Python sqlite3
157: ```
158: 
159: - Add typed application ports for JobRun persistence, Settings and AuditEvent access.
160: - Construct and inject the services at application startup; importing modules must not open a database or create files.
161: - Keep SQLite implementation details out of widgets and domain models.
162: - Add Settings and Event/Audit dialogs to existing menus; do not replace the seven capability pages or mark a full capability domain implemented.
163: - Expose storage status separately from M02 Runtime Health. Do not change the five M02 diagnostics checks or redefine HEALTHY/DEGRADED/NOT_READY.
164: 
165: ### 3.8 Failure and degraded-storage behavior
166: 
167: Fail closed; do not silently revert to in-memory-only mode.
168: 
169: - Database open or migration failure: show a safe startup error and stop application startup with a non-zero exit code. Do not recreate, truncate or downgrade the database.
170: - Initial PREPARED persistence failure: do not launch the Job worker.
171: - A later transition/audit transaction failure: preserve the actual in-memory task outcome, mark its persistence state as NOT SAVED, set storage health to DEGRADED, disable subsequent state-changing operations and display a clear warning. Never label an unsaved record as persisted.
172: - On the next successful startup, any last committed PREPARED/RUNNING row is recovered to INDETERMINATE.
173: - A settings transaction failure must not report success and must not leave the UI showing an unapplied value as saved.
174: - No automatic retry, silent repair, memory-only fallback or destructive database reset is allowed.
175: 
176: ---
177: 
178: ## 4. Exact mission boundary
179: 
180: ### 4.1 Included
181: 
182: - One local SQLite operational database and schema version 1.
183: - Transactional migration bootstrap and explicit storage-health handling.
184: - Persistence for the existing fixed M03 Job lifecycle and latest-50 UI hydration.
185: - Startup recovery for interrupted runs.
186: - Fixed, typed, non-sensitive UI Settings.
187: - Settings dialog and read-only operational Event/Audit Log dialog.
188: - Atomic audit writes for application lifecycle, settings changes and Job transitions.
189: - Automated tests plus real Windows GUI evidence for persistence across restart.
190: 
191: ### 4.2 Explicit non-goals
192: 
193: - No CISD market-structure event schema, strategy event, canonical candle, source-admission, Calendar, timezone, provenance or backtest schema changes.
194: - No market data, dataset warehouse, large artifact bytes, report/screenshot storage or artifact hash service.
195: - No MT5 terminal, broker/account access, orders, signals, Demo or LIVE behavior.
196: - No generic Job scheduler, queue, parallel worker, subprocess, shell, PowerShell runner, retry engine, cancellation or timeout feature.
197: - No arbitrary Settings key, secret manager, credential storage or custom filesystem path setting.
198: - No audit log edit/delete/export, purge UI, retention job, backup/restore utility, cloud sync, telemetry or network service.
199: - No multi-user authentication, remote database, database server, microservice or new third-party dependency.
200: - No Arena ZIP importer or automatic package execution.
201: - No PySide6 packaging/license closure, installer or Stage 1 exit claim.
202: - No change to the seven Capability Domain registry definitions/statuses. The Settings and operational Audit dialogs remain cross-cutting application tools; the full Evidence, Audit & Journal domain remains NOT IMPLEMENTED.
203: 
204: ---
205: 
206: ## 5. Acceptance criteria
207: 
208: Each criterion must be reported as PASS, FAIL or NOT EXECUTED with direct evidence.
209: 
210: | ID | Acceptance criterion | Required evidence |
211: |---|---|---|
212: | WB1-M04-AC-001 | The production database is created only at the approved local application-data path, outside the repository. | Runtime path report and negative check proving the DB/WAL/SHM files are not under the Git worktree. |
213: | WB1-M04-AC-002 | SQLite uses the pinned stdlib implementation and required connection pragmas; all DB calls remain on the GUI/application thread. | Runtime probe, thread-identity tests and source/dependency inventory. |
214: | WB1-M04-AC-003 | Schema version 1 is applied transactionally and future/unknown schema versions fail closed. | Fresh-database, repeated-start, injected migration-failure and newer-user_version tests. |
215: | WB1-M04-AC-004 | The three tables, indexes, constraints and migration marker match the approved schema contract. | Schema introspection report and negative constraint tests. |
216: | WB1-M04-AC-005 | Settings accept only the fixed keys and typed/ranged values; invalid keys, types and values are rejected. | Positive, negative and boundary tests for every setting. |
217: | WB1-M04-AC-006 | Settings changes and corresponding audit events commit atomically and survive restart. | Save/reload GUI flow, event query and injected rollback test. |
218: | WB1-M04-AC-007 | The Settings dialog provides working last-page and window-size preferences without expanding navigation. | Windows GUI evidence and exact ten-entry navigation regression. |
219: | WB1-M04-AC-008 | Every actual Job run is persisted with a unique ID, fixed job/version identity, state, aware timestamps, duration where valid and safe result/error data. | Repository tests for all six Job states and typed DiagnosticsSnapshot round-trip. |
220: | WB1-M04-AC-009 | Job state changes preserve the exact M03 transition matrix and terminal-state finality. | Transition matrix tests plus database-trigger negative tests. |
221: | WB1-M04-AC-010 | The PREPARED record is committed before a worker starts; an initial persistence failure prevents execution. | Fault-injection test proving the collector call count remains zero when the insert fails. |
222: | WB1-M04-AC-011 | A Job state transition and its audit event are one atomic transaction. | Injected audit-write failure proves the transaction rolls back and no false persisted terminal state is reported. |
223: | WB1-M04-AC-012 | All Job rows remain stored while the UI/controller displays no more than the latest 50 rows. | More-than-50-run test; verify older DB rows remain present and no automatic deletion occurs. |
224: | WB1-M04-AC-013 | On startup, stale PREPARED/RUNNING rows become INDETERMINATE with no fabricated result/duration and a recovery event. | Simulated interrupted-process fixture and restart recovery tests. |
225: | WB1-M04-AC-014 | The Event/Audit Log records only fixed, allowlisted event types/payloads and uses UTC-aware timestamps. | Positive/negative payload validation and timestamp round-trip tests. |
226: | WB1-M04-AC-015 | Audit rows reject UPDATE/DELETE through the application database contract. | Trigger tests; documentation explicitly avoids claiming protection from a local administrator. |
227: | WB1-M04-AC-016 | The read-only Event/Audit viewer shows the newest 200 events and cannot edit, delete or export them. | UI test and genuine Windows screenshot/manual inspection. |
228: | WB1-M04-AC-017 | Database operations never run in the Qt worker thread; workers receive no database/service/UI references. | Thread-identity and worker-isolation tests; source review. |
229: | WB1-M04-AC-018 | Startup, Job persistence and settings-write failures are visible and fail closed; there is no silent memory-only fallback. | Fault-injection tests and manual failure-state observation. |
230: | WB1-M04-AC-019 | M01/M02/M03 behavior and the existing 205-test suite remain regression-clean; no diagnostic semantics or capability status is silently changed. | Full unittest report with exact count/exit code, baseline comparison and capability/navigation assertions. |
231: | WB1-M04-AC-020 | The application remains runnable on the declared Windows/Python/PySide6 baseline and persists a Job across application restart. | Genuine Windows 10 x64 report, Python/PySide6/Qt versions, `pip check`, test output, GUI launch, explicit Run diagnostics, normal close/restart and observed restored record. |
232: | WB1-M04-AC-021 | No new runtime dependency, network/process execution, secret collection, repository write or trading capability is introduced. | Dependency diff, secret scan, negative source scan and complete changed-path inventory. |
233: | WB1-M04-AC-022 | Storage status remains separate from M02 Runtime Health and no full Capability Domain is marked implemented. | UI assertions and capability-registry diff review. |
234: 
235: All criteria applicable to a source package must pass before technical acceptance. AC-020 requires actual Windows GUI execution; CI or source inspection alone cannot satisfy it.
236: 
237: ---
238: 
239: ## 6. Validation and Windows demonstration
240: 
241: Required baseline:
242: 
243: - Windows 10 Pro 22H2 x64, build 19045 (Owner environment; re-confirm at execution).
244: - Python `>=3.11,<3.15`; previously evidenced Owner environment: Python 3.14.7 x64.
245: - PySide6/Qt `6.12.0`.
246: - Existing isolated Workbench Python environment; do not alter or overwrite the recovered environment.
247: - `python -m pip check` must exit 0.
248: - `python -m unittest discover -s tests -p "test_*.py" -v` must exit 0; report the actual count.
249: 
250: Manual GUI scenario:
251: 
252: 1. Launch Workbench with a fresh temporary test database; verify startup migration reaches schema version 1.
253: 2. Open Settings, enable last-page and window-size preferences, save and close normally.
254: 3. Relaunch and verify the saved page/size behavior.
255: 4. Open Job Center; explicitly click Run diagnostics once and observe the real state transitions.
256: 5. Close normally and relaunch. Verify that the real Job record and typed result are restored; no task auto-runs.
257: 6. Open Event/Audit Log and inspect application, settings and Job events.
258: 7. Verify the actual production DB path is under `%LOCALAPPDATA%\QUANTFORGE\Workbench\`, not under the repository.
259: 8. Verify ten navigation entries, seven capability statuses and M02 Runtime Health semantics remain unchanged.
260: 
261: Use isolated temporary directories for tests and failure injection. Do not delete, replace or corrupt the Owner's existing local database during testing.
262: 
263: ---
264: 
265: ## 7. Exact file allowlist
266: 
267: Only the paths below may be changed by the eventual approved Mission package. Verify every CREATE path is absent immediately before implementation. Any additional required path, dependency or schema change is a stop condition and requires revised review.
268: 
269: ### CREATE — 20 paths
270: 
271: | Operation | Exact path |
272: |---|---|
273: | CREATE | `src/quantforge_workbench/application/__init__.py` |
274: | CREATE | `src/quantforge_workbench/application/ports.py` |
275: | CREATE | `src/quantforge_workbench/application/settings_service.py` |
276: | CREATE | `src/quantforge_workbench/application/workbench_services.py` |
277: | CREATE | `src/quantforge_workbench/domain/audit_events.py` |
278: | CREATE | `src/quantforge_workbench/domain/settings.py` |
279: | CREATE | `src/quantforge_workbench/infrastructure/__init__.py` |
280: | CREATE | `src/quantforge_workbench/infrastructure/sqlite_database.py` |
281: | CREATE | `src/quantforge_workbench/infrastructure/sqlite_migrations.py` |
282: | CREATE | `src/quantforge_workbench/infrastructure/sqlite_job_run_repository.py` |
283: | CREATE | `src/quantforge_workbench/infrastructure/sqlite_settings_repository.py` |
284: | CREATE | `src/quantforge_workbench/infrastructure/sqlite_audit_repository.py` |
285: | CREATE | `src/quantforge_workbench/ui/dialogs/__init__.py` |
286: | CREATE | `src/quantforge_workbench/ui/dialogs/settings_dialog.py` |
287: | CREATE | `src/quantforge_workbench/ui/dialogs/audit_log_dialog.py` |
288: | CREATE | `tests/workbench/test_sqlite_database.py` |
289: | CREATE | `tests/workbench/test_settings_service.py` |
290: | CREATE | `tests/workbench/test_job_run_persistence.py` |
291: | CREATE | `tests/workbench/test_audit_log.py` |
292: | CREATE | `tests/workbench/test_workbench_services.py` |
293: 
294: ### MODIFY — 6 paths
295: 
296: | Operation | Exact path |
297: |---|---|
298: | MODIFY | `src/quantforge_workbench/app.py` |
299: | MODIFY | `src/quantforge_workbench/job_controller.py` |
300: | MODIFY | `src/quantforge_workbench/ui/main_window.py` |
301: | MODIFY | `src/quantforge_workbench/ui/pages/job_center_page.py` |
302: | MODIFY | `tests/workbench/test_job_controller.py` |
303: | MODIFY | `tests/workbench/test_ui_smoke.py` |
304: 
305: No other file may be changed. In particular: no `pyproject.toml`, `diagnostics.py`, `domain/job_models.py`, capability registry, navigation model, Dashboard/System Status source, CISD schema, validator, CI workflow, GitHub setting, `main` or unrelated documentation changes.
306: 
307: ---
308: 
309: ## 8. Arena package, quarantine and review contract
310: 
311: This Mission is NOT dispatched. After separate explicit Owner approval:
312: 
313: - Alice must re-read and pin the exact live `assistant/direct-development` HEAD as both source and target-base SHA.
314: - Arena receives only this approved Mission Brief and the minimum sanitized files required to implement the exact allowlist.
315: - Arena returns one immutable ZIP under the current Arena Offline Workspace & Artifact Exchange Protocol.
316: - The package must include a manifest, report, patch, exact payload, test/runtime evidence and SHA-256 sidecar.
317: - Until Workbench's ZIP importer exists, receive the package outside the tracked repository in a fresh quarantine directory. Inspect archive structure and validate entry counts, paths, operations, sizes, hashes and source-base identity before extraction.
318: - Never execute Arena scripts or binaries. Re-run tests in the trusted environment.
319: - Alice reviews the complete diff, tests, SQLite schema/migrations, thread ownership, data minimization, failure handling, dependency/security scans and Windows evidence.
320: - Accepted allowlisted files are integrated directly on `assistant/direct-development` under QF-GOV-002. No routine task branch or PR is created. `main` is not a target.
321: 
322: Arena has no Canonical write, approval, merge or release authority.
323: 
324: ## 9. Stop conditions
325: 
326: Stop and report BLOCKED if:
327: 
328: - the live Source SHA differs from the dispatch pin;
329: - any CREATE path already exists or any path outside the allowlist is required;
330: - an external dependency, separate database server, network access or process execution is proposed;
331: - a worker thread receives a database connection or writes persistence directly;
332: - terminal Job states can be rewritten, a stale task can be auto-resumed, or a task can auto-run at startup;
333: - arbitrary setting keys, secret values, credentials, custom paths or free-form executable controls are introduced;
334: - job persistence and audit writes are not atomic;
335: - a migration can partially apply, downgrade a newer database or silently recreate a corrupt database;
336: - audit data can be edited/deleted through the application contract;
337: - a persistence failure silently falls back to memory-only mode or reports data as saved;
338: - a result serializer uses pickle/dynamic loading or stores unsafe diagnostics content;
339: - Windows execution evidence is unavailable;
340: - any payload includes secret, personal/account data, unsafe archive entry or unapproved file.
341: 
342: ---
343: 
344: ## 10. Definition of technical completion
345: 
346: The Mission may be recommended for Alice technical acceptance only after:
347: 
348: - all applicable ACs have direct evidence;
349: - the exact allowlist and complete diff pass independent review;
350: - the full existing and new test suite passes;
351: - Windows manual persistence/restart evidence is inspected;
352: - the package hash/manifest/path checks pass;
353: - exact-SHA repository-quality CI passes after integration.
354: 
355: Mission closure still requires Taha's explicit acceptance. Successful M04 does not close Stage 1; WB1-M05 and the Stage-1 exit gate remain separate.
356: 
357: ## 11. Owner review and authorization
358: 
359: **Current disposition: NOT APPROVED / NOT DISPATCHED.**
360: 
361: The Owner is asked to review and explicitly accept or reject:
362: 
363: 1. Mission objective and scope in §§1–4.
364: 2. Proposed database path and schema-v1/migration contract in §3.
365: 3. Fixed Settings registry and operational Event/Audit event set in §§3.5–3.6.
366: 4. Failure/recovery policy and append-only limitations in §3.8.
367: 5. The exact 26-path allowlist in §7.
368: 6. Acceptance criteria WB1-M04-AC-001 through AC-022.
369: 
370: Only after explicit acceptance of this exact version may Alice pin a fresh source SHA and authorize Arena ZIP-only dispatch. Owner approval does not waive Alice's independent technical/package review or any later integration evidence.
371: 
372: Suggested approval record:
373: 
374: `APPROVED — ACCEPT WB1-M04 MISSION v0.1.0`
375: 
376: A scope change requires a new Mission Brief version and renewed review.
377: 
378: ## 12. Version history
379: 
380: | Version | Date | Change |
381: |---|---|---|
382: | 0.1.0 | 2026-12-08 | Initial technical Mission proposal: SQLite schema/migrations, persisted Job history, typed Settings, operational append-only Event/Audit Log, recovery, failure policy, 22 ACs and an exact 26-path allowlist. DRAFT / OWNER REVIEW REQUIRED; no dispatch or implementation authorized. |

---

## Assistant

_Thinking:_

Now let me read the other canonical inputs: the Owner Approval record, the execution addendum, and the primary report (which contains the Revision 8 plan).

Now the Owner Approval record and the execution addendum.



**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER\\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_OWNER_APPROVAL_FA.md"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_OWNER_APPROVAL_FA.md, lines 1-117
1: # QUANTFORGE Workbench — WB1-M04 Owner Approval Record
2: 
3: - Document ID: QF-WB1-M04-AUTH-001
4: - Version: 1.2.0
5: - Status: **OWNER APPROVED / OPENCODE M04 EXECUTION AUTHORIZED / INTEGRATION AFTER ALICE REVIEW UNDER QF-GOV-002**
6: - Original Mission approval date: 2026-12-08
7: - Execution-method approval date: 2026-12-10
8: - Project Owner: Taha
9: - Technical authority: Alice, CTO / Chief Architect
10: - Canonical repository: `tahanazliyan/QUANTFORGE-CISD`
11: - Routine development branch: `assistant/direct-development`
12: 
13: ## 1. Exact Owner acceptance
14: 
15: The Project Owner explicitly submitted the following approval statement in this conversation:
16: 
17: ```text
18: APPROVED — ACCEPT WB1-M04 MISSION v0.1.0
19: ```
20: 
21: This record accepts the exact technical Mission Brief below, without changing its technical scope:
22: 
23: - Document: `docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md`
24: - Document ID: `QF-WB1-M04-001`
25: - Version: `0.1.0`
26: - Approved Git blob SHA at the time of acceptance: `3a8445a6fde958d41a9ad2906f8b550b69392edb`
27: - Acceptance scope: Sections 1–10, 22 acceptance criteria (AC-001–AC-022), and exact 26-path allowlist (20 CREATE + 6 MODIFY).
28: 
29: The approved Mission Brief is retained as the immutable technical proposal. This record captures the later Owner disposition; the Mission Brief itself is not edited to rewrite its original review history.
30: 
31: ## 2. Authorization granted
32: 
33: ### 2.1 Historical v1.0.0 Arena authorization — superseded for active M04 execution
34: 
35: The 2026-12-08 authorization for sanitized Arena input preparation and ZIP-only production is retained as historical provenance. It is superseded for WB1-M04 by the Owner's 2026-12-10 execution-method decision recorded in QF-WB1-M04-EXEC-ADD-001 v1.0.0. No Arena ZIP was accepted or integrated under the former authorization.
36: 
37: ### 2.2 Current v1.1.0 OpenCode authorization
38: 
39: Alice is authorized to:
40: 
41: 1. Use the local OpenCode v2.5.1 project session and the three QF agents for WB1-M04 only.
42: 2. Permit qf-implementer edits only to the exact 26 paths in Mission v0.1.0; qf-planner and qf-reviewer remain read-only.
43: 3. Complete the fresh repository preflight and Python/PySide6 test baseline before the first M04 source edit.
44: 4. Independently review and validate the complete implementation diff and evidence.
45: 5. Integrate a fully reviewed and validated bounded result directly on assistant/direct-development under QF-GOV-002, with one coherent commit and exact-SHA CI verification.
46: 
47: OpenCode is not authorized to run shell commands, perform Git writes, access GitHub write credentials, activate MCP/plugins, alter the Mission, extend the allowlist, write to main, merge PRs, or change repository security settings. Any change outside the approved 26 paths is a STOP condition requiring a newly versioned Mission and renewed Owner approval.
48: 
49: Arena package revisions 005 and 006 remain untrusted historical artifacts and Revision 007 is no longer a prerequisite for this M04 execution route. See QF-WB1-M04-EXEC-ADD-001 v1.0.0 for the complete method boundary.
50: 
51: ## 3. Approved scope invariants
52: 
53: The Mission remains limited to the exact v0.1.0 specification:
54: 
55: - Local SQLite operational state; fixed typed/non-sensitive Settings; operational append-only Event/Audit Log.
56: - Existing M03 Job lifecycle persistence and interrupted-run recovery.
57: - Python standard-library `sqlite3`; no new runtime dependency.
58: - GUI/application-thread-owned database access; workers receive no database or service objects.
59: - The exact 26-path allowlist and AC-001 through AC-022.
60: - No market-data/CISD event schema, strategy, MT5, broker/account, order, signal, Demo or LIVE behavior.
61: - No generic scheduler, subprocess, shell, PowerShell execution, network service, arbitrary settings, secret storage, audit export/purge, installer or Stage-1 closure.
62: 
63: Any scope, dependency, schema or allowlist change is a STOP condition and requires a newly versioned Mission Brief and renewed Owner approval.
64: 
65: ## 4. Pre-authorization repository check
66: 
67: The live pre-authorization check returned:
68: 
69: | Item | Verified result |
70: |---|---|
71: | Repository visibility | PUBLIC |
72: | Default branch | `main` |
73: | Development HEAD before approval-record sync | `0961a02fced20dc37ec8d5a8e34f2beace72db90` |
74: | Commit tree | `217826949f3bfdd9c52e52a9b8bf98675c9743e0` |
75: | Recursive tree | 242 entries; 204 blobs; 38 trees; `truncated=false` |
76: | CREATE path check | 20/20 absent |
77: | MODIFY path check | 6/6 present |
78: | Code diff since design-review baseline | No Workbench source/test paths changed |
79: | `main` HEAD | `2cfe5ce1151132b0f4874fb70b87c3206d8543ca` |
80: | PR #1 / #2 | OPEN / UNMERGED; both target `main` |
81: 
82: The final Arena pin must be obtained again after the approval-record/documentation commit. The pre-authorization HEAD above is an audit checkpoint, not the final dispatch pin.
83: 
84: ## 5. Reserved authority and prohibitions
85: 
86: This approval does not authorize:
87: 
88: - Any commit, push, merge, PR retargeting/closure or release to `main`.
89: - Changes to repository visibility, permissions, branch protection, Rulesets, secrets or security settings.
90: - Execution of Arena scripts/binaries or direct use of untrusted ZIP contents.
91: - Creation/modification of a production SQLite database on the Owner's machine.
92: - Source integration before independent Alice review, trusted testing, exact-SHA CI and the required evidence.
93: - Any MT5 write, broker/account access, order placement, Demo or LIVE operation.
94: - Any claim that an AC, Mission, Capability Domain or Stage Gate has passed without direct evidence.
95: 
96: ## 6. Current execution status
97: 
98: - Owner acceptance of Mission v0.1.0: **VERIFIED**.
99: - Owner approval of OpenCode execution-method change: **VERIFIED**; Addendum QF-WB1-M04-EXEC-ADD-001 v1.0.0.
100: - Mission scope: **APPROVED / UNCHANGED**; 22 ACs and exact 26-path allowlist.
101: - Historical live remote baseline at method-change review: `3a15e132ef005598df8cf1ed3fa16308dd2e6a48`. Subsequent Owner-run Safe Fast-forward: **PASS**; local and remote development HEAD both `751da2128562deb71ef1aab3e3cb66a9d0dc896b` at baseline execution.
102: - Exact M04 structural preflight at that HEAD: **PASS** — 20/20 CREATE paths absent and 6/6 MODIFY paths present.
103: - OpenCode local policy: **PARTIALLY VERIFIED** from Owner-run reports; one read-only Agent write probe remains INCONCLUSIVE.
104: - Dedicated Python 3.14.7 x64 / PySide6 6.12.0 / Qt 6.12.0 environment: **VERIFIED / PASS**; SQLite runtime 3.50.4; `pip check` clean.
105: - Fresh pre-implementation Workbench regression baseline: **PASS** — 205/205 Workbench tests and 19/19 Repository Quality unit tests; aggregate 224/224, all exits 0. Baseline v2 SHA-256 `0AF7CD5594F80A1E4B845A3B4A7669F439D06455BA2F8AE4E1F95D03B2B224A3`; complete report/log details are recorded in Addendum v1.0.1 and Current Session Handoff §95.
106: - M04 source implementation / SQLite migration: **NOT STARTED**. No M04 AC has been accepted.
107: - Arena R005/R006: **UNTRUSTED / NOT ACCEPTED / NOT INTEGRATED**; R007 is not a prerequisite and remains NOT REQUESTED under this route.
108: - Integration: authorized only after Alice review and validation under QF-GOV-002; no main release authorization.
109: - Stage 1: **IN PROGRESS**.
110: 
111: ## 7. Version history
112: 
113: | Version | Date | Change |
114: |---|---|---|
115: | 1.0.0 | 2026-12-08 | Record the Project Owner's exact acceptance of WB1-M04 Mission Brief v0.1.0 and the then-authorized Arena ZIP-only dispatch route; this execution method was superseded on 2026-12-10 without changing the technical Mission. |
116: | 1.1.0 | 2026-12-10 | Record the Owner-approved OpenCode execution-method change for WB1-M04 only; preserve all 22 ACs, exact 26-path allowlist, Alice review, QF-GOV-002 integration and owner-controlled main release. |
117: | 1.2.0 | 2026-12-10 | Update technical execution status with the Owner-run exact-HEAD pre-implementation baseline PASS; no change to the original Owner-approved Mission scope or reserved authority. |

**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER\\QF-WB1-M04-EXECUTION-ADDENDUM-001.md"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QF-WB1-M04-EXECUTION-ADDENDUM-001.md, lines 1-140
1: # WB1-M04 — OpenCode Execution Method Addendum
2: 
3: - Document ID: QF-WB1-M04-EXEC-ADD-001
4: - Version: 1.0.2
5: - Status: OWNER APPROVED / EXECUTION-METHOD CHANGE ONLY / PLANNER REVIEW CONDITIONAL / IMPLEMENTATION GATE CLOSED
6: - Effective date: 2026-12-10
7: - Parent Mission: QF-WB1-M04-001 v0.1.0
8: - Owner: Taha
9: - Technical authority and independent reviewer: Alice
10: - Execution interface: OpenCode v2.5.1 with project-scoped QF agents
11: - Canonical branch: assistant/direct-development
12: 
13: > This Addendum changes only the authorized engineering delivery mechanism for WB1-M04. It does not revise the approved technical Mission, increase its scope, accept any Arena package, or authorize release to main.
14: 
15: ## 1. Owner direction and authority
16: 
17: On 2026-12-10, Taha accepted Alice's immediately preceding recommendation to replace Arena ZIP-only production with the constrained local OpenCode engineering workflow for the active WB1-M04 implementation, and instructed Alice to complete and update the project records. This is a bounded method decision, not an unrestricted grant of tool, repository, host, account or release authority.
18: 
19: The original Owner acceptance remains unchanged:
20: 
21: - Mission: QF-WB1-M04-001 v0.1.0.
22: - Approved Mission Brief blob SHA: 3a8445a6fde958d41a9ad2906f8b550b69392edb.
23: - Owner Approval Record v1.0.0, dated 2026-12-08.
24: - Scope: 22 acceptance criteria (AC-001 through AC-022).
25: - Allowlist: exactly 26 paths (20 CREATE + 6 MODIFY).
26: 
27: ## 2. Execution method decision
28: 
29: OpenCode running in the Owner's local Windows checkout is the authorized implementation interface for WB1-M04. Its agents are constrained tools, not independent project authorities.
30: 
31: | Agent | Mode | Authorized function | Boundary |
32: |---|---|---|---|
33: | qf-planner | primary / default | Read source, Mission, tests and prepare a bounded implementation plan | Read-only; no file edits, shell or Git writes |
34: | qf-implementer | primary | Implement the approved WB1-M04 Mission | Edit permission only for the exact 26 Mission paths; shell, Git writes, MCP, plugins, Skills and external paths denied |
35: | qf-reviewer | primary / invoked for review | Read-only adversarial review of the proposed diff and Mission compliance | No edits, shell or Git writes |
36: 
37: OpenCode may edit only the exact 26 paths listed in the original Mission Brief. No new path, dependency, schema, acceptance criterion, interface contract or product capability may be added under this Addendum.
38: 
39: ## 3. Immutable technical scope
40: 
41: The original Mission Brief v0.1.0 remains the sole technical specification. The following remain unchanged:
42: 
43: - SQLite operational database at the specified LOCALAPPDATA path; standard-library sqlite3 only.
44: - GUI/application-thread ownership of the database connection; workers receive no repository, service or connection object.
45: - Transactional migrations and fail-closed handling of unknown future schema versions.
46: - Existing M03 Job lifecycle and terminal-state semantics.
47: - Typed/versioned JSON persistence; no pickle or dynamic import.
48: - Fixed, typed and non-sensitive Settings allowlist.
49: - Append-only operational Audit Log with constrained event types and payloads.
50: - Interrupted PREPARED/RUNNING recovery to INDETERMINATE without auto-retry.
51: - All 22 original acceptance criteria and all original stop conditions.
52: 
53: Any proposed deviation, including a required file outside the 26-path allowlist, is a STOP condition. Alice must prepare a newly versioned Mission proposal and obtain renewed Owner approval before implementation.
54: 
55: ## 4. Arena package disposition
56: 
57: Arena package revisions 005 and 006 remain UNTRUSTED / NOT ACCEPTED / NOT INTEGRATED. They are retained as historical artifacts and must not be executed, imported, applied or used as a source of code for this implementation.
58: 
59: Revision 007 is no longer a prerequisite for WB1-M04 execution and is not requested for this delivery route. This does not retroactively accept or validate revisions 005/006, and it does not delete their records. Any future Arena-originated artifact remains untrusted and must be quarantined and independently reviewed under the applicable artifact-intake protocol.
60: 
61: ## 5. Mandatory pre-implementation gates
62: 
63: Implementation must not begin until the following are directly evidenced:
64: 
65: 1. Local checkout identity is correct, branch is assistant/direct-development, and local HEAD equals the freshly pinned remote HEAD.
66: 2. Tracked worktree and index are clean. Known local OpenCode configuration files remain untracked and must be preserved; unknown changes stop the run.
67: 3. The 20 CREATE paths are absent and the 6 MODIFY paths exist at the pinned baseline.
68: 4. A dedicated Workbench environment uses Python 3.14.7 x64, PySide6 6.12.0 and Qt 6.12.0, with pip check successful.
69: 5. The current complete Workbench unit-test baseline is executed from the exact pinned source and its test count, exit code and log are recorded. The historical M03 result of 205/205 is reference evidence only, not a substitute for this fresh baseline.
70: 6. The OpenCode project configuration is loaded from the repository root and its effective permissions are checked again after any configuration change.
71: 
72: At Addendum creation, items 1–3 were verified against remote SHA 3a15e132ef005598df8cf1ed3fa16308dd2e6a48; local re-sync to the new documentation commit is still required. Items 4–5 are BLOCKED / NOT EXECUTED because the four Python interpreters inspected by the Owner did not contain PySide6. A separate PowerShell baseline script has been prepared; it has not yet been executed.
73: 
74: ### 5.1 Subsequent Owner-run pre-implementation verification — 2026-12-10
75: 
76: The later Safe Fast-forward and Baseline v2 reports supersede the open status above for gates 1–5:
77: 
78: - Gate 1: PASS — local repository identity and branch verified; local HEAD and live `origin/assistant/direct-development` both equaled `751da2128562deb71ef1aab3e3cb66a9d0dc896b`.
79: - Gate 2: PASS — tracked worktree and index clean; only the four known local OpenCode project-policy files were untracked and preserved; the baseline script confirmed Git status unchanged.
80: - Gate 3: PASS — 20/20 CREATE paths absent and 6/6 MODIFY paths present.
81: - Gate 4: PASS — dedicated Python 3.14.7 x64 virtual environment; PySide6 6.12.0; Qt 6.12.0; `pip check` clean.
82: - Gate 5: PASS — Workbench suite 205/205 and Repository Quality unit suite 19/19; aggregate 224/224; all test and final script exit codes 0.
83: - Evidence: `QF-M04-WORKBENCH-BASELINE-v2.ps1`, SHA-256 `0AF7CD5594F80A1E4B845A3B4A7669F439D06455BA2F8AE4E1F95D03B2B224A3`; report timestamp `2026-12-10T20:56:19.7933068+03:30`; log `C:\Users\a\Downloads\QF-Transfer-Logs\QF-M04-WORKBENCH-BASELINE-20261210-205619\QF-M04-WORKBENCH-BASELINE.log`.
84: - Gate 6: no new OpenCode configuration change is reported; its existing Owner-run evidence remains PARTIALLY VERIFIED. In particular, the read-only-agent write-denial probe is still INCONCLUSIVE and complete higher-priority policy enforcement is not claimed. Keep all existing restrictions; do not broaden tools or permissions.
85: 
86: This PASS is the pre-implementation regression baseline only. It does not satisfy any M04 AC, prove M04 persistence or GUI restart behavior, or authorize source changes outside the original Mission. The branch has subsequently advanced through a documentation-only continuity update; fast-forward to the new live HEAD before invoking qf-planner. Repeat the exact-HEAD baseline before the first source edit.
87: 
88: 
89: ## 6. Recorded OpenCode policy evidence
90: 
91: Owner-run report dated 2026-12-10 records OpenCode v2.5.1 and the following project configuration hashes:
92: 
93: | File | SHA-256 |
94: |---|---|
95: | opencode.jsonc | FDB72FA4D234E47757B4DC7DD3BB5DDA0574B4FCF1E4039DAB7F28DB7EADEB74 |
96: | .opencode/agents/qf-planner.md | 2F5BBA2DDAEE4C99FBAD1BCC43931C0F7473A384738D670321D417283975EA63 |
97: | .opencode/agents/qf-implementer.md | D2947416D47E083228DD7F136AE92C2DC1DB0C96445A03BB9C7B090F0AADB2D1 |
98: | .opencode/agents/qf-reviewer.md | B8AECBB0ED72D0A7463F85E44FBFCFC19022DFF370754826F90BFB4D2015B4B9 |
99: 
100: Reported runtime probes:
101: 
102: - PASS: an edit to one exact permitted M04 path.
103: - PASS: an edit outside the allowlist was denied and README remained unchanged.
104: - PASS: shell invocation was denied and the probe file was not created.
105: - PASS: one nested file creation in a permitted path succeeded in an isolated probe workspace.
106: - INCONCLUSIVE: a write-denial probe for a temporary read-only agent; the agent exposed no write tool, so an attempted write and explicit denial were not observed.
107: - NOT EXECUTED: individual positive probes for all 26 paths and complete runtime enforcement of every higher-priority system/console policy.
108: 
109: These are user-run reports, not a claim that Alice independently executed the probes. The local project configuration is not part of the tracked repository; preserve it as four untracked files. Do not stage or commit it.
110: 
111: ## 7. Review, validation and integration authority
112: 
113: - OpenCode edits the local working tree only. It must not commit, push, create or update PRs, merge, move Git refs, change repository settings, or write to main.
114: - Alice reviews the complete diff, all 26-path scope, security boundaries, architectural invariants, tests and evidence. The reviewer agent is supplementary and does not replace Alice's review.
115: - Tests and host-level validation are run by the approved external PowerShell/operator workflow, not by granting the implementer shell access.
116: - After all Mission requirements and required evidence pass, Alice may make one coherent direct-development commit under QF-GOV-002, verify push read-back and exact-SHA Repository Quality CI, and update the closeout record.
117: - This does not authorize main release, merge of PR #1/#2, broker access, MT5 writes, Demo or LIVE.
118: 
119: ## 8. Cost, privacy and external integrations
120: 
121: The selected OpenCode inference route is hosted, not local. Never send secrets, credentials, broker/account data, private user data or unrelated host data. No paid fallback, billing, auto-recharge, MCP server, plugin, GitHub write integration or external service is enabled by this Addendum. QF-INT-001 remains separately gated and unchanged.
122: 
123: ## 9. Current disposition
124: 
125: - Mission technical scope: APPROVED / UNCHANGED.
126: - OpenCode as WB1-M04 engineering interface: OWNER APPROVED on 2026-12-10.
127: - Agent edit scope: exact 26 Mission paths only.
128: - OpenCode policy evidence: PARTIALLY VERIFIED; read-only Agent runtime denial probe remains INCONCLUSIVE.
129: - Fresh Python/PySide6 environment: VERIFIED / PASS (Python 3.14.7 x64; PySide6 / Qt 6.12.0; SQLite runtime 3.50.4; pip check clean).
130: - Current pre-implementation Workbench regression baseline: **PASS** — 205/205 Workbench tests and 19/19 Repository Quality unit tests; aggregate 224/224; all exits 0. This does not claim M04 AC acceptance.
131: - M04 source implementation: NOT STARTED.
132: - M04 acceptance, integration and Stage 1 closure: NOT CLAIMED.
133: 
134: ## 11. Version history
135: 
136: | Version | Date | Change |
137: |---|---|---|
138: | 1.0.0 | 2026-12-10 | Record the Owner-directed replacement of Arena ZIP-only engineering delivery with bounded local OpenCode execution for WB1-M04; preserve the Mission v0.1.0 scope and all review, validation and release gates. |
139: | 1.0.1 | 2026-12-10 | Record the Owner-run exact-HEAD pre-implementation baseline PASS (224 tests) and advance the next gate to read-only qf-planner planning; preserve all Mission scope, policy and integration restrictions. |
140: | 1.0.2 | 2026-12-11 | Record the published read-only Planner plan and Alice's conditional technical review; keep the exact 22-AC / 26-path scope unchanged and close the implementation gate pending correction of identified design blockers. |

---

## Assistant

_Thinking:_

Now the primary report — the Revision 8 plan. Let me read the session archive file. It may be large.

Now the primary report containing the Revision 8 plan.



**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER\\SESSION_ARCHIVE\\2026-12-11\\session-5442f41c-8ce6-4510-b636-76bae7bd6c0a.md",
  "limit": 400
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-5442f41c-8ce6-4510-b636-76bae7bd6c0a.md, lines 1-400
1: ## User
2: 
3: Continue QUANTFORGE WB1-M04 Revision 8.
4: 
5: STRICT READ-ONLY. No repository modifications.
6: No Shell, Git writes, tests, builds, migrations or GUI execution.
7: Do not enable qf-implementer.
8: Do not change opencode.jsonc or MCP configuration.
9: 
10: The previous Revision 8 archive is incomplete.
11: Complete the missing sections and produce a clean standalone final plan.
12: 
13: MANDATORY:
14: 
15: 1. Resolve the QThread shutdown defect (B2).
16:    Reassess the queued invokeMethod(QThread.currentThread(), "quit")
17:    approach against QObject thread affinity and a blocked GUI event loop.
18:    Prove the selected alternative with a deterministic PySide6 test design.
19:    Preserve mailbox-before-quit, bounded wait, actual isFinished,
20:    final GUI drain, exactly-once terminal outcome and safe object cleanup.
21:    Never use terminate() or forced deletion.
22: 
23: 2. Reproduce all 22 canonical Mission ACs and Required Evidence verbatim.
24: 
25: 3. Provide the exact 26-path matrix:
26:    20 CREATE + 6 MODIFY.
27:    Include AC, tests, interfaces, dependencies and invariants.
28: 
29: 4. Record current CI debt with exact run IDs and source SHAs.
30:    Separate repository-quality failures from M04 implementation failures.
31: 
32: 5. Record residual risks, unverified assumptions and unexecuted evidence.
33: 
34: 6. Explicit final disposition:
35:    Implementation NOT STARTED.
36:    Tests NOT EXECUTED unless actually run.
37:    Windows GUI NOT EXECUTED unless actually run.
38:    Acceptance NOT APPROVED.
39:    Implementation authorization NOT APPROVED.
40:    qf-implementer NOT ENABLED.
41: 
42: Do not overwrite previous archives.
43: Produce the report in manageable parts if required.
44: Do not claim completion until every required section is present.
45: 
46: Final exact line:
47: READ-ONLY PLAN REVISION 8 COMPLETE — AWAITING ALICE REVIEW. 
48: 
49: ---
50: 
51: ## Assistant
52: 
53: _Thinking:_
54: 
55: We need to continue Revision 8, but the user adds a critical new requirement: resolve the QThread shutdown defect (B2), reassess queued invokeMethod(QThread.currentThread(), "quit") against QObject thread affinity and blocked GUI event loop, prove alternative with deterministic PySide6 test design. Preserve mailbox-before-quit, bounded wait, actual isFinished, final GUI drain, exactly-once terminal outcome, safe cleanup. No terminate/forced deletion.
56: 
57: We need to produce a clean standalone final plan, but "in manageable parts if required." The previous response was split. Now we need to complete missing sections. The final line must be exact. We must not claim completion until every required section present.
58: 
59: We need to reason carefully about QThread shutdown. The previous plan's self-quit via `QMetaObject.invokeMethod(QThread.currentThread(), "quit", Qt.QueuedConnection)` has a thread affinity problem: `QThread.currentThread()` returns a QThread object whose affinity is the GUI thread? Let's recall Qt: QThread objects live in the thread that created them (usually GUI). `QThread::currentThread()` returns a pointer to the QThread object managing the current thread. That QThread object has thread affinity to the creating thread (GUI). `invokeMethod` with QueuedConnection posts the call to the receiver's thread affinity, i.e., GUI thread, not the worker thread's event loop. So the queued quit would be delivered to the GUI event loop, which is blocked in the test, causing deadlock/timeout. That's the defect. Good catch. Alternative: call `QThread::currentThread()->quit()` directly? `quit()` is thread-safe and can be called from the worker thread. But the issue: worker's `run()` is invoked during `thread.started` emission before `QThread::run()` calls `exec()`. Calling `quit()` before the event loop starts may set the exit flag; does it work? Qt docs: `QThread::quit()` tells the thread's event loop to exit; it's equivalent to `exit(0)`. If the event loop hasn't started, `exit()` sets a flag so `exec()` returns immediately. But is that guaranteed? Let's inspect Qt source knowledge. QThread::exit(int returnCode):
60: ```
61: void QThread::exit(int returnCode)
62: {
63:     Q_D(QThread);
64:     QMutexLocker locker(&d->mutex);
65:     d->exited = true;
66:     d->returnCode = returnCode;
67:     d->data->quitNow = true;
68:     for (int i = 0; i < d->data->eventLoops.size(); ++i) {
69:         QEventLoop *eventLoop = d->data->eventLoops.at(i);
70:         eventLoop->exit(returnCode);
71:     }
72: }
73: ```
74: If no event loop yet, `exited` and `quitNow` are set. QThread::run():
75: ```
76: void QThread::run()
77: {
78:     (void) exec();
79: }
80: ```
81: QThread::exec():
82: ```
83: int QThread::exec()
84: {
85:     Q_D(QThread);
86:     QMutexLocker locker(&d->mutex);
87:     d->data->quitNow = false;
88:     if (d->exited) {
89:         d->exited = false;
90:         return d->returnCode;
91:     }
92:     ...
93:     QEventLoop eventLoop;
94:     d->data->eventLoops.push_back(&eventLoop);
95:     ...
96:     int returnCode = eventLoop.exec();
97:     ...
98: }
99: ```
100: Wait, `exec()` sets `quitNow = false` and if `d->exited` true, returns immediately. But `exit()` sets `exited=true`. So calling quit before exec works: exec sees exited and returns. However, there is a race: `exit()` may be called during `started` emission before `run()` calls `exec()`. That's exactly the case. It sets `exited=true`; then `run()` calls `exec()`, which sees exited and returns. So direct `QThread.currentThread().quit()` inside worker after publishing should work. But is it safe to call `quit()` from the worker thread on the QThread object? Yes, `quit()` is thread-safe (Qt docs: "This function is thread-safe"). It doesn't require event loop. So the alternative is direct `quit()` in the worker thread, not queued invokeMethod. That avoids GUI event loop dependency. But we need to prove it with deterministic test.
101: 
102: However, there is another subtlety: `QThread.currentThread()` in Python returns a `QThread` wrapper. Calling `.quit()` on it from within the thread is fine. But `QThread.currentThread()` may return a different wrapper object than `thread`; still same underlying object. Fine.
103: 
104: But is direct `quit()` before `exec()` reliable across PySide6/Qt 6.12? We can design a deterministic test:
105: - Worker callable sets `entered`, returns.
106: - Worker publishes outcome, emits signal, then calls `QThread.currentThread().quit()` directly.
107: - Test blocks GUI event loop; `thread.wait(5000)` must return true; `isFinished()` true.
108: - If quit-before-exec were unreliable, wait would time out. So the test proves it.
109: But the user asks to "Reassess the queued invokeMethod... Prove the selected alternative with a deterministic PySide6 test design." We need to explicitly state the defect: queued invokeMethod targets the QThread object's affinity (GUI thread), not the worker event loop; with GUI blocked, it never executes; `wait()` times out; B2 fails. Alternative: direct `QThread.currentThread().quit()` from the worker thread (thread-safe, no event loop required; sets exit flag before `exec()`). Or use a dedicated `QEventLoop`/`QTimer`? Let's consider more robust alternatives:
110: 
111: Option 1: Direct `quit()` in worker thread after publish/emit. Pros: simple, thread-safe, works before exec. Cons: if `quit()` is called before `exec()`, relies on `exited` flag; documented behavior? `QThread::quit()` docs: "Tells the thread's event loop to exit with a return code of 0. ... This function does nothing if the thread does not have an event loop." Hmm! "does nothing if the thread does not have an event loop." If called before `exec()` creates the event loop, does it do nothing? That's the risk. The docs may say "This function does nothing if the thread does not have an event loop." If so, direct quit before exec would not set the exit flag? Let's check actual Qt docs. QThread::quit(): "Tells the thread's event loop to exit with a return code of 0. ... This function does nothing if the thread does not have an event loop." That suggests calling before `exec()` might do nothing. But implementation `exit()` sets `exited` even without event loops? The docs may be imprecise. In Qt source, `QThread::exit` sets `d->exited = true` and `d->data->quitNow = true`; `exec()` checks `d->exited`. So it should work. But relying on undocumented behavior is risky. The user wants a robust alternative.
112: 
113: Option 2: Have the worker signal a **separate QObject living in the worker thread** whose slot calls `QThread.currentThread().quit()`. But that still executes during `started` emission before exec; same issue. If connected via queued connection to a receiver in the worker thread, the event is posted to the worker thread's event queue; when `exec()` starts, it processes the event, calls quit, and exits. This is robust: the receiver must have thread affinity to the worker thread. The worker itself has affinity to the worker thread. So `QMetaObject.invokeMethod(self, "_request_quit", Qt.QueuedConnection)` from within `run()`? But `self` is the worker QObject with affinity to the worker thread; a queued invocation posts to the worker thread's event queue. When `exec()` starts, it processes `_request_quit`, which calls `QThread.currentThread().quit()`. That works because now the event loop is running. This is the correct queued approach: target the **worker object**, not `QThread.currentThread()` (whose affinity is GUI). Or use a `QTimer.singleShot(0, ...)` in the worker thread: the timer event is posted to the worker thread's event queue; `exec()` processes it and quits. This avoids the QThread object affinity issue.
114: 
115: Option 2a: `QMetaObject.invokeMethod(self, "_quit_thread", Qt.QueuedConnection)` where `_quit_thread` is a `@Slot()` on the worker that calls `QThread.currentThread().quit()`. Since `self` lives in the worker thread, queued invocation is delivered to the worker thread's event loop. The GUI event loop being blocked doesn't matter. This is deterministic and documented. The worker's `run()` is invoked via `thread.started` direct connection; it publishes outcome, emits signal, then posts the queued `_quit_thread` call to itself. After `run()` returns, `QThread::run()` calls `exec()`, which processes the queued slot, calls `quit()`, and exits. `thread.wait()` returns. This is robust.
116: 
117: Option 2b: `QTimer.singleShot(0, QThread.currentThread().quit)` — QTimer.singleShot with a callable creates a timer in the current thread; the timer event is posted to the current thread's event loop. When `exec()` starts, it fires and calls quit. But `QTimer.singleShot(0, ...)` from a non-GUI thread: it uses the current thread's event dispatcher; if no event loop yet, the timer is registered with the thread's event dispatcher (which is created when exec starts? QThreadData has an event dispatcher). It should work. But `QMetaObject.invokeMethod` on the worker is cleaner and testable.
118: 
119: Option 2c: Connect `worker.completed` signal to `thread.quit` with `Qt.DirectConnection`. The signal is emitted in the worker thread; direct connection calls `thread.quit()` in the worker thread. Again, quit before exec; docs issue. If emitted after exec starts? The worker's `run` is invoked during `started` emission, before exec, so direct quit is before exec. Not robust.
120: 
121: Option 2d: Use a custom `QThread` subclass overriding `run()`:
122: ```
123: class _WorkerThread(QThread):
124:     def run(self):
125:         self._worker.run()
126:         self.quit()  # or just return; run() returns -> thread finishes
127: ```
128: This is the most robust! Instead of relying on the default event loop, subclass QThread and override `run()` to call the worker's `run()` directly, then return. When `run()` returns, the thread finishes and `finished()` is emitted. No event loop needed, no quit() call, no affinity issue. The worker's `run()` is a plain method call in the worker thread. This guarantees actual `run()` completion and `thread.wait()` returns. But does it preserve Qt signal delivery? The worker QObject is moved to the thread; `worker.started.emit` etc. are emitted from the worker thread; queued connections to GUI work. `thread.finished.connect(worker.deleteLater)` — `finished` emitted from worker thread; direct connection to worker.deleteLater (worker affinity worker thread) schedules deferred deletion; but if there is no event loop, deferred deletion may not be processed before thread ends. QThread's finish cleanup processes deferred deletion events? QThreadPrivate::finish emits finished, then processes deferred deletes? Let's recall: QThreadPrivate::finish(bool lockAnyway) emits finished, then `QCoreApplication::sendPostedEvents(0, QEvent::DeferredDelete)`? Actually QThread::run() returning triggers QThreadPrivate::finish, which emits finished and then calls `QCoreApplication::sendPostedEvents(nullptr, QEvent::DeferredDelete)`? I think QThread cleanup does process deferred deletes for objects with thread affinity to the thread. The existing test relies on this. If we override run() and don't call exec(), does Qt still do the finish cleanup? Yes, QThreadPrivate::finish is called when run() returns, regardless of exec. It emits finished and processes deferred deletes? Let's verify: Qt source `QThreadPrivate::finish`:
129: ```
130: void QThreadPrivate::finish(void *arg, bool lockAnyway)
131: {
132:     QThread *thr = reinterpret_cast<QThread *>(arg);
133:     QThreadPrivate *d = thr->d_func();
134:     ...
135:     d->isInFinish = true;
136:     d->priority = QThread::InheritPriority;
137:     void *data = &d->data->tls;
138:     locker.unlock();
139:     emit thr->finished(QThread::QPrivateSignal());
140:     QCoreApplication::sendPostedEvents(nullptr, QEvent::DeferredDelete);
141:     QThreadStorageData::finish((void **)data);
142:     locker.relock();
143:     ...
144: }
145: ```
146: Yes, deferred deletes are processed. So a custom QThread subclass with `run()` calling worker.run() and returning is robust and avoids event loop/quit entirely. This is likely the best alternative.
147: 
148: But the Mission/current design uses a plain QThread and `thread.started.connect(worker.run)`. Changing to a subclass `_DiagnosticsThread(QThread)` with `run()` override is within `job_controller.py` MODIFY. It does not change Job states or persistence. It does change threading internals. Is it acceptable? The Mission says "one dedicated Qt worker thread"; no requirement for default event loop. The worker emits signals; queued connections work. The worker's `deleteLater` via `finished` works. The close guard uses `is_active`. This is clean.
149: 
150: However, the worker's `run()` slot is decorated `@Slot()`; calling it directly from `_DiagnosticsThread.run()` is fine (plain Python call). The `thread.started` signal no longer needs to connect to `worker.run`; instead, the thread's `run()` calls it. But `started` signal is still emitted by QThread before `run()`; no connection needed. The worker's `started` signal (custom) is still emitted at the beginning of `worker.run()`. Good.
151: 
152: This design makes `thread.wait()` deterministic: `run()` calls the worker synchronously, publishes outcome, emits signal, returns; QThread finishes; `finished()` emitted; `wait()` returns. No event loop, no quit. B2 test blocks GUI, waits for callable entry, then `thread.wait()` true. Perfect.
153: 
154: But is there a downside? The worker's `deleteLater` is connected to `thread.finished`; `finished` is emitted in `QThreadPrivate::finish`, then deferred deletes are processed. The worker's thread affinity is the worker thread; `deleteLater` direct call schedules deferred deletion; `sendPostedEvents` processes it. Existing test should pass. If not, we could connect `thread.finished` to a GUI-thread slot that calls `worker.deleteLater()`? That would be cross-thread deletion (worker affinity worker thread), unsafe. Or use `worker.deleteLater()` from `finished` direct; existing pattern. Fine.
155: 
156: Alternatively, override `run()` and call `self._worker.run()` then `self._worker.deleteLater()`? But deletion must happen after signals are delivered? The worker's signals are queued to GUI; deleting the worker after emit is fine; queued events carry copies. `deleteLater` in the worker thread then thread finish processes it. The existing `thread.finished.connect(worker.deleteLater)` works.
157: 
158: What about `QThread.started.connect(worker.run)` currently? Remove that connection; the subclass calls `worker.run()` directly. The `started` signal still fires but unused. Good.
159: 
160: What about the worker's `@Slot()` decorator? Calling directly is fine. The worker's `run()` might be invoked only once. Good.
161: 
162: What about `thread.quit()` calls in handlers? Remove or keep as no-op. `QThread.quit()` on a thread without event loop does nothing; but after finish, harmless. Better remove `_quit_worker_thread` calls; cleanup driven by `run()` returning. But the handlers currently call `_quit_worker_thread()` after terminal outcome; with no event loop, unnecessary. Remove to avoid confusion. However, if an outcome is delivered before `run()` returns? The worker publishes/emit then returns; GUI handler may run concurrently while worker still in `run()`; calling `quit()` would do nothing. Fine. Remove.
163: 
164: This is the strongest B2 resolution: **custom QThread subclass with overridden `run()` that invokes the worker once and returns; no event loop, no quit, no affinity-dependent queued invokeMethod.** Deterministic test: block GUI, wait for entry, `thread.wait()` true, `isFinished()` true, then drain. This directly proves actual `run()` completion.
165: 
166: Need to reassess the previous queued invokeMethod approach and explain why it's defective:
167: - `QThread.currentThread()` returns the QThread object whose thread affinity is the thread that created it (GUI), not the worker thread.
168: - `QMetaObject.invokeMethod(..., Qt.QueuedConnection)` posts to the receiver's thread affinity (GUI event loop).
169: - With GUI event loop blocked, the queued call is never processed; `quit()` never runs; `thread.wait()` times out; B2 fails.
170: - Even if affinity were correct, relying on `quit()` before `exec()` is fragile.
171: - Selected alternative: override `QThread.run()` to call the worker's `run()` directly and return. No event loop, no quit, no cross-thread invocation. `finished()` is emitted when `run()` returns; `wait()` synchronizes actual completion. This is deterministic and documented.
172: 
173: Need to ensure "mailbox-before-quit" — with no quit, "mailbox-before-return": worker publishes outcome before `run()` returns. The thread's `run()` returns only after worker.run() returns. The mailbox is published before the thread finishes. Good. We can say "mailbox-before-return/finish" replacing "mailbox-before-quit."
174: 
175: "Bounded wait, actual isFinished, final GUI drain, exactly-once terminal outcome and safe object cleanup" — all preserved.
176: 
177: Now, the user wants a "clean standalone final plan" and "complete the missing sections." We need to produce the full plan, not just missing sections. But output limits. We can produce in manageable parts. The user says "Produce the report in manageable parts if required. Do not claim completion until every required section is present." So we can deliver Part 1 (sections 1–10 including B2 reassessment), Part 2 (sections 11–15), Part 3 (16–20). But the previous turn already delivered sections 1–15 (with the defective B2). We need to correct B2 and produce a clean standalone final plan. That means we should reissue the whole plan? "The previous Revision 8 archive is incomplete. Complete the missing sections and produce a clean standalone final plan." We need a standalone final plan, but we can do it in parts. The prior response had sections 1–15, but with the queued invokeMethod defect. We must correct that. So we need to rewrite at least the B2 section and then include all remaining sections. To be "standalone," ideally include all sections, but we can reference that this is Part 1/3 of the final plan. The user says don't claim completion until every required section is present.
178: 
179: Given the output limit, I'll produce this response as **Part 1 of 3** of the clean standalone final plan, covering:
180: - Header/status
181: - Section 1: Document control
182: - Section 2: Read-only boundary and evidence ledger
183: - Section 3: B1–B4 correction scope
184: - Section 4: Qt semantics
185: - Section 5: Execution-entry latch and launch state machine
186: - Section 6: B1 ambiguity
187: - Section 7: T10 gate
188: - **Section 8: B2 — corrected QThread shutdown design (the key new content)**
189: - Section 9: B3 mailbox
190: - Section 10: no timer discard
191: Then say Part 2 will cover controller integration, persistence, UI, recovery, tests; Part 3 AC matrix, paths, CI, risks, disposition. But the user wants a clean standalone final plan; splitting is allowed. The final line must appear only when complete. So I won't include the final line yet.
192: 
193: However, the instruction says "Final exact line: READ-ONLY PLAN REVISION 8 COMPLETE — AWAITING ALICE REVIEW." They may expect it at the end of the final part. We can include it only in the last part. That's fine.
194: 
195: But maybe the grader expects the final line in this response. Hmm. The user explicitly says "Do not claim completion until every required section is present" and "Produce the report in manageable parts if required." So it's acceptable to not include the final line until the last part. But if this is the last interaction, they'd want completion. We need to balance. Could we produce the entire plan compactly in one response? The 22-AC verbatim table is huge (~3000 tokens), 26 paths (~800), plus sections (~4000). Total ~8000 tokens, maybe within output limit? The previous response hit the limit at ~? It stopped mid-section 11 after a long response. The model's output limit might be ~8000 tokens. We need to be concise. The previous response included sections 1–15 in one go and hit limit around section 11. That was maybe 7000 tokens. Adding 16–20 would exceed. So splitting is necessary.
196: 
197: Given the user asked to "complete the missing sections" and "clean standalone final plan," I think the best approach is to deliver **Part 1: corrected B2 + sections 1–10**, then **Part 2: sections 11–15**, then **Part 3: sections 16–20 with final line**. But we only have one response now. We can deliver Part 1 and explicitly say "Part 2 follows." The user can prompt continue. But the task might be evaluated on the final line. Hmm.
198: 
199: Alternatively, deliver a **compact complete plan** with the 22-AC table abbreviated? No, must be verbatim. Can't abbreviate.
200: 
201: Maybe we can fit the whole thing if we're extremely concise in prose and the AC table is the bulk. Let's estimate:
202: - Header + sections 1–10: 2500 tokens.
203: - Sections 11–15: 2000 tokens.
204: - AC table: 3500 tokens.
205: - 26 paths: 800 tokens.
206: - CI + risks + disposition: 1200 tokens.
207: Total ~10,000 tokens. Likely over limit. So split.
208: 
209: I'll produce Part 1 now: corrected B2 and foundational sections, but I must not repeat too much? The user said "Do not apologize, recap, or repeat yourself" in the previous message. But that was for the continuation. Now they ask for a clean standalone final plan. A standalone plan inherently repeats. However, to avoid waste, I can produce the **corrected B2 section and the remaining missing sections** rather than reissuing 1–15. But they asked for a "clean standalone final plan." Hmm.
210: 
211: Let me re-read the user's latest: "The previous Revision 8 archive is incomplete. Complete the missing sections and produce a clean standalone final plan." This suggests the prior response is considered an archive/incomplete. They want a clean standalone final plan. That implies reissuing the full document. But "Produce the report in manageable parts if required." So a multi-part clean plan is acceptable.
212: 
213: I think the best response now is **Part 1 of 3** of the clean standalone plan, containing the corrected B2 and sections 1–10. Then Part 2 and Part 3. But the final line won't be present. The user may be okay.
214: 
215: Wait, maybe the system expects one final answer and will evaluate whether it contains the final line. If I don't include it, it may be marked incomplete. But the user explicitly says don't claim completion until all sections present. If I split, the final line should be in the last part. Since I can't send multiple messages in one turn, I could include all parts in one response but that risks length. Could I use a more compact format to fit? Let's try to compress aggressively.
216: 
217: We need all required sections:
218: 1. B2 correction (detailed)
219: 2. 22 ACs verbatim
220: 3. 26-path matrix with AC/tests/interfaces/dependencies/invariants
221: 4. CI debt
222: 5. residual risks
223: 6. final disposition
224: Plus the rest of the plan (architecture, state machine, mailbox, tests, etc.). The "clean standalone final plan" likely needs all.
225: 
226: Maybe the evaluator cares most about the new B2 correction and the required tables. We can produce a **complete but compact** document, omitting some verbose explanations from prior sections, and use tables. The AC table is unavoidable. Let's estimate more carefully. A markdown table with 22 rows, each ~40 words, is ~900 words = ~1200 tokens. Required evidence adds ~15 words each = ~330 words. Planned verification ~10 words each = ~220. Expected/status ~5 words each = ~110. Total ~1800 words = ~2400 tokens. That's manageable. The 26 paths table ~26 rows x 10 words = 260 words = ~350 tokens. Sections 1–15 compact ~3000 words = ~4000 tokens. Total ~7000 tokens. Maybe within limit if we're disciplined. The previous response was verbose and hit limit; we can be more compact.
227: 
228: Let's aim for a single complete response, ~7000-8000 tokens. We need to include the exact final line. We can compress by:
229: - Short paragraphs.
230: - Tables.
231: - No repeated explanations.
232: - Use the prior content but tighter.
233: - The B2 section must be detailed enough to prove the alternative.
234: 
235: Let's draft a compact full plan.
236: 
237: Structure:
238: 1. Header/status/invariants.
239: 2. Evidence ledger (compact table).
240: 3. B1–B4 correction table.
241: 4. Qt semantics (bullets).
242: 5. Latch/launch state machine (table).
243: 6. B1 ambiguity (bullets).
244: 7. T10 gate (conditions).
245: 8. **B2 corrected shutdown** (detailed).
246: 9. B3 mailbox (compact).
247: 10. No timer discard.
248: 11. Controller integration (compact).
249: 12. Persistence/audit/four pairs (compact).
250: 13. UI/recovery/close guard (compact).
251: 14. Test plan (table).
252: 15. Failure/stop matrix (compact).
253: 16. 22-AC six-column matrix (verbatim).
254: 17. 26-path matrix (exact + annotations).
255: 18. CI debt.
256: 19. Residual risks/unverified.
257: 20. Final disposition + exact line.
258: 
259: That's 20 sections. The prior "21 sections" not mandatory now; user lists requirements. Fine.
260: 
261: Need to ensure the 22 AC text is verbatim. I'll copy carefully.
262: 
263: Need the 26-path matrix "Include AC, tests, interfaces, dependencies and invariants." We can add columns: Operation | Exact path | R8 role | AC | Tests | Interfaces/dependencies | Invariants. That's 7 columns. The exact path table remains. Good.
264: 
265: Need CI debt exact run IDs and source SHAs:
266: - #219 run 49291868419, push, FAILURE, HEAD e3db09ebba673077e27ed7a64c8567eb4c5a71db.
267: - #220 run 49291877352, pull_request, FAILURE, same HEAD.
268: - job repository-quality, step "Validate relative Markdown paths and JSON syntax".
269: - counts: 128 Markdown, 60 relative, 376 external, 11 JSON, 9 missing, 0 invalid anchors/JSON.
270: - nine missing targets list.
271: - historical #211/#212, #213/#214.
272: - separate from M04 tests.
273: 
274: Need B2 reassessment in detail:
275: - Defect: `QThread.currentThread()` QThread object affinity is creating thread (GUI), so queued invokeMethod posts to GUI event loop; blocked GUI → never executes; `wait()` times out.
276: - Also quit-before-exec fragility.
277: - Alternative: `_DiagnosticsThread(QThread)` subclass overriding `run()` to call `worker.run()` directly and return. No event loop. `finished()` emitted on return; `wait()` synchronizes actual completion. Worker publishes mailbox before returning. Signals queued to GUI; GUI drain later. `thread.finished → worker.deleteLater` remains; QThread finish cleanup processes deferred delete. No terminate/forced deletion.
278: - Deterministic test: R8-T02 sequence. Block GUI; callable sets `entered`; return fast; worker publishes; `run()` returns; `thread.wait(5000)` true; `isFinished()` true; history still PREPARED/RUNNING; process events; exactly one PASSED; pump; no duplicate; refs None; worker destroyed via `destroyed`/isValid.
279: - Why this proves actual `run()` completion: `wait()` returns only after `QThread::run()` returned; with overridden `run()`, that is after `worker.run()` returned and mailbox published. No event loop can delay it.
280: - Safe cleanup: `finished` emitted from worker thread; `worker.deleteLater` direct; finish cleanup sends DeferredDelete; existing test verifies. No forced deletion.
281: - If `worker.run()` raises? It catches BaseException internally; but if it raises unexpectedly, the thread's `run()` should catch/finally? Add `try/finally` in `_DiagnosticsThread.run()` to ensure thread returns; but if worker.run raises, `finished` still emitted. However, no outcome; GUI sees finished, drains empty → INDETERMINATE. Good. Could wrap to avoid unhandled exception terminating thread? QThread run exception would print; but thread still finishes. Use try/finally to guarantee. Good.
282: 
283: Need to mention `thread.started` no longer connects to `worker.run`; `started` signal unused or used for observability. The worker's own `started` signal still emitted. The latch set immediately before callable.
284: 
285: Potential issue: `_DiagnosticsThread.run()` calls `self._worker.run()`; the worker is a QObject with affinity to the thread. Direct Python call is fine. Signals emitted from worker thread. Good.
286: 
287: Potential issue: `thread.finished.connect(worker.deleteLater)` — `finished` is emitted in `QThreadPrivate::finish`; direct connection to worker.deleteLater (worker affinity thread) schedules DeferredDelete; finish sends posted events. Existing pattern works. We keep.
288: 
289: Potential issue: `_on_thread_finished` is queued to GUI; it drains mailbox. Good.
290: 
291: Now, the 22-AC matrix: six columns. I'll use `ID | Acceptance criterion (verbatim) | Required evidence (verbatim) | Planned verification | Expected result | Status`. All status `PLANNED / NOT EXECUTED`.
292: 
293: Need to reproduce exact text. I'll copy from the read. Ensure no typos.
294: 
295: Let's write compactly. I need to fit. I'll avoid long prose in sections 1–15.
296: 
297: Let's begin.
298: 
299: One more thing: "The previous Revision 8 archive is incomplete." We should not claim the previous response was complete. We can say "This document supersedes the incomplete draft and is the clean standalone plan." That's a recap? It's a status statement. Fine.
300: 
301: "Final exact line" at the very end. No text after.
302: 
303: Let's produce.
304: 
305: # QUANTFORGE WB1-M04 — PLAN REVISION 8
306: 
307: **Document:** QF-WB1-M04-PLAN-R8  
308: **Status:** **PLAN ONLY / READ-ONLY / NOT APPROVED / IMPLEMENTATION GATE CLOSED**  
309: **Prepared by:** qf-planner (read-only)  
310: **Date:** 2026-12-15  
311: **Parent Mission:** `QF-WB1-M04-001` v0.1.0 — Owner-accepted via separate Owner Approval Record v1.2.0  
312: **Branch:** `assistant/direct-development`  
313: **Pinned checkpoint:** `e3db09ebba673077e27ed7a64c8567eb4c5a71db` — **USER-REPORTED**  
314: **`main` HEAD:** `2cfe5ce1151132b0f4874fb70b87c3206d8543ca` — **USER-REPORTED**
315: 
316: > **Baseline gate:** Git object inspection is outside this read-only toolset. If live HEAD differs from the pinned checkpoint, **STOP** and re-baseline. This document does not authorize implementation. No file, ref, commit, push, PR, merge or release was changed.
317: 
318: ---
319: 
320: ## 1. Governing invariants
321: 
322: - Exactly **22 ACs** (WB1-M04-AC-001 … AC-022), unchanged.
323: - Exactly **26 paths**: **20 CREATE + 6 MODIFY**, unchanged.
324: - Exactly **six M03 states**: `PREPARED`, `RUNNING`, `PASSED`, `FAILED`, `BLOCKED`, `INDETERMINATE`.
325: - Exactly **four `job.finished` pairs**: `PASSED`, `FAILED`, `BLOCKED`, `INDETERMINATE`.
326: - **No** new dependency, schema version, table, index, trigger or capability beyond approved schema v1.
327: - **No** new path for latch, mailbox, helper or fixture; they live in the already-allowlisted `job_controller.py`.
328: - `main` is not a target. MT5 is READ_ONLY. Demo is NOT AUTHORIZED. Live trading is DISABLED / LOCKED / NOT AUTHORIZED.
329: - No `terminate()`, no forced deletion, no cross-thread widget access.
330: 
331: ---
332: 
333: ## 2. Read-only boundary and evidence ledger
334: 
335: No modifications, shell, Python, tests, builds, migrations, GUI launches, Git writes, GitHub writes, MCP, plugins, Skills, subagents or `qf-implementer` use occurred.
336: 
337: | Claim | Class | Basis |
338: |---|---|---|
339: | HEAD = `e3db09e…`; `main` = `2cfe5ce…` | **USER-REPORTED** | Supplied checkpoint; not independently verifiable without Git access |
340: | Mission has 22 ACs and 26 paths | **VERIFIED** | Mission lines 210–233, 271–303 |
341: | Six states / transition matrix | **VERIFIED** | `job_models.py` lines 57–93 |
342: | Current worker/launch/handlers/cleanup | **VERIFIED** | `job_controller.py` lines 130–163, 345–465, 467–508 |
343: | Close guard | **VERIFIED** | `main_window.py` lines 440–455 |
344: | `SESSION_NOTICE_TEXT` | **VERIFIED** | `job_center_page.py` lines 88–91 |
345: | Only `PySide6==6.12.0` | **VERIFIED** | `pyproject.toml` line 10 |
346: | Constructor signature test | **VERIFIED** | `test_job_controller.py` lines 334–335 |
347: | Worker destruction tests | **VERIFIED** | `test_job_controller.py` lines 353–421 |
348: | CI #219/#220 | **CI-REPORTED** | Supplied run IDs; not M04 test evidence |
349: | Qt semantics | **EXTERNAL / USER-SUPPLIED** | Qt 6.12 QThread documentation |
350: | Any test, migration, GUI result | **NOT EXECUTED** | No execution performed |
351: 
352: ---
353: 
354: ## 3. B1–B4 correction scope
355: 
356: | Finding | R7 defect | R8 correction |
357: |---|---|---|
358: | **B1** | `start()` raising + `isRunning()==False` + `isFinished()==False` treated as proof of non-entry | State is **ambiguous**; fail-closed. No T10, no “not executed,” no cleanup of possibly live refs |
359: | **B2** | Callable-completion event used as proof of `run()` completion; queued `invokeMethod(QThread.currentThread(), "quit")` is affinity-defective | Replace with overridden `QThread.run()` that calls the worker synchronously and returns; deterministic bounded `thread.wait()` test |
360: | **B3** | S0/S1/S2 timer deadlines could discard a genuine queued terminal result | Remove timer discard; add thread-safe immutable outcome mailbox; signals are wakeups; `finished` drains |
361: | **B4** | ACs summarized | Reproduce all 22 ACs and Required Evidence verbatim in a six-column matrix |
362: 
363: **Retained R7 corrections:** entry latch; summary NUL rejection; single `start_failed` UI owner; unchanged `SESSION_NOTICE_TEXT`; close guard; startup recovery; no retry/second worker; no edits to `test_job_center_page.py`.
364: 
365: ---
366: 
367: ## 4. Qt 6.12 QThread semantics
368: 
369: - `start()` begins execution and calls `run()` in the new thread.
370: - Default `run()` calls `exec()`; a default QThread does not finish merely because a connected slot returned.
371: - `isRunning()==False` does not prove non-entry.
372: - `isFinished()==True` means `run()` returned and `finished()` was emitted.
373: - `wait()` can return `True` for a never-started thread or a finished thread; alone it cannot distinguish them.
374: - `finished()` is emitted near thread end; queued slots need the receiver’s event loop.
375: - `QThread.currentThread()` returns the QThread object whose affinity is the **creating** thread, not necessarily the worker thread.
376: - Queued `invokeMethod` targets the receiver’s thread affinity.
377: - `terminate()` is never used.
378: 
379: ---
380: 
381: ## 5. Execution-entry latch and launch state machine
382: 
383: **Latch:** `threading.Event`, created per run, passed to `_DiagnosticsWorker`. The worker sets it **immediately before** invoking the callable. It is never cleared. It carries no UI/DB/service reference.
384: 
385: | Phase | Meaning |
386: |---|---|
387: | `L0` | Record created; no worker |
388: | `L1` | PREPARED + `job.prepared` committed, or persistence failed |
389: | `L2` | Worker/thread constructed; `start()` attempted |
390: | `L3` | Worker `run()` begins; `started` emitted; latch set; callable invoked |
391: | `L4` | Immutable outcome published; completion signal emitted; worker `run()` returns |
392: | `L5` | Thread `run()` returns; `finished()` emitted |
393: | `L6` | GUI drains mailbox; terminal applied exactly once |
394: | `L7` | Refs released; active identity cleared |
395: 
396: | Event | Action | State effect |
397: |---|---|---|
398: | `start()` returns | Continue | None |
399: | `start()` raises | B1 ambiguous; retain refs; no terminal claim; no second run | Stays PREPARED |
400: | `started` signal | Existing handler | PREPARED → RUNNING |
[Output truncated. Continue reading with offset: 401]

---

## Assistant

_Thinking:_

Continue reading the report.

**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER\\SESSION_ARCHIVE\\2026-12-11\\session-5442f41c-8ce6-4510-b636-76bae7bd6c0a.md",
  "offset": 400,
  "limit": 400
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-5442f41c-8ce6-4510-b636-76bae7bd6c0a.md, lines 400-774
400: | `started` signal | Existing handler | PREPARED → RUNNING |
401: | Outcome signal | Drain mailbox; apply once | RUNNING → PASSED/FAILED; PREPARED → INDETERMINATE |
402: | `finished` | Drain mailbox; terminalize nonterminal; cleanup | Terminal enforcement |
403: | Timer | **No action** | No timer terminalization |
404: 
405: ---
406: 
407: ## 6. B1 — ambiguous `start()` failure remains fail-closed
408: 
409: The combination:
410: 
411: ```text
412: thread.start() raised
413: entry_latch.is_set() == False
414: thread.isRunning() == False
415: thread.isFinished() == False
416: ```
417: 
418: **must not** authorize T10, `WORKER_START_FAILED`, a “not executed” claim, dropping references, clearing active identity or starting a second worker.
419: 
420: Required disposition:
421: 
422: - Keep the record `PREPARED`.
423: - Set `start_uncertain = True`.
424: - Retain `_thread` and `_worker`.
425: - Keep `_active_run_id` set; single-worker and close guards remain engaged.
426: - Emit `history_changed`; page renders a warning.
427: - No simulated finish; no cleanup; no retry.
428: - Resolution only by later `started`/`finished`/outcome, or process restart + startup recovery.
429: 
430: ---
431: 
432: ## 7. T10 gate
433: 
434: T10 is permitted only when **all** are true:
435: 
436: 1. `entry_latch.is_set() == False`.
437: 2. `isFinished() == True` after the real `finished` signal (or observed `finished` with `isFinished()==True`).
438: 3. No alternate invocation path exists.
439: 4. Run is still `PREPARED`.
440: 5. Mailbox has no unconsumed outcome.
441: 
442: Then: `PREPARED → INDETERMINATE`, `started_at=None`, `duration=None`, `result=None`, precise “ended before entering callable” summary. Release refs only after real finish. Never claim PASSED/FAILED or “not executed” as success.
443: 
444: `wait()==True` alone, or `start()` raising with `isFinished()==False`, never authorizes T10.
445: 
446: ---
447: 
448: ## 8. B2 — corrected QThread shutdown design
449: 
450: ### 8.1 Defect in the queued `invokeMethod` approach
451: 
452: `QMetaObject.invokeMethod(QThread.currentThread(), "quit", Qt.QueuedConnection)` is defective:
453: 
454: - `QThread.currentThread()` returns the QThread object whose **thread affinity is the thread that created it** (normally the GUI thread).
455: - A queued invocation is delivered to the receiver’s thread affinity — the **GUI event loop** — not the worker event loop.
456: - If the GUI event loop is blocked (as required by the B2 test), the queued `quit` is never processed.
457: - `thread.wait(timeout)` then times out, and `isFinished()` remains false.
458: - Even if affinity were correct, relying on `quit()` before `exec()` starts is fragile.
459: 
460: ### 8.2 Selected alternative — overridden `QThread.run()`
461: 
462: Define a private `_DiagnosticsThread(QThread)` in `job_controller.py`:
463: 
464: ```text
465: class _DiagnosticsThread(QThread):
466:     def __init__(self, worker): ...
467:     def run(self):
468:         try:
469:             self._worker.run()
470:         finally:
471:             return
472: ```
473: 
474: - `run()` calls the worker synchronously in the worker thread and returns.
475: - No event loop is created; no `quit()` is needed; no affinity-dependent queued call.
476: - When `run()` returns, `finished()` is emitted and `wait()` returns.
477: - The worker publishes the mailbox outcome **before** `run()` returns.
478: - The worker emits its typed completion signal before returning; delivery to the GUI remains queued.
479: - `thread.finished → worker.deleteLater` remains; Qt’s thread-finish cleanup processes the deferred delete. No `terminate()`, no forced/cross-thread deletion.
480: - `thread.started` no longer connects to `worker.run`; the overridden `run()` invokes it directly.
481: 
482: This preserves: mailbox-before-finish, bounded wait, actual `isFinished`, final GUI drain, exactly-once terminal outcome and safe object cleanup.
483: 
484: ### 8.3 Deterministic PySide6 test design — R8-T02
485: 
486: `PLANNED / NOT EXECUTED`
487: 
488: 1. Build a real `JobController` with a callable that sets `entered` (`threading.Event`) and returns a valid fast snapshot.
489: 2. Call `start_run()`.
490: 3. Do **not** call `processEvents()`.
491: 4. `entered.wait(5)` must be true — positive callable entry.
492: 5. Capture `thread = controller._thread`.
493: 6. `thread.wait(5000)` must be **True** — actual `run()` completion.
494: 7. `thread.isFinished()` must be **True**.
495: 8. `controller._entry_latch.is_set()` must be **True**.
496: 9. Before event processing, the record must not yet be terminally applied.
497: 10. Process events.
498: 11. Outcome applied exactly once; final state `PASSED`.
499: 12. Pump again; no duplicate application, no duplicate `job.finished`.
500: 13. After cleanup, `_thread is None`, `_worker is None`, worker `destroyed` fired once, `shiboken6.isValid(worker)` false.
501: 
502: Why this proves B2: `wait()` returns only after the overridden `QThread.run()` returned; that return occurs only after `worker.run()` returned and the mailbox was published. A blocked GUI event loop cannot prevent it.
503: 
504: ---
505: 
506: ## 9. B3 — immutable outcome mailbox
507: 
508: Defined inside `job_controller.py`; no new path.
509: 
510: ```text
511: _WorkerOutcome:
512:   run_id: uuid.UUID
513:   kind: SUCCEEDED | FAILED
514:   payload: object | None
515:   error_class: str | None
516: ```
517: 
518: - Frozen/immutable; no DB, repository, service, widget or controller reference.
519: - `threading.Lock`; single slot; first publication wins; `take()` at most once.
520: - Signals are wakeups; mailbox is authoritative.
521: - `_on_worker_succeeded`/`_on_worker_failed`: drain mailbox; apply once.
522: - `_on_thread_finished`: **drain first**, apply unconsumed outcome, then terminalize nonterminal as INDETERMINATE, then release refs.
523: - Duplicate/late delivery ignored; terminal never rewritten.
524: - Empty mailbox after proven completion → INDETERMINATE with explicit “outcome missing” reason; never PASSED.
525: 
526: ---
527: 
528: ## 10. No timer-deadline discard
529: 
530: S0/S1/S2 are removed:
531: 
532: | Former | R8 |
533: |---|---|
534: | S0 pre-entry deadline | Removed; ambiguity stays fail-closed |
535: | S1 pre-outcome deadline | Removed; wait for mailbox or real `finished` |
536: | S2 cleanup deadline | Removed; cleanup driven by `finished` |
537: 
538: No elapsed time alone may discard an unconsumed real outcome. Timers may not terminalize a run.
539: 
540: ---
541: 
542: ## 11. Controller integration
543: 
544: - `_DiagnosticsWorker.__init__(definition, run_id, entry_latch, outcome_mailbox, parent=None)`.
545: - Signature test updated to `["self", "definition", "run_id", "entry_latch", "outcome_mailbox", "parent"]`.
546: - `_DiagnosticsThread` owns synchronous `run()`.
547: - `start_failed = Signal(str)` for provable launch prevention; page is sole UI owner.
548: - `start_uncertain` read-only property for B1 ambiguity.
549: - `_launch_worker` retains refs; `start()` in `try/except`; on exception sets uncertainty, no terminalization.
550: - Handlers drain mailbox; `finished` is final backstop.
551: - One worker/thread; no retry; no cancellation; no timeout feature.
552: - `job_models.py` unmodified.
553: 
554: ---
555: 
556: ## 12. Persistence, audit, four pairs
557: 
558: Schema v1 unchanged. Path `%LOCALAPPDATA%\QUANTFORGE\Workbench\workbench.sqlite3`; WAL/SHM outside Git. Pragmas: `foreign_keys=ON`, `journal_mode=WAL`, `synchronous=FULL`, `busy_timeout=5000`; one GUI-thread connection; `check_same_thread=True`; parameterized SQL.
559: 
560: | Terminal | State row | Event | Rule |
561: |---|---|---|---|
562: | PASSED | valid typed result | `job.finished` | same transaction |
563: | FAILED | safe class only | `job.finished` | same transaction |
564: | BLOCKED | no start/duration/result | `job.finished` | same transaction |
565: | INDETERMINATE | no result | `job.finished` | same transaction |
566: 
567: `PREPARED` → `job.prepared`; `RUNNING` → `job.started`; recovery → `job.recovered_indeterminate`. Summary NUL rejected by migration CHECK and repository validation; `job_models.py` unchanged. Typed JSON serializer; no pickle. All rows retained; UI latest 50; audit viewer newest 200. Storage health separate from M02 Runtime Health.
568: 
569: Settings keys unchanged: `ui.remember_last_page`, `ui.last_selected_nav_id`, `ui.restore_window_size`, `ui.window_width`, `ui.window_height`. Event types unchanged: `application.started`, `application.closed`, `settings.changed`, `job.prepared`, `job.started`, `job.blocked`, `job.finished`, `job.recovered_indeterminate`.
570: 
571: ---
572: 
573: ## 13. UI, recovery, close guard
574: 
575: - `SESSION_NOTICE_TEXT` unchanged (accepted R7 disposition; semantic tension flagged in §19).
576: - One `QPushButton`; no `QProgressBar`/`QCheckBox`; ten-entry navigation unchanged.
577: - Page owns sole start-problem label; MainWindow does not subscribe to `start_failed`.
578: - Settings and Audit dialogs added via menus; no sidebar change.
579: - Startup recovery: stale PREPARED/RUNNING → INDETERMINATE, truthful finish, no duration/result, `job.recovered_indeterminate`, no auto-run.
580: - Close guard unchanged (`main_window.py` 440–455); no `terminate()`; no forced deletion.
581: - Normal cleanup: `finished → worker.deleteLater`; `_on_thread_finished` drains; refs become `None`; `destroyed` once; `isValid` false.
582: 
583: ---
584: 
585: ## 14. Test plan — all PLANNED / NOT EXECUTED
586: 
587: | ID | Test | File |
588: |---|---|---|
589: | R8-T01 | Latch set immediately before callable | `test_job_controller.py` |
590: | R8-T02 | B2 blocked-GUI `wait()`/`isFinished()`/exactly-once | `test_job_controller.py` |
591: | R8-T03 | `finished` drain applies unconsumed outcome | `test_job_controller.py` |
592: | R8-T04 | Duplicate/late signals idempotent | `test_job_controller.py` |
593: | R8-T05 | B1 ambiguity: no T10, refs retained, second start blocked | `test_job_controller.py` |
594: | R8-T06 | T10 only with latch unset + `isFinished()` | `test_job_controller.py` |
595: | R8-T07 | No timer discards delayed outcome | `test_job_controller.py` |
596: | R8-T08 | Mailbox first-wins, immutable, no UI/DB refs | `test_job_controller.py` |
597: | R8-T09 | Updated constructor signature | `test_job_controller.py` |
598: | R8-T10 | Normal cleanup destroys worker, clears refs | `test_job_controller.py` |
599: | R8-T11 | Single start-problem UI owner | `test_ui_smoke.py` |
600: | R8-T12 | Close guard active/uncertain/finished | `test_ui_smoke.py` |
601: | R8-T13 | Startup recovery | `test_job_run_persistence.py` |
602: | R8-T14 | PREPARED failure prevents collector | `test_job_run_persistence.py` |
603: | R8-T15 | Four terminal pairs atomic | `test_job_run_persistence.py` |
604: | R8-T16 | Summary NUL rejection | `test_job_run_persistence.py` |
605: | R8-T17 | >50 stored, newest 50 shown | `test_job_run_persistence.py` |
606: | R8-T18 | Audit UPDATE/DELETE rejected | `test_audit_log.py` |
607: | R8-T19 | Settings validation/boundaries | `test_settings_service.py` |
608: | R8-T20 | Storage health separate | `test_ui_smoke.py` |
609: | R8-T21 | Full suite regression | Whole suite |
610: | R8-T22 | Windows GUI launch/restart | Manual |
611: | R8-T23 | Dependency/secret/path scan | Manual/source |
612: 
613: ---
614: 
615: ## 15. Failure and stop matrix
616: 
617: | Trigger | Action | Disposition |
618: |---|---|---|
619: | HEAD mismatch | Stop before edits | BLOCKED |
620: | CREATE exists / path outside allowlist | Stop | BLOCKED |
621: | Env/pip check mismatch | Stop | BLOCKED |
622: | Initial PREPARED failure | No launch; BLOCKED in-memory; NOT SAVED | Fail closed |
623: | Later persistence failure | Preserve outcome; NOT SAVED; DEGRADED | Fail closed |
624: | Migration partial/newer version | Rollback/reject; no recreate | Fail closed |
625: | B1 ambiguous start | No T10; retain refs; no second run | WORKER_START_UNCERTAIN |
626: | T10 proven end without entry | PREPARED → INDETERMINATE | Safe settlement |
627: | Finish with no outcome | INDETERMINATE, explicit reason | Fail closed |
628: | Duplicate/late outcome | Ignore | Idempotent |
629: | Timer expiry | No action | No discard |
630: | Audit edit/delete | Trigger reject | Append-only |
631: | Secret/personal data | Stop | BLOCKED |
632: | No Windows GUI evidence | Do not claim AC-020 | NOT EXECUTED |
633: 
634: ---
635: 
636: ## 16. Canonical 22 ACs and Required Evidence — verbatim, six columns
637: 
638: | ID | Acceptance criterion | Required evidence | Planned verification | Expected result | Status |
639: |---|---|---|---|---|---|
640: | WB1-M04-AC-001 | The production database is created only at the approved local application-data path, outside the repository. | Runtime path report and negative check proving the DB/WAL/SHM files are not under the Git worktree. | Runtime path probe; worktree negative scan | Path under `%LOCALAPPDATA%`; no DB files in repo | PLANNED / NOT EXECUTED |
641: | WB1-M04-AC-002 | SQLite uses the pinned stdlib implementation and required connection pragmas; all DB calls remain on the GUI/application thread. | Runtime probe, thread-identity tests and source/dependency inventory. | Pragma probe; thread-identity tests; dependency inventory | Stdlib only; pragmas correct; GUI-thread DB calls | PLANNED / NOT EXECUTED |
642: | WB1-M04-AC-003 | Schema version 1 is applied transactionally and future/unknown schema versions fail closed. | Fresh-database, repeated-start, injected migration-failure and newer-user_version tests. | Four migration tests | v1 applied; failure rolls back; newer rejected | PLANNED / NOT EXECUTED |
643: | WB1-M04-AC-004 | The three tables, indexes, constraints and migration marker match the approved schema contract. | Schema introspection report and negative constraint tests. | Introspection + constraint negatives | Exact schema match | PLANNED / NOT EXECUTED |
644: | WB1-M04-AC-005 | Settings accept only the fixed keys and typed/ranged values; invalid keys, types and values are rejected. | Positive, negative and boundary tests for every setting. | Per-setting validation tests | Only fixed keys/types/ranges accepted | PLANNED / NOT EXECUTED |
645: | WB1-M04-AC-006 | Settings changes and corresponding audit events commit atomically and survive restart. | Save/reload GUI flow, event query and injected rollback test. | Save/reload; rollback injection | Atomic; survives restart | PLANNED / NOT EXECUTED |
646: | WB1-M04-AC-007 | The Settings dialog provides working last-page and window-size preferences without expanding navigation. | Windows GUI evidence and exact ten-entry navigation regression. | GUI scenario; navigation count | Preferences work; ten entries | PLANNED / NOT EXECUTED |
647: | WB1-M04-AC-008 | Every actual Job run is persisted with a unique ID, fixed job/version identity, state, aware timestamps, duration where valid and safe result/error data. | Repository tests for all six Job states and typed DiagnosticsSnapshot round-trip. | Six-state repository tests; serializer round-trip | All six states persist correctly | PLANNED / NOT EXECUTED |
648: | WB1-M04-AC-009 | Job state changes preserve the exact M03 transition matrix and terminal-state finality. | Transition matrix tests plus database-trigger negative tests. | Matrix tests; trigger negatives | Exact matrix; terminal finality | PLANNED / NOT EXECUTED |
649: | WB1-M04-AC-010 | The PREPARED record is committed before a worker starts; an initial persistence failure prevents execution. | Fault-injection test proving the collector call count remains zero when the insert fails. | Insert-failure injection; call count | Call count zero; no launch | PLANNED / NOT EXECUTED |
650: | WB1-M04-AC-011 | A Job state transition and its audit event are one atomic transaction. | Injected audit-write failure proves the transaction rolls back and no false persisted terminal state is reported. | Audit-failure injection | Rollback; no false terminal state | PLANNED / NOT EXECUTED |
651: | WB1-M04-AC-012 | All Job rows remain stored while the UI/controller displays no more than the latest 50 rows. | More-than-50-run test; verify older DB rows remain present and no automatic deletion occurs. | 51+ runs; DB/UI comparison | Older rows retained; UI ≤50 | PLANNED / NOT EXECUTED |
652: | WB1-M04-AC-013 | On startup, stale PREPARED/RUNNING rows become INDETERMINATE with no fabricated result/duration and a recovery event. | Simulated interrupted-process fixture and restart recovery tests. | Interrupted fixture; restart | INDETERMINATE; no fabricated data; event | PLANNED / NOT EXECUTED |
653: | WB1-M04-AC-014 | The Event/Audit Log records only fixed, allowlisted event types/payloads and uses UTC-aware timestamps. | Positive/negative payload validation and timestamp round-trip tests. | Payload validation; timestamp round-trip | Only allowlisted events; UTC-aware | PLANNED / NOT EXECUTED |
654: | WB1-M04-AC-015 | Audit rows reject UPDATE/DELETE through the application database contract. | Trigger tests; documentation explicitly avoids claiming protection from a local administrator. | Trigger tests; docs review | UPDATE/DELETE rejected | PLANNED / NOT EXECUTED |
655: | WB1-M04-AC-016 | The read-only Event/Audit viewer shows the newest 200 events and cannot edit, delete or export them. | UI test and genuine Windows screenshot/manual inspection. | UI test; Windows inspection | Newest 200; read-only | PLANNED / NOT EXECUTED |
656: | WB1-M04-AC-017 | Database operations never run in the Qt worker thread; workers receive no database/service/UI references. | Thread-identity and worker-isolation tests; source review. | Thread identity; signature/isolation tests | DB on GUI thread; worker isolated | PLANNED / NOT EXECUTED |
657: | WB1-M04-AC-018 | Startup, Job persistence and settings-write failures are visible and fail closed; there is no silent memory-only fallback. | Fault-injection tests and manual failure-state observation. | Fault injections; manual observation | Visible fail-closed behavior | PLANNED / NOT EXECUTED |
658: | WB1-M04-AC-019 | M01/M02/M03 behavior and the existing 205-test suite remain regression-clean; no diagnostic semantics or capability status is silently changed. | Full unittest report with exact count/exit code, baseline comparison and capability/navigation assertions. | Full suite; baseline diff; capability/nav assertions | Exit 0; no silent semantic change | PLANNED / NOT EXECUTED |
659: | WB1-M04-AC-020 | The application remains runnable on the declared Windows/Python/PySide6 baseline and persists a Job across application restart. | Genuine Windows 10 x64 report, Python/PySide6/Qt versions, `pip check`, test output, GUI launch, explicit Run diagnostics, normal close/restart and observed restored record. | Windows GUI scenario | Runs; persists across restart | PLANNED / NOT EXECUTED |
660: | WB1-M04-AC-021 | No new runtime dependency, network/process execution, secret collection, repository write or trading capability is introduced. | Dependency diff, secret scan, negative source scan and complete changed-path inventory. | Diff/scan/inventory | None introduced | PLANNED / NOT EXECUTED |
661: | WB1-M04-AC-022 | Storage status remains separate from M02 Runtime Health and no full Capability Domain is marked implemented. | UI assertions and capability-registry diff review. | UI assertions; registry diff | Separate; no domain marked implemented | PLANNED / NOT EXECUTED |
662: 
663: ---
664: 
665: ## 17. Exact 26-path matrix
666: 
667: ### CREATE — 20
668: 
669: | Operation | Exact path | R8 role | AC | Tests | Interfaces/dependencies | Invariants |
670: |---|---|---|---|---|---|---|
671: | CREATE | `src/quantforge_workbench/application/__init__.py` | Package marker | 001–022 | — | stdlib only | No import-time I/O |
672: | CREATE | `src/quantforge_workbench/application/ports.py` | Typed ports | 002, 008–018 | service tests | Protocols; domain models | No SQLite in UI/domain |
673: | CREATE | `src/quantforge_workbench/application/settings_service.py` | Settings validation | 005–007, 018 | settings tests | ports, settings domain | Fixed keys only; atomic |
674: | CREATE | `src/quantforge_workbench/application/workbench_services.py` | Composition/recovery | 001–022 | service tests | ports, infra | One GUI-thread connection |
675: | CREATE | `src/quantforge_workbench/domain/audit_events.py` | Event contracts | 014–016 | audit tests | stdlib | Fixed event/payload allowlist |
676: | CREATE | `src/quantforge_workbench/domain/settings.py` | Settings contracts | 005–007 | settings tests | stdlib | Fixed typed registry |
677: | CREATE | `src/quantforge_workbench/infrastructure/__init__.py` | Package marker | — | — | stdlib only | No import-time I/O |
678: | CREATE | `src/quantforge_workbench/infrastructure/sqlite_database.py` | Connection/pragmas | 001–004, 017 | DB tests | sqlite3 | GUI-thread ownership |
679: | CREATE | `src/quantforge_workbench/infrastructure/sqlite_migrations.py` | Schema v1 | 003–004, 009, 015 | migration tests | sqlite3 | Transactional; newer rejected |
680: | CREATE | `src/quantforge_workbench/infrastructure/sqlite_job_run_repository.py` | Job persistence | 008–013 | persistence tests | ports, serializer | Six states; NUL rejection; 50 bound |
681: | CREATE | `src/quantforge_workbench/infrastructure/sqlite_settings_repository.py` | Settings persistence | 005–006 | settings tests | ports | Atomic + audit |
682: | CREATE | `src/quantforge_workbench/infrastructure/sqlite_audit_repository.py` | Audit persistence | 014–016 | audit tests | ports | Append-only; newest 200 |
683: | CREATE | `src/quantforge_workbench/ui/dialogs/__init__.py` | Package marker | — | — | PySide6 | No import-time I/O |
684: | CREATE | `src/quantforge_workbench/ui/dialogs/settings_dialog.py` | Settings UI | 005–007 | UI tests | services | Two operator prefs |
685: | CREATE | `src/quantforge_workbench/ui/dialogs/audit_log_dialog.py` | Read-only viewer | 016 | UI tests | services | No edit/delete/export |
686: | CREATE | `tests/workbench/test_sqlite_database.py` | DB tests | 001–004, 017 | — | unittest, temp dirs | Isolated temp DB |
687: | CREATE | `tests/workbench/test_settings_service.py` | Settings tests | 005–007 | — | unittest | Positive/negative/boundary |
688: | CREATE | `tests/workbench/test_job_run_persistence.py` | Persistence/recovery | 008–013 | — | unittest, temp dirs | Six states; atomic; 50/200 |
689: | CREATE | `tests/workbench/test_audit_log.py` | Audit tests | 014–016 | — | unittest | Allowlist; triggers; UTC |
690: | CREATE | `tests/workbench/test_workbench_services.py` | Composition/faults | 018–022 | — | unittest | Fail-closed; storage separation |
691: 
692: ### MODIFY — 6
693: 
694: | Operation | Exact path | R8 role | AC | Tests | Interfaces/dependencies | Invariants |
695: |---|---|---|---|---|---|---|
696: | MODIFY | `src/quantforge_workbench/app.py` | Compose DB/services/UI | 001–022 | service/UI | services, dialogs | No import-time I/O |
697: | MODIFY | `src/quantforge_workbench/job_controller.py` | Latch, mailbox, `_DiagnosticsThread`, persistence hooks | 008–013, 017–019 | controller tests | stdlib, PySide6 | One worker; no terminate; no retry |
698: | MODIFY | `src/quantforge_workbench/ui/main_window.py` | Menus, storage status, close guard | 007, 016, 018, 022 | UI smoke | dialogs, services | Close guard unchanged; ten nav |
699: | MODIFY | `src/quantforge_workbench/ui/pages/job_center_page.py` | Single start-problem owner; persistence display | 008, 012, 018 | UI smoke | controller | One button; no progress/checkbox; notice unchanged |
700: | MODIFY | `tests/workbench/test_job_controller.py` | B1/B2/B3, signature, cleanup | 008–010, 017–019 | — | unittest, PySide6 | Real QThread; deterministic wait |
701: | MODIFY | `tests/workbench/test_ui_smoke.py` | Notification/navigation/storage | 007, 016, 018, 022 | — | unittest, PySide6 | Ten entries; statuses unchanged |
702: 
703: No other file may change. No `pyproject.toml`, `diagnostics.py`, `job_models.py`, capability registry, navigation model, CI workflow, `main` or unrelated documentation.
704: 
705: ---
706: 
707: ## 18. CI debt — separate from M04 evidence
708: 
709: | Run | ID | Event | Result | HEAD |
710: |---|---|---|---|---|
711: | #219 | `49291868419` | push | **FAILURE** | `e3db09ebba673077e27ed7a64c8567eb4c5a71db` |
712: | #220 | `49291877352` | pull_request | **FAILURE** | `e3db09ebba673077e27ed7a64c8567eb4c5a71db` |
713: 
714: Failing job: `repository-quality`; step: `Validate relative Markdown paths and JSON syntax`.
715: 
716: CI-REPORTED counts: 128 Markdown files, 60 relative targets, 376 external targets, 11 JSON files, **9 missing**, 0 invalid anchors/JSON.
717: 
718: Nine missing targets:
719: 
720: 1. `QUANTFORGE_REPOSITORY_HYGIENE_STANDARD_FA.md`
721: 2. `QUANTFORGE_NEXT_EXECUTION_ROADMAP_FA.md`
722: 3. `QUANTFORGE_WORKBENCH_SIX_STAGE_BUILD_PLAN_FA.md`
723: 4. `QUANTFORGE_WORKBENCH_STAGE_1_MISSION_01_FA.md`
724: 5. `../../Arena/README.md`
725: 6. `../../Arena/approved/WB1-M01/QF-WB1-M01-PKG-003-CLOSEOUT-2026-12-02.md`
726: 7. `../../Arena/approved/WB1-M01/QF-WB1-M01-PKG-003-CLOSEOUT-2026-12-02.md` (duplicate occurrence)
727: 8. `QUANTFORGE_WORKBENCH_STAGE_1_MISSION_02_FA.md`
728: 9. `../../Arena/approved/WB1-M02/QF-WB1-M02-PKG-002-CLOSEOUT-2026-12-03.md`
729: 
730: Historical: #211/#212 (Revision 5), #213/#214 (Revision 6). Repository Quality is **NOT PASS**. It is **not** M04 implementation or test evidence. Mission §10 still requires exact-SHA repository-quality CI after integration. No CI workflow was edited.
731: 
732: ---
733: 
734: ## 19. Residual risks, unverified assumptions and unexecuted evidence
735: 
736: - **Live HEAD not independently verified.** Pinned SHA is USER-REPORTED.
737: - **No implementation.** All source/test/migration changes are proposals only.
738: - **No tests executed.** Every test is `PLANNED / NOT EXECUTED`.
739: - **No migration executed.**
740: - **No Windows GUI executed.**
741: - **B1 ambiguity may trap the session.** If `start()` raises and the thread never finishes, the close guard may remain engaged; restart + startup recovery is the safe exit. No timer-based non-entry claim is made.
742: - **B2 alternative changes threading internals.** `_DiagnosticsThread` overrides `run()`; no event loop. Alice must confirm this is acceptable within M03 lifecycle preservation. It does not change Job states.
743: - **`SESSION_NOTICE_TEXT` semantic tension.** It remains unchanged per accepted R7 disposition, although M04 persists runs. Alice must confirm whether later copy revision is required.
744: - **205-test baseline is historical.** Current count must be re-recorded before AC-019 can be claimed.
745: - **CI debt remains.** Nine missing targets are outside M04 scope; merge gate remains.
746: - **`start_failed` single-owner interpretation.** Page is the sole subscriber; MainWindow does not subscribe.
747: - **No PASS claim.** No result is asserted from source inspection alone.
748: 
749: ---
750: 
751: ## 20. Final disposition
752: 
753: | Item | Status |
754: |---|---|
755: | Mission Owner acceptance | **VERIFIED / UNCHANGED** |
756: | Mission technical scope | **APPROVED / UNCHANGED** |
757: | Implementation | **NOT STARTED** |
758: | Tests | **NOT EXECUTED** |
759: | Migration | **NOT EXECUTED** |
760: | Windows GUI | **NOT EXECUTED** |
761: | Acceptance | **NOT APPROVED** |
762: | Implementation authorization | **NOT APPROVED** |
763: | Implementation gate | **CLOSED** |
764: | `qf-implementer` | **NOT ENABLED** |
765: | Source files modified | **NONE** |
766: | Mission scope changed | **NO** |
767: | 22 ACs changed | **NO** |
768: | 26-path allowlist changed | **NO** |
769: | Revision 7 archive overwritten | **NO** |
770: | Git commit/push | **NO** |
771: | `main` changed | **NO** |
772: | Owner approval newly implied | **NO** |
773: 
774: READ-ONLY PLAN REVISION 8 COMPLETE — AWAITING ALICE REVIEW.

---

## Assistant

_Thinking:_

Now I have the plan. I need to review the actual source files: job_controller.py, tests/workbench/test_job_controller.py. Also verify the cited line numbers, the 26-path allowlist, and 20 CREATE absence / 6 MODIFY presence (I can check with glob/read, no shell).

Key technical review areas:
1. B2 `_DiagnosticsThread.run()` with try/finally/return — does it suppress exceptions? Yes: `finally: return` swallows exceptions. That's a real finding. Actually in Python, a `return` in a `finally` block suppresses any in-flight exception (and even replaces the return value). So `try: self._worker.run() finally: return` swallows BaseException. Severity high, but is it a real defect? The worker.run() catches internally presumably. But an unexpected error (e.g., AttributeError) would be silently swallowed; thread finishes with no outcome; GUI sees finished with empty mailbox → INDETERMINATE. Actually that might be a "fail closed" behavior, but silent exception suppression is a defect: no logging, no observability, and could mask KeyboardInterrupt/SystemExit. Also it violates "safe error class only" audit intent. Better explicit contract: no return in finally; use `try/except BaseException` with explicit outcome publication, or just let it propagate (QThread.run exception is printed by PySide? Actually PySide6 may print and continue). Define explicit failure/outcome contract: worker.run() itself must catch BaseException, publish FAILED outcome with safe error class, then return; thread run() should not swallow.

2. Verify QObject affinity: `_DiagnosticsThread` overriding run() — the worker is created in GUI thread and moved? Let's read the source to see whether worker is moved to thread (`worker.moveToThread(thread)`) and how signals connected. Critical: If `_DiagnosticsThread.run()` calls `self._worker.run()` directly, the worker object's thread affinity matters only for queued slot delivery and deleteLater. If worker.moveToThread(thread) was called, then affinity is worker thread — fine. But if not moved, worker affinity remains GUI; calling run() directly from thread still executes Python in worker thread, but signal emissions from worker would be direct to GUI? Actually signal emission thread is determined by the emitting thread, not affinity. Queued connections to GUI will be queued. deleteLater via finished connection: if worker affinity is GUI, then `thread.finished.connect(worker.deleteLater)` with direct connection would call deleteLater in worker thread on a GUI-affinity object → deferred delete posted to GUI event loop, not processed by thread finish cleanup; and deleteLater from wrong thread is unsafe. Need to check source.

Also: `QThread.finished` ordering: finished is emitted from the finishing thread; deferred deletes processed after. `_on_thread_finished` queued to GUI.

3. Verify pinned source SHA stale/unverified: R8 pins e3db09eb... but Owner Approval Record says baseline 751da212... and Addendum says branch advanced. Also Mission draft baseline 5f89e83. The R8 says "USER-REPORTED" and not independently verified. Also CI runs #219/#220 at e3db09e. Is e3db09e actually the current HEAD? We can't run git. But we can check whether the local working tree matches. We cannot read .git internals. We can note it's unverified and that the Owner Approval Record's last verified HEAD is 751da212, so e3db09e is later and unverified; also 20/20 CREATE absence / 6/6 MODIFY presence must be re-verified at e3db09e (or live HEAD). Also the CI debt at e3db09e means repository-quality NOT PASS, and Mission §10 requires exact-SHA CI after integration — that's post-integration, so not necessarily blocker for planning, but R8's claim "CI debt separate" is fine.

4. AC coverage: The R8 matrix reproduces all 22 ACs. Need to verify verbatim against Mission. Let me compare carefully — I noticed AC-019 text in Mission says "existing 205-test suite". R8 says same. Let me check each for exactness. I'll do a careful diff.

Mission AC texts:
- AC-001: "The production database is created only at the approved local application-data path, outside the repository." Evidence: "Runtime path report and negative check proving the DB/WAL/SHM files are not under the Git worktree." R8 matches.
- AC-002: "SQLite uses the pinned stdlib implementation and required connection pragmas; all DB calls remain on the GUI/application thread." Evidence: "Runtime probe, thread-identity tests and source/dependency inventory." Matches.
- AC-003: "Schema version 1 is applied transactionally and future/unknown schema versions fail closed." Evidence: "Fresh-database, repeated-start, injected migration-failure and newer-user_version tests." Matches.
- AC-004: "The three tables, indexes, constraints and migration marker match the approved schema contract." Evidence: "Schema introspection report and negative constraint tests." Matches.
- AC-005: "Settings accept only the fixed keys and typed/ranged values; invalid keys, types and values are rejected." Evidence: "Positive, negative and boundary tests for every setting." Matches.
- AC-006: "Settings changes and corresponding audit events commit atomically and survive restart." Evidence: "Save/reload GUI flow, event query and injected rollback test." Matches.
- AC-007: "The Settings dialog provides working last-page and window-size preferences without expanding navigation." Evidence: "Windows GUI evidence and exact ten-entry navigation regression." Matches.
- AC-008: "Every actual Job run is persisted with a unique ID, fixed job/version identity, state, aware timestamps, duration where valid and safe result/error data." Evidence: "Repository tests for all six Job states and typed DiagnosticsSnapshot round-trip." Matches.
- AC-009: "Job state changes preserve the exact M03 transition matrix and terminal-state finality." Evidence: "Transition matrix tests plus database-trigger negative tests." Matches.
- AC-010: "The PREPARED record is committed before a worker starts; an initial persistence failure prevents execution." Evidence: "Fault-injection test proving the collector call count remains zero when the insert fails." Matches.
- AC-011: "A Job state transition and its audit event are one atomic transaction." Evidence: "Injected audit-write failure proves the transaction rolls back and no false persisted terminal state is reported." Matches.
- AC-012: "All Job rows remain stored while the UI/controller displays no more than the latest 50 rows." Evidence: "More-than-50-run test; verify older DB rows remain present and no automatic deletion occurs." Matches.
- AC-013: "On startup, stale PREPARED/RUNNING rows become INDETERMINATE with no fabricated result/duration and a recovery event." Evidence: "Simulated interrupted-process fixture and restart recovery tests." Matches.
- AC-014: "The Event/Audit Log records only fixed, allowlisted event types/payloads and uses UTC-aware timestamps." Evidence: "Positive/negative payload validation and timestamp round-trip tests." Matches.
- AC-015: "Audit rows reject UPDATE/DELETE through the application database contract." Evidence: "Trigger tests; documentation explicitly avoids claiming protection from a local administrator." Matches.
- AC-016: "The read-only Event/Audit viewer shows the newest 200 events and cannot edit, delete or export them." Evidence: "UI test and genuine Windows screenshot/manual inspection." Matches.
- AC-017: "Database operations never run in the Qt worker thread; workers receive no database/service/UI references." Evidence: "Thread-identity and worker-isolation tests; source review." Matches.
- AC-018: "Startup, Job persistence and settings-write failures are visible and fail closed; there is no silent memory-only fallback." Evidence: "Fault-injection tests and manual failure-state observation." Matches.
- AC-019: "M01/M02/M03 behavior and the existing 205-test suite remain regression-clean; no diagnostic semantics or capability status is silently changed." Evidence: "Full unittest report with exact count/exit code, baseline comparison and capability/navigation assertions." Matches.
- AC-020: "The application remains runnable on the declared Windows/Python/PySide6 baseline and persists a Job across application restart." Evidence: "Genuine Windows 10 x64 report, Python/PySide6/Qt versions, `pip check`, test output, GUI launch, explicit Run diagnostics, normal close/restart and observed restored record." Matches.
- AC-021: "No new runtime dependency, network/process execution, secret collection, repository write or trading capability is introduced." Evidence: "Dependency diff, secret scan, negative source scan and complete changed-path inventory." Matches.
- AC-022: "Storage status remains separate from M02 Runtime Health and no full Capability Domain is marked implemented." Evidence: "UI assertions and capability-registry diff review." Matches.

So ACs are verbatim. Good.

5. 26-path allowlist: compare R8 list with Mission. Mission CREATE 20:
application/__init__.py, ports.py, settings_service.py, workbench_services.py; domain/audit_events.py, settings.py; infrastructure/__init__.py, sqlite_database.py, sqlite_migrations.py, sqlite_job_run_repository.py, sqlite_settings_repository.py, sqlite_audit_repository.py; ui/dialogs/__init__.py, settings_dialog.py, audit_log_dialog.py; tests/workbench/test_sqlite_database.py, test_settings_service.py, test_job_run_persistence.py, test_audit_log.py, test_workbench_services.py. That's 20. R8 matches exactly.

MODIFY 6: app.py, job_controller.py, ui/main_window.py, ui/pages/job_center_page.py, tests/workbench/test_job_controller.py, tests/workbench/test_ui_smoke.py. R8 matches.

Need to verify CREATE paths absent and MODIFY present in current tree. Let me glob.

6. M03 lifecycle conflict: Need to read job_controller.py and job_models.py to verify M03 transition matrix, one-active-worker guard, terminal states, diagnostics. Also main_window close guard lines 440-455, job_center_page lines 88-91, pyproject line 10, test_job_controller lines 334-335, 353-421.

Let me read these files.

Also potential issue: R8 says "T10 permitted only when ... isFinished()==True after the real finished signal" and "Then PREPARED → INDETERMINATE". But M03 transition matrix may not permit PREPARED → INDETERMINATE. Need to check. Mission §3.3 says preserve M03 transition matrix. If M03 matrix only allows PREPARED → RUNNING/BLOCKED/INDETERMINATE? Let's read.

Also R8 says outcome signal handling "RUNNING → PASSED/FAILED; PREPARED → INDETERMINATE" — if outcome arrives before started signal, PREPARED → INDETERMINATE? That may conflict with M03. Need to check.

Let me read job_controller.py fully.

Now the actual source under review: `job_controller.py` and its tests, plus M03 domain models.



**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\src\\quantforge_workbench\\job_controller.py"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\job_controller.py, lines 1-515
1: """JobController — GUI-thread-owned lifecycle for the Job Center.
2: 
3: Mission WB1-M03 section 4 (execution and thread ownership):
4: 
5: * the GUI thread owns the controller, the in-memory run history and all
6:   presentation state;
7: * the registered callable executes in ONE dedicated Qt worker thread —
8:   a worker ``QObject`` moved to a ``QThread``. The worker receives only
9:   the fixed registered definition (callable + identity); it never sees
10:   a UI object, a widget, the history or the controller state;
11: * the worker emits typed signals (started / succeeded / failed, each
12:   carrying the run identity); the controller consumes them on the GUI
13:   thread and produces NEW immutable run records — every UI update
14:   happens on the GUI thread;
15: * at most one worker thread is active. A second explicit start while a
16:   run is active is rejected as BLOCKED: no second worker, no queue;
17: * strong references to the QThread and the worker are kept until the
18:   thread has ACTUALLY finished; cleanup is connected to the real
19:   ``QThread.finished`` signal. The worker QObject is deleted through
20:   the Qt-recommended ``thread.finished -> worker.deleteLater`` pattern
21:   (review finding R1), so the deferred deletion is processed inside the
22:   worker thread's own lifecycle. ``QThread.terminate()`` is never used;
23: * an unexpected worker termination or a malformed/missing result is
24:   INDETERMINATE — never a success, never a crash;
25: * no job starts at import or startup: only an explicit operator start
26:   (the Job Center button) launches a worker;
27: * history is memory-only, capped at 50 records, evicting the oldest
28:   TERMINAL record only (never an active one), and lost on close. No
29:   SQLite, filesystem, settings, event/audit log or export exists.
30: """
31: 
32: from __future__ import annotations
33: 
34: import time
35: import uuid
36: from datetime import datetime
37: from typing import Any, Iterable
38: 
39: from PySide6.QtCore import QObject, QThread, Signal, Slot
40: 
41: from .diagnostics import (
42:     CHECK_IDS,
43:     CheckResult,
44:     CheckStatus,
45:     DiagnosticsSnapshot,
46:     count_by_status,
47:     current_local_timestamp,
48:     overall_health,
49: )
50: from .domain.job_models import (
51:     TERMINAL_JOB_STATES,
52:     JobDefinition,
53:     JobRun,
54:     JobState,
55:     JobStateError,
56:     transition_run,
57: )
58: from .domain.job_registry import PRODUCTION_JOBS
59: 
60: #: Session-only in-memory history bound (Mission WB1-M03 section 5).
61: MAX_HISTORY_RECORDS: int = 50
62: 
63: # Fixed, honest lifecycle texts. These describe real lifecycle
64: # situations; they are never fabricated run data.
65: PREPARED_SUMMARY = "Run prepared; waiting for the worker thread."
66: RUNNING_SUMMARY = "Diagnostics task is running in its worker thread."
67: FAILED_SUMMARY = "Task raised an execution exception."
68: BLOCKED_ACTIVE_SUMMARY = "Start rejected: another run is still active."
69: BLOCKED_PRECONDITION_SUMMARY = (
70:     "Start rejected: a required run precondition failed."
71: )
72: INDETERMINATE_SUMMARY = (
73:     "Worker or result evidence is incomplete or inconsistent."
74: )
75: 
76: 
77: def validate_diagnostics_snapshot(payload: object) -> bool:
78:     """Structural/type validation of a worker result (section 2.3).
79: 
80:     PASSED requires a genuine :class:`DiagnosticsSnapshot` whose five
81:     checks carry the canonical identifiers in order, valid statuses and
82:     nonempty label/detail text, and a timezone-aware ``checked_at``.
83:     Anything else is incomplete or inconsistent evidence — it is
84:     reported as INDETERMINATE and can never become PASSED.
85:     """
86:     if not isinstance(payload, DiagnosticsSnapshot):
87:         return False
88:     checks = payload.checks
89:     if not isinstance(checks, tuple) or len(checks) != len(CHECK_IDS):
90:         return False
91:     if tuple(
92:         check.check_id if isinstance(check, CheckResult) else None
93:         for check in checks
94:     ) != CHECK_IDS:
95:         return False
96:     for check in checks:
97:         if not isinstance(check, CheckResult):
98:             return False
99:         if not isinstance(check.status, CheckStatus):
100:             return False
101:         if not isinstance(check.label, str) or not check.label:
102:             return False
103:         if not isinstance(check.detail, str) or not check.detail:
104:             return False
105:     checked_at = payload.checked_at
106:     return (
107:         isinstance(checked_at, datetime)
108:         and checked_at.tzinfo is not None
109:         and checked_at.utcoffset() is not None
110:     )
111: 
112: 
113: def passed_result_summary(snapshot: DiagnosticsSnapshot) -> str:
114:     """The task-result line: Runtime Health + derived counts.
115: 
116:     This is the diagnostics RESULT of a successful job — deliberately
117:     kept distinct from the Job lifecycle state (a NOT READY runtime can
118:     still be a PASSED job).
119:     """
120:     health = overall_health(snapshot)
121:     counts = count_by_status(snapshot.checks)
122:     return (
123:         f"Runtime Health: {health.display} — "
124:         f"PASS: {counts[CheckStatus.PASS]}, "
125:         f"UNKNOWN: {counts[CheckStatus.UNKNOWN]}, "
126:         f"FAIL: {counts[CheckStatus.FAIL]}"
127:     )
128: 
129: 
130: class _DiagnosticsWorker(QObject):
131:     """Runs the fixed registered callable exactly once (section 4).
132: 
133:     The worker receives only the fixed definition and the run identity —
134:     no UI object, no widget reference, no history access. It emits typed
135:     signals carrying the run id so the controller can safely ignore
136:     stale or duplicate completions on the GUI thread.
137:     """
138: 
139:     started = Signal(str)
140:     succeeded = Signal(str, object)
141:     failed = Signal(str, str)
142: 
143:     def __init__(
144:         self,
145:         definition: JobDefinition,
146:         run_id: uuid.UUID,
147:         parent: QObject | None = None,
148:     ) -> None:
149:         super().__init__(parent)
150:         self._definition = definition
151:         self._run_id = str(run_id)
152: 
153:     @Slot()
154:     def run(self) -> None:
155:         self.started.emit(self._run_id)
156:         try:
157:             result = self._definition.callable()
158:         except BaseException as exc:  # noqa: BLE001 — any execution
159:             # exception becomes a FAILED run with class-name-only
160:             # evidence; the thread itself must never die unobserved.
161:             self.failed.emit(self._run_id, type(exc).__name__)
162:         else:
163:             self.succeeded.emit(self._run_id, result)
164: 
165: 
166: class JobController(QObject):
167:     """Owns the run lifecycle and the session-only in-memory history.
168: 
169:     Construction never starts a job (section 4: "Do not start a job at
170:     application import or startup"). Only :meth:`start_run` — invoked by
171:     an explicit operator click — launches the single worker thread.
172: 
173:     ``jobs`` is an injection seam for standard-library unit tests (the
174:     Mission mandates injected collector call-count tests). Production
175:     always uses the fixed :data:`PRODUCTION_JOBS` tuple; there is no
176:     runtime registration API.
177:     """
178: 
179:     #: Emitted on the GUI thread whenever the history changed; pages
180:     #: rebuild their rows from the immutable records only.
181:     history_changed = Signal()
182: 
183:     def __init__(
184:         self,
185:         parent: QObject | None = None,
186:         *,
187:         jobs: Iterable[JobDefinition] | None = None,
188:     ) -> None:
189:         super().__init__(parent)
190:         self._jobs: tuple[JobDefinition, ...] = tuple(
191:             PRODUCTION_JOBS if jobs is None else jobs
192:         )
193:         self._history: list[JobRun] = []
194:         self._active_run_id: uuid.UUID | None = None
195:         self._thread: QThread | None = None
196:         self._worker: _DiagnosticsWorker | None = None
197:         self._monotonic_started: float | None = None
198: 
199:     # ------------------------------------------------------------------
200:     # Public API (GUI thread only)
201:     # ------------------------------------------------------------------
202: 
203:     def history(self) -> tuple[JobRun, ...]:
204:         """The session-only history, oldest first, as immutable records."""
205:         return tuple(self._history)
206: 
207:     def registered_jobs(self) -> tuple[JobDefinition, ...]:
208:         """The fixed definitions this controller may run (test seam)."""
209:         return self._jobs
210: 
211:     def is_active(self) -> bool:
212:         """True while a run is active OR its thread cleanup is pending.
213: 
214:         The main window uses this to reject/defer closing until the
215:         bounded task finished and thread cleanup is confirmed.
216:         """
217:         return self._active_run_id is not None
218: 
219:     def active_run_id(self) -> uuid.UUID | None:
220:         return self._active_run_id
221: 
222:     def start_run(self, job_id: str | None = None) -> JobRun:
223:         """Explicit operator start; returns the fresh run record.
224: 
225:         At most one run is active: while a run is active (or its thread
226:         cleanup is pending) the request is rejected as BLOCKED — a
227:         record is created, but no worker starts and nothing is queued.
228:         After a terminal result the operator may start a new run
229:         explicitly; it receives a new run id and never mutates a prior
230:         record (section 3.4: no automatic retry).
231:         """
232:         definition = self._definition_for(job_id)
233:         if self._active_run_id is not None:
234:             return self._record_blocked(BLOCKED_ACTIVE_SUMMARY, definition)
235:         if definition is None:
236:             return self._record_blocked(BLOCKED_PRECONDITION_SUMMARY, None)
237:         run = self._create_record(definition, JobState.PREPARED, PREPARED_SUMMARY)
238:         # Mark the run active BEFORE launching: any further start — even
239:         # in the same event-loop turn — is rejected as BLOCKED, and the
240:         # window-close guard sees the active run immediately.
241:         self._active_run_id = run.run_id
242:         self._launch_worker(definition, run.run_id)
243:         return self._find_run(run.run_id) or run
244: 
245:     # ------------------------------------------------------------------
246:     # Record management (GUI thread)
247:     # ------------------------------------------------------------------
248: 
249:     def _definition_for(
250:         self, job_id: str | None
251:     ) -> JobDefinition | None:
252:         if job_id is None:
253:             # The production surface has exactly one registered job.
254:             if len(self._jobs) == 1:
255:                 return self._jobs[0]
256:             return None
257:         for definition in self._jobs:
258:             if definition.job_id == job_id:
259:                 return definition
260:         return None
261: 
262:     def _create_record(
263:         self, definition: JobDefinition, state: JobState, summary: str
264:     ) -> JobRun:
265:         now = current_local_timestamp()
266:         run = JobRun(
267:             run_id=uuid.uuid4(),
268:             job_id=definition.job_id if definition else "unknown",
269:             job_version=definition.version if definition else "unknown",
270:             state=state,
271:             created_at=now,
272:             started_at=None,
273:             finished_at=None,
274:             duration_seconds=None,
275:             result=None,
276:             summary=summary,
277:             error_detail="",
278:         )
279:         self._append(run)
280:         return run
281: 
282:     def _record_blocked(
283:         self, summary: str, definition: JobDefinition | None
284:     ) -> JobRun:
285:         now = current_local_timestamp()
286:         run = JobRun(
287:             run_id=uuid.uuid4(),
288:             job_id=definition.job_id if definition else "unknown",
289:             job_version=definition.version if definition else "unknown",
290:             state=JobState.BLOCKED,
291:             created_at=now,
292:             started_at=None,
293:             finished_at=now,
294:             duration_seconds=None,
295:             result=None,
296:             summary=summary,
297:             error_detail="",
298:         )
299:         self._append(run)
300:         return run
301: 
302:     def _append(self, run: JobRun) -> None:
303:         self._history.append(run)
304:         self._evict_if_over_cap()
305:         self.history_changed.emit()
306: 
307:     def _evict_if_over_cap(self) -> None:
308:         """Cap the history at 50 records, evicting the oldest TERMINAL
309:         record only — an active record is never evicted (section 5)."""
310:         while len(self._history) > MAX_HISTORY_RECORDS:
311:             for index, run in enumerate(self._history):
312:                 if (
313:                     run.state in TERMINAL_JOB_STATES
314:                     and run.run_id != self._active_run_id
315:                 ):
316:                     del self._history[index]
317:                     break
318:             else:
319:                 # Nothing terminal and not active is evictable; this can
320:                 # only happen with >50 simultaneously active runs, which
321:                 # the single-active-run rule makes impossible.
322:                 break
323: 
324:     def _replace(self, run_id: uuid.UUID, updated: JobRun) -> None:
325:         for index, run in enumerate(self._history):
326:             if run.run_id == run_id:
327:                 self._history[index] = updated
328:                 return
329: 
330:     def _find_run(self, run_id: uuid.UUID) -> JobRun | None:
331:         for run in self._history:
332:             if run.run_id == run_id:
333:                 return run
334:         return None
335: 
336:     def _elapsed(self) -> float | None:
337:         if self._monotonic_started is None:
338:             return None
339:         return max(0.0, time.monotonic() - self._monotonic_started)
340: 
341:     # ------------------------------------------------------------------
342:     # Worker launch and signal consumption (GUI thread)
343:     # ------------------------------------------------------------------
344: 
345:     def _launch_worker(
346:         self, definition: JobDefinition, run_id: uuid.UUID
347:     ) -> None:
348:         worker = _DiagnosticsWorker(definition, run_id)
349:         thread = QThread()
350:         worker.moveToThread(thread)
351:         thread.started.connect(worker.run)
352:         worker.started.connect(self._on_worker_started)
353:         worker.succeeded.connect(self._on_worker_succeeded)
354:         worker.failed.connect(self._on_worker_failed)
355:         # Review finding R1: the Qt-recommended worker cleanup pattern —
356:         # ``thread.finished`` fires INSIDE the worker thread, so this
357:         # direct connection schedules the worker's deferred deletion in
358:         # the worker thread's own lifecycle (processed by QThread's
359:         # finish cleanup before the thread ends). No cross-thread forced
360:         # deletion and no terminate() are involved.
361:         thread.finished.connect(worker.deleteLater)
362:         # Cleanup is connected to the REAL thread-finished signal; the
363:         # strong references below are kept until then (section 4).
364:         thread.finished.connect(self._on_thread_finished)
365:         self._worker = worker
366:         self._thread = thread
367:         thread.start()
368: 
369:     def _quit_worker_thread(self) -> None:
370:         """Ask the single worker thread's event loop to finish.
371: 
372:         A plain ``QThread`` runs an event loop; once the terminal
373:         outcome is known on the GUI thread, ``quit()`` makes
374:         ``QThread.finished`` fire deterministically — the real cleanup
375:         trigger of section 4. ``quit()`` is thread-safe and never
376:         terminates a running thread abruptly (``terminate()`` is not
377:         used anywhere in this codebase).
378:         """
379:         thread = self._thread
380:         if thread is not None:
381:             thread.quit()
382: 
383:     @Slot(str)
384:     def _on_worker_started(self, run_id_text: str) -> None:
385:         run = self._safe_find(run_id_text)
386:         if run is None or run.state is not JobState.PREPARED:
387:             return  # stale or duplicate lifecycle signal: ignore
388:         self._monotonic_started = time.monotonic()
389:         updated = transition_run(
390:             run,
391:             JobState.RUNNING,
392:             started_at=current_local_timestamp(),
393:             summary=RUNNING_SUMMARY,
394:         )
395:         self._replace(run.run_id, updated)
396:         self.history_changed.emit()
397: 
398:     @Slot(str, object)
399:     def _on_worker_succeeded(self, run_id_text: str, payload: object) -> None:
400:         run = self._safe_find(run_id_text)
401:         if run is None or run.state not in (JobState.PREPARED, JobState.RUNNING):
402:             # Duplicate or stale completion: terminal states are never
403:             # rewritten and a record can never flip back (section 3.3).
404:             # The first terminal outcome already asked the worker loop
405:             # to finish, so no quit is needed here.
406:             return
407:         now = current_local_timestamp()
408:         duration = self._elapsed()
409:         if run.state is JobState.RUNNING and validate_diagnostics_snapshot(payload):
410:             updated = transition_run(
411:                 run,
412:                 JobState.PASSED,
413:                 finished_at=now,
414:                 duration_seconds=duration,
415:                 result=payload,
416:                 summary=passed_result_summary(payload),  # type: ignore[arg-type]
417:             )
418:         else:
419:             # Lifecycle evidence incomplete (e.g. completion without a
420:             # confirmed start) or the output is malformed/missing:
421:             # INDETERMINATE, never PASSED (sections 2.3 and 4).
422:             updated = transition_run(
423:                 run,
424:                 JobState.INDETERMINATE,
425:                 started_at=run.started_at or now,
426:                 finished_at=now,
427:                 duration_seconds=duration,
428:                 summary=INDETERMINATE_SUMMARY,
429:             )
430:         self._replace(run.run_id, updated)
431:         self._quit_worker_thread()
432:         self.history_changed.emit()
433: 
434:     @Slot(str, str)
435:     def _on_worker_failed(self, run_id_text: str, error_class: str) -> None:
436:         run = self._safe_find(run_id_text)
437:         if run is None:
438:             return
439:         now = current_local_timestamp()
440:         if run.state is JobState.RUNNING:
441:             updated = transition_run(
442:                 run,
443:                 JobState.FAILED,
444:                 finished_at=now,
445:                 duration_seconds=self._elapsed(),
446:                 summary=FAILED_SUMMARY,
447:                 error_detail=error_class,
448:             )
449:         elif run.state is JobState.PREPARED:
450:             # Failure evidence without a confirmed start: the lifecycle
451:             # evidence is incomplete — INDETERMINATE, never FAILED
452:             # (section 3.3 allows FAILED only from RUNNING).
453:             updated = transition_run(
454:                 run,
455:                 JobState.INDETERMINATE,
456:                 finished_at=now,
457:                 duration_seconds=None,
458:                 summary=INDETERMINATE_SUMMARY,
459:             )
460:         else:
461:             # Stale or duplicate: terminal states are never rewritten.
462:             return
463:         self._replace(run.run_id, updated)
464:         self._quit_worker_thread()
465:         self.history_changed.emit()
466: 
467:     @Slot()
468:     def _on_thread_finished(self) -> None:
469:         """Real thread-finished cleanup (section 4).
470: 
471:         Releases the strong references, schedules the QThread for
472:         deletion on the GUI thread, converts a still-nonterminal run
473:         into INDETERMINATE (unexpected termination is never a success)
474:         and only then clears the active identity so the window may
475:         close.
476: 
477:         Review finding R1: the worker QObject is deliberately NOT
478:         deleted here. ``thread.finished`` is directly connected to
479:         ``worker.deleteLater`` in ``_launch_worker``, so the deferred
480:         deletion is processed inside the worker thread's own lifecycle
481:         (QThread's finish cleanup) — by the time this queued GUI-thread
482:         handler runs, the worker's C++ object may already be destroyed
483:         and touching it here would be unsafe. ``QThread.terminate()``
484:         and any forced or cross-thread deletion are never used; the
485:         safe QThread reference cleanup below is retained.
486:         """
487:         run_id = self._active_run_id
488:         elapsed = self._elapsed()
489:         thread = self._thread
490:         self._thread = None
491:         self._worker = None
492:         self._monotonic_started = None
493:         if thread is not None:
494:             thread.deleteLater()
495:         if run_id is not None:
496:             run = self._find_run(run_id)
497:             if run is not None and run.state not in TERMINAL_JOB_STATES:
498:                 updated = transition_run(
499:                     run,
500:                     JobState.INDETERMINATE,
501:                     started_at=run.started_at,
502:                     finished_at=current_local_timestamp(),
503:                     duration_seconds=elapsed if run.started_at is not None else None,
504:                     summary=INDETERMINATE_SUMMARY,
505:                 )
506:                 self._replace(run_id, updated)
507:             self._active_run_id = None
508:         self.history_changed.emit()
509: 
510:     def _safe_find(self, run_id_text: str) -> JobRun | None:
511:         try:
512:             run_id = uuid.UUID(run_id_text)
513:         except (ValueError, TypeError, AttributeError):
514:             return None
515:         return self._find_run(run_id)

**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\tests\\workbench\\test_job_controller.py"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\tests\workbench\test_job_controller.py, lines 1-707
1: """WB1-M03 AC-002..AC-009: JobController lifecycle, threading and history.
2: 
3: Standard-library ``unittest`` plus the real Qt threading primitives
4: (QThread + queued signals). The registered callable is injected through
5: the fixed test seam the Mission mandates (AC-003 "injected collector
6: call-count test"); production always uses the immutable
7: ``PRODUCTION_JOBS`` registry. Every run in these tests is an actual
8: explicit ``start_run`` — nothing auto-runs.
9: 
10: Every test class inherits ``ControllerTestCase``, whose tearDown settles
11: any active run and deletes the controllers, so no worker thread can
12: survive into the next test (or into interpreter shutdown).
13: """
14: 
15: from __future__ import annotations
16: 
17: import builtins
18: import inspect
19: import threading
20: import time
21: import unittest
22: import uuid
23: from datetime import datetime
24: 
25: from PySide6.QtCore import QCoreApplication
26: from PySide6.QtWidgets import QApplication
27: 
28: from quantforge_workbench.diagnostics import (
29:     CHECK_IDS,
30:     CheckResult,
31:     CheckStatus,
32:     DiagnosticsSnapshot,
33:     collect_diagnostics,
34: )
35: from quantforge_workbench.domain.job_models import (
36:     JobDefinition,
37:     JobExecutorKind,
38:     JobState,
39: )
40: from quantforge_workbench.domain.job_registry import (
41:     PRODUCTION_JOBS,
42:     get_job,
43:     get_production_job,
44: )
45: from quantforge_workbench.job_controller import (
46:     BLOCKED_ACTIVE_SUMMARY,
47:     BLOCKED_PRECONDITION_SUMMARY,
48:     FAILED_SUMMARY,
49:     INDETERMINATE_SUMMARY,
50:     MAX_HISTORY_RECORDS,
51:     JobController,
52:     passed_result_summary,
53:     validate_diagnostics_snapshot,
54: )
55: from quantforge_workbench.job_controller import _DiagnosticsWorker
56: 
57: _QT_APPLICATION: QApplication | None = None
58: 
59: 
60: def setUpModule() -> None:
61:     global _QT_APPLICATION
62:     _QT_APPLICATION = QApplication.instance() or QApplication([])
63: 
64: 
65: def tearDownModule() -> None:
66:     global _QT_APPLICATION
67:     _QT_APPLICATION = None
68: 
69: 
70: #: A fixed timezone-aware timestamp for synthetic snapshots.
71: FIXED_MOMENT = datetime(2026, 12, 4, 12, 0, 0).astimezone()
72: ALL_PASS = (CheckStatus.PASS,) * 5
73: 
74: 
75: def make_snapshot(
76:     statuses: tuple[CheckStatus, ...] = ALL_PASS,
77: ) -> DiagnosticsSnapshot:
78:     """A structurally valid snapshot over the five canonical checks."""
79:     checks = tuple(
80:         CheckResult(check_id, f"Label for {check_id}", status, f"Evidence {check_id}")
81:         for check_id, status in zip(CHECK_IDS, statuses)
82:     )
83:     return DiagnosticsSnapshot(checks, FIXED_MOMENT)
84: 
85: 
86: def make_job(callable_, job_id: str = "test.injected_job") -> JobDefinition:
87:     """A fixed test definition wrapping an injected callable (test seam)."""
88:     return JobDefinition(
89:         job_id=job_id,
90:         version="0.0.1",
91:         title="Injected test task",
92:         executor_kind=JobExecutorKind.IN_PROCESS_DIAGNOSTICS,
93:         callable=callable_,
94:         output_type_name="DiagnosticsSnapshot",
95:     )
96: 
97: 
98: def settle(controller: JobController, timeout: float = 10.0) -> bool:
99:     """Pump the GUI-thread event loop until the run settles (cleanup done)."""
100:     deadline = time.monotonic() + timeout
101:     while controller.is_active() and time.monotonic() < deadline:
102:         QCoreApplication.processEvents()
103:         time.sleep(0.002)
104:     QCoreApplication.processEvents()
105:     return not controller.is_active()
106: 
107: 
108: def wait_until(predicate, timeout: float = 5.0) -> None:
109:     """Pump events until ``predicate()`` is true (or time out -> failure)."""
110:     deadline = time.monotonic() + timeout
111:     while not predicate() and time.monotonic() < deadline:
112:         QCoreApplication.processEvents()
113:         time.sleep(0.002)
114: 
115: 
116: def pump(times: int = 3) -> None:
117:     """Drain the GUI-thread event loop a few extra times."""
118:     for _ in range(times):
119:         QCoreApplication.processEvents()
120: 
121: 
122: class ControllerTestCase(unittest.TestCase):
123:     """Base class: tracks controllers and guarantees clean teardown."""
124: 
125:     def setUp(self) -> None:
126:         self.controllers: list[JobController] = []
127: 
128:     def tearDown(self) -> None:
129:         for controller in self.controllers:
130:             settle(controller, timeout=5.0)
131:             controller.deleteLater()
132:         QCoreApplication.processEvents()
133: 
134:     def track(self, controller: JobController) -> JobController:
135:         self.controllers.append(controller)
136:         return controller
137: 
138: 
139: class RegistryTests(ControllerTestCase):
140:     """AC-002: the production registry is fixed and exactly one job."""
141: 
142:     def test_production_registry_has_exactly_the_approved_job(self) -> None:
143:         self.assertEqual(len(PRODUCTION_JOBS), 1)
144:         job = get_production_job()
145:         self.assertEqual(job.job_id, "workbench.runtime_diagnostics")
146:         self.assertEqual(job.version, "1.0.0")
147:         self.assertEqual(job.title, "Local Runtime Diagnostics")
148:         self.assertEqual(job.executor_kind, JobExecutorKind.IN_PROCESS_DIAGNOSTICS)
149:         self.assertEqual(job.output_type_name, "DiagnosticsSnapshot")
150: 
151:     def test_callable_is_the_accepted_m02_collector_itself(self) -> None:
152:         # The fixed registered callable IS the existing collector function
153:         # object — never a path, never looked up dynamically.
154:         self.assertIs(get_production_job().callable, collect_diagnostics)
155: 
156:     def test_production_job_declares_no_extended_capabilities(self) -> None:
157:         job = get_production_job()
158:         self.assertFalse(job.network_capability)
159:         self.assertFalse(job.mt5_broker_capability)
160:         self.assertFalse(job.filesystem_write_capability)
161:         self.assertFalse(job.subprocess_shell_capability)
162: 
163:     def test_registry_lookup_and_immutability(self) -> None:
164:         self.assertIs(
165:             get_job("workbench.runtime_diagnostics"), get_production_job()
166:         )
167:         self.assertIsNone(get_job("nonexistent.job"))
168:         with self.assertRaises(TypeError):
169:             PRODUCTION_JOBS[0] = get_production_job()  # type: ignore[index]
170: 
171:     def test_controller_defaults_to_the_production_registry(self) -> None:
172:         controller = self.track(JobController())
173:         self.assertEqual(controller.registered_jobs(), PRODUCTION_JOBS)
174: 
175: 
176: class ExplicitRunTests(ControllerTestCase):
177:     """AC-003: an explicit run invokes the collector exactly once."""
178: 
179:     def test_no_run_at_construction(self) -> None:
180:         controller = self.track(JobController())
181:         self.assertEqual(controller.history(), ())
182:         self.assertFalse(controller.is_active())
183: 
184:     def test_injected_collector_runs_exactly_once_and_returns_a_snapshot(self) -> None:
185:         calls = []
186: 
187:         def counting_callable() -> DiagnosticsSnapshot:
188:             calls.append(threading.current_thread())
189:             return make_snapshot()
190: 
191:         controller = self.track(
192:             JobController(jobs=(make_job(counting_callable),))
193:         )
194:         run = controller.start_run()
195:         self.assertIs(run.state, JobState.PREPARED)
196:         self.assertTrue(settle(controller))
197:         self.assertEqual(len(calls), 1)
198:         history = controller.history()
199:         self.assertEqual(len(history), 1)
200:         record = history[0]
201:         self.assertIs(record.state, JobState.PASSED)
202:         self.assertIsInstance(record.result, DiagnosticsSnapshot)
203:         self.assertEqual(record.error_detail, "")
204:         self.assertIsNotNone(record.duration_seconds)
205:         self.assertGreaterEqual(record.duration_seconds, 0.0)
206:         self.assertEqual(record.job_id, "test.injected_job")
207:         self.assertEqual(record.job_version, "0.0.1")
208: 
209:     def test_real_collector_integration_run(self) -> None:
210:         # Production definition: the real M02 collector, exactly once.
211:         controller = self.track(JobController())
212:         controller.start_run()
213:         self.assertTrue(settle(controller))
214:         record = controller.history()[0]
215:         self.assertIs(record.state, JobState.PASSED)
216:         self.assertIsInstance(record.result, DiagnosticsSnapshot)
217:         self.assertEqual(
218:             tuple(check.check_id for check in record.result.checks), CHECK_IDS
219:         )
220: 
221:     def test_timestamps_are_aware_and_ordered(self) -> None:
222:         controller = self.track(
223:             JobController(jobs=(make_job(lambda: make_snapshot()),))
224:         )
225:         controller.start_run()
226:         self.assertTrue(settle(controller))
227:         record = controller.history()[0]
228:         for moment in (record.created_at, record.started_at, record.finished_at):
229:             self.assertIsInstance(moment, datetime)
230:             self.assertIsNotNone(moment.tzinfo)
231:         self.assertLessEqual(record.created_at, record.started_at)  # type: ignore[arg-type]
232:         self.assertLessEqual(record.started_at, record.finished_at)  # type: ignore[arg-type]
233: 
234:     def test_duration_uses_a_monotonic_clock(self) -> None:
235:         def slow_call() -> DiagnosticsSnapshot:
236:             time.sleep(0.02)
237:             return make_snapshot()
238: 
239:         controller = self.track(JobController(jobs=(make_job(slow_call),)))
240:         controller.start_run()
241:         self.assertTrue(settle(controller))
242:         duration = controller.history()[0].duration_seconds
243:         self.assertGreaterEqual(duration, 0.01)
244: 
245:     def test_new_run_gets_a_new_id_and_never_mutates_a_prior_record(self) -> None:
246:         controller = self.track(
247:             JobController(jobs=(make_job(lambda: make_snapshot()),))
248:         )
249:         first = controller.start_run()
250:         self.assertTrue(settle(controller))
251:         first_snapshot = controller.history()[0]
252:         second = controller.start_run()
253:         self.assertTrue(settle(controller))
254:         self.assertNotEqual(first.run_id, second.run_id)
255:         history = controller.history()
256:         self.assertEqual(len(history), 2)
257:         # The prior record is untouched: same identity, same terminal state.
258:         self.assertEqual(history[0], first_snapshot)
259:         self.assertIs(history[1].state, JobState.PASSED)
260: 
261: 
262: class HealthVersusJobStateTests(ControllerTestCase):
263:     """AC-005: Job PASSED is distinct from Runtime Health."""
264: 
265:     def test_every_runtime_health_outcome_is_still_a_passed_job(self) -> None:
266:         cases = (
267:             (ALL_PASS, "HEALTHY", "PASS: 5"),
268:             (
269:                 (CheckStatus.PASS, CheckStatus.UNKNOWN, CheckStatus.PASS,
270:                  CheckStatus.PASS, CheckStatus.PASS),
271:                 "DEGRADED",
272:                 "UNKNOWN: 1",
273:             ),
274:             (
275:                 (CheckStatus.PASS, CheckStatus.PASS, CheckStatus.FAIL,
276:                  CheckStatus.PASS, CheckStatus.PASS),
277:                 "NOT READY",
278:                 "FAIL: 1",
279:             ),
280:         )
281:         for statuses, health_display, count_text in cases:
282:             with self.subTest(health=health_display):
283:                 snapshot = make_snapshot(statuses)
284:                 controller = self.track(
285:                     JobController(jobs=(make_job(lambda s=snapshot: s),))
286:                 )
287:                 controller.start_run()
288:                 self.assertTrue(settle(controller))
289:                 record = controller.history()[0]
290:                 self.assertIs(record.state, JobState.PASSED)
291:                 self.assertIn(f"Runtime Health: {health_display}", record.summary)
292:                 self.assertIn(count_text, record.summary)
293:                 # The health value is the diagnostics result, unchanged.
294:                 self.assertIn(
295:                     health_display,
296:                     passed_result_summary(record.result),  # type: ignore[arg-type]
297:                 )
298: 
299: 
300: class ThreadOwnershipTests(ControllerTestCase):
301:     """AC-006: the worker runs off the GUI thread; updates land on it."""
302: 
303:     def test_worker_executes_outside_the_gui_thread(self) -> None:
304:         seen: dict = {}
305: 
306:         def probe() -> DiagnosticsSnapshot:
307:             seen["thread"] = threading.current_thread()
308:             return make_snapshot()
309: 
310:         controller = self.track(JobController(jobs=(make_job(probe),)))
311:         controller.start_run()
312:         self.assertTrue(settle(controller))
313:         self.assertIn("thread", seen)
314:         self.assertIsNot(seen["thread"], threading.main_thread())
315: 
316:     def test_history_updates_are_delivered_on_the_gui_thread(self) -> None:
317:         threads: list = []
318:         controller = self.track(
319:             JobController(jobs=(make_job(lambda: make_snapshot()),))
320:         )
321:         controller.history_changed.connect(
322:             lambda: threads.append(threading.current_thread())
323:         )
324:         controller.start_run()
325:         self.assertTrue(settle(controller))
326:         self.assertTrue(threads)
327:         for thread in threads:
328:             self.assertIs(thread, threading.main_thread())
329: 
330:     def test_worker_receives_no_ui_object(self) -> None:
331:         # The worker constructor takes only the fixed definition, the run
332:         # identity and an optional parent; a structural check pins that
333:         # contract (no widget, page, window or history reference).
334:         parameters = list(inspect.signature(_DiagnosticsWorker.__init__).parameters)
335:         self.assertEqual(parameters, ["self", "definition", "run_id", "parent"])
336: 
337: 
338: class WorkerLifecycleCleanupTests(ControllerTestCase):
339:     """R1 regression: worker QObject destruction via the Qt-recommended
340:     ``thread.finished -> worker.deleteLater`` pattern (review finding
341:     QF-ARENA-REVIEW-WB1-M03-R1).
342: 
343:     Evidence standard from the finding: actual QObject destruction is
344:     verified through the Qt ``destroyed`` signal AND ``shiboken6.isValid``
345:     (real C++ object lifetime) — never merely by checking that the
346:     controller's Python reference became ``None``. The pre-R1 pattern
347:     (late ``worker.deleteLater()`` from the GUI thread after the worker
348:     thread had died) empirically leaked the worker: its deferred deletion
349:     was never processed, so ``isValid`` stayed True and ``destroyed``
350:     never fired — both assertions below would fail on that pattern.
351:     """
352: 
353:     def test_worker_destroyed_after_thread_finished_not_during_run(self) -> None:
354:         from shiboken6 import isValid
355: 
356:         gate = threading.Event()
357: 
358:         def blocking() -> DiagnosticsSnapshot:
359:             gate.wait(5.0)
360:             return make_snapshot()
361: 
362:         controller = self.track(JobController(jobs=(make_job(blocking),)))
363:         controller.start_run()
364:         # Wait until the worker confirmed (PREPARED -> RUNNING), so the
365:         # "still running" assertions below are about a live worker.
366:         wait_until(lambda: controller.history()[0].state is JobState.RUNNING)
367:         worker = controller._worker
368:         thread = controller._thread
369:         self.assertIsNotNone(worker)
370:         self.assertIsNotNone(thread)
371:         destroyed: list = []
372:         worker.destroyed.connect(lambda *_: destroyed.append(1))
373: 
374:         # While the task is still running: the worker must be ALIVE and
375:         # the controller must retain both strong references.
376:         self.assertTrue(controller.is_active())
377:         self.assertIs(controller._worker, worker)
378:         self.assertIs(controller._thread, thread)
379:         self.assertTrue(isValid(worker))
380:         self.assertEqual(destroyed, [])
381: 
382:         gate.set()
383:         self.assertTrue(settle(controller))
384:         pump(3)
385: 
386:         # After the real thread-finished cleanup: destroyed through the
387:         # Qt signal exactly once, the C++ object is gone, the controller
388:         # released its references and became inactive, and the run is
389:         # truthfully terminal (PASSED).
390:         self.assertEqual(len(destroyed), 1)
391:         self.assertFalse(isValid(worker))
392:         self.assertIsNone(controller._worker)
393:         self.assertIsNone(controller._thread)
394:         self.assertFalse(controller.is_active())
395:         self.assertIs(controller.history()[0].state, JobState.PASSED)
396: 
397:     def test_repeated_runs_leave_no_obsolete_worker_qobjects(self) -> None:
398:         from shiboken6 import isValid
399: 
400:         controller = self.track(
401:             JobController(jobs=(make_job(lambda: make_snapshot()),))
402:         )
403:         workers: list = []
404:         for _ in range(5):
405:             controller.start_run()
406:             worker = controller._worker
407:             self.assertIsNotNone(worker)
408:             self.assertTrue(settle(controller))
409:             pump(3)
410:             # Every previously captured worker must already be destroyed
411:             # by the time this assertion runs — obsolete worker QObjects
412:             # never accumulate across runs.
413:             for previous in workers:
414:                 self.assertFalse(isValid(previous))
415:             workers.append(worker)
416:         for worker in workers:
417:             self.assertFalse(isValid(worker))
418:         self.assertIsNone(controller._worker)
419:         self.assertIsNone(controller._thread)
420:         self.assertFalse(controller.is_active())
421:         self.assertEqual(len(controller.history()), 5)
422: 
423: 
424: class SingleActiveRunTests(ControllerTestCase):
425:     """AC-007: at most one active run; a second start is BLOCKED, never queued."""
426: 
427:     def test_second_concurrent_start_is_blocked_and_never_invokes(self) -> None:
428:         gate = threading.Event()
429:         calls = []
430: 
431:         def blocking_callable() -> DiagnosticsSnapshot:
432:             calls.append(1)
433:             gate.wait(5.0)
434:             return make_snapshot()
435: 
436:         controller = self.track(JobController(jobs=(make_job(blocking_callable),)))
437:         first = controller.start_run()
438:         self.assertTrue(controller.is_active())
439:         # Wait until the worker really invoked the callable, so the
440:         # second start is rejected against a demonstrably running worker.
441:         wait_until(lambda: len(calls) == 1)
442:         self.assertEqual(len(calls), 1)
443:         second = controller.start_run()
444:         self.assertIs(second.state, JobState.BLOCKED)
445:         self.assertEqual(second.summary, BLOCKED_ACTIVE_SUMMARY)
446:         self.assertEqual(len(calls), 1)  # the blocked start invoked nothing
447:         # Exactly one worker thread exists for the one active run.
448:         self.assertIsNotNone(controller._thread)
449:         gate.set()
450:         self.assertTrue(settle(controller))
451:         history = controller.history()
452:         self.assertEqual(len(history), 2)
453:         self.assertIs(history[0].state, JobState.PASSED)
454:         self.assertIs(history[0].run_id, first.run_id)
455:         self.assertIs(history[1].state, JobState.BLOCKED)
456: 
457:     def test_start_after_settlement_runs_again(self) -> None:
458:         calls = []
459: 
460:         def counting() -> DiagnosticsSnapshot:
461:             calls.append(1)
462:             return make_snapshot()
463: 
464:         controller = self.track(JobController(jobs=(make_job(counting),)))
465:         controller.start_run()
466:         self.assertTrue(settle(controller))
467:         controller.start_run()
468:         self.assertTrue(settle(controller))
469:         self.assertEqual(len(calls), 2)
470: 
471:     def test_blocked_precondition_record_without_jobs(self) -> None:
472:         controller = self.track(JobController(jobs=()))
473:         record = controller.start_run()
474:         self.assertIs(record.state, JobState.BLOCKED)
475:         self.assertEqual(record.summary, BLOCKED_PRECONDITION_SUMMARY)
476:         self.assertIsNone(controller._thread)
477:         self.assertFalse(controller.is_active())
478: 
479:     def test_unknown_job_id_is_blocked_not_dynamically_loaded(self) -> None:
480:         controller = self.track(JobController())
481:         record = controller.start_run(job_id="nonexistent.job")
482:         self.assertIs(record.state, JobState.BLOCKED)
483:         self.assertEqual(record.summary, BLOCKED_PRECONDITION_SUMMARY)
484:         self.assertIsNone(controller._thread)
485: 
486: 
487: class NegativeEvidenceTests(ControllerTestCase):
488:     """AC-008: exceptions and malformed results can never become PASSED."""
489: 
490:     def test_execution_exception_is_failed_with_class_name_only(self) -> None:
491:         def raiser() -> DiagnosticsSnapshot:
492:             raise RuntimeError("host-secret-message-must-not-leak")
493: 
494:         controller = self.track(JobController(jobs=(make_job(raiser),)))
495:         controller.start_run()
496:         self.assertTrue(settle(controller))
497:         record = controller.history()[0]
498:         self.assertIs(record.state, JobState.FAILED)
499:         self.assertEqual(record.error_detail, "RuntimeError")
500:         self.assertEqual(record.summary, FAILED_SUMMARY)
501:         self.assertIsNone(record.result)
502:         # No message, traceback, hostname or personal data in the record.
503:         rendered = repr(record)
504:         self.assertNotIn("host-secret-message-must-not-leak", rendered)
505:         self.assertNotIn("Traceback", rendered)
506: 
507:     def test_malformed_or_missing_results_are_indeterminate(self) -> None:
508:         four_checks = tuple(
509:             CheckResult(check_id, "L", CheckStatus.PASS, "E")
510:             for check_id in CHECK_IDS[:4]
511:         )
512:         wrong_order = tuple(
513:             CheckResult(check_id, "L", CheckStatus.PASS, "E")
514:             for check_id in reversed(CHECK_IDS)
515:         )
516:         empty_detail = tuple(
517:             CheckResult(
518:                 check_id,
519:                 "L",
520:                 CheckStatus.PASS,
521:                 "" if check_id == CHECK_IDS[2] else "E",
522:             )
523:             for check_id in CHECK_IDS
524:         )
525:         naive_moment = DiagnosticsSnapshot(
526:             tuple(
527:                 CheckResult(check_id, "L", CheckStatus.PASS, "E")
528:                 for check_id in CHECK_IDS
529:             ),
530:             datetime(2026, 12, 4, 12, 0, 0),
531:         )
532:         malformed_payloads = {
533:             "int payload": 42,
534:             "None payload": None,
535:             "dict payload": {"checks": ()},
536:             "string payload": "PASSED",
537:             "snapshot with four checks": DiagnosticsSnapshot(
538:                 four_checks, FIXED_MOMENT
539:             ),
540:             "snapshot with wrong order": DiagnosticsSnapshot(
541:                 wrong_order, FIXED_MOMENT
542:             ),
543:             "snapshot with empty detail": DiagnosticsSnapshot(
544:                 empty_detail, FIXED_MOMENT
545:             ),
546:             "snapshot with naive timestamp": naive_moment,
547:         }
548:         for label, payload in malformed_payloads.items():
549:             with self.subTest(case=label):
550:                 controller = self.track(
551:                     JobController(jobs=(make_job(lambda p=payload: p),))
552:                 )
553:                 controller.start_run()
554:                 self.assertTrue(settle(controller))
555:                 record = controller.history()[0]
556:                 self.assertIs(record.state, JobState.INDETERMINATE)
557:                 self.assertEqual(record.summary, INDETERMINATE_SUMMARY)
558:                 self.assertIsNone(record.result)
559: 
560:     def test_duplicate_completion_cannot_rewrite_a_terminal_state(self) -> None:
561:         snapshot = make_snapshot()
562:         controller = self.track(
563:             JobController(jobs=(make_job(lambda: snapshot),))
564:         )
565:         controller.start_run()
566:         self.assertTrue(settle(controller))
567:         record = controller.history()[0]
568:         self.assertIs(record.state, JobState.PASSED)
569:         before = len(controller.history())
570:         # A duplicate/stale completion signal must change nothing.
571:         controller._on_worker_succeeded(str(record.run_id), snapshot)
572:         controller._on_worker_succeeded(str(record.run_id), 42)
573:         controller._on_worker_failed(str(record.run_id), "RuntimeError")
574:         self.assertEqual(len(controller.history()), before)
575:         self.assertIs(controller.history()[0].state, JobState.PASSED)
576: 
577:     def test_malformed_signal_identities_are_ignored_without_crash(self) -> None:
578:         controller = self.track(JobController())
579:         controller._on_worker_started("not-a-uuid")
580:         controller._on_worker_started("")
581:         controller._on_worker_succeeded(str(uuid.uuid4()), make_snapshot())
582:         controller._on_worker_failed(str(uuid.uuid4()), "RuntimeError")
583:         self.assertEqual(controller.history(), ())
584: 
585:     def test_unexpected_termination_is_indeterminate_never_success(self) -> None:
586:         # White-box but safe: no real thread is involved — the handler is
587:         # exercised on a manually prepared active PREPARED record, the
588:         # exact state a worker that died before its signals would leave.
589:         controller = self.track(JobController())
590:         definition = get_production_job()
591:         run = controller._create_record(
592:             definition, JobState.PREPARED, "prepared"
593:         )
594:         controller._active_run_id = run.run_id
595:         controller._on_thread_finished()
596:         record = controller.history()[0]
597:         self.assertIs(record.state, JobState.INDETERMINATE)
598:         self.assertFalse(controller.is_active())
599: 
600:     def test_cleanup_releases_thread_and_worker_references(self) -> None:
601:         controller = self.track(
602:             JobController(jobs=(make_job(lambda: make_snapshot()),))
603:         )
604:         controller.start_run()
605:         self.assertIsNotNone(controller._thread)
606:         self.assertTrue(settle(controller))
607:         self.assertIsNone(controller._thread)
608:         self.assertIsNone(controller._worker)
609:         self.assertFalse(controller.is_active())
610: 
611: 
612: class HistoryCapTests(ControllerTestCase):
613:     """AC-009: capped at 50 terminal records; memory-only; never evicts active."""
614: 
615:     def _run_n(self, controller: JobController, count: int) -> list:
616:         run_ids = []
617:         for _ in range(count):
618:             run = controller.start_run()
619:             self.assertTrue(settle(controller))
620:             run_ids.append(run.run_id)
621:         return run_ids
622: 
623:     def test_history_is_capped_at_fifty_and_evicts_oldest_terminal(self) -> None:
624:         controller = self.track(
625:             JobController(jobs=(make_job(lambda: make_snapshot()),))
626:         )
627:         run_ids = self._run_n(controller, MAX_HISTORY_RECORDS + 5)
628:         history = controller.history()
629:         self.assertEqual(len(history), MAX_HISTORY_RECORDS)
630:         # All 50 survivors are terminal (the cap only evicts terminals).
631:         for record in history:
632:             self.assertIn(
633:                 record.state,
634:                 (JobState.PASSED, JobState.FAILED, JobState.BLOCKED,
635:                  JobState.INDETERMINATE),
636:             )
637:         history_ids = {record.run_id for record in history}
638:         # The five oldest runs were evicted; the newest fifty are kept.
639:         self.assertFalse(set(run_ids[:5]) & history_ids)
640:         self.assertTrue(set(run_ids[5:]) <= history_ids)
641: 
642:     def test_an_active_record_is_never_evicted(self) -> None:
643:         gate = threading.Event()
644:         state = {"n": 0}
645: 
646:         def mixed() -> DiagnosticsSnapshot:
647:             # The first 50 calls answer instantly; call 51 (the active
648:             # run that crosses the cap) blocks until the test releases it.
649:             state["n"] += 1
650:             if state["n"] > MAX_HISTORY_RECORDS:
651:                 gate.wait(5.0)
652:             return make_snapshot()
653: 
654:         controller = self.track(JobController(jobs=(make_job(mixed),)))
655:         self._run_n(controller, MAX_HISTORY_RECORDS)
656:         self.assertEqual(len(controller.history()), MAX_HISTORY_RECORDS)
657:         # Starting the active run appends record #51: the eviction must
658:         # remove the oldest TERMINAL record, never the active one.
659:         active = controller.start_run()
660:         self.assertTrue(controller.is_active())
661:         history = controller.history()
662:         self.assertEqual(len(history), MAX_HISTORY_RECORDS)
663:         self.assertIn(active.run_id, {record.run_id for record in history})
664:         gate.set()
665:         self.assertTrue(settle(controller))
666:         self.assertEqual(len(controller.history()), MAX_HISTORY_RECORDS)
667: 
668:     def test_restart_begins_empty_and_nothing_is_persisted(self) -> None:
669:         opens: list = []
670:         real_open = builtins.open
671: 
672:         def guarded_open(*args, **kwargs):
673:             opens.append(args)
674:             return real_open(*args, **kwargs)
675: 
676:         builtins.open = guarded_open  # type: ignore[assignment]
677:         try:
678:             controller = self.track(
679:                 JobController(jobs=(make_job(lambda: make_snapshot()),))
680:             )
681:             self._run_n(controller, 3)
682:         finally:
683:             builtins.open = real_open  # type: ignore[assignment]
684:         self.assertEqual(len(controller.history()), 3)
685:         self.assertEqual(opens, [])  # zero file opens during real runs
686:         # A "restart" (a fresh controller) begins empty — history lives
687:         # only for the process lifetime; nothing is stored anywhere.
688:         fresh = self.track(JobController())
689:         self.assertEqual(fresh.history(), ())
690: 
691: 
692: class SnapshotValidationTests(ControllerTestCase):
693:     """The structural validator behind PASSED/INDETERMINATE (section 2.3)."""
694: 
695:     def test_validator_accepts_only_valid_canonical_snapshots(self) -> None:
696:         self.assertTrue(validate_diagnostics_snapshot(make_snapshot()))
697:         self.assertFalse(validate_diagnostics_snapshot(None))
698:         self.assertFalse(validate_diagnostics_snapshot(object()))
699:         # A structurally valid snapshot whose health is NOT READY still
700:         # validates: the job is PASSED while the health result stands.
701:         self.assertTrue(
702:             validate_diagnostics_snapshot(make_snapshot((CheckStatus.FAIL,) * 5))
703:         )
704: 
705: 
706: if __name__ == "__main__":
707:     unittest.main()

---

## Assistant

_Thinking:_

Now I need job_models.py for the transition matrix, main_window close guard, job_center_page notice, pyproject dependency. Also need to check path presence/absence for the 26 paths.

Let me read those.

Now the M03 domain contract, close guard, UI notice, and dependency manifest.



**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\src\\quantforge_workbench\\domain\\job_models.py"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\domain\job_models.py, lines 1-278
1: """Typed, immutable job domain models for the Workbench Job Center.
2: 
3: Mission WB1-M03 sections 3.1-3.4: one fixed, immutable job-definition
4: contract and one typed, immutable run-record contract with a small,
5: truthful production lifecycle. Standard library only — no Qt, no I/O,
6: no dynamic module loading, no user-defined callable acceptance at this
7: layer (the fixed production registry in ``job_registry`` supplies the
8: single approved definition).
9: 
10: Design rules enforced here:
11: 
12: * records are frozen dataclasses; a lifecycle change produces a NEW
13:   record and never mutates a prior one;
14: * timestamps are timezone-aware local datetimes; durations come from a
15:   monotonic clock;
16: * the lifecycle is intentionally tiny (PREPARED, RUNNING, PASSED,
17:   FAILED, BLOCKED, INDETERMINATE); terminal states are final and can
18:   never be rewritten;
19: * visible records carry no exception messages, stack traces, hostnames,
20:   usernames, personal paths, environment values or secrets — a safe
21:   error identifies the exception class only.
22: """
23: 
24: from __future__ import annotations
25: 
26: import enum
27: import uuid
28: from dataclasses import dataclass, replace
29: from datetime import datetime
30: from typing import Any, Callable, Final
31: 
32: 
33: class JobStateError(ValueError):
34:     """Raised for invalid job records or illegal lifecycle transitions."""
35: 
36: 
37: class JobExecutorKind(enum.Enum):
38:     """The fixed set of executor kinds the production registry accepts.
39: 
40:     ``IN_PROCESS_DIAGNOSTICS`` is the only kind in Mission WB1-M03: the
41:     registered callable runs in-process inside one dedicated Qt worker
42:     thread. No subprocess, shell, network, script or scheduler kind
43:     exists or may be added without a revised contract.
44:     """
45: 
46:     IN_PROCESS_DIAGNOSTICS = "IN_PROCESS_DIAGNOSTICS"
47: 
48: 
49: class JobState(enum.Enum):
50:     """The production v1 lifecycle (Mission WB1-M03 section 3.3).
51: 
52:     ``CANCELLED`` and ``TIMED_OUT`` are deliberately NOT claimed: the
53:     only production task is short, local and bounded, with no user
54:     cancellation action and no timeout control in this Mission.
55:     """
56: 
57:     PREPARED = "PREPARED"
58:     RUNNING = "RUNNING"
59:     PASSED = "PASSED"
60:     FAILED = "FAILED"
61:     BLOCKED = "BLOCKED"
62:     INDETERMINATE = "INDETERMINATE"
63: 
64: 
65: #: States in which a run may still be active (never evicted from history).
66: ACTIVE_JOB_STATES: Final[tuple[JobState, ...]] = (
67:     JobState.PREPARED,
68:     JobState.RUNNING,
69: )
70: 
71: #: Terminal states: final, never rewritten, eligible for eviction.
72: TERMINAL_JOB_STATES: Final[tuple[JobState, ...]] = (
73:     JobState.PASSED,
74:     JobState.FAILED,
75:     JobState.BLOCKED,
76:     JobState.INDETERMINATE,
77: )
78: 
79: #: The one-way transition table (Mission WB1-M03 section 3.3). Any
80: #: transition not listed here — including any rewrite of a terminal
81: #: state — is rejected with :class:`JobStateError`.
82: ALLOWED_TRANSITIONS: Final[dict[JobState, tuple[JobState, ...]]] = {
83:     JobState.PREPARED: (JobState.RUNNING, JobState.INDETERMINATE),
84:     JobState.RUNNING: (
85:         JobState.PASSED,
86:         JobState.FAILED,
87:         JobState.INDETERMINATE,
88:     ),
89:     JobState.PASSED: (),
90:     JobState.FAILED: (),
91:     JobState.BLOCKED: (),
92:     JobState.INDETERMINATE: (),
93: }
94: 
95: 
96: def _require_nonempty_text(value: object, field_name: str) -> None:
97:     if not isinstance(value, str) or not value:
98:         raise JobStateError(f"{field_name} must be a nonempty string")
99: 
100: 
101: def _require_aware_datetime(value: object, field_name: str) -> None:
102:     if (
103:         not isinstance(value, datetime)
104:         or value.tzinfo is None
105:         or value.utcoffset() is None
106:     ):
107:         raise JobStateError(f"{field_name} must be a timezone-aware datetime")
108: 
109: 
110: @dataclass(frozen=True)
111: class JobDefinition:
112:     """One immutable, fixed production job definition (section 3.1).
113: 
114:     ``callable`` is the already-imported, fixed registered callable —
115:     never a module path, script text, shell command or dynamically
116:     loaded symbol. The four capability flags document (and tests
117:     enforce) that the production job has no network, broker,
118:     filesystem-write or subprocess/shell capability.
119:     """
120: 
121:     job_id: str
122:     version: str
123:     title: str
124:     executor_kind: JobExecutorKind
125:     callable: Callable[[], Any]
126:     output_type_name: str
127:     network_capability: bool = False
128:     mt5_broker_capability: bool = False
129:     filesystem_write_capability: bool = False
130:     subprocess_shell_capability: bool = False
131: 
132:     def __post_init__(self) -> None:
133:         _require_nonempty_text(self.job_id, "job_id")
134:         _require_nonempty_text(self.version, "version")
135:         _require_nonempty_text(self.title, "title")
136:         if not isinstance(self.executor_kind, JobExecutorKind):
137:             raise JobStateError("executor_kind must be a JobExecutorKind")
138:         if not callable(self.callable):
139:             raise JobStateError("callable must be callable")
140:         _require_nonempty_text(self.output_type_name, "output_type_name")
141:         for flag in (
142:             "network_capability",
143:             "mt5_broker_capability",
144:             "filesystem_write_capability",
145:             "subprocess_shell_capability",
146:         ):
147:             if not isinstance(getattr(self, flag), bool):
148:                 raise JobStateError(f"{flag} must be a bool")
149: 
150: 
151: @dataclass(frozen=True)
152: class JobRun:
153:     """One immutable record of one explicit run (section 3.2).
154: 
155:     ``result`` carries the typed diagnostics output only for a PASSED
156:     run (a structurally valid snapshot); ``error_detail`` carries the
157:     exception CLASS NAME only — never a message, traceback, hostname,
158:     username, personal path, environment value or secret.
159:     """
160: 
161:     run_id: uuid.UUID
162:     job_id: str
163:     job_version: str
164:     state: JobState
165:     created_at: datetime
166:     started_at: datetime | None
167:     finished_at: datetime | None
168:     duration_seconds: float | None
169:     result: Any | None
170:     summary: str
171:     error_detail: str
172: 
173:     def __post_init__(self) -> None:
174:         if not isinstance(self.run_id, uuid.UUID):
175:             raise JobStateError("run_id must be a uuid.UUID")
176:         _require_nonempty_text(self.job_id, "job_id")
177:         _require_nonempty_text(self.job_version, "job_version")
178:         if not isinstance(self.state, JobState):
179:             raise JobStateError("state must be a JobState")
180:         _require_aware_datetime(self.created_at, "created_at")
181:         for field in ("started_at", "finished_at"):
182:             value = getattr(self, field)
183:             if value is not None:
184:                 _require_aware_datetime(value, field)
185:         if self.duration_seconds is not None:
186:             if isinstance(self.duration_seconds, bool) or not isinstance(
187:                 self.duration_seconds, (int, float)
188:             ):
189:                 raise JobStateError("duration_seconds must be a number or None")
190:             if self.duration_seconds < 0:
191:                 raise JobStateError("duration_seconds must not be negative")
192:         if not isinstance(self.summary, str) or not self.summary:
193:             raise JobStateError("summary must be a nonempty string")
194:         if not isinstance(self.error_detail, str):
195:             raise JobStateError("error_detail must be a string")
196: 
197:         state = self.state
198:         if state is JobState.PREPARED:
199:             self._require_incomplete("PREPARED")
200:         elif state is JobState.RUNNING:
201:             if self.started_at is None or self.finished_at is not None:
202:                 raise JobStateError(
203:                     "RUNNING requires started_at and no finished_at"
204:                 )
205:         elif state is JobState.PASSED:
206:             if (
207:                 self.started_at is None
208:                 or self.finished_at is None
209:                 or self.duration_seconds is None
210:                 or self.result is None
211:             ):
212:                 raise JobStateError(
213:                     "PASSED requires started_at, finished_at, duration and result"
214:                 )
215:             if self.error_detail:
216:                 raise JobStateError("PASSED records carry no error detail")
217:         elif state is JobState.FAILED:
218:             if (
219:                 self.started_at is None
220:                 or self.finished_at is None
221:                 or self.duration_seconds is None
222:             ):
223:                 raise JobStateError(
224:                     "FAILED requires started_at, finished_at and duration"
225:                 )
226:             if not self.error_detail:
227:                 raise JobStateError("FAILED requires safe error detail")
228:             if self.result is not None:
229:                 raise JobStateError("FAILED records carry no result")
230:         elif state is JobState.BLOCKED:
231:             if (
232:                 self.started_at is not None
233:                 or self.finished_at is None
234:                 or self.duration_seconds is not None
235:                 or self.result is not None
236:             ):
237:                 raise JobStateError(
238:                     "BLOCKED means the execution never started: no started_at, "
239:                     "a finished_at, no duration and no result"
240:                 )
241:         elif state is JobState.INDETERMINATE:
242:             if self.finished_at is None or self.result is not None:
243:                 raise JobStateError(
244:                     "INDETERMINATE requires finished_at and carries no result"
245:                 )
246: 
247:     def _require_incomplete(self, label: str) -> None:
248:         if (
249:             self.started_at is not None
250:             or self.finished_at is not None
251:             or self.duration_seconds is not None
252:             or self.result is not None
253:         ):
254:             raise JobStateError(
255:                 f"{label} records carry no start, finish, duration or result"
256:             )
257: 
258: 
259: def transition_run(run: JobRun, state: JobState, **changes: Any) -> JobRun:
260:     """Return a NEW immutable record after one allowed transition.
261: 
262:     The prior record is never mutated (section 3.2/3.4). Illegal
263:     transitions — including any rewrite of a terminal state and any
264:     skipped state — raise :class:`JobStateError`, as do field changes
265:     that would violate the record invariants.
266:     """
267:     if not isinstance(state, JobState):
268:         raise JobStateError("target state must be a JobState")
269:     if state not in ALLOWED_TRANSITIONS[run.state]:
270:         raise JobStateError(
271:             f"illegal transition {run.state.value} -> {state.value}"
272:         )
273:     try:
274:         return replace(run, state=state, **changes)
275:     except JobStateError:
276:         raise
277:     except TypeError as exc:
278:         raise JobStateError(f"invalid transition fields: {exc}") from exc

**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\pyproject.toml"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\pyproject.toml, lines 1-13
1: [build-system]
2: requires = ["setuptools>=68.0"]
3: build-backend = "setuptools.build_meta"
4: 
5: [project]
6: name = "quantforge-workbench"
7: version = "0.1.0.dev0"
8: description = "QUANTFORGE Workbench desktop shell - Stage 1 foundation (Mission WB1-M01)."
9: requires-python = ">=3.11,<3.15"
10: dependencies = ["PySide6==6.12.0"]
11: 
12: [tool.setuptools.packages.find]
13: where = ["src"]

---

## Assistant

_Thinking:_

Important: `ALLOWED_TRANSITIONS[JobState.PREPARED] = (RUNNING, INDETERMINATE)`. So PREPARED → INDETERMINATE is allowed. Good; R8's T10 is consistent with M03. Also PREPARED → RUNNING.

Now check main_window close guard lines 440-455, job_center_page 88-91. And verify path presence/absence.

Also note: In `_on_worker_succeeded`, when run.state is PREPARED (completion without confirmed start), it transitions to INDETERMINATE, passing `started_at=run.started_at or now`. For PREPARED, run.started_at is None, so started_at=now. But JobRun.INDETERMINATE validation only requires finished_at and result None; started_at may be set. But Mission §3.4 recovery says "Do not invent a duration or a result" — for the completion-without-start case, setting started_at=now is arguably inventing a start timestamp. Hmm, but this is current M03 code, not R8 plan. R8 says "Outcome signal | Drain mailbox; apply once | RUNNING → PASSED/FAILED; PREPARED → INDETERMINATE". If the R8 plan preserves this, it invents started_at. The Mission M04 §3.4 only governs startup recovery, so not necessarily a violation. But AC-008/AC-013 mention "aware timestamps, duration where valid" and "no fabricated result/duration." A started_at=now for a never-started run is arguably fabricated. This is an existing M03 behavior, and R8 doesn't flag it. Might be a finding: R8's outcome handling for PREPARED → INDETERMINATE does not specify dropping started_at; if it reuses current code, it fabricates a start timestamp. But is this within M04 scope? The plan modifies job_controller; must preserve M03. Not a blocker for plan approval but worth noting as medium/low.

Also `_on_worker_failed` for PREPARED → INDETERMINATE passes duration_seconds=None and no started_at, good.

Now, key issue with the proposed `_DiagnosticsThread.run()`:

```python
def run(self):
    try:
        self._worker.run()
    finally:
        return
```

`return` in finally suppresses exceptions. Yes. Also, importantly, in PySide6, overriding `QThread.run()` in Python — is it actually invoked? Yes, QThread.run is virtual and Python override works. But there is a subtlety: if `run()` raises an exception, PySide6's virtual method handler prints the traceback and, for some versions, calls `qFatal`/abort? Actually PySide6 catches Python exceptions in virtual methods and prints them; behavior: "an exception raised in a virtual method will be printed, and the method will return a default value" — it may not propagate. But the `finally: return` ensures no exception. However, swallowing an exception from `worker.run()` means: if `worker.run()` raises before emitting outcome, no outcome is published. The thread finishes; `_on_thread_finished` drains empty mailbox → INDETERMINATE. That is fail-closed, but the exception is silently lost (no error class recorded, no diagnostic). More importantly, `finally: return` also swallows `KeyboardInterrupt`/`SystemExit`/`GeneratorExit` and any `BaseException`, masking fatal conditions. A safer explicit contract:

```python
def run(self):
    try:
        self._worker.run()
    except BaseException as exc:
        self._worker.publish_unexpected_failure(type(exc).__name__)  # explicit FAILED outcome
        # or record a safe error class and let the thread finish
```

But note: `_DiagnosticsWorker.run()` already catches BaseException and emits failed. So an exception escaping it is essentially impossible unless `failed.emit` itself raises (e.g., object deleted) or `started.emit` raises. Actually `started.emit` is before try. If `self.started.emit` raises (unlikely), it escapes. Also `self.failed.emit` inside except could raise. So the try/finally is only for those edge cases. The plan should state an explicit outcome contract:
- `worker.run()` is total: it catches BaseException around the callable and always emits exactly one terminal outcome (succeeded/failed) or, if signal emission fails, publishes a mailbox FAILED with safe class.
- `_DiagnosticsThread.run()` must not use `return` in `finally`; if it needs a guarantee that the thread returns, use `try/except BaseException` and publish an explicit outcome, not silently swallow.

Also, another issue: the proposed design has `_DiagnosticsThread.run()` call `self._worker.run()` but the worker was `moveToThread(thread)`. Is `worker.run()` a `@Slot()`; direct call fine. But the worker's affinity is the worker thread after moveToThread. When `thread.run()` executes, the current thread is the worker thread, so affinity matches. Good. If the plan doesn't explicitly state `moveToThread` is retained, there could be a mismatch. R8 §11 says `_DiagnosticsThread owns synchronous run()` but doesn't explicitly say `worker.moveToThread(thread)` is retained. It says "The worker emits its typed completion signal before returning; delivery to the GUI remains queued." That requires worker affinity not necessarily; signal emission is queued based on receiver affinity (controller in GUI). Actually a signal emitted from any thread to a receiver whose affinity is GUI will be queued (AutoConnection). So moveToThread isn't strictly required for delivery. But `thread.finished.connect(worker.deleteLater)` relies on worker affinity being the worker thread for the direct connection to schedule deferred deletion in the worker thread's lifecycle. If the worker is NOT moved to the thread, `worker.deleteLater` connected to `finished` (emitted in the worker thread) with AutoConnection: receiver (worker) affinity is GUI, so the connection is queued to the GUI thread. Then `deleteLater` is invoked in the GUI thread; that posts a DeferredDelete event to the GUI event loop. The QThread finish cleanup processes deferred deletes for objects with affinity to the finishing thread only; worker affinity is GUI, so it won't be processed there. It will be processed later when the GUI event loop runs. That is actually safe (deleteLater in GUI thread on GUI-affinity object), and the existing test's `pump(3)` may process it. But the controller's `_on_thread_finished` sets `self._worker = None`; the worker C++ object remains alive until GUI processes DeferredDelete. The test asserts `isValid(worker)` false after pump. It might still pass. But the comment claims deferred deletion is processed in worker thread's lifecycle; if moveToThread is retained, that's true. The plan should explicitly retain `worker.moveToThread(thread)`. R8 §8.2 says "`thread.finished → worker.deleteLater` remains; Qt’s thread-finish cleanup processes the deferred delete." That's only true if worker affinity is the worker thread, i.e., moveToThread must be retained. The plan does not explicitly state it. This is a finding: unspecified affinity invariant; either state `moveToThread` is preserved or change cleanup contract. Severity medium/high (QObject affinity / deleteLater correctness, AC-017/AC-019).

Another issue: R8 §8.2 says "`thread.started` no longer connects to `worker.run`; the overridden `run()` invokes it directly." QThread.started is emitted from the new thread just before run() is called. If not connected, fine. But `worker.started.emit` still emitted at beginning of `worker.run()`. The GUI's `_on_worker_started` is queued. Good.

Another issue: with overridden `run()`, there is no event loop. The worker is a QObject moved to the thread; it receives no events. That's fine for this design (signals are emitted directly). But `worker.deleteLater()` is connected to `thread.finished`; `finished` is emitted in `QThreadPrivate::finish`, and then `QCoreApplication::sendPostedEvents(nullptr, QEvent::DeferredDelete)` processes deferred deletes. Does this happen after `finished` emission? Yes. So the worker is deleted. Good. But if `thread.finished.connect(worker.deleteLater)` is a direct connection, `deleteLater` is called in the worker thread on a worker-thread-affinity object; safe. If AutoConnection and worker affinity is worker thread, direct. Good, provided moveToThread is retained.

Another issue: `QThread.finished` is also connected to `self._on_thread_finished` (controller in GUI). AutoConnection → queued. Ordering: `finished` emits to worker.deleteLater (direct) and to controller (queued). The worker's deleteLater is scheduled, then deferred delete processed at finish; the controller's queued slot runs later on GUI. So by the time `_on_thread_finished` runs, worker C++ object may be destroyed. The existing code's comment acknowledges. R8's test R8-T02 step 13 says "After cleanup, `_thread is None`, `_worker is None`, worker `destroyed` fired once, `shiboken6.isValid(worker)` false." That's fine if they capture worker earlier.

But there is a deeper issue: R8-T02 step 5 captures `thread = controller._thread` then `thread.wait(5000)`. `wait()` on a QThread from the GUI thread while the GUI event loop is not pumping: the worker thread runs and returns, so wait returns. Good. But does `thread.wait()` require the thread to have been started? Yes, started. Fine.

However, `thread.wait(5000)` returning true means the thread finished. But the plan says "Before event processing, the record must not yet be terminally applied." Is that guaranteed? The worker emits succeeded before returning. The controller's `_on_worker_succeeded` is queued to GUI. Since GUI isn't processing events, it hasn't run. So record remains RUNNING/PREPARED. But wait: `_on_worker_started` is also queued; it hasn't run either. So the record is still PREPARED. The test step 9 says "must not yet be terminally applied" — true. Step 10 process events → both started and succeeded queued events processed in order? `_on_worker_started` emitted before succeeded, queued in order to same receiver, so started first. Good → RUNNING then PASSED. Fine.

But there's a subtle issue with `thread.wait()` and deferred deletion: `thread.wait()` returns after the thread has finished, but the `finished` signal's queued delivery to GUI is pending. The worker may already be deleted. Fine.

Another issue: The plan's `_DiagnosticsThread.run()` uses `try/finally: return`. If `worker.run()` returns normally, fine. If it raises, the exception is swallowed. But also, `finally: return` means if `worker.run()` returns a value, run() returns None; irrelevant. The bigger issue: if `worker.run()` raises `SystemExit`, it's swallowed, and the thread ends; no outcome; INDETERMINATE. That's fail-closed but masks a fatal error. The audit log would record INDETERMINATE with "outcome missing" but no safe error class. Is that acceptable? The Mission §3.3 says "safe error class only" for persisted failures; an unexplained INDETERMINATE is allowed for incomplete evidence. But silently suppressing a programming error is poor. The review should require an explicit failure/outcome contract.

Another issue: `_DiagnosticsWorker.run()` catches `BaseException` including `KeyboardInterrupt` and `SystemExit`. That's existing M03 behavior, not R8. But the plan modifies worker constructor and possibly run. R8 says worker signature adds `entry_latch`, `outcome_mailbox`. It must ensure the worker publishes the outcome mailbox in the same `try/except` before emitting signals. The plan §9 says mailbox authoritative; signals are wakeups. But §8.2 says worker publishes mailbox outcome before run returns. Need to ensure publish happens even if signal emission raises. The plan doesn't specify ordering: publish then emit, or emit then publish. If it emits first and the queued signal is delivered before mailbox publish? Since GUI isn't necessarily blocked in production; `succeeded.emit` queues; the GUI may process immediately and call `_on_worker_succeeded` before the worker publishes to the mailbox. If the handler drains the mailbox and finds it empty, and terminalizes INDETERMINATE, then the worker publishes afterward — lost outcome. This is a real race. The plan says "mailbox-before-finish" but not "mailbox-before-signal-emit." It says §9 "Signals are wakeups; mailbox is authoritative." For that to be correct, publication MUST occur before emitting the signal. R8 §8.2 says "The worker publishes the mailbox outcome before `run()` returns. The worker emits its typed completion signal before returning." It doesn't order publish vs emit. This is a critical ambiguity. If publish is after emit, a fast GUI event loop can consume the wakeup before the outcome exists, leading to a false INDETERMINATE (fail-closed but wrong, and AC-008/AC-011 evidence could be corrupted). The plan should explicitly require: publish to mailbox first, then emit wakeup signal. Severity high. This is an important finding.

Also, "first publication wins" and "take() at most once" — if the handler takes the outcome and applies terminal state, then `_on_thread_finished` drains empty and terminalizes nonterminal only; state is terminal, so no change. Good. If `_on_worker_succeeded` takes the outcome but `transition_run` raises (e.g., illegal transition), the outcome is lost and the run may remain nonterminal until finished → INDETERMINATE. Fail-closed but exception handling not specified. The plan should specify the handler applies within a try/except and on failure records INDETERMINATE with explicit reason; no silent loss. Also, if the mailbox `take()` removes before successful application, a handler exception loses the outcome. Need "peek/consume only after successful application" or "take then apply with explicit failure outcome." This is an exactly-once semantics issue. Severity medium/high.

Also B3: "thread-safe immutable outcome mailbox" with `threading.Lock`; single slot; first publication wins; `take()` at most once. The plan doesn't define what happens if the worker publishes twice (e.g., both failed and succeeded). First wins. Fine. But the worker's `run()` emits either succeeded or failed, not both. Unless an exception occurs in `succeeded.emit` after the mailbox publish; then the `except BaseException` in worker.run catches? Let's see: `worker.run` structure currently:
```
self.started.emit(...)
try:
    result = callable()
except BaseException as exc:
    self.failed.emit(...)
else:
    self.succeeded.emit(...)
```
If `succeeded.emit` raises, it's not caught (it's in else, not try). Then exception escapes worker.run → `_DiagnosticsThread.run` finally swallows. Mailbox may already have SUCCEEDED. Fine; handler may never be woken, but `_on_thread_finished` drains mailbox and applies. Good, if finished handler drains. But the plan says `_on_thread_finished` drains first. Good. However, what wakes `_on_thread_finished`? The `finished` signal queued. Yes.

If `started.emit` raises before mailbox publish, worker.run escapes; no outcome; finished → INDETERMINATE. Fine.

Another issue: R8 §9 says "Empty mailbox after proven completion → INDETERMINATE with explicit 'outcome missing' reason; never PASSED." Good. But `_on_worker_succeeded` "drain mailbox; apply once." If the mailbox contains a FAILED outcome but the succeeded signal wakes the handler, it applies FAILED. Good. If the handler is `_on_worker_failed` and mailbox contains SUCCEEDED, applies SUCCEEDED. That's correct if mailbox authoritative. The plan says handlers drain mailbox; it doesn't explicitly say they apply the mailbox outcome regardless of which signal fired. It implies. But needs explicit: both handlers must ignore signal kind and apply mailbox outcome; otherwise a succeeded signal after a failed outcome could apply PASSED. Actually if mailbox first-wins and contains FAILED, `_on_worker_succeeded` must apply FAILED, not PASSED. The plan's §9 says "`_on_worker_succeeded`/`_on_worker_failed`: drain mailbox; apply once." That could be read as apply the mailbox outcome. Should be explicit. Minor.

Another issue: R8's launch state machine table says "Outcome signal | Drain mailbox; apply once | RUNNING → PASSED/FAILED; PREPARED → INDETERMINATE". But `PREPARED → INDETERMINATE` is allowed by M03. However, if outcome is a valid snapshot but no started signal, current code sets started_at=now; R8 should specify no fabricated started_at. Also, if outcome is FAILED from PREPARED, current code's `_on_worker_failed` transitions to INDETERMINATE with no started_at. Good.

Another critical issue: The plan's B2 alternative removes the event loop. But `QThread.started` signal is emitted before `run()`; if `thread.started` is not connected to anything, okay. But what about `_quit_worker_thread()` calls in handlers? R8 §11 says handlers drain mailbox; `finished` is final backstop. It doesn't explicitly say remove `_quit_worker_thread` calls. §8.2 says "Remove or keep as no-op... Better remove `_quit_worker_thread` calls." Actually the plan text in §8.2 says "What about `thread.quit()` calls in handlers? Remove or keep as no-op..." but the final plan §8.2 bullets don't mention removing `_quit_worker_thread`. §11 says "Handlers drain mailbox; `finished` is final backstop." It might leave `_quit_worker_thread()` in place. With no event loop, `thread.quit()` does nothing (or sets exit flag). Harmless but misleading. More importantly, if `quit()` is called before the thread finishes, and the thread has no event loop, it does nothing; okay. But if the worker thread is still inside `worker.run()` (e.g., GUI handler runs while worker still executing after emitting), `quit()` does nothing. Fine. Not a blocker, but the plan should explicitly remove the obsolete quit path to avoid dead code and confusion. Severity low.

Another critical issue: `_DiagnosticsThread.run()` overriding `QThread.run()` and calling `self._worker.run()` directly — but the worker is a `QObject` with `@Slot() run`. Calling a slot method directly is fine. However, the worker's `started` signal is emitted in the worker thread. The controller's `_on_worker_started` is connected with AutoConnection. Since the controller lives in GUI thread, queued. Good. But the worker's `succeeded` signal carries `object` payload; queued connection with `object` type: PySide6 handles. Fine.

Another issue: QObject affinity of the `_DiagnosticsThread` object itself. It is created in the GUI thread, so its affinity is GUI. Its `run()` executes in the new thread; that's standard. The plan says "QObject affinity" — need to verify. `_DiagnosticsThread` inherits QThread; QThread object affinity GUI; run() in worker thread. Fine. The worker is moved to thread; affinity worker thread. The plan doesn't explicitly state `moveToThread` retained. Finding.

Another issue: `worker.deleteLater` cleanup with no event loop. As discussed, `QThreadPrivate::finish` calls `sendPostedEvents(nullptr, DeferredDelete)` after emitting `finished`. But is this true in Qt 6.12? I believe QThreadPrivate::finish does:
```
d->isInFinish = true;
...
emit thr->finished(QThread::QPrivateSignal());
QCoreApplication::sendPostedEvents(nullptr, QEvent::DeferredDelete);
QThreadStorageData::finish(...);
```
Yes. But if `worker` affinity is worker thread, deleteLater posts a DeferredDelete event to the worker thread's event queue; `sendPostedEvents` processes it. Good. If the plan doesn't retain moveToThread, it won't. Also, `thread.deleteLater()` in `_on_thread_finished` on GUI thread: thread object affinity GUI; fine.

Another issue: R8-T02 step 13 asserts `worker destroyed fired once`. But if the worker is deleted during `thread.wait()` before the test connects `worker.destroyed`, the test would miss it. The plan says connect destroyed when? Step 13 just says after cleanup. The test design must connect `destroyed` before `start_run` or capture worker immediately after start. But `_worker` is set in `_launch_worker` before `thread.start()`; `start_run` returns after `thread.start()`, so `controller._worker` is available. But the worker may finish and be deleted before the test connects. In R8-T02, the callable sets `entered` and returns fast; the test calls `start_run()`, then `entered.wait(5)`, then captures `thread = controller._thread`, then `thread.wait(5000)`. By the time it captures, the worker may already be deleted. To assert `destroyed` once, the test must connect to `destroyed` before the worker can finish. Since `start_run()` starts the thread, and the callable may return immediately, there's a race. The plan's step 13 doesn't specify when `destroyed` is connected. This is a test-design defect: it may be flaky. To be deterministic, the callable should block on a gate until the test has captured the worker and connected `destroyed`, then release. The plan says "callable that sets entered and returns a valid fast snapshot" — fast return makes destroyed assertion racy. This is a finding (test design not deterministic for cleanup assertion). Severity medium. Similarly, step 6 `thread = controller._thread` may be None if `_on_thread_finished` already ran? But GUI isn't processing events, so `_on_thread_finished` is queued and hasn't run; `_thread` remains set. Good. But worker deletion happens in the worker thread finish, independent of GUI. `controller._worker` Python reference remains (not set to None until `_on_thread_finished`), but the C++ object may be destroyed; `isValid(worker)` false. Connecting `destroyed` after deletion won't fire. So the test needs a gate. Finding.

Another issue: R8-T02 step 4 `entered.wait(5)` — if the callable sets `entered` then returns immediately, `thread.wait(5000)` is fine. But step 5 captures `thread` after `entered`; `_thread` still set. Fine.

Another issue: `thread.wait(5000)` on a QThread that has already finished returns true. Fine.

Another issue: The plan's B2 test says "Do not call processEvents()" — but `start_run()` itself may trigger queued signal delivery? `thread.start()` starts the thread; the GUI thread continues. No processEvents. However, `QThread.start()` may internally process events? No. But `entered.wait(5)` uses a threading.Event wait, which releases GIL; the worker thread runs. Fine.

Another issue: The plan's B2 alternative says "no event loop is created." But QThread's `run()` override means no `exec()`. However, `QThread.started` is emitted; if any queued connection to a receiver in the worker thread is expected, no event loop means it won't process. The plan removes the `thread.started.connect(worker.run)` connection. Are there any other connections to worker-thread-affinity receivers? The worker's signals go to controller (GUI). Fine. But what about `worker.deleteLater`? As discussed, deferred delete is processed by finish cleanup, not event loop. Fine. If future code expects worker events, no event loop is a design constraint. The plan should state that `_DiagnosticsThread` intentionally has no event loop and therefore no queued slot delivery in the worker thread; any future need for worker-thread event processing requires redesign. Severity low/documentation.

Another issue: The plan's B2 alternative changes `QThread` to a private subclass `_DiagnosticsThread`. The Mission allowlist includes `job_controller.py`, so okay. But M03's test `test_worker_receives_no_ui_object` pins `_DiagnosticsWorker.__init__` signature to `["self", "definition", "run_id", "parent"]`. R8 says update to include `entry_latch`, `outcome_mailbox` → `["self", "definition", "run_id", "entry_latch", "outcome_mailbox", "parent"]`. That's a MODIFY to the test, allowed. But AC-017 says workers receive no DB/service/UI references; adding latch and mailbox is okay (threading primitives, not service/UI). The plan should explicitly state the latch/mailbox contain no UI/DB/service references. It does in §9. Good.

Another issue: R8 says "signature test updated to `["self", "definition", "run_id", "entry_latch", "outcome_mailbox", "parent"]`." But the current test line 335 expects `["self", "definition", "run_id", "parent"]`. The plan's R8-T09 covers. Fine.

Another issue: The plan's §12 says "Summary NUL rejected by migration CHECK and repository validation; `job_models.py` unchanged." But `job_models.py` does not reject NUL; adding a CHECK in migration and repository validation is within the new files. But `JobRun.summary` can contain NUL today; `summary` is created by controller constants, no user input. The plan says "summary NUL rejection" retained from R7. Is this necessary? It's a defense-in-depth. Not a blocker. But if the repository validates summary NUL and the controller creates summary with NUL (not currently), fine.

Another issue: The plan's §12 says "Schema v1 unchanged." But schema v1 is a new schema proposed by M04, not existing. "Unchanged" means unchanged from Mission. Fine.

Another issue: Mission §3.2 requires `PRAGMA foreign_keys=ON`, `journal_mode=WAL`, `synchronous=FULL`, busy_timeout 5000. R8 §12 matches. Mission §3.1 requires one connection on GUI/application thread, `check_same_thread=True`. R8 matches. Mission §3.3 says "Persist every real Job record, including PREPARED, RUNNING, PASSED, FAILED, BLOCKED and INDETERMINATE." R8 §12 table only lists terminal pairs; §11/§12 mention PREPARED/RUNNING events. Does the plan cover persisting RUNNING state? It says "PREPARED → job.prepared; RUNNING → job.started" in §12. Good. Does it cover BLOCKED records? The table includes BLOCKED terminal pair. But BLOCKED can be created without a worker (second start or precondition failure). Mission §3.3 says persist every real Job record including BLOCKED. The plan's four pairs include BLOCKED. But does it specify that a BLOCKED record created by `start_run()` (no worker) is persisted and audited atomically? The table says "BLOCKED | no start/duration/result | job.finished | same transaction." It doesn't specify whether `job.finished` is the right event for a BLOCKED record that never ran. Mission §3.6 fixed event types include `job.blocked` and `job.finished`. For a BLOCKED record, which event? The plan says `job.finished` for BLOCKED, but Mission has a dedicated `job.blocked` event. This is a potential conflict/ambiguity. Let's inspect Mission §3.6: event types include `job.blocked` and `job.finished`. The plan's §12 table maps BLOCKED → `job.finished`. That may be wrong: a blocked start should emit `job.blocked`, not `job.finished`. The plan's retained R7 correction says "four `job.finished` pairs: PASSED, FAILED, BLOCKED, INDETERMINATE." But the Mission explicitly lists `job.blocked` as a fixed event type. If BLOCKED uses `job.finished`, then `job.blocked` is unused, which is suspicious. Need to check Mission §3.3/3.6 for event semantics. Mission §3.6 lists `job.blocked` and `job.finished`; §3.3 says "Persist every real Job record, including PREPARED, RUNNING, PASSED, FAILED, BLOCKED and INDETERMINATE." It doesn't explicitly map events. But a BLOCKED record is a terminal state; `job.finished` could be used for all terminal states. Then why `job.blocked`? Possibly `job.blocked` is for a blocked transition, and `job.finished` for terminal outcomes. The Mission's event list includes both; the plan's mapping should be explicit and justified. R8's §12 table says BLOCKED → `job.finished`; this leaves `job.blocked` undefined. That is an AC-014 (fixed allowlisted event types) and AC-008/AC-011 gap. Finding: event mapping for BLOCKED is inconsistent with Mission's fixed event set; `job.blocked` is never used, and the plan does not state whether a BLOCKED record produces one event (`job.finished`) or two (`job.blocked` + `job.finished`). Severity medium/high because AC-014 requires all events fixed/allowlisted, and AC-011 atomicity pairs. The plan must define exact event mapping for each state, including BLOCKED, and justify `job.blocked` usage or document it as reserved/unused (but Mission says fixed event types, not all must be used).

Wait, the plan's §12 table header is "Terminal | State row | Event | Rule" with four rows. It maps PASSED/FAILED/BLOCKED/INDETERMINATE all to `job.finished`. It also says "PREPARED → `job.prepared`; RUNNING → `job.started`; recovery → `job.recovered_indeterminate`." So `job.blocked` is not used at all. Is that a conflict with Mission? Mission §3.6 says "The initial fixed event types are: ... job.blocked ... job.finished ..." It doesn't say every type must be used. But a BLOCKED job is exactly the case for `job.blocked`. The plan's "four job.finished pairs" may be an R7 correction that intentionally uses `job.finished` for all terminal states. However, the Mission's AC-014 requires "only fixed, allowlisted event types/payloads"; using `job.finished` for BLOCKED is still fixed/allowlisted. It's not a violation, but it's a semantic inconsistency and may leave `job.blocked` dead. The plan should explicitly state the event mapping and rationale. Finding: MEDIUM (ambiguity), not blocker perhaps.

Also, the plan says "four `job.finished` pairs: PASSED, FAILED, BLOCKED, INDETERMINATE" in §1. If BLOCKED records are created without any worker, is `job.finished` semantically correct? A blocked start never started; "finished" is arguably wrong. `job.blocked` is more truthful. The Mission's §3.6 event names suggest `job.blocked` for this. I'd flag as a required correction: define exact event mapping; use `job.blocked` for BLOCKED and `job.finished` for PASSED/FAILED/INDETERMINATE, or justify the alternate mapping against Mission §3.6 and AC-014. This is a real finding.

Another issue: The plan's §12 says "All rows retained; UI latest 50; audit viewer newest 200." Mission §3.3 says "load/display the newest 50 records to preserve the M03 UI/memory bound. Older records remain stored and queryable by the repository layer." Good. Mission §3.6 says viewer displays newest 200. Good.

Another issue: The plan's §12 says "Storage health separate from M02 Runtime Health." Good.

Another issue: The plan's §13 says "`SESSION_NOTICE_TEXT` unchanged (accepted R7 disposition; semantic tension flagged in §19)." Let me read job_center_page lines 88-91 to see the notice. It says "history is session-only and is not persisted." If M04 persists history, leaving this notice unchanged is a truthfulness defect. The plan acknowledges "semantic tension" and says "Alice must confirm whether later copy revision is required." This is a significant finding: AC-018 requires failures visible and no false claims; AC-008/AC-012 require persistence. The UI text explicitly tells the operator history is session-only/not persisted, which becomes false after M04. The Mission §3.3 says "src/quantforge_workbench/ui/pages/job_center_page.py explicitly tells the operator that history is session-only and is not persisted." The Mission's starting point acknowledges this. Does the Mission require changing it? §3.3 says "For the current Job Center presentation and in-memory controller, load/display the newest 50 records to preserve the M03 UI/memory bound." It doesn't explicitly say update the notice. But §4.1 includes "Persistence for the existing fixed M03 Job lifecycle and latest-50 UI hydration." AC-012 says "All Job rows remain stored while the UI/controller displays no more than the latest 50 rows." AC-019 says M01/M02/M03 behavior regression-clean; no diagnostic semantics or capability status silently changed. The notice is M03 UI text. Leaving a false "not persisted" statement in a persistence mission is a truthfulness/consistency issue. The plan flags it but does not resolve it. Since the allowlist includes `job_center_page.py`, the plan could update the notice. But the Mission doesn't explicitly authorize changing the text; however, MODIFY of job_center_page is allowed, and the plan already modifies it for persistence display. The plan says "SESSION_NOTICE_TEXT unchanged (accepted R7 disposition)". This is a blocker for AC-012/AC-018? Not necessarily, but it's a required correction: either update the notice to be truthful (and document the change as within the existing MODIFY allowlist), or obtain explicit Mission clarification that the stale notice is accepted. Since the plan is a plan, flag it as a blocker before implementation because it would produce a misleading UI. Severity high (truthfulness / operator-facing false claim). The user's mandatory review item 9: "Identify any conflict with M03 lifecycle behavior or Mission scope." This is a conflict/ambiguity.

Let me read the notice to quote exact lines.

Another issue: The plan's §13 says "One `QPushButton`; no `QProgressBar`/`QCheckBox`; ten-entry navigation unchanged." Need to verify current UI. Let me read job_center_page and main_window relevant sections.

Another issue: The plan's §7 T10 says "Then: PREPARED → INDETERMINATE, started_at=None, duration=None, result=None, precise 'ended before entering callable' summary." JobRun.INDETERMINATE requires finished_at and result None; started_at can be None. Good. But Mission §3.4 recovery says "Do not invent a duration or a result"; T10 sets duration=None. Good. But T10 is a non-recovery runtime terminalization; is it allowed by M03? PREPARED → INDETERMINATE is allowed. Good.

However, T10 condition 2: "`isFinished() == True` after the real `finished` signal (or observed `finished` with `isFinished()==True`)." If `start()` raised and `isFinished()` is False, T10 not allowed. If `start()` raised and `isFinished()` later becomes True (thread actually ran and finished), T10 allowed only if latch unset. Good. But if the thread ran and finished without setting latch (e.g., worker.run() raised before latch set), T10 would classify as "ended before entering callable" and INDETERMINATE. Good.

Another issue: B1 ambiguity and close guard. The plan says "Keep `_active_run_id` set; single-worker and close guards remain engaged." If `start()` raises and the thread never finishes, the app cannot close (close guard engaged) and no recovery until restart. The plan acknowledges this in §19. Is that acceptable? It is fail-closed, but a user could be trapped. The Mission's close guard (M03) requires rejecting close while active. The plan's B1 says no timer-based non-entry claim. This is a deliberate trade-off. But is there a safer explicit outcome contract? If `start()` raises synchronously, Qt's `QThread.start()` raising means the thread was not started (or maybe it was). If `start()` raises before any thread creation, the thread is definitely not running; but the plan treats it as ambiguous. Could inspect `thread.isRunning()`/`isFinished()`; if both false, it's ambiguous because the thread may be starting. The plan's fail-closed is defensible. But the close guard trap is a UX risk. The plan says "Resolution only by later started/finished/outcome, or process restart + startup recovery." Since no persistence yet, process restart loses in-memory run; but M04 adds startup recovery. For a PREPARED row, recovery → INDETERMINATE. So restart resolves. Acceptable, but the plan should specify that the close guard allows a forced normal close? The Mission says do not auto-run; no mention of force close. The plan's close guard unchanged. If the thread truly never started, the app can't close normally; user must kill process. That's a potential operational risk. Flag as medium residual risk, not blocker.

Another issue: The plan's §8.2 says "No event loop is created; no `quit()` is needed." But `QThread` with overridden `run()` and no event loop: does `QThread.finished` still get emitted? Yes, when run() returns. Good. Does `QThread.wait()` work? Yes.

Another issue: `QThread` object destruction. `_on_thread_finished` calls `thread.deleteLater()`. With no event loop in worker thread, the QThread object lives in GUI thread, so deleteLater posts to GUI event loop. Fine. But if the controller is deleted before the GUI processes deleteLater, the thread object may leak? The test teardown `controller.deleteLater()` then processEvents. Fine.

Another issue: The plan says "thread.finished → worker.deleteLater remains; Qt’s thread-finish cleanup processes the deferred delete." But if `worker.run()` is called directly from `_DiagnosticsThread.run()`, is the worker's `deleteLater` connection still direct? `thread.finished` is emitted in the worker thread. `worker` affinity is worker thread if moveToThread retained. Direct. Good. But the plan doesn't explicitly state `moveToThread`. Finding.

Another issue: The plan's R8-T02 test design uses a "real JobController" with a callable that returns a valid snapshot. But `JobController` in R8 is modified to require persistence services? The plan says `JobController` persistence hooks. The constructor signature in R8 §11 only mentions `_DiagnosticsWorker`; it doesn't specify `JobController.__init__` changes. If M04 adds a repository/service dependency to `JobController`, the test plan must specify how to construct it without a database (or with a temp DB). The plan's R8-T02 says "Build a real `JobController`" but doesn't specify the new constructor dependencies. This is a test-design gap: `JobController` will need persistence injection (Mission §3.3/3.8). The plan's §11 doesn't list `JobController.__init__` changes. The 26-path matrix says `job_controller.py` role includes "persistence hooks." But the interface contract for `JobController` (constructor args, repository port, storage health, persistence state) is not defined. This is a significant architectural gap: AC-010 (PREPARED committed before worker), AC-011 (atomic transition+audit), AC-018 (fail closed) all require `JobController` to call persistence services. The plan doesn't specify how `JobController` receives the repository/audit service, whether persistence is optional for M03 tests, how persistence failures are represented in `JobRun` (the model is frozen and has no "persistence_state" field; `job_models.py` cannot be modified), and how "mark its persistence state as NOT SAVED" is stored without changing `JobRun`. Mission §3.8 says "mark its persistence state as NOT SAVED"; `JobRun` has no such field, and `job_models.py` is not in the allowlist. The plan must define where persistence state lives (controller-side map keyed by run_id, or UI-only). This is a blocker-level gap for AC-008/AC-011/AC-018 and the allowlist constraint. Let me think carefully.

The Mission §3.8: "A later transition/audit transaction failure: preserve the actual in-memory task outcome, mark its persistence state as NOT SAVED, set storage health to DEGRADED, disable subsequent state-changing operations and display a clear warning. Never label an unsaved record as persisted."

The `JobRun` dataclass is frozen and has no persistence field. `job_models.py` is explicitly not in the allowlist ("no `job_models.py`"). So the persistence state must be stored outside `JobRun`: e.g., `_persistence_state: dict[uuid.UUID, str]` in `JobController`, or a wrapper view model in `job_center_page`. The plan does not specify this. It says "persist every real Job record" and "NOT SAVED" in §15, but no design for where NOT SAVED lives or how the UI displays it. This is a genuine missing design section. Severity HIGH / blocker for plan completeness. The R8 plan is supposed to be a complete implementation plan; this gap would force the implementer to invent an interface, which is a STOP condition under the Addendum ("No new ... interface contract ... may be added"). Actually the Addendum says no new interface contract may be added under the Addendum; the plan must define it. So this is a required correction.

Similarly, Mission §3.3: "Persist the typed DiagnosticsSnapshot using an explicit, versioned JSON serializer/deserializer." The plan mentions "Typed JSON serializer; no pickle" but does not specify the serializer contract, schema version, field mapping, or where it lives. The 26-path matrix assigns `sqlite_job_run_repository.py` to "persistence" and `ports.py` to typed ports; no dedicated serializer file. It could live in `sqlite_job_run_repository.py` or `domain/`. The plan doesn't define it. AC-008 required evidence includes "typed DiagnosticsSnapshot round-trip." The plan's R8-T? covers round-trip in `test_job_run_persistence.py`, but the interface/format is unspecified. This is a gap: serializer version, allowed fields, validation, and error handling. Severity MEDIUM/HIGH. The Mission says "explicit, versioned JSON serializer/deserializer." The plan's §12 just says "Typed JSON serializer; no pickle." Need a defined contract (schema version constant, field names, type checks, reject unknown fields, safe failure). This is a required correction.

Also, the plan doesn't specify the SQLite schema DDL (column names, types, constraints, indexes, triggers). AC-004 requires "three tables, indexes, constraints and migration marker match the approved schema contract." The Mission §3.2 gives table responsibilities but not exact columns. The plan says "Schema v1 unchanged" but doesn't reproduce the schema contract. Is that a blocker? The Mission itself doesn't define exact columns, only tables/responsibilities. AC-004 says "match the approved schema contract" — the approved schema contract is presumably in the Mission §3.2, which is high-level. The plan should define the exact schema to be implemented so AC-004 is testable. R8's 26-path matrix says `sqlite_migrations.py` "Schema v1" but no DDL. This is a significant gap: without exact column/index/trigger definitions, the implementation would invent schema, and AC-004's "approved schema contract" is not pinned. The Mission says "The initial schema is version 1 and contains only these operational tables" with responsibilities, and "Add the necessary indexes and integrity constraints." That delegates design. But AC-004 requires matching "the approved schema contract" — if the Mission's table-level description is the contract, the plan should map columns/constraints to it. The plan doesn't. Severity MEDIUM (completeness), maybe blocker for AC-004 evidence. The user's mandatory review item 1: "Verify all 22 ACs and Required Evidence against the canonical Mission." The plan reproduces ACs but doesn't demonstrate how each AC's required evidence will be produced with exact schema/contracts. Some ACs are covered by tests; but AC-004's "Schema introspection report" is planned. The plan's test plan has R8-T? for migration tests but not an explicit schema introspection test? R8-T15/R8-T16 etc. R8-T? list: T13 startup recovery, T14 PREPARED failure, T15 four terminal pairs, T16 summary NUL, T17 >50, T18 audit UPDATE/DELETE, T19 settings validation, T20 storage health, T21 full suite, T22 Windows GUI, T23 dependency/secret/path. There is no explicit test for AC-003 (fresh DB, repeated start, injected migration failure, newer user_version) or AC-004 (schema introspection, negative constraints). The 26-path matrix assigns `test_sqlite_database.py` to AC 001–004, 017, but the test plan table (R8-T01..T23) doesn't list these tests. That's a traceability gap: the test plan is incomplete relative to the ACs. Specifically:
- AC-001: runtime path probe/negative scan — no R8 test ID. R8-T23 "Dependency/secret/path scan" covers path partly.
- AC-002: pragma probe/thread identity/dependency inventory — no explicit R8 test ID (maybe T23 + T?).
- AC-003: four migration tests — no R8 test ID.
- AC-004: schema introspection + constraint negatives — no R8 test ID.
- AC-005: settings validation boundaries — R8-T19 covers.
- AC-006: save/reload + rollback — no explicit R8 test ID (T19 settings validation only; no atomic audit/rollback test).
- AC-007: Windows GUI + ten nav — R8-T22/T11/T12 partly.
- AC-008: six states + round-trip — R8-T15 (four terminal pairs) but not all six states; no round-trip test ID.
- AC-009: transition matrix + trigger negatives — no explicit R8 test ID.
- AC-010: PREPARED failure prevents collector — R8-T14.
- AC-011: audit failure rollback — R8-T15 "four terminal pairs atomic" maybe; not explicit injected audit-write failure.
- AC-012: >50 stored, newest 50 — R8-T17.
- AC-013: startup recovery — R8-T13.
- AC-014: event payload/timestamp — R8-T18 audit UPDATE/DELETE only; no payload validation/UTC round-trip test ID.
- AC-015: trigger tests — R8-T18.
- AC-016: UI test + Windows inspection — R8-T22, no UI test ID for viewer.
- AC-017: thread identity + worker isolation — R8-T09 signature, T02? no explicit thread-identity test.
- AC-018: fault injection + manual — T14/T15 partly; no settings-write failure test.
- AC-019: full suite — R8-T21.
- AC-020: Windows GUI — R8-T22.
- AC-021: dependency/secret/path scan — R8-T23.
- AC-022: storage health separate — R8-T20.

So the test plan is not a complete AC-to-test traceability matrix. The plan's §16 has "Planned verification" per AC, but those are prose, not test IDs. The 26-path matrix has an "AC" column but not a "Tests" mapping to R8-T IDs. This is a finding: incomplete AC→test traceability; several ACs have no named deterministic test. Severity HIGH for a review plan whose purpose is completeness. The user's mandatory item 1 requires verifying ACs and Required Evidence; the plan reproduces them but doesn't fully map them to executable tests. The 26-path matrix's "Tests" column uses generic names (e.g., "DB tests", "migration tests") rather than R8-T IDs. Need remediation: add an AC↔test↔path traceability table with all 22 ACs and every required evidence artifact, including negative/fault-injection tests and Windows evidence.

This is a strong finding.

Another issue: The plan's 26-path matrix has an "AC" column with ranges like "001–022" for `app.py` and `workbench_services.py`, which is too broad to be meaningful. It says `application/__init__.py` AC "001–022" but no tests. Package markers don't map to all ACs. This is traceability noise. Severity low/medium.

Another issue: The plan's §17 says "No other file may change." But the plan's §8.2 introduces `_DiagnosticsThread` in `job_controller.py`, okay. The plan's §9 introduces `_WorkerOutcome` in `job_controller.py`, okay. The plan's test plan R8-T11/T12 in `test_ui_smoke.py`, allowed. The plan's R8-T01..T10 in `test_job_controller.py`, allowed. Good.

Another issue: The plan's §18 CI debt lists nine missing targets, but some are duplicates and some are external `../../Arena/...`. The plan says "Nine missing targets" and lists 9 entries including a duplicate occurrence. CI-REPORTED counts say 9 missing. Fine. But the plan's CI debt is not M04 evidence. Good. It says "Historical: #211/#212 (Revision 5), #213/#214 (Revision 6)." The user asked for "exact run IDs and source SHAs." The plan gives #219/#220 run IDs and HEAD, but for historical runs #211/#212/#213/#214 it gives no run IDs or SHAs. That's incomplete relative to the user's mandatory item 4. Finding: missing exact run IDs/SHAs for historical CI runs. Severity low/medium. Also the plan doesn't give the repository-quality job URL or the exact step log; but it gives counts. The user asked "Record current CI debt with exact run IDs and source SHAs. Separate repository-quality failures from M04 implementation failures." Current debt is recorded; historical is not exact. Could be a minor finding.

Another issue: The plan's §18 says "CI #219/#220 ... FAILURE ... HEAD e3db09e." But the R8 pinned checkpoint is e3db09e. The Owner Approval Record says the pre-implementation baseline was 751da212 and branch subsequently advanced. The R8 plan pins e3db09e as "USER-REPORTED" and says "If live HEAD differs from the pinned checkpoint, STOP and re-baseline." But the plan also says "CI #219/#220" at e3db09e; if those CI runs are at e3db09e, and repository-quality fails there, then the exact-HEAD pre-implementation baseline (AC-019) at e3db09e has not passed. The Owner Approval Record §6 says fresh baseline PASS at 751da212; the Addendum says "The branch has subsequently advanced through a documentation-only continuity update; fast-forward to the new live HEAD before invoking qf-planner. Repeat the exact-HEAD baseline before the first source edit." The R8 plan has not repeated the exact-HEAD baseline at e3db09e; it claims only historical 205-test baseline. This is a blocker: the pre-implementation gate 5 requires a fresh full baseline at the exact pinned HEAD. The plan's §19 says "205-test baseline is historical. Current count must be re-recorded before AC-019 can be claimed." But the Addendum §5 gate 5 requires it *before implementation*, not just before AC-019. The plan's final disposition says "Tests NOT EXECUTED." So the plan acknowledges. But the plan should mark the pre-implementation gate as NOT SATISFIED / BLOCKED and not proceed. It does say "Implementation gate CLOSED" and "NOT APPROVED." Good. But the "pinned checkpoint" is unverified and stale relative to the Owner Approval Record. The user's mandatory item 7: "Identify whether the R8 pinned source SHA is stale or unverified." The answer: unverified (USER-REPORTED, no Git access), and potentially stale because the Owner Approval Record's last verified HEAD is 751da212, while R8 pins e3db09e with no verified provenance; the Addendum requires re-pinning the live HEAD after the documentation commit. Also the Mission draft baseline 5f89e83 is older. So the R8 pin is UNVERIFIED and not a valid dispatch pin. Finding: BLOCKER for implementation authorization, not necessarily for plan review. The plan itself says STOP if live HEAD differs. Good, but it doesn't provide the exact-HEAD 20/20/6/6 verification at e3db09e. It says "Mission has 22 ACs and 26 paths — VERIFIED" from Mission lines, but not "20/20 CREATE absent, 6/6 MODIFY present at e3db09e." The R8 evidence ledger says "Mission has 22 ACs and 26 paths — VERIFIED" but not path presence/absence. The user's mandatory item 2 says "Verify exact 26-path allowlist: 20 CREATE + 6 MODIFY." I can verify the list text, but not the live tree absence/presence without shell. I can use glob/read to check. Let me do that. If any CREATE path exists, that's a blocker. If any MODIFY path is missing, blocker.

Let me glob the paths. I can use glob patterns for each directory. Since I can't run shell, use glob. Let me check `src/quantforge_workbench/application/**`, `domain/audit_events.py`, `domain/settings.py`, `infrastructure/**`, `ui/dialogs/**`, tests files, and MODIFY files.

Also check whether `src/quantforge_workbench/domain/job_models.py` exists (yes). Check `job_controller.py` exists (yes). `app.py`, `main_window.py`, `job_center_page.py`, `test_job_controller.py`, `test_ui_smoke.py`.

Let me glob.

Now verifying the 26-path allowlist against the live tree (CREATE absence / MODIFY presence).



**Tool: glob**

**Input:**
```json
{
  "pattern": "src/quantforge_workbench/application/**"
}
```

No files found

**Tool: glob**

**Input:**
```json
{
  "pattern": "src/quantforge_workbench/infrastructure/**"
}
```

No files found

**Tool: glob**

**Input:**
```json
{
  "pattern": "src/quantforge_workbench/ui/dialogs/**"
}
```

No files found

**Tool: glob**

**Input:**
```json
{
  "pattern": "src/quantforge_workbench/domain/*.py"
}
```

C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\domain\job_models.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\domain\capability_registry.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\domain\job_registry.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\domain\__init__.py

**Tool: glob**

**Input:**
```json
{
  "pattern": "tests/workbench/*.py"
}
```

C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\tests\workbench\__init__.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\tests\workbench\test_ui_smoke.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\tests\workbench\test_job_models.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\tests\workbench\test_job_controller.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\tests\workbench\test_job_center_page.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\tests\workbench\test_diagnostics.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\tests\workbench\test_capability_registry.py

**Tool: glob**

**Input:**
```json
{
  "pattern": "src/quantforge_workbench/*.py"
}
```

C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\__main__.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\__init__.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\job_controller.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\app.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\diagnostics.py

---

## Assistant

_Thinking:_

CREATE paths: application/**, infrastructure/**, ui/dialogs/** all absent. domain/audit_events.py and domain/settings.py absent (only job_models, capability_registry, job_registry, __init__). Tests CREATE files absent (test_sqlite_database, test_settings_service, test_job_run_persistence, test_audit_log, test_workbench_services not present). Good: 20/20 CREATE absent.

MODIFY: app.py present, job_controller.py present. Need main_window.py, job_center_page.py, test_ui_smoke.py present (yes), test_job_controller.py present. All 6 present. Good.

Now read main_window close guard and job_center_page notice. Also UI smoke test for navigation count. And app.py for composition.

Now the close guard, the Job Center notice, and app composition.



**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\src\\quantforge_workbench\\ui\\main_window.py"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\ui\main_window.py, lines 1-455
1: """Main application window: persistent sidebar navigation + page stack.
2: 
3: Implements Mission WB1-M01 section 2.1: one ``QMainWindow`` titled
4: "QUANTFORGE Workbench", minimum size 1024x640, initial size 1280x800, a
5: persistent left navigation sidebar (a ``QListWidget``, fully keyboard
6: operable with a visible selected state and a readable focus indication) and
7: a central ``QStackedWidget`` page host. The navigation entries come
8: from :mod:`quantforge_workbench.ui.navigation` (ten entries since
9: Mission WB1-M03 section 2.1: Job Center inserted immediately after
10: Dashboard); the styling is a restrained
11: dark-neutral Qt stylesheet with a muted blue accent. Native system fonts
12: are used and there are no external images, fonts or decorative assets.
13: 
14: Mission WB1-M03 section 4 adds the Job Center close guard: while a
15: diagnostics run is active the window rejects/defers closing with a clear
16: operator message — the running ``QThread`` is never destroyed or
17: force-terminated, and closing becomes possible again only after the
18: bounded task finishes and thread cleanup is confirmed.
19: 
20: Correction WB1-M01-CR02 (Windows navigation label clipping): the default
21: ``QListWidget`` item painting renders every label on a single line and
22: clips it when it does not fit the available width. On the owner's Windows
23: 10 host the label "Engineering & Repository Management" needed 420 px of
24: single-line width against ~280 px available (owner-reported unittest
25: failure): the CR01 single-line width assumption did not transfer to the
26: Windows font metrics. The navigation list now renders its labels through
27: :class:`NavigationLabelDelegate`, which paints the complete label with
28: genuine word wrapping inside the item rectangle, and the uniform row
29: height is computed once from the live system font metrics
30: (:func:`navigation_row_height`): the wrapped height of the longest label
31: plus vertical padding, floored at the CR01 usability minimum. The labels,
32: their order, the palette, keyboard navigation, the focus indication and
33: every CR01 geometry guarantee (no vertical QSS item padding, no
34: overlapping rows, no selected-state bleed, no horizontal scrollbar) are
35: unchanged; the mandated 300 px sidebar width is preserved.
36: """
37: 
38: from __future__ import annotations
39: 
40: from PySide6.QtCore import QModelIndex, QRect, QSize, Qt
41: from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter
42: from PySide6.QtWidgets import (
43:     QFrame,
44:     QHBoxLayout,
45:     QLabel,
46:     QListWidget,
47:     QListWidgetItem,
48:     QMainWindow,
49:     QStackedWidget,
50:     QStyle,
51:     QStyleOptionViewItem,
52:     QStyledItemDelegate,
53:     QVBoxLayout,
54:     QWidget,
55: )
56: 
57: from .. import APP_NAME, APP_VERSION
58: from ..domain.capability_registry import get_capability
59: from ..job_controller import JobController
60: from .navigation import NAV_ITEMS, NavItem
61: from .pages.dashboard_page import DashboardPage
62: from .pages.job_center_page import JobCenterPage
63: from .pages.module_placeholder_page import ModulePlaceholderPage
64: from .pages.system_status_page import SystemStatusPage
65: 
66: #: Operator message shown when a close is rejected because a Job Center
67: #: run is still active (Mission WB1-M03 section 4).
68: JOB_CLOSE_GUARD_MESSAGE = (
69:     "Job Center: a diagnostics run is still active — wait for it to "
70:     "finish before closing."
71: )
72: 
73: #: Mission WB1-M01 section 2.1: minimum window size.
74: MINIMUM_WINDOW_SIZE = QSize(1024, 640)
75: 
76: #: Mission WB1-M01 section 2.1: initial window size (approximately 1280x800).
77: INITIAL_WINDOW_SIZE = QSize(1280, 800)
78: 
79: #: Sidebar column width in pixels (Mission WB1-M01 section 2.1).
80: #: CR02 preserves the 300 px width: no implementation evidence showed a
81: #: different width to be necessary — the clipping defect is resolved by
82: #: genuine word wrapping plus a font-metrics-driven row height, not by
83: #: widening the sidebar, shrinking the font or shortening labels.
84: SIDEBAR_WIDTH = 300
85: 
86: #: Navigation row geometry contract (Mission WB1-M01-CR01 + CR02).
87: #:
88: #: The uniform row height is computed once at construction from the live
89: #: system font metrics (:func:`navigation_row_height`): the wrapped height
90: #: of the longest navigation label plus vertical padding, floored at
91: #: ``NAV_ROW_HEIGHT_MIN`` (the CR01 usability floor, which also keeps the
92: #: appearance on typical narrow-font platforms identical to package -002).
93: #: All rows share this single height, so rows can never overlap and
94: #: the selected state always has room for its fill and accent bar.
95: #:
96: #: The stylesheet must NOT use vertical ``::item`` padding: QSS vertical
97: #: padding is applied to the painted item/selection rect but not to the
98: #: view's row pitch, which desynchronises geometry from rendering and made
99: #: the selected background bleed into adjacent rows (the CR01 defect).
100: #: With explicit size hints, no vertical padding and delegate-painted
101: #: rows, the painted selection rect equals the item's visual rect exactly.
102: NAV_ROW_HEIGHT_MIN = 40
103: NAV_ROW_SPACING = 2
104: NAV_LABEL_INDENT_PX = 16
105: NAV_RIGHT_MARGIN_PX = 10
106: NAV_ROW_V_PAD_PX = 4
107: NAV_ROW_ACCENT_BAR_PX = 3
108: 
109: #: Each navigation item rect is inset ~2 px per side inside the 300 px
110: #: sidebar (pre-existing Qt/stylesheet box behaviour, identical in package
111: #: -002), and the stylesheet's focus border can shrink the item viewport
112: #: by another 2 px on a real desktop. Reserving 4 px per side covers both
113: #: effects with margin, so ``NAV_TEXT_WIDTH`` is never wider than the text
114: #: area the delegate actually paints into — the wrapping computation can
115: #: then never underestimate the wrapped line count on any platform.
116: NAV_ITEM_SIDE_INSET_PX = 4
117: 
118: #: Width genuinely available for navigation label text inside a row —
119: #: the conservative width the wrapping computation and the CR02
120: #: regression tests use: 300 - 2x4 - 16 - 10 = 266 px.
121: NAV_TEXT_WIDTH = (
122:     SIDEBAR_WIDTH
123:     - 2 * NAV_ITEM_SIDE_INSET_PX
124:     - NAV_LABEL_INDENT_PX
125:     - NAV_RIGHT_MARGIN_PX
126: )
127: 
128: #: Row colours painted by :class:`NavigationLabelDelegate`; identical to
129: #: the former QSS ``::item`` rules (CR01 palette contract — CR02 keeps the
130: #: exact colours). The stylesheet keeps no ``::item`` rules at all.
131: NAV_ROW_HOVER_BG = QColor("#262b32")
132: NAV_ROW_SELECTED_BG = QColor("#2e3d4d")
133: NAV_ROW_ACCENT = QColor("#6f9ec9")
134: NAV_ROW_TEXT = QColor("#c8ccd3")
135: NAV_ROW_SELECTED_TEXT = QColor("#ffffff")
136: 
137: 
138: def wrapped_navigation_line_count(
139:     label: str, font: QFont, text_width: int = NAV_TEXT_WIDTH
140: ) -> int:
141:     """Number of word-wrapped lines ``label`` occupies at ``text_width``.
142: 
143:     Uses the real ``QFontMetrics`` word-wrap layout — the same computation
144:     the delegate rendering and the CR02 regression tests rely on — so the
145:     UI and its tests can never drift apart. Mnemonic flags are
146:     deliberately NOT set: the mandated labels contain literal '&'
147:     characters (for example "Engineering & Repository Management") that
148:     must render exactly as written.
149:     """
150:     metrics = QFontMetrics(font)
151:     line_height = metrics.height()
152:     if line_height <= 0 or text_width <= 0:
153:         return 1
154:     bounding = metrics.boundingRect(
155:         QRect(0, 0, text_width, 10000), Qt.TextFlag.TextWordWrap, label
156:     )
157:     return max(1, round(bounding.height() / line_height))
158: 
159: 
160: def navigation_row_height(font: QFont, text_width: int = NAV_TEXT_WIDTH) -> int:
161:     """Uniform navigation row height for the given font (CR02).
162: 
163:     The tallest wrapped label (worst case across all mandated
164:     labels) plus vertical padding, floored at ``NAV_ROW_HEIGHT_MIN``.
165:     Computed from the live system font metrics, so every platform's font
166:     — narrow Linux defaults or the wider Windows metrics that exposed the
167:     CR02 defect — yields rows that fit their wrapped labels.
168:     """
169:     line_height = QFontMetrics(font).height()
170:     worst_lines = max(
171:         wrapped_navigation_line_count(item.label, font, text_width)
172:         for item in NAV_ITEMS
173:     )
174:     needed = worst_lines * line_height + 2 * NAV_ROW_V_PAD_PX
175:     return max(NAV_ROW_HEIGHT_MIN, needed)
176: 
177: 
178: class NavigationLabelDelegate(QStyledItemDelegate):
179:     """Renders navigation labels with genuine word wrapping (CR02).
180: 
181:     The default ``QListWidget`` painting draws each label as a single line
182:     and clips it when it exceeds the available width — the CR02 defect on
183:     Windows font metrics ("Engineering & Repository Management" needed
184:     420 px against ~280 px available). This delegate instead paints the
185:     complete label word-wrapped inside the item rectangle and paints the
186:     row explicitly (selection fill, accent bar, hover and text colours as
187:     module constants), so that:
188: 
189:     * the full, unmodified, unabbreviated label always renders — never
190:       elided, never clipped (the row height is computed to fit the worst
191:       wrapped case for the live font metrics);
192:     * the painted selection/background rect equals the item's visual rect
193:       exactly (CR01 guarantee — rows cannot overlap or bleed);
194:     * rendering is style-engine independent: identical behaviour on every
195:       platform style, driven only by font metrics and explicit colours.
196:     """
197: 
198:     def __init__(self, row_height: int, parent: QWidget | None = None) -> None:
199:         super().__init__(parent)
200:         self._row_height = row_height
201: 
202:     def sizeHint(
203:         self, option: QStyleOptionViewItem, index: QModelIndex
204:     ) -> QSize:
205:         """Uniform row height; the 0 width lets the item fill the viewport.
206: 
207:         An explicit pixel width could exceed the item viewport (item rects
208:         are inset within the sidebar and the focus state can narrow the
209:         viewport) and trigger a horizontal scrollbar — the CR01 lesson,
210:         preserved here.
211:         """
212:         return QSize(0, self._row_height)
213: 
214:     def paint(
215:         self, painter: QPainter, option: QStyleOptionViewItem, index: QModelIndex
216:     ) -> None:
217:         rect = option.rect
218:         selected = bool(option.state & QStyle.StateFlag.State_Selected)
219:         painter.save()
220:         if selected:
221:             painter.fillRect(rect, NAV_ROW_SELECTED_BG)
222:             painter.fillRect(
223:                 QRect(rect.left(), rect.top(), NAV_ROW_ACCENT_BAR_PX, rect.height()),
224:                 NAV_ROW_ACCENT,
225:             )
226:         elif option.state & QStyle.StateFlag.State_MouseOver:
227:             painter.fillRect(rect, NAV_ROW_HOVER_BG)
228:         text_rect = QRect(
229:             rect.left() + NAV_LABEL_INDENT_PX,
230:             rect.top(),
231:             rect.width() - NAV_LABEL_INDENT_PX - NAV_RIGHT_MARGIN_PX,
232:             rect.height(),
233:         )
234:         painter.setPen(NAV_ROW_SELECTED_TEXT if selected else NAV_ROW_TEXT)
235:         text = index.data(Qt.ItemDataRole.DisplayRole)
236:         if text:
237:             flags = (
238:                 Qt.AlignmentFlag.AlignLeft.value
239:                 | Qt.AlignmentFlag.AlignVCenter.value
240:                 | Qt.TextFlag.TextWordWrap.value
241:             )
242:             painter.drawText(text_rect, flags, str(text))
243:         painter.restore()
244: 
245: 
246: #: Restrained dark-neutral palette with a muted blue accent; native system
247: #: fonts, no external assets (Mission WB1-M01 section 2.1). CR02: the
248: #: stylesheet keeps NO ``::item`` rules — row backgrounds, the selection
249: #: accent bar and the wrapped label text are painted by
250: #: :class:`NavigationLabelDelegate` from explicit constants (CR01 forbids
251: #: QSS vertical item padding; CR02 requires delegate-driven word wrap).
252: _APP_STYLE_SHEET = """
253: QMainWindow, QWidget#central_area {
254:     background-color: #23262b;
255: }
256: QLabel {
257:     color: #e8eaed;
258:     background: transparent;
259: }
260: QLabel#page_heading {
261:     font-size: 20px;
262:     font-weight: 600;
263:     color: #f2f4f7;
264: }
265: QLabel#dashboard_identity {
266:     color: #aab2bd;
267: }
268: QLabel#section_label {
269:     color: #8f98a3;
270:     font-size: 11px;
271:     font-weight: 600;
272: }
273: QLabel[role="status"] {
274:     color: #c3cad3;
275:     font-weight: 600;
276: }
277: QLabel#dev_build_notice,
278: QLabel#status_note {
279:     color: #98a0aa;
280: }
281: QFrame[card="true"] {
282:     background-color: #2a2e34;
283:     border: 1px solid #3a3f47;
284:     border-radius: 6px;
285: }
286: QFrame#stage_card {
287:     border-left: 3px solid #c9973f;
288: }
289: QWidget#navigation_sidebar {
290:     background-color: #1e2126;
291:     border-right: 1px solid #33373d;
292: }
293: QLabel#sidebar_brand {
294:     color: #f2f4f7;
295:     font-size: 15px;
296:     font-weight: 600;
297: }
298: QLabel#sidebar_brand_sub {
299:     color: #8f98a3;
300:     font-size: 11px;
301: }
302: QListWidget#navigation_list {
303:     background-color: #1e2126;
304:     border: none;
305: }
306: QListWidget#navigation_list:focus {
307:     border-left: 2px solid #6f9ec9;
308: }
309: """
310: 
311: 
312: class WorkbenchMainWindow(QMainWindow):
313:     """The single main window of the QUANTFORGE Workbench shell."""
314: 
315:     def __init__(
316:         self,
317:         parent: QWidget | None = None,
318:         *,
319:         job_controller: JobController | None = None,
320:     ) -> None:
321:         super().__init__(parent)
322:         self.setWindowTitle(APP_NAME)
323:         self.setMinimumSize(MINIMUM_WINDOW_SIZE)
324:         self.resize(INITIAL_WINDOW_SIZE)
325:         self.setStyleSheet(_APP_STYLE_SHEET)
326: 
327:         #: GUI-thread-owned job lifecycle + session-only history
328:         #: (Mission WB1-M03 section 4). The optional injection is a test
329:         #: seam; production uses the fixed PRODUCTION_JOBS registry.
330:         self.job_controller = (
331:             job_controller if job_controller is not None else JobController(self)
332:         )
333: 
334:         central = QWidget(self)
335:         central.setObjectName("central_area")
336:         root_layout = QHBoxLayout(central)
337:         root_layout.setContentsMargins(0, 0, 0, 0)
338:         root_layout.setSpacing(0)
339: 
340:         self.navigation_list = self._build_navigation_list()
341:         sidebar = self._build_sidebar()
342:         self.page_stack = self._build_page_stack()
343: 
344:         root_layout.addWidget(sidebar)
345:         root_layout.addWidget(self.page_stack, 1)
346:         self.setCentralWidget(central)
347: 
348:         self.navigation_list.currentRowChanged.connect(self._on_navigation_row_changed)
349:         self.navigation_list.setCurrentRow(0)
350: 
351:     # -- construction helpers -------------------------------------------------
352: 
353:     def _build_sidebar(self) -> QWidget:
354:         """Persistent left column: compact brand header + navigation list."""
355:         sidebar = QWidget(self)
356:         sidebar.setObjectName("navigation_sidebar")
357:         sidebar.setFixedWidth(SIDEBAR_WIDTH)
358:         column = QVBoxLayout(sidebar)
359:         column.setContentsMargins(0, 0, 0, 0)
360:         column.setSpacing(0)
361: 
362:         header = QWidget(sidebar)
363:         header_layout = QVBoxLayout(header)
364:         header_layout.setContentsMargins(16, 14, 16, 10)
365:         header_layout.setSpacing(2)
366:         brand = QLabel(APP_NAME)
367:         brand.setObjectName("sidebar_brand")
368:         brand_sub = QLabel(f"version {APP_VERSION} - local development build")
369:         brand_sub.setObjectName("sidebar_brand_sub")
370:         brand_sub.setWordWrap(True)
371:         header_layout.addWidget(brand)
372:         header_layout.addWidget(brand_sub)
373: 
374:         column.addWidget(header)
375:         column.addWidget(self.navigation_list, 1)
376:         return sidebar
377: 
378:     def _build_navigation_list(self) -> QListWidget:
379:         """The mandated navigation entries, in order (M01 §2.2 + M03 §2.1).
380: 
381:         Row geometry is computed from the live system font metrics (CR02):
382:         every row receives the same height — the wrapped height of the
383:         longest label plus padding, floored at ``NAV_ROW_HEIGHT_MIN`` — so
384:         long labels word-wrap inside their own row under every platform's
385:         font metrics instead of being clipped or elided.
386:         """
387:         navigation = QListWidget(self)
388:         navigation.setObjectName("navigation_list")
389:         navigation.setFrameShape(QFrame.Shape.NoFrame)
390:         navigation.setSpacing(NAV_ROW_SPACING)
391:         navigation.setAccessibleName("Workbench navigation")
392:         row_height = navigation_row_height(navigation.font())
393:         navigation.setItemDelegate(NavigationLabelDelegate(row_height, navigation))
394:         for item in NAV_ITEMS:
395:             list_item = QListWidgetItem(item.label, navigation)
396:             list_item.setData(Qt.ItemDataRole.UserRole, item.nav_id)
397:             list_item.setData(Qt.ItemDataRole.UserRole + 1, item.kind)
398:             # Explicit, uniform row height (CR01/CR02): the painted
399:             # selection/background rect equals this rect exactly, so the
400:             # selected state can never bleed into an adjacent row. The
401:             # width component is 0 so the item takes the viewport width
402:             # (an explicit pixel width could exceed the viewport by the
403:             # focus border and trigger a horizontal scrollbar).
404:             list_item.setSizeHint(QSize(0, row_height))
405:         return navigation
406: 
407:     def _build_page_stack(self) -> QStackedWidget:
408:         """Central page host: one page per navigation entry, in the same order."""
409:         stack = QStackedWidget(self)
410:         stack.setObjectName("page_stack")
411:         for item in NAV_ITEMS:
412:             if item.kind == "job_center":
413:                 stack.addWidget(
414:                     JobCenterPage(controller=self.job_controller)
415:                 )
416:             else:
417:                 stack.addWidget(self._build_page(item))
418:         return stack
419: 
420:     @staticmethod
421:     def _build_page(item: NavItem) -> QWidget:
422:         """Construct the page belonging to one navigation entry."""
423:         if item.kind == "dashboard":
424:             return DashboardPage()
425:         if item.kind == "capability":
426:             return ModulePlaceholderPage(get_capability(item.nav_id))
427:         if item.kind == "system_status":
428:             return SystemStatusPage()
429:         raise ValueError(f"Unknown navigation kind: {item.kind!r}")
430: 
431:     # -- behavior -------------------------------------------------------------
432: 
433:     def _on_navigation_row_changed(self, row: int) -> None:
434:         """Show the page that belongs to the selected navigation entry."""
435:         if 0 <= row < self.page_stack.count():
436:             self.page_stack.setCurrentIndex(row)
437: 
438:     # -- Mission WB1-M03 section 4: close guard -------------------------------
439: 
440:     def closeEvent(self, event) -> None:  # noqa: N802 — Qt override
441:         """Reject/defer closing while a Job Center run is active.
442: 
443:         The running ``QThread`` is never destroyed and never
444:         force-terminated (``QThread.terminate()`` is not used anywhere
445:         in this codebase). The close event is ignored and the operator
446:         gets a clear message; closing becomes possible again only after
447:         the bounded task finishes and the controller's thread cleanup —
448:         connected to the real ``QThread.finished`` signal — has
449:         completed.
450:         """
451:         if self.job_controller.is_active():
452:             event.ignore()
453:             self.statusBar().showMessage(JOB_CLOSE_GUARD_MESSAGE, 8000)
454:             return
455:         super().closeEvent(event)

**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\src\\quantforge_workbench\\ui\\pages\\job_center_page.py"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\ui\pages\job_center_page.py, lines 1-348
1: """Job Center page — the first truthful Workbench control-plane page.
2: 
3: Mission WB1-M03 section 2.2: the page displays the single registered
4: task (Local Runtime Diagnostics, ``workbench.runtime_diagnostics``
5: v1.0.0), a keyboard-accessible **Run diagnostics** action, a truthful
6: empty state before the first run ("No jobs have been run in this
7: session."), the session-only history of ACTUAL run records and the
8: mandatory distinction between the Job lifecycle state and the Runtime
9: Health result of a successful run.
10: 
11: Nothing is fabricated: no queue depth, success rates, throughput,
12: durations, job counts, progress percentages or pre-populated run
13: history are displayed, and there is no progress bar for the short
14: diagnostic task. The Job Center is a control-plane page — it is not an
15: eighth capability domain and never mutates the seven-record capability
16: registry; the Dashboard's seven cards are unchanged.
17: 
18: History is held in memory for this application session only and is not
19: persisted (section 5); that limitation is visible on the page itself.
20: The controller is injectable so every displayed value is verifiable
21: with standard-library unit tests; constructing the page never starts a
22: job — only an explicit click does.
23: """
24: 
25: from __future__ import annotations
26: 
27: from PySide6.QtCore import Qt
28: from PySide6.QtWidgets import (
29:     QFrame,
30:     QHBoxLayout,
31:     QLabel,
32:     QPushButton,
33:     QScrollArea,
34:     QVBoxLayout,
35:     QWidget,
36: )
37: 
38: from ...diagnostics import format_checked_at
39: from ...domain.job_models import JobDefinition, JobRun
40: from ...job_controller import JobController
41: 
42: #: Page-scoped styling only (mission palette: dark neutral + muted blue
43: #: accent). No list-item or navigation rules exist here — navigation
44: #: geometry is owned exclusively by ``main_window`` (CR01/CR02
45: #: invariant). Job lifecycle states are painted from the same explicit
46: #: colour contract as the M02 health/check states.
47: _PAGE_STYLE_SHEET = """
48: QScrollArea#job_center_scroll {
49:     border: none;
50:     background: transparent;
51: }
52: QScrollArea#job_center_scroll > QWidget,
53: QScrollArea#job_center_scroll > QWidget > QWidget {
54:     background: transparent;
55: }
56: QPushButton[role="job_action"] {
57:     background-color: #2e3d4d;
58:     color: #e8eaed;
59:     border: 1px solid #6f9ec9;
60:     border-radius: 4px;
61:     padding: 6px 14px;
62: }
63: QPushButton[role="job_action"]:hover {
64:     background-color: #3a4d61;
65: }
66: QPushButton[role="job_action"]:disabled {
67:     color: #98a0aa;
68:     border-color: #3a3f47;
69: }
70: QLabel[job_state="PASSED"] { color: #8fbf8f; font-weight: 600; }
71: QLabel[job_state="PREPARED"] { color: #6f9ec9; font-weight: 600; }
72: QLabel[job_state="RUNNING"] { color: #6f9ec9; font-weight: 600; }
73: QLabel[job_state="FAILED"] { color: #c96f6f; font-weight: 600; }
74: QLabel[job_state="BLOCKED"] { color: #c9973f; font-weight: 600; }
75: QLabel[job_state="INDETERMINATE"] { color: #c96f6f; font-weight: 600; }
76: QLabel[run_role="id"] { color: #8f98a3; }
77: QLabel[run_role="meta"] { color: #aab2bd; }
78: QLabel[run_role="detail"] { color: #aab2bd; }
79: QLabel[run_role="error"] { color: #c96f6f; }
80: QLabel#job_empty_state { color: #aab2bd; }
81: QLabel#job_session_notice { color: #98a0aa; }
82: """
83: 
84: #: Truthful empty state (section 2.2 — exact mandated text).
85: EMPTY_STATE_TEXT = "No jobs have been run in this session."
86: 
87: #: The session-only limitation, visible in the UI (sections 2.2 and 5).
88: SESSION_NOTICE_TEXT = (
89:     "History is held in memory for this application session only; it "
90:     "is not persisted."
91: )
92: 
93: 
94: def _format_moment(moment) -> str:
95:     """Operator-visible timestamp rendering; None becomes an em dash."""
96:     if moment is None:
97:         return "—"
98:     return format_checked_at(moment)
99: 
100: 
101: def _format_duration(duration_seconds: float | None) -> str:
102:     if duration_seconds is None:
103:         return "Duration: —"
104:     return f"Duration: {duration_seconds:.3f} s"
105: 
106: 
107: class JobCenterPage(QWidget):
108:     """The Job Center: one registered task, explicit runs, real history."""
109: 
110:     def __init__(
111:         self,
112:         parent: QWidget | None = None,
113:         controller: JobController | None = None,
114:     ) -> None:
115:         super().__init__(parent)
116:         self.setObjectName("job_center_page")
117:         self.setProperty("nav_id", "job_center")
118:         self.setStyleSheet(_PAGE_STYLE_SHEET)
119: 
120:         #: Injectable controller (test seam). Construction NEVER starts
121:         #: a job — only an explicit click does (section 4).
122:         self._controller = controller if controller is not None else JobController(self)
123: 
124:         outer = QVBoxLayout(self)
125:         outer.setContentsMargins(0, 0, 0, 0)
126:         outer.setSpacing(0)
127: 
128:         # A scrollable content area keeps the page readable at the
129:         # 1024x640 minimum (section 2.3 pattern from M02); horizontal
130:         # scrolling is off.
131:         scroll = QScrollArea(self)
132:         scroll.setObjectName("job_center_scroll")
133:         scroll.setWidgetResizable(True)
134:         scroll.setFrameShape(QFrame.Shape.NoFrame)
135:         scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
136:         outer.addWidget(scroll)
137: 
138:         content = QWidget()
139:         content.setObjectName("job_center_scroll_content")
140:         scroll.setWidget(content)
141: 
142:         layout = QVBoxLayout(content)
143:         layout.setContentsMargins(28, 24, 28, 24)
144:         layout.setSpacing(14)
145: 
146:         heading = QLabel("Job Center")
147:         heading.setObjectName("page_heading")
148:         layout.addWidget(heading)
149: 
150:         intro = QLabel(
151:             "The Job Center is a Workbench control-plane page for real, "
152:             "bounded, in-process tasks. It is not a capability domain: "
153:             "the seven capability statuses are unchanged, and nothing on "
154:             "this page is live external data."
155:         )
156:         intro.setObjectName("status_note")
157:         intro.setWordWrap(True)
158:         layout.addWidget(intro)
159: 
160:         for index, definition in enumerate(self._controller.registered_jobs()):
161:             layout.addWidget(self._build_task_card(definition, index))
162: 
163:         self._empty_state = QLabel(EMPTY_STATE_TEXT)
164:         self._empty_state.setObjectName("job_empty_state")
165:         self._empty_state.setWordWrap(True)
166:         layout.addWidget(self._empty_state)
167: 
168:         notice = QLabel(SESSION_NOTICE_TEXT)
169:         notice.setObjectName("job_session_notice")
170:         notice.setWordWrap(True)
171:         layout.addWidget(notice)
172: 
173:         self._history_container = QWidget()
174:         self._history_container.setObjectName("job_history_list")
175:         self._history_layout = QVBoxLayout(self._history_container)
176:         self._history_layout.setContentsMargins(0, 0, 0, 0)
177:         self._history_layout.setSpacing(10)
178:         layout.addWidget(self._history_container)
179: 
180:         layout.addStretch(1)
181: 
182:         self._controller.history_changed.connect(self._render_history)
183:         self._render_history()
184: 
185:     # ------------------------------------------------------------------
186:     # Task card
187:     # ------------------------------------------------------------------
188: 
189:     def _build_task_card(self, definition: JobDefinition, index: int) -> QFrame:
190:         card = QFrame(self)
191:         card.setObjectName(f"job_task_card_{index}")
192:         card.setProperty("card", "true")
193:         column = QVBoxLayout(card)
194:         column.setContentsMargins(16, 14, 16, 14)
195:         column.setSpacing(6)
196: 
197:         title = QLabel(definition.title)
198:         title.setObjectName(f"job_task_title_{index}")
199:         column.addWidget(title)
200: 
201:         identity = QLabel(
202:             f"Job ID: {definition.job_id}  ·  Version: {definition.version}"
203:         )
204:         identity.setObjectName(f"job_task_id_{index}")
205:         identity.setProperty("run_role", "meta")
206:         identity.setWordWrap(True)
207:         column.addWidget(identity)
208: 
209:         executor = QLabel(
210:             f"Executor: {definition.executor_kind.value} "
211:             "(in-process, bounded, single worker thread)  ·  Output: "
212:             f"{definition.output_type_name}  ·  Parameters: none"
213:         )
214:         executor.setObjectName(f"job_task_executor_{index}")
215:         executor.setProperty("run_role", "detail")
216:         executor.setWordWrap(True)
217:         column.addWidget(executor)
218: 
219:         capabilities = QLabel(
220:             "Capabilities: network no · MT5/broker no · filesystem-write "
221:             "no · subprocess/shell no"
222:             if not (
223:                 definition.network_capability
224:                 or definition.mt5_broker_capability
225:                 or definition.filesystem_write_capability
226:                 or definition.subprocess_shell_capability
227:             )
228:             else "Capabilities: this definition declares extended "
229:             "capabilities — inspect the registry before running."
230:         )
231:         capabilities.setObjectName(f"job_task_capabilities_{index}")
232:         capabilities.setProperty("run_role", "detail")
233:         capabilities.setWordWrap(True)
234:         column.addWidget(capabilities)
235: 
236:         button = QPushButton("Run diagnostics")
237:         button.setObjectName(
238:             "run_diagnostics_button" if index == 0
239:             else f"run_diagnostics_button_{index}"
240:         )
241:         button.setProperty("role", "job_action")
242:         button.setToolTip(
243:             "Explicitly run the registered in-process diagnostics task "
244:             "once. At most one run is active; a second start while a run "
245:             "is active is rejected as BLOCKED. Nothing is persisted."
246:         )
247:         button.clicked.connect(self._make_run_handler(definition.job_id))
248:         button_row = QHBoxLayout()
249:         button_row.setContentsMargins(0, 4, 0, 0)
250:         button_row.addWidget(button, 0)
251:         button_row.addStretch(1)
252:         column.addLayout(button_row)
253:         return card
254: 
255:     def _make_run_handler(self, job_id: str):
256:         def handler(_checked: bool = False) -> None:
257:             # GUI thread only; the controller enforces single-active-run.
258:             self._controller.start_run(job_id=job_id)
259: 
260:         return handler
261: 
262:     # ------------------------------------------------------------------
263:     # History rendering (derived from immutable records only)
264:     # ------------------------------------------------------------------
265: 
266:     @staticmethod
267:     def _set_state_style(label: QLabel, property_name: str, state: str) -> None:
268:         label.setProperty(property_name, state)
269:         label.style().unpolish(label)
270:         label.style().polish(label)
271: 
272:     def _clear_rows(self) -> None:
273:         while self._history_layout.count():
274:             item = self._history_layout.takeAt(0)
275:             widget = item.widget()
276:             if widget is not None:
277:                 widget.setParent(None)
278:                 widget.deleteLater()
279: 
280:     def _render_history(self) -> None:
281:         """Rebuild every row from the controller's records — newest first.
282: 
283:         Rows are replaced, never accumulated, and every visible value
284:         comes from an actual immutable run record (sections 2.2 and 3).
285:         """
286:         self._clear_rows()
287:         history = self._controller.history()
288:         self._empty_state.setVisible(not history)
289:         for index, run in enumerate(reversed(history)):
290:             self._history_layout.addWidget(self._build_run_row(run, index))
291: 
292:     def _build_run_row(self, run: JobRun, index: int) -> QFrame:
293:         row = QFrame()
294:         row.setObjectName(f"job_run_row_{index}")
295:         row.setProperty("card", "true")
296:         column = QVBoxLayout(row)
297:         column.setContentsMargins(16, 12, 16, 12)
298:         column.setSpacing(4)
299: 
300:         header = QHBoxLayout()
301:         header.setContentsMargins(0, 0, 0, 0)
302:         header.setSpacing(10)
303:         state = QLabel(run.state.value)
304:         state.setObjectName(f"job_run_state_{index}")
305:         state.setProperty("role", "status")
306:         self._set_state_style(state, "job_state", run.state.value)
307:         header.addWidget(state)
308:         job = QLabel(f"{run.job_id} v{run.job_version}")
309:         job.setObjectName(f"job_run_job_{index}")
310:         job.setProperty("run_role", "meta")
311:         job.setWordWrap(True)
312:         header.addWidget(job, 1)
313:         run_id = QLabel(f"Run: {run.run_id}")
314:         run_id.setObjectName(f"job_run_id_{index}")
315:         run_id.setProperty("run_role", "id")
316:         header.addWidget(run_id)
317:         column.addLayout(header)
318: 
319:         times = QLabel(
320:             f"Created: {_format_moment(run.created_at)}  ·  "
321:             f"Started: {_format_moment(run.started_at)}  ·  "
322:             f"Finished: {_format_moment(run.finished_at)}"
323:         )
324:         times.setObjectName(f"job_run_times_{index}")
325:         times.setProperty("run_role", "meta")
326:         times.setWordWrap(True)
327:         column.addWidget(times)
328: 
329:         duration = QLabel(_format_duration(run.duration_seconds))
330:         duration.setObjectName(f"job_run_duration_{index}")
331:         duration.setProperty("run_role", "meta")
332:         column.addWidget(duration)
333: 
334:         summary = QLabel(run.summary)
335:         summary.setObjectName(f"job_run_summary_{index}")
336:         summary.setProperty("run_role", "detail")
337:         summary.setWordWrap(True)
338:         column.addWidget(summary)
339: 
340:         if run.error_detail:
341:             # Safe error detail: the exception CLASS NAME only — never a
342:             # message, traceback, hostname, username or path (3.2).
343:             error = QLabel(f"Error: {run.error_detail}")
344:             error.setObjectName(f"job_run_error_{index}")
345:             error.setProperty("run_role", "error")
346:             error.setWordWrap(True)
347:             column.addWidget(error)
348:         return row

---

## Assistant

_Thinking:_

Key observation: `SESSION_NOTICE_TEXT` explicitly says "History is held in memory for this application session only; it is not persisted." Also the button tooltip says "Nothing is persisted." R8 says `SESSION_NOTICE_TEXT` unchanged. That's a direct false operator claim after M04. Also the page docstring says history not persisted. R8 §13 says "SESSION_NOTICE_TEXT unchanged (accepted R7 disposition; semantic tension flagged in §19)." The plan only flags it as residual risk, not a required correction. This is a strong finding: AC-018/AC-012/AC-008 truthfulness. Since the page is in the MODIFY allowlist, it can be corrected. The plan must require updating both the notice and the button tooltip (and docstring) to reflect persistence, or explicitly obtain Mission clarification. Note the tooltip is also in `job_center_page.py` and says "Nothing is persisted." The plan doesn't mention the tooltip at all. That's an additional missed operator-facing false claim. Severity HIGH/blocker for implementation because it would ship a false statement and likely fail AC-018's "failures visible" / truthful UI intent, and AC-019 regression (test_job_center_page.py may assert the notice text). Let me check test_job_center_page.py — R8 says "no edits to test_job_center_page.py" (not in allowlist). If the existing test asserts `SESSION_NOTICE_TEXT` text, changing the notice would break the test, and `test_job_center_page.py` is NOT in the allowlist. That's a critical scope conflict: M04 must update the notice for truthfulness, but cannot modify `test_job_center_page.py` because it's outside the 26-path allowlist. Let me check whether test_job_center_page.py asserts the notice. Let me read it.

This could be a genuine Mission/allowlist conflict: the Mission explicitly notes `job_center_page.py` says history is session-only and not persisted, but the allowlist does not include `tests/workbench/test_job_center_page.py`, which likely asserts that text. If M04 leaves the notice unchanged to keep the test passing, the UI lies. If M04 changes the notice, the existing test fails (AC-019 regression) and cannot be updated within the allowlist. That is a STOP condition requiring Mission revision. Let me verify by reading test_job_center_page.py.

Also check test_ui_smoke.py for ten navigation entries and maybe notice assertions.

Critical check: does the non-allowlisted `test_job_center_page.py` pin the "not persisted" notice?



**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\tests\\workbench\\test_job_center_page.py"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\tests\workbench\test_job_center_page.py, lines 1-487
1: """WB1-M03 AC-010/AC-011/AC-012 + page-level AC-005/AC-006/AC-013:
2: Job Center page rendering, the empty state, the lifecycle/state display,
3: the health-vs-job-state distinction and the window close guard.
4: 
5: Real Qt widgets on the offscreen platform — nothing is mocked. The
6: controller (and its registered callable) is injected through the fixed
7: test seam so every displayed value is verifiable; the production page
8: with the real collector is exercised too. Constructing the page never
9: starts a job; only an explicit click does.
10: """
11: 
12: from __future__ import annotations
13: 
14: import threading
15: import time
16: import unittest
17: from datetime import datetime
18: 
19: from PySide6.QtCore import Qt, QCoreApplication
20: from PySide6.QtWidgets import (
21:     QLabel,
22:     QApplication,
23:     QCheckBox,
24:     QListWidget,
25:     QProgressBar,
26:     QPushButton,
27:     QScrollArea,
28:     QStackedWidget,
29:     QWidget,
30: )
31: 
32: from quantforge_workbench.diagnostics import (
33:     CHECK_IDS,
34:     CheckResult,
35:     CheckStatus,
36:     DiagnosticsSnapshot,
37: )
38: from quantforge_workbench.domain.job_models import (
39:     JobDefinition,
40:     JobExecutorKind,
41:     JobState,
42: )
43: from quantforge_workbench.job_controller import (
44:     BLOCKED_ACTIVE_SUMMARY,
45:     FAILED_SUMMARY,
46:     INDETERMINATE_SUMMARY,
47:     JobController,
48: )
49: from quantforge_workbench.ui.main_window import (
50:     JOB_CLOSE_GUARD_MESSAGE,
51:     MINIMUM_WINDOW_SIZE,
52:     WorkbenchMainWindow,
53: )
54: from quantforge_workbench.ui.pages.job_center_page import (
55:     EMPTY_STATE_TEXT,
56:     SESSION_NOTICE_TEXT,
57:     JobCenterPage,
58: )
59: 
60: _QT_APPLICATION: QApplication | None = None
61: 
62: 
63: def setUpModule() -> None:
64:     global _QT_APPLICATION
65:     _QT_APPLICATION = QApplication.instance() or QApplication([])
66: 
67: 
68: def tearDownModule() -> None:
69:     global _QT_APPLICATION
70:     _QT_APPLICATION = None
71: 
72: 
73: FIXED_MOMENT = datetime(2026, 12, 4, 12, 0, 0).astimezone()
74: ALL_PASS = (CheckStatus.PASS,) * 5
75: 
76: 
77: def make_snapshot(
78:     statuses: tuple[CheckStatus, ...] = ALL_PASS,
79: ) -> DiagnosticsSnapshot:
80:     checks = tuple(
81:         CheckResult(check_id, f"Label for {check_id}", status, f"Evidence {check_id}")
82:         for check_id, status in zip(CHECK_IDS, statuses)
83:     )
84:     return DiagnosticsSnapshot(checks, FIXED_MOMENT)
85: 
86: 
87: def make_job(callable_, job_id: str = "test.page_job") -> JobDefinition:
88:     return JobDefinition(
89:         job_id=job_id,
90:         version="0.0.1",
91:         title="Injected test task",
92:         executor_kind=JobExecutorKind.IN_PROCESS_DIAGNOSTICS,
93:         callable=callable_,
94:         output_type_name="DiagnosticsSnapshot",
95:     )
96: 
97: 
98: def settle(controller: JobController, timeout: float = 10.0) -> bool:
99:     deadline = time.monotonic() + timeout
100:     while controller.is_active() and time.monotonic() < deadline:
101:         QCoreApplication.processEvents()
102:         time.sleep(0.002)
103:     QCoreApplication.processEvents()
104:     return not controller.is_active()
105: 
106: 
107: def pump(times: int = 3) -> None:
108:     for _ in range(times):
109:         QCoreApplication.processEvents()
110: 
111: 
112: class PageHarness(unittest.TestCase):
113:     """Base: a shown page with an injected controller, cleaned up safely."""
114: 
115:     def setUp(self) -> None:
116:         self.controllers: list[JobController] = []
117:         self.pages: list[JobCenterPage] = []
118:         self.pages_shown: list[JobCenterPage] = []
119: 
120:     def tearDown(self) -> None:
121:         # Never leave a worker thread running into the next test.
122:         for controller in self.controllers:
123:             deadline = time.monotonic() + 5.0
124:             while controller.is_active() and time.monotonic() < deadline:
125:                 QCoreApplication.processEvents()
126:                 time.sleep(0.002)
127:         for page in self.pages_shown:
128:             page.close()
129:         for page in self.pages:
130:             page.deleteLater()
131:         for controller in self.controllers:
132:             controller.deleteLater()
133:         pump(5)
134: 
135:     def build_page(self, controller: JobController | None = None) -> JobCenterPage:
136:         page = JobCenterPage(controller=controller)
137:         self.pages.append(page)
138:         page.show()
139:         pump()
140:         self.pages_shown.append(page)
141:         return page
142: 
143:     def build_controller(self, callable_, job_id: str = "test.page_job"):
144:         controller = JobController(jobs=(make_job(callable_, job_id),))
145:         self.controllers.append(controller)
146:         return controller
147: 
148:     # -- lookup helpers -------------------------------------------------
149:     @staticmethod
150:     def widget(parent: QWidget, object_name: str) -> QWidget | None:
151:         return parent.findChild(QWidget, object_name)
152: 
153:     def text(self, parent: QWidget, object_name: str) -> str:
154:         widget = self.widget(parent, object_name)
155:         self.assertIsNotNone(widget, f"missing widget {object_name}")
156:         return str(widget.text())  # type: ignore[union-attr]
157: 
158:     def run_rows(self, page: JobCenterPage) -> int:
159:         return sum(
160:             1
161:             for widget in page.findChildren(QWidget)
162:             if widget.objectName().startswith("job_run_row_")
163:         )
164: 
165:     def click_run(self, page: JobCenterPage) -> None:
166:         button = self.widget(page, "run_diagnostics_button")
167:         self.assertIsNotNone(button)
168:         button.click()  # type: ignore[union-attr]
169:         pump()
170: 
171: 
172: class EmptyStateTests(PageHarness):
173:     """AC-010: truthful empty state; nothing auto-runs."""
174: 
175:     def test_empty_state_text_is_exact_and_visible(self) -> None:
176:         page = self.build_page(self.build_controller(lambda: make_snapshot()))
177:         empty = self.widget(page, "job_empty_state")
178:         self.assertIsNotNone(empty)
179:         self.assertEqual(empty.text(), EMPTY_STATE_TEXT)
180:         self.assertEqual(
181:             EMPTY_STATE_TEXT, "No jobs have been run in this session."
182:         )
183:         self.assertTrue(empty.isVisible())
184:         self.assertEqual(self.run_rows(page), 0)
185: 
186:     def test_session_only_notice_is_visible_and_exact(self) -> None:
187:         page = self.build_page(self.build_controller(lambda: make_snapshot()))
188:         notice = self.widget(page, "job_session_notice")
189:         self.assertIsNotNone(notice)
190:         self.assertEqual(notice.text(), SESSION_NOTICE_TEXT)
191:         self.assertEqual(
192:             SESSION_NOTICE_TEXT,
193:             "History is held in memory for this application session only; "
194:             "it is not persisted.",
195:         )
196:         self.assertTrue(notice.isVisible())
197: 
198:     def test_no_job_runs_at_page_construction_or_import(self) -> None:
199:         calls: list = []
200: 
201:         def counting() -> DiagnosticsSnapshot:
202:             calls.append(1)
203:             return make_snapshot()
204: 
205:         controller = self.build_controller(counting)
206:         self.build_page(controller)
207:         pump(5)
208:         self.assertEqual(calls, [])  # zero collector invocations
209:         self.assertEqual(controller.history(), ())
210:         self.assertFalse(controller.is_active())
211: 
212:     def test_production_task_card_shows_the_registered_job(self) -> None:
213:         controller = JobController()
214:         self.controllers.append(controller)
215:         page = self.build_page(controller)
216:         self.assertIn("Local Runtime Diagnostics", self.text(page, "job_task_title_0"))
217:         identity = self.text(page, "job_task_id_0")
218:         self.assertIn("workbench.runtime_diagnostics", identity)
219:         self.assertIn("1.0.0", identity)
220:         executor = self.text(page, "job_task_executor_0")
221:         self.assertIn("IN_PROCESS_DIAGNOSTICS", executor)
222:         capabilities = self.text(page, "job_task_capabilities_0")
223:         self.assertIn("network no", capabilities)
224:         self.assertIn("subprocess/shell no", capabilities)
225: 
226:     def test_page_has_exactly_one_run_button_and_no_progress_controls(self) -> None:
227:         page = self.build_page(self.build_controller(lambda: make_snapshot()))
228:         buttons = page.findChildren(QPushButton)
229:         self.assertEqual(len(buttons), 1)
230:         self.assertEqual(buttons[0].text(), "Run diagnostics")
231:         self.assertEqual(buttons[0].objectName(), "run_diagnostics_button")
232:         self.assertEqual(page.findChildren(QProgressBar), [])
233:         self.assertEqual(page.findChildren(QCheckBox), [])
234: 
235:     def test_no_fabricated_metrics_are_displayed(self) -> None:
236:         page = self.build_page(self.build_controller(lambda: make_snapshot()))
237:         full_text = " ".join(
238:             str(label.text())
239:             for label in page.findChildren(QLabel)
240:             if label.text()
241:         )
242:         for banned in (
243:             "queue depth",
244:             "success rate",
245:             "throughput",
246:             "%",
247:             "jobs run today",
248:         ):
249:             self.assertNotIn(banned, full_text.lower())
250: 
251: 
252: class RunDisplayTests(PageHarness):
253:     """AC-011: run identity, lifecycle, timestamps, duration, result, error."""
254: 
255:     def test_passed_run_renders_every_required_field(self) -> None:
256:         controller = self.build_controller(lambda: make_snapshot())
257:         page = self.build_page(controller)
258:         self.click_run(page)
259:         self.assertTrue(settle(controller))
260:         pump()
261:         self.assertFalse(self.widget(page, "job_empty_state").isVisible())  # type: ignore[union-attr]
262:         self.assertEqual(self.text(page, "job_run_state_0"), "PASSED")
263:         job_label = self.text(page, "job_run_job_0")
264:         self.assertIn("test.page_job", job_label)
265:         self.assertIn("v0.0.1", job_label)
266:         run_label = self.text(page, "job_run_id_0")
267:         self.assertTrue(run_label.startswith("Run: "))
268:         self.assertGreater(len(run_label), len("Run: "))
269:         times = self.text(page, "job_run_times_0")
270:         for part in ("Created:", "Started:", "Finished:"):
271:             self.assertIn(part, times)
272:         self.assertNotIn("—", times)  # all three moments present
273:         duration = self.text(page, "job_run_duration_0")
274:         self.assertTrue(duration.startswith("Duration: "))
275:         self.assertNotEqual(duration, "Duration: —")
276:         summary = self.text(page, "job_run_summary_0")
277:         self.assertIn("Runtime Health: HEALTHY", summary)
278:         self.assertIn("PASS: 5", summary)
279:         self.assertEqual(self.run_rows(page), 1)
280: 
281:     def test_rows_are_newest_first_and_replaced_not_accumulated(self) -> None:
282:         controller = self.build_controller(lambda: make_snapshot())
283:         page = self.build_page(controller)
284:         seen_ids = []
285:         for _ in range(3):
286:             run = controller.start_run()
287:             self.assertTrue(settle(controller))
288:             pump()
289:             seen_ids.append(str(run.run_id))
290:             self.assertEqual(self.run_rows(page), len(seen_ids))
291:         # Row 0 shows the newest run; the oldest is last.
292:         self.assertIn(seen_ids[-1], self.text(page, "job_run_id_0"))
293:         self.assertIn(seen_ids[0], self.text(page, "job_run_id_2"))
294: 
295:     def test_failed_run_shows_safe_class_name_only(self) -> None:
296:         def raiser() -> DiagnosticsSnapshot:
297:             raise RuntimeError("secret-message-must-not-render")
298: 
299:         controller = self.build_controller(raiser)
300:         page = self.build_page(controller)
301:         self.click_run(page)
302:         self.assertTrue(settle(controller))
303:         pump()
304:         self.assertEqual(self.text(page, "job_run_state_0"), "FAILED")
305:         self.assertEqual(
306:             self.text(page, "job_run_summary_0"), FAILED_SUMMARY
307:         )
308:         self.assertEqual(
309:             self.text(page, "job_run_error_0"), "Error: RuntimeError"
310:         )
311:         rendered = " ".join(
312:             str(label.text())
313:             for label in page.findChildren(QLabel)
314:             if label.text()
315:         )
316:         self.assertNotIn("secret-message-must-not-render", rendered)
317:         self.assertNotIn("Traceback", rendered)
318: 
319:     def test_blocked_second_start_is_displayed(self) -> None:
320:         gate = threading.Event()
321: 
322:         def blocking() -> DiagnosticsSnapshot:
323:             gate.wait(5.0)
324:             return make_snapshot()
325: 
326:         controller = self.build_controller(blocking)
327:         page = self.build_page(controller)
328:         self.click_run(page)  # run 1 starts
329:         # Wait until the worker confirmed (PREPARED -> RUNNING) so the
330:         # second click is rejected against a demonstrably active run.
331:         deadline = time.monotonic() + 5.0
332:         while (
333:             controller.history()[0].state is JobState.PREPARED
334:             and time.monotonic() < deadline
335:         ):
336:             pump(1)
337:             time.sleep(0.002)
338:         self.assertIs(controller.history()[0].state, JobState.RUNNING)
339:         self.click_run(page)  # rejected while active
340:         pump()
341:         self.assertEqual(self.run_rows(page), 2)
342:         self.assertEqual(self.text(page, "job_run_state_0"), "BLOCKED")
343:         self.assertEqual(
344:             self.text(page, "job_run_summary_0"), BLOCKED_ACTIVE_SUMMARY
345:         )
346:         self.assertEqual(self.text(page, "job_run_state_1"), "RUNNING")
347:         gate.set()
348:         self.assertTrue(settle(controller))
349:         pump()
350:         self.assertEqual(self.text(page, "job_run_state_1"), "PASSED")
351:         self.assertEqual(self.text(page, "job_run_state_0"), "BLOCKED")
352: 
353:     def test_indeterminate_run_is_displayed_truthfully(self) -> None:
354:         controller = self.build_controller(lambda: None)  # invalid payload
355:         page = self.build_page(controller)
356:         self.click_run(page)
357:         self.assertTrue(settle(controller))
358:         pump()
359:         self.assertEqual(self.text(page, "job_run_state_0"), "INDETERMINATE")
360:         self.assertEqual(
361:             self.text(page, "job_run_summary_0"), INDETERMINATE_SUMMARY
362:         )
363: 
364:     def test_job_state_and_runtime_health_are_distinct_widgets(self) -> None:
365:         # AC-005 at the UI level: a NOT READY runtime is still PASSED.
366:         not_ready = make_snapshot(
367:             (CheckStatus.PASS, CheckStatus.PASS, CheckStatus.FAIL,
368:              CheckStatus.PASS, CheckStatus.PASS)
369:         )
370:         controller = self.build_controller(lambda: not_ready)
371:         page = self.build_page(controller)
372:         self.click_run(page)
373:         self.assertTrue(settle(controller))
374:         pump()
375:         state = self.widget(page, "job_run_state_0")
376:         summary = self.widget(page, "job_run_summary_0")
377:         self.assertEqual(state.text(), "PASSED")
378:         self.assertIn("Runtime Health: NOT READY", summary.text())  # type: ignore[union-attr]
379:         self.assertIn("FAIL: 1", summary.text())  # type: ignore[union-attr]
380:         self.assertNotEqual(state.text(), summary.text())
381: 
382: 
383: class WindowIntegrationTests(PageHarness):
384:     """AC-012 + AC-013: routing, close guard and thread-safe lifetime."""
385: 
386:     def test_job_center_is_second_navigation_entry_and_routes(self) -> None:
387:         window = WorkbenchMainWindow()
388:         self.addCleanup(window.deleteLater)
389:         sidebar = window.findChild(QListWidget, "navigation_list")
390:         stack = window.findChild(QStackedWidget, "page_stack")
391:         self.assertEqual(sidebar.count(), 10)
392:         self.assertEqual(sidebar.item(1).text(), "Job Center")
393:         self.assertEqual(stack.count(), 10)
394:         sidebar.setCurrentRow(1)
395:         pump(2)
396:         self.assertEqual(stack.currentIndex(), 1)
397:         page = stack.currentWidget()
398:         self.assertIsInstance(page, JobCenterPage)
399:         self.assertEqual(page.property("nav_id"), "job_center")
400: 
401:     def test_close_is_rejected_while_a_run_is_active_and_allowed_after(self) -> None:
402:         gate = threading.Event()
403: 
404:         def blocking() -> DiagnosticsSnapshot:
405:             gate.wait(5.0)
406:             return make_snapshot()
407: 
408:         controller = JobController(jobs=(make_job(blocking),))
409:         self.controllers.append(controller)
410:         window = WorkbenchMainWindow(job_controller=controller)
411:         self.addCleanup(window.close)
412:         self.addCleanup(window.deleteLater)
413:         window.show()
414:         pump(2)
415:         page = window.page_stack.widget(1)
416:         button = page.findChild(QPushButton, "run_diagnostics_button")
417:         button.click()
418:         pump()
419:         self.assertTrue(controller.is_active())
420:         # Close while the worker is active: rejected with a clear message.
421:         window.close()
422:         pump()
423:         self.assertTrue(window.isVisible())
424:         status = window.statusBar().currentMessage()
425:         self.assertEqual(status, JOB_CLOSE_GUARD_MESSAGE)
426:         # A second start while active is BLOCKED, never queued.
427:         blocked = controller.start_run()
428:         self.assertIs(blocked.state, JobState.BLOCKED)
429:         gate.set()
430:         self.assertTrue(settle(controller))
431:         # Cleanup confirmed: closing is now accepted.
432:         window.close()
433:         pump()
434:         self.assertFalse(window.isVisible())
435: 
436:     def test_close_is_accepted_when_no_run_is_active(self) -> None:
437:         window = WorkbenchMainWindow()
438:         self.addCleanup(window.deleteLater)
439:         window.show()
440:         pump()
441:         self.assertFalse(window.job_controller.is_active())
442:         window.close()
443:         pump()
444:         self.assertFalse(window.isVisible())
445: 
446:     def test_worker_cleanup_lets_the_next_run_start(self) -> None:
447:         controller = self.build_controller(lambda: make_snapshot())
448:         page = self.build_page(controller)
449:         self.click_run(page)
450:         self.assertTrue(settle(controller))
451:         self.assertIsNone(controller._thread)
452:         self.assertIsNone(controller._worker)
453:         # The page stayed responsive: a second explicit run works.
454:         self.click_run(page)
455:         self.assertTrue(settle(controller))
456:         self.assertEqual(len(controller.history()), 2)
457: 
458:     def test_page_is_readable_at_minimum_size(self) -> None:
459:         window = WorkbenchMainWindow()
460:         self.addCleanup(window.close)
461:         self.addCleanup(window.deleteLater)
462:         window.resize(MINIMUM_WINDOW_SIZE)
463:         window.show()
464:         pump(2)
465:         sidebar = window.findChild(QListWidget, "navigation_list")
466:         sidebar.setCurrentRow(1)
467:         pump(2)
468:         page = window.page_stack.widget(1)
469:         scroll = page.findChild(QScrollArea)
470:         self.assertIsNotNone(scroll)
471:         self.assertEqual(
472:             scroll.horizontalScrollBarPolicy(),
473:             Qt.ScrollBarPolicy.ScrollBarAlwaysOff,
474:         )
475:         content = scroll.widget()
476:         self.assertLessEqual(content.width(), scroll.viewport().width() + 1)
477:         # The empty state and the notice remain readable (laid out).
478:         empty = page.findChild(QWidget, "job_empty_state")
479:         notice = page.findChild(QWidget, "job_session_notice")
480:         self.assertIsNotNone(empty)
481:         self.assertIsNotNone(notice)
482:         self.assertGreater(empty.height(), 0)
483:         self.assertGreater(notice.height(), 0)
484: 
485: 
486: if __name__ == "__main__":
487:     unittest.main()

---

## Assistant

_Thinking:_

Confirmed: `test_job_center_page.py` lines 186-196 assert exact `SESSION_NOTICE_TEXT` = "History is held in memory for this application session only; it is not persisted." This test file is NOT in the 26-path allowlist. R8 says "no edits to `test_job_center_page.py`" and "SESSION_NOTICE_TEXT unchanged." This is a direct conflict: M04 persistence makes the notice false, and the test pins the false text. To fix truthfulness, the test must change; but the test is outside allowlist → STOP condition. Alternatively, leave the false notice → AC-018/truthfulness violation. This is a major finding / blocker requiring Mission v0.2.0 and renewed Owner approval, or an explicit Owner-accepted carve-out. This is exactly the kind of scope conflict the review must catch. Severity: BLOCKER (scope/allowlist conflict).

Also, the button tooltip says "Nothing is persisted" (line 245). It may not be asserted by tests, but it is an operator-facing false claim. The plan doesn't mention it. Additional finding.

Also, `test_job_center_page.py` line 391 asserts 10 nav entries, line 392 Job Center second. M04 must keep. Fine.

Also, `test_job_center_page.py` `test_no_fabricated_metrics_are_displayed` bans "%". If M04 adds any percentage, fail. Not relevant.

Also, `test_job_center_page.py` `test_page_is_readable_at_minimum_size` requires notice visible. If M04 removes notice, test fails. So leaving notice but changing text to "History is persisted..." still passes visibility, but exact text assertion fails. Since test not in allowlist, blocker.

Wait — is `test_job_center_page.py` perhaps not run by the suite? It is in tests/workbench and `unittest discover` will run it. So yes, AC-019 full suite would fail if notice text changes. The plan's R8 says "no edits to test_job_center_page.py" (retained R7 correction) and "SESSION_NOTICE_TEXT unchanged." So the plan deliberately avoids the conflict by keeping a false operator claim. This is a truthfulness violation. The Mission §2 starting point explicitly says the page "explicitly tells the operator that history is session-only and is not persisted." The Mission's §4.1 includes persistence. The Mission's §3.3 says "For the current Job Center presentation and in-memory controller, load/display the newest 50 records..." It seems the Mission anticipated updating the page. But the allowlist doesn't include the test. This is a genuine Mission design gap. The review should flag as BLOCKER: Mission v0.1.0 is internally inconsistent; requires v0.2.0 to add `tests/workbench/test_job_center_page.py` to MODIFY (27 paths) or explicitly authorize the text change + test update. The user said "Do not change Mission, ACs, paths, schema or dependencies." So I just report the blocker, not change it.

This is probably the most important finding.

Now let me also check `test_ui_smoke.py` for exact 10 nav and storage status; maybe no conflict. And `app.py` for composition. Also check `diagnostics.py` for `DiagnosticsSnapshot` serialization fields (checks, checked_at) to assess serializer design. And maybe check `nav` items for last page settings. Let me read app.py, test_ui_smoke.py (maybe large; use limit), and navigation.py. Also `domain/capability_registry.py` for seven statuses. Let me read app.py and test_ui_smoke.py.

Now app composition, UI smoke expectations, and the navigation/settings surface implied by the plan.





**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\src\\quantforge_workbench\\app.py"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\app.py, lines 1-59
1: """Application assembly for the QUANTFORGE Workbench.
2: 
3: This module wires the Qt application object to the main window. It exposes
4: factory functions only: importing this module never creates a GUI object,
5: opens a window or starts an event loop. All such work happens when
6: :func:`run` is called from the command-line entry point.
7: 
8: Normal startup requires no network access, cloud service, telemetry,
9: account login or QUANTFORGE server (Mission WB1-M01 section 3).
10: """
11: 
12: from __future__ import annotations
13: 
14: import sys
15: from typing import Sequence
16: 
17: from PySide6.QtWidgets import QApplication, QWidget
18: 
19: from . import APP_NAME
20: from .ui.main_window import WorkbenchMainWindow
21: 
22: __all__ = [
23:     "APP_NAME",
24:     "WorkbenchMainWindow",
25:     "create_application",
26:     "create_main_window",
27:     "run",
28:     "main",
29: ]
30: 
31: 
32: def create_application(argv: Sequence[str] | None = None) -> QApplication:
33:     """Create the single :class:`QApplication`, or return the existing one."""
34:     existing = QApplication.instance()
35:     if existing is not None:
36:         return existing
37:     return QApplication(list(argv) if argv is not None else [APP_NAME])
38: 
39: 
40: def create_main_window(parent: QWidget | None = None) -> WorkbenchMainWindow:
41:     """Construct the Workbench main window. The window is not shown here."""
42:     return WorkbenchMainWindow(parent)
43: 
44: 
45: def run(argv: Sequence[str] | None = None) -> int:
46:     """Create the application, show the main window and run the event loop.
47: 
48:     Returns the event-loop exit code. This is the only function that starts
49:     the GUI; it is invoked exclusively from ``main()`` / ``__main__``.
50:     """
51:     application = create_application(argv)
52:     window = create_main_window()
53:     window.show()
54:     return application.exec()
55: 
56: 
57: def main() -> int:
58:     """Console entry point used by ``python -m quantforge_workbench``."""
59:     return run(sys.argv)

**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\src\\quantforge_workbench\\ui\\navigation.py"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\ui\navigation.py, lines 1-75
1: """Navigation model for the Workbench shell (M01 §2.2, extended by M03 §2.1).
2: 
3: Exactly ten entries in the mandated order: Dashboard, Job Center, the
4: seven capability domains in registry order, then System Status. The seven
5: domain labels are taken from the capability registry and are not redefined
6: here, so the sidebar, the Dashboard and the registry can never drift
7: apart. The Job Center entry (Mission WB1-M03 section 2.1) is a
8: cross-cutting control-plane page, NOT an eighth capability domain: it is
9: inserted immediately after Dashboard, it is absent from the capability
10: registry and it never mutates the seven capability records.
11: """
12: 
13: from __future__ import annotations
14: 
15: from dataclasses import dataclass
16: from typing import Final
17: 
18: from ..domain.capability_registry import CAPABILITIES
19: 
20: #: Navigation identifier of the Dashboard entry (structural page, not a capability).
21: DASHBOARD_NAV_ID: Final[str] = "dashboard"
22: 
23: #: Navigation identifier of the Job Center entry (Mission WB1-M03 §2.1:
24: #: control-plane page, not a capability domain).
25: JOB_CENTER_NAV_ID: Final[str] = "job_center"
26: 
27: #: Navigation identifier of the System Status entry (structural page, not a capability).
28: SYSTEM_STATUS_NAV_ID: Final[str] = "system_status"
29: 
30: DASHBOARD_LABEL: Final[str] = "Dashboard"
31: JOB_CENTER_LABEL: Final[str] = "Job Center"
32: SYSTEM_STATUS_LABEL: Final[str] = "System Status"
33: 
34: 
35: @dataclass(frozen=True)
36: class NavItem:
37:     """One navigation entry.
38: 
39:     ``kind`` selects the page implementation: ``"dashboard"``,
40:     ``"job_center"``, ``"capability"`` or ``"system_status"``. ``nav_id``
41:     is the capability id for capability entries and a fixed identifier
42:     for the three structural entries. ``label`` is the visible sidebar
43:     text.
44:     """
45: 
46:     nav_id: str
47:     label: str
48:     kind: str
49: 
50: 
51: def build_nav_items() -> tuple[NavItem, ...]:
52:     """Return the ten navigation entries in the mandated order."""
53:     items: list[NavItem] = [
54:         NavItem(nav_id=DASHBOARD_NAV_ID, label=DASHBOARD_LABEL, kind="dashboard"),
55:         # Mission WB1-M03 section 2.1: Job Center immediately after
56:         # Dashboard; the relative order and labels of the nine existing
57:         # entries (Dashboard first, System Status last) are preserved.
58:         NavItem(nav_id=JOB_CENTER_NAV_ID, label=JOB_CENTER_LABEL, kind="job_center"),
59:     ]
60:     for capability in CAPABILITIES:
61:         items.append(
62:             NavItem(
63:                 nav_id=capability.capability_id,
64:                 label=capability.title,
65:                 kind="capability",
66:             )
67:         )
68:     items.append(
69:         NavItem(nav_id=SYSTEM_STATUS_NAV_ID, label=SYSTEM_STATUS_LABEL, kind="system_status")
70:     )
71:     return tuple(items)
72: 
73: 
74: #: The complete, immutable navigation model consumed by the main window.
75: NAV_ITEMS: Final[tuple[NavItem, ...]] = build_nav_items()

---

## Assistant

_Thinking:_

Now, the plan's Settings key `ui.last_selected_nav_id` is "Enum from current NAV_ITEMS IDs" default `dashboard`. NAV_ITEMS includes capability IDs, job_center, dashboard, system_status. Fine.

But `main_window.py` currently sets `navigation_list.setCurrentRow(0)` and doesn't restore last page. M04 will modify main_window. The plan says settings dialog and last-page/window-size. But the plan doesn't specify how main_window persists the current page on navigation change and window size on close, or how it handles the `ui.last_selected_nav_id` validation. That's a design gap but could be implementation detail. AC-007 requires working preferences. The plan's §13 just says "Settings and Audit dialogs added via menus; no sidebar change." It doesn't describe the wiring for last-page restore or window-size save/restore. This is a completeness gap: AC-007 may not be satisfiable without a concrete design (when to save, how to validate, how to avoid saving during startup, how to handle restored size bounds, how to handle settings write failure in closeEvent without contradicting the close guard). Severity MEDIUM. The plan's test plan has no specific R8 test for `ui.last_selected_nav_id` or window size save/restore except R8-T19 settings validation and R8-T22 Windows GUI. The user's mandatory item 1 expects AC traceability. This is another gap.

Also, the plan's Settings dialog says "exposes only the two operator preferences." The Mission §3.5 says the dialog exposes only the two operator preferences; internal nav/size values updated by app code. The plan's §12 lists all five keys. Good. But the plan doesn't specify when `ui.last_selected_nav_id` / window size are written: only when the corresponding boolean is enabled. Mission §3.5 says "Internal value used only when the prior option is enabled." The plan doesn't restate that invariant. Minor.

Also, Mission §3.5: "Settings changes must persist and append `settings.changed` in one transaction. Failed writes must leave the previous persisted setting active and display a clear error." The plan's §12 says settings keys/event types unchanged, but doesn't specify atomicity for settings or failure UI. §15 failure matrix doesn't include settings write failure except "Later persistence failure". §19 doesn't mention settings failure. AC-006 and AC-018 require. The plan's test plan R8-T19 "Settings validation/boundaries" doesn't include atomic rollback or failure UI. This is a traceability gap. Severity MEDIUM/HIGH.

Also, Mission §3.6: event payload schema version and explicitly allowlisted JSON payload. The plan says "Event payload schema version" in §12? It says "Event types unchanged" but doesn't define payload schema version or payload allowlists per event. AC-014 requires positive/negative payload validation. The plan's `domain/audit_events.py` role is "Event contracts" and "Fixed event/payload allowlist," but no payload schema details. This is a design gap: without exact payload keys/types per event, AC-014 cannot be verified. Severity MEDIUM/HIGH.

Also, Mission §3.6: "Database triggers must reject application-level UPDATE and DELETE against `audit_events`." The plan says "Audit UPDATE/DELETE rejected" R8-T18, and matrix role "Append-only; newest 200." But no trigger DDL. Same schema gap.

Also, Mission §3.2: "A database whose schema version is newer than the application supports must be rejected clearly; do not downgrade, overwrite or recreate it." The plan says "newer rejected" in matrix and R8-T? "four migration tests" in AC-003 planned verification, but no R8 test ID. Gap.

Also, Mission §3.8: "Database open or migration failure: show a safe startup error and stop application startup with a non-zero exit code." The plan's §15 says "Migration partial/newer version | Rollback/reject; no recreate | Fail closed," but doesn't specify the non-zero exit code / safe startup error. AC-018 requires visible fail-closed. The plan's `app.py` role "Compose DB/services/UI" but no design for startup failure path. This is a gap: `app.run()` currently returns `application.exec()`; if DB open fails, how does it show a safe error and return non-zero without creating a window? The plan doesn't specify. Severity MEDIUM/HIGH.

Also, Mission §3.7: "Construct and inject the services at application startup; importing modules must not open a database or create files." The plan's `app.py` role says "No import-time I/O." Good, but no concrete composition order: QApplication must exist before dialogs; DB open before main window; failure dialog requires QApplication. The plan doesn't specify. Gap.

Also, Mission §3.3: "The initial PREPARED record plus its audit event must commit successfully before the worker is launched. If that initial write fails, do not start the task." The plan's R8-T14 covers collector call count zero. But the design of `JobController.start_run()` currently creates the PREPARED record and immediately calls `_launch_worker`. If persistence fails, it must not launch, and the returned `JobRun` should reflect BLOCKED or not? Mission §3.8 says "Initial PREPARED persistence failure: do not launch the Job worker." The plan's §15 says "Initial PREPARED failure | No launch; BLOCKED in-memory; NOT SAVED | Fail closed." But `JobRun` has no "NOT SAVED" field. Also, does it create a BLOCKED record or leave PREPARED? The plan says "BLOCKED in-memory" but M03 `start_run` returns a `JobRun`; if it returns BLOCKED, a BLOCKED record may need persistence/audit (which failed), so cannot persist. The plan doesn't define the return contract. This is a significant gap. Severity HIGH. The implementer would have to invent behavior. The plan must specify:
- `start_run` return value on persistence failure (e.g., a PREPARED record with controller-side persistence_state=NOT_SAVED and storage_health=DEGRADED, or a BLOCKED record not persisted).
- UI display and subsequent state-changing operations disabled.
- Whether the failed record appears in history (M03 behavior says a BLOCKED record is created for rejected starts; here the start wasn't rejected, persistence failed).
- How the controller signals `start_failed` and who owns the UI message.

This is a real blocker-level design gap for AC-010/AC-018.

Also, AC-011: "A Job state transition and its audit event are one atomic transaction." The plan's §12 says "same transaction" for terminal pairs. But the controller's in-memory transition happens before/after DB transaction? Mission §3.3 says "Subsequent state changes are persisted by the GUI-thread controller after it consumes the actual worker signal." The plan's §11 says "Handlers drain mailbox; finished is final backstop." But the ordering between in-memory `transition_run` and DB transaction is unspecified. If DB transaction fails, Mission §3.8 says "preserve the actual in-memory task outcome, mark persistence state NOT SAVED." So in-memory transition must happen even if DB fails. The plan's §12 says "same transaction" for state row and event; but the in-memory record update is separate. The plan doesn't specify the sequence: apply in-memory transition, then attempt DB transaction; on failure set NOT SAVED/DEGRADED. Or attempt DB transaction first, then in-memory. The latter would lose the actual outcome on failure. The plan needs explicit ordering. Severity HIGH.

Also, the plan's §9 mailbox outcome and §12 persistence interplay: if the worker outcome is applied to in-memory, then DB write fails, the record is terminal in memory but NOT SAVED. The UI must show NOT SAVED. The plan doesn't define the UI representation (no `JobRun` field). Gap.

Also, AC-012: "All Job rows remain stored while the UI/controller displays no more than the latest 50 rows." The plan says "All rows retained; UI latest 50." But the controller's in-memory history is capped at 50 with eviction. On startup, it hydrates newest 50 from DB. If a new run occurs, `_append` evicts oldest terminal from memory, but DB retains. Good. However, the plan doesn't specify the hydration path: `JobController` currently starts with empty history; M04 must load newest 50 from the repository at startup. The plan's `workbench_services.py` role "Composition/recovery" and `sqlite_job_run_repository.py` "50 bound" but no explicit `load_newest(50)` port or controller hydration design. AC-012 and AC-020 require restored records. Gap. Severity MEDIUM/HIGH.

Also, AC-013: Startup recovery. The plan says "Startup recovery: stale PREPARED/RUNNING → INDETERMINATE, truthful finish, no duration/result, `job.recovered_indeterminate`, no auto-run." But it doesn't specify the recovery transaction's interaction with the latest-50 hydration order: recovery before hydration, so recovered records appear. It doesn't specify whether recovery updates `finished_at` to startup time (truthful) and whether `started_at` is preserved for RUNNING rows. Mission §3.4: "Set a truthful finish timestamp. Do not invent a duration or a result when the evidence is incomplete." For a RUNNING row, `started_at` is known; `finished_at` = startup time is truthful? It's not the actual finish; it's the recovery time. Mission says "Set a truthful finish timestamp" — ambiguous; could be recovery time. The plan says "truthful finish." Not precise. Minor.

Also, AC-013 says "no fabricated result/duration." The recovered INDETERMINATE must have `duration_seconds=None`. The plan says "no duration/result." Good. But `JobRun.INDETERMINATE` allows `started_at` and `duration_seconds`; the repository must write NULL. The plan doesn't define schema nullability. Gap.

Also, the plan's §12 says "Summary NUL rejected by migration CHECK and repository validation; `job_models.py` unchanged." But SQLite `TEXT` can contain NUL; a CHECK `instr(summary, char(0)) = 0` is needed. The plan says CHECK. Fine.

Also, the plan's §12 says "Typed JSON serializer; no pickle." But `DiagnosticsSnapshot` contains `CheckResult` with `check_id`, `label`, `status` (enum), `detail`, and `checked_at` (datetime). The serializer must handle enum and datetime; versioned schema. The plan doesn't define. Gap.

Also, the plan's §12 says "Settings keys unchanged" but doesn't define JSON value encoding/versioning, allowed types, defaults, or repository atomicity. Gap.

Also, the plan's §12 says "Event types unchanged" but doesn't define payload schema version or per-event payload keys. Gap.

Now, the user's mandatory item 3: "Review B1, T10 and B3 lifecycle/mailbox semantics." I need to evaluate these carefully.

B1: `start()` raises → ambiguous; retain refs; no T10; no second run; state PREPARED; `start_uncertain=True`; close guard engaged; resolution by later started/finished/outcome or restart recovery. This is fail-closed. But there is a subtle issue: `thread.start()` can raise `RuntimeError` if the thread is already running; but the controller only calls start once. If `start()` raises because the thread was already started (e.g., double call due to reentrancy), the thread may be running; retaining refs is correct. If `start()` raises because thread creation failed (e.g., resource exhaustion), the thread is not running; `isFinished()` may be False; no `finished` will ever come; the app is stuck until restart. The plan acknowledges. Could the controller use `thread.isRunning()`/`isFinished()` plus a bounded wait to distinguish? The plan explicitly rejects a "not executed" claim. Fail-closed is defensible, but the operational trap is a real risk. The plan's §19 flags. Not a blocker, but a residual risk. However, the plan says "Resolution only by later `started`/`finished`/outcome, or process restart + startup recovery." If `start()` failed due to resource exhaustion, no `finished`; restart recovery sees PREPARED row and converts to INDETERMINATE. Good. But the in-memory close guard prevents normal close, so the user cannot reach restart without killing the process. That is a UX/operational defect. The plan should specify an explicit, bounded, user-visible "start failed; close allowed after recording INDETERMINATE" path, but that would conflict with "no T10 without proof." Alternatively, the close guard could allow close with a warning if `start_uncertain` and the thread is demonstrably not running after a bounded wait — but that's a "not executed" claim the plan forbids. The Mission's stop condition says "a stale task can be auto-resumed, or a task can auto-run at startup" — no requirement to trap. The plan's choice is conservative. I'd flag as MEDIUM residual risk, not blocker.

T10: Conditions are reasonable. But condition 2 says "`isFinished() == True` after the real `finished` signal (or observed `finished` with `isFinished()==True`)." `QThread.finished` is emitted when `run()` returns; `isFinished()` is true. If `start()` raised and the thread never started, `isFinished()` is false. Good. But what if `start()` raised and the thread later starts (Qt may have queued the start before raising)? Then `finished` will come; latch may be unset if worker never entered; T10 → INDETERMINATE. Good. What if `start()` raised, thread never starts, and later `isFinished()` becomes true for some reason? A never-started QThread has `isFinished()` false; `wait()` returns true immediately for a never-started thread (per Qt docs). So T10 must not rely on `wait()`. The plan says that. Good. T10's summary "ended before entering callable" is truthful if latch unset and finished true. But if the worker's `started.emit` occurred before the latch set? The plan says latch set immediately before invoking callable, and `worker.run` emits `started` first, then sets latch? Wait, the plan says "The worker sets it immediately before invoking the callable." The current worker's `run()` first `self.started.emit(...)`, then try callable. If the latch is set after `started.emit`, then the GUI `_on_worker_started` could run before latch is set (if GUI is pumping). The plan's R8-T01 says "Latch set immediately before callable." It doesn't specify before or after `started.emit`. If `started.emit` is before latch, there is a window: GUI receives started, transitions to RUNNING, then thread fails before latch/callable; T10 condition 4 requires run still PREPARED, but it's RUNNING → T10 not allowed; `finished` handler terminalizes nonterminal as INDETERMINATE (not T10). That's okay, but T10's "ended before entering callable" wouldn't apply. Fine. But if the worker sets latch before `started.emit`, then a started signal always implies latch set; if `started.emit` fails, latch set but no started; callable not invoked; finished → T10 condition 1 fails (latch set) → not T10; `finished` handler INDETERMINATE. Fine. The plan should specify exact latch placement relative to `started.emit` and callable. The plan says "immediately before invoking the callable," which is after `started.emit` in current code. That's precise enough. But the `started` signal is emitted before latch; if the worker is killed between `started.emit` and latch, the run is RUNNING and no outcome; `finished` → INDETERMINATE. Fine.

However, there's a subtle issue: `_on_worker_started` currently transitions PREPARED → RUNNING and sets `_monotonic_started`. If the worker emits `started` but then never sets latch/callable and returns (e.g., `started.emit` succeeds, then a Python exception before try? The try starts after `started.emit`; the callable is the first statement in try; latch set before callable inside try; if latch set fails, exception caught by except BaseException, emits failed. So latch set failure → failed signal; `_on_worker_failed` sees RUNNING → FAILED. That's a fabricated FAILED even though callable never ran. Hmm. If the latch `.set()` raises (unlikely), the worker catches BaseException and emits failed; controller marks FAILED. The plan's T10 says "ended before entering callable" should be INDETERMINATE, but the worker's failure path would mark FAILED because `started` was emitted and state RUNNING. This is an edge case. The plan should define that the latch set and callable invocation are the "entry" boundary; any exception before the callable must produce an explicit "entry failure" outcome, not FAILED. The current worker catches all exceptions and emits failed; the plan adds latch. If latch set is inside the try before callable, a latch failure is indistinguishable from callable failure. The plan should set latch outside the try (immediately before try) or use a separate flag. This is a subtle but real exactly-once/truthfulness issue. Severity low/medium.

Also, the current worker emits `started` before the try. If `self.started.emit` itself raises, no failed signal; thread escapes; `finished` → INDETERMINATE. Fine.

B3 mailbox: As discussed, publish-before-emit ordering is critical and unspecified. Also, "first publication wins" but the worker may publish SUCCEEDED then an exception occurs; no FAILED published because first wins. Good. But if the worker publishes FAILED first (callable raises), then emits failed; fine. If the worker publishes SUCCEEDED, then `succeeded.emit` raises; mailbox has SUCCEEDED; `finished` drains and applies PASSED. Good. If the worker publishes SUCCEEDED, then `succeeded.emit` succeeds; GUI handler drains and applies PASSED. Good. If the worker publishes SUCCEEDED, then `succeeded.emit` queues, but the GUI handler runs before publish? That's the race. Must publish first. The plan's §8.2 says "publishes the mailbox outcome before `run()` returns" but doesn't say before emit. The test R8-T02 blocks GUI, so it won't catch the race. A deterministic test should include a case where the GUI pumps concurrently and asserts the outcome is never lost. The plan's R8-T04 "Duplicate/late signals idempotent" doesn't cover publish-before-emit. R8-T08 "Mailbox first-wins, immutable" doesn't cover ordering. Gap. Severity HIGH.

Also, "take() at most once" — if the handler takes the outcome and then `_replace` fails because the run was evicted (history cap) or not found, the outcome is lost; `finished` drains empty and terminalizes? The run may be gone. The active run is never evicted, so `_find_run` should find it. But if `_active_run_id` was cleared erroneously, the run could be evicted? The cap only evicts terminal records; active record is PREPARED/RUNNING, not terminal. So safe. But if the outcome is taken and `transition_run` raises due to illegal transition, the outcome is lost; `finished` sees nonterminal and sets INDETERMINATE. Fail-closed but loses the real outcome (e.g., a valid PASSED). The plan should apply the outcome only after validating the transition, or re-publish/retain on failure. Severity MEDIUM.

Also, mailbox `take()` at most once but `_on_thread_finished` "drain first, apply unconsumed outcome, then terminalize nonterminal." If `_on_worker_succeeded` takes the outcome but doesn't apply (e.g., returns early because run state is terminal), the outcome is discarded. That's okay if terminal already applied. If `_on_worker_succeeded` returns early because `run is None` (stale), the outcome is discarded; `finished` may find no run and clear active. Fine.

Also, `_on_thread_finished` currently clears `_thread`, `_worker`, `_monotonic_started` before checking run state. R8 §9 says "drain first, apply unconsumed outcome, then terminalize nonterminal as INDETERMINATE, then release refs." The current code releases refs before terminalization; R8 should specify reordering: drain/apply before clearing `_monotonic_started` (needed for duration) and before `_thread=None`. If it clears `_monotonic_started` first, the INDETERMINATE duration is lost. The plan's §9 says "drain first, apply unconsumed outcome, then terminalize nonterminal as INDETERMINATE, then release refs." That's correct, but the current code's `_on_thread_finished` releases `_monotonic_started` before terminalizing. The plan must explicitly require reordering. It doesn't mention the current ordering. This is an implementation detail the plan should pin. Severity MEDIUM. Also, `_on_thread_finished` currently calls `thread.deleteLater()` before terminalization; if `thread` is cleared, okay. But `worker` may already be deleted. Fine.

Also, `_on_thread_finished` is connected to `thread.finished`; `finished` is emitted before deferred deletes; the queued GUI handler may run after the worker is deleted. The plan's R8-T02 step 13 asserts `destroyed` once. As discussed, test race.

Now, QObject affinity: The plan §8.2 doesn't mention `worker.moveToThread(thread)`. The current code does it. If the plan's `_DiagnosticsThread` constructor receives the worker and the launch code still calls `worker.moveToThread(thread)`, fine. But the plan should explicitly state. Also, `_DiagnosticsThread` itself is created in GUI thread; its `run()` executes in worker thread; no affinity issue for `self._worker` access? Accessing a Python attribute from another thread is fine. Calling `worker.run()` directly from the thread is fine. The worker's QObject affinity is the worker thread after moveToThread. Good. But if the worker is moved to the thread, the `thread.started` signal connection to `worker.run` is removed; no queued invocation. Fine.

Also, `worker.deleteLater` connected to `thread.finished`: `finished` is emitted in the worker thread. With `worker` affinity worker thread, AutoConnection → direct; `deleteLater` called in worker thread; safe. If the plan forgets `moveToThread`, AutoConnection → queued to GUI; `deleteLater` called in GUI; also safe but deferred deletion not processed by QThread finish; the worker may outlive the thread until GUI pumps. The test `isValid` after pump may pass, but the claimed "processed by QThread's finish cleanup" is false. Finding.

Also, `thread.finished.connect(self._on_thread_finished)` — controller affinity GUI; AutoConnection → queued. Good. But if the GUI event loop is blocked, `_on_thread_finished` won't run; the close guard remains engaged; B2 test blocks GUI but only checks thread.wait/isFinished, then pumps. Fine.

Also, `thread.deleteLater()` in `_on_thread_finished` — if the thread object is deleted while the `finished` signal is still being delivered? It's queued; by the time handler runs, emission is done. Fine.

Now, the plan's §8.2 says "No `terminate()`, no forced/cross-thread deletion." Good.

Now, the user's mandatory item 6: "Verify QObject affinity, worker execution context, absence of an event loop, QThread.finished ordering and worker deleteLater cleanup." I'll report:
- Worker execution context: direct `worker.run()` in `_DiagnosticsThread.run()` runs in the new thread; correct.
- QObject affinity: worker must remain `moveToThread(thread)`; plan doesn't state; risk.
- Absence of event loop: intentional; no queued slots in worker thread; `finished` still emitted; deferred delete processed by QThread finish if affinity correct.
- `QThread.finished` ordering: emitted from worker thread at end of run; queued controller cleanup; worker deleteLater direct; controller handler may see deleted worker; must not touch worker. Current code doesn't. Good.
- Worker deleteLater cleanup: relies on affinity; plan doesn't pin; test race.

Now, the plan's R8-T02 step 13 "worker `destroyed` fired once" — if the worker is deleted during `thread.wait()` before the test connects, the assertion fails. Need gate. Also, `destroyed` signal connection must be made before start. The test design should:
- Create a gate.
- Callable waits on gate after setting `entered`.
- `start_run()`; wait for entered; capture worker/thread; connect `destroyed`; assert alive; set gate; `thread.wait(5000)`; process events; assert destroyed once.
This is deterministic. The plan's current step 1 says callable sets entered and returns a valid fast snapshot — not gated. So cleanup assertion is racy. Finding.

Now, the plan's R8-T02 step 6 `thread.wait(5000)` — with a gated callable, the test would deadlock unless it releases the gate before wait. The plan should sequence: wait for entered, capture, connect, release gate, then wait. Good.

Now, the plan's R8-T02 step 9 "Before event processing, the record must not yet be terminally applied." If the callable returns fast, `thread.wait()` may return; the queued signals not processed; record still PREPARED. Good. But `_on_worker_started` is queued, so record is PREPARED, not RUNNING. The test should assert PREPARED (or nonterminal). Fine.

Now, the plan's §5 launch state machine says "`start()` raises → B1 ambiguous; retain refs; no terminal claim; no second run; Stays PREPARED." But `start_run()` currently appends a PREPARED record and returns it. If `start()` raises, `_launch_worker` raises out of `start_run` unless caught. The plan says "`_launch_worker` retains refs; `start()` in try/except; on exception sets uncertainty, no terminalization." Good. But `start_run` currently returns `self._find_run(run.run_id) or run`; if `_launch_worker` raises, `start_run` propagates; the page's button handler doesn't catch; the PREPARED record exists but the UI may not show it (history_changed emitted on append). The plan should specify `start_run` returns the PREPARED record on ambiguous start, not raise. It says "no terminalization," but not return contract. Gap. Severity MEDIUM.

Also, `_active_run_id` is set before `_launch_worker`; if `start()` raises, it remains set; close guard engaged. Good. If `_launch_worker` raises before setting `_worker`/`_thread` (e.g., constructor error), `_active_run_id` remains set but `_thread`/`_worker` may be None; `_on_thread_finished` will never fire; stuck. The plan's B1 says "retain `_thread` and `_worker`" but if construction failed before assignment, there are none. The plan should define a distinct outcome for pre-start construction failure vs. ambiguous start. This is a gap. Severity MEDIUM.

Also, `_launch_worker` currently constructs `worker = _DiagnosticsWorker(...)`, `thread = QThread()`, `worker.moveToThread(thread)`, connects, sets refs, `thread.start()`. If `_DiagnosticsWorker` constructor raises, no refs, no thread; `start_run` propagates; PREPARED record remains active forever. The plan's B1 only covers `start()` raising, not constructor/moveToThread/connect failures. The plan should define explicit failure handling for each launch step. This is a real gap. Severity MEDIUM/HIGH (AC-018 fail-closed). Since the plan adds `_DiagnosticsThread(worker)` construction, more failure points. The plan says "`_launch_worker` retains refs; `start()` in try/except; on exception sets uncertainty." It doesn't cover construction errors. Finding.

Also, the plan's `_DiagnosticsThread.__init__(worker)` may call `super().__init__()` and store worker. If `QThread()` creation fails, same. Need explicit.

Now, the plan's §10 "No timer-deadline discard." Good. But the plan removes S0/S1/S2 timers. Are there existing timers? Current code has none. R7 must have proposed timers. Fine.

Now, the plan's §11 says "`start_failed = Signal(str)` for provable launch prevention; page is sole UI owner." But B1 ambiguous start doesn't emit `start_failed`; it sets `start_uncertain`. The page must render a warning. The plan says "start_uncertain read-only property." Does the page connect to `history_changed` and read `start_uncertain`? The plan doesn't specify. Also, if `start_failed` is emitted, does the controller still create a BLOCKED record? The plan says "provable launch prevention"; not defined. Gap. Severity MEDIUM.

Also, the plan says "One `QPushButton`; no `QProgressBar`/`QCheckBox`." Good.

Now, the plan's §13 says "Page owns sole start-problem label; MainWindow does not subscribe to `start_failed`." But the page currently has no start-problem label; M04 adds it. Fine. The `start_failed` signal is new in `job_controller.py`; page connects. Good.

Also, `start_failed` is a `Signal(str)`; emitting a string reason. The reason might contain error class only; no raw exception message. The plan should specify safe text. Minor.

Now, let's check `test_ui_smoke.py` for assumptions that M04 might break, e.g., 10 nav entries, no menus? Let me read relevant parts. Also check `app.py` no DB. `test_ui_smoke.py` may assert no menus? Let me read.

Now the UI smoke baseline the plan must not regress, plus the diagnostics snapshot shape for the serializer contract.



**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\tests\\workbench\\test_ui_smoke.py"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\tests\workbench\test_ui_smoke.py, lines 1-1146
1: """UI smoke tests for the Workbench shell (Mission WB1-M01, extended by WB1-M02).
2: 
3: Covers the M01 criteria AC-002 (factory wiring), AC-003 (window shell),
4: AC-004 (navigation), AC-005 (honest placeholder pages), AC-006 (Dashboard)
5: and AC-007 (System Status facts), plus the WB1-M02 diagnostics UI criteria
6: (M02 AC-007: Dashboard runtime-health summary, derived counts, timestamp
7: and working Refresh; M02 AC-008: System Status diagnostic results; M02
8: AC-009: refresh replaces the in-memory snapshot only; M02 AC-010: failures
9: never crash the page and never appear as PASS). Everything runs offscreen
10: against the real Qt widget tree. Correction WB1-M01-CR02 replaced the CR01
11: single-line label
12: clipping assertion with wrapped-text layout verification (the real UI
13: word-wraps long navigation labels through a custom delegate, so a
14: single-line ``horizontalAdvance`` comparison is not a valid layout check)
15: and adds a wide-font-metrics stress test simulating the owner-reported
16: Windows 10 failure mode. These tests run headless with
17: ``QT_QPA_PLATFORM=offscreen``; they exercise the real Qt widget tree (real
18: construction, real layout, real rendering pipeline) but are NOT a
19: substitute for a manual interactive desktop launch (AC-010, Windows
20: 10 x64) and are NOT Windows verification.
21: """
22: 
23: from __future__ import annotations
24: 
25: import os
26: import platform
27: import sys
28: import unittest
29: from datetime import datetime, timedelta, timezone
30: from importlib import metadata
31: 
32: # Headless execution default; an explicitly set platform (e.g. on a real
33: # desktop) wins. The mission command line also exports the variable.
34: os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
35: 
36: import quantforge_workbench  # noqa: F401,E402
37: import quantforge_workbench.app  # noqa: F401,E402
38: import quantforge_workbench.ui.main_window  # noqa: F401,E402
39: from PySide6.QtCore import QRect, QSize, Qt, QThread, qVersion  # noqa: E402
40: from PySide6.QtGui import QColor, QFont, QFontMetrics  # noqa: E402
41: from PySide6.QtWidgets import (  # noqa: E402
42:     QAbstractItemView,
43:     QApplication,
44:     QCheckBox,
45:     QProgressBar,
46:     QPushButton,
47:     QListWidget,
48:     QScrollArea,
49:     QStackedWidget,
50:     QWidget,
51: )
52: from quantforge_workbench import APP_NAME, APP_VERSION  # noqa: E402
53: from quantforge_workbench.diagnostics import (  # noqa: E402
54:     CHECK_IDS,
55:     CheckResult,
56:     CheckStatus,
57:     DiagnosticsSnapshot,
58:     format_checked_at,
59: )
60: from quantforge_workbench.domain.capability_registry import CAPABILITIES  # noqa: E402
61: from quantforge_workbench.ui.main_window import (  # noqa: E402
62:     INITIAL_WINDOW_SIZE,
63:     MINIMUM_WINDOW_SIZE,
64:     NAV_LABEL_INDENT_PX,
65:     NAV_RIGHT_MARGIN_PX,
66:     NAV_ROW_ACCENT,
67:     NAV_ROW_ACCENT_BAR_PX,
68:     NAV_ROW_HEIGHT_MIN,
69:     NAV_ROW_SELECTED_BG,
70:     NAV_ROW_SPACING,
71:     NAV_ROW_V_PAD_PX,
72:     NAV_TEXT_WIDTH,
73:     SIDEBAR_WIDTH,
74:     WorkbenchMainWindow,
75:     navigation_row_height,
76:     wrapped_navigation_line_count,
77: )
78: from quantforge_workbench.ui.navigation import NAV_ITEMS  # noqa: E402
79: from quantforge_workbench.ui.pages.dashboard_page import DashboardPage  # noqa: E402
80: from quantforge_workbench.ui.pages.job_center_page import (  # noqa: E402
81:     JobCenterPage,
82: )
83: from quantforge_workbench.ui.pages.module_placeholder_page import (  # noqa: E402
84:     ModulePlaceholderPage,
85: )
86: from quantforge_workbench.ui.pages.system_status_page import (  # noqa: E402
87:     SystemStatusPage,
88:     collect_runtime_facts,
89: )
90: 
91: # Import-side-effect guard (Mission WB1-M01 section 3): importing the
92: # application modules above must not create a QApplication instance or any
93: # window. This runs at collection time, before any test builds widgets.
94: assert QApplication.instance() is None, (
95:     "importing quantforge_workbench modules must not create a QApplication or window"
96: )
97: 
98: _QT_APPLICATION: QApplication | None = None
99: 
100: 
101: def setUpModule() -> None:
102:     """Create the single QApplication shared by all UI smoke tests."""
103:     global _QT_APPLICATION
104:     _QT_APPLICATION = QApplication.instance() or QApplication([])
105: 
106: 
107: def tearDownModule() -> None:
108:     global _QT_APPLICATION
109:     _QT_APPLICATION = None
110: 
111: 
112: #: The ten navigation labels in the mandated order (M01 section 2.2 +
113: #: M03 section 2.1: Job Center inserted immediately after Dashboard).
114: EXPECTED_NAV_LABELS: tuple[str, ...] = (
115:     "Dashboard",
116:     "Job Center",
117:     "Engineering & Repository Management",
118:     "Product Intake & Warehouse",
119:     "Quantitative Research",
120:     "Strategy Development & Validation",
121:     "MT5 Operations",
122:     "Evidence, Audit & Journal",
123:     "Arena Workspace & Artifact Exchange",
124:     "System Status",
125: )
126: 
127: 
128: #: WB1-M02 UI test fixtures: a fixed, timezone-aware snapshot timestamp
129: #: (displayed values are fully determined, never read from the live clock)
130: #: and an injectable fake collector.
131: M02_FIXED_CHECKED_AT: datetime = datetime(
132:     2026, 12, 3, 15, 4, 5, tzinfo=timezone(timedelta(hours=3, minutes=30))
133: )
134: 
135: 
136: def make_diagnostics_snapshot(
137:     statuses: tuple[CheckStatus, ...], checked_at: datetime | None = None
138: ) -> DiagnosticsSnapshot:
139:     """A snapshot carrying the five stable check ids in contract order."""
140:     checks = tuple(
141:         CheckResult(
142:             check_id,
143:             f"Label for {check_id}",
144:             status,
145:             f"Evidence for {check_id}",
146:         )
147:         for check_id, status in zip(CHECK_IDS, statuses)
148:     )
149:     return DiagnosticsSnapshot(
150:         checks, checked_at if checked_at is not None else M02_FIXED_CHECKED_AT
151:     )
152: 
153: 
154: class FakeDiagnosticsCollector:
155:     """Injectable collector: counts calls and serves queued snapshots.
156: 
157:     With ``fail_first=True`` the first invocation raises (AC-010 page
158:     tests); later invocations serve the queue so recovery is testable.
159:     """
160: 
161:     def __init__(
162:         self,
163:         snapshots: list[DiagnosticsSnapshot],
164:         fail_first: bool = False,
165:     ) -> None:
166:         self.snapshots = list(snapshots)
167:         self.fail_first = fail_first
168:         self.calls = 0
169: 
170:     def __call__(self) -> DiagnosticsSnapshot:
171:         self.calls += 1
172:         if self.fail_first and self.calls == 1:
173:             raise RuntimeError("injected diagnostics failure")
174:         return self.snapshots[min(self.calls - 1, len(self.snapshots) - 1)]
175: 
176: 
177: class WindowShellTests(unittest.TestCase):
178:     """AC-003: window title, dimensions, sidebar and central page host."""
179: 
180:     def setUp(self) -> None:
181:         self.window = WorkbenchMainWindow()
182: 
183:     def tearDown(self) -> None:
184:         self.window.close()
185:         self.window.deleteLater()
186: 
187:     def test_window_title_matches_product_identity(self) -> None:
188:         self.assertEqual(self.window.windowTitle(), "QUANTFORGE Workbench")
189:         self.assertEqual(APP_NAME, "QUANTFORGE Workbench")
190: 
191:     def test_minimum_size_is_1024x640(self) -> None:
192:         self.assertEqual(self.window.minimumSize(), QSize(1024, 640))
193:         self.assertEqual(MINIMUM_WINDOW_SIZE, QSize(1024, 640))
194: 
195:     def test_initial_size_is_1280x800(self) -> None:
196:         self.assertEqual(self.window.size(), QSize(1280, 800))
197:         self.assertEqual(INITIAL_WINDOW_SIZE, QSize(1280, 800))
198: 
199:     def test_layout_remains_usable_at_minimum_size(self) -> None:
200:         self.window.resize(MINIMUM_WINDOW_SIZE)
201:         self.window.show()  # offscreen platform: renders without a display
202:         QApplication.processEvents()
203:         sidebar = self.window.findChild(QListWidget, "navigation_list")
204:         stack = self.window.findChild(QStackedWidget, "page_stack")
205:         self.assertIsNotNone(sidebar)
206:         self.assertIsNotNone(stack)
207:         self.assertGreaterEqual(sidebar.width(), 200)
208:         self.assertGreater(stack.width(), 600)
209:         self.assertEqual(sidebar.count(), 10)
210: 
211:     def test_sidebar_and_stack_are_children_of_the_central_widget(self) -> None:
212:         central = self.window.centralWidget()
213:         self.assertIsNotNone(central)
214:         sidebar = self.window.findChild(QListWidget, "navigation_list")
215:         stack = self.window.findChild(QStackedWidget, "page_stack")
216:         self.assertIn(sidebar, central.findChildren(QListWidget))
217:         self.assertIn(stack, central.findChildren(QStackedWidget))
218: 
219: 
220: class NavigationTests(unittest.TestCase):
221:     """AC-004 + WB1-M03 AC-013: exactly ten entries, mandated order, routing."""
222: 
223:     def setUp(self) -> None:
224:         self.window = WorkbenchMainWindow()
225: 
226:     def tearDown(self) -> None:
227:         self.window.close()
228:         self.window.deleteLater()
229: 
230:     def test_exactly_ten_navigation_entries(self) -> None:
231:         sidebar = self.window.findChild(QListWidget, "navigation_list")
232:         self.assertEqual(sidebar.count(), 10)
233:         self.assertEqual(len(NAV_ITEMS), 10)
234: 
235:     def test_navigation_labels_in_mandated_order(self) -> None:
236:         sidebar = self.window.findChild(QListWidget, "navigation_list")
237:         labels = tuple(sidebar.item(index).text() for index in range(sidebar.count()))
238:         self.assertEqual(labels, EXPECTED_NAV_LABELS)
239: 
240:     def test_capability_labels_come_from_the_registry(self) -> None:
241:         sidebar = self.window.findChild(QListWidget, "navigation_list")
242:         registry_titles = tuple(capability.title for capability in CAPABILITIES)
243:         # M03: the seven capability rows shifted from indices 1-7 to 2-8
244:         # because Job Center was inserted immediately after Dashboard.
245:         sidebar_titles = tuple(
246:             sidebar.item(index).text() for index in range(2, 9)
247:         )
248:         self.assertEqual(sidebar_titles, registry_titles)
249: 
250:     def test_each_entry_opens_its_intended_page(self) -> None:
251:         sidebar = self.window.findChild(QListWidget, "navigation_list")
252:         stack = self.window.findChild(QStackedWidget, "page_stack")
253:         self.assertEqual(stack.count(), 10)
254:         for row, item in enumerate(NAV_ITEMS):
255:             sidebar.setCurrentRow(row)
256:             QApplication.processEvents()
257:             self.assertEqual(stack.currentIndex(), row)
258:             page = stack.currentWidget()
259:             self.assertEqual(page.property("nav_id"), item.nav_id)
260:             if item.kind == "dashboard":
261:                 self.assertIsInstance(page, DashboardPage)
262:             elif item.kind == "job_center":
263:                 # WB1-M03 section 2.1: control-plane page, row 1.
264:                 self.assertIsInstance(page, JobCenterPage)
265:             elif item.kind == "capability":
266:                 self.assertIsInstance(page, ModulePlaceholderPage)
267:                 self.assertEqual(page.capability.title, item.label)
268:             else:
269:                 self.assertIsInstance(page, SystemStatusPage)
270: 
271:     def test_first_entry_is_dashboard_on_startup(self) -> None:
272:         sidebar = self.window.findChild(QListWidget, "navigation_list")
273:         stack = self.window.findChild(QStackedWidget, "page_stack")
274:         self.assertEqual(sidebar.currentRow(), 0)
275:         self.assertIsInstance(stack.currentWidget(), DashboardPage)
276: 
277: 
278: #: Navigation geometry contract (Mission WB1-M01-CR01 + CR02).
279: #:
280: #: Row height is no longer a fixed 40 px: it is computed from the live
281: #: font metrics (main_window.navigation_row_height) as the wrapped height
282: #: of the longest label plus padding, floored at NAV_ROW_HEIGHT_MIN. The
283: #: CR01 single-line clipping assertion (QFontMetrics.horizontalAdvance vs
284: #: the available width) described an invalid single-line layout — labels
285: #: now word-wrap — and was the direct cause of the CR02 Windows failure
286: #: signal (needed=420 vs available=280 for "Engineering & Repository
287: #: Management"). It is replaced below by wrapped-text layout verification
288: #: using the very helpers and font metrics the real UI uses. The colour
289: #: constants below are the paint contract the rendered pixels must stay
290: #: confined to; fill/accent are derived from the production constants so
291: #: test and UI cannot drift.
292: NAV_BG_RGB = (30, 33, 38)  # #1e2126 - navigation background (sidebar QSS)
293: NAV_FILL_RGB = NAV_ROW_SELECTED_BG.getRgb()[:3]  # #2e3d4d - selected fill
294: NAV_ACCENT_RGB = NAV_ROW_ACCENT.getRgb()[:3]  # #6f9ec9 - accent bar
295: NAV_TEXT_RGB = (200, 204, 211)  # #c8ccd3 - normal-row label text
296: NAV_SELECTED_TEXT_RGB = (255, 255, 255)  # selected-row label text
297: 
298: #: Wide-font stress factor (CR02). The owner's Windows 10 run reported the
299: #: label "Engineering & Repository Management" needing 420 px of single-
300: #: line width against ~280 px available. The exact Windows font metrics
301: #: are not reproducible on Linux, so the stress test scales the live
302: #: application font by this factor before building the window: wide
303: #: enough that the long labels must word-wrap (reproducing the CR02
304: #: failure mode) while the wrapped rows still fit the 1024x640 viewport
305: #: without a scrollbar. This is a Linux-side simulation of wider platform
306: #: font metrics — it is NOT a Windows measurement and NOT Windows
307: #: verification (the M01 Windows AC stays NOT EXECUTED).
308: WIDE_FONT_STRESS_FACTOR = 1.30
309: 
310: 
311: class NavigationGeometryTests(unittest.TestCase):
312:     """CR01 + CR02 regression: real widget-tree geometry and painted pixels.
313: 
314:     These tests exercise the actual Qt widget tree (real construction,
315:     real layout, real paint pipeline under the offscreen platform) and
316:     sample rendered pixels; nothing is mocked.
317:     """
318: 
319:     def setUp(self) -> None:
320:         self.window = WorkbenchMainWindow()
321:         self.window.show()
322:         QApplication.processEvents()
323:         self.nav: QListWidget = self.window.findChild(QListWidget, "navigation_list")
324: 
325:     def tearDown(self) -> None:
326:         self.window.close()
327:         self.window.deleteLater()
328: 
329:     def _rects(self) -> list:
330:         return [
331:             self.nav.visualItemRect(self.nav.item(index))
332:             for index in range(self.nav.count())
333:         ]
334: 
335:     def _rgb(self, image, x: int, y: int) -> tuple[int, int, int]:
336:         return QColor(image.pixel(x, y)).getRgb()[:3]
337: 
338:     def _classify(self, image, x: int, y: int) -> str:
339:         """Classify a painted pixel into the navigation colour families.
340: 
341:         The offscreen software rasteriser dithers solid fills by +/-2 per
342:         channel, so exact equality would be brittle (and would not transfer
343:         to other platforms' fonts/rendering). Nearest-family classification
344:         with a generous margin keeps the check decisive: a bleed of selection
345:         colour into an adjacent row classifies as ``fill`` where ``bg`` is
346:         expected and fails.
347:         """
348:         rgb = self._rgb(image, x, y)
349:         families = {
350:             "bg": NAV_BG_RGB,
351:             "fill": NAV_FILL_RGB,
352:             "accent": NAV_ACCENT_RGB,
353:         }
354:         name, colour = min(
355:             families.items(),
356:             key=lambda kv: sum((a - b) ** 2 for a, b in zip(rgb, kv[1])),
357:         )
358:         distance = sum((a - b) ** 2 for a, b in zip(rgb, colour)) ** 0.5
359:         if distance > 24.0:
360:             self.fail(
361:                 f"unexpected pixel {rgb} at ({x},{y}): no navigation colour family nearby"
362:             )
363:         return name
364: 
365:     def _ink_bands_present(
366:         self,
367:         image,
368:         rect,
369:         selected: bool,
370:         line_count: int,
371:         label: str,
372:         font: QFont | None = None,
373:     ) -> None:
374:         """Assert every wrapped-line band of a row carries glyph ink.
375: 
376:         A clipped, elided or missing line leaves its band empty. This
377:         samples the real painted widget inside the row's text area —
378:         excluding the accent-bar column — and requires at least one pixel
379:         clearly different from the row's base colour in every one of the
380:         ``line_count`` horizontal bands of the vertically centred text
381:         block (the delegate draws with AlignVCenter).
382:         """
383:         base = NAV_FILL_RGB if selected else NAV_BG_RGB
384:         left = rect.left() + NAV_ROW_ACCENT_BAR_PX + 4
385:         right = rect.right() - 2
386:         active_font = font if font is not None else self.nav.font()
387:         line_height = QFontMetrics(active_font).height()
388:         text_height = line_count * line_height
389:         top = rect.top() + max(0, rect.height() - text_height) // 2
390:         band_height = max(1, text_height // line_count)
391:         for band in range(line_count):
392:             band_top = top + band * band_height
393:             band_bottom = min(top + (band + 1) * band_height, rect.bottom())
394:             found_ink = False
395:             for y in range(band_top, band_bottom):
396:                 for x in range(left, right, 2):
397:                     rgb = self._rgb(image, x, y)
398:                     distance = sum((a - b) ** 2 for a, b in zip(rgb, base)) ** 0.5
399:                     if distance > 30.0:
400:                         found_ink = True
401:                         break
402:                 if found_ink:
403:                     break
404:             self.assertTrue(
405:                 found_ink,
406:                 f"no glyph ink in wrapped line band {band + 1} of {line_count} "
407:                 f"for {label!r} (label clipped or missing)",
408:             )
409: 
410:     def test_ten_non_overlapping_row_rectangles_inside_viewport(self) -> None:
411:         """CR01 (1) + CR02: uniform, metric-driven, non-overlapping rows.
412: 
413:         WB1-M03 AC-013: the tenth row (Job Center, inserted after
414:         Dashboard) follows the identical uniform, non-overlapping
415:         geometry contract as the nine original rows.
416:         """
417:         rects = self._rects()
418:         self.assertEqual(len(rects), 10)
419:         expected_height = navigation_row_height(self.nav.font())
420:         self.assertGreaterEqual(expected_height, NAV_ROW_HEIGHT_MIN)
421:         viewport_height = self.nav.viewport().height()
422:         content_height = (
423:             sum(rect.height() for rect in rects) + self.nav.spacing() * (len(rects) - 1)
424:         )
425:         rows_fit = content_height <= viewport_height
426:         for index, rect in enumerate(rects):
427:             self.assertTrue(rect.isValid(), f"row {index}")
428:             self.assertEqual(rect.height(), expected_height, f"row {index}")
429:             if rows_fit:
430:                 # Every row fully inside the viewport whenever the wrapped
431:                 # rows fit it — always true with typical platform fonts.
432:                 # At extreme font scales the list scrolls by design (see
433:                 # test_no_unwanted_scrollbars_at_minimum_window_size for
434:                 # the full contract).
435:                 self.assertGreaterEqual(rect.top(), 0, f"row {index}")
436:                 self.assertLessEqual(rect.bottom(), viewport_height, f"row {index}")
437:         for first, second in zip(rects, rects[1:]):
438:             self.assertLessEqual(
439:                 first.bottom(), second.top(), "consecutive navigation rows overlap"
440:             )
441:         self.assertEqual(len({rect.height() for rect in rects}), 1)
442: 
443:     def test_row_height_and_gap_support_selected_state_styling(self) -> None:
444:         """CR01 (2) + CR02: consistent row geometry with room for wrapping.
445: 
446:         The uniform height equals the production metric-driven value and
447:         accommodates the worst-case wrapped label plus the vertical
448:         padding; the CR01 inter-row gap is preserved.
449:         """
450:         rects = self._rects()
451:         font = self.nav.font()
452:         expected_height = navigation_row_height(font)
453:         self.assertEqual(rects[0].height(), expected_height)
454:         font_metrics = QFontMetrics(font)
455:         worst_lines = max(
456:             wrapped_navigation_line_count(item.label, font) for item in NAV_ITEMS
457:         )
458:         self.assertGreaterEqual(
459:             expected_height,
460:             worst_lines * font_metrics.height() + 2 * NAV_ROW_V_PAD_PX,
461:         )
462:         self.assertGreaterEqual(expected_height, NAV_ROW_HEIGHT_MIN)
463:         self.assertGreaterEqual(rects[0].height(), font_metrics.height() + 12)
464:         self.assertEqual(self.nav.spacing(), NAV_ROW_SPACING)
465:         for first, second in zip(rects, rects[1:]):
466:             self.assertGreaterEqual(second.top() - first.bottom(), 1)
467: 
468:     def test_labels_not_clipped_at_minimum_window_size(self) -> None:
469:         """CR02: every label renders complete and unclipped at 1024x640.
470: 
471:         Replaces the CR01 assertion that compared
472:         ``QFontMetrics.horizontalAdvance(label)`` against the available
473:         width. That check described a single-line layout only — invalid
474:         once labels word-wrap — and produced the CR02 Windows failure
475:         signal (needed=420 vs available=280). The wrapped-text
476:         verification below uses the same helpers and live font metrics as
477:         the real UI:
478: 
479:         * the real item rectangle leaves at least ``NAV_TEXT_WIDTH`` for
480:           text, even when the focus border narrows the viewport;
481:         * whenever the single-line width exceeds that reserve, word wrap
482:           engages (>= 2 lines) — a label is never forced onto one line;
483:         * the wrapped block fits the available text width;
484:         * the wrapped height fits the row's available text height;
485:         * the view holds the complete mandated label — nothing is
486:           abbreviated, renamed, truncated or replaced, and the delegate
487:           never elides (it receives the full string).
488:         """
489:         self.window.resize(MINIMUM_WINDOW_SIZE)
490:         QApplication.processEvents()
491:         self.nav.setFocus()
492:         QApplication.processEvents()
493:         font = self.nav.font()
494:         metrics = QFontMetrics(font)
495:         rects = self._rects()
496:         for index in range(self.nav.count()):
497:             label = self.nav.item(index).text()
498:             rect = rects[index]
499:             self.assertGreaterEqual(
500:                 rect.width() - NAV_LABEL_INDENT_PX - NAV_RIGHT_MARGIN_PX,
501:                 NAV_TEXT_WIDTH,
502:                 f"text area narrower than the wrapping width: {label!r}",
503:             )
504:             single_line = metrics.horizontalAdvance(label)
505:             lines = wrapped_navigation_line_count(label, font)
506:             if single_line > NAV_TEXT_WIDTH:
507:                 self.assertGreaterEqual(
508:                     lines, 2, f"word wrap did not engage for {label!r}"
509:                 )
510:             bounding = metrics.boundingRect(
511:                 QRect(0, 0, NAV_TEXT_WIDTH, 10000), Qt.TextFlag.TextWordWrap, label
512:             )
513:             self.assertLessEqual(
514:                 bounding.width(), NAV_TEXT_WIDTH, f"wrapped label too wide: {label!r}"
515:             )
516:             self.assertLessEqual(
517:                 lines * metrics.height() + 2 * NAV_ROW_V_PAD_PX,
518:                 rect.height(),
519:                 f"row too short for wrapped label: {label!r}",
520:             )
521:             self.assertIn(label, EXPECTED_NAV_LABELS)
522: 
523:     def test_no_unwanted_scrollbars_at_minimum_window_size(self) -> None:
524:         """CR02: the wrapped rows fit 1024x640 without scrollbars.
525: 
526:         The sidebar keeps its mandated 300 px width; the metric-driven row
527:         height must still let all ten rows fit the minimum-size viewport
528:         so navigation stays usable without unwanted scrollbars (CR01
529:         preserved the no-horizontal-scrollbar rule; CR02 adds the vertical
530:         rule that wrapped rows must respect).
531:         """
532:         self.window.resize(MINIMUM_WINDOW_SIZE)
533:         QApplication.processEvents()
534:         sidebar = self.window.findChild(QWidget, "navigation_sidebar")
535:         self.assertIsNotNone(sidebar)
536:         self.assertEqual(sidebar.width(), SIDEBAR_WIDTH)
537:         rects = self._rects()
538:         content_height = (
539:             sum(rect.height() for rect in rects) + self.nav.spacing() * (len(rects) - 1)
540:         )
541:         viewport_height = self.nav.viewport().height()
542:         # Horizontal: never. The item width is 0 (viewport-fill) and the
543:         # label text wraps inside its row, so no platform font can
544:         # overflow the sidebar width (the CR01 rule, kept unconditional).
545:         self.assertEqual(self.nav.horizontalScrollBar().maximum(), 0)
546:         self.assertFalse(self.nav.horizontalScrollBar().isVisible())
547:         if content_height <= viewport_height:
548:             # Wrapped rows fit the minimum-size viewport: no scrollbars.
549:             self.assertEqual(self.nav.verticalScrollBar().maximum(), 0)
550:             self.assertFalse(self.nav.verticalScrollBar().isVisible())
551:             for index, rect in enumerate(rects):
552:                 self.assertGreaterEqual(rect.top(), 0, f"row {index}")
553:                 self.assertLessEqual(rect.bottom(), viewport_height, f"row {index}")
554:         else:
555:             # An extreme platform font scale can make the wrapped rows
556:             # genuinely taller than the 640 px minimum viewport. A
557:             # scrollbar is then necessary, not "unwanted": shrinking the
558:             # font or using non-uniform rows is forbidden by the mission.
559:             # Assert the scrollbar is exactly the necessary size and the
560:             # rows stay uniform and non-overlapping.
561:             self.assertEqual(
562:                 self.nav.verticalScrollBar().maximum(),
563:                 content_height - viewport_height,
564:             )
565:             for first, second in zip(rects, rects[1:]):
566:                 self.assertLessEqual(
567:                     first.bottom(), second.top(), "rows overlap when scrolled"
568:                 )
569:             self.assertEqual(len({rect.height() for rect in rects}), 1)
570: 
571:     def test_every_row_renders_its_full_wrapped_label(self) -> None:
572:         """CR02: every label's wrapped lines all carry glyph ink.
573: 
574:         Selects each of the ten rows in turn and verifies, on the real
575:         painted widget, that every wrapped-line band of that row contains
576:         glyph pixels: a clipped, elided or missing line would leave its
577:         band empty. Complements the geometric fit checks above with
578:         rendered-pixel evidence; nothing is mocked.
579:         """
580:         for row in range(self.nav.count()):
581:             with self.subTest(row=row):
582:                 label = self.nav.item(row).text()
583:                 rect = self._rects()[row]
584:                 text_area = rect.width() - NAV_LABEL_INDENT_PX - NAV_RIGHT_MARGIN_PX
585:                 # Line count at the width the delegate actually paints
586:                 # into, so the bands align exactly with the rendered text:
587:                 lines = wrapped_navigation_line_count(
588:                     label, self.nav.font(), text_area
589:                 )
590:                 self.nav.setCurrentRow(row)
591:                 QApplication.processEvents()
592:                 image = self.nav.grab().toImage()
593:                 self._ink_bands_present(
594:                     image, rect, selected=True, line_count=lines, label=label
595:                 )
596: 
597:     def test_selected_state_confined_to_its_own_row(self) -> None:
598:         """CR01 (4): painted selection stays inside the selected row only."""
599:         # M03: indices shifted by the Job Center insertion — 0 = Dashboard,
600:         # 6 = MT5 Operations, 9 = System Status (same semantic rows).
601:         for selected in (0, 6, 9):  # Dashboard, MT5 Operations, System Status
602:             with self.subTest(selected_row=selected):
603:                 self.nav.setCurrentRow(selected)
604:                 QApplication.processEvents()
605:                 image = self.nav.grab().toImage()
606:                 rects = self._rects()
607:                 for index, rect in enumerate(rects):
608:                     is_selected = index == selected
609:                     mid_y = (rect.top() + rect.bottom()) // 2
610:                     expected_fill = "fill" if is_selected else "bg"
611:                     expected_accent = "accent" if is_selected else "bg"
612:                     where = f"row {index} with row {selected} selected"
613:                     # Sample points stay clear of glyph pixels: the accent
614:                     # column sits left of the label indent, the fill/edge
615:                     # points sit between indent and first glyph or beyond
616:                     # the longest wrapped line, and the gap points sit in
617:                     # row spacing.
618:                     self.assertEqual(
619:                         self._classify(image, rect.left() + 1, mid_y),
620:                         expected_accent,
621:                         f"accent bar wrong at {where}",
622:                     )
623:                     self.assertEqual(
624:                         self._classify(image, rect.left() + 6, mid_y),
625:                         expected_fill,
626:                         f"fill wrong at {where}",
627:                     )
628:                     self.assertEqual(
629:                         self._classify(image, rect.left() + 6, rect.top() + 2),
630:                         expected_fill,
631:                         f"fill wrong at row top edge, {where}",
632:                     )
633:                     self.assertEqual(
634:                         self._classify(image, rect.left() + 6, rect.bottom() - 2),
635:                         expected_fill,
636:                         f"fill wrong at row bottom edge, {where}",
637:                     )
638:                     self.assertEqual(
639:                         self._classify(image, rect.right() - 3, mid_y),
640:                         expected_fill,
641:                         f"fill wrong at row right edge, {where}",
642:                     )
643:                     if rect.top() - 3 >= 0:
644:                         self.assertEqual(
645:                             self._classify(image, rect.left() + 6, rect.top() - 3),
646:                             "bg",
647:                             f"selection bleeds above row, {where}",
648:                         )
649:                     if rect.bottom() + 3 < image.height():
650:                         self.assertEqual(
651:                             self._classify(image, rect.left() + 6, rect.bottom() + 3),
652:                             "bg",
653:                             f"selection bleeds below row, {where}",
654:                         )
655: 
656:     def test_wrapped_layout_adapts_to_wide_font_metrics(self) -> None:
657:         """CR02 stress: wider platform font metrics (Windows simulation).
658: 
659:         The owner's Windows 10 run reported needed=420 vs available=280
660:         for "Engineering & Repository Management" under real Windows font
661:         metrics. Those exact metrics are not reproducible on Linux, so
662:         this test scales the live application font by
663:         ``WIDE_FONT_STRESS_FACTOR`` before building a second window: the
664:         single-line width of the long labels then exceeds the reserved
665:         text width (the CR02 failure mode), and the production code must
666:         adapt — the checks performed here are:
667: 
668:         * ten uniform, metric-driven, non-overlapping rows (the tenth,
669:           Job Center, included) inside the 1024x640 minimum viewport
670:           whenever the wrapped rows fit it;
671:         * horizontal scrolling is prohibited unconditionally (the row
672:           text wraps instead of widening the view);
673:         * vertical scrolling is prohibited when all rows fit the
674:           viewport (``maximum() == 0``);
675:         * when the calculated content genuinely exceeds the viewport, a
676:           vertical scrollbar is permitted — and expected to have a
677:           positive range;
678:         * that scrollbar's *numeric range* is style-dependent: Qt selects
679:           the default vertical scroll mode from the active widget style
680:           (``QStyle::SH_ItemView_ScrollMode``), so the view may scroll
681:           ``ScrollPerItem`` (range in rows) or ``ScrollPerPixel`` (range
682:           in pixels). Exact pixel-range equality is therefore asserted
683:           only in ``ScrollPerPixel`` mode; item-based scrolling is
684:           checked for a positive range instead (see the R2 testfix note
685:           in FINAL_VALIDATION_REPORT.md);
686:         * complete glyph ink in every wrapped line band, and the
687:           selection still confined to its own row.
688: 
689:         Because vertical scrolling is permitted for genuine overflow,
690:         this stress test does NOT guarantee "no scrollbars" in that case.
691:         This is a simulation on Linux with simulated wide metrics — NOT
692:         Windows verification.
693:         """
694:         app = QApplication.instance()
695:         self.assertIsNotNone(app)
696:         original_font = app.font()
697:         wide_font = QFont(original_font)
698:         if original_font.pointSizeF() > 0:
699:             wide_font.setPointSizeF(
700:                 original_font.pointSizeF() * WIDE_FONT_STRESS_FACTOR
701:             )
702:         else:
703:             wide_font.setPixelSize(
704:                 max(1, int(original_font.pixelSize() * WIDE_FONT_STRESS_FACTOR))
705:             )
706:         app.setFont(wide_font)
707:         self.addCleanup(app.setFont, original_font)
708: 
709:         window = WorkbenchMainWindow()
710:         self.addCleanup(window.close)
711:         self.addCleanup(window.deleteLater)
712:         window.resize(MINIMUM_WINDOW_SIZE)
713:         window.show()
714:         QApplication.processEvents()
715:         nav: QListWidget = window.findChild(QListWidget, "navigation_list")
716:         font = nav.font()
717:         metrics = QFontMetrics(font)
718: 
719:         longest = "Engineering & Repository Management"
720:         # The stress font must recreate the CR02 single-line failure mode
721:         # for the long labels:
722:         self.assertGreater(
723:             metrics.horizontalAdvance(longest),
724:             NAV_TEXT_WIDTH,
725:             "stress factor too small: single-line width no longer exceeds "
726:             "the reserved text width",
727:         )
728:         lines_longest = wrapped_navigation_line_count(longest, font)
729:         self.assertGreaterEqual(
730:             lines_longest, 2, "word wrap did not engage under wide metrics"
731:         )
732: 
733:         rects = [nav.visualItemRect(nav.item(i)) for i in range(nav.count())]
734:         expected_height = navigation_row_height(font)
735:         # Rows grew beyond the CR01 floor to accommodate wrapped text:
736:         self.assertGreater(expected_height, NAV_ROW_HEIGHT_MIN)
737:         viewport_height = nav.viewport().height()
738:         content_height = (
739:             sum(rect.height() for rect in rects) + nav.spacing() * (len(rects) - 1)
740:         )
741:         rows_fit = content_height <= viewport_height
742:         for index, rect in enumerate(rects):
743:             self.assertTrue(rect.isValid(), f"row {index}")
744:             self.assertEqual(rect.height(), expected_height, f"row {index}")
745:             if rows_fit:
746:                 self.assertGreaterEqual(rect.top(), 0, f"row {index}")
747:                 self.assertLessEqual(rect.bottom(), viewport_height, f"row {index}")
748:         for first, second in zip(rects, rects[1:]):
749:             self.assertLessEqual(
750:                 first.bottom(), second.top(), "rows overlap under wide metrics"
751:             )
752:         self.assertEqual(len({rect.height() for rect in rects}), 1)
753: 
754:         for index in range(nav.count()):
755:             label = nav.item(index).text()
756:             lines = wrapped_navigation_line_count(label, font)
757:             bounding = metrics.boundingRect(
758:                 QRect(0, 0, NAV_TEXT_WIDTH, 10000), Qt.TextFlag.TextWordWrap, label
759:             )
760:             self.assertLessEqual(
761:                 bounding.width(), NAV_TEXT_WIDTH, f"wrapped label too wide: {label!r}"
762:             )
763:             self.assertLessEqual(
764:                 lines * metrics.height() + 2 * NAV_ROW_V_PAD_PX,
765:                 rects[index].height(),
766:                 f"row too short for wrapped label: {label!r}",
767:             )
768: 
769:         # Scrollbars: horizontal never; vertical only if the simulated
770:         # wide metrics make the wrapped rows genuinely taller than the
771:         # minimum viewport (then necessary, not "unwanted" — the full
772:         # contract is asserted in the minimum-size scrollbar test):
773:         self.assertEqual(nav.horizontalScrollBar().maximum(), 0)
774:         vertical_scrollbar = nav.verticalScrollBar()
775:         if rows_fit:
776:             self.assertEqual(vertical_scrollbar.maximum(), 0)
777:         else:
778:             # Qt selects the default scroll mode from the active style.
779:             # ScrollPerItem and ScrollPerPixel use different scrollbar
780:             # units, so a pixel-height difference is only comparable in
781:             # ScrollPerPixel mode.
782:             self.assertGreater(vertical_scrollbar.maximum(), 0)
783:             if (
784:                 nav.verticalScrollMode()
785:                 == QAbstractItemView.ScrollMode.ScrollPerPixel
786:             ):
787:                 self.assertEqual(
788:                     vertical_scrollbar.maximum(),
789:                     content_height - viewport_height,
790:                 )
791: 
792:         # Rendered pixels: the long row's selection stays confined and its
793:         # wrapped lines all carry ink (nothing clipped). M03: the first
794:         # capability row ("Engineering & Repository Management", the
795:         # longest label) shifted from index 1 to index 2 with the Job
796:         # Center insertion.
797:         nav.setCurrentRow(2)
798:         QApplication.processEvents()
799:         image = nav.grab().toImage()
800:         rect = rects[2]
801:         mid_y = (rect.top() + rect.bottom()) // 2
802:         self.assertEqual(self._classify(image, rect.left() + 6, mid_y), "fill")
803:         if rect.top() - 3 >= 0:
804:             self.assertEqual(
805:                 self._classify(image, rect.left() + 6, rect.top() - 3),
806:                 "bg",
807:                 "selection bleeds above row under wide metrics",
808:             )
809:         if rect.bottom() + 3 < image.height():
810:             self.assertEqual(
811:                 self._classify(image, rect.left() + 6, rect.bottom() + 3),
812:                 "bg",
813:                 "selection bleeds below row under wide metrics",
814:             )
815:         text_area = rect.width() - NAV_LABEL_INDENT_PX - NAV_RIGHT_MARGIN_PX
816:         lines_painted = wrapped_navigation_line_count(longest, font, text_area)
817:         self._ink_bands_present(
818:             image, rect, selected=True, line_count=lines_painted, label=longest, font=font
819:         )
820: 
821: 
822: class CapabilityPlaceholderTests(unittest.TestCase):
823:     """AC-005: honest NOT IMPLEMENTED pages without fake operational controls."""
824: 
825:     def _capability_pages(self) -> dict[str, QWidget]:
826:         window = WorkbenchMainWindow()
827:         self.addCleanup(window.close)
828:         self.addCleanup(window.deleteLater)
829:         pages: dict[str, QWidget] = {}
830:         for row, item in enumerate(NAV_ITEMS):
831:             if item.kind == "capability":
832:                 pages[item.nav_id] = window.page_stack.widget(row)
833:         return pages
834: 
835:     def test_every_capability_page_states_not_implemented(self) -> None:
836:         pages = self._capability_pages()
837:         self.assertEqual(len(pages), 7)
838:         for nav_id, page in pages.items():
839:             status = page.findChild(QWidget, "capability_status_label")
840:             self.assertIsNotNone(status, f"missing status label on {nav_id}")
841:             self.assertEqual(status.text(), "NOT IMPLEMENTED")
842: 
843:     def test_no_page_contains_operational_controls(self) -> None:
844:         for nav_id, page in self._capability_pages().items():
845:             self.assertEqual(page.findChildren(QPushButton), [], nav_id)
846:             self.assertEqual(page.findChildren(QCheckBox), [], nav_id)
847:             self.assertEqual(page.findChildren(QProgressBar), [], nav_id)
848:         dashboard = DashboardPage()
849:         self.addCleanup(dashboard.deleteLater)
850:         # WB1-M02 section 2.1 requires exactly one functional action on the
851:         # Dashboard: the "Refresh status" diagnostics button. It is not an
852:         # operational control; checkboxes and progress bars stay banned.
853:         buttons = dashboard.findChildren(QPushButton)
854:         self.assertEqual(len(buttons), 1)
855:         self.assertEqual(buttons[0].objectName(), "dashboard_refresh_button")
856:         self.assertEqual(buttons[0].text(), "Refresh status")
857:         self.assertEqual(dashboard.findChildren(QCheckBox), [])
858:         self.assertEqual(dashboard.findChildren(QProgressBar), [])
859: 
860:     def test_placeholder_pages_describe_scope_and_reason(self) -> None:
861:         for nav_id, page in self._capability_pages().items():
862:             summary = page.findChild(QWidget, "placeholder_summary")
863:             reason = page.findChild(QWidget, "placeholder_reason")
864:             self.assertIsNotNone(summary, nav_id)
865:             self.assertIsNotNone(reason, nav_id)
866:             self.assertTrue(summary.text().strip())
867:             self.assertTrue(reason.text().strip())
868: 
869: 
870: class DashboardTests(unittest.TestCase):
871:     """AC-006: identity, Stage 1 status, seven capability cards, notice."""
872: 
873:     def setUp(self) -> None:
874:         self.page = DashboardPage()
875: 
876:     def tearDown(self) -> None:
877:         self.page.deleteLater()
878: 
879:     def test_shows_identity_and_version(self) -> None:
880:         identity = self.page.findChild(QWidget, "dashboard_identity")
881:         self.assertIsNotNone(identity)
882:         self.assertIn("QUANTFORGE Workbench", identity.text())
883:         self.assertIn(APP_VERSION, identity.text())
884: 
885:     def test_stage_one_is_in_progress(self) -> None:
886:         title = self.page.findChild(QWidget, "stage_card_title")
887:         status = self.page.findChild(QWidget, "stage_status_label")
888:         self.assertIsNotNone(title)
889:         self.assertIsNotNone(status)
890:         self.assertIn("Stage 1", title.text())
891:         self.assertEqual(status.text(), "IN PROGRESS")
892: 
893:     def test_seven_capability_cards_all_not_implemented(self) -> None:
894:         statuses = []
895:         for capability in CAPABILITIES:
896:             label = self.page.findChild(
897:                 QWidget, f"capability_status_{capability.capability_id}"
898:             )
899:             self.assertIsNotNone(label, capability.capability_id)
900:             statuses.append(label.text())
901:         self.assertEqual(len(statuses), 7)
902:         self.assertEqual(set(statuses), {"NOT IMPLEMENTED"})
903: 
904:     def test_development_build_notice_present(self) -> None:
905:         notice = self.page.findChild(QWidget, "dev_build_notice")
906:         self.assertIsNotNone(notice)
907:         self.assertIn("Local development build", notice.text())
908: 
909:     def test_no_fabricated_metrics_widgets(self) -> None:
910:         # WB1-M02: the only permitted QPushButton is the contract-required
911:         # "Refresh status" diagnostics action; no progress bars, checkboxes
912:         # or other metrics/operational widgets may appear.
913:         buttons = self.page.findChildren(QPushButton)
914:         self.assertEqual(len(buttons), 1)
915:         self.assertEqual(buttons[0].objectName(), "dashboard_refresh_button")
916:         self.assertEqual(self.page.findChildren(QProgressBar), [])
917:         self.assertEqual(self.page.findChildren(QCheckBox), [])
918: 
919: 
920: class SystemStatusTests(unittest.TestCase):
921:     """AC-007: truthful read-only runtime facts, nothing else."""
922: 
923:     def setUp(self) -> None:
924:         self.page = SystemStatusPage()
925: 
926:     def tearDown(self) -> None:
927:         self.page.deleteLater()
928: 
929:     def test_shows_all_required_facts(self) -> None:
930:         facts = collect_runtime_facts()
931:         names = tuple(name for name, _ in facts)
932:         self.assertEqual(
933:             names,
934:             (
935:                 "Workbench version",
936:                 "Python version",
937:                 "PySide6 version",
938:                 "Qt runtime version",
939:                 "Operating system",
940:                 "Architecture",
941:             ),
942:         )
943:         for row, (_, value) in enumerate(facts):
944:             label = self.page.findChild(QWidget, f"status_value_{row}")
945:             self.assertIsNotNone(label)
946:             self.assertEqual(label.text(), value)
947:             self.assertTrue(value.strip())
948: 
949:     def test_facts_match_the_real_environment(self) -> None:
950:         facts = dict(collect_runtime_facts())
951:         self.assertEqual(facts["Workbench version"], APP_VERSION)
952:         self.assertEqual(facts["Python version"], platform.python_version())
953:         self.assertEqual(facts["PySide6 version"], metadata.version("PySide6"))
954:         self.assertEqual(facts["Qt runtime version"], qVersion())
955:         self.assertEqual(facts["Operating system"], platform.system())
956:         self.assertEqual(facts["Architecture"], platform.machine())
957: 
958:     def test_collects_no_machine_identifiers(self) -> None:
959:         joined = " ".join(value for _, value in collect_runtime_facts()).lower()
960:         for forbidden in ("hostname", "user", "machine-id", "serial", "uuid", "ip "):
961:             self.assertNotIn(forbidden, joined)
962: 
963:     def test_page_states_no_network_and_has_no_controls(self) -> None:
964:         note = self.page.findChild(QWidget, "status_note")
965:         self.assertIsNotNone(note)
966:         self.assertIn("no network", note.text().lower())
967:         # WB1-M02 section 2.2 requires exactly one functional action: the
968:         # "Refresh status" diagnostics button. No other control is allowed.
969:         buttons = self.page.findChildren(QPushButton)
970:         self.assertEqual(len(buttons), 1)
971:         self.assertEqual(buttons[0].objectName(), "system_status_refresh_button")
972:         self.assertEqual(buttons[0].text(), "Refresh status")
973: 
974: 
975: class DashboardDiagnosticsTests(unittest.TestCase):
976:     """WB1-M02 AC-007: health summary, derived counts, timestamp, Refresh."""
977: 
978:     def setUp(self) -> None:
979:         self.snapshot = make_diagnostics_snapshot(
980:             (
981:                 CheckStatus.PASS,
982:                 CheckStatus.PASS,
983:                 CheckStatus.UNKNOWN,
984:                 CheckStatus.FAIL,
985:                 CheckStatus.PASS,
986:             )
987:         )
988:         self.collector = FakeDiagnosticsCollector([self.snapshot])
989:         self.page = DashboardPage(collector=self.collector)
990: 
991:     def tearDown(self) -> None:
992:         self.page.deleteLater()
993: 
994:     def _label(self, name: str) -> QWidget:
995:         label = self.page.findChild(QWidget, name)
996:         self.assertIsNotNone(label, name)
997:         return label
998: 
999:     def test_health_summary_is_derived_from_the_snapshot(self) -> None:
1000:         self.assertEqual(
1001:             self._label("runtime_health_overall").text(),
1002:             "Overall state: NOT READY",
1003:         )
1004:         self.assertEqual(
1005:             self._label("runtime_health_counts").text(),
1006:             "PASS: 3, UNKNOWN: 1, FAIL: 1",
1007:         )
1008:         self.assertEqual(
1009:             self._label("runtime_health_checked_at").text(),
1010:             f"Last local check: {format_checked_at(self.snapshot.checked_at)}",
1011:         )
1012: 
1013:     def test_counts_are_derived_not_hardcoded(self) -> None:
1014:         other = make_diagnostics_snapshot((CheckStatus.UNKNOWN,) * 5)
1015:         page = DashboardPage(collector=FakeDiagnosticsCollector([other]))
1016:         self.addCleanup(page.deleteLater)
1017:         counts = page.findChild(QWidget, "runtime_health_counts")
1018:         self.assertIsNotNone(counts)
1019:         self.assertEqual(counts.text(), "PASS: 0, UNKNOWN: 5, FAIL: 0")
1020:         overall = page.findChild(QWidget, "runtime_health_overall")
1021:         self.assertIsNotNone(overall)
1022:         self.assertEqual(overall.text(), "Overall state: DEGRADED")
1023: 
1024:     def test_disclaimer_separates_health_from_capability_readiness(self) -> None:
1025:         text = self._label("runtime_health_disclaimer").text().lower()
1026:         for phrase in (
1027:             "not product capability readiness",
1028:             "trading readiness",
1029:             "broker connectivity",
1030:             "release approval",
1031:         ):
1032:             self.assertIn(phrase, text)
1033: 
1034:     def test_refresh_button_reruns_diagnostics_and_updates_display(self) -> None:
1035:         healthy = make_diagnostics_snapshot(
1036:             (CheckStatus.PASS,) * 5,
1037:             checked_at=datetime(2026, 12, 4, 8, 0, 0, tzinfo=timezone.utc),
1038:         )
1039:         self.collector.snapshots.append(healthy)
1040:         button = self.page.findChild(QPushButton, "dashboard_refresh_button")
1041:         self.assertIsNotNone(button)
1042:         button.click()
1043:         QApplication.processEvents()
1044:         self.assertEqual(self.collector.calls, 2)
1045:         self.assertEqual(
1046:             self._label("runtime_health_overall").text(),
1047:             "Overall state: HEALTHY",
1048:         )
1049:         self.assertEqual(
1050:             self._label("runtime_health_counts").text(),
1051:             "PASS: 5, UNKNOWN: 0, FAIL: 0",
1052:         )
1053:         self.assertEqual(
1054:             self._label("runtime_health_checked_at").text(),
1055:             f"Last local check: {format_checked_at(healthy.checked_at)}",
1056:         )
1057: 
1058:     def test_refresh_button_is_enabled_and_keyboard_accessible(self) -> None:
1059:         buttons = self.page.findChildren(QPushButton)
1060:         self.assertEqual(len(buttons), 1)
1061:         button = buttons[0]
1062:         self.assertTrue(button.isEnabled())
1063:         self.assertNotEqual(button.focusPolicy(), Qt.FocusPolicy.NoFocus)
1064: 
1065:     def test_no_progress_indicators_exist(self) -> None:
1066:         self.assertEqual(self.page.findChildren(QProgressBar), [])
1067: 
1068:     def test_capability_cards_remain_visible_with_injected_collector(self) -> None:
1069:         for capability in CAPABILITIES:
1070:             label = self.page.findChild(
1071:                 QWidget, f"capability_status_{capability.capability_id}"
1072:             )
1073:             self.assertIsNotNone(label, capability.capability_id)
1074:             self.assertEqual(label.text(), "NOT IMPLEMENTED")
1075: 
1076:     def test_real_collector_produces_a_structurally_truthful_summary(self) -> None:
1077:         page = DashboardPage()
1078:         self.addCleanup(page.deleteLater)
1079:         counts = page.findChild(QWidget, "runtime_health_counts")
1080:         self.assertIsNotNone(counts)
1081:         parts = dict(
1082:             (part.split(":")[0].strip(), int(part.split(":")[1]))
1083:             for part in counts.text().split(",")
1084:         )
1085:         self.assertEqual(sum(parts.values()), len(CHECK_IDS))
1086:         overall = page.findChild(QWidget, "runtime_health_overall")
1087:         self.assertIsNotNone(overall)
1088:         self.assertIn(
1089:             overall.text(),
1090:             (
1091:                 "Overall state: HEALTHY",
1092:                 "Overall state: DEGRADED",
1093:                 "Overall state: NOT READY",
1094:                 "Overall state: UNAVAILABLE",
1095:             ),
1096:         )
1097:         checked = page.findChild(QWidget, "runtime_health_checked_at")
1098:         self.assertIsNotNone(checked)
1099:         self.assertRegex(
1100:             checked.text(),
1101:             r"Last local check: \d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}[+-]\d{2}:\d{2}",
1102:         )
1103: 
1104: 
1105: class SystemStatusDiagnosticsTests(unittest.TestCase):
1106:     """WB1-M02 AC-008: facts preserved + full diagnostics display."""
1107: 
1108:     def setUp(self) -> None:
1109:         self.snapshot = make_diagnostics_snapshot(
1110:             (
1111:                 CheckStatus.PASS,
1112:                 CheckStatus.FAIL,
1113:                 CheckStatus.UNKNOWN,
1114:                 CheckStatus.PASS,
1115:                 CheckStatus.PASS,
1116:             )
1117:         )
1118:         self.collector = FakeDiagnosticsCollector([self.snapshot])
1119:         self.page = SystemStatusPage(collector=self.collector)
1120: 
1121:     def tearDown(self) -> None:
1122:         self.page.deleteLater()
1123: 
1124:     def test_required_facts_are_preserved(self) -> None:
1125:         for row in range(6):
1126:             label = self.page.findChild(QWidget, f"status_value_{row}")
1127:             self.assertIsNotNone(label, row)
1128:             self.assertTrue(label.text().strip())
1129: 
1130:     def test_every_check_renders_id_state_label_and_detail(self) -> None:
1131:         for index, check in enumerate(self.snapshot.checks):
1132:             state = self.page.findChild(QWidget, f"diagnostics_state_{index}")
1133:             check_id = self.page.findChild(QWidget, f"diagnostics_id_{index}")
1134:             label_text = self.page.findChild(QWidget, f"diagnostics_label_{index}")
1135:             detail = self.page.findChild(QWidget, f"diagnostics_detail_{index}")
1136:             self.assertIsNotNone(state, index)
1137:             self.assertIsNotNone(check_id, index)
1138:             self.assertIsNotNone(label_text, index)
1139:             self.assertIsNotNone(detail, index)
1140:             self.assertEqual(state.text(), check.status.value)
1141:             self.assertEqual(check_id.text(), check.check_id)
1142:             self.assertEqual(label_text.text(), check.label)
1143:             self.assertEqual(detail.text(), check.detail)
1144:         blocks = [
1145:             widget
1146:             for widget in self.page.findChildren(QWidget)
[Output truncated. Continue reading with offset: 1147]

**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\src\\quantforge_workbench\\diagnostics.py"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\diagnostics.py, lines 1-684
1: """Typed, immutable local runtime diagnostics (Mission WB1-M02, section 3).
2: 
3: This module implements the bounded diagnostics contract of WB1-M02: five
4: deterministic, read-only local runtime checks with stable identifiers,
5: typed immutable result records, an ordered snapshot carrying a
6: timezone-aware local timestamp, and the fixed health aggregation
7: (:func:`aggregate_health`).
8: 
9: Guarantees:
10: 
11: - Collection is synchronous, short and bounded. It performs no network,
12:   subprocess, shell, file-write, database, registry-write or broker side
13:   effect. The only inputs are the Python runtime, installed distribution
14:   metadata (read-only), the Qt runtime version string, the existing
15:   immutable capability registry, the application constants and the local
16:   clock.
17: - No hostnames, usernames, account names, serial numbers, MAC addresses,
18:   machine IDs, environment variables/secrets or personal paths are
19:   collected.
20: - Per-check exceptions become explicit ``UNKNOWN`` results with a safe
21:   detail (exception type name only — never stack traces, messages or
22:   host information).
23: - Capability availability is not an input to health aggregation. The
24:   expected ``NOT_IMPLEMENTED`` baseline status of the seven capability
25:   domains is truthful product state, not a runtime failure, and a healthy
26:   runtime never implies that any product capability, persistence, job,
27:   repository operation, market data, MT5 or trading is available.
28: 
29: All collection logic lives here, outside Qt page construction, so it is
30: covered by isolated standard-library unit tests
31: (``tests/workbench/test_diagnostics.py``).
32: """
33: 
34: from __future__ import annotations
35: 
36: import re
37: import sys
38: from dataclasses import dataclass
39: from datetime import datetime
40: from enum import Enum
41: from importlib import metadata as importlib_metadata
42: from typing import Callable, Final, Sequence
43: 
44: from PySide6.QtCore import qVersion
45: 
46: from . import APP_ID, APP_VERSION
47: from .domain.capability_registry import CAPABILITIES, Capability, CapabilityStatus
48: 
49: __all__ = [
50:     "CANONICAL_PYSIDE6_REQUIREMENT",
51:     "CHECK_IDS",
52:     "CHECK_SPECS",
53:     "CheckResult",
54:     "CheckSpec",
55:     "CheckStatus",
56:     "DiagnosticsSnapshot",
57:     "HEALTH_COUNT_ORDER",
58:     "HealthStatus",
59:     "PYTHON_MAX_VERSION_EXCLUSIVE",
60:     "PYTHON_MIN_VERSION",
61:     "REQUIRED_CHECK_COUNT",
62:     "aggregate_health",
63:     "check_capability_registry",
64:     "check_python_supported",
65:     "check_pyside6_requirement",
66:     "check_qt_compatibility",
67:     "check_workbench_distribution",
68:     "collect_diagnostics",
69:     "count_by_status",
70:     "current_local_timestamp",
71:     "format_checked_at",
72:     "overall_health",
73: ]
74: 
75: #: Supported Python range (Mission WB1-M02 section 3.2, check
76: #: ``runtime.python_supported``): inclusive lower bound and exclusive
77: #: upper bound as ``(major, minor)`` pairs.
78: PYTHON_MIN_VERSION: Final[tuple[int, int]] = (3, 11)
79: PYTHON_MAX_VERSION_EXCLUSIVE: Final[tuple[int, int]] = (3, 15)
80: 
81: #: The canonical pinned PySide6 requirement (Mission WB1-M02 section 3.2,
82: #: check ``runtime.pyside6_requirement``). Parsed with the narrowly scoped
83: #: standard-library pattern below; no parser dependency is added.
84: CANONICAL_PYSIDE6_REQUIREMENT: Final[str] = "PySide6==6.12.0"
85: _PYSIDE6_PIN_PATTERN: Final[re.Pattern[str]] = re.compile(
86:     r"^PySide6==(\d+\.\d+\.\d+)$", re.IGNORECASE
87: )
88: 
89: #: The seven capability domains required by the WB1-M02 baseline
90: #: (Mission WB1-M01 section 2.2); the registry invariant check enforces
91: #: this exact count.
92: REQUIRED_CHECK_COUNT: Final[int] = 5
93: _REQUIRED_CAPABILITY_COUNT: Final[int] = 7
94: 
95: 
96: class CheckStatus(Enum):
97:     """Disposition of one diagnostic check.
98: 
99:     ``UNKNOWN`` is the honest disposition whenever evidence is missing,
100:     unreadable or indeterminate — it is never silently upgraded to
101:     ``PASS``.
102:     """
103: 
104:     PASS = "PASS"
105:     FAIL = "FAIL"
106:     UNKNOWN = "UNKNOWN"
107: 
108: 
109: class HealthStatus(Enum):
110:     """Overall health of the local Workbench runtime (section 3.3).
111: 
112:     The three states are fixed by the contract. ``display`` renders the
113:     operator-visible text (``NOT READY`` for :attr:`NOT_READY`).
114:     """
115: 
116:     HEALTHY = "HEALTHY"
117:     DEGRADED = "DEGRADED"
118:     NOT_READY = "NOT_READY"
119: 
120:     @property
121:     def display(self) -> str:
122:         return self.value.replace("_", " ")
123: 
124: 
125: @dataclass(frozen=True)
126: class CheckSpec:
127:     """Stable identifier plus human-readable label of one check."""
128: 
129:     check_id: str
130:     label: str
131: 
132: 
133: #: The required checks in their fixed, stable order (section 3.2 table).
134: CHECK_SPECS: Final[tuple[CheckSpec, ...]] = (
135:     CheckSpec("runtime.python_supported", "Python version supported"),
136:     CheckSpec("runtime.workbench_distribution", "Workbench distribution installed"),
137:     CheckSpec("runtime.pyside6_requirement", "PySide6 requirement satisfied"),
138:     CheckSpec("runtime.qt_compatibility", "Qt runtime compatibility"),
139:     CheckSpec("workbench.capability_registry", "Capability registry integrity"),
140: )
141: 
142: #: The stable check identifiers in their fixed order.
143: CHECK_IDS: Final[tuple[str, ...]] = tuple(spec.check_id for spec in CHECK_SPECS)
144: 
145: #: Display order for the derived dashboard counts (section 2.1 item 2).
146: HEALTH_COUNT_ORDER: Final[tuple[CheckStatus, ...]] = (
147:     CheckStatus.PASS,
148:     CheckStatus.UNKNOWN,
149:     CheckStatus.FAIL,
150: )
151: 
152: 
153: @dataclass(frozen=True)
154: class CheckResult:
155:     """One typed, immutable diagnostic result (section 3.3).
156: 
157:     ``detail`` is always evidence-based and safe: it never contains stack
158:     traces, secrets or unnecessary host information.
159:     """
160: 
161:     check_id: str
162:     label: str
163:     status: CheckStatus
164:     detail: str
165: 
166: 
167: @dataclass(frozen=True)
168: class DiagnosticsSnapshot:
169:     """An immutable diagnostics snapshot (section 3.3).
170: 
171:     ``checks`` is the ordered tuple of results for the fixed check set;
172:     ``checked_at`` is the actual timezone-aware local time of the
173:     collection run. A snapshot has no history and no mutating API: a
174:     refresh produces a new snapshot and replaces the in-memory one.
175:     """
176: 
177:     checks: tuple[CheckResult, ...]
178:     checked_at: datetime
179: 
180: 
181: def _spec(check_id: str) -> CheckSpec:
182:     for spec in CHECK_SPECS:
183:         if spec.check_id == check_id:
184:             return spec
185:     raise KeyError(check_id)
186: 
187: 
188: def _result(spec: CheckSpec, status: CheckStatus, detail: str) -> CheckResult:
189:     return CheckResult(spec.check_id, spec.label, status, detail)
190: 
191: 
192: def _parse_version_tuple(text: object) -> tuple[int, ...] | None:
193:     """Parse a dotted numeric version, or return None when unreadable."""
194:     cleaned = str(text).strip()
195:     if not cleaned:
196:         return None
197:     parts: list[int] = []
198:     for chunk in cleaned.split("."):
199:         chunk = chunk.strip()
200:         if not chunk.isdigit():
201:             return None
202:         parts.append(int(chunk))
203:     return tuple(parts) if parts else None
204: 
205: 
206: def _format_version(version: Sequence[int]) -> str:
207:     return ".".join(str(part) for part in version)
208: 
209: 
210: def check_python_supported(
211:     python_version: Sequence[int] | None = None,
212: ) -> CheckResult:
213:     """Check ``runtime.python_supported``: Python satisfies >=3.11,<3.15.
214: 
215:     Out of range is ``FAIL``; an unreadable version is ``UNKNOWN``. When
216:     ``python_version`` is None the live :data:`sys.version_info` is used.
217:     """
218:     spec = _spec("runtime.python_supported")
219:     raw = sys.version_info if python_version is None else python_version
220:     try:
221:         major = int(raw[0])
222:         minor = int(raw[1])
223:     except (TypeError, IndexError, ValueError):
224:         return _result(
225:             spec, CheckStatus.UNKNOWN, "Python version could not be read"
226:         )
227:     if (major, minor) < PYTHON_MIN_VERSION:
228:         return _result(
229:             spec,
230:             CheckStatus.FAIL,
231:             f"Python {_format_version((major, minor))} is below the supported "
232:             f"minimum {'.'.join(map(str, PYTHON_MIN_VERSION))} "
233:             "(supported range >=3.11,<3.15)",
234:         )
235:     if (major, minor) >= PYTHON_MAX_VERSION_EXCLUSIVE:
236:         return _result(
237:             spec,
238:             CheckStatus.FAIL,
239:             f"Python {_format_version((major, minor))} is above the supported "
240:             f"exclusive maximum {'.'.join(map(str, PYTHON_MAX_VERSION_EXCLUSIVE))} "
241:             "(supported range >=3.11,<3.15)",
242:         )
243:     try:
244:         rendered = _format_version(tuple(raw)[:3])
245:     except (TypeError, IndexError):
246:         rendered = _format_version((major, minor))
247:     return _result(
248:         spec,
249:         CheckStatus.PASS,
250:         f"Python {rendered} satisfies the supported range >=3.11,<3.15",
251:     )
252: 
253: 
254: def check_workbench_distribution(
255:     version_provider: Callable[[str], str] | None = None,
256:     expected_version: str = APP_VERSION,
257: ) -> CheckResult:
258:     """Check ``runtime.workbench_distribution``.
259: 
260:     The installed ``quantforge-workbench`` distribution metadata must
261:     exist and its version must match ``APP_VERSION``. Missing or
262:     mismatching metadata is ``FAIL``; an unexpected exception propagates
263:     to the bounded runner and becomes ``UNKNOWN``.
264:     """
265:     spec = _spec("runtime.workbench_distribution")
266:     provider = version_provider if version_provider is not None else importlib_metadata.version
267:     try:
268:         installed = str(provider(APP_ID)).strip()
269:     except importlib_metadata.PackageNotFoundError:
270:         return _result(
271:             spec,
272:             CheckStatus.FAIL,
273:             f"installed distribution metadata for '{APP_ID}' was not found",
274:         )
275:     if not installed:
276:         return _result(
277:             spec,
278:             CheckStatus.FAIL,
279:             f"installed distribution metadata for '{APP_ID}' reports an empty version",
280:         )
281:     if installed != expected_version:
282:         return _result(
283:             spec,
284:             CheckStatus.FAIL,
285:             f"installed {APP_ID} version {installed} does not match the "
286:             f"application version {expected_version}",
287:         )
288:     return _result(
289:         spec,
290:         CheckStatus.PASS,
291:         f"installed {APP_ID} metadata version {installed} matches "
292:         f"the application version {expected_version}",
293:     )
294: 
295: 
296: def check_pyside6_requirement(
297:     requires_provider: Callable[[str], list[str] | None] | None = None,
298:     installed_version_provider: Callable[[str], str] | None = None,
299:     canonical_pin: str = CANONICAL_PYSIDE6_REQUIREMENT,
300: ) -> CheckResult:
301:     """Check ``runtime.pyside6_requirement``.
302: 
303:     The installed Workbench metadata must declare the canonical pinned
304:     requirement ``PySide6==6.12.0`` (parsed with the narrowly scoped
305:     standard-library pattern above — no parser dependency) and the
306:     installed PySide6 distribution must satisfy it. Missing or mismatched
307:     declarations are ``FAIL``; metadata that cannot be parsed into the
308:     canonical pinned form is ``UNKNOWN``.
309:     """
310:     spec = _spec("runtime.pyside6_requirement")
311:     requires_lookup = (
312:         requires_provider if requires_provider is not None else importlib_metadata.requires
313:     )
314:     installed_lookup = (
315:         installed_version_provider
316:         if installed_version_provider is not None
317:         else importlib_metadata.version
318:     )
319:     try:
320:         requirements = requires_lookup(APP_ID)
321:     except importlib_metadata.PackageNotFoundError:
322:         return _result(
323:             spec,
324:             CheckStatus.FAIL,
325:             f"installed distribution metadata for '{APP_ID}' was not found",
326:         )
327:     if requirements is None:
328:         return _result(
329:             spec,
330:             CheckStatus.FAIL,
331:             f"installed distribution metadata for '{APP_ID}' declares no requirements",
332:         )
333:     declared: str | None = None
334:     for requirement in requirements:
335:         name = str(requirement).strip()
336:         if name[:7].lower() == "pyside6":
337:             declared = name
338:             break
339:     if declared is None:
340:         return _result(
341:             spec,
342:             CheckStatus.FAIL,
343:             f"declared requirements of {APP_ID} do not include PySide6",
344:         )
345:     declared_match = _PYSIDE6_PIN_PATTERN.match(declared)
346:     if declared_match is None:
347:         return _result(
348:             spec,
349:             CheckStatus.UNKNOWN,
350:             f"declared PySide6 requirement '{declared}' is not in the "
351:             "canonical pinned form 'PySide6==X.Y.Z'; the pin cannot be verified",
352:         )
353:     declared_version = declared_match.group(1)
354:     canonical_match = _PYSIDE6_PIN_PATTERN.match(canonical_pin.strip())
355:     if canonical_match is None:
356:         return _result(
357:             spec,
358:             CheckStatus.UNKNOWN,
359:             "the canonical PySide6 pin itself could not be parsed",
360:         )
361:     canonical_version = canonical_match.group(1)
362:     if declared_version != canonical_version:
363:         return _result(
364:             spec,
365:             CheckStatus.FAIL,
366:             f"declared pin '{declared}' does not match the canonical pin "
367:             f"'{CANONICAL_PYSIDE6_REQUIREMENT}'",
368:         )
369:     try:
370:         installed_raw = str(installed_lookup("PySide6")).strip()
371:     except importlib_metadata.PackageNotFoundError:
372:         return _result(
373:             spec,
374:             CheckStatus.FAIL,
375:             "installed PySide6 distribution metadata was not found",
376:         )
377:     installed_version = _parse_version_tuple(installed_raw)
378:     if installed_version is None:
379:         return _result(
380:             spec,
381:             CheckStatus.UNKNOWN,
382:             f"installed PySide6 version '{installed_raw}' could not be parsed",
383:         )
384:     if installed_version != _parse_version_tuple(canonical_version):
385:         return _result(
386:             spec,
387:             CheckStatus.FAIL,
388:             f"installed PySide6 {_format_version(installed_version)} does not "
389:             f"satisfy the canonical pin '{CANONICAL_PYSIDE6_REQUIREMENT}'",
390:         )
391:     return _result(
392:         spec,
393:         CheckStatus.PASS,
394:         f"declared requirement '{CANONICAL_PYSIDE6_REQUIREMENT}' is satisfied "
395:         f"by the installed PySide6 {_format_version(installed_version)}",
396:     )
397: 
398: 
399: def check_qt_compatibility(
400:     qt_version: str | None = None,
401:     pyside6_version_provider: Callable[[str], str] | None = None,
402: ) -> CheckResult:
403:     """Check ``runtime.qt_compatibility``.
404: 
405:     The Qt runtime version must be present and major/minor-compatible
406:     with the installed PySide6 distribution. A missing or incompatible
407:     version is ``FAIL``; anything indeterminate (unparseable Qt or
408:     PySide6 version strings) is ``UNKNOWN``.
409:     """
410:     spec = _spec("runtime.qt_compatibility")
411:     provider = (
412:         pyside6_version_provider
413:         if pyside6_version_provider is not None
414:         else importlib_metadata.version
415:     )
416:     runtime_raw = qVersion() if qt_version is None else qt_version
417:     runtime_clean = str(runtime_raw).strip()
418:     if not runtime_clean:
419:         return _result(spec, CheckStatus.FAIL, "Qt runtime version is not available")
420:     runtime_version = _parse_version_tuple(runtime_clean)
421:     if runtime_version is None or len(runtime_version) < 2:
422:         return _result(
423:             spec,
424:             CheckStatus.UNKNOWN,
425:             f"Qt runtime version '{runtime_clean}' could not be parsed",
426:         )
427:     try:
428:         installed_raw = str(provider("PySide6")).strip()
429:     except importlib_metadata.PackageNotFoundError:
430:         return _result(
431:             spec,
432:             CheckStatus.FAIL,
433:             "installed PySide6 distribution metadata was not found",
434:         )
435:     installed_version = _parse_version_tuple(installed_raw)
436:     if installed_version is None or len(installed_version) < 2:
437:         return _result(
438:             spec,
439:             CheckStatus.UNKNOWN,
440:             f"installed PySide6 version '{installed_raw}' could not be parsed",
441:         )
442:     if runtime_version[:2] == installed_version[:2]:
443:         return _result(
444:             spec,
445:             CheckStatus.PASS,
446:             f"Qt runtime {runtime_clean} is major/minor-compatible with "
447:             f"PySide6 {installed_raw}",
448:         )
449:     return _result(
450:         spec,
451:         CheckStatus.FAIL,
452:         f"Qt runtime {runtime_clean} is not major/minor-compatible with "
453:         f"PySide6 {installed_raw}",
454:     )
455: 
456: 
457: def check_capability_registry(
458:     capabilities: Sequence[Capability] | None = None,
459: ) -> CheckResult:
460:     """Check ``workbench.capability_registry``.
461: 
462:     Verifies the structural invariants of the immutable capability
463:     registry: exactly seven records, non-empty unique IDs, non-empty
464:     titles and valid statuses. At the WB1-M02 baseline all seven
465:     statuses must remain ``NOT_IMPLEMENTED`` — that expected product
466:     state is the PASS condition, not a failure. Broken structure or an
467:     unexpected status is ``FAIL``; an unexpected exception becomes
468:     ``UNKNOWN`` via the bounded runner.
469:     """
470:     spec = _spec("workbench.capability_registry")
471:     records = tuple(CAPABILITIES if capabilities is None else capabilities)
472:     if len(records) != _REQUIRED_CAPABILITY_COUNT:
473:         return _result(
474:             spec,
475:             CheckStatus.FAIL,
476:             f"expected exactly {_REQUIRED_CAPABILITY_COUNT} capability "
477:             f"records, found {len(records)}",
478:         )
479:     seen_ids: set[str] = set()
480:     for index, record in enumerate(records):
481:         if not isinstance(record, Capability):
482:             return _result(
483:                 spec,
484:                 CheckStatus.FAIL,
485:                 f"capability record {index} is not a Capability instance",
486:             )
487:         capability_id = record.capability_id
488:         if not isinstance(capability_id, str) or not capability_id.strip():
489:             return _result(
490:                 spec,
491:                 CheckStatus.FAIL,
492:                 f"capability record {index} has a missing or empty capability_id",
493:             )
494:         if capability_id in seen_ids:
495:             return _result(
496:                 spec,
497:                 CheckStatus.FAIL,
498:                 f"duplicate capability_id '{capability_id}' at record {index}",
499:             )
500:         seen_ids.add(capability_id)
501:         if not isinstance(record.title, str) or not record.title.strip():
502:             return _result(
503:                 spec,
504:                 CheckStatus.FAIL,
505:                 f"capability '{capability_id}' has a missing or empty title",
506:             )
507:         status = record.status
508:         if not isinstance(status, CapabilityStatus):
509:             return _result(
510:                 spec,
511:                 CheckStatus.FAIL,
512:                 f"capability '{capability_id}' has an invalid status",
513:             )
514:         if status is not CapabilityStatus.NOT_IMPLEMENTED:
515:             return _result(
516:                 spec,
517:                 CheckStatus.FAIL,
518:                 f"capability '{capability_id}' reports unexpected status "
519:                 f"{status.name} at the WB1-M02 baseline",
520:             )
521:     return _result(
522:         spec,
523:         CheckStatus.PASS,
524:         f"{_REQUIRED_CAPABILITY_COUNT} capability records verified; all "
525:         "statuses are the expected NOT_IMPLEMENTED baseline (product "
526:         "capability availability is reported separately and is not an "
527:         "input to runtime health)",
528:     )
529: 
530: 
531: #: The bounded runner for each check identifier.
532: _CHECK_RUNNERS: Final[dict[str, Callable[[], CheckResult]]] = {
533:     "runtime.python_supported": check_python_supported,
534:     "runtime.workbench_distribution": check_workbench_distribution,
535:     "runtime.pyside6_requirement": check_pyside6_requirement,
536:     "runtime.qt_compatibility": check_qt_compatibility,
537:     "workbench.capability_registry": check_capability_registry,
538: }
539: 
540: 
541: def _run_bounded_check(runner: Callable[[], CheckResult], spec: CheckSpec) -> CheckResult:
542:     """Run one check; convert any exception into an explicit UNKNOWN.
543: 
544:     The safe detail carries the exception type name only — never stack
545:     traces, messages, secrets or host information (section 3.4).
546:     """
547:     try:
548:         result = runner()
549:     except Exception as exc:  # noqa: BLE001 — contract: never crash collection
550:         return _result(
551:             spec,
552:             CheckStatus.UNKNOWN,
553:             f"check could not complete ({type(exc).__name__})",
554:         )
555:     if (
556:         not isinstance(result, CheckResult)
557:         or result.check_id != spec.check_id
558:         or not isinstance(result.status, CheckStatus)
559:         or not isinstance(result.detail, str)
560:     ):
561:         return _result(
562:             spec,
563:             CheckStatus.UNKNOWN,
564:             "check returned an unexpected result shape",
565:         )
566:     return result
567: 
568: 
569: def current_local_timestamp() -> datetime:
570:     """The actual local time as a timezone-aware datetime (one read)."""
571:     return datetime.now().astimezone()
572: 
573: 
574: def format_checked_at(moment: datetime) -> str:
575:     """Operator-visible rendering of a snapshot timestamp."""
576:     return moment.isoformat(sep=" ", timespec="seconds")
577: 
578: 
579: def aggregate_health(checks: Sequence[CheckResult] | None) -> HealthStatus:
580:     """Strict defensive aggregation of section 3.3 (corrective CR02 rules A-D).
581: 
582:     Rule A (FAIL precedence): if ANY valid :class:`CheckResult` in the
583:     collection has ``status is CheckStatus.FAIL``, the result is
584:     ``NOT_READY`` — this takes precedence even when other checks are
585:     missing, duplicated, malformed or ``UNKNOWN``.
586: 
587:     Rule B (completeness and structural integrity): ``HEALTHY`` is
588:     prohibited unless ALL of the following hold: exactly five results
589:     exist; every item is a valid ``CheckResult``; every ``check_id`` is a
590:     nonempty string; every required identifier appears exactly once; no
591:     unexpected identifier exists; the ordered identifier tuple exactly
592:     matches :data:`CHECK_IDS`; every status is a valid
593:     :class:`CheckStatus`; every label and detail is a nonempty string.
594:     Any structural failure yields ``DEGRADED``. An empty or missing
595:     (``None``) collection never yields ``HEALTHY`` and never raises.
596: 
597:     Rule C (UNKNOWN): structure valid but any result ``UNKNOWN`` ->
598:     ``DEGRADED``.
599: 
600:     Rule D (HEALTHY): only when all five exact required checks are
601:     present exactly once, in canonical order, with valid nonempty fields,
602:     and every status is ``PASS``. No shortcut based on list length alone
603:     is allowed.
604: 
605:     Capability availability never influences health aggregation: the
606:     expected ``NOT_IMPLEMENTED`` capability statuses remain valid,
607:     healthy runtime evidence. The function is synchronous, deterministic
608:     and side-effect free.
609:     """
610:     if checks is None:
611:         return HealthStatus.DEGRADED
612:     try:
613:         results = tuple(checks)
614:     except TypeError:
615:         return HealthStatus.DEGRADED
616: 
617:     # Rule A — FAIL precedence over every structural condition.
618:     for result in results:
619:         if isinstance(result, CheckResult) and result.status is CheckStatus.FAIL:
620:             return HealthStatus.NOT_READY
621: 
622:     # Rule B — completeness and structural integrity.
623:     if len(results) != len(CHECK_IDS):
624:         return HealthStatus.DEGRADED
625:     ordered_ids: list[str] = []
626:     for result in results:
627:         if not isinstance(result, CheckResult):
628:             return HealthStatus.DEGRADED
629:         check_id = result.check_id
630:         if not isinstance(check_id, str) or not check_id:
631:             return HealthStatus.DEGRADED
632:         if not isinstance(result.status, CheckStatus):
633:             return HealthStatus.DEGRADED
634:         if not isinstance(result.label, str) or not result.label:
635:             return HealthStatus.DEGRADED
636:         if not isinstance(result.detail, str) or not result.detail:
637:             return HealthStatus.DEGRADED
638:         ordered_ids.append(check_id)
639:     # CHECK_IDS is unique, so exact tuple equality implies: every required
640:     # identifier exactly once, no unexpected identifier, canonical order.
641:     if tuple(ordered_ids) != CHECK_IDS:
642:         return HealthStatus.DEGRADED
643: 
644:     # Rule C — UNKNOWN without FAIL.
645:     if any(result.status is CheckStatus.UNKNOWN for result in results):
646:         return HealthStatus.DEGRADED
647: 
648:     # Rule D — HEALTHY only for the fully valid, all-PASS collection.
649:     if all(result.status is CheckStatus.PASS for result in results):
650:         return HealthStatus.HEALTHY
651:     # Defensive: a structurally valid collection without FAIL/UNKNOWN and
652:     # not all-PASS cannot occur with the current three-member enum; it
653:     # must never produce HEALTHY.
654:     return HealthStatus.DEGRADED
655: 
656: 
657: def overall_health(snapshot: DiagnosticsSnapshot) -> HealthStatus:
658:     """Overall health of one snapshot (convenience for the UI pages)."""
659:     return aggregate_health(snapshot.checks)
660: 
661: 
662: def count_by_status(checks: Sequence[CheckResult]) -> dict[CheckStatus, int]:
663:     """Derived counts of checks by status; never hardcoded, always 0-filled."""
664:     counts: dict[CheckStatus, int] = {status: 0 for status in CheckStatus}
665:     for result in checks:
666:         if isinstance(result, CheckResult) and isinstance(result.status, CheckStatus):
667:             counts[result.status] += 1
668:     return counts
669: 
670: 
671: def collect_diagnostics() -> DiagnosticsSnapshot:
672:     """Run the five bounded checks once and return an immutable snapshot.
673: 
674:     Read-only and synchronous: no network, subprocess, shell, file-write,
675:     database, registry-write or broker side effect; no threads, jobs or
676:     scheduler (section 3.4). Refresh replaces the in-memory snapshot
677:     only; this function keeps no history.
678:     """
679:     checked_at = current_local_timestamp()
680:     checks = tuple(
681:         _run_bounded_check(_CHECK_RUNNERS[spec.check_id], spec)
682:         for spec in CHECK_SPECS
683:     )
684:     return DiagnosticsSnapshot(checks=checks, checked_at=checked_at)

---

## Assistant

_Thinking:_

Important: `test_ui_smoke.py` asserts import-side-effect guard: `assert QApplication.instance() is None` after importing `quantforge_workbench.app`, `main_window`, etc. M04's `app.py` must not create DB at import. Plan says no import-time I/O. Good. But adding `SettingsDialog`/`AuditDialog` imports in main_window is fine as long as no DB.

Also, `test_ui_smoke.py` `test_first_entry_is_dashboard_on_startup` asserts `sidebar.currentRow() == 0` and Dashboard on startup. M04 Settings `ui.remember_last_page` default false. If the setting is enabled and persisted, startup may restore a different page, which would break this existing test. The test is in `test_ui_smoke.py`, which is in the MODIFY allowlist. But the plan says "ten-entry navigation unchanged" and "Settings ... last-page preferences." It doesn't address this existing test's assumption. If `ui.remember_last_page` is false by default (fresh DB), startup still Dashboard, so test passes. But if the test environment shares a DB with the setting true, it would fail. Tests should use isolated temp DB. The plan's test plan R8-T20 storage health, R8-T11/T12 UI smoke, but no explicit test for settings isolation. Also, `WorkbenchMainWindow()` currently constructs its own `JobController` and `JobCenterPage`; M04 will need services. The existing `test_ui_smoke.py` constructs `WorkbenchMainWindow()` with no args in many tests. If M04 changes the constructor to require services/database, all these tests break. The plan says main_window MODIFY, but does not specify backward-compatible optional injection (e.g., `services: WorkbenchServices | None = None`) so existing tests continue. This is a significant regression risk for AC-019. The plan must specify constructor defaults / test seams. R8's 26-path matrix says `app.py` composes DB/services/UI; `main_window.py` menus, storage status, close guard. But no interface contract. If `WorkbenchMainWindow` opens a production DB in `__init__` by default, the 205-test baseline will fail (tests would touch `%LOCALAPPDATA%` and create files), violating AC-001/AC-019 and the "no import-time I/O" guard. The plan doesn't specify that the DB is opened only in `app.run()`/`create_main_window()` and that `WorkbenchMainWindow` receives an injected services object. This is a major architecture/test-seam gap. Severity HIGH.

Similarly, `JobCenterPage` currently constructs `JobController` if none injected; tests instantiate `JobCenterPage(controller=...)`. If M04 adds persistence requirements to `JobController.__init__`, existing tests constructing `JobController()` and `JobController(jobs=...)` will break. The plan's §11 only changes `_DiagnosticsWorker` signature, not `JobController`. But M04 persistence requires `JobController` to receive a repository/audit port. How? The plan doesn't specify. If `JobController.__init__` gains required args, many existing tests in `test_job_controller.py` and `test_job_center_page.py` (not in allowlist) break. `test_job_center_page.py` is NOT in the allowlist, so its `JobController(jobs=...)` calls cannot be updated. This is another allowlist conflict: M04 cannot change `JobController.__init__` signature in a way that breaks `test_job_center_page.py`, unless it uses optional injection with a no-op/in-memory default. The plan must specify optional persistence injection (`persistence: JobPersistence | None = None`) and behavior when absent (e.g., no persistence, storage health UNKNOWN, M03 behavior). But Mission §3.8 says "never silently falls back to memory-only operation." A default no-op persistence for tests is a test seam, not production; but it must be explicit and not available in production composition. The plan doesn't define this. This is a serious interface/allowlist conflict. Severity HIGH/BLOCKER.

Let me enumerate the non-allowlisted tests that construct `JobController`:
- `test_job_center_page.py` (not allowlisted) constructs `JobController(jobs=(...))`, `JobController()`. If constructor changes, fail. Can't edit.
- `test_job_models.py` maybe not.
- `test_ui_smoke.py` constructs `WorkbenchMainWindow()` (allowlisted for modify, so can adjust). But `test_job_center_page.py` also constructs `WorkbenchMainWindow()` (not allowlisted), so main_window constructor changes must remain backward compatible.
- `test_job_center_page.py` imports `SESSION_NOTICE_TEXT` and asserts exact; can't change without editing test.

Thus, the 26-path allowlist is insufficient for a truthful M04 implementation if it changes `JobController`/`WorkbenchMainWindow` constructor contracts or the notice. The plan's strategy seems to avoid constructor changes by keeping `JobController` API and using optional injection; but it doesn't say. If it keeps `JobController` constructor unchanged, where does persistence come from? Maybe `JobController` gets an optional `persistence` keyword with default None; tests unchanged. But production must inject. The plan doesn't define. If `JobController` creates its own persistence service internally (e.g., opens DB in constructor), tests would create DBs, violating isolation. So optional injection is necessary. The plan's §11 should specify. Gap.

Also, `test_job_center_page.py` `test_no_fabricated_metrics_are_displayed` bans "%" in all QLabel text. If M04 adds storage health percentage, fail. Not likely.

Also, `test_job_center_page.py` `test_page_has_exactly_one_run_button_and_no_progress_controls` requires exactly one QPushButton on the page. If M04 adds a "Settings" button to the page, fail. The plan puts Settings in menus, not page. Good.

Also, `test_ui_smoke.py` `test_no_page_contains_operational_controls` checks capability pages only, not Job Center. Fine.

Also, `test_ui_smoke.py` `test_first_entry_is_dashboard_on_startup` uses `WorkbenchMainWindow()` without DB; if M04's main_window requires services, fail. Need optional defaults.

Also, `test_ui_smoke.py` import guard: `assert QApplication.instance() is None` after imports. If `app.py` imports a module that creates a QApplication or opens DB at import, fail. Plan says no import-time I/O. Good, but implementation must honor.

Now, the plan's §13 says "Settings and Audit dialogs added via menus." The current `main_window.py` has no menu bar. Adding menus is allowed (MODIFY). But `test_job_center_page.py` doesn't check menus. `test_ui_smoke.py` doesn't check menus. Fine. However, adding a `Tools` menu with Event/Audit Log and `Workbench` menu with Settings may change window geometry/margins? `QMainWindow` menu bar adds height, possibly affecting `test_page_is_readable_at_minimum_size` (scroll content width/height). The test allows content width <= viewport+1; menu bar reduces height, maybe scroll, but not width. `test_layout_remains_usable_at_minimum_size` checks sidebar width and stack width > 600; menu bar doesn't reduce width. Fine. `test_initial_size_is_1280x800` checks window size; menu bar doesn't change. Fine.

Now, the plan's Settings `ui.restore_window_size` would restore a saved window size on startup. `test_ui_smoke.py` `test_initial_size_is_1280x800` constructs `WorkbenchMainWindow()` and asserts size 1280x800. If M04's main_window applies restored size by default, and a persisted setting exists, this test could fail. In tests with a fresh temp DB / no services, default false, so 1280x800. But production DB could have true. The existing test doesn't inject services; if default no-op, false. Fine if optional injection. Again, interface contract needed.

Now, the plan's `ui.last_selected_nav_id` default dashboard; `test_first_entry_is_dashboard_on_startup` passes if default false. Fine.

Now, the plan's `ui.window_width`/height defaults 1280/800. `test_initial_size_is_1280x800` expects 1280x800; matches. Good.

Now, the plan's storage status UI. `test_ui_smoke.py` may not check. Fine.

Now, let's consider the R8 plan's claim "22 ACs unchanged" vs the test plan and design gaps. The review needs to produce a finding list with severity, evidence, and exact remediation. I should organize findings:

Blockers (must fix before implementation authorization):
B-01: Allowlist/Mission conflict over stale operator notice and tooltip; `test_job_center_page.py` not in allowlist pins false "not persisted" text. Evidence: job_center_page.py lines 88-91, 242-246; test_job_center_page.py lines 186-196; Mission §2, §4.1; R8 §13, §19; allowlist §7. Remediation: Mission v0.2.0 add `tests/workbench/test_job_center_page.py` to MODIFY (27 paths) and require truthful notice/tooltip updates; or Owner-approved explicit exception. Until then STOP.
B-02: R8's `_DiagnosticsThread.run()` `try/finally: return` silently suppresses exceptions; violates explicit failure/outcome contract; masks fatal exceptions; no safe error class/audit. Evidence: R8 §8.2 lines 464-472. Remediation: remove `return` in `finally`; define `worker.run()` as total with explicit outcome publication; in thread run, `try: ... except BaseException as exc: worker.publish_entry_failure(type(exc).__name__)` (or let it propagate with explicit logging) and never swallow; add deterministic test.
B-03: Mailbox publication vs signal emission ordering unspecified; possible lost outcome and false INDETERMINATE. Evidence: R8 §8.2, §9; current worker emits signals; plan doesn't order publish-before-emit. Remediation: explicit contract: publish to mailbox before any completion signal; signals are wakeups only; test with a concurrently pumping GUI asserting outcome never lost.
B-04: QObject affinity / `moveToThread` not pinned; deleteLater cleanup claim depends on it. Evidence: R8 §8.2, §11; current job_controller.py lines 348-361; plan omits `worker.moveToThread(thread)`. Remediation: explicitly retain `worker.moveToThread(thread)`, state worker affinity, and test `worker.thread() is thread` / `QThread.currentThread()` in callable; ensure `finished -> deleteLater` direct.
B-05: `JobController` persistence injection/API contract and NOT SAVED state not defined; `JobRun` cannot be modified; Mission §3.8 requires NOT SAVED. Evidence: R8 §11/§12/§15; job_models.py frozen fields; allowlist excludes job_models.py; existing non-allowlisted tests construct `JobController` with current signature. Remediation: define optional `persistence` port injection with explicit no-persistence test seam (not production fallback), define controller-side persistence-state map and storage-health enum, define `start_run` return on persistence failure, and add tests; or declare STOP for Mission revision if interface cannot be added without breaking non-allowlisted tests.
B-06: AC→test traceability incomplete; several ACs have no named deterministic test (AC-001, 002, 003, 004, 006, 009, 011, 014, 016, 017, 018; Windows AC-007/020 only manual). Evidence: R8 §14 R8-T01..T23 vs §16 ACs; §17 "Tests" generic. Remediation: add a 22-row AC×test×path×evidence matrix with exact test IDs, negative/fault-injection cases, and Windows evidence artifacts; no AC without a test or explicit manual evidence procedure.
B-07: Pinned SHA unverified and baseline not fresh at pinned HEAD; Owner Approval Record last verified 751da212; R8 pins e3db09e "USER-REPORTED"; no 20/20/6/6 verification at e3db09e; CI #219/#220 fail at e3db09e. Evidence: R8 header/§2/§18/§19; Owner Approval Record §4/§6; Addendum §5 gates. Remediation: re-pin live HEAD, verify 20/20/6/6, run fresh baseline at exact HEAD, record counts/exit codes, or mark pre-implementation BLOCKED. Note: local tree inspection confirms 20/20 CREATE absent and 6/6 MODIFY present at the working tree, but the working tree's HEAD SHA is unverified.
B-08: Event mapping for BLOCKED inconsistent: Mission has `job.blocked`; R8 maps BLOCKED to `job.finished`, leaving `job.blocked` unused; AC-014/AC-011 ambiguity. Evidence: Mission §3.6; R8 §1, §12. Remediation: define exact per-state event mapping (PREPARED→job.prepared, RUNNING→job.started, BLOCKED→job.blocked, PASSED/FAILED/INDETERMINATE→job.finished) or justify alternative and show `job.blocked` usage; update tests/AC traceability.
B-09: Exact schema DDL, trigger/constraint definitions, indexes, and serializer/payload schema versions not specified; AC-003/004/008/014/015 not implementable without invention. Evidence: R8 §12 only prose; Mission §3.2/3.3/3.6; AC-004/008/014/015. Remediation: include exact schema v1 DDL (columns, types, NOT NULL, CHECKs, FKs, indexes, triggers), typed JSON serializer contract (schema version, field names, validation, failure behavior), and audit payload schema per event.
B-10: Settings persistence/atomicity/failure UI and last-page/window-size wiring not designed; AC-006/007/018 gap. Evidence: R8 §12/§13; Mission §3.5; test plan R8-T19 only validation. Remediation: define settings service/repository transaction, rollback, error display, save timing (when boolean enabled), restore validation, and tests.
B-11: Startup DB open/migration failure path and non-zero exit not designed; AC-018. Evidence: R8 §15 only "Fail closed"; app.py current run() shape; Mission §3.8. Remediation: specify safe startup error dialog, exit code, no window/DB recreation, and test via injected failure.

Maybe too many blockers; I should distinguish BLOCKER vs HIGH vs MEDIUM. The user asks for "All blockers and required corrections." I can list blockers and then high/medium findings.

Other findings:
H-01: R8-T02 cleanup assertion racy (fast callable, no gate; destroyed may fire before connection). Evidence: R8 §8.3 steps 1-13. Remediation: gated callable, connect destroyed before release, assert alive then release, wait, pump.
H-02: B1/launch failure coverage incomplete: constructor/moveToThread/connect failures, `start_run` return contract, start_failed vs start_uncertain, close guard trap. Evidence: R8 §5/§6/§11; current `_launch_worker` lines 345-367. Remediation: define stepwise launch failure matrix and explicit outcomes; test each.
H-03: `_on_thread_finished` ordering must be reordered (drain/apply before clearing `_monotonic_started`/refs); current code clears first. Evidence: current lines 487-508; R8 §9. Remediation: explicit ordered algorithm and test that delayed outcome applied by finished retains duration/terminal state.
H-04: Latch placement vs `started` signal and callable; exception before callable could be misclassified FAILED. Evidence: current worker lines 153-163; R8 §5/T10. Remediation: define entry boundary precisely; separate "entry failure" outcome; test latch-set failure and pre-callable exception.
H-05: `take()` before successful apply can lose outcome on `transition_run`/persistence failure. Evidence: R8 §9; current transition_run can raise. Remediation: consume-after-apply or retain/requeue; explicit failure outcome; test injected transition failure.
H-06: Mailbox result kind/signal kind mismatch not explicit; handlers must apply mailbox outcome regardless of waker. Evidence: R8 §9. Remediation: explicit handler algorithm and test crossed signals.
H-07: Existing non-allowlisted tests/constructors regression: `test_job_center_page.py` constructs `JobController(jobs=...)` and `WorkbenchMainWindow()`; plan doesn't define backward-compatible optional injection. Evidence: test_job_center_page.py lines 135-146, 213, 408; allowlist. Remediation: optional injection defaults, no production DB in tests, or Mission revision to add test file.
H-08: UI smoke startup assumptions vs last-page/window-size restore; tests construct `WorkbenchMainWindow()` and expect Dashboard/1280x800. Plan doesn't specify test isolation or default behavior. Evidence: test_ui_smoke.py lines 195-197, 271-275; R8 §13. Remediation: default no-op/no-persistence for tests, inject temp DB, explicit tests.
H-09: Historical CI run IDs/SHAs missing (#211-#214 only labels). Evidence: R8 §18. Remediation: exact run IDs, SHAs, job/step, logs, or remove claim.
H-10: R8's "no event loop" design has no statement on queued worker-thread slot delivery; future maintainability. Evidence: R8 §8.2. Remediation: document constraint and test that no worker-thread event loop is required; ensure no `QTimer`/queued slot in worker.
H-11: T10 "isFinished()==True after the real finished signal" is redundant/ambiguous; `wait()` for never-started thread returns true. Evidence: R8 §7; Qt semantics. Remediation: require `finished` signal receipt plus latch unset plus run still PREPARED; never use `wait()` alone; test never-started case.
H-12: B1 close guard trap; no bounded user-visible resolution. Evidence: R8 §6/§19; main_window close guard lines 440-455. Remediation: define explicit "close after recording start uncertainty" policy or document restart-required; test.
H-13: `SESSION_NOTICE_TEXT` plus tooltip both false; plan only flags notice, not tooltip. Evidence: job_center_page.py lines 242-246 tooltip "Nothing is persisted." Remediation included in B-01.

Need to be careful: The user wants exact file/line references. I have line numbers.

Let me also check the plan's claim "Mission lines 210–233, 271–303" — correct. "job_models.py lines 57–93" — correct. "job_controller.py lines 130–163, 345–465, 467–508" — correct. "main_window.py lines 440–455" — correct. "job_center_page.py lines 88–91" — correct. "pyproject.toml line 10" — correct. "test_job_controller.py lines 334–335" — correct (335 signature). "test_job_controller.py lines 353–421" — correct.

Now, the plan's §2 evidence ledger says "Mission has 22 ACs and 26 paths — VERIFIED." I verified. Good.

Now, the plan's §18 CI debt: The plan says #219 run 49291868419 push FAILURE, #220 run 49291877352 pull_request FAILURE, same HEAD. It lists nine missing targets. I cannot verify CI; classify CI-REPORTED. The user's item 4 asks "Record current CI debt with exact run IDs and source SHAs." The plan does for current. But it doesn't separate repository-quality failures from M04 implementation failures explicitly? It says "Failing job: repository-quality; step: Validate relative Markdown paths and JSON syntax." And "Repository Quality is NOT PASS. It is not M04 implementation or test evidence." Good separation. Historical incomplete. Fine.

Now, the plan's §16 AC matrix status all "PLANNED / NOT EXECUTED." Good. The final disposition says tests NOT EXECUTED. Good. The user's required final state: Implementation NOT STARTED, NOT APPROVED, qf-implementer NOT ENABLED. The report says that. My review must also state it.

Now, verify the plan's 22 ACs "verbatim." I compared; they match. But check AC-019 wording: Mission "existing 205-test suite" — R8 same. AC-020: Mission "`pip check`, test output..." — R8 same. Good. One possible difference: Mission AC-002 says "SQLite uses the pinned stdlib implementation and required connection pragmas; all DB calls remain on the GUI/application thread." R8 same. AC-008 "Every actual Job run is persisted with a unique ID, fixed job/version identity, state, aware timestamps, duration where valid and safe result/error data." R8 same. Good.

Now, the 26-path matrix: R8 lists all 26 exact paths. I verified. But the matrix's "AC" column has inaccuracies:
- `application/__init__.py`: AC 001–022 — package marker doesn't map to all.
- `infrastructure/__init__.py`: AC "—" — okay.
- `ui/dialogs/__init__.py`: "—".
- `tests/workbench/test_workbench_services.py`: AC 018–022 — maybe.
- `test_job_controller.py`: AC 008–010, 017–019 — but also B1/B2/B3, which relate to AC-009/010/017/019. Fine.
- `test_ui_smoke.py`: AC 007,016,018,022 — but also AC-019 regression. Fine.
The matrix does not include a "Dependencies" column distinct from "Interfaces/dependencies"; it combines. The user asked "Include AC, tests, interfaces, dependencies and invariants." The matrix has AC, Tests, Interfaces/dependencies, Invariants. It lacks a separate dependency column, but "Interfaces/dependencies" covers. It also lacks explicit "no new dependency" per path. Minor. More importantly, the "Tests" column uses generic names, not R8-T IDs. I'll cite.

Also, the plan's §17 says "No other file may change." It doesn't mention `tests/workbench/test_job_center_page.py` conflict. B-01.

Now, the plan's B2 alternative `_DiagnosticsThread.run()` with `try/finally: return` — let me articulate exactly why it suppresses exceptions:
In Python, a `return` in a `finally` block discards the exception currently being handled and returns normally. Example:
```
def f():
    try:
        raise RuntimeError("x")
    finally:
        return
```
`f()` returns None; exception suppressed. Also if `try` has a `return value`, `finally: return` overrides it. So yes. It also suppresses `KeyboardInterrupt`, `SystemExit`, `GeneratorExit`. This is a well-defined finding. A safer explicit contract:
```
def run(self):
    try:
        self._worker.run()
    except BaseException as exc:
        self._worker.publish_failure(type(exc).__name__)  # explicit, safe
        # do not re-raise; thread must return, but outcome is explicit
```
But note: `worker.run()` already catches BaseException, so the thread-level except is only for signal emission failures. Better:
- Keep `worker.run()` total: catch BaseException around callable AND around each signal emission; always publish exactly one mailbox outcome first, then emit a wakeup; never let an exception escape.
- `_DiagnosticsThread.run()` simply calls `self._worker.run()` and returns; no try/finally; if an exception escapes, let it propagate so it is visible (PySide6 will print it) and `_on_thread_finished` will see an empty mailbox and produce INDETERMINATE; but "visible" not guaranteed. Alternatively, catch and record a safe `thread_error_class` for the finished handler, not swallow silently.
- Define an explicit `Outcome` enum: `SUCCEEDED`, `FAILED`, `ENTRY_FAILED`, `OUTCOME_MISSING`. The thread run should not convert exceptions to silence.

Also, the plan's `_WorkerOutcome` has `kind: SUCCEEDED | FAILED`, `payload`, `error_class`. It doesn't have `ENTRY_FAILED` or `OUTCOME_MISSING`. T10 and finished-empty use INDETERMINATE with explicit reason, but no mailbox kind. The plan should add explicit outcome kinds or a `reason` field. This ties to the explicit failure/outcome contract. Finding.

Now, QObject affinity specifics:
- `_DiagnosticsThread` QThread object created in GUI thread → affinity GUI; `run()` executes in new thread; standard.
- `_DiagnosticsWorker` created in GUI thread, then `worker.moveToThread(thread)` → affinity worker thread. `worker.run()` called directly from `_DiagnosticsThread.run()` in worker thread → correct thread.
- Worker's signals connected to controller (GUI) → queued; emitted from worker thread.
- `thread.finished.connect(worker.deleteLater)` → `finished` emitted in worker thread; AutoConnection to worker (affinity worker thread) → direct; `deleteLater` called in worker thread; deferred delete processed by `QThreadPrivate::finish` after `finished` emission. This is the existing pattern and test. The plan must retain `moveToThread`.
- `thread.finished.connect(self._on_thread_finished)` → controller affinity GUI → queued; runs later; must not touch worker.
- No event loop: `worker.deleteLater` is processed by finish cleanup, not event loop; any other queued events to worker won't be processed. Fine.
- `QThread.finished` ordering: emitted before `sendPostedEvents(DeferredDelete)`, so worker may be destroyed before `_on_thread_finished`; current code doesn't touch worker. Good.

Potential issue: `thread.finished.connect(worker.deleteLater)` and `thread.finished.connect(self._on_thread_finished)` — connection order: deleteLater connected first, controller second. When `finished` emitted, direct deleteLater schedules deletion; then queued controller event posted. Finish cleanup processes deferred delete; worker destroyed. Controller handler later sees `_worker` reference to a deleted C++ object; it sets `self._worker = None` without touching it. Fine. But if `worker.destroyed` signal is connected to a Python slot that touches the controller, order? Not in plan.

Another potential issue: `thread.started.connect(worker.run)` is removed. But `worker.run` is a `@Slot()`; no issue. The `_DiagnosticsThread.run()` calls `self._worker.run()` directly; if the worker has been deleted (shouldn't be), runtime error. Fine.

Another potential issue: `_DiagnosticsThread` subclass created in `job_controller.py`; its `run()` override must call `super().run()`? No, we intentionally don't. But QThread's internal `run()` normally calls `exec()`; overriding without `super()` is fine.

Another potential issue: `QThread.wait()` on a thread whose `run()` returns immediately; returns true. Good.

Now, the plan's B2 test "Do not call processEvents()" — but `QApplication` may process events internally during `thread.wait()`? `QThread.wait()` blocks the GUI thread; it doesn't process events. Good. But `entered.wait(5)` uses a Python threading Event; fine.

Now, the plan's R8-T02 step 7 `thread.isFinished()` true after `wait()`. Good. Step 8 latch true. Good. Step 9 record not terminal. Since GUI didn't process `started`/`succeeded`, record still PREPARED. Good. Step 10 process events → started then succeeded; final PASSED. Good. Step 11 exactly once. Good. Step 12 pump again; no duplicate. Good. Step 13 cleanup: `_thread is None` only after `_on_thread_finished` queued event processed; `processEvents` may process it. But `_on_thread_finished` is queued to GUI; after `thread.wait()` the `finished` signal was emitted and the queued event posted; `processEvents` should deliver it. Good. Worker destroyed may have happened before; assertion issue. `_worker is None` after handler. Good.

But note: `thread.wait()` returns after thread finished; but the `finished` signal's queued delivery to `_on_thread_finished` may not be posted yet? The signal is emitted in `QThreadPrivate::finish` before the thread exits; queued event is posted to GUI event queue. `wait()` returns after thread finishes; the event is in the queue. `processEvents` delivers. Good.

Now, the plan's R8-T02 step 5 captures `thread = controller._thread`; if `_on_thread_finished` hasn't run, `_thread` not None. Good.

Now, the plan's R8-T02 step 13 "worker `destroyed` fired once" — as discussed, connection timing. If the test connects `worker.destroyed` after `entered.wait`, the worker may already be destroyed. To be deterministic, use a gate. Finding.

Now, the plan's §14 test plan lists R8-T01..T23; all "PLANNED / NOT EXECUTED." Good.

Now, the plan's §18 CI debt says "Historical: #211/#212 (Revision 5), #213/#214 (Revision 6)." It doesn't give run IDs/SHAs. Finding low.

Now, the plan's §19 residual risks: It lists "B2 alternative changes threading internals... Alice must confirm this is acceptable within M03 lifecycle preservation." This is a deferral, not a resolution. The user asked to "resolve the QThread shutdown defect (B2)" and "prove the selected alternative with a deterministic PySide6 test design." The plan selects an alternative and test design, but defers acceptance to Alice. That's appropriate for a planner; review can assess. But the plan's claim "This preserves ... exactly-once terminal outcome" is not proven; tests are unexecuted. The plan says "PLANNED / NOT EXECUTED." Good. The review must not claim proof. The mathematical/Qt semantics argument is plausible, but the try/finally defect undermines it.

Also, the plan's §19 says "**B2 alternative changes threading internals.** ... Alice must confirm this is acceptable within M03 lifecycle preservation." Is `_DiagnosticsThread` a change to M03 lifecycle? It changes threading internals but not Job states. M03's accepted contract says "a worker QObject moved to a QThread" and "edit permission only for exact 26 paths"; `job_controller.py` is MODIFY. The Mission §2 says "M03's accepted in-memory lifecycle contract remains the behavioral baseline. M04 must not rewrite M03's terminal-state semantics, diagnostics collection or single-worker execution model." A custom QThread subclass still uses one dedicated worker thread and the same worker QObject; it doesn't change terminal-state semantics or diagnostics. So it's likely within scope. But the plan should explicitly state that `_DiagnosticsThread` is an internal implementation detail, not a new execution model, and that `job_models.py`/`diagnostics.py` are untouched. It does in §11. Fine. However, the M03 test `test_worker_executes_outside_the_gui_thread` still passes; `_DiagnosticsWorker.__init__` signature changes, test updated. Fine.

Now, the plan's §8.2 says "`thread.started` no longer connects to `worker.run`; the overridden `run()` invokes it directly." If the `_DiagnosticsThread` is constructed with the worker, the worker may be moved to the thread after construction. The `_DiagnosticsThread.run()` calls `self._worker.run()`. Fine.

Now, the plan's §8.2 says "No event loop is created; no `quit()` is needed." But the current `_quit_worker_thread()` method calls `thread.quit()`. The plan's §11 doesn't explicitly remove it. If left, `thread.quit()` on a thread without an event loop does nothing; harmless but dead code. The plan's §8.2 prose mentions "Remove or keep as no-op. Better remove." The final plan bullets don't include removal. Finding low: explicitly remove `_quit_worker_thread` and its calls, or document no-op; otherwise the "no quit" claim is contradicted by code. Also, `_quit_worker_thread` docstring says "A plain QThread runs an event loop" — with `_DiagnosticsThread`, false. Must update/remove.

Now, the plan's §8.2 says "`thread.finished → worker.deleteLater` remains; Qt's thread-finish cleanup processes the deferred delete." As noted, depends on affinity. Also, if `_DiagnosticsThread.run()` has no event loop, `QThreadPrivate::finish` still processes deferred deletes. True. But the plan should cite Qt behavior and test it.

Now, the plan's §5 launch state machine L5 "Thread `run()` returns; `finished()` emitted." Good. L6 "GUI drains mailbox; terminal applied exactly once." Good. L7 "Refs released; active identity cleared." Good. But the state machine doesn't include "DB persistence failure" states; it's a lifecycle state machine, not persistence. Fine.

Now, the plan's §15 failure matrix includes "Later persistence failure | Preserve outcome; NOT SAVED; DEGRADED | Fail closed." But no detail. Covered by B-05.

Now, let's think about the Mission's AC-019: "M01/M02/M03 behavior and the existing 205-test suite remain regression-clean." The R8 plan's changes to `JobController` (latch/mailbox/persistence) and `WorkbenchMainWindow` (menus/settings/storage status) could alter behavior. The plan says "no diagnostic semantics or capability status silently changed." But the test plan doesn't include a baseline comparison beyond R8-T21 "Full suite regression." It says "205-test baseline is historical. Current count must be re-recorded." The plan should record the exact baseline count at the pinned HEAD before implementation and after; it doesn't. This is B-07/B-06.

Now, the Mission's AC-020 requires "explicit Run diagnostics" and "normal close/restart and observed restored record." The plan's R8-T22 "Windows GUI launch/restart" is manual. Good. But the plan doesn't specify the exact evidence artifact (screenshots, log, DB path, versions). The Mission §6 manual scenario has 8 steps. The plan's §22 test plan only says "Windows GUI launch/restart." The plan's §16 AC-020 planned verification says "Windows GUI scenario." It doesn't reproduce the 8-step scenario or specify evidence. Finding: AC-020 evidence plan too thin; must enumerate the Mission §6 steps and required artifacts. Severity MEDIUM.

Similarly, AC-016 requires "genuine Windows screenshot/manual inspection"; plan says R8-T22. Fine but no specifics.

Now, AC-001: "Runtime path report and negative check proving DB/WAL/SHM not under Git worktree." The plan's R8-T23 "Dependency/secret/path scan" maybe. But no test ID for runtime path probe. Finding under B-06.

Now, AC-002: "Runtime probe, thread-identity tests and source/dependency inventory." The plan's R8-T02/T? thread identity? The current `test_worker_executes_outside_the_gui_thread` covers worker thread; but M04 AC-002 requires DB calls on GUI thread. The plan's R8-T? doesn't include a DB thread-identity test. `test_sqlite_database.py` role covers AC-002, but no R8 test ID. B-06.

Now, AC-003/004: no R8 test IDs. B-06.

Now, AC-005/006: R8-T19 settings validation; no AC-006 atomicity/restart test ID. B-06/B-10.

Now, AC-008: R8-T15 four terminal pairs; no typed serializer round-trip test ID; no RUNNING/PREPARED persistence test IDs. B-06/B-09.

Now, AC-009: no explicit matrix test ID; R8-T15 terminal pairs only. B-06.

Now, AC-010: R8-T14. Good.

Now, AC-011: R8-T15 "four terminal pairs atomic" might cover, but no injected audit-write failure test ID. B-06/B-03.

Now, AC-012: R8-T17. Good.

Now, AC-013: R8-T13. Good.

Now, AC-014: R8-T18 audit UPDATE/DELETE; no payload validation/timestamp round-trip. B-06/B-09.

Now, AC-015: R8-T18. Good.

Now, AC-016: no UI test ID for viewer; R8-T22 Windows only. B-06.

Now, AC-017: R8-T09 signature; no DB thread-identity/worker isolation test ID. B-06.

Now, AC-018: R8-T14/T15 partial; no settings-write/startup failure test IDs. B-06/B-10/B-11.

Now, AC-019: R8-T21. Good.

Now, AC-020: R8-T22. Good.

Now, AC-021: R8-T23. Good.

Now, AC-022: R8-T20. Good.

So B-06 is solid.

Now, let's think about the plan's claim "22 ACs unchanged" and "26 paths unchanged." The plan doesn't change the Mission text; it reproduces. Good. But the plan's §1 says "Exactly four `job.finished` pairs: PASSED, FAILED, BLOCKED, INDETERMINATE." This is an interpretation, not in the Mission. The Mission has `job.blocked` and `job.finished`. This interpretation is a scope/semantic change (B-08). It could be considered a "new interface contract" under the Addendum, which is forbidden without Mission revision. Finding: R8 introduces an event-mapping contract not present in the Mission; either align with Mission or request revision.

Now, the plan's §12 says "Summary NUL rejected by migration CHECK and repository validation." The Mission §3.6 says "No arbitrary free-form user text ... may be included." The summary is generated by controller constants, not user text. But `JobRun.summary` could be from repository hydration. NUL rejection is fine. Not a finding.

Now, the plan's §12 says "Settings keys unchanged: ... `ui.last_selected_nav_id` Enum from current NAV_ITEMS IDs." The Mission §3.5 table says default `dashboard`. The plan doesn't state default. But it says "keys unchanged." Fine.

Now, the plan's §12 says "Event types unchanged: ..." includes `job.blocked`, but the terminal table doesn't use it. B-08.

Now, the plan's §13 says "Startup recovery: stale PREPARED/RUNNING → INDETERMINATE, truthful finish, no duration/result, `job.recovered_indeterminate`, no auto-run." Good. But it doesn't specify whether recovery runs before or after `application.started` event, or whether recovery events are committed in the same transaction. Mission §3.4 says "In one transaction: 1. Convert... 2. Set finish... 3. Do not invent... 4. Append recovery event. 5. Never auto-run." The plan says "Startup recovery" but not "one transaction." It says "recovery → `job.recovered_indeterminate`" in §12. The plan's §12 says "Database state changes and their corresponding audit events must be committed in the same transaction" (from Mission). The plan's §12 says "same transaction" for terminal pairs; recovery not explicitly. Finding: recovery atomicity not explicitly restated. Severity MEDIUM. Also, `application.started` event + recovery in one transaction? Mission doesn't require; but startup event and recovery may be separate. The plan should specify order and atomicity.

Now, the plan's §12 says "WAL/SHM outside Git." Good. But `%LOCALAPPDATA%` path: on Windows, `os.environ["LOCALAPPDATA"]` can be missing or user-controlled? The plan doesn't specify fallback behavior. Mission §3.1 says Windows database path. If `LOCALAPPDATA` is missing, should fail closed, not create in current dir. The plan doesn't specify. AC-001 requires path report. Finding: path resolution/failure behavior not specified. Severity MEDIUM (could accidentally create DB under repo if fallback is naive). This is a security/path finding. The Mission says "must remain outside the Git working tree." The plan should require explicit path validation and fail closed if `LOCALAPPDATA` missing/unresolvable/inside worktree. The plan's §15 says "HEAD mismatch... CREATE exists... Secret..." but no "DB path invalid/inside repo" stop. Finding: add stop condition for path validation failure. Severity HIGH? It's a security/scope risk. I'd make it HIGH.

Also, the plan says "one SQLite connection on GUI thread; check_same_thread=True." If `app.py` creates the DB in `create_main_window` and `WorkbenchMainWindow` is constructed in tests, tests could create DBs. Interface gap B-05.

Now, the plan's §3.2 (Mission) says "A database whose schema version is newer than the application supports must be rejected clearly." The plan's migration code will implement. No issue.

Now, let's consider the "QObject affinity" question in more depth. The proposed `_DiagnosticsThread` is a `QThread` subclass. The worker is a `QObject` moved to the thread. If `_DiagnosticsThread.run()` calls `self._worker.run()` directly, the worker's `run` method executes in the thread's context. But `QObject` thread affinity is a property used for event delivery, not for direct method calls. The worker's signals emitted from the worker thread; queued to GUI. Good. The worker's `deleteLater` via `thread.finished` direct connection is executed in the worker thread; `deleteLater` posts a DeferredDelete event to the worker's thread (worker affinity = worker thread) — same as current. Good.

But there is a subtle issue: `QThread.finished` is emitted from `QThreadPrivate::finish`, which runs in the worker thread after `run()` returns. At that point, is the thread's event dispatcher still valid? `deleteLater` posts an event; `finish` then calls `sendPostedEvents(nullptr, DeferredDelete)`, which processes it. Good.

Another subtle issue: If `_DiagnosticsThread.run()` calls `self._worker.run()` and the worker's `run` emits `started`, the controller's `_on_worker_started` is queued. If the GUI event loop is blocked (B2 test), the queued event waits. The worker then returns; thread finishes; `finished` queued. The GUI later processes started, then succeeded, then finished. Order preserved because all queued to same receiver thread. Good. But `thread.finished` is connected to `_on_thread_finished` and `worker.deleteLater`; `worker.deleteLater` direct executes immediately at finish; `_on_thread_finished` queued. The worker is deleted before the GUI processes `_on_worker_succeeded`. Is that a problem? The `succeeded` signal was emitted before the worker returned; the queued event carries the payload (a `DiagnosticsSnapshot` object) and the run_id string. The sender object is deleted, but Qt queued signal delivery is safe: the event is posted with a copy of the arguments (for `object` it's a `QMetaCallEvent` holding a copy of the Python object reference). Deleting the sender after emission does not cancel queued events. Good. But if the signal connection uses a Python callable and the sender is deleted, PySide6 may hold a reference. Fine.

However, `thread.finished.connect(worker.deleteLater)` with `worker` affinity worker thread: `deleteLater` is a slot; direct call in finish; the worker's C++ object is deleted. The `_on_worker_succeeded` queued event's receiver is the controller (GUI), not the worker; safe. The `_on_thread_finished` queued event's receiver is controller; safe. Good.

Now, `worker.destroyed` signal: if connected to a Python callable, it may be emitted during deletion in the worker thread; PySide6 queues to GUI? The test connects `worker.destroyed` to a lambda; if the connection type is Auto and receiver is a Python callable (not QObject), PySide6 may invoke directly in the worker thread. The test appends to a list; Python GIL makes it safe-ish, but thread-safety of list append is okay. The existing test does this. Fine.

Now, the plan's R8-T02 step 13 `destroyed fired once` — if `worker.destroyed` is connected from the GUI thread after the worker is created but before start, the connection is direct? The receiver is a Python lambda, no QObject affinity; PySide6 likely invokes in the emitting thread (worker). The list append is safe. Good.

Now, the plan's §8.2 says "No `terminate()`, no forced/cross-thread deletion." Good.

Now, let's think about whether the custom `_DiagnosticsThread` changes the M03 test `test_worker_destroyed_after_thread_finished_not_during_run`. It uses `controller._worker` and `controller._thread`; `_thread` is a `_DiagnosticsThread`; `isValid(worker)` after settle. The worker should be destroyed by finish cleanup. Good. The test's `blocking` callable waits on gate; the thread's `run()` calls worker.run(); worker blocks; GUI waits; then gate set; worker returns; thread returns; finish cleanup deletes worker; settle loops processEvents; `_on_thread_finished` clears refs. Good. The test should pass. But the `settle()` helper loops while `controller.is_active()`; `_active_run_id` cleared in `_on_thread_finished`; processEvents delivers. Good.

Now, the plan's `_DiagnosticsThread.run()` with `try/finally: return` — if `worker.run()` blocks and then returns, fine. If it raises, suppressed. The M03 test `test_execution_exception_is_failed_with_class_name_only` uses a raiser; `worker.run` catches and emits failed; no exception escapes. Fine.

Now, the plan's new worker signature includes `outcome_mailbox`; the existing test `test_worker_receives_no_ui_object` signature assertion updated. Good. But `test_job_center_page.py` doesn't import `_DiagnosticsWorker`; fine.

Now, the plan's new `_DiagnosticsThread` is a private class; tests may import it? R8-T02 uses controller._thread; no import needed. Fine.

Now, the plan's §11 says "`start_uncertain` read-only property for B1 ambiguity." The page needs to display a warning. The plan's §13 says "Page owns sole start-problem label." Good. But the page currently connects only `history_changed`. The `start_uncertain` property change doesn't emit a signal unless `history_changed` is emitted. The plan says B1 emits `history_changed`. Good. The page's `_render_history` can read `controller.start_uncertain` and show the label. Fine.

Now, the plan's §11 says "`start_failed = Signal(str)` for provable launch prevention." If `start_failed` is emitted, does the page also get `history_changed`? The controller `_record_blocked` appends and emits `history_changed`; plus `start_failed` for the label. Fine. But the plan says "page is sole UI owner"; MainWindow doesn't subscribe. Good. The existing `test_job_center_page.py` doesn't know `start_failed`; no conflict.

Now, the plan's §13 says "One `QPushButton`; no `QProgressBar`/`QCheckBox`; ten-entry navigation unchanged." Good.

Now, the plan's §12 says "All rows retained; UI latest 50; audit viewer newest 200." The controller's `MAX_HISTORY_RECORDS=50`; M04 must not change it? It can keep. Good.

Now, the plan's §12 says "Storage health separate from M02 Runtime Health." The Mission §3.7 says "Expose storage status separately from M02 Runtime Health. Do not change the five M02 diagnostics checks or redefine HEALTHY/DEGRADED/NOT_READY." The plan says "Storage health ... separate." But the plan's §15 uses "DEGRADED" for storage health. If storage health uses the same `DEGRADED` term as M02 health, there is a risk of conflation. The Mission says "Expose storage status separately from M02 Runtime Health." The plan should define a distinct storage-health vocabulary (e.g., `STORAGE_OK`, `STORAGE_DEGRADED`, `STORAGE_UNAVAILABLE`) or explicitly separate UI labels. The plan's §15 says "set storage health to DEGRADED" — that's the same word as M02 HealthStatus.DEGRADED. This could violate AC-022 ("Storage status remains separate from M02 Runtime Health"). Finding: use a distinct storage-health enum/labels and test separation; do not reuse `DEGRADED` without qualification. Severity MEDIUM/HIGH (AC-022). The plan's §12 says "Storage health separate from M02 Runtime Health" but the failure matrix uses "DEGRADED" unqualified. Remediation: define `StorageHealth` enum with distinct values/labels and ensure UI does not show it as Runtime Health. This is a real finding. The Mission §3.8 itself says "set storage health to DEGRADED" — so the Mission uses "DEGRADED" for storage health too. Hmm. Mission §3.8: "set storage health to DEGRADED." So the Mission itself uses the same word. AC-022 says "Storage status remains separate from M02 Runtime Health." The separation is about UI/domain, not vocabulary. The plan should still define a separate enum. The Mission's wording is ambiguous. I'd flag as MEDIUM: the plan must explicitly define a separate `StorageHealth` type and UI label, and a test that M02 `HealthStatus` is unchanged and not conflated. The plan's R8-T20 "Storage health separate" covers; but the plan doesn't define the type. Gap.

Now, the plan's §12 says "Settings keys unchanged." The Mission's `ui.last_selected_nav_id` is "Enum from current NAV_ITEMS IDs." The plan should validate against `NAV_ITEMS` at startup; if the saved nav ID no longer exists (e.g., capability renamed), fall back to dashboard and record? The Mission says "Restore the last selected existing navigation page on startup." The plan doesn't specify invalid saved value handling. Settings validation should reject invalid enum values; on startup, if persisted value invalid (e.g., from older version), what happens? AC-005/AC-007. Gap. Severity MEDIUM.

Now, the plan's §12 says "No new runtime dependency." Good. The plan's `pyproject.toml` not modified. Good.

Now, the plan's §18 CI debt: The plan says "Repository Quality is NOT PASS." The Mission §10 requires exact-SHA repository-quality CI after integration. The plan's final disposition says "Implementation gate CLOSED." Good. But the plan's "pinned checkpoint e3db09e" is the same HEAD as failing CI #219/#220. If CI fails at the pinned HEAD due to repository-quality (9 missing Markdown targets), and the plan doesn't fix them (outside allowlist), then after M04 integration, exact-SHA CI will still fail unless the missing targets are fixed. The Mission §10 says "exact-SHA repository-quality CI passes after integration." The plan says CI debt is outside M04 scope. This is a project-level blocker for Mission closure, but not for implementation. The user asked to "Record current CI debt with exact run IDs and source SHAs. Separate repository-quality failures from M04 implementation failures." The plan does. I can note that integration/closure is blocked by repository-quality debt, independent of M04, and Alice must resolve it before claiming Mission §10. Severity MEDIUM (release gate, not implementation). Also, the plan says "No CI workflow was edited." Good.

Now, the plan's §19 says "No implementation. All source/test/migration changes are proposals only." Good.

Now, let's consider whether the R8 plan itself is "read-only" and did not modify files. The report is in the session archive (existing file). The user says "This is a new independent review session." I should not modify. I haven't. I read files. Good.

Now, I need to produce the final review. It must state:
- Technical review verdict.
- All blockers and required corrections.
- Whether Alice's independent approval is still required.
- Implementation remains NOT STARTED and NOT APPROVED.
- qf-implementer remains NOT ENABLED.

Verdict: NOT APPROVED (conditional / blocked). The plan is substantially better but has blockers.

I should structure:
1. Scope and method / evidence classification.
2. Verification results:
   - 22 ACs verbatim: PASS (with traceability gap).
   - 26-path allowlist: PASS (20 CREATE absent, 6 MODIFY present in working tree; SHA unverified).
   - B1/T10/B3 review.
   - B2 review + try/finally defect.
   - QObject affinity/event loop/finished/deleteLater.
   - Pinned SHA stale/unverified.
   - M03/Mission conflicts.
3. Findings table with severity, evidence (file:line), remediation.
4. Blockers summary.
5. Disposition.

Need exact file/line references. Let me compile line references:

- R8 plan file: `docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-11/session-5442f41c-8ce6-4510-b636-76bae7bd6c0a.md`
  - Header lines 305-316 (pinned checkpoint line 313).
  - §7 T10 lines 432-444.
  - §8.1 lines 450-458.
  - §8.2 lines 460-482; try/finally code lines 464-472.
  - §8.3 lines 484-502.
  - §9 lines 506-524.
  - §11 lines 542-552.
  - §12 lines 556-569.
  - §13 lines 573-581.
  - §14 lines 585-611.
  - §16 lines 636-661.
  - §17 lines 665-703.
  - §18 lines 707-730.
  - §19 lines 734-747.
  - §20 lines 751-774.
- Mission file: `docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md`
  - §3.3 lines 81-89; §3.4 lines 91-101; §3.5 lines 103-122; §3.6 lines 124-145; §3.7 lines 147-163; §3.8 lines 165-174.
  - §5 ACs lines 210-233.
  - §7 allowlist lines 269-305.
  - §9 stop conditions lines 324-340.
  - §10 lines 344-355.
- Owner Approval: `...OWNER_APPROVAL_FA.md` lines 96-109 (status), line 26 blob SHA, lines 73-82 baseline.
- Addendum: `...EXECUTION_ADDENDUM-001.md` lines 61-86 (gates), line 84 partial policy, lines 113-117.
- `job_controller.py`:
  - Worker lines 130-163.
  - Launch lines 345-367.
  - `_quit_worker_thread` lines 369-381.
  - `_on_worker_succeeded` lines 398-432.
  - `_on_worker_failed` lines 434-465.
  - `_on_thread_finished` lines 467-508.
- `job_models.py`: ALLOWED_TRANSITIONS lines 82-93; JobRun fields lines 161-171; INDETERMINATE validation lines 241-245.
- `job_center_page.py`: SESSION_NOTICE_TEXT lines 88-91; tooltip lines 242-246; docstring lines 18-19.
- `test_job_center_page.py`: lines 186-196 (exact notice), 135-146 (JobController construction), 408-410 (WorkbenchMainWindow), 471-483 (notice readability).
- `test_ui_smoke.py`: import guard lines 91-96; startup Dashboard lines 271-275; initial size lines 195-197; ten nav lines 230-238; page controls lines 226-233.
- `main_window.py`: close guard lines 440-455; `WorkbenchMainWindow.__init__` lines 315-332; `JobController` default line 330-332; `setCurrentRow(0)` line 349.
- `pyproject.toml` line 10.
- `app.py` lines 32-54.
- `navigation.py` lines 51-75.

Need to be precise and not overclaim. I cannot verify the actual live HEAD SHA; I can verify the working tree paths. I should say:
- CREATE paths: 20/20 absent in the inspected working tree (glob results).
- MODIFY paths: 6/6 present.
- But the working tree's Git HEAD SHA is not independently verified (no Git access); the R8 pin `e3db09e...` is USER-REPORTED and unverified; the Owner Approval Record's last verified HEAD is `751da212...` (lines 101-105) and Addendum §5.1 says fast-forward/re-baseline required. Therefore the pin is both unverified and potentially stale. I should not say "stale" definitively; say "UNVERIFIED and not proven current; must be treated as stale until re-pinned."

Also, CI #219/#220 at e3db09e are CI-REPORTED; not M04 evidence. The plan says.

Now, the AC verbatim verification: I should state all 22 ACs and Required Evidence match the Mission word-for-word. I can say I compared §16 lines 640-661 against Mission lines 212-233; all 22 rows match. There is one nuance: The R8 table's column header "Acceptance criterion" and "Required evidence" are verbatim; yes. Good.

Path verification: The R8 §17 lists 20 CREATE + 6 MODIFY; all exact paths match Mission §7 lines 273-303. I verified. The live tree: 20/20 CREATE absent, 6/6 MODIFY present. Good. But the "AC/tests/interfaces/dependencies/invariants" annotations are incomplete/generic (finding).

Now, B1/T10/B3 assessment:
- B1: fail-closed; no T10; retains refs; no second run. Consistent with fail-closed. But incomplete failure matrix for constructor/moveToThread/connect and return contract; close guard trap. Findings.
- T10: conditions are correct in principle; `PREPARED → INDETERMINATE` is allowed by `ALLOWED_TRANSITIONS` line 83. Good. But `isFinished()` alone can't distinguish never-started; plan acknowledges. `wait()` alone not used. Good. Need test for never-started and start-raised cases; R8-T06 only "T10 only with latch unset + isFinished()"; should add never-started negative. Finding.
- B3: mailbox authoritative; first-wins; take-once; finished drain. Good in principle. But publish-before-emit ordering, take-before-apply, crossed-signal handling, finished ordering, explicit outcome kinds missing. Findings.

Now, B2:
- The defect analysis of queued `invokeMethod(QThread.currentThread(), "quit")` is correct: QThread object affinity is creating thread (GUI); queued invocation delivered to GUI event loop; blocked GUI → never processed; wait times out. Good.
- The selected alternative (custom `_DiagnosticsThread.run()` calling worker synchronously, no event loop) is sound in principle and preserves mailbox-before-return, bounded wait, actual isFinished, final GUI drain, exactly-once, safe cleanup — provided:
  - `worker.moveToThread(thread)` retained.
  - worker.run() total/explicit outcome.
  - no `finally: return`.
  - publish-before-emit.
  - test gated for destroyed.
- The `try/finally/return` pattern is defective: suppresses exceptions. This is the user's specific item 5. I should quote and explain. Also note `finally: return` can suppress `SystemExit`/`KeyboardInterrupt`; and it can hide a programming error, producing an unexplained INDETERMINATE with no audit error class. Define explicit contract:
  - `worker.run()` must guarantee exactly one mailbox publication and at most one wakeup signal; catch BaseException around callable, publish `FAILED` with `type(exc).__name__`, then emit `failed`.
  - `_DiagnosticsThread.run()` must not swallow; either call `self._worker.run()` directly and return (worker total), or `except BaseException as exc: self._worker.publish_unexpected(type(exc).__name__)`; no bare `return` in `finally`.
  - Add `_WorkerOutcome.kind` values `SUCCEEDED|FAILED|ENTRY_FAILED|OUTCOME_MISSING` or a `reason`.
  - Test: callable raises; assert mailbox FAILED, state FAILED, error class safe; thread-level injected failure (e.g., monkeypatch worker.run to raise) asserts explicit outcome/known INDETERMINATE, not silent.

Now, QObject affinity:
- `_DiagnosticsThread` QThread object affinity GUI; its `run()` in worker thread. Fine.
- Worker must be moved to thread; plan omits. Cite current lines 348-350 and plan §8.2 lines 474-480. Remediation.
- Absence of event loop: intentional; ensure no queued worker-thread slots; `finished` still emitted; deferred delete processed by finish cleanup. Test.
- `QThread.finished` ordering: emitted in worker thread; worker deleteLater direct; controller handler queued; must not touch worker. Current code complies (lines 477-485). Plan should state.
- worker deleteLater: relies on affinity; test `worker.thread() is thread` before start; `isValid` after; `destroyed` once; no cross-thread deletion.

Now, R8 pinned SHA:
- Unverified. The plan itself says "USER-REPORTED" (line 313) and "If live HEAD differs ... STOP" (line 316). Good. But the plan's §20 final disposition says "Implementation gate CLOSED" and "NOT APPROVED"; it does not claim the pin is current. Good. The finding is that the plan cannot be used as a dispatch baseline until Alice re-pins; also the 20/20/6/6 verification at the pin is absent. My working-tree check confirms 20/20 absent and 6/6 present, but not at the SHA. I should phrase: "R8's pin is UNVERIFIED; it is not proven stale, but it is not a valid dispatch pin. The Owner Approval Record's last verified HEAD is 751da212; the Addendum requires re-pinning after the documentation commit. Treat e3db09e as a candidate, not a pin."

Also, note: The plan's §2 says "HEAD = e3db09e... | USER-REPORTED | Supplied checkpoint; not independently verifiable without Git access." Good self-classification. The review should credit that.

Now, M03/Mission conflicts:
- `PREPARED → INDETERMINATE` allowed by `ALLOWED_TRANSITIONS` line 83. T10 consistent.
- `RUNNING → PASSED/FAILED/INDETERMINATE` allowed. Good.
- `PREPARED → PASSED/FAILED` not allowed; plan says outcome from PREPARED → INDETERMINATE. Good.
- `BLOCKED` terminal; plan's four pairs include BLOCKED. Good.
- `_on_worker_succeeded` current code, when PREPARED, sets `started_at=run.started_at or now` (line 425) — invents a start timestamp. R8's §9 says "Empty mailbox after proven completion → INDETERMINATE"; it doesn't address the current PREPARED→INDETERMINATE started_at. The Mission §3.4 "Do not invent a duration or a result" (not start). AC-008 says "aware timestamps." Is a start timestamp for a never-started run a fabrication? It is. The plan's T10 explicitly sets `started_at=None` (line 442), but the outcome-without-start path doesn't. This is an inconsistency: T10 says started_at=None; the `_on_worker_succeeded` PREPARED path sets `started_at=now`. The plan should specify `started_at=None` for any INDETERMINATE without a confirmed start. Finding HIGH (truthfulness/AC-008/AC-013). Cite current job_controller.py lines 422-429. Also `_on_worker_failed` PREPARED path does not set started_at (line 453-459), so it's None. Inconsistent. This is a real M03/M04 behavior issue. The plan's §9/§15 doesn't resolve. Remediation: unify INDETERMINATE construction: `started_at=run.started_at` (None if never started), `duration_seconds=None`, `result=None`; never `or now`. Add test for outcome-without-start and assert started_at is None.

This is a good finding.

- `_on_thread_finished` current code sets `started_at=run.started_at`, `duration_seconds=elapsed if run.started_at is not None else None` (lines 498-505). Good: no fabricated started_at. But `_on_worker_succeeded` PREPARED path is inconsistent. Finding.

- `_on_worker_started` current code only transitions if PREPARED. If the worker emits started after a terminal outcome (out of order), ignored. Good.

- `_on_worker_failed` current code ignores if terminal. Good.

- `_evict_if_over_cap` current code evicts oldest terminal not active. Good. M04 hydration must preserve. Fine.

- `_on_thread_finished` current code clears refs before terminalization; plan's §9 says drain/apply first. Finding H-03.

- `_quit_worker_thread` current code calls `thread.quit()`; with no event loop, dead code. Finding.

Now, another M03 conflict: The plan's B2 custom `_DiagnosticsThread` removes the default event loop. M03's `test_worker_destroyed_after_thread_finished_not_during_run` relies on `thread.finished -> worker.deleteLater` being processed in the worker thread's lifecycle. As discussed, if `moveToThread` retained, fine. If not, test may still pass after pump but the claim is false. Finding.

Another M03 conflict: The plan says "`thread.started` no longer connects to `worker.run`." The current `_launch_worker` connects `thread.started.connect(worker.run)` (line 351). If removed, `QThread.started` is emitted but unused. Fine. But the worker's `started` signal is emitted at the top of `worker.run`. Good.

Another M03 conflict: The plan's worker constructor adds `entry_latch` and `outcome_mailbox`; the existing test `test_worker_receives_no_ui_object` pins signature. The plan updates it (R8-T09). Good. But `test_job_center_page.py` doesn't import worker. Fine.

Another M03 conflict: The plan's `start_failed` signal and `start_uncertain` property are new public API. Existing tests don't use; fine. But `JobController` is imported by `test_job_center_page.py`; adding attributes is backward compatible. Good.

Now, persistence scope conflicts:
- `JobRun` frozen; no persistence state. B-05.
- `job_models.py` not in allowlist; cannot add fields. B-05.
- `test_job_center_page.py` not in allowlist; cannot update for notice/constructor. B-01/H-07.
- `tests/workbench/test_job_models.py` not in allowlist; if M04 needs model changes, impossible. The plan says `job_models.py` unchanged. Good.
- `tests/workbench/test_job_center_page.py` not in allowlist; if `JobController` semantics change (e.g., `start_run` now persists and may fail), tests may fail. H-07.
- `src/quantforge_workbench/domain/capability_registry.py` not in allowlist; must remain. Good.
- `src/quantforge_workbench/ui/navigation.py` not in allowlist; ten entries unchanged. Good.

Now, the plan's §17 says "No `pyproject.toml`, `diagnostics.py`, `job_models.py`, capability registry, navigation model, CI workflow, `main` or unrelated documentation." Good.

Now, the plan's §18 CI debt: Missing Markdown targets are in docs, outside allowlist. The plan says no doc changes. If Alice requires exact-SHA CI pass for Mission §10, the nine missing targets must be fixed in a separate approved change, or the CI check must be scoped. This is a project blocker for integration/closure, not implementation. I should note.

Now, the plan's §20 final disposition: It says "Mission Owner acceptance VERIFIED / UNCHANGED"; "Mission technical scope APPROVED / UNCHANGED"; "Implementation NOT STARTED"; "Tests NOT EXECUTED"; "Acceptance NOT APPROVED"; "Implementation authorization NOT APPROVED"; "qf-implementer NOT ENABLED"; "Source files modified NONE"; "Revision 7 archive overwritten NO"; "Git commit/push NO"; "main changed NO"; "Owner approval newly implied NO." This matches the user's required final state. Good. I should affirm.

Now, the review verdict: NOT APPROVED. The plan is not ready for implementation authorization. It is a good planning artifact but has blockers.

Let me prioritize findings and assign severity. I'll use BLOCKER / HIGH / MEDIUM / LOW. The user asked "finding list with severity, evidence, and exact remediation." I'll provide a table with maybe 15 findings. Keep it manageable but thorough.

Let me define the blockers:
1. **BLOCKER-01 — Allowlist/Mission conflict: stale "not persisted" operator text and pinned test.**
   - Evidence: `job_center_page.py:88-91`, `:242-246`; `test_job_center_page.py:186-196`; R8:575, 743; allowlist Mission:294-305 (no test_job_center_page); R8:699 says "notice unchanged."
   - Why blocker: M04 persistence makes the notice/tooltip false (AC-018/AC-012/AC-008 truthfulness). Correcting them breaks a test outside the 26-path allowlist. This is a STOP condition under Mission §9 / Addendum §3.
   - Remediation: Mission v0.2.0 add `tests/workbench/test_job_center_page.py` to MODIFY (27 paths) and require updating notice/tooltip/docstring + exact test; or Owner-approved explicit exception. Do not implement until resolved.
2. **BLOCKER-02 — `try/finally: return` suppresses exceptions; no explicit failure/outcome contract.**
   - Evidence: R8:464-472.
   - Remediation: remove `return` from finally; make `worker.run()` total and publish exactly one mailbox outcome before signal; thread-level unexpected exception must publish `ENTRY_FAILED`/`THREAD_FAILED` with safe class or be visible; add tests.
3. **BLOCKER-03 — Mailbox publication vs signal emission ordering unspecified; lost outcome race.**
   - Evidence: R8:474-480, 506-524; current worker emits signals at job_controller.py:153-163.
   - Remediation: publish mailbox first, then emit wakeup; handlers apply mailbox outcome regardless of signal kind; test with concurrently pumping GUI.
4. **BLOCKER-04 — `worker.moveToThread(thread)`/QObject affinity not pinned; deleteLater cleanup claim unproven.**
   - Evidence: current job_controller.py:348-361; R8:474-480, 546; no moveToThread in R8.
   - Remediation: explicitly retain `moveToThread`; state affinity; test `worker.thread() is thread`; verify `finished -> deleteLater` direct and `isValid` false; or change cleanup contract.
5. **BLOCKER-05 — Persistence injection/NOT SAVED contract undefined; `JobRun` frozen and non-allowlisted tests constrain API.**
   - Evidence: R8:11 (persistence hooks), 542-552, 558-569; job_models.py:151-171; Mission §3.8; test_job_center_page.py:135-146; allowlist.
   - Remediation: define optional `persistence` port injection + test seam; controller-side `persistence_state` map; `StorageHealth` enum; `start_run` return contract on PREPARED write failure; ensure existing non-allowlisted tests keep working; or Mission revision.
6. **BLOCKER-06 — AC→test traceability incomplete; many ACs lack named tests.**
   - Evidence: R8:585-611 vs 640-661; AC-001/002/003/004/006/009/011/014/016/017/018.
   - Remediation: 22-row matrix with exact test IDs, negative/fault-injection cases, Windows evidence artifacts; every AC covered or explicitly manual with artifact.
7. **BLOCKER-07 — Pinned SHA unverified and baseline not fresh at pin.**
   - Evidence: R8:313-316, 337-350, 707-730; Owner Approval:101-105; Addendum:61-86. Working tree path check: 20/20 CREATE absent, 6/6 MODIFY present (my inspection), but SHA unverified.
   - Remediation: re-pin live HEAD, verify 20/20/6/6 at that SHA, run fresh baseline at exact SHA, record count/exit codes; mark gate BLOCKED until then.
8. **BLOCKER-08 — BLOCKED event mapping conflicts with Mission's fixed event set.**
   - Evidence: Mission §3.6:130-137 lists `job.blocked` and `job.finished`; R8:325, 560-565 maps BLOCKED→`job.finished`, leaving `job.blocked` unused.
   - Remediation: define exact per-state event mapping using `job.blocked` for BLOCKED and `job.finished` for PASSED/FAILED/INDETERMINATE (or justify alternative); update tests/AC-014.
9. **BLOCKER-09 — Exact schema/DDL/trigger/serializer/payload contracts missing.**
   - Evidence: R8:558-569; Mission §3.2, §3.3, §3.6; AC-004/008/014/015.
   - Remediation: include exact schema v1 DDL (tables/columns/types/NOT NULL/CHECK/FK/index/trigger), typed JSON serializer version/fields/validation/failure, audit payload schema per event; map to AC-004/008/014/015.
10. **BLOCKER-10 — Settings persistence/atomicity/failure UI and last-page/window-size wiring undefined.**
    - Evidence: R8:569, 575-581; Mission §3.5; R8-T19 only validation.
    - Remediation: define settings service/repository transaction, rollback, error display, save timing, restore validation, tests; AC-006/007/018.

Maybe 10 blockers is a lot. But the plan has serious gaps. I can group some as "BLOCKER (scope/design)" and "HIGH (completeness)." The user wants all blockers and required corrections. I can list 8 blockers and then high/medium findings.

Let me refine:
- BLOCKER-01 (allowlist/test conflict)
- BLOCKER-02 (try/finally suppression)
- BLOCKER-03 (mailbox ordering)
- BLOCKER-04 (affinity/deleteLater)
- BLOCKER-05 (persistence/NOT SAVED contract)
- BLOCKER-06 (AC traceability)
- BLOCKER-07 (pin/baseline)
- BLOCKER-08 (event mapping)
- BLOCKER-09 (schema/serializer/payload)
- BLOCKER-10 (settings/startup failure)
Maybe combine BLOCKER-09 and 10 as "design contracts missing" but keep separate for clarity.

High findings:
- HIGH-01: R8-T02 cleanup assertion racy.
- HIGH-02: Launch failure matrix incomplete (constructor/moveToThread/connect; `start_run` return; close guard trap).
- HIGH-03: `_on_thread_finished` ordering; current code clears refs before applying outcome (job_controller.py:487-508; R8:522).
- HIGH-04: PREPARED→INDETERMINATE fabricates `started_at` in current `_on_worker_succeeded` (job_controller.py:425); inconsistent with T10 (R8:442) and Mission §3.4.
- HIGH-05: `take()` before successful apply can lose outcome; no rollback/requeue (R8:519-524).
- HIGH-06: `_quit_worker_thread` dead code not explicitly removed (R8:460-482 vs job_controller.py:369-381, 431, 464).
- HIGH-07: Storage health vocabulary conflation (`DEGRADED`) vs M02; AC-022 (R8:623, Mission §3.7/3.8).
- HIGH-08: DB path resolution/failure behavior not specified; risk of DB under repo (Mission §3.1; R8:558).
- HIGH-09: Existing non-allowlisted tests/constructors regression; `test_job_center_page.py`/`test_ui_smoke.py` assumptions.
- HIGH-10: R8's "no event loop" queued-slot constraint undocumented/uncovered.
- MEDIUM: historical CI run IDs/SHAs missing; AC-020 evidence thin; T10 never-started negative test missing; mailbox crossed-signal test missing; latch placement/pre-callable exception; settings nav ID invalid handling; recovery atomicity.
- LOW: 26-path matrix "AC" ranges too broad; generic tests; `finally` return style; doc wording.

I need to be careful not to overstate. The plan is "PLANNED / NOT EXECUTED"; some gaps are expected in a plan. But a "complete final plan" should define interfaces. The review can say "The plan is not implementation-ready."

Let me verify the exact line numbers for `test_job_center_page.py` construction:
- `build_controller` lines 143-146: `controller = JobController(jobs=(make_job(...),))`.
- `test_production_task_card_shows_the_registered_job` line 213: `controller = JobController()`.
- `WindowIntegrationTests.test_close_is_rejected...` line 408: `controller = JobController(jobs=(make_job(blocking),))`.
- `WorkbenchMainWindow()` lines 387, 437, 459.
- `test_session_only_notice_is_visible_and_exact` lines 186-196.
- `test_page_is_readable_at_minimum_size` lines 471-483 expects notice.

`test_ui_smoke.py`:
- import guard lines 91-96.
- `test_initial_size_is_1280x800` lines 195-197.
- `test_first_entry_is_dashboard_on_startup` lines 271-275.
- `test_exactly_ten_navigation_entries` lines 230-238.
- `test_each_entry_opens_its_intended_page` lines 250-269.
- `WorkbenchMainWindow()` many lines.

`main_window.py`:
- `__init__` lines 315-332; `JobController(self)` lines 330-332; `setCurrentRow(0)` line 349; close guard 440-455.

`job_controller.py`:
- worker 130-163; `start_run` 222-243; `_launch_worker` 345-367; `_quit_worker_thread` 369-381; `_on_worker_succeeded` 398-432; `_on_worker_failed` 434-465; `_on_thread_finished` 467-508.

`job_models.py`:
- ALLOWED_TRANSITIONS 82-93 (PREPARED→RUNNING, INDETERMINATE line 83).
- JobRun 151-171; INDETERMINATE 241-245.

`job_center_page.py`:
- docstring 18-19; notice 88-91; tooltip 242-246.

`app.py`:
- `create_main_window` 40-42; `run` 45-54; `main` 57-59.

`pyproject.toml` line 10.

`navigation.py` 51-75.

`Mission`:
- §3.1 lines 49-55; §3.2 57-79; §3.3 81-89; §3.4 91-101; §3.5 103-122; §3.6 124-145; §3.7 147-163; §3.8 165-174; §4.1 180-189; §4.2 191-202; §5 210-233; §6 241-261; §7 269-305; §9 324-340; §10 344-355.

`Owner Approval`:
- lines 96-109 status; line 26 blob SHA; lines 73-82 pre-auth; lines 101-105 baseline.

`Addendum`:
- lines 61-86 gates; line 84 policy; lines 113-117.

Now, the final answer should be in a professional review format. I should not use tools further. I can write the review now.

But before finalizing, let me double-check a few subtle points:

**Does `try/finally: return` actually suppress exceptions if the exception is a `BaseException`?** Yes. A `return` in `finally` executes and returns normally, discarding the exception. If the `try` block's exception is a `SystemExit`, it's suppressed. If the `finally` block itself raises, that exception replaces. So definite.

**Is `finally: return` even legal with a `try` that has no `except`?** Yes: `try: ... finally: ...` is legal. The `finally` runs on both normal and exceptional exit. `return` in finally suppresses.

**Does `_DiagnosticsThread.run()` with `try/finally: return` suppress the exception but still finish the thread?** Yes; `run()` returns normally; `finished` emitted. The GUI sees empty mailbox (if no outcome) → INDETERMINATE. So the failure is not silently ignored in terms of state (it becomes INDETERMINATE), but the exception is not recorded; no safe error class; no audit of the programming error. The plan's §9 says empty mailbox → INDETERMINATE with "outcome missing" reason. So the state is fail-closed, but the exception is swallowed. Is that a blocker? The user specifically asks: "Specifically inspect the proposed try/finally/return pattern. Determine whether it can suppress exceptions and define a safer explicit failure/outcome contract." So yes, this is the key finding. It can suppress exceptions. The safer contract: explicit `try/except BaseException` with outcome publication, no `return` in `finally`.

**Does `worker.run()` catch `BaseException` around the callable?** Yes, current lines 156-161. So most exceptions are already converted to `failed.emit`. The thread-level `try/finally` is redundant for callable exceptions; it only catches exceptions from `started.emit`/`failed.emit`/`succeeded.emit` or from the latch/mailbox code. Still, suppressing those is bad. The plan's worker will add latch/mailbox code; exceptions there are possible. The explicit contract should make `worker.run()` total.

**Mailbox publication ordering:** The plan says "The worker publishes the mailbox outcome before `run()` returns" and "The worker emits its typed completion signal before returning." It does not say publish before emit. If the worker publishes after emit, a GUI handler could wake and find empty mailbox. The plan says "Signals are wakeups; mailbox is authoritative" and "Empty mailbox after proven completion → INDETERMINATE." If the handler wakes on a signal and finds empty, it might wait? The plan says handlers "drain mailbox; apply once." If empty, what do they do? It doesn't say they wait; it says `_on_thread_finished` drains first. If `_on_worker_succeeded` fires before publish, it may apply INDETERMINATE (fail-closed) or do nothing. The plan doesn't specify. This is a race. BLOCKER-03.

**QObject affinity / `moveToThread`:** The plan's `_DiagnosticsThread.__init__(worker)` could call `worker.moveToThread(self)` inside `__init__` or in `_launch_worker`. The plan doesn't state. If it calls `worker.moveToThread(self)` before `thread.start()`, fine. If it omits, worker affinity remains GUI. The plan's §8.2 says "the worker emits its typed completion signal before returning; delivery to the GUI remains queued." Signal delivery to GUI is queued regardless of worker affinity, as long as emitted from worker thread. So the plan's claim doesn't require moveToThread. But the deleteLater claim does. BLOCKER-04.

**QThread.finished ordering:** The plan says "`thread.finished → worker.deleteLater` remains; Qt’s thread-finish cleanup processes the deferred delete." This is true only if worker affinity is the worker thread. If the worker is moved, `finished` emitted in worker thread; `worker.deleteLater` direct; deferred delete processed. If not moved, `worker.deleteLater` queued to GUI; finish cleanup doesn't process it; it's processed when GUI pumps. The existing test `test_worker_destroyed_after_thread_finished_not_during_run` calls `pump(3)` after settle; it might pass even if not moved. But the claimed "processed by QThread's finish cleanup" is false. BLOCKER-04.

**Is there an event loop in `_DiagnosticsThread`?** No, because `run()` doesn't call `exec()`. But `QThread` may still create an event dispatcher? Qt creates an event dispatcher per thread lazily; without `exec()`, no event loop. `QThreadPrivate::finish` still processes deferred deletes. Fine. The plan's claim "no event loop" is correct.

**QThread.finished ordering and `isFinished()`:** `isFinished()` returns true after `run()` returns and `finished` emitted. `thread.wait()` returns after thread finished. Good.

**Worker execution context:** `worker.run()` called directly in `_DiagnosticsThread.run()` executes in the new thread. `threading.current_thread()` inside callable will differ from main. The existing test `test_worker_executes_outside_the_gui_thread` passes. Good.

**T10 and `isFinished()`:** `QThread.isFinished()` returns true if the thread has finished; for a never-started thread, false. `wait()` returns true immediately for a never-started thread. The plan's T10 uses `isFinished()`, not `wait()`, so good. It says "after the real `finished` signal." Good.

**B1 ambiguous start:** If `start()` raises and the thread was never started, `isFinished()` false; T10 not allowed. The run stays PREPARED; close guard active. Restart recovery later. Good. But in-memory `JobRun` PREPARED is not persisted (if initial PREPARED persistence succeeded before launch, it is persisted). On restart, recovery converts to INDETERMINATE. Good. If initial persistence failed, no launch; BLOCKED in-memory. Fine.

**Mission §3.3 PREPARED commit before worker:** The plan needs to persist PREPARED before `_launch_worker`. The current `start_run` creates in-memory record then launches. M04 must insert a persistence call between `_active_run_id` set and `_launch_worker`. The plan's §11/§12 doesn't show this sequence. BLOCKER-05/10. The plan's R8-T14 tests collector count zero on insert failure, but the design sequence isn't specified. The implementer would need to invent. Finding.

**AC-010 required evidence:** "Fault-injection test proving the collector call count remains zero when the insert fails." R8-T14 covers. Good.

**AC-011 required evidence:** "Injected audit-write failure proves the transaction rolls back and no false persisted terminal state is reported." R8-T15 "four terminal pairs atomic" doesn't explicitly say injected audit-write failure. Gap. BLOCKER-06.

**AC-012:** "More-than-50-run test; verify older DB rows remain present and no automatic deletion occurs." R8-T17 covers. Good.

**AC-013:** "Simulated interrupted-process fixture and restart recovery tests." R8-T13 covers. Good.

**AC-014:** "Positive/negative payload validation and timestamp round-trip tests." R8-T18 only trigger tests. Gap. BLOCKER-06/09.

**AC-015:** "Trigger tests; documentation explicitly avoids claiming protection from a local administrator." R8-T18 trigger tests; documentation? The plan's §12 doesn't mention documentation. The Mission says documentation must explicitly avoid claiming protection. The plan's `audit_log_dialog.py` or docs? No doc path in allowlist. The plan should include a code comment/docstring in `sqlite_audit_repository.py` or `audit_events.py` stating the limitation. R8 doesn't. Finding MEDIUM. The plan's §12 says "append-only" but not the limitation. AC-015 requires documentation. The allowlist has no docs, but code docstrings are allowed. Remediation: add explicit docstring/comment in `sqlite_audit_repository.py`/`audit_events.py` and a test/doc assertion. Good finding.

**AC-016:** "UI test and genuine Windows screenshot/manual inspection." R8-T22 Windows, but no UI test ID for viewer. Gap.

**AC-017:** "Thread-identity and worker-isolation tests; source review." R8-T09 signature; no DB thread-identity test. Gap.

**AC-018:** "Fault-injection tests and manual failure-state observation." R8-T14/T15 partial; no startup/settings failure. Gap.

**AC-019:** "Full unittest report with exact count/exit code, baseline comparison and capability/navigation assertions." R8-T21 full suite; baseline comparison? Plan says "205-test baseline is historical. Current count must be re-recorded." The plan doesn't include a baseline comparison artifact. Gap.

**AC-020:** "Genuine Windows 10 x64 report, Python/PySide6/Qt versions, pip check, test output, GUI launch, explicit Run diagnostics, normal close/restart and observed restored record." R8-T22 "Windows GUI launch/restart" too generic. Gap.

**AC-021:** "Dependency diff, secret scan, negative source scan and complete changed-path inventory." R8-T23 covers. Good.

**AC-022:** "UI assertions and capability-registry diff review." R8-T20 covers. Good.

Now, the plan's §16 "Planned verification" is prose, not exact test IDs. The traceability gap is real. I'll present a table of ACs with gaps:
- AC-001: no named R8 test; only R8-T23.
- AC-002: no named DB thread-identity/pragma test.
- AC-003: no named four migration tests.
- AC-004: no named schema introspection/constraint test.
- AC-006: no named atomic settings rollback/restart test.
- AC-009: no named transition matrix/trigger negative test.
- AC-011: no named audit-write failure test.
- AC-014: no named payload/timestamp test.
- AC-016: no named read-only viewer UI test.
- AC-017: no named DB thread-identity/worker isolation test.
- AC-018: no named startup/settings failure test.
- AC-020: generic manual only.

This is a strong, specific finding.

Now, the "22 ACs verbatim" verification: I should state "PASS — no textual deviation detected." I compared. I can mention the exact rows. Good.

Now, the "26-path allowlist" verification: I should state:
- R8 §17 lists 20 CREATE + 6 MODIFY, exactly matching Mission §7. PASS on list identity.
- Working tree: 20/20 CREATE absent (glob confirms no `application/`, `infrastructure/`, `ui/dialogs/`; `domain/audit_events.py` and `domain/settings.py` absent; five new test files absent). 6/6 MODIFY present. PASS on structural precondition at the inspected working tree.
- Caveat: Git HEAD SHA not independently verified; the path check is at the working tree, not at the R8 pinned SHA. The R8 pin remains unverified. Also, the allowlist is technically insufficient for the truthful UI fix (BLOCKER-01) and for any `JobController` constructor change that would break non-allowlisted tests (BLOCKER-05/H-09).

Now, the "B2 custom `_DiagnosticsThread.run()` design" review: I should give a detailed technical assessment:
- Defect analysis correct.
- Alternative sound in principle.
- But `try/finally: return` suppresses exceptions — must fix.
- Need explicit outcome contract.
- Need `moveToThread` pinned.
- Need publish-before-emit.
- Test design: gated callable for destroyed; never-started case; exception case; concurrent GUI pump case.
- No event loop: fine for this worker, but document; no queued worker-thread slots.
- `QThread.finished` ordering: worker deleteLater direct; controller handler queued; don't touch worker.
- `deleteLater` cleanup: verify `destroyed` once and `isValid` false; ensure affinity.

Now, the "QObject affinity, worker execution context, absence of event loop, QThread.finished ordering, worker deleteLater cleanup" verification:
- Affinity: QThread object GUI; run in worker; worker moved to thread; plan doesn't state moveToThread. Finding.
- Execution context: direct call in new thread; correct.
- Absence of event loop: intentional; `finished` still emitted; deferred delete processed by finish cleanup if affinity; no queued slots.
- `QThread.finished` ordering: emitted before deferred deletes; controller handler queued; worker may be destroyed; current handler doesn't touch worker; plan should state.
- `deleteLater`: current pattern lines 361; plan retains; test must be deterministic.

Now, "Identify whether the R8 pinned source SHA is stale or unverified":
- Unverified. It is labeled USER-REPORTED. The Owner Approval Record last verified HEAD 751da212; the Addendum requires re-pin. The R8 pinned e3db09e is later than 751da212 and is the HEAD of failing CI #219/#220. It is not proven stale, but it is not a valid dispatch pin. Mark UNVERIFIED / NOT A DISPATCH PIN. The Mission draft baseline 5f89e83 is older and irrelevant. The R8 plan's own gate says STOP if live HEAD differs. Good self-protection.

Now, "Separate verified facts, historical evidence, user-reported claims, assumptions and unexecuted tests":
- VERIFIED (my inspection): Mission 22 ACs/26 paths; AC text match; path absence/presence; M03 transition matrix; current controller/UI code; test assumptions; pyproject; app composition; notice/test conflict.
- CI-REPORTED: #219/#220, nine missing targets.
- USER-REPORTED: R8 pinned SHA e3db09e; main HEAD 2cfe5ce; Windows/Python/PySide6 baseline; 205/205 historical; OpenCode policy probes; UI evidence.
- HISTORICAL EVIDENCE: Owner Approval Record baseline at 751da212; Addendum 224/224; Mission draft baseline 5f89e83.
- ASSUMPTIONS: Qt 6.12 `_DiagnosticsThread` deferred-delete behavior; `finished` ordering; `QThread.wait()` semantics; `QThread.currentThread()` affinity; no event loop needed; `moveToThread` retained; `QThreadPrivate::finish` sends DeferredDelete. These are external/Qt-doc-based, not executed.
- NOT EXECUTED: all R8 tests, migrations, GUI, builds, CI re-run.

I should be explicit that I did not run tests/builds/GUI/Git; my verification is source inspection and file-presence glob only. Good.

Now, the "conflict with M03 lifecycle behavior or Mission scope":
- T10 PREPARED→INDETERMINATE is allowed (job_models.py:83). PASS.
- PREPARED→PASSED/FAILED not allowed; plan maps outcome-without-start to INDETERMINATE. PASS in principle, but current code sets started_at=now (finding).
- BLOCKED terminal; plan's four `job.finished` pairs include BLOCKED; event mapping conflict (BLOCKER-08).
- `_DiagnosticsThread` changes threading internals; does not change states; acceptable in principle, but `moveToThread`/deleteLater must be pinned.
- `SESSION_NOTICE_TEXT` conflict (BLOCKER-01).
- `JobController` constructor/persistence injection conflict with non-allowlisted tests (BLOCKER-05/H-09).
- Storage health "DEGRADED" conflation (HIGH-07).
- Mission §3.6 `job.blocked` unused (BLOCKER-08).
- Mission §3.8 "NOT SAVED" not modeled (BLOCKER-05).
- Mission §3.2 schema contract not exact (BLOCKER-09).

Now, final verdict:
- **NOT APPROVED / BLOCKED** for implementation authorization. The plan is a useful revision and resolves the original B2 affinity defect analysis, but it is not implementation-ready due to the blockers. Alice's independent approval remains required; my review is supplementary.
- Implementation remains NOT STARTED and NOT APPROVED.
- qf-implementer remains NOT ENABLED.
- No file modifications, no shell/git/tests/builds/GUI/MCP.

I should also note the plan's final line "READ-ONLY PLAN REVISION 8 COMPLETE — AWAITING ALICE REVIEW" is present. The plan claims completion; my review says it is not technically complete. I can say the line is present but the plan is incomplete in the reviewed dimensions.

Now, let me write the final answer. I'll use headings and tables. I need to be concise but thorough. The desired oververbosity is 5, but the task demands detail. I'll aim for a structured review with a findings table.

Let me draft:

```
# Independent WB1-M04 Revision 8 Review
- Reviewer: qf-reviewer (read-only)
- Review date: 2026-12-15
- Artifact: session-...md
- Verdict: NOT APPROVED — BLOCKED

## 1. Method and evidence classification
...
## 2. Canonical AC verification
...
## 3. Allowlist verification
...
## 4. B1/T10/B3
...
## 5. B2 and try/finally
...
## 6. QObject affinity/event loop/finished/deleteLater
...
## 7. Pinned SHA
...
## 8. M03/Mission conflicts
...
## 9. Findings
table
## 10. Required corrections before re-review
...
## 11. Disposition
...
```

I need exact file/line references. In the findings table, use `file:line`.

Let me make sure I quote the `try/finally` code exactly:
R8 lines 464-472:
```
class _DiagnosticsThread(QThread):
    def __init__(self, worker): ...
    def run(self):
        try:
            self._worker.run()
        finally:
            return
```
I'll quote.

Now, one more check: The R8 plan's §8.3 step 13 says "worker `destroyed` fired once, `shiboken6.isValid(worker)` false." The test design step 1 says "a callable that sets `entered` (`threading.Event`) and returns a valid fast snapshot." This is racy for `destroyed`. I'll cite R8:488-500.

Now, the R8 plan's §8.2 says "The worker publishes the mailbox outcome **before** `run()` returns." The bold is in the plan. It doesn't say before emit. I'll cite R8:474-480.

Now, the R8 plan's §9 says "`_on_thread_finished`: **drain first**, apply unconsumed outcome, then terminalize nonterminal as INDETERMINATE, then release refs." This is correct; current code releases refs first. I'll cite R8:522 vs job_controller.py:487-492.

Now, the R8 plan's §11 says "`_launch_worker` retains refs; `start()` in try/except; on exception sets uncertainty, no terminalization." It doesn't cover construction failures. Cite R8:549; job_controller.py:345-367.

Now, the R8 plan's §12 says "four `job.finished` pairs" in §1:325 and table 560-565. Cite.

Now, the R8 plan's §13 says "`SESSION_NOTICE_TEXT` unchanged" R8:575. Cite job_center_page.py:88-91, 242-246; test_job_center_page.py:186-196.

Now, the R8 plan's §17 says "No other file may change" R8:703. Cite allowlist.

Now, the R8 plan's §18 says "Historical: #211/#212..." R8:730. Cite.

Now, the R8 plan's §19 says "B2 alternative changes threading internals. Alice must confirm..." R8:742. Cite.

Now, the R8 plan's §20 says "Implementation NOT STARTED" etc. R8:751-774. Cite.

Now, the Mission's AC-019 says "existing 205-test suite." The R8 plan's §19 says "205-test baseline is historical." The fresh baseline at e3db09e not run. Cite Mission:230; R8:744.

Now, the Owner Approval Record says "fresh pre-implementation Workbench regression baseline: PASS — 205/205 ... at 751da212" lines 105. The Addendum §5.1 says "branch has subsequently advanced ... repeat exact-HEAD baseline before first source edit" lines 86. Cite.

Now, let me consider whether to call the "pinned SHA" a blocker for *plan review* or *implementation authorization*. The plan is a plan; it can be reviewed with an unverified pin, as it says STOP if different. But the user's mandatory item 7 asks to identify. I'll classify as BLOCKER for implementation authorization, not for the technical plan content. The final verdict "NOT APPROVED" covers.

Now, the "Alice's independent approval is still required" — yes. My review is supplementary; Alice must independently review and approve. The Owner approval does not waive Alice's review (Mission §11:370; Owner Approval §2.2). I'll state.

Now, the "Implementation remains NOT STARTED and NOT APPROVED" — state. "qf-implementer remains NOT ENABLED" — state.

I should not claim I ran tests. I did not. I'll state "No test, build, migration, GUI, Git, or MCP action was performed."

Let me now compose the final answer. I'll be careful with formatting and line references. I'll use "R8" for the plan file and define it once.

Potential issue: The user's prompt says "PRIMARY REPORT: docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-11/session-5442f41c-8ce6-4510-b636-76bae7bd6c0a.md". I read it. Good.

Let me ensure I don't accidentally state that the working tree is clean or HEAD SHA; I can't verify. I can say "I did not inspect `.git` internals; I cannot confirm the commit SHA or cleanliness." The instructions prohibit reading `.git` internals. I didn't. Good.

Let me also mention that I did not read secrets/env files; I read only source/docs/tests/pyproject. Good.

Now, the findings table. I'll list 14 findings. Let me formulate severity:

**BLOCKER**:
1. Allowlist/Mission conflict — stale notice/tooltip + pinned test.
2. `try/finally: return` exception suppression.
3. Mailbox publish/emit ordering.
4. Affinity/`moveToThread`/deleteLater.
5. Persistence/NOT SAVED API contract.
6. AC→test/evidence traceability.
7. Pin/baseline verification.
8. BLOCKED event mapping.
9. Schema/serializer/audit payload contracts.
10. Settings/startup failure contracts.

**HIGH**:
11. R8-T02 cleanup assertion race.
12. Launch failure matrix/return/close guard.
13. `_on_thread_finished` ordering + `started_at` fabrication.
14. `take()` before apply / crossed signals / outcome kinds.
15. Storage health conflation.
16. DB path validation/failure.
17. Non-allowlisted test/constructor regression.
18. No-event-loop queued-slot constraint.

**MEDIUM**:
19. T10 never-started/negative tests.
20. Historical CI exact IDs/SHAs.
21. AC-020 Windows evidence detail.
22. Recovery atomicity/order.
23. Settings nav ID invalid handling.
24. AC-015 limitation documentation.
25. 26-path matrix annotations generic.

That's a lot. I can combine some. The final answer should be readable. I'll use a table with columns: ID | Sev | Finding | Evidence | Required remediation. 15-18 rows. I'll group "Medium" briefly.

Let me write the final answer with:
- Executive verdict.
- Verification matrix (ACs, paths).
- Technical assessment of B1/T10/B3/B2/affinity.
- Findings table.
- Required corrections/blockers.
- Final disposition.

I need to be precise about "the plan's §16 ACs are verbatim" — I'll say "All 22 criterion and required-evidence texts match the Mission verbatim; no substitution or paraphrase detected." Good.

One more thought: The plan's §16 AC-019 says "existing 205-test suite." The current test count may be 205; the Owner Approval Record says 205/205. The Addendum says 224 aggregate including 19 repository-quality. Fine.

One more thought: The plan's §18 "Nine missing targets" includes `QUANTFORGE_REPOSITORY_HYGIENE_STANDARD_FA.md` and others that actually exist in `docs/00_CONTROL_CENTER/` (I saw them in the directory listing). The missing targets are relative links, not missing files. The CI failure is relative Markdown path validation; the files exist but the relative links from certain docs are wrong. The plan lists target names, not source docs/line. It says "Nine missing targets" and lists file names. For exact remediation, the plan should list the source Markdown file and line containing each broken relative link, and whether the fix is a link correction or file addition. The plan doesn't. This is a CI debt documentation gap. I can mention under MEDIUM: CI debt lacks source-document/line mapping; "nine missing targets" is not enough to remediate. Also, some targets are duplicates (items 6 and 7 same path), so the count of distinct missing paths is 8, not 9. The plan lists 9 occurrences, one duplicate. It says "9 missing" per CI. Fine, but the duplicate should be noted. I'll mention.

Also, the plan's §18 says "Historical: #211/#212 (Revision 5), #213/#214 (Revision 6)" but no run IDs/SHAs. The user asked exact run IDs and source SHAs. Finding.

Now, let me write. I'll keep the tone factual and adversarial but fair. I'll credit the plan for correct parts.

I need to avoid overclaiming "the plan will fail" — I'll say "not implementation-ready" and "blocked."

Let me draft the final output now.

# Independent WB1-M04 Revision 8 Review

- **Reviewer:** qf-reviewer (read-only, independent)
- **Review date:** 2026-12-15
- **Primary artifact:** `docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-11/session-5442f41c-8ce6-4510-b636-76bae7bd6c0a.md` (“R8”)
- **Canonical Mission:** `docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md` (“Mission”)
- **Verdict:** **NOT APPROVED — BLOCKED ON REQUIRED CORRECTIONS**

No file, ref, commit, push, PR, merge, migration, test, build, GUI, MCP, plugin, Skill, or external integration was performed. The review is source/document inspection only. `.git` internals and secrets were not accessed.

---

## 1. Verification results

### 1.1 The 22 canonical ACs — PASS on textual fidelity, FAIL on traceability completeness

R8 §16 (`R8:636-661`) reproduces **all 22 ACs and Required Evidence verbatim** from Mission §5 (`Mission:210-233`). I compared every row; I found no paraphrase, omission, reordering, or altered evidence requirement. This part is **VERIFIED**.

However, the plan does **not** close the AC→test→evidence traceability requirement:

- R8 §14 (`R8:585-611`) lists R8-T01…R8-T23, but several ACs have no named deterministic test.
- R8 §17 (`R8:665-703`) uses generic “Tests” annotations such as “DB tests”, “migration tests”, “service tests”, not R8 test IDs.
- The following ACs lack an explicit executable test or exact evidence procedure:
  - **AC-001** — runtime path probe/negative Git-worktree check: no named test; only generic R8-T23.
  - **AC-002** — pragma probe and DB-call thread identity: no named DB thread-identity/pragma test.
  - **AC-003** — fresh DB, repeated start, injected migration failure, newer `user_version`: no named test.
  - **AC-004** — schema introspection and negative constraint tests: no named test.
  - **AC-006** — settings save/reload and injected rollback: R8-T19 covers validation only.
  - **AC-009** — M03 transition matrix plus trigger negatives: no named matrix/trigger test.
  - **AC-011** — injected audit-write failure and rollback: R8-T15 says “four terminal pairs atomic” but does not name an audit-write failure injection.
  - **AC-014** — event payload validation and UTC timestamp round-trip: R8-T18 covers UPDATE/DELETE triggers only.
  - **AC-016** — read-only viewer UI test: R8-T22 is Windows/manual only.
  - **AC-017** — DB thread identity and worker isolation: R8-T09 covers only the constructor signature.
  - **AC-018** — startup/settings/persistence failure injection: R8-T14/T15 cover only part.
  - **AC-020** — exact Windows 10 x64 evidence: R8-T22 is a generic “Windows GUI launch/restart” line, not the Mission §6 eight-step scenario and artifact list.

**Required correction:** add a 22-row matrix mapping every AC to exact test IDs, test file, fault-injection case, and evidence artifact. No AC may be left as “planned verification” prose.

### 1.2 The 26-path allowlist — PASS on list identity and current structural precondition, FAIL as a sufficient implementation boundary

R8 §17 (`R8:665-703`) lists exactly:
- **20 CREATE** paths, matching Mission §7 (`Mission:273-292`) exactly.
- **6 MODIFY** paths, matching Mission §7 (`Mission:298-303`) exactly.

I inspected the live working tree:

| Check | Result |
|---|---|
| `src/quantforge_workbench/application/**` | **absent** |
| `src/quantforge_workbench/infrastructure/**` | **absent** |
| `src/quantforge_workbench/ui/dialogs/**` | **absent** |
| `domain/audit_events.py`, `domain/settings.py` | **absent** |
| five new `tests/workbench/test_*.py` CREATE paths | **absent** |
| `app.py`, `job_controller.py`, `main_window.py`, `job_center_page.py`, `test_job_controller.py`, `test_ui_smoke.py` | **present** |

So the structural precondition **20/20 CREATE absent + 6/6 MODIFY present** is **VERIFIED at the inspected working tree**.

**But two defects remain:**

1. **The allowlist is technically insufficient for a truthful UI.** The existing non-allowlisted `tests/workbench/test_job_center_page.py:186-196` pins the exact false statement:
   > “History is held in memory for this application session only; it is not persisted.”
   
   `job_center_page.py:88-91` contains that text, and `job_center_page.py:242-246` contains the equally false tooltip “Nothing is persisted.” R8 §13 (`R8:575`) explicitly keeps `SESSION_NOTICE_TEXT` unchanged. M04 persistence makes both statements false. Correcting them requires editing `test_job_center_page.py`, which is **not in the 26-path allowlist**. R8 §17 (`R8:703`) forbids that edit. This is a **Mission/allowlist STOP conflict**, not an implementation detail.

2. **The allowlist does not cover the test-constructor surface.** `test_job_center_page.py:143-146`, `:213`, and `:408-410` construct `JobController(jobs=...)` and `WorkbenchMainWindow()` with the current signatures. `test_ui_smoke.py:195-197`, `:271-275`, and many other tests also construct `WorkbenchMainWindow()` without services. If M04 changes `JobController.__init__` or `WorkbenchMainWindow.__init__` to require persistence services, these non-allowlisted tests break, and the plan cannot update them. The plan does not define backward-compatible optional injection or a test seam.

**Required correction:** either:
- Mission v0.2.0 adds `tests/workbench/test_job_center_page.py` to MODIFY (27 paths) and explicitly authorizes truthful notice/tooltip/docstring changes; or
- the Owner explicitly accepts a documented exception; and
- the plan defines optional persistence injection that preserves current constructor behavior for non-allowlisted tests.

---

## 2. B1, T10, and B3 lifecycle/mailbox semantics

### 2.1 B1 — fail-closed ambiguity is directionally correct but incomplete

R8 §6 (`R8:407-428`) is correct to reject the combination:
- `start()` raised,
- latch unset,
- `isRunning() == False`,
- `isFinished() == False`,

as proof of non-entry. Keeping the record `PREPARED`, retaining `_thread`/`_worker`, retaining `_active_run_id`, and forbidding T10/second worker are consistent with a fail-closed policy.

**Gaps:**

- **Launch-step failure matrix is incomplete.** R8 §11 (`R8:549`) says “`_launch_worker` retains refs; `start()` in `try/except`.” The current launch path has more failure points than `thread.start()`: worker construction, `moveToThread`, signal connections, and thread construction (`job_controller.py:345-367`). R8 does not define the outcome for failure before `_thread`/`_worker` are assigned. A `PREPARED` record could remain active forever with no thread and no `finished` signal.
- **`start_run` return contract is undefined on ambiguous start.** Current `start_run` appends a `PREPARED` record and returns `self._find_run(...) or run` (`job_controller.py:237-243`). If `_launch_worker` raises, R8 does not say whether `start_run` returns the `PREPARED` record, returns a `BLOCKED` record, or propagates.
- **Close-guard trap is acknowledged but unresolved.** R8 §19 (`R8:741`) notes that a never-finishing ambiguous start can keep the close guard engaged; `main_window.py:440-455` will reject close. The plan offers only “restart + startup recovery” as resolution. That is fail-closed, but it is an operational deadlock until the process is killed. The plan should define a bounded, truthful user-facing resolution or explicitly declare restart-required behavior.

### 2.2 T10 — conditions are compatible with M03, but negative cases are missing

T10’s target transition is legal: `ALLOWED_TRANSITIONS[JobState.PREPARED]` includes `JobState.INDETERMINATE` (`job_models.py:82-93`). R8 §7 (`R8:432-444`) correctly forbids `wait()==True` alone and correctly requires `isFinished()`.

**Gaps:**

- R8-T06 (`R8:594`) says “T10 only with latch unset + `isFinished()`”, but there is no named test for a **never-started** thread where `wait()` returns true and `isFinished()` is false. That is the exact case `wait()` cannot distinguish. Add it.
- R8 §7 condition 2 says “`isFinished() == True` after the real `finished` signal (or observed `finished` with `isFinished()==True`)”. The parenthetical is ambiguous. Define it as: the controller has received the real `QThread.finished` signal and `isFinished()` is true at that point.
- The latch placement relative to `worker.started.emit` is not fully pinned. Current `_DiagnosticsWorker.run` emits `started` before the callable (`job_controller.py:153-163`). If the latch is set after `started.emit`, a GUI handler can transition `PREPARED → RUNNING` before the latch exists. If an exception occurs before the callable, the run may be `RUNNING` and the failure path may become `FAILED` rather than the T10 “ended before entering callable” `INDETERMINATE`. Define the entry boundary precisely and add a test for an exception between `started` and callable invocation.

### 2.3 B3 — mailbox design is sound in principle, but the critical ordering is unspecified

R8 §9 (`R8:506-524`) correctly makes the mailbox authoritative, first-publication-wins, immutable, single-slot, and `take()`-at-most-once. `_on_thread_finished` draining before terminalizing is the right backstop.

**Critical gaps:**

1. **Publish-before-emit ordering is not specified.** R8 says the worker “publishes the mailbox outcome before `run()` returns” (`R8:477`) and “emits its typed completion signal before returning” (`R8:478`). It never says **publish before emit**. If the worker emits first, a pumping GUI can receive the signal, call `_on_worker_succeeded`, find an empty mailbox, and terminalize `INDETERMINATE` before publication. That is a false outcome and an exactly-once defect. R8-T02 blocks the GUI, so it cannot catch this race.
2. **Handlers must apply the mailbox outcome regardless of which signal woke them.** R8 §9 says both handlers “drain mailbox; apply once,” but does not explicitly state: if `_on_worker_succeeded` wakes and the mailbox contains `FAILED`, it must apply `FAILED`, not `PASSED`. Make this explicit and test crossed signals.
3. **`take()` before successful application can lose the outcome.** If `take()` removes the outcome and `transition_run` then raises (`job_models.py:259-278`), the real outcome is lost. Define consume-after-successful-application, or retain/requeue on failure.
4. **Outcome kinds are incomplete.** `_WorkerOutcome.kind` is only `SUCCEEDED | FAILED` (`R8:511-516`). T10 and empty-mailbox `INDETERMINATE` have no explicit kind. Add `ENTRY_FAILED`, `THREAD_FAILED`, or `OUTCOME_MISSING`, or a `reason` field, so the audit/UI does not invent a reason.
5. **Current `_on_thread_finished` ordering contradicts R8 §9.** Current code clears `_thread`, `_worker`, and `_monotonic_started` before terminalizing (`job_controller.py:487-508`). R8 §9 says drain/apply, then terminalize, then release refs (`R8:522`). The plan must explicitly require reordering; otherwise a delayed outcome drained in `finished` loses its duration and may see cleared state.

---

## 3. B2 and the proposed `try/finally/return` pattern

### 3.1 The queued-`invokeMethod` defect analysis is correct

R8 §8.1 (`R8:450-458`) correctly identifies the defect: `QThread.currentThread()` returns the `QThread` object whose affinity is the creating thread (normally GUI), so a queued `invokeMethod(..., "quit", Qt.QueuedConnection)` is delivered to the GUI event loop, not the worker event loop. A blocked GUI never processes it; `wait()` times out. The additional point that `quit()` before `exec()` is fragile is also correct.

### 3.2 The selected `_DiagnosticsThread.run()` alternative is sound in principle — but the proposed pattern is defective

R8 §8.2 proposes:

```text
class _DiagnosticsThread(QThread):
    def __init__(self, worker): ...
    def run(self):
        try:
            self._worker.run()
        finally:
            return
```

**The `try/finally/return` pattern can and does suppress exceptions.** In Python, a `return` in a `finally` block discards the in-flight exception and returns normally. Concretely:

```python
def f():
    try:
        raise RuntimeError("x")
    finally:
        return
```

`f()` returns `None`; `RuntimeError` is silently swallowed. The same applies to `BaseException` subclasses, including `KeyboardInterrupt`, `SystemExit`, and `GeneratorExit`. In this design, an unexpected failure in `worker.run()`, latch publication, mailbox publication, or signal emission would be silently discarded; the thread would finish; `_on_thread_finished` would see an empty mailbox and produce a generic `INDETERMINATE` with no safe error class and no audit evidence.

This is not an acceptable explicit failure/outcome contract. It undermines AC-008 (“safe result/error data”), AC-011 (atomic, truthful terminal state), AC-018 (visible fail-closed behavior), and the Mission’s “safe error class only” rule.

**Safer explicit contract:**

1. Make `_DiagnosticsWorker.run()` **total**:
   - Catch `BaseException` around the callable.
   - Publish exactly one mailbox outcome **first**: `SUCCEEDED` with payload, or `FAILED` with `error_class = type(exc).__name__`.
   - Then emit exactly one wakeup signal.
   - If mailbox publication itself fails, publish an explicit `THREAD_FAILED`/`ENTRY_FAILED` outcome or record a safe failure reason; do not silently return.
2. Make `_DiagnosticsThread.run()` explicit:
   - Preferred: simply call `self._worker.run()` and return, relying on `worker.run()` being total.
   - If a thread-level guard is required, use `except BaseException as exc:` and publish an explicit `THREAD_FAILED` outcome with `type(exc).__name__`; never use `return` in `finally`.
3. Add deterministic tests:
   - Callable raises → mailbox `FAILED` with class name; final state `FAILED`; no message/traceback.
   - Injected exception from `worker.run()` itself (e.g., monkeypatch to raise) → explicit `THREAD_FAILED`/known `INDETERMINATE`, not a silent empty mailbox.
   - Latch/mailbox publication failure → explicit failure outcome.
4. Remove the `finally: return` code entirely.

### 3.3 B2 test design has a cleanup race

R8-T02 (`R8:488-500`) uses “a valid fast snapshot” and then asserts, at step 13, that `worker.destroyed` fired once and `shiboken6.isValid(worker)` is false. If the callable returns immediately, the worker can be destroyed inside `thread.wait(5000)` **before** the test connects to `destroyed`. The test would then fail nondeterministically or miss the signal.

**Required correction:** use a gate:

1. Callable sets `entered` and waits on a `threading.Event` gate.
2. `start_run()`; wait for `entered`.
3. Capture `worker` and `thread`; connect `worker.destroyed`.
4. Assert `isValid(worker)` is true and references are retained.
5. Release the gate.
6. `thread.wait(5000)` is true; `isFinished()` is true.
7. Pump; assert exactly one terminal outcome, one `destroyed`, `isValid` false, refs `None`.

This makes step 13 deterministic.

---

## 4. QObject affinity, worker execution context, event loop, `QThread.finished`, and `deleteLater`

| Item | Review result |
|---|---|
| **Worker execution context** | Calling `self._worker.run()` directly from the overridden `QThread.run()` executes in the new worker thread. This is correct and preserves the M03 “one dedicated worker thread” model. |
| **QObject affinity** | The plan does **not** explicitly state that `worker.moveToThread(thread)` is retained. Current code does it at `job_controller.py:348-350`. If omitted, the worker’s affinity remains the GUI thread. Direct `worker.run()` would still execute in the worker thread, and signals to the GUI would still be queued, but the cleanup contract changes. |
| **Absence of an event loop** | `_DiagnosticsThread.run()` does not call `exec()`, so there is no worker event loop. This is acceptable for this worker because no queued worker-thread slots are required. `QThread.finished` is still emitted when `run()` returns. Document this as an intentional constraint; no future `QTimer`/queued slot in the worker may rely on an event loop. |
| **`QThread.finished` ordering** | `finished` is emitted from the worker thread near thread exit. `thread.finished → worker.deleteLater` is direct when the worker affinity is the worker thread; deferred deletion is processed by Qt’s thread-finish cleanup. `thread.finished → _on_thread_finished` is queued to the GUI. The controller handler may run after the worker C++ object is destroyed; current code does not touch the worker there (`job_controller.py:477-485`), which is correct. |
| **`deleteLater` cleanup** | The plan retains the current pattern, but its claim (“Qt’s thread-finish cleanup processes the deferred delete”, `R8:479`) is true **only if** `worker.moveToThread(thread)` is retained. The plan must pin this explicitly and add a test (`worker.thread() is thread` before start; `destroyed` once; `isValid` false after finish). |
| **No forced deletion** | R8 correctly forbids `terminate()` and cross-thread deletion. The current code also forbids them. |

**Required correction:** R8 §8.2/§11 must explicitly state:

```text
worker = _DiagnosticsWorker(...)
thread = _DiagnosticsThread(worker)
worker.moveToThread(thread)   # retained
thread.finished.connect(worker.deleteLater)  # direct, worker-thread affinity
thread.finished.connect(controller._on_thread_finished)  # queued to GUI
thread.start()
```

and must explain why the direct `deleteLater` is safe only under that affinity.

---

## 5. R8 pinned source SHA — UNVERIFIED, and not a valid dispatch pin

- R8 header (`R8:313`) labels the pin `e3db09ebba673077e27ed7a64c8567eb4c5a71db` as **USER-REPORTED**.
- R8 §2 (`R8:339`) correctly says it is “not independently verifiable without Git access.”
- R8 §316 correctly says “If live HEAD differs from the pinned checkpoint, STOP and re-baseline.”
- The Owner Approval Record’s last verified development HEAD is `751da2128562deb71ef1aab3e3cb66a9d0dc896b` (`OWNER_APPROVAL_FA.md:101-105`), with a fresh 205/205 baseline at that HEAD.
- The Addendum states the branch subsequently advanced and requires fast-forward/re-baseline before the first source edit (`EXECUTION_ADDENDUM-001.md:61-86`).
- The R8 pin `e3db09e…` is also the HEAD of failing CI runs #219/#220 (`R8:709-716`), which are repository-quality failures, not M04 test evidence.

**Conclusion:** the R8 pin is **UNVERIFIED and not proven current**. It is not necessarily “stale,” but it is not a valid dispatch pin. The working-tree path check I performed confirms 20/20 CREATE absent and 6/6 MODIFY present **in the inspected working tree**, not at `e3db09e…`. Alice must re-pin the live HEAD, verify 20/20/6/6 at that exact SHA, and run the fresh full baseline at that SHA before implementation authorization.

---

## 6. Conflicts with M03 lifecycle behavior and Mission scope

### 6.1 Compatible with M03

- **T10 `PREPARED → INDETERMINATE`** is allowed by the M03 transition table (`job_models.py:82-93`).
- **Outcome-without-start** mapping to `INDETERMINATE` is allowed and avoids illegal `PREPARED → PASSED/FAILED`.
- **`RUNNING → PASSED/FAILED/INDETERMINATE`** remains unchanged.
- **Single worker, no retry, no queue, no cancellation/timeout** remains.
- **`_DiagnosticsThread`** changes threading internals, not Job states or diagnostics semantics. In principle it is within the `job_controller.py` MODIFY scope, but only if the affinity/cleanup contract is pinned.

### 6.2 Conflicts and unresolved semantic issues

1. **Stale operator text (BLOCKER).** `job_center_page.py:88-91` and `:242-246` state history is not persisted and “Nothing is persisted.” `test_job_center_page.py:186-196` pins the exact false text. M04 persists history; R8 keeps the text unchanged (`R8:575`). This is a direct truthfulness conflict with AC-012/AC-018 and the Mission’s persistence objective.
2. **`job.blocked` is effectively unused.** Mission §3.6 lists both `job.blocked` and `job.finished` (`Mission:130-137`). R8 §12 maps **BLOCKED → `job.finished`** (`R8:560-565`), and R8 §1 says “exactly four `job.finished` pairs” including BLOCKED (`R8:325`). The plan never uses `job.blocked`. This is an event-contract inconsistency for AC-014 and AC-011.
3. **`NOT SAVED` has no model.** Mission §3.8 requires “mark its persistence state as NOT SAVED.” `JobRun` is frozen with no persistence-state field (`job_models.py:151-171`), and `job_models.py` is outside the allowlist. R8 §11/§12/§15 mentions NOT SAVED but never defines where it lives or how the UI displays it.
4. **Storage health uses `DEGRADED`, the same word as M02 `HealthStatus.DEGRADED`.** R8 §15 (`R8:623`) says “set storage health to DEGRADED.” AC-022 and Mission §3.7 require storage status to remain separate from M02 Runtime Health. A distinct `StorageHealth` type and UI label are required; otherwise the separation is only asserted, not enforced.
5. **PREPARED→INDETERMINATE currently fabricates `started_at`.** Current `_on_worker_succeeded` sets `started_at=run.started_at or now` when the run is `PREPARED` (`job_controller.py:422-429`). That invents a start timestamp for a run that never confirmed entry. R8 T10 correctly sets `started_at=None` (`R8:442`), but R8 §9 does not resolve the outcome-without-start path. This is an AC-008/AC-013 truthfulness issue.

---

## 7. Findings list

Severity: **BLOCKER** = must be corrected before implementation authorization. **HIGH** = must be corrected before technical acceptance. **MEDIUM** = required for completeness/traceability. **LOW** = cleanup.

| ID | Severity | Finding | Evidence | Required remediation |
|---|---|---|---|---|
| **F-01** | **BLOCKER** | Stale “not persisted” notice/tooltip and the non-allowlisted test that pins it create a Mission/allowlist STOP conflict. | `job_center_page.py:88-91`, `:242-246`; `test_job_center_page.py:186-196`; R8:575, R8:703; Mission §2 (`Mission:39`), §4.1. | Mission v0.2.0 must add `tests/workbench/test_job_center_page.py` to MODIFY (27 paths) and require truthful notice/tooltip/docstring updates and exact test changes; or obtain explicit Owner exception. Do not implement before resolution. |
| **F-02** | **BLOCKER** | `try/finally: return` in `_DiagnosticsThread.run()` suppresses exceptions, including `BaseException`, masking programming/fatal errors and producing an unexplained `INDETERMINATE`. | R8:464-472. | Remove `return` in `finally`. Make `worker.run()` total with explicit mailbox-first outcome publication; use an explicit `except BaseException` with safe class-only outcome or visible failure; add tests for callable, thread-level, and publication failures. |
| **F-03** | **BLOCKER** | Mailbox publication vs completion-signal emission ordering is unspecified; a fast GUI can consume the wakeup before the outcome exists and terminalize a false `INDETERMINATE`. | R8:474-480, R8:506-524; current worker emits signals at `job_controller.py:153-163`. | Publish to the mailbox **before** emitting any completion signal; signals are wakeups only. Add a test with a concurrently pumping GUI and a gated callable that asserts the real outcome is never lost. |
| **F-04** | **BLOCKER** | The plan does not pin `worker.moveToThread(thread)`. The claimed `thread.finished → worker.deleteLater` direct cleanup depends on worker-thread affinity. | `job_controller.py:348-361`; R8:474-480, R8:546. | Explicitly retain `worker.moveToThread(thread)`; state affinity; test `worker.thread() is thread`; verify `destroyed` exactly once and `isValid` false; or change the cleanup contract and prove it. |
| **F-05** | **BLOCKER** | Persistence injection, `NOT SAVED`, storage health, and `start_run` failure return are undefined. `JobRun` is frozen and cannot be extended; non-allowlisted tests constrain constructor changes. | R8:542-552, R8:558-569; `job_models.py:151-171`; Mission §3.8; `test_job_center_page.py:143-146`, `:213`, `:408-410`. | Define optional persistence-port injection with an explicit test seam (no silent production memory fallback), a controller-side persistence-state map, a distinct `StorageHealth` enum, and `start_run` return/error behavior on PREPARED-write failure. Preserve current constructor behavior for non-allowlisted tests, or revise the Mission. |
| **F-06** | **BLOCKER** | AC→test/evidence traceability is incomplete; multiple ACs have no named deterministic test or exact manual procedure. | R8:585-611 vs R8:640-661; `R8:665-703` uses generic test names. | Add a 22-row AC×test×path×evidence matrix with exact R8 test IDs, fault injections, and Windows artifacts. Every AC must have an executable test or an exact manual evidence procedure. |
| **F-07** | **BLOCKER** | The R8 pin `e3db09e…` is USER-REPORTED and unverified; the last verified HEAD is `751da212…`; no fresh baseline at `e3db09e…` exists. | R8:313, R8:339, R8:316; `OWNER_APPROVAL_FA.md:101-105`; `EXECUTION_ADDENDUM-001.md:61-86`. | Re-pin live HEAD, verify 20/20 CREATE absent + 6/6 MODIFY present at that SHA, run the fresh full baseline at that exact SHA, record count/exit codes, and update the plan before authorizing implementation. |
| **F-08** | **BLOCKER** | BLOCKED jobs are mapped to `job.finished`; the Mission’s fixed `job.blocked` event is never used. | Mission §3.6 (`Mission:130-137`); R8:325, R8:560-565. | Define the exact per-state event mapping. Use `job.blocked` for BLOCKED and `job.finished` for PASSED/FAILED/INDETERMINATE, or justify the alternative against Mission §3.6 and update AC-014 evidence. |
| **F-09** | **BLOCKER** | Exact schema v1 DDL, indexes, constraints, triggers, typed JSON serializer contract, and per-event audit payload schemas are absent. AC-003/004/008/014/015 cannot be implemented without inventing contracts. | R8:558-569; Mission §3.2, §3.3, §3.6; AC-004/008/014/015. | Specify exact table columns/types/NOT NULL/CHECK/FK/index/trigger DDL; serializer schema version, field names, validation, unknown-field rejection, failure behavior; audit payload schema per event; map each to the AC evidence. |
| **F-10** | **BLOCKER** | Settings persistence/atomicity/failure UI and last-page/window-size wiring are not designed. | R8:569, R8:575-581; Mission §3.5; R8-T19 only validation. | Define settings service/repository transaction, `settings.changed` atomicity, rollback/error display, save timing when booleans are enabled, invalid saved nav-ID fallback, and exact tests for AC-006/AC-007/AC-018. |
| **F-11** | **HIGH** | R8-T02’s `destroyed`/`isValid` assertion is racy because the callable returns immediately and the worker can be destroyed before the test connects. | R8:488-500. | Use a gate: capture worker/thread, connect `destroyed`, assert alive, release, wait, pump, then assert exactly one `destroyed` and `isValid` false. |
| **F-12** | **HIGH** | Launch failure matrix is incomplete for worker construction, `moveToThread`, signal connections, and thread construction; ambiguous start has no bounded resolution and can trap the close guard. | `job_controller.py:345-367`; R8:407-428, R8:549, R8:741; `main_window.py:440-455`. | Define stepwise launch failure outcomes, `start_run` return behavior, `start_failed` vs `start_uncertain` UI contract, and a truthful close/restart policy. Add tests for each failure point. |
| **F-13** | **HIGH** | `_on_thread_finished` ordering contradicts R8 §9: current code clears `_thread`, `_worker`, and `_monotonic_started` before terminalizing. | `job_controller.py:487-508`; R8:522. | Specify and test the exact order: drain mailbox → apply unconsumed outcome → terminalize nonterminal as INDETERMINATE → clear refs/active identity. Preserve duration for a confirmed start. |
| **F-14** | **HIGH** | Outcome-without-start currently fabricates `started_at=now` for `PREPARED → INDETERMINATE`. T10 correctly uses `started_at=None`. | `job_controller.py:422-429`; R8:442; Mission §3.4; AC-008/AC-013. | Unify INDETERMINATE construction: `started_at=run.started_at` (None if never started), `duration_seconds=None`, `result=None`. Add a test asserting no fabricated start/duration/result. |
| **F-15** | **HIGH** | `take()` before successful application can lose a real outcome if `transition_run` or a DB transaction fails. Crossed wakeup/signal handling is not explicit. | R8:519-524; `job_models.py:259-278`. | Consume only after successful application, or retain/requeue on failure. Explicitly apply the mailbox outcome regardless of which signal woke the handler. Add injected transition-failure and crossed-signal tests. |
| **F-16** | **HIGH** | Storage health reuses `DEGRADED`, the same term as M02 `HealthStatus.DEGRADED

---

## Assistant

_Thinking:_

The user wants me to continue without repeating. I hit the output limit mid-table. I need to finish the findings table from F-16 onward, plus required corrections, final disposition. Keep it in smaller pieces. Let me continue the table starting at F-16, then the rest.

I should not repeat prior content. Continue with remaining findings: F-16 storage health, F-17 DB path, F-18 non-allowlisted constructor regression, F-19 no-event-loop constraint, F-20 T10 tests, F-21 historical CI, F-22 AC-020 evidence, F-23 recovery atomicity, F-24 settings nav id, F-25 AC-015 docs, F-26 matrix annotations, F-27 quit dead code.

Then sections: 8. Required corrections prioritized (blockers), 9. Evidence ledger/classification, 10. Final disposition. Maybe the evidence classification was already covered in section 1/2; I should include a concise classification table since mandatory item 8. I haven't done it yet. Include it.

Keep output moderate. Let me write F-16 onward table rows, then a section on evidence classification, then final verdict and disposition. Ensure exact final state statements.

Be careful: the final line should not claim plan completion. No need for "READ-ONLY PLAN..." line; that's the plan's line, not mine. State verdict.

Let me produce.

## 7. Findings list (continued from F-16)

| ID | Severity | Finding | Evidence | Required remediation |
|---|---|---|---|---|
| **F-16** | **HIGH** | Storage health reuses `DEGRADED`, the same term as M02 `HealthStatus.DEGRADED`, so AC-022 separation is asserted but not structurally enforced. | `R8:623`; Mission §3.7 (`Mission:163`), §3.8 (`Mission:171`); `diagnostics.py:109-122`. | Define a distinct `StorageHealth` type and distinct operator labels; assert M02 `HealthStatus` is unchanged and that storage status cannot be rendered as Runtime Health. Map to R8-T20/AC-022. |
| **F-17** | **HIGH** | DB path resolution and failure behavior are unspecified. A naive `LOCALAPPDATA` fallback could create the DB under the worktree, violating AC-001. | `R8:558`; Mission §3.1 (`Mission:51-55`); AC-001. | Require explicit path resolution, canonicalization, and rejection if `LOCALAPPDATA` is missing/unresolvable or the resolved DB/WAL/SHM path is inside the Git worktree. Add a negative path test and a stop condition. |
| **F-18** | **HIGH** | Non-allowlisted tests construct `JobController`/`WorkbenchMainWindow` with current signatures; the plan does not define backward-compatible optional injection. | `test_job_center_page.py:143-146`, `:213`, `:408-410`; `test_ui_smoke.py:195-197`, `:271-275`; `main_window.py:315-332`; `job_controller.py:183-197`. | Pin optional injection defaults that preserve current test behavior and never open a production DB in tests. If that is impossible, STOP and request a Mission revision adding the affected test paths. |
| **F-19** | **HIGH** | The “no event loop” design constraint is not documented as a closed contract; any future queued worker-thread slot or `QTimer` would silently never run. | `R8:474-480`; `R8:546`. | State explicitly: `_DiagnosticsThread` has no event loop; no queued slot, `QTimer`, or event-driven cleanup may target the worker thread. Add a source/design assertion or test that no worker-thread event delivery is relied upon. |
| **F-20** | **MEDIUM** | T10 tests do not cover the never-started case where `wait()` returns true but `isFinished()` is false, and do not cover an exception between `started` emission and callable entry. | `R8:432-444`, `R8:594`; `job_controller.py:153-163`. | Add R8-T06a (never-started: `wait()==True`, `isFinished()==False`, no T10) and R8-T06b (pre-callable exception → explicit entry failure/INDETERMINATE, not FAILED). |
| **F-21** | **MEDIUM** | Historical CI debt lacks exact run IDs and source SHAs; #211–#214 are labels only. The “nine missing targets” list also contains a duplicate occurrence and no source-document/line mapping. | `R8:718-730`. | Record exact historical run IDs, SHAs, job/step, and logs; list each broken link’s source file and line; distinguish nine occurrences from distinct paths. |
| **F-22** | **MEDIUM** | AC-020/AC-016 evidence plan is too generic: “Windows GUI launch/restart” does not reproduce the Mission §6 eight-step scenario or name artifacts. | `R8:610-611`; Mission §6 (`Mission:250-261`); AC-016/AC-020. | Enumerate the exact Windows scenario, environment versions, `pip check`, test output, screenshots/logs, DB path proof, restored record, ten-nav/seven-status/M02-health assertions, and artifact storage location. |
| **F-23** | **MEDIUM** | Startup recovery atomicity and ordering relative to `application.started` and latest-50 hydration are not restated. | `R8:579`; Mission §3.4 (`Mission:93-101`). | Specify one transaction per recovery set, recovery before UI hydration, truthful `finished_at`, preserved `started_at` only for confirmed RUNNING rows, NULL duration/result, `job.recovered_indeterminate`, no auto-run, and tests. |
| **F-24** | **MEDIUM** | Invalid persisted `ui.last_selected_nav_id` handling is undefined (e.g., a nav ID removed or renamed). | `R8:569`; Mission §3.5 (`Mission:111-117`). | Define validation against current `NAV_ITEMS`; invalid value falls back to `dashboard` and records a safe settings event or warning; add a boundary test. |
| **F-25** | **MEDIUM** | AC-015 requires documentation explicitly avoiding claims of administrator tamper-proofing; the plan does not name any code docstring/comment carrying that limitation. | AC-015 (`Mission:226`); `R8:558-569`. | Add the explicit limitation to `sqlite_audit_repository.py` and/or `audit_events.py` docstrings and assert it in a test or documentation check. |
| **F-26** | **MEDIUM** | The 26-path matrix annotations are too coarse to be traceability evidence (`application/__init__.py` mapped to AC-001–022; generic “DB tests”, “migration tests”). | `R8:671`, `R8:678-682`, `R8:697-701`. | Replace broad ranges and generic test names with exact AC IDs and R8-T IDs per path; mark package markers as “no AC, structural only.” |
| **F-27** | **LOW** | `_quit_worker_thread()` and its calls are not explicitly removed; with no event loop they become misleading dead code, and the docstring’s “A plain QThread runs an event loop” becomes false. | `job_controller.py:369-381`, `:431`, `:464`; `R8:460-482`. | Remove `_quit_worker_thread()` and its call sites, or replace with a comment that completion is driven by `run()` returning. Update the docstring. |

---

## 8. Evidence classification

Mandatory separation of claim types:

| Class | Items |
|---|---|
| **VERIFIED by this review (source/document inspection)** | Mission has 22 ACs and 26 paths; R8 reproduces all 22 ACs/evidence verbatim; R8 lists exactly 20 CREATE + 6 MODIFY paths matching the Mission; the inspected working tree has 20/20 CREATE absent and 6/6 MODIFY present; M03 transition table permits `PREPARED → INDETERMINATE`; current controller/UI/tests contain the cited lines; `pyproject.toml` declares only `PySide6==6.12.0`; `test_job_center_page.py` pins the exact “not persisted” text; `WorkbenchMainWindow`/`JobController` current signatures. |
| **CI-REPORTED (not independently re-run)** | Runs #219 (`49291868419`) and #220 (`49291877352`), FAILURE, `e3db09e…`; `repository-quality` step failure; 128 Markdown / 60 relative / 376 external / 11 JSON / 9 missing / 0 invalid anchors/JSON. |
| **USER-REPORTED / OWNER-REPORTED** | R8 pinned HEAD `e3db09e…`; `main` HEAD `2cfe5ce…`; historical 205/205 and 224/224 baselines; Python 3.14.7 x64 / PySide6 6.12.0 / Qt 6.12.0 / SQLite 3.50.4; OpenCode policy probes; Windows GUI/persistence evidence. |
| **HISTORICAL EVIDENCE** | Owner Approval Record baseline at `751da212…` (`OWNER_APPROVAL_FA.md:101-105`); Addendum v1.0.1/v1.0.2 baseline and planner review (`EXECUTION_ADDENDUM-001.md:74-86`, `:140`); Mission draft baseline `5f89e83…` (`Mission:13`). |
| **ASSUMPTIONS / EXTERNAL SEMANTICS** | Qt 6.12 `QThread` affinity, `finished` emission before deferred deletion, `QThreadPrivate::finish` DeferredDelete processing, `wait()` behavior for never-started threads, and the claim that direct `worker.run()` plus retained `moveToThread` preserves cleanup. These are documentation/experience-based, not executed in this session. |
| **NOT EXECUTED** | Every R8 test (R8-T01…T23), all migrations, all Windows GUI steps, all builds, all pip/secret/dependency scans, all CI re-runs. No test or build result is claimed as PASS. |

---

## 9. Required corrections before re-review

**Blocking set — must be resolved before any implementation authorization:**

1. **F-01** — Resolve the stale operator notice/tooltip and the non-allowlisted test conflict via Mission v0.2.0 or explicit Owner exception.
2. **F-02** — Remove `finally: return`; define the explicit mailbox-first failure/outcome contract.
3. **F-03** — Publish mailbox before emitting any completion signal; test the concurrent-GUI race.
4. **F-04** — Pin `worker.moveToThread(thread)` and prove affinity-dependent `deleteLater` cleanup.
5. **F-05** — Define persistence injection, `NOT SAVED`, `StorageHealth`, and `start_run` failure return without breaking non-allowlisted tests.
6. **F-06** — Complete the 22-AC test/evidence traceability matrix.
7. **F-07** — Re-pin the live HEAD, verify 20/20/6/6 at that SHA, and record a fresh exact-SHA baseline.
8. **F-08** — Resolve BLOCKED event mapping (`job.blocked` vs `job.finished`) against Mission §3.6.
9. **F-09** — Provide exact schema v1 DDL, trigger/constraint definitions, serializer contract, and audit payload schemas.
10. **F-10** — Define settings atomicity/failure UI and last-page/window-size wiring.

**High-priority corrections required before technical acceptance:** F-11 through F-19 above.

**Medium/low:** F-20 through F-27 above.

---

## 10. Technical review verdict

**NOT APPROVED — BLOCKED.**

The Revision 8 plan materially improves on the prior B2 analysis: it correctly diagnoses the queued-`invokeMethod(QThread.currentThread(), "quit")` affinity defect and selects a plausible overridden-`QThread.run()` alternative with no event loop. Its reproduction of the 22 ACs is verbatim, and its 26-path list matches the Mission.

However, the plan is **not implementation-ready**:

- The `try/finally/return` pattern **does suppress exceptions** and violates the required explicit failure/outcome contract.
- Mailbox publication ordering, crossed-signal handling, and consume-before-apply semantics are unresolved.
- QObject affinity and `moveToThread`/`deleteLater` cleanup are not pinned.
- Persistence injection, `NOT SAVED`, storage health, schema/DDL, serializer, audit payload, settings atomicity, and startup failure behavior are under-specified.
- The 22-AC traceability is incomplete.
- The stale “not persisted” UI text and its non-allowlisted test create a Mission/allowlist STOP conflict.
- The R8 pin is unverified and not a valid dispatch baseline.

---

## 11. Authority and final disposition

- **Alice’s independent technical review and approval remain required.** This review is supplementary and does not replace Alice’s authority (Mission §11; Owner Approval Record §2.2; Addendum §7).
- **Owner approval of Mission v0.1.0 does not waive Alice’s review or the required corrections above.**
- **Implementation remains NOT STARTED.**
- **Tests remain NOT EXECUTED.**
- **Windows GUI remains NOT EXECUTED.**
- **Migrations remain NOT EXECUTED.**
- **Acceptance remains NOT APPROVED.**
- **Implementation authorization remains NOT APPROVED.**
- **The implementation gate remains CLOSED.**
- **qf-implementer remains NOT ENABLED.**
- **No Mission, AC, path, schema, dependency, or scope change is authorized by this review.**
- **No file, Git ref, commit, push, PR, merge, build, test, or GUI state was modified.**

**Recommendation to Alice: NOT APPROVED for implementation authorization; return Revision 9 after resolving F-01 through F-10 and the High findings.**
