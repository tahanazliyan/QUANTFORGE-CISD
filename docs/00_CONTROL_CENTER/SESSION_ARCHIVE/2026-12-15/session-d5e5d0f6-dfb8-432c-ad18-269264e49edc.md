# QuantForge R9.4 QThread plan

**Session ID:** ses_d87228039ffeTmvV1p2Q4CIE1i
**Created:** 12/15/2026, 12:11:51 PM
**Updated:** 12/15/2026, 12:20:06 PM

---

## User

QUANTFORGE — REVISION 9.4
MODE: STRICT READ-ONLY
AGENT: qf-planner

============================================================
AUTHORITATIVE CHECKPOINTS
============================================================

CURRENT LOCAL / REMOTE DEVELOPMENT HEAD:
2db4c4e63b58874d1d5dc71fb5a9dddab7e4776d

CURRENT MAIN:
2cfe5ce1151132b0f4874fb70b87c3206d8543ca

BRANCH:
assistant/direct-development

PRIMARY REPORT:
docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-15/session-69d89056-d6a6-4a46-b72f-d7024be1722c.md

PREVIOUS PLAN:
docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-15/session-0858d03e-9ce1-4562-b051-d93e0bbe762b.md

CANONICAL DOCUMENTS TO RE-READ:
- QUANTFORGE_WORKBENCH_STAGE_1_MISSION_03_FA.md
- QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md
- QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_OWNER_APPROVAL_FA.md
- QF-WB1-M04-EXECUTION-ADDENDUM-001.md
- TECHNICAL_DECISION_AUTHORITY_AND_EVIDENCE_GOVERNANCE.md
- DEVELOPMENT_AND_VALIDATION_GOVERNANCE.md

Inspect the existing JobController, Worker, QThread,
main_window Close Guard, SQLite design and all tests
referenced by the current 27-path proposal.

Do not assume that a previous plan's technical conclusion
is correct merely because it was marked resolved.

============================================================
ALICE REVIEW — REVISION 9.4 MANDATORY CORRECTIONS
============================================================

F-37 — QThread ResumeThread failure and no-entry ambiguity
STATUS: OPEN — BLOCKER

Re-evaluate Qt 6.12 Windows behavior.

Relevant source:
https://github.com/qt/qtbase/blob/v6.12.0/src/corelib/thread/qthread_win.cpp#L389-L481

Account for both failure modes:

A. CreateThread failure:
- Qt may return the internal state to NotStarted.
- start() returns void.
- No successful worker entry is established.

B. ResumeThread failure:
- Qt may emit a warning.
- The internal QThread state may remain Running.
- Worker.run() may never execute.
- No started/finished completion is guaranteed.

A. isRunning() == True is NOT proof of native worker entry.

CRITICAL REVIEW OF R9.3 P4:

The R9.3 proposal uses a bounded no-entry observation and
then linearizes cancellation, settles INDETERMINATE,
releases the Close Guard and quarantines the QThread pair.

This is NOT ACCEPTED as a complete solution.

A timeout or absence of a signal cannot prove that a
valid native thread will never be scheduled.

A cancellation token can prevent a late worker from
calling the user callable only if the worker eventually
executes the cancellation check.

It does NOT, by itself:
- prove that the native thread cannot resume;
- prove that the QThread can be destroyed;
- prove that Python/Qt shutdown is safe;
- prove that the Close Guard can safely be released.

Required analysis:

1. Define the exact linearization point between:
   - controller cancellation;
   - worker entry;
   - callable dispatch.

2. Define all races between PENDING, DISPATCHED and CANCELLED.
   No callable may execute after cancellation wins.

3. Distinguish:
   - native thread created;
   - native thread resumed;
   - Python/Qt worker entry observed;
   - callable dispatched;
   - callable returned;
   - native thread fully exited.

4. Do NOT infer native entry from:
   - isRunning();
   - isFinished();
   - QThread.started delivery;
   - a timeout alone.

5. Evaluate whether the existing public Qt API can safely
   recover from the ResumeThread failure state.

6. Do not use Qt private implementation internals as a
   production recovery mechanism unless the exact Qt-version
   and compatibility consequences are explicitly proposed
   and separately approved.

7. Do not use QThread.terminate(), Win32 TerminateThread,
   process-kill workarounds or unsafe forced cleanup.

ARCHITECTURE ALTERNATIVES:

Explicitly evaluate, without preselecting:

A. Retain QThread and define a fully safe lifecycle.

B. Replace the execution primitive with Python
   threading.Thread or another standard-library approach,
   if it satisfies the accepted product and worker-isolation
   contract.

C. Identify any other viable architecture using only
   already-approved runtime dependencies.

For every option, document:
- startup failure semantics;
- delayed scheduling semantics;
- entry confirmation;
- cancellation race;
- callable-at-most-once proof;
- completion proof;
- shutdown behavior;
- GUI-thread blocking risk;
- testability;
- compatibility with accepted M03;
- required Mission and scope changes.

A Python threading.Thread alternative is only a proposal.
Do not assume it is automatically compatible with M03.
Inspect the actual accepted M03 wording and list all required
contract amendments if that alternative is selected.

If no complete safe design exists within the current
approved scope, report BLOCKED.
Do not invent a workaround to force a RESOLVED status.

Add deterministic state-machine tests where possible.
Clearly distinguish fake-adapter tests from genuine
Windows/Qt native integration tests.

A fake test that directly calls Worker.run() does not prove
that a real suspended Windows QThread is safely recovered.

============================================================

F-38 — Native completion and idempotent finalization
STATUS: OPEN — BLOCKER

Review:
https://doc.qt.io/qt-6.12/qthread.html

Distinguish:

1. Worker callable returned.
2. QThread entered Finishing.
3. QThread.finished was emitted.
4. The GUI received the queued finished notification.
5. Native thread cleanup completed.

The finished signal and isFinished() alone do not prove
that all native cleanup has completed.

Qt documentation states that wait() synchronizes with
all effects of the thread. On Windows, successful wait()
also waits until the operating-system thread has fully exited.

Evaluate wait(0) as a NON-BLOCKING completion probe only.
Do not assume it is safe without examining the target
Qt 6.12 behavior and testing the GUI-thread path.

Required:

- No unbounded GUI-thread wait.
- No busy-spin polling.
- No release of active_run_id before the accepted
  finalization condition.
- No premature destruction of QThread or Worker.
- No duplicate terminal transition.
- No duplicate audit event.
- No fabricated outcome when lifecycle evidence is missing.
- Preserve mailbox publication before completion signaling.
- Preserve M03 state transition rules unless a separately
  approved Mission amendment changes them.

Define a precise, idempotent finalization state machine.

For a QThread-based option, evaluate a GUI QTimer-based
non-blocking wait(0) poll after the relevant finished
delivery. Define what happens when wait(0) returns False.

For a Python threading.Thread option, evaluate non-blocking
join(0), is_alive(), thread completion and shutdown semantics.

Add tests for:
- isFinished becoming True before GUI delivery of finished;
- finished delivered while native cleanup is still ongoing;
- wait(0) initially False and later True;
- repeated or crossed finalization notifications;
- persistence failure during terminal finalization;
- GUI event loop remaining responsive.

A proposed test must not claim to prove native behavior
unless it actually exercises the native integration path.

============================================================

F-39 — SQLite path identity, TOCTOU and WAL/SHM
STATUS: PARTIALLY RESOLVED — OPEN RESIDUAL

Review:
https://www.sqlite.org/wal.html
https://docs.python.org/3/library/sqlite3.html#sqlite3.connect

R9.3 acknowledged path-to-file TOCTOU, but its storage
sidecar assumptions remain incomplete.

MANDATORY CORRECTIONS:

1. WAL persistence

A -wal file may remain after the final process exits
without a clean SQLite close.

It is part of the persistent database state.
It must not be deleted, discarded, renamed or treated
as a disposable stale artifact.

2. SHM lifecycle

The -shm file is normally removed when the last connection
closes, but its existence must not be treated as impossible.

Do not reject a database merely because an expected
SQLite sidecar already exists.

3. Existing sidecar validation

Define behavior for:
- existing regular -wal file;
- existing regular -shm file;
- unexpected directory at a sidecar path;
- symlink/reparse point at a sidecar path;
- inaccessible sidecar;
- interrupted prior SQLite process;
- SQLite recovery failure.

Do not perform destructive cleanup before SQLite has
safely opened and recovered the database.

4. Actual handle binding

Python sqlite3.connect() accepts a database path/path-like
object. It does not accept an already-open Windows file
HANDLE or file descriptor as the database connection.

Therefore:
- os.open() of the directory is not proof that SQLite
  opened the same underlying database object;
- fstat() before/after connect is not proof against every
  path replacement race;
- a resolved absolute path string does not bind file identity.

If proposing Win32 CreateFile handles, specify:
- exact access flags;
- exact sharing flags;
- reparse-point handling;
- directory and database file identity;
- sidecar identity;
- interaction with SQLite's own CreateFile calls;
- whether the handle actually prevents the relevant
  replacement operation;
- deterministic Windows tests;
- whether SQLite is genuinely bound to that handle.

Do not claim handle binding unless SQLite's actual
connection is demonstrably bound to the same file object.

5. Threat-model boundary

If robust handle binding cannot be achieved with the
approved stdlib SQLite interface and no new dependency,
document the residual honestly.

Explicitly define whether the accepted local threat model
excludes another process running under the same Windows
user account.

Do not present a single-user assumption as a technical
security guarantee.

Any residual threat requiring Owner risk acceptance must
remain NOT APPROVED until explicit Owner disposition.

6. Tests

Add a deterministic path-change test that changes the
resolved target between validation and connection.

Distinguish it from a genuine Windows reparse-point test.

A skipped Windows symlink/junction test is SKIPPED,
never PASS.

AC-001 evidence must be marked partial if the required
platform-specific test is skipped.

============================================================

F-40 — Current repository-quality CI and PR evidence
STATUS: BLOCKED — VERIFIED

Current Revision 9.3 commit:
2db4c4e63b58874d1d5dc71fb5a9dddab7e4776d

Run #237:
ID 49494818719
Event: push
Conclusion: FAILURE
Job: repository-quality
Failed step: Validate relative Markdown paths and JSON syntax

Run #238:
ID 49494825467
Event: pull_request
Conclusion: FAILURE
Job: repository-quality
Failed step: Validate relative Markdown paths and JSON syntax

Both runs:
- Markdown files scanned: 137
- Relative Markdown/HTML targets: 89
- Missing relative targets: 38
- External URL inventory: SKIPPED
- Validator unit tests: SKIPPED

Exact missing-target attribution:
- 9 targets from
  docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-11/session-77b59800-e549-4bc9-bd67-2f1313acdd69.md
- 29 targets from
  docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-11/session-dcfaeca0-9bc0-4259-9fa7-eda94000f716.md

Do not attribute these failures to local root-level
untracked session exports.

The CI runner validates the remote commit tree, not
untracked files in the local checkout.

Update E.5, G8 and the repository evidence section.

PR #2:
- State: OPEN
- Base: main
- Head branch: assistant/direct-development
- Head SHA: 2db4c4e63b58874d1d5dc71fb5a9dddab7e4776d
- Main SHA: 2cfe5ce1151132b0f4874fb70b87c3206d8543ca
- Not merged.

No PR operation, merge, close, comment or main update
is authorized.

G8 remains BLOCKED and separate from M04 implementation.

============================================================

F-41 — AC/test/evidence traceability
STATUS: RESOLVED AT PLAN LEVEL ONLY

Preserve the R9.3 corrections:

- AC-017 must map only to tests that explicitly prove
  database thread ownership and Worker isolation.
- AC-013 must map to actual stale PREPARED/RUNNING
  startup recovery tests.
- T33d must not be misrepresented as startup recovery.
- T32f and T32g remain distinct latch-failure paths.

All test definitions remain PLANNED.
No test has been executed.

Do not convert plan-level traceability into execution evidence.

============================================================

F-42 — Quarantine is not a safe shutdown strategy
STATUS: OPEN — BLOCKER

R9.3 §6 accepts that quarantined Worker/QThread pairs may
produce a Qt shutdown warning or failure at interpreter exit.

This is NOT an acceptable final design.

Qt documentation warns that destroying a running QThread
can crash the program.

A module-global list or strong Python reference does not,
by itself, prove safe object retention through Python
interpreter finalization.

Do not claim Quarantine is safe unless the plan proves:

- no running QThread object is destroyed;
- no suspended thread can resume into a finalized runtime;
- no GUI object is destroyed while still referenced by
  a running worker;
- no unbounded wait occurs during GUI shutdown;
- no forced termination is used;
- application and interpreter shutdown remain safe.

Do not use os._exit(), process-kill shortcuts, deliberate
interpreter corruption or hidden forced cleanup.

If the QThread design cannot satisfy these conditions,
say so explicitly and propose a separately governed
architecture change.

============================================================

PRESERVATION AND GOVERNANCE
============================================================

PRESERVE:
- All F-01 through F-36 decisions.
- All F-37 through F-41 history and traceability.
- All 22 canonical AC IDs and exact Mission wording.
- The existing proposed 27-path matrix.
- The M03 lifecycle contract unless explicitly proposed
  for a separately approved amendment.
- All schema-v1 decisions and persistence constraints.
- All existing M01/M02/M03 behavior.
- All trading restrictions and product boundaries.

Current canonical authority:
- Mission v0.1.0.
- Owner Approval Record v1.2.0.
- Execution Addendum v1.0.2.

Mission v0.2.0:
PROPOSAL ONLY.

Owner approval for the 27-path scope:
NOT GRANTED.

Implementation:
NOT STARTED.

Tests:
NOT EXECUTED.

qf-implementer:
NOT ENABLED.

Technical approval:
NOT GRANTED.

If an architectural alternative requires changes outside
the existing 27 paths, list them separately as:

SCOPE EXPANSION REQUIRED — NOT APPROVED.

Do not silently expand the matrix.
Do not edit Mission, Approval Record, Addendum or any
canonical document.

============================================================

STRICT READ-ONLY EXECUTION RULES
============================================================

- No file modifications.
- No tests or builds.
- No migrations.
- No database creation or modification.
- No Git writes.
- No staging, commits, pushes or ref changes.
- No PR or repository-setting operations.
- No MCP, plugins or Skills.
- No enabling qf-implementer.
- No source-code implementation.
- No changes to OpenCode configuration.
- No external process execution.

Return the complete standalone Revision 9.4 plan
in the response only.

The plan must contain:

1. Repository and canonical-document identity.
2. Complete F-37 through F-42 disposition matrix.
3. QThread versus alternative execution architecture analysis.
4. Formal worker entry, cancellation and dispatch state machine.
5. Native completion and idempotent finalization sequence.
6. GUI close and application/interpreter shutdown analysis.
7. SQLite path, handle and WAL/SHM threat-model analysis.
8. Deterministic versus native integration test matrix.
9. Updated AC/test/evidence traceability.
10. Updated 27-path matrix and any separately identified
    scope expansion.
11. Updated CI evidence and G8 status.
12. M03/M04 contract amendments and required Owner decisions.
13. Remaining blockers, residuals and stop conditions.
14. Explicit implementation and approval gates.

Do not resolve an issue merely by documenting an unsafe
residual as accepted.

Do not claim that a test passed if it was not executed.

Do not claim technical approval.

Final line:

READ-ONLY PLAN REVISION 9.4 COMPLETE — AWAITING ALICE REVIEW. 

---

## Assistant

_Thinking:_

Let me start by reading the repository files to establish identity and evidence. I need to be read-only.

Let me first check what exists in the repo, particularly the canonical documents and the primary report.

Let me do parallel globs/reads.

I'll begin by establishing repository identity and locating the canonical documents and prior session artifacts.

**Tool: glob**

**Input:**
```json
{
  "pattern": "docs/00_CONTROL_CENTER/*.md"
}
```

C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\AI_TRADING_COMPANY_RESEARCH_AND_ARCHITECTURE.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\AI_START_HERE_AND_OPERATING_PROTOCOL_FA.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\DEVELOPMENT_AND_VALIDATION_GOVERNANCE.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\AUTHORITY_CALENDAR_WORK_PACKAGE_CHECKLIST_FA.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QF-OPENCODE-ENGINEERING-EFFICIENCY-BACKLOG.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QF-WB1-M04-EXECUTION-ADDENDUM-001.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_ARENA_OFFLINE_WORKSPACE_AND_ARTIFACT_EXCHANGE_PROTOCOL_FA.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\ARENA_MISSION_1_BRIEF.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_CISD_PROJECT_KNOWLEDGE_INDEX_FA.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_CISD_HISTORICAL_CONVERSATION_RECOVERY_FA.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_CISD_ENGINEERING_ARCHITECTURE_AND_ROADMAP_FA.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_CISD_CURRENT_SESSION_HANDOFF_FA.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_ARENA_THREE_SESSION_BUILD_PROGRAM_FA.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_DECISION_REGISTER_FA.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_COMPANY_OPERATING_MODEL_AND_LOCAL_EVIDENCE_PIPELINE_FA.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_CISD_SESSION_HANDOFF_LOG_FA.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_LOCAL_AGENT_RUNTIME_AND_ZERO_COST_POLICY_FA.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_FILE_CATALOG_AND_SYSTEM_MAP_FA.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_MASTER_EXECUTION_ROADMAP_2026-12-15.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_SYSTEM_ARCHITECTURE_FA.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_REPOSITORY_HYGIENE_STANDARD_FA.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_PRODUCT_MASTER_SPECIFICATION_FA.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_OPERATOR_EXECUTION_SAFETY_STANDARD_FA.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_OPENCODE_EXTERNAL_INTEGRATION_CHECKLIST_FA.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_OPENCODE_ENGINEERING_WORKFLOW_PILOT_FA.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_NEXT_EXECUTION_ROADMAP_FA.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_02_FA.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_01_FA.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_SIX_STAGE_BUILD_PLAN_FA.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_PRODUCT_CHARTER_FA.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_03_FA.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_OWNER_APPROVAL_FA.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\TECHNICAL_DECISION_AUTHORITY_AND_EVIDENCE_GOVERNANCE.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SOURCE_RECONCILIATION_REPORT.md

**Tool: glob**

**Input:**
```json
{
  "pattern": "docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-15/*.md"
}
```

C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-15\session-69d89056-d6a6-4a46-b72f-d7024be1722c.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-15\session-1e233303-bf6c-4529-8bf1-bdda2a00e270.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-15\session-0858d03e-9ce1-4562-b051-d93e0bbe762b.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-15\Readme.md

---

## Assistant

_Thinking:_

Let me read the primary report and previous plan. They may be large. Let me check sizes by reading.

Let me read the primary report first.

Now let me read the primary report and the previous plan.



**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER\\SESSION_ARCHIVE\\2026-12-15\\session-69d89056-d6a6-4a46-b72f-d7024be1722c.md"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-15\session-69d89056-d6a6-4a46-b72f-d7024be1722c.md, lines 1-858
1: # Revision 9.3 read-only plan
2: 
3: **Session ID:** ses_d8743e800ffeFmFDCmRdawl8q6
4: **Created:** 12/15/2026, 11:35:22 AM
5: **Updated:** 12/15/2026, 11:38:39 AM
6: 
7: ---
8: 
9: ## User
10: 
11: QUANTFORGE — REVISION 9.3
12: MODE: STRICT READ-ONLY
13: AGENT: qf-planner
14: 
15: PRIMARY REPORT:
16: docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-15/session-0858d03e-9ce1-4562-b051-d93e0bbe762b.md
17: 
18: CURRENT DEVELOPMENT HEAD:
19: 750ff693d5731491efe146463a187ca212a81250
20: 
21: CURRENT MAIN:
22: 2cfe5ce1151132b0f4874fb70b87c3206d8543ca
23: 
24: ALICE REVIEW — MANDATORY CORRECTIONS
25: 
26: F-37 — ResumeThread failure:
27: Inspect Qt 6.12 Windows implementation:
28: qthread_win.cpp lines 389–481.
29: 
30: Account for both:
31: - CreateThread failure: state returns to NotStarted.
32: - ResumeThread failure: Warning is emitted but state may remain Running.
33: 
34: A Running state alone does not prove that the native thread
35: has resumed or entered run().
36: 
37: Define an independent worker-entry confirmation mechanism.
38: Define a safe late-start cancellation barrier so that a thread
39: resuming after failure settlement cannot invoke the callable.
40: 
41: Add a deterministic test simulating:
42: isRunning() == True
43: worker entry not observed
44: no started/finished completion
45: and prove that neither execution nor Close Guard can become
46: permanently stranded.
47: 
48: Do not use terminate().
49: Do not infer success from isRunning() alone.
50: 
51: F-38 — QThread completion semantics:
52: Review P3-completed and synchronous C9 invocation.
53: 
54: Distinguish:
55: 1. worker callable returned;
56: 2. QThread entered Finishing;
57: 3. QThread.finished signal emitted;
58: 4. native thread cleanup completed.
59: 
60: Do not claim isFinished() proves all native cleanup completed.
61: Do not release the active-run guard or discard strong references
62: prematurely relative to the accepted M03 lifecycle contract.
63: 
64: Define a safe idempotent finalization sequence.
65: Do not introduce a GUI-blocking unbounded wait.
66: 
67: Add a deterministic test for an isFinished/finished delivery race.
68: 
69: F-39 — Database path TOCTOU:
70: Re-evaluate the statement that passing an already-resolved
71: absolute path guarantees the validated path and opened file
72: are the same object.
73: 
74: A path string does not bind filesystem identity.
75: A directory/reparse-point replacement can occur between
76: validation and sqlite3.connect.
77: 
78: Either:
79: - define a robust path/handle binding mechanism; or
80: - explicitly document the residual threat and its accepted
81:   threat-model boundary.
82: 
83: Remove unsupported "same object by construction" claims.
84: 
85: Add a deterministic path-change test or clearly bounded residual.
86: A skipped real Windows symlink/junction test must never be
87: reported as PASS.
88: 
89: F-40 — Current CI and repository evidence:
90: Update E.5 and G8.
91: 
92: Current Revision 9.2 commit:
93: 750ff693d5731491efe146463a187ca212a81250
94: 
95: Run #235:
96: ID 49490920395
97: Event push
98: FAILURE
99: 38 missing relative targets
100: Validator unit tests SKIPPED
101: 
102: Run #236:
103: ID 49490925207
104: Event pull_request
105: FAILURE
106: 38 missing relative targets
107: Validator unit tests SKIPPED
108: 
109: Record:
110: - PR #2 is OPEN and targets main.
111: - Its current head is 750ff693d5731491efe146463a187ca212a81250.
112: - Main remains 2cfe5ce1151132b0f4874fb70b87c3206d8543ca.
113: - No merge or PR operation is authorized.
114: 
115: Distinguish local untracked root-level session exports from
116: tracked GitHub repository content. Do not attribute CI failures
117: to untracked files absent from the remote tree.
118: 
119: F-41 — AC/test/evidence traceability:
120: Review AC-017 mappings.
121: Only tests that explicitly prove database thread ownership
122: and worker isolation may be mapped as AC-017 evidence.
123: 
124: Review T32f latch-failure coverage.
125: Add a separate P-PRECALL latch-failure case if needed to prove
126: the single-attempt contract on both mutually exclusive paths.
127: 
128: PRESERVE:
129: All F-01 through F-36 decisions.
130: All 22 canonical AC IDs and exact Mission wording.
131: The proposed 27-path matrix.
132: Mission v0.2.0 = PROPOSAL ONLY.
133: Owner approval = NOT GRANTED.
134: Implementation = NOT STARTED.
135: Tests = NOT EXECUTED.
136: qf-implementer = NOT ENABLED.
137: 
138: No file modifications.
139: No tests, builds or migrations.
140: No Git writes, commits, pushes or ref changes.
141: No MCP, plugins or Skills.
142: 
143: Return a complete standalone Revision 9.3 plan
144: in the response only.
145: Keep all statuses evidence-based.
146: Do not claim technical approval.
147: 
148: Final line:
149: READ-ONLY PLAN REVISION 9.3 COMPLETE — AWAITING ALICE REVIEW. 
150: 
151: ---
152: 
153: ## Assistant
154: 
155: _Thinking:_
156: 
157: The user wants me to read the primary report and relevant files, then produce a complete standalone Revision 9.3 plan. Let me start by reading the primary report and the control center docs.
158: 
159: Let me read in parallel.
160: 
161: I'll start by reading the primary report and the control-center anchors.
162: 
163: **Tool: read**
164: 
165: **Input:**
166: ```json
167: {
168:   "path": "docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-15/session-0858d03e-9ce1-4562-b051-d93e0bbe762b.md"
169: }
170: ```
171: 
172: Read file docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-15/session-0858d03e-9ce1-4562-b051-d93e0bbe762b.md, lines 1-831
173: 1: # QuantumForge revision 9.2 plan
174: 2: 
175: 3: **Session ID:** ses_d876037c7ffeEFgPdKJG2T9iJ2
176: 4: **Created:** 12/15/2026, 11:04:27 AM
177: 5: **Updated:** 12/15/2026, 11:08:55 AM
178: 6: 
179: 7: ---
180: 8: 
181: 9: ## User
182: 10: 
183: 11: QUANTFORGE — REVISION 9.2
184: 12: MODE: STRICT READ-ONLY
185: 13: AGENT: qf-planner
186: 14: 
187: 15: PRIMARY REPORT:
188: 16: docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-15/session-1e233303-bf6c-4529-8bf1-bdda2a00e270.md
189: 17: 
190: 18: CURRENT PUBLISHED DEVELOPMENT HEAD:
191: 19: ac8272cd8ca6e8ba5d792a09ecea304c84d429bf
192: 20: 
193: 21: CURRENT MAIN:
194: 22: 2cfe5ce1151132b0f4874fb70b87c3206d8543ca
195: 23: 
196: 24: ALICE REVIEW — MANDATORY CORRECTIONS:
197: 25: 
198: 26: F-31 — QObject.moveToThread():
199: 27: Qt 6.12 QObject::moveToThread() returns bool.
200: 28: A failed move may return False without raising an exception.
201: 29: Define explicit Boolean result handling.
202: 30: A false result must enter deterministic pre-start failure handling.
203: 31: Add a test for False return, not only an injected exception.
204: 32: 
205: 33: F-32 — Silent QThread.start() failure:
206: 34: Qt 6.12 QThread::start() returns void.
207: 35: On Windows, native CreateThread failure can log a warning,
208: 36: set the thread state to NotStarted and return normally.
209: 37: No started or finished signal is guaranteed in this failure path.
210: 38: 
211: 39: Define a postcondition check after normal return from start().
212: 40: Handle the state where:
213: 41: isRunning() == False
214: 42: isFinished() == False
215: 43: 
216: 44: This must not leave the active run or Close Guard locked.
217: 45: Add a deterministic test simulating normal return without
218: 46: a successfully started native thread.
219: 47: Preserve separate handling for actual running and completed threads.
220: 48: 
221: 49: F-33 — SQLite startup order:
222: 50: D11 currently states:
223: 51: resolve path -> open -> pragmas -> enforce L2 -> migrate.
224: 52: 
225: 53: This is inconsistent with D3's prohibition on touching or
226: 54: creating a database before path validation.
227: 55: 
228: 56: Define the exact order:
229: 57: resolve all intended paths;
230: 58: validate L1 and L2;
231: 59: reject forbidden paths;
232: 60: only then create the directory and open SQLite;
233: 61: then apply pragmas and migrations.
234: 62: 
235: 63: No SQLite connection, database creation or WAL/SHM creation
236: 64: may precede successful path validation.
237: 65: 
238: 66: F-34 — File-path and symlink validation:
239: 67: L2 currently checks worktree_root(target_dir) only.
240: 68: Apply the normative check to all resolved paths:
241: 69: target_dir
242: 70: target_file
243: 71: wal_file
244: 72: shm_file
245: 73: 
246: 74: Add negative tests for a database-file or sidecar symlink
247: 75: that resolves into a Git worktree while target_dir itself
248: 76: resolves outside it.
249: 77: Filesystem-resolution errors must fail closed.
250: 78: 
251: 79: F-35 — Entry latch:
252: 80: C3.1 requires exactly one latch set operation.
253: 81: It also lists entry_latch.set() raising as a pre-callable
254: 82: exception, followed by another set attempt on P-PRECALL.
255: 83: 
256: 84: Resolve this contradiction.
257: 85: A failed first set must not silently cause a second set
258: 86: while still claiming an exactly-once contract.
259: 87: Define the resulting latch state and outcome.
260: 88: 
261: 89: F-36 — AC/test traceability:
262: 90: T33d tests a thread.start() launch-failure scenario.
263: 91: It is not a startup recovery test for stale persisted rows.
264: 92: Remove the incorrect AC-013 mapping.
265: 93: Keep AC-013 mapped to actual startup recovery tests.
266: 94: 
267: 95: CI STATUS UPDATE:
268: 96: Current Revision 9.1 commit:
269: 97: ac8272cd8ca6e8ba5d792a09ecea304c84d429bf
270: 98: 
271: 99: Run #233:
272: 100: ID 49484777209
273: 101: Event push
274: 102: FAILURE — repository-quality
275: 103: 38 missing relative targets
276: 104: Validator unit tests SKIPPED
277: 105: 
278: 106: Run #234:
279: 107: ID 49484783509
280: 108: Event pull_request
281: 109: FAILURE — repository-quality
282: 110: 38 missing relative targets
283: 111: Validator unit tests SKIPPED
284: 112: 
285: 113: Update E.5 and G8 with these current runs.
286: 114: Keep this separate from M04 implementation status.
287: 115: 
288: 116: PRESERVE:
289: 117: All F-01 through F-30 decisions and traceability.
290: 118: All 22 canonical AC IDs and exact Mission wording.
291: 119: The proposed 27-path matrix.
292: 120: Mission v0.2.0 = PROPOSAL ONLY.
293: 121: Owner approval = NOT GRANTED.
294: 122: Implementation = NOT STARTED.
295: 123: Tests = NOT EXECUTED.
296: 124: qf-implementer = NOT ENABLED.
297: 125: 
298: 126: Do not modify any file.
299: 127: Do not run tests or builds.
300: 128: Do not perform migrations.
301: 129: Do not write to Git.
302: 130: Do not commit, push or modify refs.
303: 131: Do not use MCP, plugins or Skills.
304: 132: 
305: 133: Produce a complete standalone Revision 9.2 review plan
306: 134: in the response only.
307: 135: Keep all findings traceable and explicitly classify them.
308: 136: Do not claim technical approval.
309: 137: 
310: 138: Final line:
311: 139: READ-ONLY PLAN REVISION 9.2 COMPLETE — AWAITING ALICE REVIEW. 
312: 140: 
313: 141: ---
314: 142: 
315: 143: ## Assistant
316: 144: 
317: 145: _Thinking:_
318: 146: 
319: 147: The user wants me to produce a Revision 9.2 review plan. I need to read repository files to ground this. Let me start by reading the primary report and relevant control center docs.
320: 148: 
321: 149: Let me do parallel reads.
322: 150: 
323: 151: First, let me find the files.
324: 152: 
325: 153: I'll ground this revision in the actual repository state before drafting anything.
326: 154: 
327: 155: **Tool: glob**
328: 156: 
329: 157: **Input:**
330: 158: ```json
331: 159: {
332: 160:   "pattern": "docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-15/*.md"
333: 161: }
334: 162: ```
335: 163: 
336: 164: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-15\Readme.md
337: 165: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-15\session-1e233303-bf6c-4529-8bf1-bdda2a00e270.md
338: 166: 
339: 167: **Tool: glob**
340: 168: 
341: 169: **Input:**
342: 170: ```json
343: 171: {
344: 172:   "pattern": "docs/00_CONTROL_CENTER/*.md"
345: 173: }
346: 174: ```
347: 175: 
348: 176: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\AUTHORITY_CALENDAR_WORK_PACKAGE_CHECKLIST_FA.md
349: 177: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\ARENA_MISSION_1_BRIEF.md
350: 178: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\AI_TRADING_COMPANY_RESEARCH_AND_ARCHITECTURE.md
351: 179: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\AI_START_HERE_AND_OPERATING_PROTOCOL_FA.md
352: 180: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QF-OPENCODE-ENGINEERING-EFFICIENCY-BACKLOG.md
353: 181: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\DEVELOPMENT_AND_VALIDATION_GOVERNANCE.md
354: 182: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QF-WB1-M04-EXECUTION-ADDENDUM-001.md
355: 183: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_ARENA_OFFLINE_WORKSPACE_AND_ARTIFACT_EXCHANGE_PROTOCOL_FA.md
356: 184: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_ARENA_THREE_SESSION_BUILD_PROGRAM_FA.md
357: 185: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_CISD_CURRENT_SESSION_HANDOFF_FA.md
358: 186: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_CISD_ENGINEERING_ARCHITECTURE_AND_ROADMAP_FA.md
359: 187: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_CISD_HISTORICAL_CONVERSATION_RECOVERY_FA.md
360: 188: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_MASTER_EXECUTION_ROADMAP_2026-12-15.md
361: 189: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_LOCAL_AGENT_RUNTIME_AND_ZERO_COST_POLICY_FA.md
362: 190: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_FILE_CATALOG_AND_SYSTEM_MAP_FA.md
363: 191: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_DECISION_REGISTER_FA.md
364: 192: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_COMPANY_OPERATING_MODEL_AND_LOCAL_EVIDENCE_PIPELINE_FA.md
365: 193: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_CISD_SESSION_HANDOFF_LOG_FA.md
366: 194: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_CISD_PROJECT_KNOWLEDGE_INDEX_FA.md
367: 195: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_OPERATOR_EXECUTION_SAFETY_STANDARD_FA.md
368: 196: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_OPENCODE_EXTERNAL_INTEGRATION_CHECKLIST_FA.md
369: 197: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_OPENCODE_ENGINEERING_WORKFLOW_PILOT_FA.md
370: 198: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_NEXT_EXECUTION_ROADMAP_FA.md
371: 199: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_REPOSITORY_HYGIENE_STANDARD_FA.md
372: 200: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_PRODUCT_MASTER_SPECIFICATION_FA.md
373: 201: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_SYSTEM_ARCHITECTURE_FA.md
374: 202: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_PRODUCT_CHARTER_FA.md
375: 203: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_SIX_STAGE_BUILD_PLAN_FA.md
376: 204: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_01_FA.md
377: 205: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_02_FA.md
378: 206: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\TECHNICAL_DECISION_AUTHORITY_AND_EVIDENCE_GOVERNANCE.md
379: 207: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SOURCE_RECONCILIATION_REPORT.md
380: 208: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md
381: 209: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_03_FA.md
382: 210: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_OWNER_APPROVAL_FA.md
383: 211: 
384: 212: ---
385: 213: 
386: 214: ## Assistant
387: 215: 
388: 216: _Thinking:_
389: 217: 
390: 218: Let me read the primary report. It might be large. Let me check its size first by reading with limit.
391: 219: 
392: 220: **Tool: read**
393: 221: 
394: 222: **Input:**
395: 223: ```json
396: 224: {
397: 225:   "path": "docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-15/session-1e233303-bf6c-4529-8bf1-bdda2a00e270.md",
398: 226:   "limit": 200
399: 227: }
400: 228: ```
401: 229: 
402: 230: Read file docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-15/session-1e233303-bf6c-4529-8bf1-bdda2a00e270.md, lines 1-200
403: 231: 1: # QuantForge Revision 9.1 report
404: 232: 2: 
405: 233: 3: **Session ID:** ses_d87843214ffejEfVI0u9DzRJlq
406: 234: 4: **Created:** 12/15/2026, 10:25:09 AM
407: 235: 5: **Updated:** 12/15/2026, 10:30:25 AM
408: 236: 6: 
409: 237: 7: ---
410: 238: 8: 
411: 239: 9: ## User
412: 240: 10: 
413: 241: 11: QUANTFORGE — REVISION 9.1
414: 242: 12: MODE: STRICT READ-ONLY
415: 243: 13: AGENT: qf-planner
416: 244: 14: 
417: 245: 15: Primary report:
418: 246: 16: docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-11/session-dcfaeca0-9bc0-4259-9fa7-eda94000f716.md
419: 247: 17: 
420: 248: 18: Independent review:
421: 249: 19: docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-11/session-3f0afeac-8c2b-4bd4-99bd-cf468bc219cf.md
422: 250: 20: 
423: 251: 21: Current branch checkpoint:
424: 252: 22: 42c371f6bf0ce7810e53f6c7378150624375df0e
425: 253: 23: 
426: 254: 24: MANDATORY CORRECTIONS:
427: 255: 25: 
428: 256: 26: 1. F-28:
429: 257: 27:    Explicitly define entry_latch.set() placement.
430: 258: 28:    Define the exact relationship between started signal, callable entry,
431: 259: 29:    GUI state transition, T10 and pre-callable exceptions.
432: 260: 30:    Add a concurrent GUI/signal test.
433: 261: 31: 
434: 262: 32: 2. F-29:
435: 263: 33:    Correct the repository-root calculation in D3.
436: 264: 34:    Path(__file__).resolve().parents[2] resolves to src/,
437: 265: 35:    not the repository root, for the current src-layout path.
438: 266: 36:    Define a reliable root identification contract.
439: 267: 37:    Add a negative test for a DB target under repository-root/data,
440: 268: 38:    outside src/.
441: 269: 39: 
442: 270: 40: 3. F-30:
443: 271: 41:    Split deterministic pre-start failures from ambiguous start() failure.
444: 272: 42:    moveToThread/connect failure before start() must not await a
445: 273: 43:    QThread.finished signal that cannot occur.
446: 274: 44:    Define safe reference cleanup and legal PREPARED settlement.
447: 275: 45:    Preserve fail-closed handling for an actual ambiguous start() call.
448: 276: 46: 
449: 277: 47: 4. Preserve all resolved F-01 through F-27 decisions.
450: 278: 48:    Do not silently drop any finding.
451: 279: 49:    Mark each finding RESOLVED, PARTIALLY RESOLVED or OPEN.
452: 280: 50: 
453: 281: 51: 5. AC matrix:
454: 282: 52:    Preserve all 22 canonical AC IDs and exact Mission wording.
455: 283: 53:    Keep exact mapping to tests, paths and evidence artifacts.
456: 284: 54: 
457: 285: 55: 6. CI:
458: 286: 56:    Add current Run #229:
459: 287: 57:    ID 49480632502
460: 288: 58:    HEAD 42c371f6bf0ce7810e53f6c7378150624375df0e
461: 289: 59:    FAILURE — repository-quality.
462: 290: 60:    38 missing relative targets; 9 older occurrences and 29
463: 291: 61:    newly introduced by the Revision 9 archive.
464: 292: 62:    Validator unit tests were skipped.
465: 293: 63:    Do not call this an M04 implementation failure.
466: 294: 64:    Keep repository-quality repair as a separate task.
467: 295: 65: 
468: 296: 66: 7. Preserve:
469: 297: 67:    Mission v0.2.0 = PROPOSAL ONLY.
470: 298: 68:    Owner approval = NOT GRANTED.
471: 299: 69:    Implementation = NOT STARTED.
472: 300: 70:    Tests = NOT EXECUTED.
473: 301: 71:    qf-implementer = NOT ENABLED.
474: 302: 72: 
475: 303: 73: No file modifications, no tests, no builds, no migrations,
476: 304: 74: no Git writes, no commits, no pushes, no MCP/plugins.
477: 305: 75: 
478: 306: 76: Produce one complete standalone Revision 9.1 report
479: 307: 77: in a NEW archive with a new UUID.
480: 308: 78: Do not overwrite any previous archive.
481: 309: 79: 
482: 310: 80: Final line:
483: 311: 81: READ-ONLY PLAN REVISION 9.1 COMPLETE — AWAITING ALICE REVIEW. 
484: 312: 82: 
485: 313: 83: ---
486: 314: 84: 
487: 315: 85: ## Assistant
488: 316: 86: 
489: 317: 87: _Thinking:_
490: 318: 88: 
491: 319: 89: The user wants me to produce a complete standalone Revision 9.1 report in a NEW archive with a new UUID. But I'm a read-only planner — I cannot write files. So "produce a report in a new archive" — I must clarify: I can only output the report in my response; writing the archive requires an edit-capable agent. Let me be careful: my operating boundary says do not modify/create files. So I should produce the report text in the response and state that the archive file creation requires an edit-capable interface.
492: 320: 90: 
493: 321: 91: Now I need to actually inspect the repository to ground the report in evidence. Let me read the primary report and independent review, and check the current state.
494: 322: 92: 
495: 323: 93: Let me start by exploring the docs structure.
496: 324: 94: 
497: 325: 95: I should verify the checkpoint 42c371f6 — but I have no shell, so I cannot run git. I can't verify HEAD via git. I can only note it as REPORTED.
498: 326: 96: 
499: 327: 97: Let me read files.
500: 328: 98: 
501: 329: 99: I'll begin by inspecting the referenced archives and repository state before drafting anything.
502: 330: 100: 
503: 331: 101: 
504: 332: 102: 
505: 333: 103: **Tool: glob**
506: 334: 104: 
507: 335: 105: **Input:**
508: 336: 106: ```json
509: 337: 107: {
510: 338: 108:   "pattern": "docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-11/*.md"
511: 339: 109: }
512: 340: 110: ```
513: 341: 111: 
514: 342: 112: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-dcfaeca0-9bc0-4259-9fa7-eda94000f716.md
515: 343: 113: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-dcc697a4-0bef-42fc-8abb-e5cbeffae7b9.md
516: 344: 114: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-d67bdc39-913a-4c6f-8169-7b209321d236.md
517: 345: 115: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-b02b20cf-59cd-4c37-8d8a-6203e763d139.md
518: 346: 116: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-77b59800-e549-4bc9-bd67-2f1313acdd69.md
519: 347: 117: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-5858aa06-0169-49d5-9103-44b83cc28a00.md
520: 348: 118: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-5442f41c-8ce6-4510-b636-76bae7bd6c0a.md
521: 349: 119: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-3f0afeac-8c2b-4bd4-99bd-cf468bc219cf.md
522: 350: 120: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-29788f6a-2f8b-4b26-a6de-5e34e6fc4986.md
523: 351: 121: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-1c798639-6162-40ce-b5ca-2dca1e8fa38b.md
524: 352: 122: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-1627df88-35d1-40b7-88ae-8db7b5aa6880.md
525: 353: 123: 
526: 354: 124: **Tool: glob**
527: 355: 125: 
528: 356: 126: **Input:**
529: 357: 127: ```json
530: 358: 128: {
531: 359: 129:   "pattern": "docs/00_CONTROL_CENTER/*.md"
532: 360: 130: }
533: 361: 131: ```
534: 362: 132: 
535: 363: 133: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\DEVELOPMENT_AND_VALIDATION_GOVERNANCE.md
536: 364: 134: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\AUTHORITY_CALENDAR_WORK_PACKAGE_CHECKLIST_FA.md
537: 365: 135: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\ARENA_MISSION_1_BRIEF.md
538: 366: 136: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\AI_TRADING_COMPANY_RESEARCH_AND_ARCHITECTURE.md
539: 367: 137: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\AI_START_HERE_AND_OPERATING_PROTOCOL_FA.md
540: 368: 138: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_ARENA_OFFLINE_WORKSPACE_AND_ARTIFACT_EXCHANGE_PROTOCOL_FA.md
541: 369: 139: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QF-WB1-M04-EXECUTION-ADDENDUM-001.md
542: 370: 140: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QF-OPENCODE-ENGINEERING-EFFICIENCY-BACKLOG.md
543: 371: 141: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_ARENA_THREE_SESSION_BUILD_PROGRAM_FA.md
544: 372: 142: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_CISD_CURRENT_SESSION_HANDOFF_FA.md
545: 373: 143: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\TECHNICAL_DECISION_AUTHORITY_AND_EVIDENCE_GOVERNANCE.md
546: 374: 144: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SOURCE_RECONCILIATION_REPORT.md
547: 375: 145: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_PRODUCT_MASTER_SPECIFICATION_FA.md
548: 376: 146: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_CISD_PROJECT_KNOWLEDGE_INDEX_FA.md
549: 377: 147: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_CISD_HISTORICAL_CONVERSATION_RECOVERY_FA.md
550: 378: 148: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_OPERATOR_EXECUTION_SAFETY_STANDARD_FA.md
551: 379: 149: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_CISD_ENGINEERING_ARCHITECTURE_AND_ROADMAP_FA.md
552: 380: 150: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_OPENCODE_EXTERNAL_INTEGRATION_CHECKLIST_FA.md
553: 381: 151: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_OPENCODE_ENGINEERING_WORKFLOW_PILOT_FA.md
554: 382: 152: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_NEXT_EXECUTION_ROADMAP_FA.md
555: 383: 153: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_MASTER_EXECUTION_ROADMAP_2026-12-15.md
556: 384: 154: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_01_FA.md
557: 385: 155: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_LOCAL_AGENT_RUNTIME_AND_ZERO_COST_POLICY_FA.md
558: 386: 156: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_SIX_STAGE_BUILD_PLAN_FA.md
559: 387: 157: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_FILE_CATALOG_AND_SYSTEM_MAP_FA.md
560: 388: 158: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_PRODUCT_CHARTER_FA.md
561: 389: 159: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_DECISION_REGISTER_FA.md
562: 390: 160: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_SYSTEM_ARCHITECTURE_FA.md
563: 391: 161: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_REPOSITORY_HYGIENE_STANDARD_FA.md
564: 392: 162: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_03_FA.md
565: 393: 163: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md
566: 394: 164: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_CISD_SESSION_HANDOFF_LOG_FA.md
567: 395: 165: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_OWNER_APPROVAL_FA.md
568: 396: 166: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_02_FA.md
569: 397: 167: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_COMPANY_OPERATING_MODEL_AND_LOCAL_EVIDENCE_PIPELINE_FA.md
570: 398: 168: 
571: 399: 169: ---
572: 400: 170: 
573: 401: 171: ## Assistant
574: 402: 172: 
575: 403: 173: _Thinking:_
576: 404: 174: 
577: 405: 175: Now read the primary report and independent review. These may be long. Let me check sizes by reading with limits.
578: 406: 176: 
579: 407: 177: **Tool: read**
580: 408: 178: 
581: 409: 179: **Input:**
582: 410: 180: ```json
583: 411: 181: {
584: 412: 182:   "path": "docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-11/session-dcfaeca0-9bc0-4259-9fa7-eda94000f716.md",
585: 413: 183:   "limit": 200
586: 414: 184: }
587: 415: 185: ```
588: 416: 186: 
589: 417: 187: Read file docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-11/session-dcfaeca0-9bc0-4259-9fa7-eda94000f716.md, lines 1-200
590: 418: 188: 1: # Quantforge WB1-M04 revision 9 plan
591: 419: 189: 2: 
592: 420: 190: 3: **Session ID:** ses_d87a00286ffezvx7f2mMuqJsvD
593: 421: 191: 4: **Created:** 12/15/2026, 9:54:46 AM
594: 422: 192: 5: **Updated:** 12/15/2026, 10:02:16 AM
595: 423: 193: 6: 
596: 424: 194: 7: ---
597: 425: 195: 8: 
598: 426: 196: 9: ## User
599: 427: 197: 10: 
600: 428: 198: 11: QUANTFORGE — WB1-M04 REVISION 9
601: 429: 199: 12: MODE: STRICT READ-ONLY
602: 430: 200: 13: AGENT: qf-planner
603: 431: [Output truncated. Continue reading with offset: 201]
604: 432: 
605: 433: ---
606: 434: 
607: 435: ## Assistant
608: 436: 
609: 437: _Thinking:_
610: 438: 
611: 439: The primary report is a session log of the previous revision. It's likely very long. I need to find the actual content of Revision 9.1 plan — i.e., the report produced. Let me search for key markers like "F-30", "D11", "T33d", "AC-013", "E.5", "G8", "27-path", "Mission v0.2.0".
612: 440: 
613: 441: Since I don't have grep tool, I need to read the file in chunks. Let me check the file length. Reading up to 2000 lines default. Let me read with offset 200, limit 2000 to see total.
614: 442: 
615: 443: Actually, the read tool caps at 2000 lines. Let me read progressively but efficiently. First, let me determine the file size. I'll read offset 200 limit 2000.
616: 444: 
617: 445: **Tool: read**
618: 446: 
619: 447: **Input:**
620: 448: ```json
621: 449: {
622: 450:   "path": "docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-15/session-1e233303-bf6c-4529-8bf1-bdda2a00e270.md",
623: 451:   "offset": 200,
624: 452:   "limit": 400
625: 453: }
626: 454: ```
627: 455: 
628: 456: Read file docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-15/session-1e233303-bf6c-4529-8bf1-bdda2a00e270.md, lines 200-599
629: 457: 200: 13: AGENT: qf-planner
630: 458: 201: 14: 
631: 459: 202: 15: Primary inputs:
632: 460: 203: 16: 1. Revision 8 plan:
633: 461: 204: 17: docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-11/session-5442f41c-8ce6-4510-b636-76bae7bd6c0a.md
634: 462: 205: 18: 
635: 463: 206: 19: 2. Independent review:
636: 464: 207: 20: docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-11/session-3f0afeac-8c2b-4bd4-99bd-cf468bc219cf.md
637: 465: 208: 21: 
638: 466: 209: 22: 3. Canonical Mission v0.1.0
639: 467: 210: 23: 4. Owner Approval Record v1.2.0
640: 468: 211: 24: 5. Execution Addendum v1.0.2
641: 469: 212: 25: 6. Current source and tests at freshly verified HEAD
642: 470: 213: 26: 
643: 471: 214: 27: OBJECTIVE:
644: 472: 215: 28: Prepare Revision 9 and a Mission v0.2.0 proposal.
645: 473: 216: 29: No implementation.
646: 474: 217: 30: 
647: 475: 218: 31: MANDATORY:
648: 476: 219: 32: 
649: 477: 220: 33: A. Resolve every finding F-01 through F-27.
650: 478: 221: 34: Create a traceability table:
651: 479: 222: 35: Finding → Root cause → Correction → Exact path → AC → Test → Evidence.
652: 480: 223: 36: 
653: 481: 224: 37: B. Mission v0.2.0 proposal:
654: 482: 225: 38: - Add test_job_center_page.py to MODIFY.
655: 483: 226: 39: - Correct persistent-history notice and tooltip.
656: 484: 227: 40: - Preserve all existing M03 lifecycle behavior.
657: 485: 228: 41: - Keep dependencies and schema scope unchanged unless a blocker proves otherwise.
658: 486: 229: 42: - Identify all governance records needing a version update.
659: 487: 230: 43: - Do not claim Owner approval.
660: 488: 231: 44: 
661: 489: 232: 45: C. Worker and Qt:
662: 490: 233: 46: - No return in finally.
663: 491: 234: 47: - Explicit exception/outcome contract.
664: 492: 235: 48: - Retain worker.moveToThread(thread).
665: 493: 236: 49: - Mailbox publication before completion signals.
666: 494: 237: 50: - Crossed signals must apply the mailbox's actual outcome.
667: 495: 238: 51: - Apply before consume; retain/requeue on failure.
668: 496: 239: 52: - Exact lifecycle cleanup ordering.
669: 497: 240: 53: - No timer-based outcome discard.
670: 498: 241: 54: - Deterministic gated-worker cleanup test.
671: 499: 242: 55: - Never-started wait()/isFinished() negative test.
672: 500: 243: 56: - Explicit no-event-loop contract if custom QThread.run is retained.
673: 501: 244: 57: 
674: 502: 245: 58: D. Persistence:
675: 503: 246: 59: - Explicit optional injection/test seam.
676: 504: 247: 60: - No production memory-only fallback.
677: 505: 248: 61: - Explicit NOT SAVED state tracking.
678: 506: 249: 62: - Distinct StorageHealth type.
679: 507: 250: 63: - Exact DB path canonicalization and worktree exclusion.
680: 508: 251: 64: - Complete schema-v1 DDL and constraints.
681: 509: 252: 65: - Versioned serializer and allowlisted audit payload contracts.
682: 510: 253: 66: - Atomic settings/audit and Job/audit transactions.
683: 511: 254: 67: - Exact BLOCKED event mapping.
684: 512: 255: 68: - Recovery transaction order.
685: 513: 256: 69: - Invalid saved navigation ID fallback.
686: 514: 257: 70: 
687: 515: 258: 71: E. Acceptance and evidence:
688: 516: 259: 72: - All 22 ACs preserved.
689: 517: 260: 73: - Exact AC-to-test-to-path-to-evidence matrix.
690: 518: 261: 74: - Full eight-step Mission Windows GUI demonstration.
691: 519: 262: 75: - Exact evidence artifact list.
692: 520: 263: 76: - Current CI debt with exact run IDs, source SHAs and broken-link source lines.
693: 521: 264: 77: - Fresh source pin and baseline required before any implementation.
694: 522: 265: 78: 
695: 523: 266: 79: F. Final disposition:
696: 524: 267: 80: - Mission v0.2.0: PROPOSAL ONLY.
697: 525: 268: 81: - Owner approval: NOT GRANTED by planner.
698: 526: 269: 82: - Implementation: NOT STARTED.
699: 527: 270: 83: - Tests: NOT EXECUTED.
700: 528: 271: 84: - qf-implementer: NOT ENABLED.
701: 529: 272: 85: - No repository writes, commits or Git changes.
702: 530: 273: 86: 
703: 531: 274: 87: Produce a complete standalone Revision 9 report in manageable parts.
704: 532: 275: 88: Do not overwrite earlier archives.
705: 533: 276: 89: Do not modify canonical Mission or governance documents.
706: 534: 277: 90: End with:
707: 535: 278: 91: READ-ONLY PLAN REVISION 9 COMPLETE — AWAITING ALICE REVIEW. 
708: 536: 279: 92: 
709: 537: 280: 93: ---
710: 538: 281: 94: 
711: 539: 282: 95: ## Assistant
712: 540: 283: 96: 
713: 541: 284: 97: I'll begin by reading the primary inputs in the required order. Let me start with the governance and control-center documents.
714: 542: 285: 98: 
715: 543: 286: 99: 
716: 544: 287: 100: 
717: 545: 288: 101: **Tool: read**
718: 546: 289: 102: 
719: 547: 290: 103: **Input:**
720: 548: 291: 104: ```json
721: 549: 292: 105: {
722: 550: 293: 106:   "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER"
723: 551: 294: 107: }
724: 552: 295: 108: ```
725: 553: 296: 109: 
726: 554: 297: 110: Read directory C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER, entries 1-37
727: 555: 298: 111: SESSION_ARCHIVE\
728: 556: 299: 112: AI_START_HERE_AND_OPERATING_PROTOCOL_FA.md
729: 557: 300: 113: AI_TRADING_COMPANY_RESEARCH_AND_ARCHITECTURE.md
730: 558: 301: 114: ARENA_MISSION_1_BRIEF.md
731: 559: 302: 115: AUTHORITY_CALENDAR_WORK_PACKAGE_CHECKLIST_FA.md
732: 560: 303: 116: DEVELOPMENT_AND_VALIDATION_GOVERNANCE.md
733: 561: 304: 117: PROJECT_PROGRESS_MODEL.json
734: 562: 305: 118: QF-OPENCODE-ENGINEERING-EFFICIENCY-BACKLOG.md
735: 563: 306: 119: QF-WB1-M04-EXECUTION-ADDENDUM-001.md
736: 564: 307: 120: QUANTFORGE_ARENA_OFFLINE_WORKSPACE_AND_ARTIFACT_EXCHANGE_PROTOCOL_FA.md
737: 565: 308: 121: QUANTFORGE_ARENA_THREE_SESSION_BUILD_PROGRAM_FA.md
738: 566: 309: 122: QUANTFORGE_CISD_CURRENT_SESSION_HANDOFF_FA.md
739: 567: 310: 123: QUANTFORGE_CISD_ENGINEERING_ARCHITECTURE_AND_ROADMAP_FA.md
740: 568: 311: 124: QUANTFORGE_CISD_HISTORICAL_CONVERSATION_RECOVERY_FA.md
741: 569: 312: 125: QUANTFORGE_CISD_PROJECT_KNOWLEDGE_INDEX_FA.md
742: 570: 313: 126: QUANTFORGE_CISD_SESSION_HANDOFF_LOG_FA.md
743: 571: 314: 127: QUANTFORGE_COMPANY_OPERATING_MODEL_AND_LOCAL_EVIDENCE_PIPELINE_FA.md
744: 572: 315: 128: QUANTFORGE_DECISION_REGISTER_FA.md
745: 573: 316: 129: QUANTFORGE_FILE_CATALOG_AND_SYSTEM_MAP_FA.md
746: 574: 317: 130: QUANTFORGE_LOCAL_AGENT_RUNTIME_AND_ZERO_COST_POLICY_FA.md
747: 575: 318: 131: QUANTFORGE_MASTER_EXECUTION_ROADMAP_2026-12-15.md
748: 576: 319: 132: QUANTFORGE_NEXT_EXECUTION_ROADMAP_FA.md
749: 577: 320: 133: QUANTFORGE_OPENCODE_ENGINEERING_WORKFLOW_PILOT_FA.md
750: 578: 321: 134: QUANTFORGE_OPENCODE_EXTERNAL_INTEGRATION_CHECKLIST_FA.md
751: 579: 322: 135: QUANTFORGE_OPERATOR_EXECUTION_SAFETY_STANDARD_FA.md
752: 580: 323: 136: QUANTFORGE_PRODUCT_MASTER_SPECIFICATION_FA.md
753: 581: 324: 137: QUANTFORGE_REPOSITORY_HYGIENE_STANDARD_FA.md
754: 582: 325: 138: QUANTFORGE_SYSTEM_ARCHITECTURE_FA.md
755: 583: 326: 139: QUANTFORGE_WORKBENCH_PRODUCT_CHARTER_FA.md
756: 584: 327: 140: QUANTFORGE_WORKBENCH_SIX_STAGE_BUILD_PLAN_FA.md
757: 585: 328: 141: QUANTFORGE_WORKBENCH_STAGE_1_MISSION_01_FA.md
758: 586: 329: 142: QUANTFORGE_WORKBENCH_STAGE_1_MISSION_02_FA.md
759: 587: 330: 143: QUANTFORGE_WORKBENCH_STAGE_1_MISSION_03_FA.md
760: 588: 331: 144: QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md
761: 589: 332: 145: QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_OWNER_APPROVAL_FA.md
762: 590: 333: 146: SOURCE_RECONCILIATION_REPORT.md
763: 591: 334: 147: TECHNICAL_DECISION_AUTHORITY_AND_EVIDENCE_GOVERNANCE.md
764: 592: 335: 148: 
765: 593: 336: 149: **Tool: glob**
766: 594: 337: 150: 
767: 595: 338: 151: **Input:**
768: 596: 339: 152: ```json
769: 597: 340: 153: {
770: 598: 341: 154:   "pattern": "docs/00_CONTROL_CENTER/**/*.md"
771: 599: 342: 155: }
772: 600: 343: 156: ```
773: 601: 344: 157: 
774: 602: 345: 158: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_CISD_SESSION_HANDOFF_LOG_FA.md
775: 603: 346: 159: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_CISD_PROJECT_KNOWLEDGE_INDEX_FA.md
776: 604: 347: 160: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_CISD_HISTORICAL_CONVERSATION_RECOVERY_FA.md
777: 605: 348: 161: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_CISD_ENGINEERING_ARCHITECTURE_AND_ROADMAP_FA.md
778: 606: 349: 162: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_CISD_CURRENT_SESSION_HANDOFF_FA.md
779: 607: 350: 163: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_ARENA_THREE_SESSION_BUILD_PROGRAM_FA.md
780: 608: 351: 164: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_ARENA_OFFLINE_WORKSPACE_AND_ARTIFACT_EXCHANGE_PROTOCOL_FA.md
781: 609: 352: 165: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QF-WB1-M04-EXECUTION-ADDENDUM-001.md
782: 610: 353: 166: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QF-OPENCODE-ENGINEERING-EFFICIENCY-BACKLOG.md
783: 611: 354: 167: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\DEVELOPMENT_AND_VALIDATION_GOVERNANCE.md
784: 612: 355: 168: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\AUTHORITY_CALENDAR_WORK_PACKAGE_CHECKLIST_FA.md
785: 613: 356: 169: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\ARENA_MISSION_1_BRIEF.md
786: 614: 357: 170: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\AI_TRADING_COMPANY_RESEARCH_AND_ARCHITECTURE.md
787: 615: 358: 171: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\AI_START_HERE_AND_OPERATING_PROTOCOL_FA.md
788: 616: 359: 172: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_OPERATOR_EXECUTION_SAFETY_STANDARD_FA.md
789: 617: 360: 173: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_OPENCODE_EXTERNAL_INTEGRATION_CHECKLIST_FA.md
790: 618: 361: 174: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_OPENCODE_ENGINEERING_WORKFLOW_PILOT_FA.md
791: 619: 362: 175: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_NEXT_EXECUTION_ROADMAP_FA.md
792: 620: 363: 176: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_MASTER_EXECUTION_ROADMAP_2026-12-15.md
793: 621: 364: 177: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_LOCAL_AGENT_RUNTIME_AND_ZERO_COST_POLICY_FA.md
794: 622: 365: 178: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_FILE_CATALOG_AND_SYSTEM_MAP_FA.md
795: 623: 366: 179: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_DECISION_REGISTER_FA.md
796: 624: 367: 180: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_COMPANY_OPERATING_MODEL_AND_LOCAL_EVIDENCE_PIPELINE_FA.md
797: 625: 368: 181: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_SIX_STAGE_BUILD_PLAN_FA.md
798: 626: 369: 182: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_PRODUCT_CHARTER_FA.md
799: 627: 370: 183: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_SYSTEM_ARCHITECTURE_FA.md
800: 628: 371: 184: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_REPOSITORY_HYGIENE_STANDARD_FA.md
801: 629: 372: 185: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_PRODUCT_MASTER_SPECIFICATION_FA.md
802: 630: 373: 186: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_03_FA.md
803: 631: 374: 187: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_02_FA.md
804: 632: 375: 188: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_01_FA.md
805: 633: 376: 189: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md
806: 634: 377: 190: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_OWNER_APPROVAL_FA.md
807: 635: 378: 191: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\TECHNICAL_DECISION_AUTHORITY_AND_EVIDENCE_GOVERNANCE.md
808: 636: 379: 192: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SOURCE_RECONCILIATION_REPORT.md
809: 637: 380: 193: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-dcc697a4-0bef-42fc-8abb-e5cbeffae7b9.md
810: 638: 381: 194: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-d67bdc39-913a-4c6f-8169-7b209321d236.md
811: 639: 382: 195: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-b02b20cf-59cd-4c37-8d8a-6203e763d139.md
812: 640: 383: 196: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-77b59800-e549-4bc9-bd67-2f1313acdd69.md
813: 641: 384: 197: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-5858aa06-0169-49d5-9103-44b83cc28a00.md
814: 642: 385: 198: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-5442f41c-8ce6-4510-b636-76bae7bd6c0a.md
815: 643: 386: 199: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-3f0afeac-8c2b-4bd4-99bd-cf468bc219cf.md
816: 644: 387: 200: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-29788f6a-2f8b-4b26-a6de-5e34e6fc4986.md
817: 645: 388: [Output truncated. Continue reading with offset: 201]
818: 646: 389: 
819: 647: 390: **Tool: read**
820: 648: 391: 
821: 649: 392: **Input:**
822: 650: 393: ```json
823: 651: 394: {
824: 652: 395:   "path": "docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-11/session-3f0afeac-8c2b-4bd4-99bd-cf468bc219cf.md",
825: 653: 396:   "limit": 200
826: 654: 397: }
827: 655: 398: ```
828: 656: 399: 
829: 657: 400: Read file docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-11/session-3f0afeac-8c2b-4bd4-99bd-cf468bc219cf.md, lines 1-200
830: 658: 401: 1: # WB1-M04 Revision 8 review
831: 659: 402: 2: 
832: 660: 403: 3: **Session ID:** ses_d87add3d2ffeL0UQhFy9yyaCBU
833: 661: 404: 4: **Created:** 12/15/2026, 9:39:41 AM
834: 662: 405: 5: **Updated:** 12/15/2026, 9:46:40 AM
835: 663: 406: 6: 
836: 664: 407: 7: ---
837: 665: 408: 8: 
838: 666: 409: 9: ## User
839: 667: 410: 10: 
840: 668: 411: 11: QUANTFORGE — FRESH SESSION
841: 669: 412: 12: TASK: INDEPENDENT WB1-M04 REVISION 8 REVIEW
842: 670: 413: 13: AGENT: qf-reviewer
843: 671: 414: 14: 
844: 672: 415: 15: STRICT READ-ONLY.
845: 673: 416: 16: This is a new independent review session.
846: 674: 417: 17: 
847: 675: 418: 18: CANONICAL REPOSITORY:
848: 676: 419: 19: tahanazliyan/QUANTFORGE-CISD
849: 677: 420: 20: 
850: 678: 421: 21: BRANCH:
851: 679: 422: 22: assistant/direct-development
852: 680: 423: 23: 
853: 681: 424: 24: PRIMARY REPORT:
854: 682: 425: 25: docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-11/session-5442f41c-8ce6-4510-b636-76bae7bd6c0a.md
855: 683: 426: 26: 
856: 684: 427: 27: CANONICAL REVIEW INPUTS:
857: 685: 428: 28: - docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md
858: 686: 429: 29: - docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_OWNER_APPROVAL_FA.md
[Output truncated. Continue reading with offset: 859]

---

## Assistant

_Thinking:_

This is a session archive that's mostly a log of prior session. I need the actual Revision 9.3 plan content. Let me find where the assistant's final plan starts. The file is 858 lines total (line 858 was the end?). Actually the read says "lines 1-858" and output truncated at 858. Hmm, it says lines 1-858 but content seems truncated at line 858 with "[Output truncated...]". Let me read from offset 859 to continue? Actually the read tool reported "lines 1-858" which suggests the file has 858 lines total? No — it printed "Read file ... lines 1-858" and at the end "[Output truncated. Continue reading with offset: 859]". So there are more lines. Let me continue reading from 859.

Actually the initial read default limit is 2000 lines. It returned lines 1-858 and said continue at 859. That's odd - maybe output char limit. Let me read offset 859.

Actually wait, the header says "lines 1-858" but then output truncated at 859. Possibly the file is longer. Let me read in chunks.

The key content I need: the Revision 9.3 plan's actual decisions (F-01 through F-42, the 27-path matrix, AC IDs, etc.). This is a huge nested session log. Rather than reading all of it, let me focus on the canonical documents which are authoritative: Mission 03, Mission 04, Owner Approval, Addendum, governance docs. And the actual source files: JobController, Worker, QThread, main_window, SQLite.

But the plan needs to preserve F-01 through F-36 decisions and the 27-path matrix. I need to find those. Let me search within the archive for the final plan. Let me continue reading.

Let me read more of the archive to find the R9.3 plan content.

**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER\\SESSION_ARCHIVE\\2026-12-15\\session-69d89056-d6a6-4a46-b72f-d7024be1722c.md",
  "offset": 859,
  "limit": 2000
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-15\session-69d89056-d6a6-4a46-b72f-d7024be1722c.md, lines 859-1412
859: 687: 430: 30: - docs/00_CONTROL_CENTER/QF-WB1-M04-EXECUTION-ADDENDUM-001.md
860: 688: 431: 31: - src/quantforge_workbench/job_controller.py
861: 689: 432: 32: - tests/workbench/test_job_controller.py
862: 690: 433: 33: 
863: 691: 434: 34: OBJECTIVE:
864: 692: 435: 35: Perform an independent adversarial technical review of the completed Revision 8 plan.
865: 693: 436: 36: 
866: 694: 437: 37: MANDATORY REVIEW:
867: 695: 438: 38: 
868: 696: 439: 39: 1. Verify all 22 ACs and Required Evidence against the canonical Mission.
869: 697: 440: 40: 2. Verify exact 26-path allowlist: 20 CREATE + 6 MODIFY.
870: 698: 441: 41: 3. Review B1, T10 and B3 lifecycle/mailbox semantics.
871: 699: 442: 42: 4. Review B2 custom _DiagnosticsThread.run() design.
872: 700: 443: 43: 5. Specifically inspect the proposed try/finally/return pattern.
873: 701: 444: 44:    Determine whether it can suppress exceptions and define a safer
874: 702: 445: 45:    explicit failure/outcome contract.
875: 703: 446: 46: 6. Verify QObject affinity, worker execution context, absence of an
876: 704: 447: 47:    event loop, QThread.finished ordering and worker deleteLater cleanup.
877: 705: 448: 48: 7. Identify whether the R8 pinned source SHA is stale or unverified.
878: 706: 449: 49: 8. Separate verified facts, historical evidence, user-reported claims,
879: 707: 450: 50:    assumptions and unexecuted tests.
880: 708: 451: 51: 9. Identify any conflict with M03 lifecycle behavior or Mission scope.
881: 709: 452: 52: 10. Produce a finding list with severity, evidence, and exact remediation.
882: 710: 453: 53: 
883: 711: 454: 54: STRICT PROHIBITIONS:
884: 712: 455: 55: - No file modifications.
885: 713: 456: 56: - No Shell or Git writes.
886: 714: 457: 57: - No commits, pushes, PRs or merges.
887: 715: 458: 58: - No tests/builds/migrations/GUI execution.
888: 716: 459: 59: - No MCP, plugins, Skills or external integrations.
889: 717: 460: 60: - Do not enable qf-implementer.
890: 718: 461: 61: - Do not authorize implementation.
891: 719: 462: 62: - Do not change Mission, ACs, paths, schema or dependencies.
892: 720: 463: 63: 
893: 721: 464: 64: The final output must state:
894: 722: 465: 65: - Technical review verdict.
895: 723: 466: 66: - All blockers and required corrections.
896: 724: 467: 67: - Whether Alice's independent approval is still required.
897: 725: 468: 68: - Implementation remains NOT STARTED and NOT APPROVED.
898: 726: 469: 69: - qf-implementer remains NOT ENABLED.
899: 727: 470: 70: 
900: 728: 471: 71: This review supplements Alice's authority and does not replace it. 
901: 729: 472: 72: 
902: 730: 473: 73: ---
903: 731: 474: 74: 
904: 732: 475: 75: ## Assistant
905: 733: 476: 76: 
906: 734: 477: 77: I'll begin by reading the canonical review inputs, then trace the revision 8 plan against them.
907: 735: 478: 78: 
908: 736: 479: 79: 
909: 737: 480: 80: 
910: 738: 481: 81: **Tool: read**
911: 739: 482: 82: 
912: 740: 483: 83: **Input:**
913: 741: 484: 84: ```json
914: 742: 485: 85: {
915: 743: 486: 86:   "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER"
916: 744: 487: 87: }
917: 745: 488: 88: ```
918: 746: 489: 89: 
919: 747: 490: 90: Read directory C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER, entries 1-37
920: 748: 491: 91: SESSION_ARCHIVE\
921: 749: 492: 92: AI_START_HERE_AND_OPERATING_PROTOCOL_FA.md
922: 750: 493: 93: AI_TRADING_COMPANY_RESEARCH_AND_ARCHITECTURE.md
923: 751: 494: 94: ARENA_MISSION_1_BRIEF.md
924: 752: 495: 95: AUTHORITY_CALENDAR_WORK_PACKAGE_CHECKLIST_FA.md
925: 753: 496: 96: DEVELOPMENT_AND_VALIDATION_GOVERNANCE.md
926: 754: 497: 97: PROJECT_PROGRESS_MODEL.json
927: 755: 498: 98: QF-OPENCODE-ENGINEERING-EFFICIENCY-BACKLOG.md
928: 756: 499: 99: QF-WB1-M04-EXECUTION-ADDENDUM-001.md
929: 757: 500: 100: QUANTFORGE_ARENA_OFFLINE_WORKSPACE_AND_ARTIFACT_EXCHANGE_PROTOCOL_FA.md
930: 758: 501: 101: QUANTFORGE_ARENA_THREE_SESSION_BUILD_PROGRAM_FA.md
931: 759: 502: 102: QUANTFORGE_CISD_CURRENT_SESSION_HANDOFF_FA.md
932: 760: 503: 103: QUANTFORGE_CISD_ENGINEERING_ARCHITECTURE_AND_ROADMAP_FA.md
933: 761: 504: 104: QUANTFORGE_CISD_HISTORICAL_CONVERSATION_RECOVERY_FA.md
934: 762: 505: 105: QUANTFORGE_CISD_PROJECT_KNOWLEDGE_INDEX_FA.md
935: 763: 506: 106: QUANTFORGE_CISD_SESSION_HANDOFF_LOG_FA.md
936: 764: 507: 107: QUANTFORGE_COMPANY_OPERATING_MODEL_AND_LOCAL_EVIDENCE_PIPELINE_FA.md
937: 765: 508: 108: QUANTFORGE_DECISION_REGISTER_FA.md
938: 766: 509: 109: QUANTFORGE_FILE_CATALOG_AND_SYSTEM_MAP_FA.md
939: 767: 510: 110: QUANTFORGE_LOCAL_AGENT_RUNTIME_AND_ZERO_COST_POLICY_FA.md
940: 768: 511: 111: QUANTFORGE_MASTER_EXECUTION_ROADMAP_2026-12-15.md
941: 769: 512: 112: QUANTFORGE_NEXT_EXECUTION_ROADMAP_FA.md
942: 770: 513: 113: QUANTFORGE_OPENCODE_ENGINEERING_WORKFLOW_PILOT_FA.md
943: 771: 514: 114: QUANTFORGE_OPENCODE_EXTERNAL_INTEGRATION_CHECKLIST_FA.md
944: 772: 515: 115: QUANTFORGE_OPERATOR_EXECUTION_SAFETY_STANDARD_FA.md
945: 773: 516: 116: QUANTFORGE_PRODUCT_MASTER_SPECIFICATION_FA.md
946: 774: 517: 117: QUANTFORGE_REPOSITORY_HYGIENE_STANDARD_FA.md
947: 775: 518: 118: QUANTFORGE_SYSTEM_ARCHITECTURE_FA.md
948: 776: 519: 119: QUANTFORGE_WORKBENCH_PRODUCT_CHARTER_FA.md
949: 777: 520: 120: QUANTFORGE_WORKBENCH_SIX_STAGE_BUILD_PLAN_FA.md
950: 778: 521: 121: QUANTFORGE_WORKBENCH_STAGE_1_MISSION_01_FA.md
951: 779: 522: 122: QUANTFORGE_WORKBENCH_STAGE_1_MISSION_02_FA.md
952: 780: 523: 123: QUANTFORGE_WORKBENCH_STAGE_1_MISSION_03_FA.md
953: 781: 524: 124: QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md
954: 782: 525: 125: QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_OWNER_APPROVAL_FA.md
955: 783: 526: 126: SOURCE_RECONCILIATION_REPORT.md
956: 784: 527: 127: TECHNICAL_DECISION_AUTHORITY_AND_EVIDENCE_GOVERNANCE.md
957: 785: 528: 128: 
958: 786: 529: 129: **Tool: read**
959: 787: 530: 130: 
960: 788: 531: 131: **Input:**
961: 789: 532: 132: ```json
962: 790: 533: 133: {
963: 791: 534: 134:   "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER\\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md"
964: 792: 535: 135: }
965: 793: 536: 136: ```
966: 794: 537: 137: 
967: 795: 538: 138: Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md, lines 1-382
968: 796: 539: 139: 1: # QUANTFORGE Workbench — Stage 1 / Mission 04
969: 797: 540: 140: 2: 
970: 798: 541: 141: 3: - Document ID: QF-WB1-M04-001
971: 799: 542: 142: 4: - Version: 0.1.0
972: 800: 543: 143: 5: - Status: **DRAFT / OWNER REVIEW REQUIRED / NOT APPROVED / NOT DISPATCHED**
973: 801: 544: 144: 6: - Parent program: QF-WB-6-001 v1.0.7 — OWNER APPROVED / ACTIVE
974: 802: 545: 145: 7: - Previous Mission: WB1-M03 — OWNER ACCEPTED / MISSION CLOSED / PAYLOAD INTEGRATED
975: 803: 546: 146: 8: - Technical authority and Mission design: Alice, CTO / Chief Architect
976: 804: 547: 147: 9: - Product Owner and final authority: Taha
977: 805: 548: 148: 10: - Execution producer: Arena Workspace (only after explicit Owner approval; ZIP delivery only)
978: 806: 549: 149: 11: - Repository: `tahanazliyan/QUANTFORGE-CISD`
979: 807: 550: 150: 12: - Routine development branch: `assistant/direct-development`
980: 808: 551: 151: 13: - Draft source baseline reviewed: `5f89e836e881698945eae01a59b33fdc2d4933f8`
981: 809: 552: 152: 14: - Target platform: Windows 10 Pro 22H2 x64; Python `>=3.11,<3.15`; PySide6 `6.12.0` / Qt Widgets
982: 810: 553: 153: 15: - Canonical technical parent: System Architecture v0.4.0 / QF-ARCH-003
983: 811: 554: 154: 16: 
984: 812: 555: 155: 17: > **Approval gate:** This document is a technical proposal for Owner review. It does not authorize Arena dispatch, implementation, database migration, schema changes, local machine modification, release or any trading operation. Before dispatch, the exact current development HEAD must be re-read and pinned; the source baseline above is a draft-review snapshot only.
985: 813: 556: 156: 18: 
986: 814: 557: 157: 19: ---
987: 815: 558: 158: 20: 
988: 816: 559: 159: 21: ## 1. Mission objective
989: 817: 560: 160: 22: 
990: 818: 561: 161: 23: Extend the accepted Workbench Foundation Shell and Job Center with the minimum real local persistence foundation needed by Stage 1:
991: 819: 562: 162: 24: 
992: 820: 563: 163: 25: 1. SQLite-backed operational state and persisted Job history.
993: 821: 564: 164: 26: 2. A fixed, typed and non-sensitive Settings registry with a working Settings dialog.
994: 822: 565: 165: 27: 3. An operational append-only Event/Audit Log with a read-only viewer.
995: 823: 566: 166: 28: 4. Startup recovery for interrupted Job runs.
996: 824: 567: 167: 29: 5. Explicit storage-health and failure behavior that never silently falls back to memory-only operation.
997: 825: 568: 168: 30: 
998: 826: 569: 169: 31: This Mission completes the persistence slice that WB1-M03 deliberately excluded. It must preserve the approved Local-first Modular Monolith and keep SQLite behind Python Core/application interfaces. PySide6 remains presentation only.
999: 827: 570: 170: 32: 
1000: 828: 571: 171: 33: ## 2. Evidence-backed starting point
1001: 829: 572: 172: 34: 
1002: 830: 573: 173: 35: The following facts were independently inspected at the draft source baseline:
1003: 831: 574: 174: 36: 
1004: [Output truncated. Continue reading with offset: 832]
1005: 
1006: **Tool: glob**
1007: 
1008: **Input:**
1009: ```json
1010: {
1011:   "pattern": "docs/00_CONTROL_CENTER/*.md"
1012: }
1013: ```
1014: 
1015: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\AI_TRADING_COMPANY_RESEARCH_AND_ARCHITECTURE.md
1016: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\AI_START_HERE_AND_OPERATING_PROTOCOL_FA.md
1017: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\ARENA_MISSION_1_BRIEF.md
1018: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QF-OPENCODE-ENGINEERING-EFFICIENCY-BACKLOG.md
1019: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\DEVELOPMENT_AND_VALIDATION_GOVERNANCE.md
1020: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\AUTHORITY_CALENDAR_WORK_PACKAGE_CHECKLIST_FA.md
1021: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_ARENA_OFFLINE_WORKSPACE_AND_ARTIFACT_EXCHANGE_PROTOCOL_FA.md
1022: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QF-WB1-M04-EXECUTION-ADDENDUM-001.md
1023: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_ARENA_THREE_SESSION_BUILD_PROGRAM_FA.md
1024: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_CISD_CURRENT_SESSION_HANDOFF_FA.md
1025: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_CISD_ENGINEERING_ARCHITECTURE_AND_ROADMAP_FA.md
1026: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\TECHNICAL_DECISION_AUTHORITY_AND_EVIDENCE_GOVERNANCE.md
1027: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SOURCE_RECONCILIATION_REPORT.md
1028: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_OPENCODE_EXTERNAL_INTEGRATION_CHECKLIST_FA.md
1029: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_OPENCODE_ENGINEERING_WORKFLOW_PILOT_FA.md
1030: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_NEXT_EXECUTION_ROADMAP_FA.md
1031: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_MASTER_EXECUTION_ROADMAP_2026-12-15.md
1032: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_LOCAL_AGENT_RUNTIME_AND_ZERO_COST_POLICY_FA.md
1033: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_FILE_CATALOG_AND_SYSTEM_MAP_FA.md
1034: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_DECISION_REGISTER_FA.md
1035: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_COMPANY_OPERATING_MODEL_AND_LOCAL_EVIDENCE_PIPELINE_FA.md
1036: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_CISD_SESSION_HANDOFF_LOG_FA.md
1037: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_CISD_PROJECT_KNOWLEDGE_INDEX_FA.md
1038: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_CISD_HISTORICAL_CONVERSATION_RECOVERY_FA.md
1039: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_SIX_STAGE_BUILD_PLAN_FA.md
1040: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_PRODUCT_CHARTER_FA.md
1041: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_SYSTEM_ARCHITECTURE_FA.md
1042: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_REPOSITORY_HYGIENE_STANDARD_FA.md
1043: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_PRODUCT_MASTER_SPECIFICATION_FA.md
1044: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_OPERATOR_EXECUTION_SAFETY_STANDARD_FA.md
1045: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_03_FA.md
1046: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_02_FA.md
1047: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_01_FA.md
1048: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md
1049: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_OWNER_APPROVAL_FA.md
1050: 
1051: ---
1052: 
1053: ## Assistant
1054: 
1055: _Thinking:_
1056: 
1057: The primary report (session-0858d03e...) is the Revision 9.2 session log; the assistant produced a plan at the end presumably. Let me read the tail of that file to get the actual Revision 9.2 plan content, which I must preserve (F-01..F-36, 22 ACs, 27-path matrix, D-numbers, T-tests, E.5, G8).
1058: 
1059: Let me read from offset 832 onwards.
1060: 
1061: I have the Revision 9.2 session log. Now let me read its tail, which should contain the actual Revision 9.2 plan I must preserve and amend.
1062: 
1063: **Tool: read**
1064: 
1065: **Input:**
1066: ```json
1067: {
1068:   "path": "docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-15/session-0858d03e-9ce1-4562-b051-d93e0bbe762b.md",
1069:   "offset": 832,
1070:   "limit": 1200
1071: }
1072: ```
1073: 
1074: Read file docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-15/session-0858d03e-9ce1-4562-b051-d93e0bbe762b.md, lines 832-1390
1075: 832: 575: 175: 37: - `src/quantforge_workbench/job_controller.py` owns Job lifecycle transitions and an in-memory history list capped at 50 records.
1076: 833: 576: 176: 38: - `JobController` consumes worker signals on the GUI thread. The diagnostics worker executes the fixed M02 collector and receives no UI object.
1077: 834: 577: 177: 39: - `src/quantforge_workbench/ui/pages/job_center_page.py` explicitly tells the operator that history is session-only and is not persisted.
1078: 835: 578: 178: 40: - `src/quantforge_workbench/app.py` currently assembles the QApplication and main window but has no persistence service composition.
1079: 836: 579: 179: 41: - `pyproject.toml` currently requires only `PySide6==6.12.0` as a runtime dependency. Python's standard-library `sqlite3` module is sufficient; this Mission proposes no new third-party dependency.
1080: 837: 580: 180: 42: - No Workbench SQLite, Settings, operational Event/Audit or Migration implementation exists in the inspected Tree.
1081: 838: 581: 181: 43: - System Architecture §8.5 and QF-ARCH-003 select SQLite for operational state, configuration metadata and Job history; versioned filesystem artifacts remain authoritative for large/immutable evidence.
1082: 839: 582: 182: 44: 
1083: 840: 583: 183: 45: M03's accepted in-memory lifecycle contract remains the behavioral baseline. M04 must not rewrite M03's terminal-state semantics, diagnostics collection or single-worker execution model.
1084: 841: 584: 184: 46: 
1085: 842: 585: 185: 47: ## 3. Proposed architecture
1086: 843: 586: 186: 48: 
1087: 844: 587: 187: 49: ### 3.1 Local database location and ownership
1088: 845: 588: 188: 50: 
1089: 846: 589: 189: 51: - Windows database path: `%LOCALAPPDATA%\QUANTFORGE\Workbench\workbench.sqlite3`.
1090: 847: 590: 190: 52: - The database, WAL and SHM files must remain outside the Git working tree and outside Arena packages.
1091: 848: 591: 191: 53: - The application composition layer creates one SQLite connection on the GUI/application thread. The default SQLite `check_same_thread=True` protection remains enabled.
1092: 849: 592: 192: 54: - All database calls, repository operations, settings writes and audit writes execute on the GUI thread. The diagnostics worker must never receive the SQLite connection, a repository object or any UI/service object.
1093: 850: 593: 193: 55: - Do not store large datasets, market-data files, reports, screenshots or immutable evidence bytes in SQLite. Store only operational relational records and references when a future approved contract requires them.
1094: 851: 594: 194: 56: 
1095: 852: 595: 195: 57: ### 3.2 SQLite connection and migration contract
1096: 853: 596: 196: 58: 
1097: 854: 597: 197: 59: Use the Python standard-library `sqlite3` module only.
1098: 855: 598: 198: 60: 
1099: 856: 599: 199: 61: Required connection settings:
1100: 857: [Output truncated. Continue reading with offset: 600]
1101: 858: 
1102: 859: ---
1103: 860: 
1104: 861: ## Assistant
1105: 862: 
1106: 863: _Thinking:_
1107: 864: 
1108: 865: This is a huge session log. I need the actual Revision 9.1 plan content, which is in the Assistant's output at the end of the file. Rather than reading the whole file, I should jump near the end. Let me find the file length. Let me read a large offset to see the end.
1109: 866: 
1110: 867: Let me try offset 5000.
1111: 868: 
1112: 869: Actually a better approach: the session log includes the full conversation, and the final assistant message will contain the Revision 9.1 plan. I need key details: D3, D11, C3.1, T33d, AC-013, E.5, G8, the 27-path matrix, F-01..F-30. Let me find where the final plan begins.
1113: 870: 
1114: 871: Let me read near the end. I'll guess the file is several thousand lines. Let me try reading offset 3000.
1115: 872: 
1116: 873: **Tool: read**
1117: 874: 
1118: 875: **Input:**
1119: 876: ```json
1120: 877: {
1121: 878:   "limit": 300,
1122: 879:   "offset": 2900,
1123: 880:   "path": "docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-15/session-1e233303-bf6c-4529-8bf1-bdda2a00e270.md"
1124: 881: }
1125: 882: ```
1126: 883: 
1127: 884: Read file docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-15/session-1e233303-bf6c-4529-8bf1-bdda2a00e270.md, lines 2900-3199
1128: 885: 2900: 19442: | 016 | Read-only viewer shows newest 200; cannot edit/delete/export | T16 | `audit_log_dialog.py` | EV-16 |
1129: 886: 2901: 19443: | 017 | DB never runs in the worker thread; workers get no DB/service/UI refs | T17, T29 | `job_controller.py` | EV-17 |
1130: 887: 2902: 19444: | 018 | Startup/Job/settings failures visible and fail-closed; no silent memory fallback | T18 | `app.py`, `workbench_services.py` | EV-18 |
1131: 888: 2903: 19445: | 019 | M01/M02/M03 and the existing suite regression-clean; no semantic drift | T19 | all | EV-19 |
1132: 889: 2904: 19446: | 020 | Runs on the declared baseline and persists a Job across restart | T20 (manual) | `app.py` | EV-20 |
1133: 890: 2905: 19447: | 021 | No new dependency, network/process execution, secret collection, repo write or trading capability | T21 | — | EV-21 |
1134: 891: 2906: 19448: | 022 | Storage status separate from M02 Runtime Health; no capability marked implemented | T22 | `job_center_page.py` | EV-22 |
1135: 892: 2907: 19449: 
1136: 893: 2908: 19450: ### E.2 — 27-path matrix (exact AC/test mapping; structural files carry no AC)
1137: 894: 2909: 19451: 
1138: 895: 2910: 19452: | # | Path | Op | AC / tests |
1139: 896: 2911: 19453: |---|---|---|---|
1140: 897: 2912: 19454: | 1 | `src/quantforge_workbench/application/__init__.py` | C | structural only |
1141: 898: 2913: 19455: | 2 | `src/quantforge_workbench/application/ports.py` | C | 002, 008, 014, 018, 022 — T02, T08, T22 |
1142: 899: 2914: 19456: | 3 | `src/quantforge_workbench/application/settings_service.py` | C | 005, 006, 007, 018 — T05, T06, T07 |
1143: 900: 2915: 19457: | 4 | `src/quantforge_workbench/application/workbench_services.py` | C | 013, 018, 020 — T13, T18 |
1144: 901: 2916: 19458: | 5 | `src/quantforge_workbench/domain/audit_events.py` | C | 014, 015 — T14, T15 |
1145: 902: 2917: 19459: | 6 | `src/quantforge_workbench/domain/settings.py` | C | 005 — T05 |
1146: 903: 2918: 19460: | 7 | `src/quantforge_workbench/infrastructure/__init__.py` | C | structural only |
1147: 904: 2919: 19461: | 8 | `.../infrastructure/sqlite_database.py` | C | 001, 002, 003 — T01, T02, T03 |
1148: 905: 2920: 19462: | 9 | `.../infrastructure/sqlite_migrations.py` | C | 003, 004 — T03, T04 |
1149: 906: 2921: 19463: | 10 | `.../infrastructure/sqlite_job_run_repository.py` | C | 008, 011, 012 — T08, T09, T11, T12 |
1150: 907: 2922: 19464: | 11 | `.../infrastructure/sqlite_settings_repository.py` | C | 005, 006 — T05, T06 |
1151: 908: 2923: 19465: | 12 | `.../infrastructure/sqlite_audit_repository.py` | C | 014, 015, 016 — T14, T15 |
1152: 909: 2924: 19466: | 13 | `src/quantforge_workbench/ui/dialogs/__init__.py` | C | structural only |
1153: 910: 2925: 19467: | 14 | `.../ui/dialogs/settings_dialog.py` | C | 006, 007 — T06, T07 |
1154: 911: 2926: 19468: | 15 | `.../ui/dialogs/audit_log_dialog.py` | C | 016 — T16 |
1155: 912: 2927: 19469: | 16 | `tests/workbench/test_sqlite_database.py` | C | 001–004 — T01–T04 |
1156: 913: 2928: 19470: | 17 | `tests/workbench/test_settings_service.py` | C | 005–007 — T05–T07 |
1157: 914: 2929: 19471: | 18 | `tests/workbench/test_job_run_persistence.py` | C | 008, 009, 011, 012 — T08, T09, T11, T12 |
1158: 915: 2930: 19472: | 19 | `tests/workbench/test_audit_log.py` | C | 014, 015, 016 — T14–T16 |
1159: 916: 2931: 19473: | 20 | `tests/workbench/test_workbench_services.py` | C | 013, 018, 022 — T13, T18, T22 |
1160: 917: 2932: 19474: | 21 | `src/quantforge_workbench/app.py` | M | 018, 020 — T18, T20 |
1161: 918: 2933: 19475: | 22 | `src/quantforge_workbench/job_controller.py` | M | 008, 010, 011, 017, 018 — T10, T11, T23–T30 |
1162: 919: 2934: 19476: | 23 | `src/quantforge_workbench/ui/main_window.py` | M | 006, 007, 016, 022 — T07, T16, T22 |
1163: 920: 2935: 19477: | 24 | `src/quantforge_workbench/ui/pages/job_center_page.py` | M | 012, 016, 018, 022, 031 — T22, T31 |
1164: 921: 2936: 19478: | 25 | `tests/workbench/test_job_controller.py` | M | 010, 011, 017 — T10, T11, T23–T30 |
1165: 922: 2937: 19479: | 26 | `tests/workbench/test_ui_smoke.py` | M | 007, 016, 019, 022 — T07, T16, T19, T22 |
1166: 923: 2938: 19480: | 27 | `tests/workbench/test_job_center_page.py` | M | 012, 016, 018, 019 — T31 |
1167: 924: 2939: 19481: 
1168: 925: 2940: 19482: ### E.3 — Windows demonstration (Mission §6, verbatim steps 252–259)
1169: 926: 2941: 19483: 
1170: 927: 2942: 19484: 1. Launch Workbench with a fresh temporary test database; verify startup migration reaches schema version 1.
1171: 928: 2943: 19485: 2. Open Settings, enable last-page and window-size preferences, save and close normally.
1172: 929: 2944: 19486: 3. Relaunch and verify the saved page/size behavior.
1173: 930: 2945: 19487: 4. Open Job Center; explicitly click Run diagnostics once and observe the real state transitions.
1174: 931: 2946: 19488: 5. Close normally and relaunch. Verify that the real Job record and typed result are restored; no task auto-runs.
1175: 932: 2947: 19489: 6. Open Event/Audit Log and inspect application, settings and Job events.
1176: 933: 2948: 19490: 7. Verify the actual production DB path is under `%LOCALAPPDATA%\QUANTFORGE\Workbench\`, not under the repository.
1177: 934: 2949: 19491: 8. Verify ten navigation entries, seven capability statuses and M02 Runtime Health semantics remain unchanged.
1178: 935: 2950: 19492: 
1179: 936: 2951: 19493: Environment: Windows 10 Pro 22H2 x64 (build 19045, re-confirmed at execution); Python 3.14.7 x64; PySide6/Qt 6.12.0; `python -m pip check` exit 0; `python -m unittest discover -s tests -p "test_*.py" -v` exit 0 with the actual count recorded. Isolated temporary directories for injection; the Owner's existing database is never deleted, replaced or corrupted.
1180: 937: 2952: 19494: 
1181: 938: 2953: 19495: ### E.4 — Evidence artifacts (stored **outside** the repository: `C:\Users\<owner>\Downloads\QF-Transfer-Logs\QF-M04-<UTC-timestamp>\`)
1182: 939: 2954: 19496: 
1183: 940: 2955: 19497: `EV-01-db-path.txt`, `EV-02-pragma-probe.txt`, `EV-03-migration.log`, `EV-04-schema.sql`, `EV-04-schema-introspection.txt`, `EV-05-settings-validation.txt`, `EV-06-settings-restart.txt` + `EV-06-settings-restart.png`, `EV-07-window-size-restore.png`, `EV-08-job-roundtrip.txt`, `EV-09-transition-matrix.txt`, `EV-10-prepared-before-start.txt`, `EV-11-audit-rollback.txt`, `EV-12-51-runs.txt`, `EV-13-recovery.txt`, `EV-14-audit-payloads.txt`, `EV-15-append-only.txt`, `EV-16-audit-viewer.png`, `EV-17-thread-ownership.txt`, `EV-18-failure-states.png`, `EV-19-full-suite.log`, `EV-20-windows-demo.md` + `EV-20-step-1..8.png`, `EV-21-dependency-secret-scan.txt`, `EV-21-changed-paths.txt`, `EV-22-storage-vs-health.png`, `EV-23-baseline.log`, `EV-24-ci-runs.txt`, `EV-31-page-copy.txt`, each with SHA-256 sidecar.
1184: 941: 2956: 19498: 
1185: 942: 2957: 19499: ### E.5 — Current CI debt (CI-REPORTED, not re-run)
1186: 943: 2958: 19500: 
1187: 944: 2959: 19501: | Run | Event | SHA | Job / step | Result |
1188: 945: 2960: 19502: |---|---|---|---|---|
1189: 946: 2961: 19503: | `49291868419` (#219) | push to `assistant/direct-development` | `e3db09ebba673077e27ed7a64c8567eb4c5a71db` | `repository-quality` / "Validate relative Markdown paths and JSON syntax" | FAILURE |
1190: 947: 2962: 19504: | `49291877352` (#220) | pull_request | `e3db09eb…` | same | FAILURE |
1191: 948: 2963: 19505: 
1192: 949: 2964: 19506: Reported counts: 128 Markdown files, 60 relative references, 376 external URLs (inventory only), 11 JSON files, **9 missing local targets**, 0 invalid anchors, 0 invalid JSON. **Source-line mapping: UNVERIFIED** — the nine occurrences include at least one duplicate reference to the same target, and no per-file/per-line mapping is present in the repository. Capture procedure (operator, not this agent): run `python tools/repository-quality/validate_repository.py --root .` at the pinned SHA and store the full stdout as `EV-24-ci-runs.txt`; enumerate distinct missing paths vs occurrences. The validator, `.github/workflows/repository-quality.yml` and the affected docs are **outside the M04 allowlist**, so this debt cannot be repaired by M04 — and because the workflow runs on every push to `assistant/direct-development`, an exact-SHA green quality check at closeout is **blocked until it is repaired by a separate governance action**. It is pre-existing debt, not M04 evidence, and is never cited as a test result.
1193: 950: 2965: 19507: 
1194: 951: 2966: 19508: ### E.6 — Fresh pin and baseline gates (all currently unmet → implementation gate CLOSED)
1195: 952: 2967: 19509: 
1196: 953: 2968: 19510: | Gate | Requirement | Status |
1197: 954: 2969: 19511: |---|---|---|
1198: 955: 2970: 19512: | G1 | Local identity/branch `assistant/direct-development`; local HEAD == freshly read remote HEAD; record SHA | UNVERIFIED (USER-REPORTED: R8 pin `e3db09eb…`; last verified `751da212…`) |
1199: 956: 2971: 19513: | G2 | Tracked worktree and index clean; only known untracked OpenCode policy files preserved | UNVERIFIED |
1200: 957: 2972: 19514: | G3 | 20/20 CREATE absent; 6/6 MODIFY present; 1/1 new MODIFY (`test_job_center_page.py`) present and byte-identical to baseline | Working tree VERIFIED; **not SHA-bound** |
1201: 958: 2973: 19515: | G4 | Python 3.14.7 x64, PySide6 6.12.0, Qt 6.12.0, `pip check` exit 0 | HISTORICAL (2026-12-10 report) |
1202: 959: 2974: 19516: | G5 | Full suite executed from the exact pinned source; count, exit code and log recorded (205/205 is historical only) | NOT EXECUTED |
1203: 960: 2975: 19517: | G6 | Effective OpenCode permissions re-checked; read-only enforcement probe | PARTIALLY VERIFIED (INCONCLUSIVE) |
1204: 961: 2976: 19518: | G7 | Mission v0.2.0 owner-approved (27 paths) | NOT APPROVED |
1205: 962: 2977: 19519: 
1206: 963: 2978: 19520: No implementation may begin until G1–G7 are directly evidenced at one exact SHA.
1207: 964: 2979: 19521: 
1208: 965: 2980: 19522: ---
1209: 966: 2981: 19523: 
1210: 967: 2982: 19524: ## F. Disposition
1211: 968: 2983: 19525: 
1212: 969: 2984: 19526: | Item | State |
1213: 970: 2985: 19527: |---|---|
1214: 971: 2986: 19528: | Plan status | **PROPOSED / AWAITING ALICE REVIEW** — Revision 9, supersedes Revision 8 |
1215: 972: 2987: 19529: | F-01…F-27 | Each mapped to a correction, path, AC, R9 test and evidence artifact in §A; none is silently dropped |
1216: 973: 2988: 19530: | Mission v0.1.0 | OWNER APPROVED but internally inconsistent with the corrected operator text; v0.2.0 proposal in §B requires owner approval before any source edit |
1217: 974: 2989: 19531: | Mission v0.2.0 | **PROPOSED — NOT APPROVED.** This plan does not approve, dispatch or implement it |
1218: 975: 2990: 19532: | Dependencies | Unchanged — `PySide6==6.12.0` only; stdlib `sqlite3` |
1219: 976: 2991: 19533: | Schema | v1, three tables as in §D; two elucidation decisions (no-delete trigger, JSON1 availability) require sign-off |
1220: 977: 2992: 19534: | M03 lifecycle | Preserved verbatim (`job_models.py:82-93`); no `PREPARED→FAILED`; INDETERMINATE never fabricates start/duration/result |
1221: 978: 2993: 19535: | Implementation gate | **CLOSED** — G1–G7 unmet |
1222: 979: 2994: 19536: | Runtime verification | **None.** No test, build, migration, GUI launch, shell or CI run performed in this session; all R9 tests are PLANNED / NOT EXECUTED |
1223: 980: 2995: 19537: | Repository writes | None. No file created, modified, staged, committed, pushed or released |
1224: 981: 2996: 19538: | Trading boundary | MT5 READ_ONLY; Signal/Shadow submit no orders; Demo NOT AUTHORIZED; LIVE DISABLED / LOCKED / NOT AUTHORIZED |
1225: 982: 2997: 19539: | STOP conditions | Any path outside 27; any new dependency; any `job_models.py`/`diagnostics.py`/capability/navigation change; schema v1 deviation; stale or dirty baseline; new non-allowlisted test failure; secret finding; missing recovery of a persisted PREPARED/RUNNING row at startup |
1226: 983: 2998: 19540: 
1227: 984: 2999: 19541: READ-ONLY PLAN REVISION 9 COMPLETE — AWAITING ALICE REVIEW.
1228: 985: 3000: 
1229: 986: 3001: ---
1230: 987: 3002: 
1231: 988: 3003: ## Assistant
1232: 989: 3004: 
1233: 990: 3005: _Thinking:_
1234: 991: 3006: 
1235: 992: 3007: Now I have the full R9 report. I need to produce R9.1 with corrections F-28, F-29, F-30.
1236: 993: 3008: 
1237: 994: 3009: I still should verify a few repository facts:
1238: 995: 3010: 1. The `parents[2]` claim: file `src/quantforge_workbench/infrastructure/sqlite_database.py`. `Path(__file__).resolve()` = ...\src\quantforge_workbench\infrastructure\sqlite_database.py. parents[0]=infrastructure, parents[1]=quantforge_workbench, parents[2]=src. So yes — parents[2] = src, not repo root. Confirmed by path layout. Good — this is a VERIFIED structural fact from the src-layout glob I did.
1239: 996: 3011: 
1240: 997: 3012: 2. Does the repo have `pyproject.toml` with src layout, and a marker that could identify the repo root (e.g., `.git`, `pyproject.toml`, `AGENTS.md`)? Let me check root files.
1241: 998: 3013: 
1242: 999: 3014: 3. job_center_page.py lines for notice/tooltip, test_job_center_page.py assertions — the R9 report cites them; I can verify quickly for accuracy.
1243: 1000: 3015: 
1244: 1001: 3016: 4. CI: user provides Run #229 ID 49480632502 at HEAD 42c371f6. Must record as CI-REPORTED. Also earlier runs from R9.
1245: 1002: 3017: 
1246: 1003: 3018: 5. Check whether checkpoint 42c371f6 differs from `e3db09eb`. User says current branch checkpoint 42c371f6... Note the R9 report cites `e3db09eb`. So now HEAD/checkpoint is different. I cannot verify HEAD with git (no shell). So mark UNVERIFIED/CI-REPORTED.
1247: 1004: 3019: 
1248: 1005: 3020: Let me check repo root for marker files, and read job_center_page.py relevant regions and test_job_center_page.py assertions.
1249: 1006: 3021: 
1250: 1007: 3022: Also check pyproject.toml (path layout & python requires) — it's not a secret.
1251: 1008: 3023: 
1252: 1009: 3024: Let me also check the Execution Addendum for the 26-path gate and the "pre-implementation checklist" (20/20 absence etc.), and the Owner Approval Record version. Quick reads.
1253: 1010: 3025: 
1254: 1011: 3026: Plan reads (parallel):
1255: 1012: 3027: - read root dir listing (glob "*" at root? use read on directory)
1256: 1013: 3028: - read pyproject.toml
1257: 1014: 3029: - read src/quantforge_workbench/ui/pages/job_center_page.py lines 1-120 and 230-260
1258: 1015: 3030: - read tests/workbench/test_job_center_page.py lines 160-200
1259: 1016: 3031: 
1260: 1017: 3032: Let me do that.
1261: 1018: 3033: 
1262: 1019: 3034: **Tool: read**
1263: 1020: 3035: 
1264: 1021: 3036: **Input:**
1265: 1022: 3037: ```json
1266: 1023: 3038: {
1267: 1024: 3039:   "path": "."
1268: 1025: 3040: }
1269: 1026: 3041: ```
1270: 1027: 3042: 
1271: 1028: 3043: Read directory ., entries 1-18
1272: 1029: 3044: .git\
1273: 1030: 3045: .github\
1274: 1031: 3046: .opencode\
1275: 1032: 3047: Arena\
1276: 1033: 3048: docs\
1277: 1034: 3049: OF Arena\
1278: 1035: 3050: src\
1279: 1036: 3051: tests\
1280: 1037: 3052: tools\
1281: 1038: 3053: .gitignore
1282: 1039: 3054: 00_QUANTFORGE_NEXT_ROOM_PROMPT_FA.md
1283: 1040: 3055: AGENTS.md
1284: 1041: 3056: opencode.jsonc
1285: 1042: 3057: pyproject.toml
1286: 1043: 3058: README.md
1287: 1044: 3059: session-3f0afeac-8c2b-4bd4-99bd-cf468bc219cf.md
1288: 1045: 3060: session-5442f41c-8ce6-4510-b636-76bae7bd6c0a.md
1289: 1046: 3061: session-dcfaeca0-9bc0-4259-9fa7-eda94000f716.md
1290: 1047: 3062: 
1291: 1048: 3063: **Tool: read**
1292: 1049: 3064: 
1293: 1050: 3065: **Input:**
1294: 1051: 3066: ```json
1295: 1052: 3067: {
1296: 1053: 3068:   "path": "pyproject.toml"
1297: 1054: 3069: }
1298: 1055: 3070: ```
1299: 1056: 3071: 
1300: 1057: 3072: Read file pyproject.toml, lines 1-13
1301: 1058: 3073: 1: [build-system]
1302: 1059: 3074: 2: requires = ["setuptools>=68.0"]
1303: 1060: 3075: 3: build-backend = "setuptools.build_meta"
1304: 1061: 3076: 4: 
1305: 1062: 3077: 5: [project]
1306: 1063: 3078: 6: name = "quantforge-workbench"
1307: 1064: 3079: 7: version = "0.1.0.dev0"
1308: 1065: 3080: 8: description = "QUANTFORGE Workbench desktop shell - Stage 1 foundation (Mission WB1-M01)."
1309: 1066: 3081: 9: requires-python = ">=3.11,<3.15"
1310: 1067: 3082: 10: dependencies = ["PySide6==6.12.0"]
1311: 1068: 3083: 11: 
1312: 1069: 3084: 12: [tool.setuptools.packages.find]
1313: 1070: 3085: 13: where = ["src"]
1314: 1071: 3086: 
1315: 1072: 3087: ---
1316: 1073: 3088: 
1317: 1074: 3089: ## Assistant
1318: 1075: 3090: 
1319: 1076: 3091: _Thinking:_
1320: 1077: 3092: 
1321: 1078: 3093: Important: repository root has session files at root (session-3f0afeac..., session-5442f41c..., session-dcfaeca0...) — those are the Revision 9 archives copied to repo root? Interesting: these are the archives that cause broken relative links (38 missing targets, 29 newly introduced by Revision 9 archive). Indeed! The R9 archive document contains many markdown links/paths relative to the doc location, and at repo root `docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-11/...` references become broken. That aligns: 29 newly introduced by Revision 9 archive.
1322: 1079: 3094: 
1323: 1080: 3095: Wait, 38 missing relative targets: 9 older + 29 new. And the R9 session file is at repo root, so relative paths inside it (e.g., `docs/00_CONTROL_CENTER/...`) would resolve relative to root — actually those would resolve fine from root. Hmm, but links like `session-5442f41c...md` relative... Let me check the validator to understand. Let me look at tools/repository-quality/validate_repository.py to see how it resolves relative links, and .github/workflows/repository-quality.yml.
1324: 1081: 3096: 
1325: 1082: 3097: Also confirm the src layout: pyproject where=["src"], so package root = src. Repo root = parent of src = parents[3] from infrastructure file. Confirmed: for `src/quantforge_workbench/infrastructure/sqlite_database.py`, parents[3] = repo root. But relying on a fixed index is fragile. Better contract: locate repo root by walking up from `__file__` to a directory containing a marker (pyproject.toml AND .git) with bounded ascent, or better: use importlib.metadata / package root via `__package__`. Actually a robust approach for "is target inside repo worktree": use `Path(__file__).resolve().parents` walk up until a directory containing both `pyproject.toml` and `.git` (dir or file) is found; bounded to e.g. 10 levels; if not found → StoragePathError. Or avoid root detection entirely: compare with `Path(sys.prefix)`? No.
1326: 1083: 3098: 
1327: 1084: 3099: Even more robust and layout-independent: don't compute repo root from `__file__` at all. Two alternatives:
1328: 1085: 3100: (a) Fail-closed containment check using an explicit, configured allowed root: the DB dir must be under `<LOCALAPPDATA>` and must NOT be relative to any ancestor of the package directory... hmm, ancestors are a superset.
1329: 1086: 3101: (b) A "worktree containment" check that's robust: for the resolved DB path, walk its parents; if any ancestor contains a `.git` entry (dir or file) AND that ancestor also contains `pyproject.toml`, then the DB is inside a worktree → reject. That doesn't need to know our own root. Actually it does check the DB path's own ancestors, which is exactly what AC-001 needs ("outside the Git worktree"). That's a stronger, layout-independent test. Combine with a package-root check for defence in depth.
1330: 1087: 3102: 
1331: 1088: 3103: I think the best contract:
1332: 1089: 3104: - R1: compute `PACKAGE_ROOT = Path(__file__).resolve().parents[2]`? No — that's the bug. Instead define `SOURCE_ROOT` via `importlib.util.find_spec`? Simplest: `Path(__file__).resolve().parents[2]` is src; package dir itself is `Path(__file__).resolve().parent.parent` = quantforge_workbench. So:
1333: 1090: 3105:   - PACKAGE_DIR = Path(__file__).resolve().parents[1] → quantforge_workbench
1334: 1091: 3106:   - SRC_ROOT = PACKAGE_DIR.parent → src
1335: 1092: 3107:   - REPO_ROOT_candidate = SRC_ROOT.parent → repo root
1336: 1093: 3108: But that assumes src-layout. A layout-independent approach is the marker-walk.
1337: 1094: 3109: 
1338: 1095: 3110: Define contract:
1339: 1096: 3111: - `worktree_root_for(path)`: ascend from `path.resolve()` (or its parent for files) at most 32 levels; return the first ancestor that contains a `.git` entry (directory or file) — this is the worktree root; if none found, return None.
1340: 1097: 3112: - `repository_root()`: ascend from `Path(__file__).resolve()` at most 32 levels; return the first ancestor containing BOTH `pyproject.toml` and `.git`; if not found, return None.
1341: 1098: 3113: - Rejection rule: reject the DB target if resolve(target).is_relative_to(repository_root()) when repository_root() is not None; and reject if the target's own worktree_root_for(target) is not None (covers the case where repo root detection fails or the DB is under a *different* nested worktree, e.g. repo data dir).
1342: 1099: 3114: - If BOTH methods return None (unexpected), fall back: require that the target is under LOCALAPPDATA and not under any ancestor of the package directory — hmm, that's still a check. Actually if repository root can't be identified, fail closed: StoragePathError("repository root not identifiable"), because we cannot prove exclusion. That's the safest contract: fail closed, no silent pass. But that would break if packaged... For this Mission (dev/editable install), fail-closed is right and consistent with "no fallback".
1343: 1100: 3115: 
1344: 1101: 3116: Also the negative test for DB target under repository-root/data outside src/: `Path(repo_root)/"data"/"workbench.sqlite3"` must be rejected. Under the R9 buggy parents[2] (= src), `repo/data/db` would NOT be relative to src → wrongly accepted. That's the bug F-29.
1345: 1102: 3117: 
1346: 1103: 3118: Also note: `Path.is_relative_to` is 3.9+, fine.
1347: 1104: 3119: 
1348: 1105: 3120: Now F-28: entry_latch.set() placement. Need to define exact relationship: started signal emit, callable entry, GUI state transition to RUNNING, T10 resolution, pre-callable exceptions.
1349: 1106: 3121: 
1350: 1107: 3122: Design: 
1351: 1108: 3123: - `_EntryLatch` (threading.Event) owned by controller, passed to worker, cleared at launch (create fresh per run).
1352: 1109: 3124: - Worker `run()`: emit `started` first, then `latch.set()` immediately before invoking `definition.callable()`, then call. Hmm — but T10 wants "callable entry" evidence. The precise contract must define what the latch proves.
1353: 1110: 3125: 
1354: 1111: 3126: Let's think about what T10 is: "Deterministic gated-worker cleanup test"? No, T10 in R9 = AC-010 test (PREPARED committed before worker start; collector call count zero when insert fails). Wait §E.1 maps AC-010 → T10. And C8 mentions T28 for launch matrix. In R9 §A: F-05 lists T10 as one of the tests for persistence injection. Hmm, T10 is AC-010's test.
1355: 1112: 3127: 
1356: 1113: 3128: The user's F-28 says: "Explicitly define entry_latch.set() placement. Define the exact relationship between started signal, callable entry, GUI state transition, T10 and pre-callable exceptions. Add a concurrent GUI/signal test."
1357: 1114: 3129: 
1358: 1115: 3130: So the latch is the worker entry gate/latch used to synchronize tests: the worker sets an Event right at the start of `run()` so a test can know callable entry occurred. In R9's C10, T23 uses a `threading.Event` "gate" in the callable itself (test-side), not in the worker. F-28 seems to require an explicit `entry_latch` in the plan, i.e., a named object whose placement in `run()` is specified (before emit? after? before callable?) and its relation to:
1359: 1116: 3131: - `started` signal → GUI PREPARED→RUNNING transition
1360: 1117: 3132: - callable entry
1361: 1118: 3133: - T10 (the "PREPARED committed before worker start" test / or the gated test that blocks at callable entry and then inspects GUI state)
1362: 1119: 3134: - pre-callable exceptions (e.g., emit raises, or callable lookup raises)
1363: 1120: 3135: 
1364: 1121: 3136: I must define precisely. Design decision:
1365: 1122: 3137: 
1366: 1123: 3138: Ordering in worker `run()`:
1367: 1124: 3139: 1. `outcome = None`
1368: 1125: 3140: 2. try: `self.started.emit(self._run_id)` (queued to GUI)
1369: 1126: 3141:    except BaseException → outcome = INDETERMINATE(reason="started_signal")
1370: 1127: 3142: 3. If no outcome yet: `self.entry_latch.set()` immediately BEFORE invoking the callable — semantics: "the worker thread has reached the point where it will enter the callable; no callable code has executed yet".
1371: 1128: 3143:    Hmm, but if entry_latch.set() is before callable, then a test that waits on entry_latch knows callable is *about to* run, not that it has entered. For a "callable has started executing" guarantee, the latch must be set *by the callable itself* (test-controlled) or at the first line of the callable.
1372: 1129: 3144:    
1373: 1130: 3145: Alternative: entry_latch is set by the *test's* callable wrapper (test-side object) — then it proves actual callable entry. The plan should specify both: the product code provides `_EntryLatch` set at one exact place, and the test's callable sets its own gate.
1374: 1131: 3146: 
1375: 1132: 3147: The cleanest: define the latch as the *product* object set immediately after `started.emit()` returns and immediately before `callable()` is invoked, with documented semantics "scheduled to enter callable; callable body not yet executed". Then tests that need "callable body entered" use a test-side `threading.Event` set as the first statement of the test callable (T23/T24b). Distinguish the two latches explicitly:
1376: 1133: 3148: - `entry_latch` (product): "worker reached the dispatch point" — used for deterministic sequencing, must never be used to infer GUI state.
1377: 1134: 3149: - `callable_gate` (test): set as first statement inside the test callable → proves real entry.
1378: 1135: 3150: 
1379: 1136: 3151: Relationship to GUI state transition: `started` emits → queued to GUI → GUI handles `_on_worker_started` → PREPARED→RUNNING. This is asynchronous: the GUI transition may happen before, during, or after the callable executes. Therefore:
1380: 1137: 3152: - The GUI transition must NOT be a precondition for the callable to run (worker never waits for GUI).
1381: 1138: 3153: - The outcome application must not depend on RUNNING having been observed; if the completion arrives while run is still PREPARED, map per C6 (SUCCEEDED+PREPARED → INDETERMINATE). Wait — that's harsh but M03-preserving. However with FIFO queued ordering from same sender to same receiver, `started` is always delivered before `succeeded`/`failed`, unless the GUI hadn't connected or the run id is unknown. Qt documents queued signal ordering per sender-receiver pair — but `started` goes to `_on_worker_started` and `succeeded` to `_on_worker_succeeded`: different receiver *slots* but same receiver object (controller) — ordering still FIFO per sender→receiver. Since both are queued events posted to the controller's thread, posted in order, processed in order. That's a reasonable ASSUMPTION (documented Qt behavior) but must be marked ASSUMPTION and additionally protected: the controller must not require it because the mailbox holds the authoritative outcome; and because completion applies an outcome based on run state at apply time, a lost `started` yields INDETERMINATE (safe, not fabricated).
1382: 1139: 3154: 
1383: 1140: 3155: Hmm — but is that acceptable? A legitimate fast run could be recorded INDETERMINATE if `started` were lost. Fail-closed is acceptable and consistent with M03.
1384: 1141: 3156: 
1385: 1142: 3157: Better: make the state transition deterministic regardless of GUI scheduling by having the *worker* record a monotonic start timestamp? No — GUI-thread-only state, and the Mission says controller consumes signals on GUI thread. Keep the INDETERMINATE fallback, and record reason code.
1386: 1143: 3158: 
1387: 1144: 3159: T10 relationship: T10 = AC-010 fault injection: "collector call count remains zero when the insert fails". The entry_latch must NOT be set in that path because the worker never starts. So the test asserts: after `start_run()` with failing persistence, `entry_latch.is_set() is False` and callable call count == 0, and the in-memory record is INDETERMINATE (per D9) with NOT SAVED, storage DEGRADED.
1388: 1145: 3160: 
1389: 1146: 3161: Wait — D9 says on PREPARED insert failure, in-memory record goes PREPARED→INDETERMINATE with summary "Start aborted...". And no thread created. Good.
1390: 1147: 3162: 
1391: 1148: 3163: Pre-callable exceptions: 
1392: 1149: 3164: - exception in `self.started.emit(...)` itself (rare; e.g., destroyed object) → outcome INDETERMINATE(reason="started_signal"), entry_latch set (so tests waiting don't hang) — hmm should latch be set? Contract must guarantee no test hangs: always set the latch in a `finally`? No — "no return in finally" but setting an Event in finally is allowed (no return/raise). Careful: C1 says finally may publish and nothing else. Setting the latch in finally is a mutation but not a return; but simpler: guarantee latch set on every path by setting it in `finally` clause restricted to `latch.set()` + publish + emit. Hmm, but then the latch no longer means "about to enter callable" for the failure path.
1393: 1150: 3165: 
1394: 1151: 3166: Better: two-phase latch with explicit semantics:
1395: 1152: 3167: - `entry_latch` is set exactly once, on the first of: (a) immediately before `callable()` invocation; (b) immediately before publishing any non-SUCCEEDED/FAILED outcome that occurred *before* the callable was invoked (i.e., pre-callable failure). So: entry_latch=set means "the worker has resolved whether the callable will be entered". Hmm, that's muddled.
1396: 1153: 3168: 
1397: 1154: 3169: Cleanest and testable: define latch semantics as "callable dispatch decided":
1398: 1155: 3170: - `entry_latch.set()` is executed exactly once per run, in the worker thread, and exactly one of two places:
1399: 1156: 3171:   - P1: immediately after `started.emit` returns normally and immediately before `self._definition.callable()` is invoked → proves dispatch.
1400: 1157: 3172:   - P2: in the pre-callable failure path, immediately before publishing the INDETERMINATE outcome (with reason code) → guarantees the latch always signals "dispatch resolved".
1401: 1158: 3173: - Never set in `__init__`, never on the GUI thread, never after the callable returns.
1402: 1159: 3174: - Latch is per-run, created (unset) by the controller in `_launch_worker`, stored as `_entry_latch`, and cleared to None only in step 5 of C9.
1403: 1160: 3175: 
1404: 1161: 3176: Hmm, but "P2" makes latch semantics "dispatch resolved" which is fine if documented: `entry_latch.is_set()` ⇒ the worker either entered the callable or definitively failed before entry; it says nothing about completion.
1405: 1162: 3177: 
1406: 1163: 3178: Then T10 (AC-010) uses it as: after a failed PREPARED persist, no worker was created → latch never set (is_set False) and call count 0.
1407: 1164: 3179: 
1408: 1165: 3180: And new test T32 (concurrent GUI/signal): 
1409: 1166: 3181: - gated callable: first statement sets `callable_gate` then blocks on `release_gate`.
1410: 1167: 3182: - test: start run; pump GUI until RUNNING observed (bounded); assert `entry_latch.is_set()`, `callable_gate.is_set()`, run state RUNNING, storage row state RUNNING persisted (if persistence injected), exactly one active run; then a second `start_run()` returns BLOCKED(active); then release gate; wait finished; assert exactly one PASSED outcome, one persisted terminal row, mailbox cleared, refs None.
1411: 1168: 3183: - Variant T32b: race the GUI — do NOT pump before releasing the gate: release immediately after `callable_gate` is set, and only then pump. Assert the final state is PASSED (not INDETERMINATE) — this asserts FIFO queued ordering OR mailbox authority... Hmm, if `started` is queued and `succeeded` queued after, then when GUI finally pumps, `started` is processed first → RUNNING → then succeeded → PASSED. Deterministic. Good. This test proves ordered delivery. But careful: worker's `succeeded` emit happens after mailbox publish; both queued. So T32b proves: no lost outcome when GUI is starved, and completion ordering preserved.
1412: 1169: 3184: - Variant T32c (crossed signal): mailbox holds FAILED but a stray `succeeded` signal arrives → applied FAILED (C5).
[Output truncated. Continue reading with offset: 1413]

---

## Assistant

_Thinking:_

This is a very deep nested log. I have the 27-path matrix and AC mappings (E.1, E.2) which is crucial. I need F-01 through F-36 dispositions, D-numbers, T-tests, C-numbers. Rather than reading all nested logs, let me find the actual Revision 9.3 plan output (the final assistant message) in the primary report file. The primary report session-69d89056 is the R9.3 session. Its assistant output near the end should contain the full R9.3 plan. But the file I'm reading IS that session (the log includes the R9.3 plan text at the end presumably). The file is at least 1412 lines and growing. Let me continue reading to reach the end where the actual R9.3 plan is.

Actually, the structure: the primary report file = session-69d89056 = the R9.3 session log. It contains nested reads of earlier session files. The final assistant message in that file will be the R9.3 plan. Let me jump to the end. Let me find total length. Read with a large offset.

Let me read offset 2000.

Actually, a smarter approach: the R9.3 plan is what I need to supersede. But I already have the essential canonical content from the nested R9 plan (E.1 AC table, E.2 27-path matrix, E.5, E.6, F disposition). I need the R9.3 additions (F-37, F-38, F-39, F-40, F-41, F-42 corrections and the C9/C10 state machine details). Let me continue reading the primary report to find the R9.3 plan content.

Let me read further in chunks. The file appears to be a log where nested content is indented with line prefixes. Let me jump ahead.

**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER\\SESSION_ARCHIVE\\2026-12-15\\session-69d89056-d6a6-4a46-b72f-d7024be1722c.md",
  "offset": 1413,
  "limit": 2000
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-15\session-69d89056-d6a6-4a46-b72f-d7024be1722c.md, lines 1413-2237
1413: 1170: 3185: - Variant T32d (pre-callable exception): inject a definition whose `started.emit`... can't easily inject. Instead inject a definition object whose `callable` attribute raises on access? Hmm — pre-callable exception means exceptions raised in worker code before invoking the callable: `started.emit` raising. Test by patching `worker.started.emit`? Could use a subclass/monkeypatch: `worker.started = ...`? Signals are read-only attributes. Alternative: patch `_DiagnosticsWorker._pre_callable_hook`? Introduce a documented test seam? That's scope creep. Simpler: T32d uses `unittest.mock.patch.object(_DiagnosticsWorker, "started", ...)` — patching a Signal descriptor is not supported. 
1414: 1171: 3186: 
1415: 1172: 3187: Alternative approach: define a tiny injectable hook in the worker: `_emit_started()` method called by `run()` — then tests can subclass/patch that method to raise. That's a small, legitimate test seam within `job_controller.py` (allowed MODIFY). But adding seams must be declared. I'll declare `_emit_started()` as an explicit, documented seam (protected method) used only to make the pre-callable failure path testable. Reasonable and bounded.
1416: 1173: 3188: 
1417: 1174: 3189: Hmm, careful about over-specifying. I'll declare it as: `_DiagnosticsWorker._emit_started() -> None` — single point that emits `started`; `run()` wraps it in the outer try. Test patches it via subclass override to raise `RuntimeError`. That's clean, deterministic, no signal monkeypatching.
1418: 1175: 3190: 
1419: 1176: 3191: Now F-30: split deterministic pre-start failures from ambiguous start() failure.
1420: 1177: 3192: 
1421: 1178: 3193: Failure stages in `_launch_worker`:
1422: 1179: 3194: - S1 worker construction — before thread creation. Deterministic failure → LAUNCH_FAILED. No thread exists → nothing to await. Settlement: PREPARED → INDETERMINATE (legal), persist if possible (audit `job.finished` INDETERMINATE), clear refs, set `_active_run_id=None`, storage health unchanged (unless persist fails).
1423: 1180: 3195: - S2 thread construction — same as S1.
1424: 1181: 3196: - S3 `worker.moveToThread(thread)` — before `start()`; thread never started. Deterministic → LAUNCH_FAILED. Safe cleanup: delete worker via `worker.deleteLater()`? Careful: worker affinity now = thread (which never runs an event loop) → deferred delete would never be processed in that thread. Qt would process it... if the thread never runs, no event loop, so `deleteLater` on an object with affinity to a never-run thread = leak until thread object destroyed. Since the QThread object is a Python-owned object that will be garbage-collected on the GUI thread, when QThread is destroyed without running, Qt handles children? Worker has no parent. Safer: do NOT moveToThread before all fallible pre-start steps? But moveToThread is itself the step. Safe cleanup contract: if moveToThread succeeded but start() was never called, call `worker.moveToThread(QThread.currentThread())` (GUI thread) to restore affinity, then `worker.deleteLater()` (processed by GUI event loop), then `thread.deleteLater()`. Do NOT connect `thread.finished` (will never fire) and do NOT call `wait()`/`isFinished()` as a completion gate. Document that no `finished` signal will ever be emitted for a never-started QThread (Qt: finished is emitted only when run() returns / thread finishes) — that's the F-30 core.
1425: 1182: 3197:   Note: `moveToThread` requires being called from the object's current thread (GUI thread) — yes we are on GUI thread, and the object's affinity is thread object whose thread is not running; Qt requires the *current* thread to be the object's thread; the object's thread is the QThread object (affinity pointer), and `moveToThread` checks `thread() == QThread::currentThread()`? Actually Qt asserts: "Current thread is not the object's thread" — QObject::moveToThread requires the object's current thread equals the calling thread. After moveToThread(thread) with a non-running thread, `worker.thread()` returns... `QObject::thread()` returns the thread affinity pointer — if it's a QThread that hasn't started, `thread()` returns that QThread pointer, but `QThread::currentThread()` in GUI is the main QThread — they differ → moveToThread would fail/assert. Hmm. Qt docs: "Warning: This function is not thread-safe; the current thread must be the same as the current thread affinity of the object. In other words, this function can only 'push' an object from the current thread to another thread, it cannot 'pull' it from another thread." Since the worker's affinity is now `thread`, and if `thread` never ran, `worker.thread()` returns `thread` (non-null), and calling moveToThread from GUI would be a "pull" → not allowed. 
1426: 1183: 3198:   Actually Qt has a special case: if the object's thread has finished, moveToThread from... no, still not allowed.
1427: 1184: 3199:   So safest: NEVER call moveToThread until we are committed to start(), OR: after a failed start, do not attempt to move back; instead, intentionally leave worker's affinity to the never-run thread, and ensure both objects are destroyed together safely: call `thread.deleteLater()` and let the worker be deleted by... it won't be. Leak risk. Alternative: don't create the worker with affinity to the thread until start is certain? But start() is the ambiguous step.
1428: 1185: [Output truncated. Continue reading with offset: 3200]
1429: 1186: 
1430: 1187: ---
1431: 1188: 
1432: 1189: ## Assistant
1433: 1190: 
1434: 1191: _Thinking:_
1435: 1192: 
1436: 1193: Good. Now I'm getting into the R9.1 revision content. I need to continue reading to see the final R9.1 report and specifically the details relevant to F-31..F-36: D3, D11, C3.1, T33d, AC-013 mapping, E.5, G8.
1437: 1194: 
1438: 1195: Let me continue reading from 3200.
1439: 1196: 
1440: 1197: **Tool: read**
1441: 1198: 
1442: 1199: **Input:**
1443: 1200: ```json
1444: 1201: {
1445: 1202:   "limit": 400,
1446: 1203:   "offset": 3200,
1447: 1204:   "path": "docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-15/session-1e233303-bf6c-4529-8bf1-bdda2a00e270.md"
1448: 1205: }
1449: 1206: ```
1450: 1207: 
1451: 1208: Read file docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-15/session-1e233303-bf6c-4529-8bf1-bdda2a00e270.md, lines 3200-3599
1452: 1209: 3200:   
1453: 1210: 3201:   Cleaner design that removes the ambiguity: create worker with NO parent, affinity GUI. Do `moveToThread(thread)` as the LAST step before `thread.start()`; if moveToThread raises, we know affinity wasn't changed? Actually moveToThread could partially succeed then raise? Practically it either asserts or returns. If it raises, we can't be sure. Ugh.
1454: 1211: 3202:   
1455: 1212: 3203:   Pragmatic, defensible contract:
1456: 1213: 3204:   - P0: Construct worker (affinity GUI), connect signals — all deterministic, all failures → LAUNCH_FAILED with NO thread.start(), safe cleanup: `worker.deleteLater()` on GUI thread (valid affinity), `thread.deleteLater()` (never started; no finished), refs cleared, active cleared, run settled INDETERMINATE.
1457: 1214: 3205:   - P1: `moveToThread(thread)` — treat as deterministic-failure-capable but with a defined recovery: if it raises, we do NOT attempt to move back (Qt prohibits pull); instead we mark the worker `_abandoned`, keep a strong ref in a module-level list? No — that leaks by design.
1458: 1215: 3206:     Simpler: treat `moveToThread` failure as LAUNCH_UNCERTAIN? Hmm, but the user explicitly says: "moveToThread/connect failure before start() must not await a QThread.finished signal that cannot occur."
1459: 1216: 3207:     
1460: 1217: 3208:     So the requirement is specifically about not awaiting finished. It doesn't demand we move affinity back. So: on pre-start failure, do not await `finished`; clean up as follows: 
1461: 1218: 3209:       - If `worker.thread()` is the GUI thread (moveToThread not yet called or failed atomically): `worker.deleteLater()` (GUI-processed) + `thread.deleteLater()`.
1462: 1219: 3210:       - If `worker.thread() is thread` and the thread was never started: do NOT call deleteLater on the worker from the GUI thread (cross-thread deferred delete would be posted to a thread with no event loop and never processed → leak, and unsafe). Instead: connect nothing, keep `_worker`/`_thread` references in a `_pending_abandoned` list cleared only at controller destruction, and document this as a bounded, one-off leak on an unreachable failure path; OR call `thread.start()` just to let it finish and process the deferred delete? That contradicts "never await finished" but starting is allowed... no, starting would run the worker!
1463: 1220: 3211:       Hmm. Actually we can avoid the whole problem: moveToThread BEFORE connecting signals and make it non-fallible-in-practice by contract? No.
1464: 1221: 3212: 
1465: 1222: 3213:   Better structural fix: perform `moveToThread` inside `_DiagnosticsThread.__init__`? Same issue.
1466: 1223: 3214: 
1467: 1224: 3215:   Cleanest: eliminate the pre-start window by construction:
1468: 1225: 3216:    - Do ALL fallible, affinity-neutral work first (construct worker, construct thread, connect all signals).
1469: 1226: 3217:    - Then `worker.moveToThread(thread)`.
1470: 1227: 3218:    - Then `thread.start()`.
1471: 1228: 3219:    - Contract: `moveToThread` is treated as NON-FAILING by contract for the pre-start window; if it nevertheless raises, classify as LAUNCH_ABANDONED: no finished-wait; the worker is left with affinity to a never-started thread; the QThread object is stored in `self._abandoned_threads` (bounded list, max 1 per controller since one active run) purely to keep the C++ objects alive until the controller is destroyed, at which point Qt destroys the QThread and the still-alive worker... but worker isn't a child of thread, so it leaks in C++ terms. Set the worker's parent to the thread? QObject parent must be in same thread affinity — allowed if same thread. But then thread destructor deletes worker? QThread destructor deletes children → yes if worker's parent is thread and they're in the same thread affinity, the worker is destroyed when thread is destroyed. But Qt warns when deleting a QThread while running; not running, fine. Hmm, but parenting a QObject to a QThread created in GUI thread then moving to itself... messy.
1472: 1229: 3220: 
1473: 1230: 3221:   Let me step back. The plan doesn't need to solve this at C++-leak precision; it needs a defensible, explicit, fail-closed contract. I'll specify:
1474: 1231: 3222:    - Deterministic pre-start failures (P0: worker construction; P1: signal connection; P2: `moveToThread` rejection detected synchronously).
1475: 1232: 3223:    - For P0/P1 (no affinity change yet): full cleanup in GUI thread: `worker.deleteLater()`, `thread.deleteLater()`, refs cleared, no `finished` dependency, entry_latch never set, no mailbox outcome, settlement PREPARED→INDETERMINATE persisted with `job.finished`, `_active_run_id=None`, `last_start_outcome() == LAUNCH_FAILED`.
1476: 1233: 3224:    - For P2 (affinity already changed, thread never started): settlement identical, but cleanup is: DO NOT `wait()`, DO NOT `isFinished()`-gate, DO NOT connect `finished` (it will never be emitted); restore affinity is prohibited by Qt (pull), so the pair is quarantined: `self._quarantine = (worker, thread)` keeps the objects alive, no deletion attempt is made from the GUI thread, and the controller records a single diagnostic counter `launch_uncertain_quarantine=1`. Document explicitly: "a never-started QThread emits no `finished`; therefore no cleanup may be scheduled from it." Since one controller has at most one active run, at most one quarantined pair can exist per process lifetime — bounded.
1477: 1234: 3225:    - For P3 (`thread.start()` raises): AMBIGUOUS (LAUNCH_UNCERTAIN). We cannot know whether the thread actually began. Fail closed: keep run PREPARED and ACTIVE (close guard stays engaged), do not fabricate outcome; do not await `finished` if `isFinished()` is False and the thread cannot have started... Here, the user says "Preserve fail-closed handling for an actual ambiguous start() call." So: keep active; resolution is bounded:
1478: 1235: 3226:        (a) if `thread.isFinished()` → treat as finished and run normal C9 cleanup; 
1479: 1236: 3227:        (b) else if `thread.isRunning()` → connect/await `finished` normally (it will fire) with the standard bounded GUI-side resolution; 
1480: 1237: 3228:        (c) else (never running, not finished) → the thread will never emit `finished`: settle PREPARED→INDETERMINATE with reason `launch_uncertain_no_thread`, quarantine worker+thread per P2, clear active.
1481: 1238: 3229:      No timeouts, no terminate, no fabricated success.
1482: 1239: 3230:    
1483: 1240: 3231:    And crucially: `wait()`/`isFinished()` never used as a *completion* proof (F-20/C11 preserved): they only select which cleanup branch applies, and INDETERMINATE is the only settlement allowed in that branch.
1484: 1241: 3232: 
1485: 1242: 3233: That's a coherent F-30 resolution. Good.
1486: 1243: 3234: 
1487: 1244: 3235: Now F-29 detail. Also need `repository-root/data` negative test: path `Path(repo_root)/"data"/"workbench.sqlite3"`; under buggy parents[2]=src it's not relative → accepted → BUG. With the marker-walk contract (repo root = ancestor containing pyproject.toml + .git) it's rejected. Test T01b asserts `StoragePathError` raised (or `DatabasePathRejected`).
1488: 1245: 3236: 
1489: 1246: 3237: Also: repo root has files `session-*.md` at root — the 38 broken links likely come from the archives at repo root. Let me verify the validator quickly to cite exact behavior and the workflow file. That strengthens the CI section (user says "38 missing relative targets; 9 older occurrences and 29 newly introduced by the Revision 9 archive").
1490: 1247: 3238: 
1491: 1248: 3239: Let me read tools/repository-quality/validate_repository.py and .github/workflows/repository-quality.yml.
1492: 1249: 3240: 
1493: 1250: 3241: Also I should double check whether the R9 archive is at repo root AND in SESSION_ARCHIVE (the glob earlier showed session-dcfaeca0 under SESSION_ARCHIVE/2026-12-11/ too — wait, yes! Both. The glob at the start listed session-dcfaeca0... in SESSION_ARCHIVE/2026-12-11/. And root listing shows session-dcfaeca0... too. So duplicated). Hmm, interesting: the same session file exists in both places → duplicated content → more broken links.
1494: 1251: 3242: 
1495: 1252: 3243: Let me check the validator and workflow.
1496: 1253: 3244: 
1497: 1254: 3245: **Tool: read**
1498: 1255: 3246: 
1499: 1256: 3247: **Input:**
1500: 1257: 3248: ```json
1501: 1258: 3249: {
1502: 1259: 3250:   "path": "tools/repository-quality"
1503: 1260: 3251: }
1504: 1261: 3252: ```
1505: 1262: 3253: 
1506: 1263: 3254: Read directory tools/repository-quality, entries 1-4
1507: 1264: 3255: tests\
1508: 1265: 3256: inventory_external_urls.py
1509: 1266: 3257: README.md
1510: 1267: 3258: validate_repository.py
1511: 1268: 3259: 
1512: 1269: 3260: **Tool: read**
1513: 1270: 3261: 
1514: 1271: 3262: **Input:**
1515: 1272: 3263: ```json
1516: 1273: 3264: {
1517: 1274: 3265:   "path": ".github/workflows/repository-quality.yml"
1518: 1275: 3266: }
1519: 1276: 3267: ```
1520: 1277: 3268: 
1521: 1278: 3269: Read file .github/workflows/repository-quality.yml, lines 1-43
1522: 1279: 3270: 1: name: QUANTFORGE Repository Quality
1523: 1280: 3271: 2: 
1524: 1281: 3272: 3: on:
1525: 1282: 3273: 4:   pull_request:
1526: 1283: 3274: 5:     branches:
1527: 1284: 3275: 6:       - main
1528: 1285: 3276: 7:     types:
1529: 1286: 3277: 8:       - opened
1530: 1287: 3278: 9:       - synchronize
1531: 1288: 3279: 10:       - reopened
1532: 1289: 3280: 11:       - ready_for_review
1533: 1290: 3281: 12:   push:
1534: 1291: 3282: 13:     branches:
1535: 1292: 3283: 14:       - assistant/direct-development
1536: 1293: 3284: 15: 
1537: 1294: 3285: 16: permissions:
1538: 1295: 3286: 17:   contents: read
1539: 1296: 3287: 18: 
1540: 1297: 3288: 19: concurrency:
1541: 1298: 3289: 20:   group: repository-quality-${{ github.ref }}
1542: 1299: 3290: 21:   cancel-in-progress: true
1543: 1300: 3291: 22: 
1544: 1301: 3292: 23: jobs:
1545: 1302: 3293: 24:   repository-quality:
1546: 1303: 3294: 25:     name: repository-quality
1547: 1304: 3295: 26:     runs-on: ubuntu-latest
1548: 1305: 3296: 27:     timeout-minutes: 5
1549: 1306: 3297: 28:     steps:
1550: 1307: 3298: 29:       - name: Check out source
1551: 1308: 3299: 30:         uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1, immutable commit SHA
1552: 1309: 3300: 31:         with:
1553: 1310: 3301: 32:           persist-credentials: false
1554: 1311: 3302: 33: 
1555: 1312: 3303: 34:       - name: Validate relative Markdown paths and JSON syntax
1556: 1313: 3304: 35:         run: python3 tools/repository-quality/validate_repository.py --root .
1557: 1314: 3305: 36: 
1558: 1315: 3306: 37:       - name: Inventory unique external HTTP(S) resources (offline)
1559: 1316: 3307: 38:         run: python3 tools/repository-quality/inventory_external_urls.py --root .
1560: 1317: 3308: 39: 
1561: 1318: 3309: 40:       - name: Run validator unit tests
1562: 1319: 3310: 41:         env:
1563: 1320: 3311: 42:           PYTHONPATH: tools/repository-quality
1564: 1321: 3312: 43:         run: python3 -m unittest discover -s tools/repository-quality/tests -v
1565: 1322: 3313: 
1566: 1323: 3314: ---
1567: 1324: 3315: 
1568: 1325: 3316: ## Assistant
1569: 1326: 3317: 
1570: 1327: 3318: _Thinking:_
1571: 1328: 3319: 
1572: 1329: 3320: Good. Workflow confirms validator + unit tests steps; user says validator unit tests were skipped (because the validate step failed first, subsequent steps skipped).
1573: 1330: 3321: 
1574: 1331: 3322: Let me read the validator to know how relative targets are resolved (to explain the archive-induced breakage precisely).
1575: 1332: 3323: 
1576: 1333: 3324: **Tool: read**
1577: 1334: 3325: 
1578: 1335: 3326: **Input:**
1579: 1336: 3327: ```json
1580: 1337: 3328: {
1581: 1338: 3329:   "path": "tools/repository-quality/validate_repository.py",
1582: 1339: 3330:   "limit": 120
1583: 1340: 3331: }
1584: 1341: 3332: ```
1585: 1342: 3333: 
1586: 1343: 3334: Read file tools/repository-quality/validate_repository.py, lines 1-120
1587: 1344: 3335: 1: #!/usr/bin/env python3
1588: 1345: 3336: 2: """Validate local Markdown/HTML references, local anchors and JSON syntax.
1589: 1346: 3337: 3: 
1590: 1347: 3338: 4: This standard-library validator does not fetch external URLs or validate JSON
1591: 1348: 3339: 5: Schema semantics, application behavior, or trading strategy behavior.
1592: 1349: 3340: 6: """
1593: 1350: 3341: 7: 
1594: 1351: 3342: 8: from __future__ import annotations
1595: 1352: 3343: 9: 
1596: 1353: 3344: 10: import argparse
1597: 1354: 3345: 11: import html
1598: 1355: 3346: 12: import json
1599: 1356: 3347: 13: import re
1600: 1357: 3348: 14: import sys
1601: 1358: 3349: 15: from dataclasses import dataclass, field
1602: 1359: 3350: 16: from html.parser import HTMLParser
1603: 1360: 3351: 17: from pathlib import Path
1604: 1361: 3352: 18: from urllib.parse import unquote, urlsplit
1605: 1362: 3353: 19: 
1606: 1363: 3354: 20: FENCE_START = re.compile(r"^\s{0,3}(\x60{3,}|~{3,})(.*)$")
1607: 1364: 3355: 21: INLINE_CODE = re.compile(r"(?<!\x60)\x60+[^\x60\n]*?\x60+(?!\x60)")
1608: 1365: 3356: 22: INLINE_LINK = re.compile(
1609: 1366: 3357: 23:     r"!?\[[^\]]*\]\(\s*(?:<([^>\n]+)>|((?:\\.|[^\s)])+))"
1610: 1367: 3358: 24: )
1611: 1368: 3359: 25: REFERENCE_LINK = re.compile(
1612: 1369: 3360: 26:     r"^[ \t]{0,3}\[[^\]]+\]:[ \t]*(?:<([^>\n]+)>|([^\s]+))",
1613: 1370: 3361: 27:     re.MULTILINE,
1614: 1371: 3362: 28: )
1615: 1372: 3363: 29: BARE_HTTP_URL = re.compile(r"(?<![A-Za-z0-9_])https?://[^\s<>]+", re.IGNORECASE)
1616: 1373: 3364: 30: HTML_ATTRIBUTE = re.compile(
1617: 1374: 3365: 31:     r"""\b(?:href|src)\s*=\s*(?:"[^"]*"|'[^']*'|[^\s>]+)""",
1618: 1375: 3366: 32:     re.IGNORECASE,
1619: 1376: 3367: 33: )
1620: 1377: 3368: 34: 
1621: 1378: 3369: 35: 
1622: 1379: 3370: 36: @dataclass(frozen=True)
1623: 1380: 3371: 37: class LinkIssue:
1624: 1381: 3372: 38:     source: str
1625: 1382: 3373: 39:     destination: str
1626: 1383: 3374: 40:     resolved: str
1627: 1384: 3375: 41:     reason: str = "missing target"
1628: 1385: 3376: 42: 
1629: 1386: 3377: 43: 
1630: 1387: 3378: 44: @dataclass
1631: 1388: 3379: 45: class ValidationResult:
1632: 1389: 3380: 46:     markdown_files: int = 0
1633: 1390: 3381: 47:     relative_targets: int = 0
1634: [Output truncated. Continue reading with offset: 1391]
1635: 
1636: ---
1637: 
1638: ## Assistant
1639: 
1640: _Thinking:_
1641: 
1642: The session file is a huge session log. I need the actual final Revision 9.2 plan content (the assistant's output at the end of session-0858d03e...). Let me read the tail of the file. First determine the file length. The log embeds previous archives with nested line prefixes, so it's big. Let me jump far.
1643: 
1644: Let me check the file's total lines by reading with a large offset.
1645: 
1646: **Tool: read**
1647: 
1648: **Input:**
1649: ```json
1650: {
1651:   "limit": 400,
1652:   "offset": 1391,
1653:   "path": "docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-15/session-0858d03e-9ce1-4562-b051-d93e0bbe762b.md"
1654: }
1655: ```
1656: 
1657: Read file docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-15/session-0858d03e-9ce1-4562-b051-d93e0bbe762b.md, lines 1391-1790
1658: 1391: 3382: 48:     external_targets: int = 0
1659: 1392: 3383: 49:     html_targets: int = 0
1660: 1393: 3384: 50:     missing_targets: list[LinkIssue] = field(default_factory=list)
1661: 1394: 3385: 51:     invalid_anchors: list[LinkIssue] = field(default_factory=list)
1662: 1395: 3386: 52:     json_files: int = 0
1663: 1396: 3387: 53:     invalid_json: list[tuple[str, str]] = field(default_factory=list)
1664: 1397: 3388: 54: 
1665: 1398: 3389: 55: 
1666: 1399: 3390: 56: class AttributeParser(HTMLParser):
1667: 1400: 3391: 57:     """Extract href/src and id/name attributes from raw HTML."""
1668: 1401: 3392: 58: 
1669: 1402: 3393: 59:     def __init__(self) -> None:
1670: 1403: 3394: 60:         super().__init__(convert_charrefs=True)
1671: 1404: 3395: 61:         self.destinations: list[str] = []
1672: 1405: 3396: 62:         self.anchor_ids: set[str] = set()
1673: 1406: 3397: 63: 
1674: 1407: 3398: 64:     def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
1675: 1408: 3399: 65:         self._consume_attrs(attrs)
1676: 1409: 3400: 66: 
1677: 1410: 3401: 67:     def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
1678: 1411: 3402: 68:         self._consume_attrs(attrs)
1679: 1412: 3403: 69: 
1680: 1413: 3404: 70:     def _consume_attrs(self, attrs: list[tuple[str, str | None]]) -> None:
1681: 1414: 3405: 71:         for key, value in attrs:
1682: 1415: 3406: 72:             if value is None:
1683: 1416: 3407: 73:                 continue
1684: 1417: 3408: 74:             key = key.lower()
1685: 1418: 3409: 75:             if key in {"href", "src"}:
1686: 1419: 3410: 76:                 self.destinations.append(value.strip())
1687: 1420: 3411: 77:             elif key in {"id", "name"} and value.strip():
1688: 1421: 3412: 78:                 self.anchor_ids.add(value.strip())
1689: 1422: 3413: 79: 
1690: 1423: 3414: 80: 
1691: 1424: 3415: 81: def strip_code_regions(markdown: str) -> str:
1692: 1425: 3416: 82:     """Remove fenced and inline code before extracting Markdown links."""
1693: 1426: 3417: 83:     kept: list[str] = []
1694: 1427: 3418: 84:     fence_char: str | None = None
1695: 1428: 3419: 85:     fence_length = 0
1696: 1429: 3420: 86: 
1697: 1430: 3421: 87:     for line in markdown.splitlines():
1698: 1431: 3422: 88:         fence_match = FENCE_START.match(line)
1699: 1432: 3423: 89:         if fence_char is not None:
1700: 1433: 3424: 90:             if fence_match:
1701: 1434: 3425: 91:                 marker = fence_match.group(1)
1702: 1435: 3426: 92:                 if marker[0] == fence_char and len(marker) >= fence_length:
1703: 1436: 3427: 93:                     fence_char = None
1704: 1437: 3428: 94:                     fence_length = 0
1705: 1438: 3429: 95:             continue
1706: 1439: 3430: 96: 
1707: 1440: 3431: 97:         if fence_match:
1708: 1441: 3432: 98:             marker = fence_match.group(1)
1709: 1442: 3433: 99:             fence_char = marker[0]
1710: 1443: 3434: 100:             fence_length = len(marker)
1711: 1444: 3435: 101:             continue
1712: 1445: 3436: 102: 
1713: 1446: 3437: 103:         kept.append(INLINE_CODE.sub("", line))
1714: 1447: 3438: 104: 
1715: 1448: 3439: 105:     return "\n".join(kept)
1716: 1449: 3440: 106: 
1717: 1450: 3441: 107: 
1718: 1451: 3442: 108: 
1719: 1452: 3443: 109: def extract_html_destinations(markdown: str) -> tuple[list[str], set[str]]:
1720: 1453: 3444: 110:     """Extract raw HTML href/src destinations and explicit anchor IDs."""
1721: 1454: 3445: 111:     parser = AttributeParser()
1722: 1455: 3446: 112:     parser.feed(re.sub(r"<!--[\s\S]*?-->", "", strip_code_regions(markdown)))
1723: 1456: 3447: 113:     parser.close()
1724: 1457: 3448: 114:     return parser.destinations, parser.anchor_ids
1725: 1458: 3449: 115: 
1726: 1459: 3450: 116: 
1727: 1460: 3451: 117: def _heading_plain_text(text: str) -> str:
1728: 1461: 3452: 118:     """Reduce common inline Markdown constructs to visible heading text."""
1729: 1462: 3453: 119:     text = html.unescape(text)
1730: 1463: 3454: 120:     text = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", text)
1731: 1464: 3455: [Output truncated. Continue reading with offset: 121]
1732: 1465: 3456: 
1733: 1466: 3457: ---
1734: 1467: 3458: 
1735: 1468: 3459: ## Assistant
1736: 1469: 3460: 
1737: 1470: 3461: _Thinking:_
1738: 1471: 3462: 
1739: 1472: 3463: I need the resolution logic (relative to the containing file) and possibly treatment of `docs/...` paths. Let me read lines 121-260.
1740: 1473: 3464: 
1741: 1474: 3465: **Tool: read**
1742: 1475: 3466: 
1743: 1476: 3467: **Input:**
1744: 1477: 3468: ```json
1745: 1478: 3469: {
1746: 1479: 3470:   "limit": 150,
1747: 1480: 3471:   "offset": 121,
1748: 1481: 3472:   "path": "tools/repository-quality/validate_repository.py"
1749: 1482: 3473: }
1750: 1483: 3474: ```
1751: 1484: 3475: 
1752: 1485: 3476: Read file tools/repository-quality/validate_repository.py, lines 121-270
1753: 1486: 3477: 121:     text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
1754: 1487: 3478: 122:     text = re.sub(r"<[^>]+>", "", text)
1755: 1488: 3479: 123:     text = re.sub(r"[\x60*_~]", "", text)
1756: 1489: 3480: 124:     return text.strip()
1757: 1490: 3481: 125: 
1758: 1491: 3482: 126: 
1759: 1492: 3483: 127: def github_heading_slug(text: str) -> str:
1760: 1493: 3484: 128:     """Approximate GitHub's automatic heading slug for Unicode headings."""
1761: 1494: 3485: 129:     text = _heading_plain_text(text).lower()
1762: 1495: 3486: 130:     text = re.sub(r"[^\w\-\s]", "", text, flags=re.UNICODE)
1763: 1496: 3487: 131:     text = re.sub(r"\s+", "-", text.strip())
1764: 1497: 3488: 132:     return re.sub(r"-+", "-", text)
1765: 1498: 3489: 133: 
1766: 1499: 3490: 134: 
1767: 1500: 3491: 135: def _lines_without_fenced_code(markdown: str) -> list[str]:
1768: 1501: 3492: 136:     """Return Markdown lines with fenced code blocks removed."""
1769: 1502: 3493: 137:     kept: list[str] = []
1770: 1503: 3494: 138:     fence_char: str | None = None
1771: 1504: 3495: 139:     fence_length = 0
1772: 1505: 3496: 140: 
1773: 1506: 3497: 141:     for line in markdown.splitlines():
1774: 1507: 3498: 142:         match = FENCE_START.match(line)
1775: 1508: 3499: 143:         if fence_char is not None:
1776: 1509: 3500: 144:             if match:
1777: 1510: 3501: 145:                 marker = match.group(1)
1778: 1511: 3502: 146:                 if marker[0] == fence_char and len(marker) >= fence_length:
1779: 1512: 3503: 147:                     fence_char = None
1780: 1513: 3504: 148:                     fence_length = 0
1781: 1514: 3505: 149:             continue
1782: 1515: 3506: 150:         if match:
1783: 1516: 3507: 151:             marker = match.group(1)
1784: 1517: 3508: 152:             fence_char = marker[0]
1785: 1518: 3509: 153:             fence_length = len(marker)
1786: 1519: 3510: 154:             continue
1787: 1520: 3511: 155:         kept.append(line)
1788: 1521: 3512: 156: 
1789: 1522: 3513: 157:     return kept
1790: 1523: 3514: 158: 
1791: 1524: 3515: 159: 
1792: 1525: 3516: 160: def extract_anchor_ids(markdown: str) -> set[str]:
1793: 1526: 3517: 161:     """Collect GitHub-style heading slugs and explicit HTML/Markdown IDs."""
1794: 1527: 3518: 162:     lines = _lines_without_fenced_code(markdown)
1795: 1528: 3519: 163:     anchors: set[str] = set()
1796: 1529: 3520: 164:     duplicates: dict[str, int] = {}
1797: 1530: 3521: 165:     _, html_ids = extract_html_destinations(markdown)
1798: 1531: 3522: 166:     anchors.update(html_ids)
1799: 1532: 3523: 167: 
1800: 1533: 3524: 168:     for index, line in enumerate(lines):
1801: 1534: 3525: 169:         match = re.match(r"^\s{0,3}(#{1,6})\s+(.+?)\s*#*\s*$", line)
1802: 1535: 3526: 170:         heading_text = match.group(2) if match else None
1803: 1536: 3527: 171:         if heading_text is None and index + 1 < len(lines):
1804: 1537: 3528: 172:             if re.match(r"^\s{0,3}(=+|-+)\s*$", lines[index + 1]) and line.strip():
1805: 1538: 3529: 173:                 heading_text = line.strip()
1806: 1539: 3530: 174:         if not heading_text:
1807: 1540: 3531: 175:             continue
1808: 1541: 3532: 176: 
1809: 1542: 3533: 177:         explicit = re.search(r"\s*\{#([^}]+)\}\s*$", heading_text)
1810: 1543: 3534: 178:         if explicit:
1811: 1544: 3535: 179:             anchors.add(explicit.group(1))
1812: 1545: 3536: 180:             heading_text = heading_text[:explicit.start()]
1813: 1546: 3537: 181: 
1814: 1547: 3538: 182:         slug = github_heading_slug(heading_text)
1815: 1548: 3539: 183:         if not slug:
1816: 1549: 3540: 184:             continue
1817: 1550: 3541: 185:         occurrence = duplicates.get(slug, 0)
1818: 1551: 3542: 186:         duplicates[slug] = occurrence + 1
1819: 1552: 3543: 187:         anchors.add(slug if occurrence == 0 else f"{slug}-{occurrence}")
1820: 1553: 3544: 188: 
1821: 1554: 3545: 189:     return anchors
1822: 1555: 3546: 190: 
1823: 1556: 3547: 191: 
1824: 1557: 3548: 192: def extract_markdown_destinations(markdown: str) -> list[str]:
1825: 1558: 3549: 193:     """Extract Markdown destinations and bare HTTP(S) autolinks."""
1826: 1559: 3550: 194:     text = strip_code_regions(markdown)
1827: 1560: 3551: 195:     destinations: list[str] = []
1828: 1561: 3552: 196: 
1829: 1562: 3553: 197:     for match in INLINE_LINK.finditer(text):
1830: 1563: 3554: 198:         destinations.append(match.group(1) or match.group(2))
1831: 1564: 3555: 199: 
1832: 1565: 3556: 200:     for match in REFERENCE_LINK.finditer(text):
1833: 1566: 3557: 201:         destinations.append(match.group(1) or match.group(2))
1834: 1567: 3558: 202: 
1835: 1568: 3559: 203:     # GFM-style bare URLs are auto-linked by GitHub but are not captured by
1836: 1569: 3560: 204:     # inline/reference link patterns. Remove syntax already handled elsewhere
1837: 1570: 3561: 205:     # so a Markdown link or raw HTML href/src is not counted twice here.
1838: 1571: 3562: 206:     bare_text = INLINE_LINK.sub("", text)
1839: 1572: 3563: 207:     bare_text = REFERENCE_LINK.sub("", bare_text)
1840: 1573: 3564: 208:     bare_text = HTML_ATTRIBUTE.sub("", bare_text)
1841: 1574: 3565: 209:     bare_text = re.sub(r"<[^>\n]*>", "", bare_text)
1842: 1575: 3566: 210: 
1843: 1576: 3567: 211:     for match in BARE_HTTP_URL.finditer(bare_text):
1844: 1577: 3568: 212:         destination = match.group(0).rstrip(".,;:!?")
1845: 1578: 3569: 213:         while destination.endswith(")") and destination.count("(") < destination.count(")"):
1846: 1579: 3570: 214:             destination = destination[:-1]
1847: 1580: 3571: 215:         if destination and destination not in destinations:
1848: 1581: 3572: 216:             destinations.append(destination)
1849: 1582: 3573: 217: 
1850: 1583: 3574: 218:     # Markdown backslash escapes are not part of a URL/path component.
1851: 1584: 3575: 219:     return [
1852: 1585: 3576: 220:         re.sub(r"\\([\\*_{}\[\]()#+.!|>])", r"\1", item).strip()
1853: 1586: 3577: 221:         for item in destinations
1854: 1587: 3578: 222:     ]
1855: 1588: 3579: 223: 
1856: 1589: 3580: 224: def resolve_local_target(
1857: 1590: 3581: 225:     repository_root: Path, source_file: Path, destination: str
1858: 1591: 3582: 226: ) -> Path | None:
1859: 1592: 3583: 227:     """Return a local target candidate; anchor-only links resolve to source."""
1860: 1593: 3584: 228:     destination = destination.strip().strip("<>")
1861: 1594: 3585: 229:     if not destination:
1862: 1595: 3586: 230:         return None
1863: 1596: 3587: 231:     if destination.startswith("#"):
1864: 1597: 3588: 232:         return source_file.resolve()
1865: 1598: 3589: 233: 
1866: 1599: 3590: 234:     parsed = urlsplit(destination)
1867: 1600: 3591: 235:     if parsed.scheme or parsed.netloc:
1868: 1601: 3592: 236:         return None
1869: 1602: 3593: 237: 
1870: 1603: 3594: 238:     raw_path = unquote(parsed.path)
1871: 1604: 3595: 239:     if not raw_path:
1872: 1605: 3596: 240:         return None
1873: 1606: 3597: 241: 
1874: 1607: 3598: 242:     root = repository_root.resolve()
1875: 1608: 3599: 243:     source = source_file.resolve()
1876: 1609: [Output truncated. Continue reading with offset: 3600]
1877: 1610: 
1878: 1611: ---
1879: 1612: 
1880: 1613: ## Assistant
1881: 1614: 
1882: 1615: _Thinking:_
1883: 1616: 
1884: 1617: Let me continue reading to see the resolution logic and then the final R9.1 report sections. I'll skip ahead. The R9.1 final report is likely near the end of the file. Let me jump to a much higher offset. Let me check file end. Try offset 6000.
1885: 1618: 
1886: 1619: **Tool: read**
1887: 1620: 
1888: 1621: **Input:**
1889: 1622: ```json
1890: 1623: {
1891: 1624:   "limit": 300,
1892: 1625:   "offset": 3600,
1893: 1626:   "path": "docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-15/session-1e233303-bf6c-4529-8bf1-bdda2a00e270.md"
1894: 1627: }
1895: 1628: ```
1896: 1629: 
1897: 1630: Read file docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-15/session-1e233303-bf6c-4529-8bf1-bdda2a00e270.md, lines 3600-3899
1898: 1631: 3600: 244:     candidate = (
1899: 1632: 3601: 245:         root / raw_path.lstrip("/")
1900: 1633: 3602: 246:         if raw_path.startswith("/")
1901: 1634: 3603: 247:         else source.parent / raw_path
1902: 1635: 3604: 248:     )
1903: 1636: 3605: 249:     return candidate.resolve(strict=False)
1904: 1637: 3606: 250: 
1905: 1638: 3607: 251: 
1906: 1639: 3608: 252: def target_exists(target: Path) -> bool:
1907: 1640: 3609: 253:     if target.is_file():
1908: 1641: 3610: 254:         return True
1909: 1642: 3611: 255:     if target.is_dir():
1910: 1643: 3612: 256:         return (target / "README.md").is_file() or (target / "index.md").is_file()
1911: 1644: 3613: 257:     return False
1912: 1645: 3614: 258: 
1913: 1646: 3615: 259: 
1914: 1647: 3616: 260: def validate_repository(repository_root: Path) -> ValidationResult:
1915: 1648: 3617: 261:     root = repository_root.resolve()
1916: 1649: 3618: 262:     if not root.is_dir():
1917: 1650: 3619: 263:         raise ValueError(f"Repository root is not a directory: {root}")
1918: 1651: 3620: 264: 
1919: 1652: 3621: 265:     result = ValidationResult()
1920: 1653: 3622: 266:     ignored_parts = {".git", ".venv", "venv", "node_modules", "__pycache__"}
1921: 1654: 3623: 267: 
1922: 1655: 3624: 268:     markdown_paths = sorted(
1923: 1656: 3625: 269:         path for path in root.rglob("*.md")
1924: 1657: 3626: 270:         if not ignored_parts.intersection(path.relative_to(root).parts)
1925: 1658: 3627: [Output truncated. Continue reading with offset: 271]
1926: 1659: 3628: 
1927: 1660: 3629: ---
1928: 1661: 3630: 
1929: 1662: 3631: ## Assistant
1930: 1663: 3632: 
1931: 1664: 3633: _Thinking:_
1932: 1665: 3634: 
1933: 1666: 3635: Confirmed: relative destinations resolve against `source.parent` (the containing file). So an archive placed at repo root resolves `docs/00_CONTROL_CENTER/...` → root/docs/... which exists (fine), but links like `session-5442f41c...md` relative to the archive? Hmm, in R9's report the archive references `docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-11/session-...md` which from root resolves correctly. So what breaks?
1934: 1667: 3636: 
1935: 1668: 3637: Wait — the root-level copies are the OpenCode session exports; inside them there are markdown links/paths written as text? The validator strips code regions; paths inside code fences are ignored. But the transcripts contain many inline-code paths (stripped) and bare URLs. Hmm, but they also contain markdown-ish content like `[Output truncated...]`? Not links.
1936: 1669: 3638: 
1937: 1670: 3639: Actually, in a session export the *assistant's report* is embedded (not in a fence), so the report's markdown links are live. The R9 report references `.../infrastructure/sqlite_database.py` inside backticks (stripped), but also references things like `docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md` in backticks — stripped.
1938: 1671: 3640: 
1939: 1672: 3641: Hmm. But at repo root, a relative link `docs/...` from root works. Unless the report contains relative links like `SESSION_ARCHIVE/2026-12-11/session-xxx.md` — from root that's `root/SESSION_ARCHIVE/...` → missing. Or `2026-12-11/session-...md`.
1940: 1673: 3642: 
1941: 1674: 3643: Honestly, I don't need to identify each; the user reports 38 missing (9 older + 29 new). But I can add value by explaining the mechanism: an archive copied to the repository root changes the resolution base for every relative link inside it (validator resolves against the containing file, lines 244-249), so links that were valid under `docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-11/` become invalid at the root. That's a solid, source-verified mechanism (VERIFIED for the rule; the 29 count is CI-REPORTED).
1942: 1675: 3644: 
1943: 1676: 3645: Wait, careful: at deeper path `docs/.../2026-12-11/file.md`, a link `session-5442f41c...md` resolves to `.../2026-12-11/session-5442...md` which exists. At root, it resolves to `root/session-5442...md`, which also exists (root has three session files!). Hmm. But other links like `03_WORKBENCH/...` or `docs/05_SCHEMAS/...`?
1944: 1677: 3646: 
1945: 1678: 3647: Let me just check whether the root copies contain markdown links with relative paths that would break at root. I could sample: check for a link like `](LICENSE)` or `](docs/...)`. Rather than guess, I can count occurrences of `](` in the root session files... that requires reading. Too heavy.
1946: 1679: 3648: 
1947: 1680: 3649: Actually I can verify a concrete signal: does the root copy exist for only 3 of the sessions? Root has session-3f0afeac, session-5442f41c, session-dcfaeca0. Those are R8-review, R8, R9. And SESSION_ARCHIVE has 11. So 3 root copies.
1948: 1681: 3650: 
1949: 1682: 3651: Hmm, why would R9 introduce 29? Because the R9 archive (19541 lines) contains the R9 report plus the *entire* embedded R7/R8 reports and mission text, all with links. When placed at root, all those links resolve relative to root. The R8 archive, when placed at root too, would similarly break.
1950: 1683: 3652: 
1951: 1684: 3653: Hmm, but "9 older occurrences" pre-existed at the pinned SHA e3db09eb (before R9 archive). The user says the 29 new ones were "introduced by the Revision 9 archive".
1952: 1685: 3654: 
1953: 1686: 3655: I should not over-claim per-link analysis. I'll state: CI-REPORTED 38 missing relative targets (9 older + 29 new from the R9 archive), 38 > 9 consistent with the root-level placement of the R9 transcript; per-link source lines: UNVERIFIED, with the exact operator capture procedure and the resolution-base mechanism (VERIFIED from validator lines 242-249).
1954: 1687: 3656: 
1955: 1688: 3657: Note also: I must be careful the count "38 missing" ≠ "38 distinct files". Provide both interpretations as UNVERIFIED.
1956: 1689: 3658: 
1957: 1690: 3659: Now let me verify job_center_page.py lines for notice/tooltip to keep citations accurate (R9 cited :88-91, :242-246, :85, :245, :18-19). Quick read of that file region.
1958: 1691: 3660: 
1959: 1692: 3661: Also test_job_center_page.py lines 175-196 and 458-483.
1960: 1693: 3662: 
1961: 1694: 3663: Let me read those two files partially.
1962: 1695: 3664: 
1963: 1696: 3665: **Tool: read**
1964: 1697: 3666: 
1965: 1698: 3667: **Input:**
1966: 1699: 3668: ```json
1967: 1700: 3669: {
1968: 1701: 3670:   "limit": 40,
1969: 1702: 3671:   "offset": 78,
1970: 1703: 3672:   "path": "src/quantforge_workbench/ui/pages/job_center_page.py"
1971: 1704: 3673: }
1972: 1705: 3674: ```
1973: 1706: 3675: 
1974: 1707: 3676: Read file src/quantforge_workbench/ui/pages/job_center_page.py, lines 78-117
1975: 1708: 3677: 78: QLabel[run_role="detail"] { color: #aab2bd; }
1976: 1709: 3678: 79: QLabel[run_role="error"] { color: #c96f6f; }
1977: 1710: 3679: 80: QLabel#job_empty_state { color: #aab2bd; }
1978: 1711: 3680: 81: QLabel#job_session_notice { color: #98a0aa; }
1979: 1712: 3681: 82: """
1980: 1713: 3682: 83: 
1981: 1714: 3683: 84: #: Truthful empty state (section 2.2 — exact mandated text).
1982: 1715: 3684: 85: EMPTY_STATE_TEXT = "No jobs have been run in this session."
1983: 1716: 3685: 86: 
1984: 1717: 3686: 87: #: The session-only limitation, visible in the UI (sections 2.2 and 5).
1985: 1718: 3687: 88: SESSION_NOTICE_TEXT = (
1986: 1719: 3688: 89:     "History is held in memory for this application session only; it "
1987: 1720: 3689: 90:     "is not persisted."
1988: 1721: 3690: 91: )
1989: 1722: 3691: 92: 
1990: 1723: 3692: 93: 
1991: 1724: 3693: 94: def _format_moment(moment) -> str:
1992: 1725: 3694: 95:     """Operator-visible timestamp rendering; None becomes an em dash."""
1993: 1726: 3695: 96:     if moment is None:
1994: 1727: 3696: 97:         return "—"
1995: 1728: 3697: 98:     return format_checked_at(moment)
1996: 1729: 3698: 99: 
1997: 1730: 3699: 100: 
1998: 1731: 3700: 101: def _format_duration(duration_seconds: float | None) -> str:
1999: 1732: 3701: 102:     if duration_seconds is None:
2000: 1733: 3702: 103:         return "Duration: —"
2001: 1734: 3703: 104:     return f"Duration: {duration_seconds:.3f} s"
2002: 1735: 3704: 105: 
2003: 1736: 3705: 106: 
2004: 1737: 3706: 107: class JobCenterPage(QWidget):
2005: 1738: 3707: 108:     """The Job Center: one registered task, explicit runs, real history."""
2006: 1739: 3708: 109: 
2007: 1740: 3709: 110:     def __init__(
2008: 1741: 3710: 111:         self,
2009: 1742: 3711: 112:         parent: QWidget | None = None,
2010: 1743: 3712: 113:         controller: JobController | None = None,
2011: 1744: 3713: 114:     ) -> None:
2012: 1745: 3714: 115:         super().__init__(parent)
2013: 1746: 3715: 116:         self.setObjectName("job_center_page")
2014: 1747: 3716: 117:         self.setProperty("nav_id", "job_center")
2015: 1748: 3717: [Output truncated. Continue reading with offset: 118]
2016: 1749: 3718: 
2017: 1750: 3719: **Tool: read**
2018: 1751: 3720: 
2019: 1752: 3721: **Input:**
2020: 1753: 3722: ```json
2021: 1754: 3723: {
2022: 1755: 3724:   "limit": 30,
2023: 1756: 3725:   "offset": 168,
2024: 1757: 3726:   "path": "tests/workbench/test_job_center_page.py"
2025: 1758: 3727: }
2026: 1759: 3728: ```
2027: 1760: 3729: 
2028: 1761: 3730: Read file tests/workbench/test_job_center_page.py, lines 168-197
2029: 1762: 3731: 168:         button.click()  # type: ignore[union-attr]
2030: 1763: 3732: 169:         pump()
2031: 1764: 3733: 170: 
2032: 1765: 3734: 171: 
2033: 1766: 3735: 172: class EmptyStateTests(PageHarness):
2034: 1767: 3736: 173:     """AC-010: truthful empty state; nothing auto-runs."""
2035: 1768: 3737: 174: 
2036: 1769: 3738: 175:     def test_empty_state_text_is_exact_and_visible(self) -> None:
2037: 1770: 3739: 176:         page = self.build_page(self.build_controller(lambda: make_snapshot()))
2038: 1771: 3740: 177:         empty = self.widget(page, "job_empty_state")
2039: 1772: 3741: 178:         self.assertIsNotNone(empty)
2040: 1773: 3742: 179:         self.assertEqual(empty.text(), EMPTY_STATE_TEXT)
2041: 1774: 3743: 180:         self.assertEqual(
2042: 1775: 3744: 181:             EMPTY_STATE_TEXT, "No jobs have been run in this session."
2043: 1776: 3745: 182:         )
2044: 1777: 3746: 183:         self.assertTrue(empty.isVisible())
2045: 1778: 3747: 184:         self.assertEqual(self.run_rows(page), 0)
2046: 1779: 3748: 185: 
2047: 1780: 3749: 186:     def test_session_only_notice_is_visible_and_exact(self) -> None:
2048: 1781: 3750: 187:         page = self.build_page(self.build_controller(lambda: make_snapshot()))
2049: 1782: 3751: 188:         notice = self.widget(page, "job_session_notice")
2050: 1783: 3752: 189:         self.assertIsNotNone(notice)
2051: 1784: 3753: 190:         self.assertEqual(notice.text(), SESSION_NOTICE_TEXT)
2052: 1785: 3754: 191:         self.assertEqual(
2053: 1786: 3755: 192:             SESSION_NOTICE_TEXT,
2054: 1787: 3756: 193:             "History is held in memory for this application session only; "
2055: 1788: 3757: 194:             "it is not persisted.",
2056: 1789: 3758: 195:         )
2057: 1790: 3759: 196:         self.assertTrue(notice.isVisible())
2058: [Output truncated. Continue reading with offset: 1791]
2059: 
2060: ---
2061: 
2062: ## Assistant
2063: 
2064: _Thinking:_
2065: 
2066: This session file is an enormous nested log. I need the final R9.2 plan (the assistant's final output in that session). Let me find the end of the file. Let me probe offsets far ahead. The file might be ~10000+ lines. Let me check by reading with a big offset.
2067: 
2068: Actually the outer file line numbering goes 1..831 shown first, then offset 832 showed outer lines 832-1390, with embedded content lines up to 3759. The embedded content at outer line 1390 is embedded line 3759 — so ratio ~2.7. If embedded R9.1 report ended around embedded line 19541 within session-1e233303... but that's the inner-inner file. The outer file's embedded content includes the entire inner session (which itself had ~6000 outer lines?). Ugh.
2069: 
2070: Better: probe the end of the file directly. Let me read with offset like 8000 and see.
2071: 
2072: **Tool: read**
2073: 
2074: **Input:**
2075: ```json
2076: {
2077:   "limit": 400,
2078:   "offset": 1791,
2079:   "path": "docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-15/session-0858d03e-9ce1-4562-b051-d93e0bbe762b.md"
2080: }
2081: ```
2082: 
2083: Read file docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-15/session-0858d03e-9ce1-4562-b051-d93e0bbe762b.md, lines 1791-2190
2084: 1791: 3760: 197: 
2085: 1792: 3761: [Output truncated. Continue reading with offset: 198]
2086: 1793: 3762: 
2087: 1794: 3763: ---
2088: 1795: 3764: 
2089: 1796: 3765: ## Assistant
2090: 1797: 3766: 
2091: 1798: 3767: _Thinking:_
2092: 1799: 3768: 
2093: 1800: 3769: Verified the exact strings and the pinning test assertions (lines 180-182, 191-195). Good — F-01 corrections remain accurate.
2094: 1801: 3770: 
2095: 1802: 3771: Now let me check the tooltip lines ~235-250 of job_center_page.py to confirm "Nothing is persisted."
2096: 1803: 3772: 
2097: 1804: 3773: Also check Execution Addendum for version (1.0.2) and the 26-path gate, and Owner Approval Record version 1.2.0 — to keep governance record statements accurate. Quick targeted reads: grep-like by reading first ~60 lines of each.
2098: 1805: 3774: 
2099: 1806: 3775: Let me do:
2100: 1807: 3776: - job_center_page.py 230-260
2101: 1808: 3777: - QF-WB1-M04-EXECUTION-ADDENDUM-001.md first 40 lines
2102: 1809: 3778: - QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_OWNER_APPROVAL_FA.md first 40 lines
2103: 1810: 3779: 
2104: 1811: 3780: **Tool: read**
2105: 1812: 3781: 
2106: 1813: 3782: **Input:**
2107: 1814: 3783: ```json
2108: 1815: 3784: {
2109: 1816: 3785:   "limit": 30,
2110: 1817: 3786:   "offset": 232,
2111: 1818: 3787:   "path": "src/quantforge_workbench/ui/pages/job_center_page.py"
2112: 1819: 3788: }
2113: 1820: 3789: ```
2114: 1821: 3790: 
2115: 1822: 3791: Read file src/quantforge_workbench/ui/pages/job_center_page.py, lines 232-261
2116: 1823: 3792: 232:         capabilities.setProperty("run_role", "detail")
2117: 1824: 3793: 233:         capabilities.setWordWrap(True)
2118: 1825: 3794: 234:         column.addWidget(capabilities)
2119: 1826: 3795: 235: 
2120: 1827: 3796: 236:         button = QPushButton("Run diagnostics")
2121: 1828: 3797: 237:         button.setObjectName(
2122: 1829: 3798: 238:             "run_diagnostics_button" if index == 0
2123: 1830: 3799: 239:             else f"run_diagnostics_button_{index}"
2124: 1831: 3800: 240:         )
2125: 1832: 3801: 241:         button.setProperty("role", "job_action")
2126: 1833: 3802: 242:         button.setToolTip(
2127: 1834: 3803: 243:             "Explicitly run the registered in-process diagnostics task "
2128: 1835: 3804: 244:             "once. At most one run is active; a second start while a run "
2129: 1836: 3805: 245:             "is active is rejected as BLOCKED. Nothing is persisted."
2130: 1837: 3806: 246:         )
2131: 1838: 3807: 247:         button.clicked.connect(self._make_run_handler(definition.job_id))
2132: 1839: 3808: 248:         button_row = QHBoxLayout()
2133: 1840: 3809: 249:         button_row.setContentsMargins(0, 4, 0, 0)
2134: 1841: 3810: 250:         button_row.addWidget(button, 0)
2135: 1842: 3811: 251:         button_row.addStretch(1)
2136: 1843: 3812: 252:         column.addLayout(button_row)
2137: 1844: 3813: 253:         return card
2138: 1845: 3814: 254: 
2139: 1846: 3815: 255:     def _make_run_handler(self, job_id: str):
2140: 1847: 3816: 256:         def handler(_checked: bool = False) -> None:
2141: 1848: 3817: 257:             # GUI thread only; the controller enforces single-active-run.
2142: 1849: 3818: 258:             self._controller.start_run(job_id=job_id)
2143: 1850: 3819: 259: 
2144: 1851: 3820: 260:         return handler
2145: 1852: 3821: 261: 
2146: 1853: 3822: [Output truncated. Continue reading with offset: 262]
2147: 1854: 3823: 
2148: 1855: 3824: **Tool: read**
2149: 1856: 3825: 
2150: 1857: 3826: **Input:**
2151: 1858: 3827: ```json
2152: 1859: 3828: {
2153: 1860: 3829:   "limit": 45,
2154: 1861: 3830:   "path": "docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_OWNER_APPROVAL_FA.md"
2155: 1862: 3831: }
2156: 1863: 3832: ```
2157: 1864: 3833: 
2158: 1865: 3834: Read file docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_OWNER_APPROVAL_FA.md, lines 1-45
2159: 1866: 3835: 1: # QUANTFORGE Workbench — WB1-M04 Owner Approval Record
2160: 1867: 3836: 2: 
2161: 1868: 3837: 3: - Document ID: QF-WB1-M04-AUTH-001
2162: 1869: 3838: 4: - Version: 1.2.0
2163: 1870: 3839: 5: - Status: **OWNER APPROVED / OPENCODE M04 EXECUTION AUTHORIZED / INTEGRATION AFTER ALICE REVIEW UNDER QF-GOV-002**
2164: 1871: 3840: 6: - Original Mission approval date: 2026-12-08
2165: 1872: 3841: 7: - Execution-method approval date: 2026-12-10
2166: 1873: 3842: 8: - Project Owner: Taha
2167: 1874: 3843: 9: - Technical authority: Alice, CTO / Chief Architect
2168: 1875: 3844: 10: - Canonical repository: `tahanazliyan/QUANTFORGE-CISD`
2169: 1876: 3845: 11: - Routine development branch: `assistant/direct-development`
2170: 1877: 3846: 12: 
2171: 1878: 3847: 13: ## 1. Exact Owner acceptance
2172: 1879: 3848: 14: 
2173: 1880: 3849: 15: The Project Owner explicitly submitted the following approval statement in this conversation:
2174: 1881: 3850: 16: 
2175: 1882: 3851: 17: ```text
2176: 1883: 3852: 18: APPROVED — ACCEPT WB1-M04 MISSION v0.1.0
2177: 1884: 3853: 19: ```
2178: 1885: 3854: 20: 
2179: 1886: 3855: 21: This record accepts the exact technical Mission Brief below, without changing its technical scope:
2180: 1887: 3856: 22: 
2181: 1888: 3857: 23: - Document: `docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md`
2182: 1889: 3858: 24: - Document ID: `QF-WB1-M04-001`
2183: 1890: 3859: 25: - Version: `0.1.0`
2184: 1891: 3860: 26: - Approved Git blob SHA at the time of acceptance: `3a8445a6fde958d41a9ad2906f8b550b69392edb`
2185: 1892: 3861: 27: - Acceptance scope: Sections 1–10, 22 acceptance criteria (AC-001–AC-022), and exact 26-path allowlist (20 CREATE + 6 MODIFY).
2186: 1893: 3862: 28: 
2187: 1894: 3863: 29: The approved Mission Brief is retained as the immutable technical proposal. This record captures the later Owner disposition; the Mission Brief itself is not edited to rewrite its original review history.
2188: 1895: 3864: 30: 
2189: 1896: 3865: 31: ## 2. Authorization granted
2190: 1897: 3866: 32: 
2191: 1898: 3867: 33: ### 2.1 Historical v1.0.0 Arena authorization — superseded for active M04 execution
2192: 1899: 3868: 34: 
2193: 1900: 3869: 35: The 2026-12-08 authorization for sanitized Arena input preparation and ZIP-only production is retained as historical provenance. It is superseded for WB1-M04 by the Owner's 2026-12-10 execution-method decision recorded in QF-WB1-M04-EXEC-ADD-001 v1.0.0. No Arena ZIP was accepted or integrated under the former authorization.
2194: 1901: 3870: 36: 
2195: 1902: 3871: 37: ### 2.2 Current v1.1.0 OpenCode authorization
2196: 1903: 3872: 38: 
2197: 1904: 3873: 39: Alice is authorized to:
2198: 1905: 3874: 40: 
2199: 1906: 3875: 41: 1. Use the local OpenCode v2.5.1 project session and the three QF agents for WB1-M04 only.
2200: 1907: 3876: 42: 2. Permit qf-implementer edits only to the exact 26 paths in Mission v0.1.0; qf-planner and qf-reviewer remain read-only.
2201: 1908: 3877: 43: 3. Complete the fresh repository preflight and Python/PySide6 test baseline before the first M04 source edit.
2202: 1909: 3878: 44: 4. Independently review and validate the complete implementation diff and evidence.
2203: 1910: 3879: 45: 5. Integrate a fully reviewed and validated bounded result directly on assistant/direct-development under QF-GOV-002, with one coherent commit and exact-SHA CI verification.
2204: 1911: 3880: [Output truncated. Continue reading with offset: 46]
2205: 1912: 3881: 
2206: 1913: 3882: ---
2207: 1914: 3883: 
2208: 1915: 3884: ## Assistant
2209: 1916: 3885: 
2210: 1917: 3886: _Thinking:_
2211: 1918: 3887: 
2212: 1919: 3888: Confirmed tooltip text at :242-246 and Owner Approval Record v1.2.0 with 26-path approval. Good.
2213: 1920: 3889: 
2214: 1921: 3890: Now I have enough evidence. Also confirm Execution Addendum version 1.0.2 quickly? The R9 report cites 1.0.3 as proposed. I'll cite "v1.0.2 (as referenced in R9)" — but better verify. Let me read its header (first 20 lines).
2215: 1922: 3891: 
2216: 1923: 3892: Also, job_models.py ALLOWED_TRANSITIONS lines 82-93 — verify to state M03 matrix precisely (important for F-30 PREPARED settlement legality). Let me read that region.
2217: 1924: 3893: 
2218: 1925: 3894: Parallel: addendum header + job_models.py 70-100.
2219: 1926: 3895: 
2220: 1927: 3896: **Tool: read**
2221: 1928: 3897: 
2222: 1929: 3898: **Input:**
2223: 1930: 3899: ```json
2224: 1931: [Output truncated. Continue reading with offset: 3900]
2225: 1932: 
2226: 1933: ---
2227: 1934: 
2228: 1935: ## Assistant
2229: 1936: 
2230: 1937: _Thinking:_
2231: 1938: 
2232: 1939: Continue reading further. I need the final R9.1 plan. Let me jump ahead to see the end of the file. Let me try offset 5000.
2233: 1940: 
2234: 1941: Actually the file may be ~5000-6000 lines. Let me check by reading offset 4800.
2235: 1942: 
2236: 1943: **Tool: read**
2237: 1944: 
[Output truncated. Continue reading with offset: 2238]

---

## Assistant

_Thinking:_

This is deeply nested and enormous. I have the essential canonical R9 content already: 22 ACs, E.1 mapping, E.2 27-path matrix, E.5, E.6 G1-G7, F disposition, and some C9/C10 details. I need the R9.3 plan's specific state machine (P1/P2/P3, C3.1, C9, C10, quarantine, entry latch) and the actual R9.3 report. Rather than crawl the entire nested log, let me directly read the canonical source files and the canonical governance docs, and construct the R9.4 plan from those plus the R9.3 content I've seen.

But the user says "Inspect the existing JobController, Worker, QThread, main_window Close Guard, SQLite design and all tests referenced by the current 27-path proposal." So I should read:
- src/quantforge_workbench/job_controller.py
- src/quantforge_workbench/ui/main_window.py
- src/quantforge_workbench/ui/pages/job_center_page.py (already partly seen)
- tests/workbench/test_job_controller.py
- tests/workbench/test_job_center_page.py
- domain/job_models.py (transitions)
- diagnostics.py
- app.py

And canonical docs:
- Mission 03 (lifecycle contract)
- Mission 04 (ACs)
- Owner Approval
- Addendum
- governance docs

Let me read the key source files. Let me glob src.

The archive is a deeply nested session log. I have the canonical R9 AC/matrix content. Now let me inspect the actual source files and canonical documents directly.



**Tool: glob**

**Input:**
```json
{
  "pattern": "src/quantforge_workbench/**/*.py"
}
```

C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\__main__.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\__init__.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\job_controller.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\ui\__init__.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\ui\main_window.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\ui\navigation.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\app.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\diagnostics.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\ui\pages\module_placeholder_page.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\domain\capability_registry.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\ui\pages\job_center_page.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\ui\pages\dashboard_page.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\ui\pages\system_status_page.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\ui\pages\__init__.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\domain\job_registry.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\domain\job_models.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\domain\__init__.py

**Tool: glob**

**Input:**
```json
{
  "pattern": "tests/**/*.py"
}
```

C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\tests\__init__.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\tests\workbench\__init__.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\tests\workbench\test_ui_smoke.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\tests\workbench\test_job_models.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\tests\workbench\test_job_controller.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\tests\workbench\test_job_center_page.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\tests\workbench\test_diagnostics.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\tests\workbench\test_capability_registry.py

---

## Assistant

_Thinking:_

Let me read the key source files: job_controller.py (full), job_models.py (transitions), diagnostics.py, main_window.py (close guard), and the relevant test files. Let me read them.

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

---

## Assistant

_Thinking:_

Now I have the actual JobController. Key facts:
- `_DiagnosticsWorker` is a QObject with `run` slot connected to `thread.started`.
- `run()` calls `self.started.emit(...)` then callable, then emits succeeded/failed. No mailbox currently.
- `_launch_worker`: constructs worker, QThread, moveToThread, connect started->run, connects signals, thread.finished->worker.deleteLater, thread.finished->_on_thread_finished, thread.start().
- `_on_thread_finished`: clears refs, deleteLater thread, settles non-terminal -> INDETERMINATE, clears active.
- `is_active()` returns `_active_run_id is not None`.

Now the Close Guard in main_window.py. Let me read it. Also job_models.py transitions and diagnostics.py. And tests. Let me read main_window.py, job_models.py.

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

---

## Assistant

_Thinking:_

Now I have the actual close guard and lifecycle. Key facts:
- `is_active()` returns `_active_run_id is not None`. The close guard blocks while active.
- M03 transitions: PREPARED→RUNNING, PREPARED→INDETERMINATE; RUNNING→PASSED/FAILED/INDETERMINATE. No PREPARED→FAILED. Terminal states immutable.
- INDETERMINATE requires finished_at and no result; started_at allowed (optional) — note: `_require_incomplete` applies only to PREPARED. For INDETERMINATE: requires finished_at, no result. started_at/duration optional. So settling PREPARED→INDETERMINATE without started_at is legal.

Now let me read diagnostics.py and app.py briefly, plus tests (test_job_controller.py) to understand existing tests. And the job_center_page and test_job_center_page. And the canonical Mission 03/04 for lifecycle wording and ACs. Given the size, let me prioritize:
- Mission 04 (ACs) — I have AC titles from E.1 but need exact wording? The plan says "exact Mission wording" preserved. I have E.1 table with abbreviated AC descriptions. I'll reference AC IDs and short descriptions from E.1. But I should read Mission 04 to get exact AC text for the traceability table. Let me read it (382 lines).
- Mission 03 for lifecycle contract.
- Execution Addendum.
- Governance docs.

Let me read Mission 04 and Mission 03.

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

Now I have exact ACs and allowlist (26 paths). The 27th path is `tests/workbench/test_job_center_page.py` proposed MODIFY in Mission v0.2.0 (not approved).

Now let me read Mission 03 to get the exact M03 lifecycle wording (especially §4 and §3.3), and the Execution Addendum. And governance docs. Let me read Mission 03 and the Addendum.

**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER\\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_03_FA.md"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_03_FA.md, lines 1-333
1: # QUANTFORGE Workbench — Stage 1 / Mission 03
2: 
3: - Document ID: QF-WB1-M03-001
4: - Version: 1.0.3
5: - Status: **OWNER ACCEPTED / MISSION CLOSED; AC-016 VERIFIED / PASS; PAYLOAD INTEGRATED**
6: - Parent program: QF-WB-6-001 v1.0.5 — OWNER APPROVED / ACTIVE
7: - Previous Mission: WB1-M02 — ACCEPTED / INTEGRATED
8: - Mission authority: Alice, CTO / Chief Architect
9: - Product Owner and final authority: Taha
10: - Execution producer: Arena Workspace (bounded execution; ZIP delivery only)
11: - Repository: tahanazliyan/QUANTFORGE-CISD
12: - Canonical branch: assistant/direct-development
13: - Target platform: Windows 10 Pro 22H2 x64 (owner-reported build 19045)
14: - Python baseline: >=3.11,<3.15
15: - UI baseline: PySide6 6.12.0 / Qt Widgets
16: - Design baseline at draft registration: 1eed50e36228d561f6408e2181e4885197efbef0
17: 
18: > **Current disposition (2026-12-08): OWNER ACCEPTED / MISSION CLOSED; AC-016 VERIFIED / PASS; PAYLOAD INTEGRATED.** The technical scope below is the approved Mission contract. Dispatch and execution instructions in earlier sections are retained as historical process records; §17 is the authoritative final acceptance record. No `main` release or trading authorization is implied.
19: 
20: ---
21: 
22: ## 1. Objective and boundary
23: 
24: Deliver the first truthful Workbench Job Center with one real, bounded, in-process Workbench task and an observable execution lifecycle. The initial production task reuses the accepted WB1-M02 diagnostics collector:
25: 
26: - Job ID: **workbench.runtime_diagnostics**
27: - Job version: **1.0.0**
28: - Executor kind: fixed **IN_PROCESS_DIAGNOSTICS**
29: - Callable: the existing quantforge_workbench.diagnostics.collect_diagnostics
30: - Parameters: none
31: - Output contract: one valid immutable DiagnosticsSnapshot
32: 
33: The user must explicitly start the task. The page records the actual run, its state, timestamps, duration and result. No historical or demo rows may be fabricated.
34: 
35: The Job Center is a **cross-cutting Workbench control-plane page**, not an eighth capability domain. It must not be added to or used to mutate the seven-record CAPABILITIES registry. The seven capability cards and statuses remain unchanged.
36: 
37: This Mission is deliberately not a generic process runner, arbitrary task scheduler or implementation of the Local Execution Control (LOC-1) PowerShell supervisor. It provides only the first safe in-process task integration required to prove a real lifecycle in the Workbench UI.
38: 
39: ## 2. Required user-visible result
40: 
41: ### 2.1 Navigation
42: 
43: Add one first-class Job Center navigation entry immediately after Dashboard. Preserve the relative order and labels of all nine existing entries. The application therefore has ten navigation entries after this Mission:
44: 
45: 1. Dashboard
46: 2. Job Center
47: 3. The existing seven capability-domain entries, in their current order
48: 4. System Status
49: 
50: Job Center is not a capability record and must not change the Dashboard's seven-card inventory.
51: 
52: ### 2.2 Job Center page
53: 
54: The page must display:
55: 
56: - One registered task: Local Runtime Diagnostics.
57: - Its stable job ID and version.
58: - A keyboard-accessible Run diagnostics action.
59: - A truthful empty state before the first run: No jobs have been run in this session.
60: - A session-only history of actual run records.
61: - For each run: run ID, job ID/version, lifecycle state, created/started/finished timestamps, duration, result summary and safe error detail where applicable.
62: - A clear notice: History is held in memory for this application session only; it is not persisted.
63: 
64: The initial page must not display fabricated queue depth, success rates, throughput, durations, job counts, progress percentages or pre-populated run history. Do not add a progress bar for the short diagnostic task.
65: 
66: ### 2.3 Result presentation
67: 
68: The task output is the existing WB1-M02 DiagnosticsSnapshot. Display its overall Runtime Health (HEALTHY, DEGRADED or NOT READY) and derived PASS/UNKNOWN/FAIL counts as a task result, not as the Job lifecycle state.
69: 
70: The distinction is mandatory:
71: 
72: - Job state PASSED means the task ran and returned a structurally valid DiagnosticsSnapshot.
73: - Runtime Health may independently be HEALTHY, DEGRADED or NOT READY.
74: - A valid diagnostics run that discovers a failing runtime check is still a successfully executed job; it must show Job PASSED and Runtime Health NOT READY, not hide or rewrite the diagnostic result.
75: - An execution exception is a Job FAILED.
76: - A missing, malformed or unverifiable worker result is INDETERMINATE, never PASSED.
77: 
78: Dashboard and System Status remain unchanged; their WB1-M02 Refresh actions remain synchronous and independent. Do not add implicit cross-page refresh coupling.
79: 
80: ## 3. Job definition and lifecycle contract
81: 
82: ### 3.1 Immutable definition
83: 
84: The production registry contains exactly one immutable definition:
85: 
86: | Field | Required value |
87: |---|---|
88: | job_id | workbench.runtime_diagnostics |
89: | version | 1.0.0 |
90: | title | Local Runtime Diagnostics |
91: | executor_kind | IN_PROCESS_DIAGNOSTICS |
92: | callable | Existing collect_diagnostics |
93: | parameter schema | Empty; no user-supplied parameters |
94: | output type | DiagnosticsSnapshot |
95: | network capability | false |
96: | MT5/broker capability | false |
97: | filesystem-write capability | false |
98: | subprocess/shell capability | false |
99: 
100: The registry is a fixed, immutable tuple. No dynamic module loading, user-defined callable, script path, shell text, executable path, command string or arbitrary parameter dictionary is accepted.
101: 
102: ### 3.2 Run identity and record
103: 
104: Every explicit start creates a fresh unique run ID. A run record is typed and immutable and contains at least:
105: 
106: - run UUID;
107: - immutable job ID and version;
108: - lifecycle state;
109: - timezone-aware local created/started/finished timestamps;
110: - elapsed duration measured with a monotonic clock;
111: - typed diagnostics result when available;
112: - concise safe summary and safe error detail.
113: 
114: Never place exception messages, stack traces, usernames, hostnames, personal paths, environment values or secrets in the visible record. A safe error may identify the exception class only.
115: 
116: ### 3.3 Lifecycle states
117: 
118: The production v1 lifecycle is intentionally small:
119: 
120: | State | Meaning |
121: |---|---|
122: | PREPARED | Explicit start accepted and a run record created; worker not yet confirmed running |
123: | RUNNING | The single registered task is executing in its worker thread |
124: | PASSED | Task completed and its DiagnosticsSnapshot output passed structural/type validation |
125: | FAILED | The task raised an execution exception; safe failure evidence is retained |
126: | BLOCKED | Execution was not started because a required precondition failed or another run is still active |
127: | INDETERMINATE | Worker/result termination or output evidence is incomplete, malformed or inconsistent |
128: 
129: There is no queue. At most one run may be active. A second start request while a run is active is rejected as BLOCKED; it must not start another worker or silently queue work.
130: 
131: CANCELLED and TIMED_OUT are not claimed or exposed as working controls in this Mission. The only production task is short, local and bounded, with no user cancellation action. Future long-running or cancellable jobs require their own explicit timeout/cooperative-cancellation contract before these states or controls are enabled. Never use QThread.terminate().
132: 
133: ### 3.4 Retry semantics
134: 
135: No automatic retry. After a terminal result the operator may explicitly start a new run, which receives a new run ID and timestamps. A new run never overwrites or mutates a prior record.
136: 
137: ## 4. Execution and thread ownership
138: 
139: - The GUI thread owns WorkbenchMainWindow, the Job Center page, JobController, the in-memory run history and all presentation state.
140: - Execute the registered callable in one dedicated Qt worker thread using a worker QObject moved to a QThread.
141: - The worker receives only the fixed registered callable and no UI object or widget reference.
142: - The worker emits typed success/failure signals. The controller consumes them in the GUI thread and updates immutable run records; all UI updates happen on the GUI thread.
143: - At most one worker thread may be active. Do not introduce a thread pool, multiple concurrent workers, queue scheduler or background service.
144: - Keep strong references to the QThread and worker until the thread has actually finished. Connect cleanup to the real thread-finished signal.
145: - Do not let a worker mutate UI objects, the run-history collection or controller state directly.
146: - Do not start a job at application import or startup. Only the operator's explicit button click may start it.
147: - If the user attempts to close the main window while a worker is still active, do not destroy the running QThread or force-terminate it. Reject/defer close with a clear operator message until the bounded task finishes and thread cleanup is confirmed.
148: - Unexpected worker termination or malformed/missing output is INDETERMINATE; it is not a success.
149: 
150: The worker executes the existing M02 collector exactly once per run. Do not duplicate its checks or alter its aggregation semantics.
151: 
152: ## 5. In-memory history and M04 boundary
153: 
154: - Keep at most 50 run records in memory.
155: - When the bound is reached, evict the oldest terminal record only. Never evict an active record.
156: - History exists only for the current process lifetime and is lost on normal application close/restart.
157: - No SQLite, database, filesystem persistence, settings, Event Log, Audit Log, structured append-only event store or history export is included.
158: - M04 remains the separate Mission for SQLite, settings and Event/Audit Log. M03 must not create a temporary persistence layer that M04 would need to replace.
159: - The session-only limitation must be visible in the UI and recorded in the Mission Report.
160: 
161: ## 6. Technical constraints and non-goals
162: 
163: - Continue Python Core + PySide6 Qt Widgets and existing dependencies only.
164: - Use standard-library dataclasses/enums/UUID/time primitives and existing Qt threading primitives.
165: - Preserve pyproject.toml, Python range, project version and PySide6==6.12.0.
166: - No new third-party dependencies.
167: - No SQLite, persistence, settings, Event/Audit Log, scheduler or Job Center export.
168: - No PowerShell supervisor, LOC-1/LOC-2 implementation, external script execution, subprocess, shell, os.system, command runner, dynamic code loading or user-provided executable path.
169: - No network, cloud, telemetry, Git/GitHub, repository scan or Arena package inspection.
170: - No arbitrary task registration, runtime job-definition mutation, user-defined script or user-supplied task parameters.
171: - No MT5, broker, account, market data, trading, signal or order-submission behavior.
172: - Do not add or modify the seven capability-domain registry entries or infer that any capability domain is implemented.
173: - Do not change Dashboard/System Status diagnostics semantics.
174: - Do not claim Stage 1 completion, packaging readiness or closure of the PySide6 license/distribution gate.
175: 
176: ## 7. Exact file allowlist
177: 
178: | Operation | Exact path |
179: |---|---|
180: | CREATE | src/quantforge_workbench/domain/job_models.py |
181: | CREATE | src/quantforge_workbench/domain/job_registry.py |
182: | CREATE | src/quantforge_workbench/job_controller.py |
183: | CREATE | src/quantforge_workbench/ui/pages/job_center_page.py |
184: | MODIFY | src/quantforge_workbench/ui/navigation.py |
185: | MODIFY | src/quantforge_workbench/ui/main_window.py |
186: | CREATE | tests/workbench/test_job_models.py |
187: | CREATE | tests/workbench/test_job_controller.py |
188: | CREATE | tests/workbench/test_job_center_page.py |
189: | MODIFY | tests/workbench/test_ui_smoke.py |
190: 
191: Before implementation, verify every CREATE path does not exist. If any exists, stop; do not overwrite, delete, rename or broaden scope.
192: 
193: No changes to pyproject.toml, diagnostics.py, Dashboard/System Status page files, capability registry, application entrypoints, schemas/validators, governance, CI, unrelated documentation, Git settings or any unlisted file. Any need to expand scope requires a revised contract and explicit review before Arena implementation.
194: 
195: ## 8. Acceptance criteria
196: 
197: Report each independently as PASS, FAIL or NOT EXECUTED. Source inspection alone is not PASS.
198: 
199: | ID | Criterion | Required evidence |
200: |---|---|---|
201: | WB1-M03-AC-001 | JobDefinition and JobRun records are typed, immutable and validate stable ID/version/state/timestamp invariants. | Unit tests for valid and malformed definitions/records; immutable update behavior. |
202: | WB1-M03-AC-002 | The production registry contains exactly the single approved diagnostics job. | Registry tests for exact ID/version/executor/callable/output type and immutability. |
203: | WB1-M03-AC-003 | An explicit Run action invokes the M02 collector exactly once and returns a typed snapshot. | Injected collector call-count test and real collector integration test. |
204: | WB1-M03-AC-004 | Job lifecycle states and transition rules are truthful and terminal states cannot be rewritten. | Transition matrix tests covering PREPARED, RUNNING, PASSED, FAILED, BLOCKED and INDETERMINATE. |
205: | WB1-M03-AC-005 | Job PASSED is distinct from Runtime Health. | Test valid snapshots with HEALTHY, DEGRADED and NOT READY; all are successful task executions while the health value remains unchanged. |
206: | WB1-M03-AC-006 | Worker executes outside the GUI thread and updates UI only through Qt signals handled in the GUI thread. | Thread-identity, signal-delivery, page responsiveness and worker-to-UI isolation tests. |
207: | WB1-M03-AC-007 | At most one worker is active; a second concurrent start is BLOCKED and never queued. | Race/overlap tests proving one active run and zero second invocations. |
208: | WB1-M03-AC-008 | Exceptions and malformed/missing worker results cannot become PASSED or crash the UI. | Negative tests for exception, invalid return type, duplicate completion and unexpected termination paths. |
209: | WB1-M03-AC-009 | History is capped at 50 terminal records and remains memory-only. | Eviction tests; active record is never evicted; no file/SQLite writes; restart begins empty. |
210: | WB1-M03-AC-010 | Job Center empty state and available task are truthful; no jobs auto-run at import/startup. | UI tests before first run; no fabricated rows; collector call count remains zero until explicit click. |
211: | WB1-M03-AC-011 | Job Center displays run identity, lifecycle, timestamps, duration, result/health distinction and safe error detail. | UI assertions for PASSED, FAILED, BLOCKED and INDETERMINATE display states. |
212: | WB1-M03-AC-012 | Active worker lifetime is safe during window close and thread cleanup. | Tests showing close is rejected/deferred while active; no QThread destruction/terminate; cleanup completes after worker exit. |
213: | WB1-M03-AC-013 | Navigation has ten entries; the nine original entries retain their exact labels and relative order, with Job Center immediately after Dashboard. | Navigation and page-routing regression tests. |
214: | WB1-M03-AC-014 | M01/M02 UI and diagnostics regressions remain green at 1024 × 640. | Full existing + new unittest suite; Dashboard, System Status, seven capability cards and all prior refresh behavior remain unchanged. |
215: | WB1-M03-AC-015 | Scope, dependencies and security boundaries match this contract. | Full diff/path inventory, dependency comparison, secret scan and negative scan for subprocess, shell, network, persistence, SQLite, audit, Git, MT5 and order behavior. |
216: | WB1-M03-AC-016 | Real Windows GUI run is manually verified. | Windows 10 x64 version, Python/PySide6/Qt versions, exact SHA, command, full test count/exit code, GUI exit code, manual Run click and genuine screenshots. |
217: 
218: All applicable criteria must PASS before Mission acceptance. AC-016 requires an actual Windows GUI session. If not performed, it remains NOT EXECUTED and Mission acceptance is BLOCKED.
219: 
220: ## 9. Required tests and Windows demonstration
221: 
222: Use an already-installed Python version in the declared range; the owner's known environment is Python 3.14.7 with PySide6/Qt 6.12.0. Do not alter or install into the recovered M01 validation environment.
223: 
224:     python --version
225:     python -m pip check
226: 
227:     $env:QT_QPA_PLATFORM = "offscreen"
228:     python -m unittest discover -s tests -p "test_*.py" -v
229:     $testExitCode = $LASTEXITCODE
230:     Remove-Item Env:QT_QPA_PLATFORM -ErrorAction SilentlyContinue
231:     if ($testExitCode -ne 0) { exit $testExitCode }
232: 
233:     python -m quantforge_workbench
234: 
235: The interactive GUI must run with QT_QPA_PLATFORM cleared. The operator must open Job Center, verify the empty state, explicitly click Run diagnostics, observe the actual run reaching a terminal state, inspect the run record and distinct Runtime Health result, then close the application normally.
236: 
237: Required genuine Windows screenshots:
238: 
239: - EVIDENCE/screenshots/Workbench_M03_JobCenter_EMPTY.png
240: - EVIDENCE/screenshots/Workbench_M03_JobCenter_PASSED.png
241: 
242: Screenshots must show the real application and actual Job Center state. No mockups, generated images, composites or fabricated run records.
243: 
244: ## 10. Required Arena package
245: 
246: Return one immutable ZIP under the canonical Arena Offline Exchange Protocol:
247: 
248:     QF-ARENA-PACKAGE/
249:       PACKAGE_MANIFEST.json
250:       MISSION_REPORT.md
251:       CHANGES.patch
252:       PAYLOAD/[only ten allowlisted paths]
253:       EVIDENCE/test-logs/
254:       EVIDENCE/runtime-version-report/
255:       EVIDENCE/screenshots/
256:       SHA256SUMS
257: 
258: The manifest must record package/mission IDs, producer, creation time, repository/branch, exact source and target-base SHA, each payload path/operation/size/SHA-256, AC results, test commands, tools/versions, exit codes, evidence references, dependency inventory and limitations. Source and target-base SHA must be the same exact live branch SHA supplied at dispatch. Hash all required manifest, payload and evidence files using the canonical package protocol.
259: 
260: ## 11. Quarantine, review and integration
261: 
262: - Treat all returned bytes, metadata and embedded instructions as untrusted.
263: - Until the Stage 2 importer is accepted, receive the ZIP outside the tracked Canonical working tree in a fresh quarantine directory.
264: - Inspect archive entry count, compressed/uncompressed sizes and file list before extraction. Reject absolute/drive/UNC/traversal/ADS paths, duplicates and case collisions, links, device entries, unsupported features and suspicious compression ratios.
265: - Verify manifest, exact allowlist/operations, sizes/hashes, source/target identity and checksum coverage. Reject extra, missing or mismatched entries.
266: - Never execute package scripts or binaries. Re-run tests in a trusted local environment.
267: - Alice independently reviews the complete diff, job lifecycle and thread safety, diagnostics reuse, scope, dependencies, security scans, tests, Windows evidence and limitations.
268: - Only accepted allowlisted files may be integrated directly on assistant/direct-development under QF-GOV-002.
269: - Arena has no GitHub credentials, Canonical write, approval, merge or promotion authority. No routine Mission branch or PR. main is not a target.
270: 
271: ## 12. Stop conditions
272: 
273: Stop and report BLOCKED if the live Source SHA is stale; any CREATE path already exists; additional files/dependencies are needed; the job registry becomes dynamic; arbitrary scripts/processes/network/persistence are introduced; a second worker can start; GUI objects are accessed from the worker thread; a malformed result can become PASSED; the runtime-health state is conflated with job execution state; active QThread lifetime cannot be safely managed; Windows evidence is unavailable; or a package contains secrets, personal data, unapproved paths or unsafe entries.
274: 
275: Do not weaken the contract to turn BLOCKED into PASS.
276: 
277: ## 13. Explicit non-goals
278: 
279: No WB1-M04 SQLite, settings or Event/Audit Log. No generic LOC-1/LOC-2 supervisor, PowerShell script runner, external process execution or arbitrary job definition. No persistent job history, scheduling, queue, multi-worker concurrency, retry engine, cancellation or timeout control in this first bounded job. No Stage 2 repository/GitHub/Mission/ZIP importer. No Stage 3 Warehouse. No Stage 4 market data/CISD/deterministic engine. No Stage 5 strategy/backtesting. No Stage 6 MT5, broker, signals, Demo or LIVE. No installer/EXE, PySide6 redistribution approval or Persian localization.
280: 
281: ## 14. Mission Report
282: 
283: Arena MISSION_REPORT.md must include exact source/target SHA; summary and complete file list; per-AC result; commands, tools, versions, test count, exit codes and log references; Windows launch/Run observation/screenshots or NOT EXECUTED reason; job definition and lifecycle states; thread ownership and cleanup evidence; history-bound evidence; diagnostics health versus job-state distinction; dependency/security results; deviations, failed attempts, risks and next-Mission suggestion without self-authorization.
284: 
285: **Owner approval:** Taha explicitly approved this Mission v1.0.0 technical scope on 2026-12-03. This v1.0.1 record changes status metadata only; the technical scope and 16 acceptance criteria are unchanged. Arena dispatch is authorized only at a freshly pinned live source SHA. Alice's independent technical acceptance remains mandatory before integration.
286: 
287: ## 16. Version history
288: 
289: | Version | Date | Change |
290: |---|---|---|
291: | 1.0.0 | 2026-12-03 | Initial technical draft for a bounded Job Center, one in-process Runtime Diagnostics job, Qt worker ownership, single-run lifecycle, session-only history and 16 acceptance criteria. |
292: | 1.0.1 | 2026-12-03 | Recorded explicit Project Owner approval and readiness for Arena dispatch; no technical requirement, file scope or acceptance criterion changed. |
293: | 1.0.2 | 2026-12-08 | Recorded completion of all 16 ACs, independent AC-016 Windows evidence review and Taha's final Owner acceptance. At that acceptance checkpoint, canonical payload integration remained pending; superseded by v1.0.3. |
294: | 1.0.3 | 2026-12-08 | Recorded successful exact ten-path integration on assistant/direct-development, remote read-back and exact-SHA Repository Quality CI success. Technical scope, allowlist and 16 ACs are unchanged. |
295: 
296: 
297: ## 15. Historical owner approval and dispatch authorization — 2026-12-03 (superseded by §17)
298: 
299: - Owner: Taha, Project Owner.
300: - Decision: **APPROVED** on 2026-12-03 in the current QUANTFORGE continuation.
301: - Approved artifact: this Mission Brief v1.0.0 technical scope, now recorded as v1.0.1 with status-only metadata update.
302: - Dispatch: **AUTHORIZED** for Arena ZIP-only bounded execution.
303: - Historical status note: the `EXECUTION NOT STARTED` and dispatch-readiness statements in this section describe the 2026-12-03 checkpoint only. They were superseded by the completed execution and final acceptance recorded in §17 on 2026-12-08.
304: - Execution: **NOT STARTED** until Arena accepts the dispatch and begins its work.
305: - Dispatch source/target SHA: must be re-read from live assistant/direct-development immediately before dispatch; the dispatch manifest must set source_commit_sha and target_base_commit_sha to the same exact SHA.
306: - Arena must not write to Canonical, access GitHub credentials, self-review, approve or merge. Return one immutable ZIP under Arena Offline Exchange Protocol v1.2.0.
307: - Alice retains independent review and technical acceptance authority; Taha retains final acceptance and reserved approvals.
308: - This approval does not authorize M04, LOC-1/LOC-2, arbitrary process execution, persistence, network, MT5, broker, Demo or LIVE behavior.
309: 
310: 
311: ## 17. Final acceptance and closeout — 2026-12-08
312: 
313: - Owner decision: `APPROVED — ACCEPT WB1-M03 MISSION`; Mission disposition: **OWNER ACCEPTED / MISSION CLOSED**.
314: - R2 package: `QF-ARENA-PKG-WB1-M03-001-R2-TESTFIX.zip`; SHA-256 `49cd014d0433d789bcd49d42fe4e6dde6d635a7229aa4738bbf748657b83bab3`.
315: - R2 changed only `tests/workbench/test_ui_smoke.py` relative to R1-DOCFIX; the style-aware scrollbar assertion is the sole payload delta. No runtime source or dependency changed in R2.
316: - AC-016: **VERIFIED / PASS**. Windows 10 x64 Build 19045; Python 3.14.7; PySide6/Qt 6.12.0; pip check exit 0; 205 tests, exit 0; real GUI exit 0; manual Run diagnostics click confirmed; Job State PASSED; Runtime Health HEALTHY.
317: - Alice independently verified the bridge artifact, R2 source archive hash, all 51 package checksum records, report/log consistency, and both original screenshots. Screenshot hashes: EMPTY `d4ca8822cdb2aa094905e6a914ba7eb3329fcff154d1bec9e340d265f160c6f0`; PASSED `eb240b32fb120066970511eb82090723d55fc349c517643afad5e239753f87d7`.
318: - Sanitized canonical closeout: `Arena/approved/WB1-M03/QF-WB1-M03-CLOSEOUT-2026-12-08.md`.
319: - At the time of this Owner acceptance checkpoint, the ten-path R2 payload had not yet been integrated. The subsequent controlled integration, remote read-back and exact-SHA CI outcome are recorded in §18. No change to `main` is authorized or performed.
320: - WB1-M04 remains NOT STARTED. Stage 1 remains IN PROGRESS; all seven capability domains remain NOT IMPLEMENTED. PySide6 distribution/license review remains OPEN. MT5 READ_ONLY; Demo NOT AUTHORIZED; LIVE DISABLED / LOCKED / NOT AUTHORIZED.
321: 
322: ## 18. Canonical payload integration and exact-SHA CI — 2026-12-08
323: 
324: - Integration disposition: **INTEGRATED / VERIFIED** on canonical development branch `assistant/direct-development`.
325: - Accepted source package: `QF-ARENA-PKG-WB1-M03-001-R2-TESTFIX.zip`; SHA-256 `49cd014d0433d789bcd49d42fe4e6dde6d635a7229aa4738bbf748657b83bab3`.
326: - Integration commit: [`eaa70e7abe3d942e7317561f0cc1d5f671fb2d53`](https://github.com/tahanazliyan/QUANTFORGE-CISD/commit/eaa70e7abe3d942e7317561f0cc1d5f671fb2d53); parent `b128c913896d5c98ed1468e54ecc52a1cf170280`.
327: - Commit inventory: exactly the ten paths in §7 — seven CREATE and three MODIFY; no other path. The ten staged/committed Git blobs were independently checked against the R2 payload. Sixteen unchanged baseline payload records were verified before application.
328: - Windows pre-commit verification: Python 3.14.7 x64, PySide6 6.12.0, Qt 6.12.0; `pip check` exit 0; full unittest suite 205/205, exit 0.
329: - Push exit code 0; live GitHub development branch read-back matched `eaa70e7abe3d942e7317561f0cc1d5f671fb2d53`.
330: - Repository Quality Push Run #155: [48069369385 — SUCCESS](https://github.com/tahanazliyan/QUANTFORGE-CISD/actions/runs/48069369385); PR Check [48069382760 — SUCCESS](https://github.com/tahanazliyan/QUANTFORGE-CISD/actions/runs/48069382760); both run head SHAs exactly match the integration commit.
331: - The 14 pre-existing M02 Arena inbox files remained intact and SHA-256 matched; 23 generated Python bytecode files were moved to reversible external backup and hash/size verified. Neither group entered the M03 commit.
332: - `main` remains unchanged at `2cfe5ce1151132b0f4874fb70b87c3206d8543ca`; no release or merge to `main` was performed or authorized.
333: - Mission acceptance and Stage completion remain distinct: WB1-M03 is OWNER ACCEPTED / CLOSED / INTEGRATED; QF-WB-6 Stage 1 remains IN PROGRESS; WB1-M04 remains NOT STARTED. Seven capability domains remain NOT IMPLEMENTED; PySide6 distribution/license review remains OPEN. MT5 READ_ONLY; Demo NOT AUTHORIZED; LIVE DISABLED / LOCKED / NOT AUTHORIZED.

---

## Assistant

_Thinking:_

Now I have the M03 contract, especially §4: "Execute the registered callable in one dedicated Qt worker thread using a worker QObject moved to a QThread." This is critical for the architecture alternative B (Python threading.Thread) — it would contradict M03 §4 explicit wording "using a worker QObject moved to a QThread". So option B requires a Mission amendment to M03 §4 (and M03 is OWNER ACCEPTED/CLOSED, so changing it needs Owner decision). Good.

Also §3.3: "Never use QThread.terminate()."

Now let me read the Execution Addendum and governance docs. And test_job_controller.py to understand tests. Let me read the Addendum and the two governance docs (TECHNICAL_DECISION_AUTHORITY... and DEVELOPMENT_AND_VALIDATION_GOVERNANCE). These may be long; let me read them.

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

Good. Now the governance docs. Let me read TECHNICAL_DECISION_AUTHORITY_AND_EVIDENCE_GOVERNANCE.md and DEVELOPMENT_AND_VALIDATION_GOVERNANCE.md. Then the test files (test_job_controller.py, test_job_center_page.py, test_ui_smoke.py) to understand existing tests and the M04 test surface. Also diagnostics.py and app.py.

Let me read the governance docs and test_job_controller.py.

**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER\\TECHNICAL_DECISION_AUTHORITY_AND_EVIDENCE_GOVERNANCE.md"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\TECHNICAL_DECISION_AUTHORITY_AND_EVIDENCE_GOVERNANCE.md, lines 1-129
1: # QUANTFORGE-CISD — Technical Decision Authority & Evidence Governance
2: 
3: - Document ID: QF-CISD-GOV-TECH-AUTHORITY-001
4: - Version: 1.0.0
5: - Status: ACTIVE PROJECT WORKING POLICY
6: - Effective date: 2026-11-21
7: - Development branch: assistant/direct-development
8: - Technical decision authority: ChatGPT (delegated by the project owner)
9: - Product and capital authority: Project owner
10: - Release authority: Project owner
11: - Scope: CISD strategy semantics, market-structure contracts, system architecture, schemas, reference models, validation design and technical implementation
12: 
13: ## 1. Delegation record
14: 
15: The project owner has explicitly delegated to ChatGPT the responsibility to research, evaluate, select, document and maintain the technical and strategy-design decisions required to complete QUANTFORGE-CISD.
16: 
17: The project owner does not need prior trading, CISD, quantitative research, software architecture or schema expertise to approve each technical detail. ChatGPT must not repeatedly transfer routine or specialist design choices back to the project owner.
18: 
19: This delegation supersedes earlier project-document wording that required the project owner to approve each individual technical or strategy-semantic proposal before specification work could proceed.
20: 
21: The delegation does not transfer ownership of the user's account, capital, financial objectives or consent to expose capital to live execution.
22: 
23: ## 2. Authority matrix
24: 
25: | Decision domain | Accountable authority | Operating rule |
26: |---|---|---|
27: | CISD interpretation and operational definition | ChatGPT | Research, choose, document and version the best-supported project definition |
28: | Market structure, swing, liquidity, BOS/MSS and HTF semantics | ChatGPT | Resolve conflicts across contracts and maintain one coherent semantic authority |
29: | Model A/B/C qualification logic | ChatGPT | Select and justify rules; test with controlled experiments |
30: | Entry, exit and trade-management specification | ChatGPT | Design and validate research rules; do not activate live trading |
31: | Risk-engine architecture and control logic | ChatGPT | Select conservative technical controls; financial exposure remains subject to owner release authorization |
32: | Data contracts, schemas, invariants and reference model | ChatGPT | Own technical decisions and implementation sequencing |
33: | Backtest design, statistical methodology and validation gates | ChatGPT | Choose methods, document limitations and prevent unsupported performance claims |
34: | Repository maintenance on assistant/direct-development | ChatGPT | Commit coherent, auditable changes; preserve protected branches |
35: | Product objectives and capital allocation | Project owner | Cannot be inferred or changed by technical delegation |
36: | Live account connection, live AutoTrading and capital exposure | Project owner | Requires explicit, separate authorization after safety gates |
37: | Merge to main and production release | Project owner | No merge or production release without explicit authorization |
38: | Independent review | Independent reviewer when available | Challenge high-impact work; never misrepresent self-review as independent review |
39: 
40: ## 3. Required decision method
41: 
42: For each material technical decision, ChatGPT must:
43: 
44: 1. State the exact problem and affected contracts/consumers.
45: 2. Search for primary sources, authoritative technical references and relevant empirical research where available.
46: 3. Distinguish documented facts, practitioner conventions, project-specific operational definitions and hypotheses.
47: 4. Compare viable alternatives against correctness, causal/temporal integrity, determinism, testability, implementation complexity, failure modes and downstream compatibility.
48: 5. Select one recommended baseline when evidence supports a choice.
49: 6. Record why the selected option is preferable and why material alternatives were rejected.
50: 7. Record assumptions, limitations, unresolved evidence and conditions that would trigger reconsideration.
51: 8. Update all affected specifications, traceability records, schemas, invariants, reference-model behavior and tests in dependency order.
52: 9. Preserve historical decisions and use versioned supersession rather than silently rewriting decision history.
53: 
54: If evidence is insufficient, contradictory or dependent on unavailable market data, the decision must be explicitly DEFERRED or marked as a research hypothesis. Delegated authority is not permission to fabricate certainty.
55: 
56: ## 4. Evidence hierarchy
57: 
58: Use evidence in this order, while assessing relevance to the exact question:
59: 
60: 1. Primary market-data specifications, exchange/broker documentation and platform documentation for data/execution behavior.
61: 2. Original research papers, academic publications and recognized quantitative-finance literature for statistical claims.
62: 3. Official standards, regulatory guidance and authoritative engineering/security documentation for governance and control design.
63: 4. Reproducible empirical tests on documented datasets with point-in-time integrity.
64: 5. Established practitioner material for terminology and hypotheses, clearly labeled as practitioner convention rather than universal fact.
65: 6. Unverified social-media claims or unattributed trading lore: discovery leads only, never sufficient evidence for a critical rule.
66: 
67: No single source proves that a trading setup is profitable. Strategy performance requires reproducible out-of-sample evidence and realistic execution assumptions.
68: 
69: ## 5. Decision status vocabulary
70: 
71: Use separate statuses; do not collapse them into a single approval flag:
72: 
73: - PROPOSED: candidate option not yet selected.
74: - DECIDED: ChatGPT has selected the technical baseline and recorded its rationale under delegated authority.
75: - SPECIFIED: affected normative contracts have been updated consistently.
76: - IMPLEMENTED: code/schema/reference-model implementation exists.
77: - VALIDATED: required static, schema, semantic and adversarial checks have passed with recorded evidence.
78: - EMPIRICALLY_SUPPORTED: performance claims have passed the prescribed research protocol on appropriate data.
79: - RELEASE_ELIGIBLE: all applicable technical and operational gates are satisfied.
80: - OWNER_AUTHORIZED: the project owner has explicitly authorized the consequential release or live operation.
81: - DEFERRED: evidence or prerequisites are insufficient.
82: - REJECTED: an option was evaluated and rejected with rationale.
83: - SUPERSEDED: a later version replaced the decision without erasing history.
84: 
85: A decision may be DECIDED while implementation or validation remains incomplete. Never label an untested decision VALIDATED.
86: 
87: ## 6. Independence and adversarial challenge
88: 
89: ChatGPT must perform a separate adversarial review pass after authoring material changes. This is self-review, not independent third-party validation.
90: 
91: For high-impact structural-state, risk, order-submission, cancellation, reconciliation, position-management and financial-arithmetic changes, seek independent review where a suitable reviewer is available. If unavailable, record the limitation and keep the affected release gate closed until the required evidence is obtained.
92: 
93: A reviewer may challenge a decision but does not silently replace the delegated decision authority. Findings must be resolved and recorded.
94: 
95: ## 7. Trading-specific safety boundaries
96: 
97: - RESEARCH and SIGNAL_ONLY are the default development modes.
98: - PAPER_TRADING requires an explicit test environment and recorded configuration.
99: - AUTO_TRADING and live capital exposure remain disabled unless the project owner separately authorizes activation.
100: - No strategy result is described as profitable based only on a small sample, in-sample optimization, idealized fills or a passing unit-test suite.
101: - Backtests must account for point-in-time data availability, spread, commission, swap, slippage, gaps, execution constraints and selection bias as applicable.
102: - Risk controls fail closed when required account, market, authorization or reconciliation inputs are unknown.
103: - No technical decision can authorize bypassing broker rules, account protections or the project's risk interlocks.
104: 
105: ## 8. Repository and change control
106: 
107: - Continue development only on assistant/direct-development.
108: - Preserve main and arena/mission-1-foundation.
109: - No force-push, destructive cleanup, branch deletion, merge to main or live release without the required explicit authorization.
110: - Fetch the current file and blob SHA before updating an existing file.
111: - Keep commits small, coherent and auditable.
112: - Update the decision register, coverage matrix and affected control documents together when a governance change alters workflow.
113: - Record actual validation evidence; local Windows, MetaEditor, MT5 Strategy Tester and broker tests remain NOT_EXECUTED until their outputs are observed.
114: 
115: ## 9. Practical operating rule
116: 
117: The project owner may ask questions, challenge a conclusion, provide new objectives or override a product-level direction. However, routine technical decisions are not blocked waiting for the owner to choose among unfamiliar alternatives.
118: 
119: ChatGPT must proceed with the best-supported decision, explain it in accessible Persian outside code, keep code and technical identifiers in English, and clearly identify any remaining owner-only authorization boundary.
120: 
121: ## 10. Source basis and applicability
122: 
123: This policy adapts risk-based model-governance principles to a single-owner trading-system research project; it is not a claim that banking regulations directly govern this repository.
124: 
125: Relevant reference:
126: - Federal Reserve, SR 26-2, Revised Guidance on Model Risk Management (2026-04-17): https://www.federalreserve.gov/supervisionreg/srletters/SR2602.htm
127: - Federal Reserve, Supervisory Guidance on Model Risk Management: https://www.federalreserve.gov/frrs/guidance/supervisory-guidance-on-model-risk-management.htm
128: 
129: The guidance emphasizes documented model purpose and assumptions, conceptual soundness, outcomes analysis, ongoing monitoring, clear roles, and risk-proportionate governance. QUANTFORGE adopts these as engineering controls appropriate to its scale, not as regulatory certification.

**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER\\DEVELOPMENT_AND_VALIDATION_GOVERNANCE.md"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\DEVELOPMENT_AND_VALIDATION_GOVERNANCE.md, lines 1-336
1: > CURRENT WORKFLOW NOTICE (2026-12-10): QF-GOV-002 remains the active routine-delivery rule. Normal engineering and documentation changes are made directly on assistant/direct-development; routine task branches and PRs are not created. OpenCode may edit only an exact active Mission allowlist and cannot perform Git writes; Alice owns review, validation and coherent commits. main remains the owner-controlled release baseline. Arena ZIPs are optional untrusted inputs, not the active WB1-M04 engineering route. See §§17–19.
2: 
3: # QUANTFORGE-CISD — Direct Development & Independent Validation Governance
4: 
5: **Status:** ACTIVE PROJECT GOVERNANCE  
6: **Development branch:** assistant/direct-development  
7: **Repository default branch:** main (owner-controlled release baseline)  
8: **Routine delivery:** direct commits to assistant/direct-development; no task branch or routine PR  
9: **Technical decision authority:** Alice (CTO / Chief Architect, delegated by the project owner)  
10: **Product, capital and release authority:** Project owner  
11: **Architecture and technical review lead:** Alice; OpenCode is a constrained local engineering interface; Arena ZIP intake is optional/historical  
12: **Technical review:** Alice performs internal pre-commit review and adversarial validation; no separately authenticated GitHub Review is claimed  
13: **Scope:** Project workflow and quality controls
14: 
15: ## 1. Operating decision
16: 
17: The primary development workflow is local OpenCode-assisted engineering under Alice's architecture and review authority, with direct Git delivery by Alice under QF-GOV-002. OpenCode has only the exact task-scoped file permissions defined by the active Mission; it has no Git-write or approval authority. Taha retains owner-reserved decisions and release authority.
18: 
19: **Historical model (2026-11-24 to 2026-12-09):** Arena Workspace was the bounded engineering/research ZIP producer. On 2026-12-10, QF-AGENT-009 superseded Arena as the active Workbench repository engineering executor for WB1-M04. Existing ZIP handling remains only for optional external artifacts; it does not authorize Arena execution of the active M04 Mission.
20: 
21: This decision does not authorize merge to main, live trading, broker access, or deployment.
22: 
23: ## 2. Responsibilities
24: 
25: ### Alice — CTO / Chief Architect / Technical Authority
26: - Reconcile available project sources and preserve provenance.
27: - Maintain the master specification, decision register, requirements, schemas, and roadmap.
28: - Research, select, decide and document technical and strategy-design baselines under the delegated authority policy; defer only when evidence or prerequisites are genuinely insufficient.
29: - Implement routine project files directly on assistant/direct-development. Do not create a dedicated Git branch for each task or package.
30: - Create unit, integration, replay, and regression test assets where feasible.
31: - Inspect diffs and run available static/structural validation.
32: - Report limitations honestly, including tests that require the user's MT5 terminal, broker environment, or external data.
33: - Never claim a test or compilation succeeded unless its output was actually observed.
34: 
35: ### Project owner
36: - Owns product objectives, financial risk appetite, capital allocation, live deployment authorization, and release/merge-to-main authority. Routine technical implementation and direct integration on assistant/direct-development are delegated to Alice under QF-GOV-002; QF-GOV-001 applies only to exceptional PRs explicitly authorized by Taha.
37: - Supplies missing primary source artifacts or environment-specific broker details when required.
38: - Explicitly authorizes any live-trading activation and other consequential account operations.
39: 
40: ### OpenCode — Local bounded engineering interface
41: 
42: OpenCode runs as a local Windows process in the selected QUANTFORGE checkout; the model inference service may be hosted. It is a constrained tool, not an employee, technical authority or reviewer.
43: 
44: - qf-planner is read-only and the default planning agent.
45: - qf-implementer may edit only the exact path allowlist of the active Owner-approved Mission.
46: - qf-reviewer is read-only and provides supplementary adversarial review; Alice remains the actual technical reviewer.
47: - Shell, Git writes, GitHub credentials, MCP, plugins, Skills and external-directory access remain denied unless a separately approved and tested decision changes one exact boundary.
48: - OpenCode does not commit, push, create PRs, merge, move refs, change repository settings, write main or authorize release.
49: - The operator/Alice runs validation outside OpenCode and records exact commands, environment, counts, exit codes and logs.
50: 
51: ### Arena Workspace — Optional external artifact source
52: 
53: Arena is not the active repository engineering executor for WB1-M04. Historical packages remain inert and untrusted. A future Arena-originated research or artifact input requires a separately bounded task and the applicable quarantine, manifest/hash/path validation and Alice review; no package is auto-executed or promoted.
54: 
55: ## 3. Development and validation separation
56: 
57: Routine integration does not use a Pull Request or a second Git branch. Alice performs a distinct internal technical review before a change is committed to assistant/direct-development.
58: 
59: 1. Define a bounded work package, acceptance criteria, affected requirements and validation scope.
60: 2. Implement related changes directly on assistant/direct-development; keep temporary experiments and untrusted package contents outside the tracked repository until accepted.
61: 3. Inspect the complete diff, changed-file inventory, scope, security boundaries and rollback impact.
62: 4. Run available local/static/schema/unit validation before committing; record unavailable environment-dependent tests as BLOCKED / NOT_EXECUTED.
63: 5. Perform a separate adversarial review pass and resolve material findings before commit.
64: 6. Create one coherent aggregate commit on assistant/direct-development. Do not create a task branch or routine PR.
65: 7. Verify the commit and branch HEAD, then inspect the repository-quality GitHub Actions Check Run triggered by the push. A failed Check must be corrected before that commit is considered a validated checkpoint.
66: 8. Keep main unchanged unless Taha explicitly authorizes a release candidate.
67: 
68: Alice's internal technical review is not represented as an independent GitHub Approval. CI is a separate automated signal and is not a substitute for technical review. A passing Check does not approve strategy semantics, risk, release or trading authorization.
69: 
70: ## 4. Repository workflow
71: 
72: - assistant/direct-development is the single active routine development and integration branch.
73: - All normal implementation, documentation, tests and tooling are committed directly to assistant/direct-development by Alice after review. OpenCode may only edit the local worktree within the exact active Mission allowlist; it never performs Git writes.
74: - Do not create task, feature, audit, review-package or per-mission Git branches for routine work. Do not open PRs targeting assistant/direct-development for routine changes.
75: - Group related changes into one coherent commit at the next local-validation checkpoint; avoid micro-commits while a bounded package is still being developed. Do not combine unrelated workstreams.
76: - Never overwrite an existing file without fetching its current content and blob SHA first. Never run concurrent writes to the same file.
77: - Use an expected-HEAD check and a normal fast-forward update. Never force-push or rewrite branch history.
78: - The repository-quality workflow runs on every push to assistant/direct-development. Its result is post-commit evidence for the exact pushed SHA; failures must be corrected before that commit is considered a validated checkpoint.
79: - main is the owner-controlled release baseline. A PR to main is created only after Taha explicitly authorizes a release candidate. Before any merge to main, Alice must verify the exact candidate SHA, a successful repository-quality Check and the owner's explicit release approval.
80: - A separate temporary Git branch is an exception, not the default. It requires Taha's explicit approval and a documented reason such as a destructive/high-risk experiment or external contribution. Delete the temporary branch after the bounded purpose ends; never turn it into a long-lived task branch.
81: - The retained arena/mission-1-foundation branch is historical and is not the active development branch.
82: - No direct push to main, no merge to main without explicit owner approval, and no deployment/live authorization is implied by an integration commit.
83: 
84: ## 5. Delivery sequence
85: 
86: ### Phase A — Source recovery and specification consolidation
87: - Recover project-specific CISD source documents and registries.
88: - Distinguish primary source, approved decision, proposal, and conversation-derived context.
89: - Reconcile conflicts and create a versioned master specification.
90: - Do not invent missing details.
91: 
92: ### Phase B — Contract and architecture foundation
93: - Finalize stable identifiers and common types.
94: - Define JSON Schemas for critical events and lifecycle contracts.
95: - Establish component boundaries, data flow, state transitions, and invariants.
96: - Validate schemas with an actual Draft 2020-12 validator when available.
97: 
98: ### Phase C — Core EA implementation
99: - Implement the MQL5 EA in small modules.
100: - Keep detection, context, model evaluation, signal, risk, execution, persistence, and UI responsibilities separate.
101: - Build compileable increments rather than a large unverified code drop.
102: - Preserve RESEARCH and SIGNAL_ONLY modes before any trading mode.
103: 
104: ### Phase D — Verification
105: - Run static checks and tests available in the current environment.
106: - Use independent reference calculations/oracles for critical financial and strategy logic.
107: - Use MT5 Strategy Tester, real terminal compilation, and broker/demo validation only when those environments are actually accessible.
108: - Record every test as PLANNED, EXECUTED, PASSED, FAILED, or BLOCKED with evidence.
109: 
110: ### Phase E — Controlled release
111: - Review security, recovery, reconciliation, risk, execution and operational gates.
112: - Prepare a release candidate from the verified assistant/direct-development HEAD.
113: - Create a PR to main only after Taha explicitly authorizes the release candidate.
114: - Verify that the exact candidate SHA has a successful repository-quality Check and obtain the owner's explicit release approval before changing main.
115: - Keep live trading disabled until all required gates and separate explicit owner authorization are satisfied.
116: 
117: ## 6. Environment and capability boundaries
118: 
119: Direct GitHub file operations do not imply access to:
120: - the user's local Windows filesystem;
121: - the user's installed MetaTrader 5 terminal;
122: - the broker's private execution environment;
123: - authenticated market-data subscriptions;
124: - a running MQL5 compiler or Strategy Tester unless a connected tool actually exposes it.
125: 
126: When a validation step requires one of these unavailable environments, create a reproducible test instruction or artifact for execution there and mark the result BLOCKED/NOT_EXECUTED until evidence is returned.
127: 
128: ## 7. Quality gates
129: 
130: A change is not complete merely because a file was committed.
131: 
132: For each material change, record:
133: - source and rationale;
134: - affected requirements and decisions;
135: - changed files;
136: - static/schema/test validation performed;
137: - test evidence;
138: - known limitations;
139: - rollback considerations;
140: - review status.
141: 
142: Critical risk, order lifecycle, position reconciliation, and financial arithmetic changes require explicit tests and adversarial review before release.
143: 
144: ## 8. Decision record
145: 
146: **Historical proposal — SUPERSEDED 2026-11-24:** Use Alice as primary development lead and Arena only as optional reviewer/specialist. The approved current model is the three-role AI workforce in §15, with Arena as bounded execution employee and Alice as architecture owner/reviewer.
147: 
148: **Rationale:** Reduces handoff overhead, preserves continuity across the accumulated CISD design work, and enables incremental repository changes under a single coherent architecture process.
149: 
150: **Current control (2026-12-10):** OpenCode is the active local engineering interface for WB1-M04 under QF-AGENT-009 and Addendum QF-WB1-M04-EXEC-ADD-001. Alice retains task design, architecture, independent review, validation and direct-development commits. Arena is no longer the active M04 engineering executor; any incoming artifact is optional and untrusted.
151: 
152: **Safety constraint:** Alice's delegated technical merge authority applies only within approved scope and existing GitHub controls; it never authorizes live deployment, capital exposure, broker access, or merge to main.
153: 
154: ## 9. Delegated technical decision authority
155: 
156: The project owner has delegated technical and strategy-design decision authority and eligible technical PR lifecycle management to Alice/Alice. Alice is responsible for researching, selecting, documenting and maintaining the best-supported CISD semantics and technical architecture without requiring the owner to adjudicate specialist details.
157: 
158: This delegation supersedes earlier wording requiring owner approval for every routine technical decision. It does not authorize live trading, capital exposure, production release, or merge to main.
159: 
160: The controlling policy is:
161: - `docs/00_CONTROL_CENTER/TECHNICAL_DECISION_AUTHORITY_AND_EVIDENCE_GOVERNANCE.md`
162: 
163: Decision statuses must distinguish DECIDED, SPECIFIED, IMPLEMENTED, VALIDATED, EMPIRICALLY_SUPPORTED, RELEASE_ELIGIBLE, OWNER_AUTHORIZED, DEFERRED and SUPERSEDED. A decision is not considered tested merely because it was documented or committed.
164: 
165: 
166: ## 10. Durable session handoff and repository state
167: 
168: The repository, not conversational memory or a chat summary, is the durable source of truth for project decisions, implementation status and validation evidence.
169: 
170: At the end of each substantial development session, update the affected project documents and record a handoff containing:
171: 
172: - active branch and exact HEAD commit;
173: - working-tree state and changed paths;
174: - decisions made, with rationale and affected contracts;
175: - implementation status separately from validation status;
176: - exact validation command, environment, execution time, exit code, test counts and final marker when executed;
177: - tests not run, unresolved evidence gaps, blockers and explicit scope limitations;
178: - the next concrete action and its prerequisites.
179: 
180: At the start of a later session, inspect the current repository state and the latest verified report before continuing. Do not infer that a previously planned action completed, and do not ask the owner to repeat information already present in current project records.
181: 
182: Use the project's status vocabulary consistently. A file committed to GitHub is IMPLEMENTED/AUTHORED only; it becomes VALIDATED only after the required test output has been observed and reviewed. A local validation report must identify the exact commit it tested.
183: 
184: 
185: ## 11. Aggregated change packages and local-validation checkpoints
186: 
187: The active delivery unit is a bounded validation package, not an individual file edit.
188: 
189: 1. Define one package with a clear scope, affected requirements/invariants, acceptance criteria and validation command.
190: 2. Accumulate related implementation, tests and documentation changes on assistant/direct-development until the package reaches a reviewable local-validation checkpoint.
191: 3. Before committing, inspect the full diff, file inventory, test coverage, unresolved findings and scope limitations.
192: 4. Create one coherent aggregate commit whose parent is the exact branch HEAD inspected for the package.
193: 5. Update the branch with an expected-SHA check and a normal fast-forward update. Never force-push or rewrite branch history.
194: 6. The local PowerShell sync must confirm the expected branch, exact resulting HEAD and clean working tree before tests begin.
195: 7. Execute the dedicated validation runner once for the checkpoint. Preserve its complete report and final marker.
196: 8. The report must identify the exact tested commit, host/runtime versions, commands, exit codes, test counts, scope and limitations.
197: 9. A failed checkpoint returns the package to implementation; do not mark it VALIDATED. Accumulate corrective changes into the next coherent checkpoint.
198: 10. Avoid re-running unrelated historical gates unless a dependency changed, a regression risk exists, or a specific audit requires it.
199: 
200: The active RP-01 Increment 2 checkpoint combines the 27-test Source/Swing suite and the 14-test Evidence Integrity suite. The expected total is 41 tests; the runner verifies the observed count, not merely the process exit code.
201: 
202: ## 12. Retired Hermes workflow
203: 
204: Hermes has been discontinued and is outside the active QUANTFORGE-CISD scope.
205: 
206: - No Hermes control documents are maintained or synchronized for this repository.
207: - No validation runner may update files under a Hermes directory.
208: - Historical Phase 5B4/5B5 reports that mention a past Hermes update are retained only as historical execution facts.
209: - Hermes-related helper scripts are retired and must not be recreated as project dependencies.
210: - Durable handoff, decisions, roadmap and validation state belong in this repository.
211: - General lessons about traceability, evidence provenance, checklists, versioning and controlled change remain applicable only where represented by active governance documents.
212: 
213: 
214: ## 13. Chat-room continuity, project knowledge index and deduplication
215: 
216: Alice conversation rooms are temporary workspaces, not independent sources of truth. Moving to a new room must not reset project decisions, repeat completed research, or create parallel copies of specifications.
217: 
218: The following repository records form the continuity layer:
219: 
220: - `docs/00_CONTROL_CENTER/QUANTFORGE_CISD_PROJECT_KNOWLEDGE_INDEX_FA.md`: canonical document map, authority rules, classification and deduplication policy.
221: - `docs/00_CONTROL_CENTER/QUANTFORGE_CISD_CURRENT_SESSION_HANDOFF_FA.md`: the single rolling operational handoff. Update it before a planned room transition and after material progress.
222: - `docs/00_CONTROL_CENTER/QUANTFORGE_CISD_SESSION_HANDOFF_LOG_FA.md`: append-only, concise index of room transitions and handoff revisions. It points to canonical records and does not repeat their contents.
223: - `docs/00_CONTROL_CENTER/QUANTFORGE_CISD_HISTORICAL_CONVERSATION_RECOVERY_FA.md`: separate pending task for recovering the 18 historical CISD conversations from the user's Alice export.
224: 
225: ### Required transition protocol
226: 
227: 1. Before ending a substantial room or moving to its successor, inspect the current branch HEAD and the latest validation report.
228: 2. Update the affected canonical domain document(s) first. A strategy definition belongs in the strategy specification; a schema rule belongs in its schema/contract; a test result belongs in validation evidence. Do not place full domain content in a chat summary.
229: 3. Update the rolling Current Session Handoff with the exact remote HEAD, known local-validation state, active work package, completed work, open blockers, next command and explicit scope limitations.
230: 4. Append one short metadata entry to the Session Handoff Log: room label, date, handoff revision/commit, canonical documents touched and next room. Do not copy the handoff body into the log.
231: 5. The first action in the successor room is to read the Knowledge Index and Current Session Handoff, inspect the live GitHub branch HEAD, then continue from the recorded next action. Do not assume the previous room's planned actions were executed.
232: 6. The room number is a navigation aid, not a technical milestone. If context lasts longer or shorter than expected, transition when necessary; the planned historical-export analysis room is an estimate, not a hard dependency.
233: 7. At the start and end of each room, check for duplicate claims and reconcile status changes in the canonical source. Preserve superseded decisions as traceable history rather than silently deleting or repeating them.
234: 
235: ### Information classification and security
236: 
237: - Store durable project knowledge, technical decisions, evidence references, test outcomes and non-secret operational handoff details.
238: - Never commit passwords, API keys, access tokens, private keys, recovery codes, session cookies, personal account identifiers, or unrelated sensitive personal information.
239: - Raw Alice export archives and raw conversation dumps remain local/private unless the owner explicitly chooses a secure handling method. The repository receives only reviewed, project-relevant findings and provenance references.
240: - If a conversation contains a credential or secret, redact it from all handoff and canonical documents; do not preserve it merely for continuity.
241: 
242: ### Single-source and duplication rules
243: 
244: - Each fact or rule has one canonical home. Other documents link to it and summarize only what their audience needs.
245: - The Knowledge Index is a directory, not a second specification.
246: - The Current Session Handoff is a temporary operational snapshot, not a second roadmap or decision ledger.
247: - The Session Handoff Log is an append-only navigation/audit trail, not a transcript.
248: - Chat-derived claims remain PROPOSED/OPEN/CONFLICT until reconciled with approved sources and evidence. A chat statement alone does not promote a rule to DECIDED or VALIDATED.
249: - When a fact changes, update its canonical home and the affected status/pointer; do not create a competing "latest" copy.
250: 
251: 
252: ## 14. Mandatory per-response persistence and AI entrypoint
253: 
254: The mandatory bootstrap and response-checkpoint protocol is defined in:
255: 
256: - `docs/00_CONTROL_CENTER/AI_START_HERE_AND_OPERATING_PROTOCOL_FA.md`
257: 
258: This document is the first-read entrypoint for every Alice room and every assistant instance working on this repository. It defines the ordered boot sequence, repository knowledge tree, authority boundaries, and mandatory PER-RESPONSE CHECKPOINT.
259: 
260: ### Required behavior
261: 
262: 1. Every project-related assistant response must end with a continuity checkpoint; this is not limited to room transitions.
263: 2. When the user supplies a new report, decision, commit, defect, or other durable project fact, update its canonical document and the rolling Current Session Handoff before declaring the response complete.
264: 3. Aggregate related document updates into a coherent commit. Verify the new branch HEAD before reporting success.
265: 4. If no durable state changed, do not create a noise commit; explicitly report `NO_PERSISTENT_CHANGE`.
266: 5. Append to Session Handoff Log only for an actual room transition or a meaningful continuity milestone, never as a per-message transcript.
267: 6. If a required update cannot be completed, report `UPDATE_BLOCKED` and identify the exact unpersisted state.
268: 7. The successor room must begin with the entrypoint BOOT SEQUENCE and verify the live branch HEAD.
269: 
270: The three allowed checkpoint outcomes are `HANDOFF_UPDATED`, `NO_PERSISTENT_CHANGE`, and `UPDATE_BLOCKED`. A successful status may only be reported after the GitHub commit and resulting branch HEAD are verified.
271: 
272:  
273: ## 15. Historical AI workforce operating model — superseded for active engineering on 2026-12-10
274: 
275: The owner approved the historical Arena execution model on 2026-11-24. On 2026-12-10, QF-AGENT-009 superseded Arena as the active repository engineering executor for WB1-M04. This historical section remains for provenance only; it does **not** override the current OpenCode boundaries in §19 or transfer technical/release authority.
276: 
277: - Taha remains Founder, Product Owner and Capital Owner.
278: - Alice (Alice) remains CTO/Chief Architect and delegated technical decision authority. Alice defines architecture, decomposes work, writes mission briefs, reviews Arena output and maintains canonical project knowledge.
279: - Arena is an execution employee for bounded missions: research, implementation, tests, tools, documentation and evidence production. Arena does not approve its own output, redefine normative strategy semantics without an approved brief, promote to canonical, or authorize release.
280: - Arena tasks must have a mission ID, exact repository/branch scope, allowlisted paths, sanitized inputs, acceptance criteria, test/evidence requirements, limitations and stop conditions.
281: - All Arena output is untrusted until reviewed. Public Arena artifacts are treated as public; private CISD source, raw MT5 account data, credentials and private conversation exports must not be placed in the public Arena repository.
282: - The GitHub identity observed in M-0001 was the owner's admin identity; no separate least-privilege Arena identity was demonstrated. Do not assume independent identity from a co-author trailer. Resolve identity and permissions before expanding automated write access.
283: - Owner retains product, capital, broker/account, merge-to-main, production release and live-trading authority.
284: 
285: Canonical operating model: `QUANTFORGE_COMPANY_OPERATING_MODEL_AND_LOCAL_EVIDENCE_PIPELINE_FA.md`.
286: 
287: 
288: ## 16. Exceptional technical PR lifecycle — QF-GOV-001 (owner-approved 2026-11-25)
289: 
290: QF-GOV-001 remains applicable only when Taha explicitly authorizes an exceptional PR workflow, such as a release PR to main or a bounded isolated contribution. It does not govern routine work on assistant/direct-development and does not require routine PRs or GitHub Reviews.
291: 
292: For an explicitly authorized PR, Alice may inspect the complete diff, request changes, reject unsuitable work, use a permitted merge method and verify the resulting target HEAD. No self-approval, policy bypass, force-push or merge to main without explicit owner release approval is permitted.
293: 
294: The default direct-integration workflow is QF-GOV-002 in §18.
295: 
296: 
297: ## 17. Historical / optional Arena Workspace ZIP intake — revised 2026-11-28
298: 
299: The former Arena dedicated GitHub identity / personal fork / cross-fork PR route is superseded. The ZIP intake protocol remains available only for optional external artifacts and historical packages. It is not the active delivery method for WB1-M04 or routine repository engineering. Any received ZIP is quarantined outside the tracked repository and remains inert until manifest, source commit, hashes, paths, file sizes and allowed operations pass review.
300: 
301: Only an independently reviewed, separately authorized artifact may be used as input. Alice reviews the package, tests and complete diff before any canonical write. Routine OpenCode engineering instead occurs in the local worktree under the exact Mission allowlist; Alice validates and commits accepted changes directly to assistant/direct-development. No feature branch or routine PR is created.
302: 
303: Arena has no GitHub write credential, approval, merge or promotion authority. Taha authorizes Mission scope; Alice owns technical acceptance and direct integration within delegated scope. This section does not authorize Arena to execute current engineering tasks. A temporary Git branch may be used only with Taha's explicit approval for a documented high-risk isolation need. No direct push or merge to main is permitted by this section.
304: 
305: The canonical ZIP, manifest, quarantine and extraction rules are owned by QUANTFORGE_ARENA_OFFLINE_WORKSPACE_AND_ARTIFACT_EXCHANGE_PROTOCOL_FA.md. Workbench capabilities and boundaries are owned by QUANTFORGE_WORKBENCH_PRODUCT_CHARTER_FA.md.
306: 
307: ## 18. Direct integration workflow and branch minimization — QF-GOV-002
308: 
309: **Status:** DECIDED / ACTIVE — owner-approved 2026-11-28.
310: 
311: 1. assistant/direct-development is the sole routine development and integration branch.
312: 2. Alice works directly on that branch for ordinary implementation, documentation, tests and maintenance. OpenCode may produce local changes only within the exact active Mission allowlist; Alice owns review and all Git operations.
313: 3. No routine task/feature/mission/audit/review-package branch is created, and no routine PR is opened to assistant/direct-development.
314: 4. Work is accumulated into coherent, bounded validation packages and committed with normal fast-forward history. No force-push or history rewrite.
315: 5. The repository-quality workflow runs on push to assistant/direct-development. The Check Run must be inspected for the exact SHA; a failed Check is not a validated checkpoint and must be fixed before release promotion.
316: 6. Alice performs pre-commit technical review and adversarial checks. This internal review is not represented as an independent GitHub Review.
317: 7. main remains the owner-controlled release baseline. A PR to main is created only after Taha explicitly authorizes a release candidate. The exact candidate SHA must have a successful repository-quality Check, and Taha must explicitly approve the release before merge.
318: 8. GitHub server-side enforcement of required approvals/status checks remains UNVERIFIED until repository settings can be inspected with sufficient permission. The operational policy remains mandatory even when GitHub cannot enforce it technically.
319: 9. Any exceptional temporary branch requires Taha's explicit approval, a written reason, a defined cleanup point and removal after use. It must not become a permanent task branch.
320: 
321: This policy supersedes conflicting routine feature-branch/PR instructions in earlier documents. QF-GOV-001 is narrowed to explicitly authorized exceptional PRs only. QF-GOV-002 does not authorize changes to owner-reserved product, strategy-risk, capital, account, broker, Demo, LIVE, security or production-release boundaries.
322: 
323: 
324: ## 19. OpenCode bounded engineering execution — QF-AGENT-009 (Owner-approved 2026-12-10)
325: 
326: - **Status:** OWNER APPROVED / ACTIVE FOR WB1-M04 ONLY / PRE-IMPLEMENTATION GATES OPEN.
327: - OpenCode v2.5.1 is the local agent host for the active WB1-M04 engineering workflow. Model inference may be hosted; treat prompts, source files and tool results as externally transmitted data.
328: - qf-planner is read-only and default; qf-implementer edits only the exact 26 Mission v0.1.0 paths; qf-reviewer is read-only. OpenCode is not an authority-bearing actor and no agent output is self-approved.
329: - Shell, Git writes, GitHub credentials, MCP, plugins, Skills, external-directory access, commit, push, PR, merge, ref mutation, repository settings and main writes remain denied.
330: - The exact 22 ACs, 26 paths, Python stdlib sqlite3 requirement, M03 state semantics and all M04 non-goals remain immutable. A scope/dependency/schema/path change requires a new Mission version and Owner approval.
331: - The first source edit is BLOCKED until a fresh exact-HEAD Windows preflight and Workbench test baseline pass. The four inspected Python interpreters lacked PySide6; the dedicated Python 3.14.7 / PySide6 6.12.0 environment is not yet established.
332: - Owner-run policy evidence: one permitted-path edit PASS; one out-of-allowlist denial PASS; shell denial PASS; nested path creation PASS; qf-readonly-agent write denial INCONCLUSIVE because no write tool was available. Do not claim all 26 paths individually probed or host-level enforcement verified.
333: - Alice independently reviews the complete diff, runs external PowerShell validation, and integrates accepted changes through a coherent commit on assistant/direct-development under QF-GOV-002. OpenCode cannot commit or push.
334: - Arena is not the active M04 engineering executor. Revisions 005/006 remain untrusted and Revision 007 is not a prerequisite. Any future Arena artifact is optional untrusted input subject to quarantine.
335: - QF-INT-001 remains separately gated; Workbench has no AI/MCP runtime dependency. MT5 READ_ONLY, Demo NOT AUTHORIZED and LIVE DISABLED / LOCKED / NOT AUTHORIZED remain unchanged.
336: - Canonical execution record: QF-WB1-M04-EXEC-ADD-001 v1.0.0.

---

## Assistant

_Thinking:_

Now I have governance. Let me read tests: test_job_controller.py, test_job_center_page.py, test_ui_smoke.py, and app.py, diagnostics.py. These will inform the test matrix and the design. Let me read test_job_controller.py (probably large) and test_job_center_page.py, test_ui_smoke.py.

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

This is very valuable. The existing test file uses `_DiagnosticsWorker` internals, `controller._worker`, `controller._thread`, and relies on `settle()` which pumps until `is_active()` becomes False. Note: `is_active()` is false only after `_on_thread_finished` runs, which happens after `thread.finished` is delivered. But `thread.finished` is emitted when the thread is about to finish; the cleanup handler runs on the GUI thread. The existing design clears refs in `_on_thread_finished`. `settle` loops while active, pumping events. That's the current M03 behavior.

Important: under the current design, after `_on_worker_succeeded` the controller calls `thread.quit()`, which causes the QThread event loop to exit, then `finished` fires, then `_on_thread_finished` runs and clears active. So `settle` works.

But F-38 says: finished signal and isFinished() don't prove all native cleanup completed. And `_on_thread_finished` releases refs and calls `thread.deleteLater()`. There's a potential issue: `thread.deleteLater()` is called from the GUI thread on the QThread object; but the QThread object lives in the GUI thread (created there), so deleteLater is processed by GUI event loop. That's fine. But is the native thread fully exited when `finished` is emitted? Qt docs: finished is emitted "from the associated thread right before it finishes". Actually QThread::finished is emitted from the thread itself just before it finishes; the OS thread may still be alive briefly. So calling `thread.deleteLater()` after receiving finished (queued to GUI) — by then the thread likely ended, but not guaranteed. And `wait()` is the documented way to ensure. But the plan must avoid unbounded GUI wait. So propose QTimer-based non-blocking wait(0) poll.

Now, F-37: The core issue — Qt's `QThread::start()` on Windows. Let me recall Qt 6.12 qthread_win.cpp. In `QThreadPrivate::start`, it calls `CreateThread`. If CreateThread fails, it sets `state.storeRelease(NotStarted)` and returns 1 (failure), and `QThread::start()` (public) wraps: `d->start(...)`; Actually the public `QThread::start(Priority)` calls `d->start(prio)` then `d->started.storeRelease(true)`? Let me recall.

Actually the specific line range 389–481 referenced by Alice. In Qt 6.12 `qthread_win.cpp`:
- `QThreadPrivate::start` (static) does `CreateThread`. If `threadHandle == NULL` → `qWarning`, `data->state.storeRelease(QThread::Finished)`? Hmm. Let me think.

The user explicitly says:
- CreateThread failure: Qt may return the internal state to NotStarted; start() returns void; no successful worker entry.
- ResumeThread failure: Qt may emit a warning; internal QThread state may remain Running; Worker.run() may never execute.

Actually, in Qt's Windows implementation, after CreateThread with CREATE_SUSPENDED, it calls `ResumeThread(threadHandle)`. If ResumeThread returns -1 (failure), it calls `qWarning("QThread::start: Failed to resume new thread (%s)", ...)`. The thread object was created suspended; the state was set to Running before/around. Then it may call `CloseHandle`? The thread remains suspended forever. So yes, the native thread is created but never runs. `isRunning()` returns true (state Running). `finished` never emitted. `wait()` would block forever (if called with -1) because the thread never exits — actually wait() waits on the thread handle which never signals because the thread never runs to completion. wait(0) returns false forever. So a suspended thread is a permanent resource.

This is the core F-37/F-42 problem: In this failure mode, you have a real suspended native thread that cannot be resumed by public API (there is no public API to resume a QThread's OS thread). You cannot destroy the QThread safely (destroying a running QThread → crash). You cannot wait. You cannot terminate (prohibited). So the only safe options:
1. Avoid QThread entirely (use Python threading.Thread) — eliminates the Qt QThread lifecycle failure mode.
2. Use QThread but accept the failure mode is unrecoverable within process, and thus the only safe close/exit behavior is... problem.

Wait — but can we avoid the ResumeThread failure? The failure is extremely rare (ResumeThread fails only if handle invalid or thread terminated). But the plan must be rigorous. Alice insists: "If no complete safe design exists within the current approved scope, report BLOCKED."

So the honest answer: With QThread, there is a state (suspended native thread, Running state, no finished, cannot resume, cannot destroy, cannot terminate) that cannot be safely recovered using only public Qt API and without terminate/process-kill. Therefore a fully safe QThread lifecycle cannot be guaranteed. The options:
- B: Python threading.Thread. But this contradicts M03 §4's explicit "one dedicated Qt worker thread using a worker QObject moved to a QThread". That requires an M03 contract amendment (Owner-approved M03 is CLOSED; amendment requires Owner decision). Also M04's Mission §3.3/§4 references "worker thread" and "QThread.finished". Actually M04 Mission doesn't explicitly say QThread; M03 does. M04 AC-017 says "Database operations never run in the Qt worker thread". Hmm — that literally says "Qt worker thread". So AC-017 wording assumes Qt worker thread. Changing to Python thread would require amending AC-017 wording? That's a Mission change requiring Owner approval. And Mission §4.2 non-goals say "No ... parallel worker" — a single Python thread is still single worker. But the executor_kind is IN_PROCESS_DIAGNOSTICS; the model comment says "runs in-process inside one dedicated Qt worker thread". job_models.py docstring says "one dedicated Qt worker thread". So switching to Python threading.Thread would require amending that docstring (domain/job_models.py is explicitly OUT of allowlist — "no domain/job_models.py change"). So option B requires scope expansion beyond 27 paths (job_models.py docstring, possibly M03 amendment, AC-017 wording). That's a big deal.

Let me carefully evaluate:
- Option A (retain QThread): The ResumeThread failure state is unrecoverable. However, is it truly impossible to safely shut down? Let's think about process exit. If a suspended native thread exists and the QThread C++ object is destroyed at interpreter exit → Qt warns/crashes. If we keep a strong reference forever (module-global), then at Python interpreter finalization, the QThread object may still be destroyed by Python GC/Shiboken cleanup, or leaked. Leaking a suspended thread: the process exit will terminate all threads (Windows terminates the process). But if the QThread object is destroyed before process exit, Qt will abort ("QThread: Destroyed while thread is still running"). So we must prevent destruction until process termination, and ensure no Python-level destruction occurs. That's not provable in general with Shiboken/PySide.

Actually wait — the suspended thread case: the OS thread is created suspended. If the process exits, Windows terminates the process including suspended threads. So process exit is safe at OS level. The risk is the QThread destructor running during Python shutdown. If we keep a strong reference in a module-level global that's never deleted... Python module globals are cleared at interpreter shutdown (module dict cleared), which would drop the reference and destroy the QThread → potential crash. There's `atexit` ordering; PySide6 registers its own cleanup. This is exactly what Alice flags: "A module-global list or strong Python reference does not, by itself, prove safe object retention through Python interpreter finalization."

So Option A cannot prove safe interpreter shutdown. Therefore Option A fails F-42 unless we can guarantee the native thread exits.

But hold on: can we make the ResumeThread failure not occur by not using CREATE_SUSPENDED? Qt's implementation uses CreateThread with CREATE_SUSPENDED then ResumeThread to set the thread's priority etc. We can't change that.

Alternative C: "any other viable architecture using only already-approved runtime dependencies." Options:
- Use `concurrent.futures.ThreadPoolExecutor` (stdlib) with max_workers=1 — but still Python threads, same M03 conflict.
- Use a subprocess? Prohibited.
- Use a QRunnable/QThreadPool? QThreadPool threads are managed by Qt; a worker runnable runs in a pool thread. QThreadPool's threads start on demand and are recycled; if a pool thread fails to start... QThreadPool::start would just not run the runnable? Actually QThreadPool uses QThread internally; same underlying issue but the object lifecycle is managed by Qt and threads exit after a timeout (default 30s expiry) — still QThread objects. The suspend failure would leave a pool QThread suspended; QThreadPool doesn't expose it. Hmm, but QThreadPool still uses QThread with the same CreateThread/ResumeThread code. So same failure mode, but the object is owned by QThreadPool which won't try to destroy a "running" thread? QThreadPool's destructor calls waitForDone() which would block forever on a suspended thread! That's worse (unbounded wait at shutdown). So C via QThreadPool is not safer.
- Use a `QThread` subclass overriding `run()` — same native start path; same failure mode.

So the only architecture that removes the Qt native QThread failure mode is Python threading.Thread (or another stdlib thread primitive). But that requires M03 amendment.

Hmm, but wait. Let's reconsider whether the ResumeThread failure actually leaves the state Running and no finished. Let me check the actual Qt 6.12 source. The user gave a link. I'm permitted webfetch only with approval per request. The user has explicitly provided the URL and asked me to inspect it; but my agent policy says "Public internet retrieval is permitted only through webfetch after the user approves the individual request." The user has effectively requested this specific source inspection (they provided the link and mandated review). I think that constitutes approval for that specific URL. But to be safe and given the strict read-only instructions ("No external process execution" — webfetch isn't process execution; it's explicitly permitted with approval). The user explicitly asked to review the Qt source URL. I'll attempt to fetch the raw Qt source to verify the exact lines. Actually the GitHub blob URL may be heavy. Let me try the raw URL: https://raw.githubusercontent.com/qt/qtbase/v6.12.0/src/corelib/thread/qthread_win.cpp

But there's risk the fetch fails. Let me consider whether I need it. I have strong knowledge of the behavior. But to be precise and evidence-oriented, let me fetch the Qt docs and source. The user provided these links as "Relevant source" and "Review" — that's an individual approval. I'll fetch the qthread_win.cpp raw and the QThread docs. Actually, careful: the environment may not have internet. Let me try one fetch.

Actually, given the strictness, and that the user explicitly provided URLs and instructed "Re-evaluate Qt 6.12 Windows behavior. Relevant source: https://github.com/qt/qtbase/blob/v6.12.0/src/corelib/thread/qthread_win.cpp#L389-L481", I'll fetch the raw source. This is a single approved request.

Let me fetch it.

Actually, let me weigh: The response must be complete and evidence-oriented. If I can verify the source, I can cite exact lines. If fetch fails, I note UNVERIFIED and rely on documented behavior. Let me try.

Let me also read the remaining test files and app.py/diagnostics.py. Let me batch: read test_job_center_page.py, test_ui_smoke.py, app.py, diagnostics.py. And attempt webfetch.

I'll do multiple independent calls in one block: read app.py, diagnostics.py, test_ui_smoke.py, and webfetch raw qthread_win.cpp. But the webfetch is large; maybe fetch just the QThread docs page instead (smaller). Actually the source file is ~700 lines; raw fetch returns whole file. Fine.

Let me first read the Python files, then decide on fetch.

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

---

## Assistant

_Thinking:_

I have enough of the UI smoke tests. Now, let me verify the Qt behavior. I'll fetch the qthread_win.cpp raw source (the user explicitly provided the URL as the relevant source to inspect). This is a single approved request. Let me also fetch the QThread docs maybe. But to limit, I'll fetch the raw source.

Let me attempt.

This is the decisive technical question. The user supplied the exact Qt source URL, so I'll inspect it (single approved request) to verify the CreateThread/ResumeThread failure semantics rather than rely on memory.

**Tool: webfetch**

**Input:**
```json
{
  "url": "https://raw.githubusercontent.com/qt/qtbase/v6.12.0/src/corelib/thread/qthread_win.cpp",
  "format": "text"
}
```

// Copyright (C) 2016 The Qt Company Ltd.
// SPDX-License-Identifier: LicenseRef-Qt-Commercial OR LGPL-3.0-only OR GPL-2.0-only OR GPL-3.0-only
// Qt-Security score:significant reason:default

#include "qthread.h"
#include "qthread_p.h"

#include "qcoreapplication.h"
#include <private/qcoreapplication_p.h>
#include <private/qeventdispatcher_win_p.h>
#include "qloggingcategory.h"
#include "qmutex.h"
#include <private/quniquehandle_types_p.h>
#include <private/qwin32ticks_p.h>

#include <qt_windows.h>

#ifndef _MT
#  define _MT
#endif // _MT
#include <process.h>

extern "C" {
// MinGW is missing the declaration of SetThreadDescription:
WINBASEAPI
HRESULT
WINAPI
SetThreadDescription(
    _In_ HANDLE hThread,
    _In_ PCWSTR lpThreadDescription
    );
}

#ifndef THREAD_POWER_THROTTLING_EXECUTION_SPEED
#define THREAD_POWER_THROTTLING_EXECUTION_SPEED 0x1
#define THREAD_POWER_THROTTLING_CURRENT_VERSION 1

typedef struct _THREAD_POWER_THROTTLING_STATE {
    ULONG Version;
    ULONG ControlMask;
    ULONG StateMask;
} THREAD_POWER_THROTTLING_STATE;
#endif

#ifndef CREATE_WAITABLE_TIMER_HIGH_RESOLUTION
#define CREATE_WAITABLE_TIMER_HIGH_RESOLUTION 0x2
#endif

QT_BEGIN_NAMESPACE

Q_STATIC_LOGGING_CATEGORY(lcQThread, "qt.core.thread", QtWarningMsg)

#if QT_CONFIG(thread)

Q_CONSTINIT static thread_local QThreadData *currentThreadData = nullptr;

static void deref_current_thread_data(QThreadData *data);
static void destroy_current_thread_data(void *p)
{
    QThreadData *data = static_cast<QThreadData *>(p);
    QThread *thread = data->thread.loadAcquire();

    if (data->isAdopted) {
        // If this is an adopted thread, then QThreadData owns the QThread and
        // this is very likely the last reference. These pointers cannot be
        // null and there is no race.
        QThreadPrivate *thread_p = static_cast<QThreadPrivate *>(QObjectPrivate::get(thread));
        thread_p->finish();
    } else {
        // We may be racing the QThread destructor in another thread and it may
        // have begun destruction; we must not dereference the QThread pointer.
    }

    deref_current_thread_data(data);
}

// static
void deref_current_thread_data(QThreadData *data)
{
    // the QThread object may still have a reference, so this may not delete
    data->deref();

    // ... but we must reset it to zero before returning so we aren't
    // leaving a dangling pointer.
    currentThreadData = nullptr;
}

static QThreadData *get_thread_data()
{
    return currentThreadData;
}

static void set_thread_data(QThreadData *data) noexcept
{
    if (data) {
        struct Cleanup {
            Cleanup() { QThreadStoragePrivate::init(); }
            ~Cleanup() { destroy_current_thread_data(currentThreadData); }
        };
        static thread_local Cleanup currentThreadCleanup;
    }
    currentThreadData = data;
}

/*
    QThreadData
*/
void QThreadData::clearCurrentThreadData()
{
    set_thread_data(nullptr);
}

QThreadData *QThreadData::currentThreadData() noexcept
{
    return get_thread_data();
}

QThreadData *QThreadData::createCurrentThreadData()
{
    Q_ASSERT(!currentThreadData());

    QThreadData *data = new QThreadData();

    // This needs to be called prior to new QAdoptedThread() to avoid
    // recursion (see qobject.cpp).
    set_thread_data(data);

    QT_TRY {
        data->thread.storeRelease(new QAdoptedThread(data));
    } QT_CATCH(...) {
        deref_current_thread_data(data);
        QT_RETHROW;
    }
    return data;
}

void QAdoptedThread::init()
{
    d_func()->handle = GetCurrentThread();
}

/**************************************************************************
 ** QThreadPrivate
 *************************************************************************/

#endif // QT_CONFIG(thread)

QAbstractEventDispatcher *QThreadPrivate::createEventDispatcher(QThreadData *data)
{
    Q_UNUSED(data);
    return new QEventDispatcherWin32;
}

#if QT_CONFIG(thread)

unsigned int __stdcall QT_ENSURE_STACK_ALIGNED_FOR_SSE QThreadPrivate::start(void *arg) noexcept
{
    QThread *thr = reinterpret_cast<QThread *>(arg);
    QThreadData *data = QThreadData::get2(thr);

    data->ref();
    set_thread_data(data);
    data->threadId.storeRelaxed(QThread::currentThreadId());

    // If a QThread is restarted, reuse the QBindingStatus, too
    data->reuseBindingStatusForNewNativeThread();

    QThread::setTerminationEnabled(false);

    {
        QMutexLocker locker(&thr->d_func()->mutex);
        data->quitNow = thr->d_func()->exited;

        if (thr->d_func()->serviceLevel != QThread::QualityOfService::Auto)
            thr->d_func()->setQualityOfServiceLevel(thr->d_func()->serviceLevel);
    }

    data->ensureEventDispatcher();
    data->eventDispatcher.loadRelaxed()->startingUp();

    // sets the name of the current thread.
    QString threadName = std::exchange(thr->d_func()->objectName, {});
    if (Q_LIKELY(threadName.isEmpty()))
        threadName = QString::fromUtf8(thr->metaObject()->className());
#ifndef QT_WIN_SERVER_2016_COMPAT
    SetThreadDescription(GetCurrentThread(), reinterpret_cast<const wchar_t *>(threadName.utf16()));
#else
    HMODULE kernelbase = GetModuleHandleW(L"kernelbase.dll");
    if (kernelbase != NULL) {
        typedef HRESULT (WINAPI *DESCFUNC)(HANDLE, PCWSTR);

        DESCFUNC setThreadDescription =
            (DESCFUNC)GetProcAddress(kernelbase, "SetThreadDescription");
        if (setThreadDescription != NULL) {
            setThreadDescription(GetCurrentThread(),
                                 reinterpret_cast<const wchar_t *>(threadName.utf16()));
        }
    }
#endif

    emit thr->started(QThread::QPrivateSignal());
    QThread::setTerminationEnabled(true);
    thr->run();

    thr->d_func()->finish();
    return 0;
}

void QThreadPrivate::setQualityOfServiceLevel(QThread::QualityOfService qosLevel)
{
    Q_Q(QThread);
    serviceLevel = qosLevel;

#if (_WIN32_WINNT >= _WIN32_WINNT_WIN10_RS3)
    qCDebug(lcQThread) << "Setting thread QoS class to" << qosLevel << "for thread" << q;

    THREAD_POWER_THROTTLING_STATE state;
    memset(&state, 0, sizeof(state));
    state.Version = THREAD_POWER_THROTTLING_CURRENT_VERSION;

    switch (qosLevel) {
    case QThread::QualityOfService::Auto:
        state.ControlMask = 0; // Unset control of QoS
        state.StateMask = 0;
        break;
    case QThread::QualityOfService::Eco:
        state.ControlMask = THREAD_POWER_THROTTLING_EXECUTION_SPEED;
        state.StateMask = THREAD_POWER_THROTTLING_EXECUTION_SPEED;
        break;
    case QThread::QualityOfService::High:
        state.ControlMask = THREAD_POWER_THROTTLING_EXECUTION_SPEED;
        state.StateMask = 0; // Ask to disable throttling
        break;
    }
    if (!SetThreadInformation(::GetCurrentThread(), THREAD_INFORMATION_CLASS::ThreadPowerThrottling,
                              &state, sizeof(state))) {
        qErrnoWarning("Failed to set thread power throttling state");
    }
#endif
}

/*
    For regularly terminating threads, this will be called and executed by the thread as the
    last code before the thread exits. In that case, \a arg is the current QThread.

    However, this function will also be called by QThread::terminate (as well as wait() and
    setTerminationEnabled) to give Qt a chance to update the terminated thread's state and
    process pending DeleteLater events for objects that live in the terminated thread. And for
    adopted thread, this method is called by the thread watcher.

    In those cases, \a arg will not be the current thread.
*/
void QThreadPrivate::finish(bool lockAnyway) noexcept
{
    QThreadPrivate *d = this;
    QThread *thr = q_func();

    QMutexLocker locker(lockAnyway ? &d->mutex : nullptr);
    d->threadState = QThreadPrivate::Finishing;
    d->priority = QThread::InheritPriority;
    if (lockAnyway)
        locker.unlock();
    emit thr->finished(QThread::QPrivateSignal());
    QCoreApplicationPrivate::sendPostedEvents(nullptr, QEvent::DeferredDelete, d->data);
    QThreadStoragePrivate::finish(&d->data->tls);
    if (lockAnyway)
        locker.relock();

    QAbstractEventDispatcher *eventDispatcher = d->data->eventDispatcher.loadRelaxed();
    if (eventDispatcher) {
        d->data->eventDispatcher = 0;
        if (lockAnyway)
            locker.unlock();
        eventDispatcher->closingDown();
        delete eventDispatcher;
        if (lockAnyway)
            locker.relock();
    }

    d->threadState = QThreadPrivate::Finished;
    d->interruptionRequested.store(false, std::memory_order_relaxed);

    if (!d->waiters) {
        CloseHandle(d->handle);
        d->handle = 0;
    }
}

/**************************************************************************
 ** QThread
 *************************************************************************/

Qt::HANDLE QThread::currentThreadIdImpl() noexcept
{
    return reinterpret_cast<Qt::HANDLE>(quintptr(GetCurrentThreadId()));
}

int QThread::idealThreadCount() noexcept
{
    // Since Windows 11 & Server 2022, the process defaults to affinity to all
    // processor groups, even though each thread is limited to a specific
    // processor group. Prior to that, the application starts with affinity to
    // a specific group but the process becomes multi-group if the application
    // changes any thread's affinity to another group.
    //
    // https://learn.microsoft.com/en-us/windows/win32/procthread/processor-groups#behavior-starting-with-windows-11-and-windows-server-2022
    auto countArray = [](QSpan<const USHORT> groups) {
        int total = 0;
        for (USHORT group : groups)
            total += GetActiveProcessorCount(group);
        return total;
    };

    // Typical case: all but the largest systems will fit this array
    // Note: this API has been around since Windows 7.
    USHORT groups[16];
    USHORT groupCount = std::size(groups);
    if (Q_LIKELY(GetProcessGroupAffinity(HANDLE(-1), &groupCount, groups))) {
        return countArray({ groups, groupCount });
    } else if (groupCount > std::size(groups)) {
        // use a larger buffer
        auto buffer = static_cast<USHORT *>(alloca(sizeof(USHORT) * groupCount));
        if (GetProcessGroupAffinity(HANDLE(-1), &groupCount, buffer))
            return countArray({ buffer, groupCount });
    }

    // The new API failed, for some reason (it shouldn't have!). Fall back to
    // the oldest of APIs. Note this may be limited to 64 logical processors.
    SYSTEM_INFO sysinfo;
    GetSystemInfo(&sysinfo);
    return sysinfo.dwNumberOfProcessors;
}

void QThread::yieldCurrentThread()
{
    SwitchToThread();
}

#endif // QT_CONFIG(thread)

void QThread::sleep(std::chrono::nanoseconds nsecs)
{
    using namespace std::chrono;
    if (nsecs < 30ms) {
        QUniqueWin32NullHandle waitableTimerHandle;
        waitableTimerHandle.reset(CreateWaitableTimerEx(
                nullptr, nullptr, CREATE_WAITABLE_TIMER_HIGH_RESOLUTION, TIMER_ALL_ACCESS));
        if (waitableTimerHandle) {
            using namespace std::chrono_literals;
            // SetWaitableTimerEx's uses intervals of 100ns (0.1µs)
            const auto ticks100ns = ceil<QtPrivate::win32_ticks>(nsecs);
            LARGE_INTEGER i;
            // Negate to make it a relative timeout:
            i.QuadPart = std::min(-(ticks100ns.count()), -1ll);
            BOOL timerResult = SetWaitableTimerEx(
                    waitableTimerHandle.get(), &i,
                    0, // not periodic
                    nullptr, nullptr, // no callback
                    nullptr, // no wake context / don't wake from sleep
                    0); // lowest tolerated delay

            if (timerResult == TRUE) {
                if (WaitForSingleObject(waitableTimerHandle.get(), INFINITE) == ERROR_SUCCESS)
                    return;
            }
        }
    }
    // Fallback:
    ::Sleep(DWORD(ceil<milliseconds>(nsecs).count()));
}

void QThread::sleep(unsigned long secs)
{
    ::Sleep(secs * 1000);
}

void QThread::msleep(unsigned long msecs)
{
    ::Sleep(msecs);
}

void QThread::usleep(unsigned long usecs)
{
    sleep(std::chrono::microseconds(usecs));
}

#if QT_CONFIG(thread)

void QThread::start(Priority priority)
{
    Q_D(QThread);
    QMutexLocker locker(&d->mutex);

    if (d->threadState == QThreadPrivate::Finishing) {
        locker.unlock();
        wait();
        locker.relock();
    }

    if (d->threadState == QThreadPrivate::Running)
        return;

    // avoid interacting with the binding system
    d->objectName = d->extraData ? d->extraData->objectName.valueBypassingBindings()
                                 : QString();
    d->threadState = QThreadPrivate::Running;
    d->exited = false;
    d->returnCode = 0;
    d->interruptionRequested.store(false, std::memory_order_relaxed);

    /*
      NOTE: we create the thread in the suspended state, set the
      priority and then resume the thread.

      since threads are created with normal priority by default, we
      could get into a case where a thread (with priority less than
      NormalPriority) tries to create a new thread (also with priority
      less than NormalPriority), but the newly created thread preempts
      its 'parent' and runs at normal priority.
    */
#if defined(Q_CC_MSVC) && !defined(_DLL)
    // MSVC -MT or -MTd build
    d->handle = (Qt::HANDLE) _beginthreadex(NULL, d->stackSize, QThreadPrivate::start,
                                            this, CREATE_SUSPENDED, nullptr);
#else
    // MSVC -MD or -MDd or MinGW build
    d->handle = CreateThread(nullptr, d->stackSize,
                             reinterpret_cast<LPTHREAD_START_ROUTINE>(QThreadPrivate::start),
                             this, CREATE_SUSPENDED, nullptr);
#endif

    if (!d->handle) {
        qErrnoWarning("QThread::start: Failed to create thread");
        d->threadState = QThreadPrivate::NotStarted;
        return;
    }

    int prio;
    d->priority = priority;
    switch (priority) {
    case IdlePriority:
        prio = THREAD_PRIORITY_IDLE;
        break;

    case LowestPriority:
        prio = THREAD_PRIORITY_LOWEST;
        break;

    case LowPriority:
        prio = THREAD_PRIORITY_BELOW_NORMAL;
        break;

    case NormalPriority:
        prio = THREAD_PRIORITY_NORMAL;
        break;

    case HighPriority:
        prio = THREAD_PRIORITY_ABOVE_NORMAL;
        break;

    case HighestPriority:
        prio = THREAD_PRIORITY_HIGHEST;
        break;

    case TimeCriticalPriority:
        prio = THREAD_PRIORITY_TIME_CRITICAL;
        break;

    case InheritPriority:
    default:
        prio = GetThreadPriority(GetCurrentThread());
        break;
    }

    if (!SetThreadPriority(d->handle, prio)) {
        qErrnoWarning("QThread::start: Failed to set thread priority");
    }

    if (ResumeThread(d->handle) == (DWORD) -1) {
        qErrnoWarning("QThread::start: Failed to resume new thread");
    }
}

void QThread::terminate()
{
    Q_D(QThread);
    QMutexLocker locker(&d->mutex);
    if (d->threadState != QThreadPrivate::Running)
        return;
    if (!d->terminationEnabled) {
        d->terminatePending = true;
        return;
    }

    TerminateThread(d->handle, 0);
    d->finish(false);
}

bool QThreadPrivate::wait(QMutexLocker<QMutex> &locker, QDeadlineTimer deadline)
{
    Q_ASSERT(threadState != QThreadPrivate::Finished);
    Q_ASSERT(locker.isLocked());
    QThreadPrivate *d = this;

    ++d->waiters;
    locker.mutex()->unlock();

    bool ret = false;
    switch (WaitForSingleObject(d->handle, deadline.remainingTime())) {
    case WAIT_OBJECT_0:
        ret = true;
        break;
    case WAIT_FAILED:
        qErrnoWarning("QThread::wait: Thread wait failure");
        break;
    case WAIT_ABANDONED:
    case WAIT_TIMEOUT:
    default:
        break;
    }

    locker.mutex()->lock();
    --d->waiters;

    if (ret && d->threadState < QThreadPrivate::Finished) {
        // thread was terminated by someone else

        d->finish(false);
    }

    if (d->threadState == QThreadPrivate::Finished && !d->waiters) {
        CloseHandle(d->handle);
        d->handle = 0;
    }

    return ret;
}

void QThread::setTerminationEnabled(bool enabled)
{
    QThread *thr = currentThread();
    Q_ASSERT_X(thr != 0, "QThread::setTerminationEnabled()",
               "Current thread was not started with QThread.");
    QThreadPrivate *d = thr->d_func();
    QMutexLocker locker(&d->mutex);
    d->terminationEnabled = enabled;
    if (enabled && d->terminatePending) {
        d->finish(false);
        locker.unlock(); // don't leave the mutex locked!
        _endthreadex(0);
    }
}

// Caller must hold the mutex
void QThreadPrivate::setPriority(QThread::Priority threadPriority)
{
    // copied from start() with a few modifications:

    int prio;
    priority = threadPriority;
    switch (threadPriority) {
    case QThread::IdlePriority:
        prio = THREAD_PRIORITY_IDLE;
        break;

    case QThread::LowestPriority:
        prio = THREAD_PRIORITY_LOWEST;
        break;

    case QThread::LowPriority:
        prio = THREAD_PRIORITY_BELOW_NORMAL;
        break;

    case QThread::NormalPriority:
        prio = THREAD_PRIORITY_NORMAL;
        break;

    case QThread::HighPriority:
        prio = THREAD_PRIORITY_ABOVE_NORMAL;
        break;

    case QThread::HighestPriority:
        prio = THREAD_PRIORITY_HIGHEST;
        break;

    case QThread::TimeCriticalPriority:
        prio = THREAD_PRIORITY_TIME_CRITICAL;
        break;

    default:
        return;
    }

    if (!SetThreadPriority(handle, prio)) {
        qErrnoWarning("QThread::setPriority: Failed to set thread priority");
    }
}

#endif // QT_CONFIG(thread)

QT_END_NAMESPACE


---

## Assistant

_Thinking:_

The fetch succeeded, and importantly it shows the exact Qt 6.12.0 behavior. Let me analyze precisely:

1. `QThread::start()`:
- Sets `d->threadState = QThreadPrivate::Running;` BEFORE CreateThread.
- If `CreateThread` fails (`!d->handle`): logs `qErrnoWarning("Failed to create thread")`, sets `d->threadState = QThreadPrivate::NotStarted`, returns. So CreateThread failure → state NotStarted; isRunning() false, isFinished() false; no signals. This is F-32, already handled by R9.3's postcondition check (isRunning False, isFinished False → deterministic pre-start failure).

- `ResumeThread(d->handle) == -1`: logs `qErrnoWarning("Failed to resume new thread")` but **does NOT change threadState**. It remains `Running`. The handle remains valid. The thread was created with CREATE_SUSPENDED and never resumed. So:
  - `isRunning()` returns true (state Running).
  - `isFinished()` false.
  - The native thread is suspended and will never run `QThreadPrivate::start`, so `started`, `finished` never emitted.
  - `wait()` would block forever (WaitForSingleObject on the handle of a suspended thread → WAIT_TIMEOUT for finite timeout; WAIT_OBJECT_0 never until thread exits, which it never does).
  - The QThread destructor: `~QThread` asserts/warns if `d->threadState != NotStarted`? Let me recall. In Qt, `QThread::~QThread()`: if `d->threadState != QThreadPrivate::Finished` maybe calls `terminate()`? Actually the Qt docs say "Deleting a running QThread will probably result in a program crash." The destructor calls `d->data->thread` checks. In qthread.cpp: `QThread::~QThread() { Q_D(QThread); { QMutexLocker locker(&d->mutex); if (d->threadState != QThreadPrivate::NotStarted) qWarning("QThread: Destroyed while thread is still running"); ... } }` — Actually I recall it calls `terminate()` if `isRunning()`. Let me not overstate; the key point is the docs warn destroying a running QThread can crash.

So the ResumeThread failure is exactly the "unrecoverable suspended native thread" state. There is NO public Qt API to (a) resume it, (b) learn that resumption failed, (c) safely destroy it, (d) wait for it. `isRunning()` is the only signal and it's wrong (says running). `wait(0)` returns false forever. `terminate()` would call TerminateThread — prohibited by M03 §3.3 and Alice.

Crucially: even `QThread::terminate()` — in the ResumeThread failure, threadState==Running so terminate() would proceed: `if (d->terminationEnabled)` — the default terminationEnabled is true for a fresh thread? `d->terminationEnabled` set true in QThreadPrivate ctor. Then `TerminateThread(d->handle, 0); d->finish(false);` — TerminateThread on a suspended thread actually works (it terminates it). Then finish() sets state Finishing→Finished, emits finished, deletes event dispatcher (null), CloseHandle. That would clean it. But terminate() is explicitly prohibited ("Never use QThread.terminate()", M03 §3.3; Alice: "Do not use QThread.terminate()"). So we cannot use it.

Also note: calling terminate() would emit `finished` from the GUI thread (finish(false) called in terminate()), which could confuse the state machine, and TerminateThread is unsafe generally.

Therefore, the honest conclusion: **A fully safe QThread-based lifecycle cannot be proven** under the allowed API and prohibitions, because the ResumeThread failure path produces a permanently suspended native thread that cannot be detected (isRunning lies), cannot be resumed, cannot be waited, cannot be safely destroyed, and cannot be terminated without violating the prohibition. The only exits are:
- leave it suspended until process exit (and ensure the QThread object is never destroyed before the process ends) — but safe interpreter-finalization retention cannot be proven with PySide6/Shiboken; and
- the thread also holds a reference to the QThread object (`QThreadData->ref()` isn't incremented because the thread body never runs; but `d->data` is still referenced by the QThread object). The suspended thread has a pointer arg to `this`, but hasn't executed. If the QThread object is destroyed, then at process exit the suspended thread still holds a dangling `this` pointer; but it will never run, so no dereference. The danger is solely the QThread C++ object destruction while state != Finished (Qt warns/crashes).

So F-42: Quarantine is not safe because retention through interpreter finalization cannot be proven. Hence Option A fails F-37+F-42.

Now Option B: Python `threading.Thread`. Let's evaluate:
- Startup failure semantics: `Thread.start()` raises `RuntimeError` if it fails to start (Python's `_thread.start_new_thread` raises `RuntimeError: can't start new thread`). Actually `threading.Thread.start()` calls `_thread.start_new_thread(self._bootstrap, ())`; on failure it raises RuntimeError and sets `self._started`? Let's recall: `start()` does `_start_new_thread(self._bootstrap, ())`; in a try/except it does `with _active_limbo_lock: del _limbo[self]; raise`. So on failure it raises and the thread is removed from limbo; `_started` remains unset. So deterministic failure → can catch and settle INDETERMINATE. This is a big advantage: start failure is observable (exception), unlike QThread.start() void.
- Delayed scheduling semantics: Once `start()` returns, the thread is created and will be scheduled by the OS; Python gives no "entry" callback but the thread will run `_bootstrap` → `run()`. There is no "suspended forever" state; Windows `_beginthreadex` creates the thread in running state. If the OS cannot schedule it, it will eventually or the process exits. There is no ResumeThread-equivalent failure that leaves it permanently suspended. A created thread is runnable.
- Entry confirmation: the worker's `run()` sets an `entry_latch` (threading.Event) at the first line or immediately before dispatch; since the thread definitely runs once started, the latch will be set eventually (bounded by scheduler; not a permanent hang). But "eventually" is not a hard real-time bound; still, no permanent suspended state.
- Cancellation race: Use a single `threading.Lock` (mutex) guarding a dispatch state machine {PENDING, DISPATCHED, CANCELLED}. `cancel()` acquires the lock; if state==PENDING → set CANCELLED (callable will not run); if DISPATCHED → callable already running, cannot cancel (must wait for completion). The worker acquires the lock, checks state; if CANCELLED → skip callable, publish CANCELLED outcome; if PENDING → transition to DISPATCHED, then release lock, then call callable. This gives at-most-once and "no callable after cancellation wins" (linearization point = the lock-protected CAS from PENDING to DISPATCHED vs PENDING to CANCELLED).
- Callable-at-most-once proof: the state transition guard ensures only one thread can move PENDING→DISPATCHED; after that no re-dispatch.
- Completion proof: `thread.join(0)` / `is_alive()`; `join()` with no timeout blocks; `join(0)` non-blocking. `thread.is_alive()` returns False only after `run()` returns and the thread bootstrap finishes (Python's `_bootstrap_inner` sets `_is_stopped` and `_tstate_lock` release). Actually `is_alive()` returns `self._started.is_set() and not self._is_stopped`. `_is_stopped` is set at the end of `_bootstrap_inner` (after `run()` returns, in a finally). So `is_alive()==False` proves `run()` returned and the thread is finishing. But the OS thread may still be in teardown (`_thread` cleanup); `join()` waits for `_tstate_lock` which is released by `PyThreadState` cleanup at thread exit. So `join(0)`/`join(timeout)` is the documented synchronization. Still, for native thread full exit, `join()` without timeout is the full guarantee; `join(0)` returns whether finished. A QTimer-based `join(0)` poll is non-blocking and will eventually return True.
- Shutdown behavior: Python non-daemon threads are joined by `threading._shutdown()` at interpreter exit (registered via `threading._register_atexit`). If a worker is blocked, interpreter exit waits for it (unbounded) — but that's at process exit, and the close guard prevents GUI close while active. A daemon thread would be abandoned at exit (unsafe if it touches Python objects). Non-daemon is the safe choice but can hang exit if the callable blocks. The diagnostics callable is short/bounded; but "bounded" is an assumption.
- GUI-thread blocking risk: `Thread.start()` is quick; `join(0)` non-blocking; no GUI block. Good.
- Testability: easy deterministic tests (real threading, no Qt event loop dependency for the worker); but thread identity `threading.current_thread()`; no QThread object lifetime issues.
- Compatibility with accepted M03: **This is the crux.** M03 §4 explicitly mandates "Execute the registered callable in one dedicated Qt worker thread using a worker QObject moved to a QThread." M03 §4 also says "Connect cleanup to the real thread-finished signal." M03 §3.3 says "Never use QThread.terminate()." M04 AC-017 says "Database operations never run in the Qt worker thread". job_models.py `JobExecutorKind` docstring and module docstring say "one dedicated Qt worker thread." `job_controller.py` module docstring says "ONE dedicated Qt worker thread — a worker QObject moved to a QThread." So switching to `threading.Thread` requires:
  - Amend M03 §4 wording (Owner-accepted/closed Mission) — Owner decision.
  - Amend M04 AC-017 wording ("Qt worker thread" → "worker thread") — Mission change, Owner approval.
  - Modify job_models.py docstring (outside allowlist) — or leave docstring inconsistent (bad).
  - Modify job_controller.py docstring (in allowlist).
  - Possibly amend M04 Mission §2/§3.3 "worker thread" (generic, OK).
  - The M03 contract "worker QObject moved to a QThread" is a technical scope statement; replacing it is a contract amendment, not a mere implementation detail.
  - M03 is CLOSED; reopening it requires Owner authority. This is an "OWNER DECISION REQUIRED" item and scope expansion.

So Option B is technically safer but governance-blocking: requires M03 amendment + AC-017 wording amendment + likely job_models.py docstring (outside 27 paths). That's a SCOPE EXPANSION REQUIRED — NOT APPROVED.

Option C: other approaches with approved deps:
- `concurrent.futures.ThreadPoolExecutor(max_workers=1)` (stdlib): still a Python thread; same M03 conflict, plus executor lifecycle/shutdown semantics (shutdown(wait=True) blocks). No advantage over threading.Thread; adds a pool abstraction M03 forbids ("Do not introduce a thread pool"). So C-pool is worse and explicitly non-goal.
- `QThreadPool` + `QRunnable`: uses QThread internally; same CreateThread/ResumeThread path; `waitForDone()` at shutdown blocks forever on suspended thread → worse. And M03 forbids thread pool.
- A separate process (`multiprocessing`/subprocess): prohibited (no process execution; M03 §6; M04 §4.2).
- `QFuture`/`QtConcurrent`: Qt Concurrent may not even be in PySide6 default; uses QThreadPool; same issues.
- A pure synchronous call on GUI thread: violates M03 "worker thread" and would block GUI; not acceptable.
- `asyncio` event loop with a thread: still threads; no benefit.

So the only viable architecture that removes the Qt-native failure mode is Python `threading.Thread`, and it requires governance changes.

Alternatively: Retain QThread but **eliminate the ResumeThread-failure hazard by making the thread's non-entry recoverable**: impossible with public API. Unless... could we detect ResumeThread failure indirectly? `ResumeThread` failure leaves state Running and thread suspended. Could we call `QThread::wait(0)` in a loop forever? No, never finishes. Could we detect via a `QTimer` in the worker thread? The worker thread never runs an event loop (suspended), so no. Could we use `GetThreadId`/`OpenThread` to query suspend count? That's Win32 via ctypes — an external/unsafe approach not approved (and Qt handle is private). Not allowed.

Could we avoid the suspended state by using a `QThread` subclass and calling `start()`? No — Qt always creates suspended then resumes.

Therefore: **Within the current approved scope and prohibitions, no complete safe QThread lifecycle exists.** Report F-37/F-42 as BLOCKED at the architecture level, and recommend a governance decision between:
- (A-R) Retain QThread and formally accept an unprovable residual: NOT acceptable per Alice, so reject.
- (B) Migrate to `threading.Thread` with M03/AC-017 amendments (Owner decision + scope expansion).
- (C) Other: none viable without forbidden deps/process/pool.

Given Alice's instruction: "If no complete safe design exists within the current approved scope, report BLOCKED." So F-37 and F-42 → BLOCKED, with a recommended resolution path requiring Owner decision. This is the honest answer. I must not invent a workaround.

But wait — is there a subtlety? The ResumeThread failure is extraordinarily rare (ResumeThread fails only if the handle is invalid or the thread is already terminated). Could we argue the threat model excludes it? Alice explicitly demands we account for it and not resolve by documenting unsafe residual. So we must treat it as a real state.

Now F-38 (native completion and idempotent finalization):
- Qt's `finish()` (shown above) sets `threadState = Finishing`, emits `finished`, sends DeferredDelete events, finishes TLS, deletes event dispatcher, sets `threadState = Finished`, clears interruptionRequested, and `if (!d->waiters) { CloseHandle(d->handle); d->handle = 0; }`. Then the thread function returns 0 → the OS thread exits.
- So `finished` is emitted BEFORE `CloseHandle` and before the OS thread exits. The GUI receives the queued `finished` possibly before the OS thread has fully exited.
- `isFinished()` returns `threadState == Finished`. That's set before CloseHandle and before OS exit. So `isFinished()` True does NOT prove OS thread exit.
- `wait()` (with deadline) calls WaitForSingleObject on the handle; `WAIT_OBJECT_0` means the thread has exited (Windows: thread handle signaled when thread terminates). So successful `wait()` proves OS thread exit. `wait(0)` is a non-blocking probe: `WaitForSingleObject(handle, 0)`.
- Important: `finish()` may set `d->handle = 0` when no waiters. After that, `wait()` would be called with handle==0 → `WaitForSingleObject(0, ...)` → WAIT_FAILED with error. But `QThread::wait()` checks `if (d->threadState == Finished) return true;`? Let me recall qthread.cpp: `bool QThread::wait(QDeadlineTimer deadline) { Q_D(QThread); QMutexLocker locker(&d->mutex); return d->wait(locker, deadline); }` and `QThreadPrivate::wait` has `Q_ASSERT(threadState != Finished)`. Hmm, in release builds Q_ASSERT is no-op; then it calls WaitForSingleObject(d->handle==0,...) → fails. Actually there's also a check in `QThread::wait`: `if (d->threadState == QThreadPrivate::Finished) return true;`? I think there is. Let me not overstate. The safe design: call `wait(0)` only after `finished` delivery and while `isFinished()` may be true but `handle` may already be closed. If handle closed, wait returns true (if Qt short-circuits) or may fail. Need to verify qthread.cpp. But the plan can specify: use `wait(0)` as a probe; if it returns True → native exit proven; if False → schedule another QTimer tick; if `isFinished()` and wait(0) keeps returning False or errors → treat as INDETERMINATE-for-finalization and keep the reference (quarantine) — but that loops back to F-42 (can't prove). Hmm.

Actually for the normal case (thread ran to completion), `finish()` sets handle=0 if no waiters; then the OS thread exits. If GUI later calls `wait(0)` and Qt short-circuits on Finished → returns True, which would be a **false proof** of OS exit (thread may still be exiting). But the thread function has returned after finish(); the only remaining work is `_endthreadex`/thread exit. So "wait(0) True" after finished is strong but not absolute. To truly prove OS exit, you need the handle; but Qt closed it. Hmm.

This is subtle. The plan should state: On Qt 6.12 Windows, `finished` is emitted before the OS thread exits, and `finish()` may close the handle when there are no waiters. Therefore neither `isFinished()` nor a post-finished `wait(0)` can be treated as proof of OS-thread exit in all cases. The only reliable sync is `wait()` called while the handle is still open (i.e., a waiter registered before finish closes it). But registering a waiter means potentially blocking. A non-blocking `wait(0)` called from the GUI can race with `finish()` closing the handle. So a fully rigorous "native cleanup complete" proof on the GUI thread is not achievable with public API without either (a) a blocking wait that could hang, or (b) accepting a bounded residual.

But honestly, for the normal completion case, the practical requirement is: (1) don't destroy the QThread while running; (2) ensure the worker callable returned and mailbox published; (3) ensure `thread.finished` delivered; (4) then it's safe to release refs and deleteLater. The native OS thread will exit on its own; the QThread object's `deleteLater` is processed by the GUI event loop, and by the time it's processed (next event loop iteration), the OS thread has almost certainly exited. But "almost certainly" is not proof.

Given F-42's strictness, and that the QThread option is already BLOCKED by F-37, F-38 for QThread is moot (no safe QThread design). For the Python threading alternative, F-38 is cleanly solvable: `join(0)`/`is_alive()` and `join()` guarantee; `is_alive()==False` means `run()` returned and `_bootstrap_inner` finished; `join(0)` returns True only after `_tstate_lock` released (thread fully finished from Python's perspective). Still, `threading.Thread`'s `join()` doesn't guarantee the OS thread's kernel object is closed, but Python releases the thread state. For "native cleanup", `join()` is the documented sync. Good enough and provable at the Python level.

So my plan's position:
- F-37: BLOCKED for QThread; Option B (threading.Thread) is the only safe primitive but requires M03 + AC-017 amendments (Owner decision). Option C: none viable.
- F-42: BLOCKED for QThread (quarantine unsafe); resolved for Option B if approved (non-daemon thread, join semantics, close guard).
- F-38: For QThread, PARTIALLY RESOLVED but moot because QThread blocked; define idempotent finalization state machine that is architecture-agnostic; for threading.Thread, give precise join(0)/is_alive semantics and QTimer poll.
- F-39: SQLite path/handle: PARTIALLY RESOLVED; document residual; no handle binding with stdlib sqlite3; threat model must be explicitly defined; WAL/SHM handling.
- F-40: CI evidence: record runs #237/#238, PR #2; G8 BLOCKED.
- F-41: traceability preserved.

Now I need to be careful: the user says "Return the complete standalone Revision 9.4 plan" with 14 sections. This will be long. I must produce a comprehensive, well-structured plan.

Let me also verify a few more things:
- SQLite `sqlite3.connect` accepts a path; does it accept a file descriptor? Python 3.14 added `sqlite3.connect` with `uri=True`; there's also `sqlite3.Connection` no fd. Actually Python 3.12+ `sqlite3.connect(database, ...)` where database can be a path-like object. There's no fd support directly. There is `sqlite3.connect("file:...?mode=...", uri=True)`. So no handle binding. Confirmed by docs knowledge. Alice says exactly this.
- WAL persistence: `-wal` file persists after unclean close and contains committed transactions not yet checkpointed; must not be deleted. Confirmed.
- `-shm` normally removed on last connection close, can persist after crash. Confirmed.

Now let me also verify the 27-path proposal: 26 Mission paths + `tests/workbench/test_job_center_page.py` (MODIFY) = 27. Mission v0.2.0 proposal adds that path. The E.2 matrix lists 27 with #27 test_job_center_page.py M. Good.

But note: the E.2 matrix #24 says `job_center_page.py` maps to "012, 016, 018, 022, 031" — AC-031 doesn't exist (only 22 ACs). That's a typo in the R9 matrix likely meaning something else. I should flag it as a traceability defect to correct: AC-031 is not a canonical AC ID. Actually wait — maybe it's a test ID? "012, 016, 018, 022, 031" — 031 not valid. I'll note this as a correction under F-41: matrix row 24 references non-existent AC-031; must be corrected to canonical IDs only. Good catch, demonstrates independent inspection.

Also E.2 row 22 `job_controller.py` maps "008, 010, 011, 017, 018 — T10, T11, T23–T30" — plausible.

Now, the user asked to "Inspect the existing JobController, Worker, QThread, main_window Close Guard, SQLite design and all tests referenced by the current 27-path proposal." I've inspected job_controller, main_window close guard, job_models, app, tests. SQLite design doesn't exist yet (no infrastructure dir). Let me verify there's no infrastructure dir. The glob of src showed no infrastructure/application/ui/dialogs. Confirmed: those are CREATE paths, absent. Good — matches G3.

Let me also check diagnostics.py briefly for the collector (bounded, no I/O) — relevant to whether a Python thread is safe. Let me read it.

Also I should check the Repository Quality validator to confirm the 137 files / 89 targets / 38 missing (CI-reported, not run). I already saw the workflow and part of validator. That's enough; CI numbers are Alice-reported (CI-REPORTED).

Let me read diagnostics.py to confirm the callable is bounded and safe (no I/O, no network).

Also, I should check `test_job_center_page.py` to understand what M04 will modify. Let me read the head and relevant parts. Actually I have enough for the plan; but let me quickly read diagnostics.py and the first ~60 lines of test_job_center_page.py.

Let me do these reads.

The Qt 6.12.0 source confirms the exact failure semantics. Let me verify the collector's bound and the M03 page test surface to ground the architecture analysis.

**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\src\\quantforge_workbench\\diagnostics.py",
  "limit": 80
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\diagnostics.py, lines 1-80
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
[Output truncated. Continue reading with offset: 81]

**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\tests\\workbench\\test_job_center_page.py",
  "limit": 60
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\tests\workbench\test_job_center_page.py, lines 1-60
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
[Output truncated. Continue reading with offset: 61]

---

## Assistant

_Thinking:_

I have enough. Let me also quickly verify the current git HEAD identity? I cannot run git. The user provides checkpoints. I can note them as USER-REPORTED/UNVERIFIED (no shell). I should not read .git internals. I could read the AGENTS.md but not necessary.

Let me also check the Owner Approval Record more (version 1.2.0) to reference correctly. I already saw the header and §2.2 partial. Let me read the rest to see the 27-path / v0.2.0 status and any "not granted" statements. Actually the user says "Owner approval for the 27-path scope: NOT GRANTED." The Owner Approval v1.2.0 approves 26 paths. Let me read the rest of the approval record to be precise about what it says (e.g., it may mention future additions require new approval). Let me read lines 46-160.

Also I should read the AI_START_HERE protocol? Not strictly needed; I have governance. But the first-read sequence says read it. Given time, I'll skip deep reading but mention it. Actually the plan is about M04 technical design, and I have the key governance. Let me read the Owner Approval remainder quickly.

**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER\\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_OWNER_APPROVAL_FA.md",
  "offset": 46,
  "limit": 140
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_OWNER_APPROVAL_FA.md, lines 46-117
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

---

## Assistant

_Thinking:_

I now have the governance evidence. I have enough to produce the Revision 9.4 plan.

Let me carefully construct the 14-section plan. I need to be rigorous, evidence-based, and honest, marking F-37/F-38/F-42 as BLOCKED (at least for QThread), F-39 partially resolved, F-40 blocked, F-41 resolved at plan level only.

Key technical findings to include:

### F-37 detailed analysis (verified from Qt source)
- `QThread::start()` sets `threadState = Running` BEFORE CreateThread (line in `start`).
- CreateThread failure → `qErrnoWarning("Failed to create thread")`, `threadState = NotStarted`, return. `start()` is void. So isRunning()==False, isFinished()==False, no signals. Deterministic pre-start failure (F-32 already handles).
- ResumeThread failure → `qErrnoWarning("Failed to resume new thread")` but **no state change**; state remains Running. Thread created CREATE_SUSPENDED and never resumed. `isRunning()==True` is a lie; `started`/`finished` never emitted; `wait()` never returns WAIT_OBJECT_0; the native thread is permanently suspended.
- No public API to resume or query it. `QThread::terminate()` would TerminateThread but is prohibited (M03 §3.3 and Alice).
- Therefore isRunning() is not proof of entry; no timeout can distinguish "slow schedule" from "never scheduled" for a suspended thread (it will never run). Cancellation token doesn't help because the worker never executes the check.
- Linearization: define a dispatch lock state machine. But this only matters if the worker can run; in suspended state it never runs, so the callable never executes (at-most-once trivially satisfied), but completion/finalization/shutdown cannot be proven.

### Architecture options table
A. QThread retained: startup failure semantics (two distinct: CreateThread → NotStarted observable; ResumeThread → Running-but-suspended unrecoverable), delayed scheduling (normal), entry confirmation (only via started signal; but started is emitted after SetThreadDescription inside thread body — i.e., only if resumed), cancellation race (dispatch lock works only if worker runs), at-most-once (yes if runs), completion proof (finished + wait), shutdown (unprovable in suspended case), GUI blocking (wait must not block), testability (native integration needed; fake can't prove), M03 compat (yes), scope changes (none). Verdict: BLOCKED on F-37/F-42.
B. threading.Thread: startup failure (RuntimeError from start(), catchable → deterministic INDETERMINATE), delayed scheduling (thread created runnable; no permanent suspended state; eventual scheduling), entry confirmation (latch set as first action in target), cancellation race (lock-guarded PENDING/DISPATCHED/CANCELLED), at-most-once (lock CAS), completion proof (is_alive()/join(0)/join), shutdown (non-daemon joined by threading._shutdown; close guard prevents GUI close while active; process exit waits — bounded because diagnostics collector is short/bounded), GUI blocking (none; join(0) non-blocking), testability (real threads, deterministic), M03 compat (**NO** — M03 §4 mandates QThread; AC-017 says "Qt worker thread"; job_models docstring), scope changes (M03 amendment + M04 AC-017 wording + job_models docstring outside 27 + M03 §4 cleanup wording). Verdict: technically viable, governance/scope BLOCKED pending Owner decision.
C. QThreadPool/QRunnable: uses QThread internally; same CreateThread/ResumeThread; `waitForDone()` at shutdown would block forever on a suspended thread; M03 forbids thread pool. Reject.
C2. multiprocessing/subprocess: prohibited.
C3. synchronous GUI: violates M03 and blocks UI. Reject.

Conclusion: no complete safe design within current approved scope → BLOCKED. Report it.

### Formal state machine (§4)
Define states:
Controller run state: PREPARED, DISPATCH_PENDING, DISPATCHED_RUNNING, COMPLETION_RECORDED, FINALIZING, SETTLED, plus terminal outcomes. Worker dispatch state: PENDING, DISPATCHED, CANCELLED, RETURNED.
Linearization point: under a single lock, the transition PENDING→DISPATCHED (dispatch wins) vs PENDING→CANCELLED (cancellation wins). Whichever acquires the lock first wins; the other observes and does not invoke.
Races:
- cancel before dispatch: state CANCELLED; worker sees CANCELLED, does not call callable, publishes CANCELLED outcome.
- dispatch before cancel: state DISPATCHED; cancel returns "already dispatched"; callable runs exactly once; completion published.
- simultaneous: lock serializes; exactly one wins.
- cancelled then completion arrives: completion must not overwrite; terminal finality.
- duplicate completion: idempotent ignore.
No callable after cancellation wins: because the callable is invoked only in the branch that observed PENDING and wrote DISPATCHED while holding the lock; a subsequent cancel cannot un-dispatch. So if cancel wins (observed PENDING and wrote CANCELLED), the worker's later lock acquisition observes CANCELLED and skips.

But note M03 has no CANCELLED state; cancellation here is an internal dispatch-cancellation (not a JobState). It maps to INDETERMINATE settlement (no start) — but careful: M03 §3.3 says CANCELLED not claimed. We must not add a CANCELLED job state. Internal dispatch-cancel only prevents the callable; the run settles INDETERMINATE (with a reason) if it was configured as PREPARED but never dispatched. Actually if we cancel before dispatch, the run was PREPARED and never started → PREPARED→INDETERMINATE is legal. Good.

Also distinguish native thread created / resumed / entry observed / callable dispatched / callable returned / native exited. Define evidence for each:
- created: start() returned without exception (threading) / CreateThread succeeded (Qt, not observable via state reliably).
- resumed: Qt internal, not observable.
- entry observed: entry_latch set (worker first action) + started signal.
- dispatched: dispatch lock state DISPATCHED.
- returned: completion published (mailbox).
- native exited: join() (threading) / wait() success (Qt); is_alive()==False; isFinished() not sufficient.

### F-38 finalization state machine (§5)
States: RUN_ACTIVE → COMPLETION_PUBLISHED (mailbox) → TERMINAL_PERSISTED (if persistence) → FINISHED_SIGNAL_SEEN → NATIVE_EXIT_CONFIRMED → REFS_RELEASED → IDLE. Idempotent transitions; each guarded by a per-run generation token; repeated/crossed notifications ignored.
Ordering: mailbox publication BEFORE completion signal; persistence terminal write BEFORE releasing active; release active_run_id only after NATIVE_EXIT_CONFIRMED; QThread.deleteLater only after NATIVE_EXIT_CONFIRMED; no duplicate audit (the audit is part of the terminal transaction, not a separate signal).
For Qt: `finished` delivered → do not release refs; start a QTimer (e.g., 0/10ms) polling `wait(0)`; if True → NATIVE_EXIT_CONFIRMED; if False → keep polling with a bounded maximum number of ticks and, if exhausted, settle a finalization-failure state that does NOT release the reference and does NOT claim success — but this is the unprovable residual → ties to F-42 BLOCKED. For threading: `is_alive()`/`join(0)`.
Persistence failure during terminal finalization: preserve actual in-memory outcome; mark persistence NOT SAVED; storage DEGRADED; do not fabricate persisted state; still release after native exit; audit attempt? The audit is atomic with the row; if it fails, rollback → not persisted. Emit a storage warning UI. Do not duplicate.

### F-39 SQLite (§7)
- Path identity: resolve absolute path; `os.path.realpath`/`Path.resolve(strict=False)`; containment check via marker-walk; reject repo worktree.
- TOCTOU between validation and connect: a path string doesn't bind identity. With stdlib sqlite3, no way to pass an open HANDLE. `sqlite3.connect` opens the file itself. So there is an unavoidable race. Document residual.
- Could we use `sqlite3.connect("file:...?mode=rwc", uri=True)`? Still path-based.
- Win32 CreateFile handle binding is not possible with stdlib sqlite3 (no fd/handle parameter). Python 3.12+ has `sqlite3.connect` only path. (Note: there is a CPython proposal for `sqlite3.Connection` from fd? No.) So no handle binding.
- Directory handle `os.open(dir)` + `fstat` before/after: does not bind SQLite's connection.
- WAL: `-wal` persists after unclean close; part of DB state; must not be deleted/renamed/ignored. On open, SQLite performs recovery automatically; do not pre-delete.
- SHM: normally removed on last connection close; may persist after crash; do not reject DB because it exists.
- Sidecar behavior matrix: existing regular wal → allow (SQLite recovers); existing regular shm → allow; unexpected directory at sidecar path → fail closed (StoragePathError) before open? But careful: checking sidecar type before open is a TOCTOU too; we can check and then let SQLite handle. If it's a directory, SQLite open will fail → fail closed, no destructive cleanup. Symlink/reparse at sidecar → fail closed (do not follow), but SQLite may follow; document residual. Inaccessible sidecar → fail closed (SQLite error). Interrupted prior process → SQLite recovery; do not delete. Recovery failure → fail closed, non-zero exit, no recreate.
- Threat model boundary: accepted local threat model = single Windows user, no adversarial concurrent process under the same account is *assumed*; explicitly state this is an assumption, not a technical guarantee. Residual requires Owner risk acceptance → NOT APPROVED until explicit disposition.
- Tests: deterministic path-change test (rename/replace target between validate and connect using a seam/injection), distinct from Windows reparse-point test (skipped on non-Windows → SKIPPED, never PASS). AC-001 must be partial if platform test skipped.

### F-40 CI (§11)
- Run #237 ID 49494818719 push FAILURE; #238 ID 49494825467 PR FAILURE; repository-quality; failed step "Validate relative Markdown paths and JSON syntax"; 137 md, 89 relative targets, 38 missing, external inventory SKIPPED, validator tests SKIPPED. Attribution: 9 from session-77b59800, 29 from session-dcfaeca0 (2026-12-11). These are tracked files (not local root untracked). CI validates remote tree.
- PR #2 OPEN base main head assistant/direct-development head SHA 2db4c4e..., main 2cfe5ce..., not merged.
- G8 BLOCKED; separate from M04.
- Note: I must be careful: the primary report says "CURRENT LOCAL / REMOTE DEVELOPMENT HEAD: 2db4c4e...". Alice says Run #237/#238 at 2db4c4e. I'll record as CI-REPORTED (I did not run CI).

### F-41 traceability (§9)
- AC-017 only to tests proving DB thread ownership + worker isolation (T17, T29; T29 thread-identity).
- AC-013 to startup recovery tests (T13), not T33d.
- T33d is a launch-failure test, not startup recovery.
- T32f/T32g distinct latch-failure paths.
- All tests PLANNED / NOT EXECUTED.
- Also flag matrix row 24 AC-031 typo → correct to canonical IDs.

### §10 27-path matrix
Reproduce the 27-path matrix from E.2, corrected for AC-031 typo, and note #27 is Mission v0.2.0 proposal only (not approved). Identify that option B requires scope expansion: job_models.py (outside 27), possibly diagnostics.py? No. M03 doc. List:
SCOPE EXPANSION REQUIRED — NOT APPROVED:
- `src/quantforge_workbench/domain/job_models.py` (docstring/executor kind wording) — currently outside allowlist.
- M03 Mission document amendment (§4) — canonical doc, not a source path.
- M04 AC-017 wording amendment — canonical doc.
- Possibly `tests/workbench/test_job_controller.py` already in allowlist (fine).
- If a new test file for thread primitives is needed, it's already test_job_controller.py.
Also if we add a new infrastructure module for DB path/handle, it's already in the 20 CREATE (sqlite_database.py). Good.

### §12 M03/M04 contract amendments and Owner decisions
- Decision D-1: execution primitive (QThread vs threading.Thread). Owner + Alice.
- If B: amend M03 §4 (and §3.3 mention), M04 AC-017 wording, job_models docstring. Requires new Mission v0.3.0 / M03 v1.0.4? Owner decision.
- If A: must provide a proof of safe suspended-thread shutdown that Alice accepts; currently none → not approvable.
- Decision D-2: SQLite residual threat acceptance (same-user process) — Owner risk acceptance.
- Decision D-3: Mission v0.2.0 27th path approval — Owner.
- Decision D-4: CI debt repair ownership (separate governance action, outside M04).
- Decision D-5: G8 status.

### §13 blockers/residuals/stop conditions
- B-1: F-37 QThread unrecoverable suspended state.
- B-2: F-42 quarantine unprovable at interpreter finalization.
- B-3: F-39 no handle binding with stdlib sqlite3; residual threat.
- B-4: F-40 CI red; G8 blocked.
- B-5: Mission v0.2.0 not approved; 27th path not approved.
- B-6: no implementation; no tests executed.
Stop conditions: any path outside 27; new dep; QThread.terminate/TerminateThread/os._exit; schema change; M03 semantic change without amendment; secret.

### §14 gates
- Gate 1: Owner decision on execution primitive.
- Gate 2: Owner approval of Mission v0.2.0 / 27 paths.
- Gate 3: Owner risk acceptance for SQLite residual (or mitigation).
- Gate 4: CI repair (separate).
- Gate 5: fresh preflight + baseline.
- Gate 6: implementation.
- Gate 7: tests/evidence.
- Gate 8: Alice review, integration, exact-SHA CI.
- Gate 9: Owner acceptance.
All closed.

Now, I need to decide the final disposition honestly: F-37 BLOCKED, F-38 PARTIALLY RESOLVED (state machine defined; QThread native completion unprovable → subsumed by F-37/F-42 BLOCKED), F-39 PARTIALLY RESOLVED / residual NOT APPROVED, F-40 BLOCKED/VERIFIED (CI-REPORTED), F-41 RESOLVED AT PLAN LEVEL ONLY, F-42 BLOCKED.

Overall: Revision 9.4 plan status = BLOCKED — no complete safe design within current approved scope.

Important: The user's instruction says "Return the complete standalone Revision 9.4 plan in the response only." So I output the whole plan in the response. Final line exactly: "READ-ONLY PLAN REVISION 9.4 COMPLETE — AWAITING ALICE REVIEW."

Also: "Do not claim technical approval." I'll state NOT GRANTED.

Let me also be precise about evidence labels. Use VERIFIED, HISTORICAL, UNVERIFIED, BLOCKED, APPROVED, NOT APPROVED. And distinguish "source-inspected" from "runtime executed". I did inspect source (read-only). I did fetch Qt source. I did not run tests.

Let me note the repository identity:
- Working dir: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD
- Branch: assistant/direct-development (USER-REPORTED; not git-verified)
- HEAD: 2db4c4e... (USER/CI-REPORTED; UNVERIFIED locally, no shell)
- main: 2cfe5ce... (USER-REPORTED; UNVERIFIED)
- Canonical docs: Mission 04 v0.1.0 (DRAFT/NOT APPROVED), Owner Approval v1.2.0, Addendum v1.0.2, Mission 03 v1.0.3 (OWNER ACCEPTED/CLOSED), governance docs.
- 27-path matrix: 26 approved + 1 proposed.
- Source inspected: job_controller.py (515 lines), main_window.py close guard (440-455), job_models.py transitions (82-93), app.py, diagnostics.py, tests.

Let me write the plan. It will be long but structured. I must keep it precise and not overly verbose, but the user demands completeness (14 sections). I'll use tables and compact bullets.

Let me be careful about one more thing: the user says "Do not assume that a previous plan's technical conclusion is correct merely because it was marked resolved." I've independently verified Qt source. Good.

One more subtlety on F-37: Does `CreateThread` with `CREATE_SUSPENDED` and a failed `ResumeThread` really leave the thread suspended? Yes: CREATE_SUSPENDED creates the thread with suspend count 1; ResumeThread decrements. If ResumeThread fails (returns -1), the suspend count remains 1. The thread never runs. Confirmed by Win32 semantics. And Qt doesn't close the handle or change state. So the thread is leaked suspended. Correct.

Could `QThread::wait(0)` on a suspended thread ever return true? No, the thread hasn't exited. Could `isFinished()` become true? Only if finish() runs, which requires the thread body to run. No. So permanent.

Could we call `QThread::terminate()`? It would work (TerminateThread on suspended thread terminates it), but prohibited. So the only safe-by-prohibition path is unavailable.

Thus F-37 is genuinely BLOCKED for QThread.

Now, is there a way to avoid ever entering the ResumeThread failure by pre-creating the thread? No.

Could we reduce probability by retrying start()? After ResumeThread failure, threadState==Running, so `start()` returns immediately (guard `if (threadState == Running) return;`). So retry is a no-op. Confirms unrecoverable.

Great, I can cite this: `QThread::start()` has `if (d->threadState == QThreadPrivate::Running) return;` — so a second start() cannot recover a suspended thread.

This is a strong, source-verified argument. Include it.

Also for F-38: `finish()` sets `threadState = Finishing`, emits `finished`, then `Finished`, then `CloseHandle` if no waiters. So `finished` precedes native exit and handle close. And `isFinished()` is true at `Finished` before CloseHandle. Confirmed from fetched source. Cite.

Also note: `finished` is emitted from within `finish()` which runs in the worker thread (for normal termination), so the queued GUI delivery is asynchronous. Good.

Now F-39: Let me be precise about Python `sqlite3.connect`. It accepts `database` as path-like; `uri=True` for URI filenames. It does not accept a file descriptor/HANDLE. (CPython's `sqlite3.connect` signature: `connect(database, timeout=5.0, detect_types=0, isolation_level='', check_same_thread=True, factory=sqlite3.Connection, cached_statements=128, uri=False)`.) So no handle binding. I'll state this as VERIFIED from Python docs knowledge / and note "documented API; not executed". Actually I should be careful: I didn't fetch the Python docs. The user provided the docs URL as review material. I can rely on the documented signature; it's well-established. Mark as "VERIFIED (documented API)" but note not executed. Alternatively fetch the docs. Let me not over-fetch; I'll mark it VERIFIED from the documented stdlib API and state the limits.

Hmm, to be rigorous, maybe I should fetch the Python sqlite3 docs to confirm no fd support. The user provided the URL. But it's a minor point; the signature is stable. I'll state it as "documented; the connect() API takes a path/path-like or URI, not an OS handle." I'm confident.

Now let me think about whether the plan should *recommend* Option B or remain neutral. Alice says "Explicitly evaluate, without preselection." I'll evaluate all, then give a recommendation qualified: "If a Mission amendment is authorized, Option B is the only alternative that removes the unrecoverable native-thread state; it is not automatically compatible with M03 and requires the listed amendments. Otherwise the plan is BLOCKED." I'll avoid "preselecting" by clearly labeling it as conditional recommendation, not a decision.

Also note: Option B has its own residual: `threading.Thread` non-daemon + a callable that never returns → interpreter exit blocks (unbounded) at `threading._shutdown()`. The diagnostics callable is bounded (verified by docstring: synchronous, short, bounded; no I/O beyond read-only metadata). But "bounded" is an assertion, not a hard timeout. If the callable hangs, close guard blocks GUI close, and process exit waits. That's a bounded-task assumption. Also cancellation cannot interrupt a hung callable (no cooperative cancellation in the collector). M03 explicitly has no cancellation/timeout. So the residual is "a hung callable blocks shutdown" — same as M03's existing behavior; acceptable within M03's bounded-task contract. Document it.

Also Option B: `threading.Thread` is not a QObject; the "worker emits signals" contract in M03 §4 ("The worker emits typed signals") would need reinterpretation: the worker could call a thread-safe mailbox/callback and the controller polls or uses a Qt signal emitted from the controller on the GUI thread via `QMetaObject.invokeMethod`/a queued connection from a QObject bridge. Actually you can still emit a Qt signal from a Python thread if the QObject lives in the GUI thread? Qt signals can be emitted from any thread; with `Qt.QueuedConnection` (auto), the slot runs in the receiver's thread. But the emitting object's thread affinity matters for auto-connection resolution. If the worker is a plain Python object (not QObject), it can't emit Qt signals. You'd need a QObject bridge (e.g., a `_WorkerSignals(QObject)` living in GUI thread, with methods called from the worker thread that emit signals). Emitting a signal from a non-affinity thread is allowed; Qt posts a queued event to the receiver. So the design: a `QObject` signal bridge created on the GUI thread; worker (Python thread) calls `bridge.started.emit(run_id)` etc. This preserves GUI-thread slot delivery. But it changes M03 §4's "worker QObject moved to a QThread" wording and the R1 cleanup pattern (`thread.finished -> worker.deleteLater`). So amendments needed. Good detail.

Alternatively, the worker thread could use `QMetaObject.invokeMethod(controller, "_on_worker_started", Qt.QueuedConnection, ...)`. Either way, a Qt bridge is needed. Document.

Now let me also address the "entry confirmation" for Option B: the worker target function sets `entry_latch` then acquires dispatch lock. But there's a subtle race: the thread could be created but not scheduled for a long time. `entry_latch` eventually sets (no permanent suspension). A bounded wait can't *prove* it won't be scheduled later, but since the OS thread is runnable (not suspended), it will be scheduled unless the process is starved; and cancellation still works because the dispatch lock check happens before the callable. If we cancel before the worker acquires the lock, the worker later sees CANCELLED and skips. If the worker never runs, it never calls the callable (at-most-once holds), and `join()` at shutdown will wait for it — but a runnable-but-never-scheduled thread will eventually run and exit. So no permanent leak. This is the key advantage over QThread's suspended state.

But note: `threading.Thread.start()` can raise `RuntimeError` — deterministic. After it returns, the thread is started; Python's `_started` event is set. Good.

Now, "no callable may execute after cancellation wins": with the lock, yes. But what about the window between `PENDING→DISPATCHED` (lock released) and the actual function call? Once DISPATCHED is written, cancellation cannot win; the callable will execute (it's already committed). So "after cancellation wins" cannot happen. Correct.

Now, the plan's state machine must also map to M03 JobState transitions:
- PREPARED → RUNNING (on entry/dispatch confirmation).
- PREPARED → INDETERMINATE (launch failure, cancellation before dispatch, no-entry).
- RUNNING → PASSED/FAILED/INDETERMINATE.
No PREPARED→FAILED. No CANCELLED job state.

Now, the persistence interaction: M04 requires PREPARED committed before worker launch. If PREPARED persist fails → do not launch (no thread created). That's before the dispatch state machine. Good. Then RUNNING persisted after `started` consumed. Terminal persisted atomically with audit.

Now, one more F-38 nuance: "Preserve mailbox publication before completion signaling." The current M03 worker emits `succeeded(run_id, result)` directly; no mailbox. M04 R9 plan introduces a mailbox (a thread-safe store of the outcome) so that the controller can apply the *actual* outcome even if signals are crossed/lost. The finalization state machine must read the mailbox, not trust the signal payload. Good.

Now let me write the plan.

I must keep it readable. I'll use headings 1-14. Include tables. Be concise but complete. This will be maybe 4000-6000 words. That's acceptable given the task.

Let me draft.

I need to include:
1. Repository and canonical-document identity.
2. Complete F-37..F-42 disposition matrix.
3. QThread vs alternative execution architecture analysis.
4. Formal worker entry, cancellation and dispatch state machine.
5. Native completion and idempotent finalization sequence.
6. GUI close and application/interpreter shutdown analysis.
7. SQLite path, handle and WAL/SHM threat-model analysis.
8. Deterministic vs native integration test matrix.
9. Updated AC/test/evidence traceability.
10. Updated 27-path matrix and scope expansion.
11. Updated CI evidence and G8 status.
12. M03/M04 contract amendments and required Owner decisions.
13. Remaining blockers, residuals and stop conditions.
14. Explicit implementation and approval gates.

Let me make sure to include the 22 ACs mapping (at least a compact table). I have the exact AC text from Mission 04. I'll produce a compact traceability table with AC ID, short requirement, planned test(s), paths, evidence. That's a lot; I'll compress.

Also include F-01..F-36 preservation statement (not re-list all, but state preserved and traceable; the user says "PRESERVE all F-01 through F-36 decisions"). I'll state they are preserved by reference to R9.3 §A and the matrix, and note I did not re-open them except where F-37..F-42 supersede. But "Do not assume a previous plan's technical conclusion is correct merely because it was marked resolved" — I should note that F-01..F-36 are carried forward as prior decisions but are outside this revision's re-validation scope; any that depend on the execution primitive (F-30, F-31, F-32, F-35, F-36) are re-opened transitively if Option B is chosen. Good.

Actually F-30/F-31/F-32/F-35 relate to start()/moveToThread/latch — if Option B is chosen, those findings become obsolete/rewritten. I should explicitly note this dependency. That's important: F-31 (moveToThread returns bool), F-32 (silent start failure), F-30 (pre-start vs ambiguous start), F-35 (entry latch) are all QThread-specific. If Option B, they're superseded by the threading.Thread design. So they're "preserved as history but not applicable under Option B." Good nuance.

Let me include a "carry-forward dependency" note.

Now, regarding the 27-path matrix: I'll reproduce it with corrections. Row 24 AC-031 typo → replace with canonical AC-012, AC-016, AC-018, AC-022 (and T31). Also note row 22 job_controller AC-008/010/011/017/018. Row 23 main_window AC-006/007/016/022. Row 25 test_job_controller. Row 26 test_ui_smoke. Row 27 test_job_center_page (proposed).

Let me also make sure to identify that `job_center_page.py` (MODIFY) is in the approved 6 MODIFY paths, and `test_job_center_page.py` (MODIFY) is the 27th proposed. Good.

Now, the "27-path scope" includes test_job_center_page.py. The Owner Approval v1.2.0 approves 26. So 27 is NOT GRANTED. Confirmed.

Now CI: G8. The R9.3 E.6 had G1-G7; Alice now references G8. I'll define G8 as "exact-SHA repository-quality CI green" and mark BLOCKED. Actually G8 might have been added in R9.3; I'll define it explicitly as the CI gate. Wait, R9.3 E.6 listed G1-G7, and F-40 says "G8 remains BLOCKED". Perhaps G8 was added in R9.3 for CI. I'll present G1-G8 with G8 = exact-SHA repository-quality Check green. Good.

Let me also note the validator unit tests skipped because the validate step fails first (workflow steps are sequential; failure stops subsequent steps). VERIFIED from workflow file lines 34-43.

Now, the plan must not claim tests passed. I'll explicitly say all tests PLANNED/NOT EXECUTED.

Let me write the final answer now. I'll aim for precision and structure.

One more consideration: The user says "Do not claim to be the project owner or to have owner approval." I'll state "planner; no owner authority; technical approval NOT GRANTED."

Let me also include the exact evidence labels on claims.

Let me write.

I'll structure with a short evidence legend at top.

Draft the F-37..F-42 matrix:

| Finding | R9.3 status | R9.4 status | Basis | Required action |
| F-37 | OPEN BLOCKER | BLOCKED (QThread); conditionally resolvable only by Option B | Qt 6.12 source VERIFIED | Owner decision on primitive |
| F-38 | OPEN BLOCKER | PARTIALLY RESOLVED (state machine defined); QThread native-exit proof unprovable → subsumed BLOCKED | Qt finish() source VERIFIED | finalize under chosen primitive |
| F-39 | PARTIALLY RESOLVED | PARTIALLY RESOLVED / residual NOT APPROVED | stdlib sqlite3 API + sqlite WAL docs | Owner risk acceptance or mitigation |
| F-40 | BLOCKED VERIFIED | BLOCKED (CI-REPORTED) | CI run IDs | separate repair |
| F-41 | RESOLVED PLAN ONLY | RESOLVED AT PLAN LEVEL ONLY | prior mapping + correction | none until execution |
| F-42 | OPEN BLOCKER | BLOCKED (QThread quarantine unsafe) | interpreter finalization + Qt destructor | Owner decision |

Good.

Now let me write the whole thing.

I should mention the exact Qt source line anchors I verified. The fetched file shows:
- `QThread::start`: sets Running before CreateThread; `if (!d->handle) { qErrnoWarning("Failed to create thread"); d->threadState = NotStarted; return; }`; `if (ResumeThread(d->handle) == (DWORD) -1) { qErrnoWarning("Failed to resume new thread"); }` with no state change.
- `if (d->threadState == QThreadPrivate::Running) return;` guard.
- `QThreadPrivate::finish`: `d->threadState = Finishing; emit finished; sendPostedEvents(DeferredDelete); ... d->threadState = Finished; if (!d->waiters) { CloseHandle(d->handle); d->handle = 0; }`.
- `QThreadPrivate::wait`: WaitForSingleObject on handle; WAIT_OBJECT_0 → true.

I'll cite these as "v6.12.0 qthread_win.cpp (fetched this session)". The line numbers from the URL 389-481 correspond roughly to start/finish; I'll avoid precise line numbers since the raw fetch doesn't number lines, but I can cite function names. The user gave lines 389-481; I'll reference "QThread::start / QThreadPrivate::finish / QThreadPrivate::wait" by name.

Now write.

Also: For Option B, the "compatibility with accepted M03" must list all required contract amendments explicitly:
- M03 §4 bullet "Execute the registered callable in one dedicated Qt worker thread using a worker QObject moved to a QThread." → change to "one dedicated worker thread using Python threading.Thread (non-daemon), with a GUI-thread QObject signal bridge."
- M03 §4 bullet "Connect cleanup to the real thread-finished signal." → change to "join()/is_alive() completion."
- M03 §4 bullet "Keep strong references to the QThread and worker until the thread has actually finished." → "Python Thread and worker refs until join proves exit."
- M03 §3.3 "Never use QThread.terminate()." → keep (no terminate).
- M04 AC-017 wording "never run in the Qt worker thread" → "never run in the worker thread".
- M04 §2 / §3.3 "worker thread" generic — OK.
- `domain/job_models.py` docstrings ("one dedicated Qt worker thread", `JobExecutorKind` docstring) → module docstring is outside allowlist → scope expansion.
- `job_controller.py` module docstring (in allowlist) → update.
- `diagnostics.py` — no change (callable is thread-agnostic).
- Tests that reference `QThread`/`_worker`/`_thread` internals (test_job_controller.py) → rewrite; in allowlist.
- `test_ui_smoke.py` imports `QThread` — only imports; may not need change, but the close guard test may. In allowlist.

Also note: M03 is OWNER ACCEPTED / CLOSED v1.0.3. Amending it requires a new version (v1.0.4) and Owner approval; the M03 contract is the behavioral baseline. This is a significant governance action, not a planner decision.

Also note: M04 Mission v0.1.0 says "one dedicated Qt worker thread"? Let me check: Mission 04 §3.3 "The worker emits typed success/failure signals" — actually Mission 04 §3.3 says "Subsequent state changes are persisted by the GUI-thread controller after it consumes the actual worker signal." Mission 04 §4.2 non-goals "No ... parallel worker". Mission 04 AC-017 explicitly "Qt worker thread". So AC-017 is the explicit Qt reference. Also Mission 04 §2 bullet "The diagnostics worker executes the fixed M02 collector and receives no UI object." No "Qt" there. So AC-017 is the key M04 wording to amend. And the M03 "worker QObject moved to QThread" is the key M03 wording.

Good.

Now let me write the final response. I'll be thorough but avoid unnecessary repetition.

I'll also add a "What I did not do" line: no files edited, no tests run, no git, no MCP.

Let me produce the answer.

# QUANTFORGE — WB1-M04 READ-ONLY PLAN, REVISION 9.4

**Agent:** qf-planner (read-only)
**Mode:** STRICT READ-ONLY
**Plan status:** **BLOCKED** — no complete safe execution-primitive design exists inside the currently approved 27-path scope. See §2, §3, §13.
**Technical approval:** **NOT GRANTED**
**Owner approval of 27-path scope:** **NOT GRANTED**
**Implementation:** **NOT STARTED** · **Tests:** **NOT EXECUTED** · **qf-implementer:** **NOT ENABLED**

**Evidence legend:** `VERIFIED` = inspected in this session from repository source or the exact Qt 6.12.0 source; `CI-REPORTED` = supplied run metadata, not re-run; `HISTORICAL` = prior accepted checkpoint; `UNVERIFIED` = asserted but not independently provable here; `BLOCKED`; `NOT APPROVED`.

---

## 1. Repository and canonical-document identity

| Item | Value | Evidence |
|---|---|---|
| Working tree | `C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD` | VERIFIED (session cwd) |
| Branch | `assistant/direct-development` | USER-REPORTED / UNVERIFIED (no shell) |
| Development HEAD | `2db4c4e63b58874d1d5dc71fb5a9dddab7e4776d` | CI-REPORTED (`Run #237/#238` head) |
| `main` | `2cfe5ce1151132b0f4874fb70b87c3206d8543ca` | USER-REPORTED / UNVERIFIED |
| Mission | `QF-WB1-M04-001` v0.1.0 — **DRAFT / OWNER REVIEW REQUIRED / NOT APPROVED** | VERIFIED (`QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md:3-5`) |
| Owner Approval Record | `QF-WB1-M04-AUTH-001` v1.2.0 — approves **22 ACs + 26 paths** (20 CREATE + 6 MODIFY) | VERIFIED (`..._OWNER_APPROVAL_FA.md:4-5,27,47,59`) |
| Execution Addendum | `QF-WB1-M04-EXEC-ADD-001` v1.0.2 — execution-method only; 26 paths immutable | VERIFIED (`QF-WB1-M04-EXECUTION-ADDENDUM-001.md:4-5,37,53`) |
| M03 baseline | `QF-WB1-M03-001` v1.0.3 — **OWNER ACCEPTED / CLOSED**; §4 mandates “a worker QObject moved to a QThread” | VERIFIED (`QUANTFORGE_WORKBENCH_STAGE_1_MISSION_03_FA.md:5,140,144`) |
| Governance | `DEVELOPMENT_AND_VALIDATION_GOVERNANCE.md` (QF-GOV-002, QF-AGENT-009); `TECHNICAL_DECISION_AUTHORITY_AND_EVIDENCE_GOVERNANCE.md` v1.0.0 | VERIFIED |
| Primary report | `SESSION_ARCHIVE/2026-12-15/session-69d89056-…md` | VERIFIED (file read) |
| Previous plan | `SESSION_ARCHIVE/2026-12-15/session-0858d03e-…md` | VERIFIED (file read) |

**Source inspected this session (not executed):** `job_controller.py` (515 lines), `ui/main_window.py` close guard (`:440-455`), `domain/job_models.py` transition table (`:82-93`) and record invariants (`:173-256`), `app.py`, `diagnostics.py`, `tests/workbench/test_job_controller.py` (707 lines), `test_ui_smoke.py`, `test_job_center_page.py`; Mission 03/04, Owner Approval, Addendum, both governance documents; `.github/workflows/repository-quality.yml`; `tools/repository-quality/validate_repository.py` (resolution logic).

**Qt source inspected this session:** `qtbase v6.12.0 src/corelib/thread/qthread_win.cpp` (fetched, read-only) — `QThread::start`, `QThreadPrivate::start`, `QThreadPrivate::finish`, `QThreadPrivate::wait`.

**M03 lifecycle facts (VERIFIED):** `PREPARED→RUNNING, PREPARED→INDETERMINATE`; `RUNNING→{PASSED,FAILED,INDETERMINATE}`; all terminal states immutable; `PASSED` requires started_at+finished_at+duration+result; `INDETERMINATE` requires finished_at and no result; `QThread.terminate()` forbidden (`M03 §3.3`). **M04 AC-017 literal wording:** “Database operations never run in the **Qt worker thread**” (`Mission04:228`).

---

## 2. Complete F-37 … F-42 disposition matrix

| Finding | R9.3 state | R9.4 state | Determinative evidence | Required action |
|---|---|---|---|---|
| **F-37** ResumeThread failure / no-entry ambiguity | OPEN — BLOCKER | **BLOCKED (QThread primitive is unrecoverable)** | Qt6.12 `start()` sets `Running` *before* `CreateThread`; on `CreateThread` failure → `NotStarted`; on `ResumeThread()==-1` it logs **and leaves `Running` unchanged**; `if (threadState==Running) return;` makes retry a no-op | Owner decision on execution primitive (§3, §12) |
| **F-38** Native completion & idempotent finalization | OPEN — BLOCKER | **PARTIALLY RESOLVED** — architecture-agnostic idempotent state machine defined; QThread “native exit proven” is not achievable with public API (subsumed by F-37/F-42) | Qt `finish()` sets `Finishing→emit finished→DeferredDelete→Finished→CloseHandle`; `finished` and `isFinished()` both precede OS-thread exit | Finalize under chosen primitive (§5) |
| **F-39** SQLite path identity / TOCTOU / WAL-SHM | PARTIALLY RESOLVED | **PARTIALLY RESOLVED — residual NOT APPROVED** | `sqlite3.connect()` takes path/path-like/URI, **not** an OS handle; path string does not bind file identity; `-wal` is persistent state | Owner risk acceptance or approved scope change (§7, §12) |
| **F-40** Current CI & PR evidence | BLOCKED — VERIFIED | **BLOCKED (CI-REPORTED)** | Runs #237/#238 FAILURE; PR #2 OPEN/UNMERGED | Separate governance repair (§11) |
| **F-41** AC/test/evidence traceability | RESOLVED AT PLAN LEVEL ONLY | **RESOLVED AT PLAN LEVEL ONLY** | Mapping defects corrected (incl. non-existent `AC-031`) | None until execution (§9) |
| **F-42** Quarantine is not safe shutdown | OPEN — BLOCKER | **BLOCKED** | Qt warns destroying a *running* QThread can crash; module global does not prove retention through Python interpreter finalization; suspended thread can never exit | Owner decision (§6, §12) |

**Carry-forward dependency (important):** F-01…F-36 are preserved as prior decisions, **but** F-30 (pre-start vs ambiguous `start()`), F-31 (`moveToThread` bool), F-32 (silent `start()` failure) and F-35 (entry latch) are **QThread-specific** and are therefore *transitively re-opened* if Option B (non-Qt thread) is selected. They are preserved as history and superseded only by an explicit primitive change.

---

## 3. QThread versus alternative execution architecture

### 3.1 Verified QThread failure taxonomy (Qt 6.12.0, Windows)

| Stage | Qt 6.12 behaviour | Observable? | Recoverable with public API? |
|---|---|---|---|
| `start()` sets `threadState=Running` | before `CreateThread` | — | — |
| `CreateThread` fails | `qErrnoWarning`; `threadState=NotStarted`; return | `isRunning()==False`, `isFinished()==False` | Yes — deterministic pre-start failure |
| `ResumeThread()==-1` | `qErrnoWarning`; **state stays `Running`**; native thread remains `CREATE_SUSPENDED` | `isRunning()==True` (misleading); no `started`/`finished` | **No** |
| second `start()` on suspended thread | `if (threadState==Running) return;` | no effect | **No** |
| `wait(0)` on suspended thread | `WaitForSingleObject` never signals | always `False` | no |
| `terminate()` | `TerminateThread` + `finish()` | would work | **Prohibited** (M03 §3.3; Alice) |
| destroy QThread while `Running` | Qt documents crash risk | — | **No** |

**Consequence (VERIFIED):** after a ResumeThread failure there is a permanently suspended native thread that (a) reports `isRunning()==True`, (b) never emits `started`/`finished`, (c) can never be resumed or re-started, (d) can never be waited on, (e) cannot be safely destroyed, and (f) can only be removed by forbidden `terminate()`. A cancellation token cannot help because the worker body never executes the check. **`isRunning()` is not evidence of entry; no timeout distinguishes “never scheduled” from “scheduled later”, because a suspended thread is never scheduled at all.**

### 3.2 Option A — Retain QThread and define a fully safe lifecycle

| Property | Assessment |
|---|---|
| Startup-failure semantics | CreateThread → observable `NotStarted`/`isFinished()==False` (deterministic). ResumeThread → `Running` + permanently suspended (unbounded). |
| Delayed scheduling | Normal case safe; failure case is not “delayed”, it is *never*. |
| Entry confirmation | Only `started` signal or a worker-set latch inside the thread body — neither can fire while suspended. |
| Cancellation race | Lock-guarded dispatch works *only if the worker runs*; the suspended case never reaches the check. |
| Callable-at-most-once proof | Holds in both cases (suspended ⇒ callable never runs). |
| Completion proof | `finished` + successful `wait()` in the normal case; **no proof** in the suspended case. |
| Shutdown | **Unprovable.** No safe destroy, no wait, no terminate. A module-global reference cannot be proven to survive Python interpreter finalization. |
| GUI-thread blocking risk | Avoidable in normal case with `wait(0)` polling; the suspended case spins forever. |
| Testability | A fake test calling `Worker.run()` directly **does not** exercise a real suspended Windows thread; only native integration could. |
| M03 compatibility | Fully compatible (it *is* the M03 design). |
| Scope change | None. |
| **Verdict** | **BLOCKED** — F-37 and F-42 cannot be satisfied. |

### 3.3 Option B — Python `threading.Thread` (stdlib)

| Property | Assessment |
|---|---|
| Startup-failure semantics | `Thread.start()` raises `RuntimeError` on failure → **catchable, deterministic**, settle INDETERMINATE, no thread. |
| Delayed scheduling | A started thread is runnable; there is **no permanently-suspended state**. It will eventually be scheduled or the process exits. |
| Entry confirmation | `entry_latch` (threading.Event) set as the first worker action; bounded eventual, never permanent. |
| Cancellation race | Single `threading.Lock` over `{PENDING, DISPATCHED, CANCELLED}`; the PENDING→DISPATCHED vs PENDING→CANCELLED transition is the linearization point. |
| Callable-at-most-once proof | Exactly one lock-holding transition may write DISPATCHED; after that, cancellation cannot win. |
| Completion proof | `is_alive()==False` / `join(0)==True` proves `run()` returned and Python thread state torn down; `join()` (no timeout) is the full sync. |
| Shutdown | Non-daemon thread joined by `threading._shutdown()` at interpreter exit; the close guard prevents GUI close while active; a *hung* callable would block exit (same bounded-task assumption as M03). |
| GUI-thread blocking risk | None: `start()`, `join(0)`, `is_alive()` do not block the GUI. |
| Testability | Real deterministic threading tests; no QThread native lifetime. |
| **M03 compatibility** | **NO, as written.** M03 §4 mandates “a worker QObject moved to a QThread” and “connect cleanup to the real thread-finished signal”; AC-017 says “Qt worker thread”; `job_models.py` docstrings say “Qt worker thread”. |
| Required changes | M03 §4 amendment (Owner); M04 AC-017 wording amendment (Owner); `domain/job_models.py` docstring (**outside 27 paths**); a GUI-thread `QObject` signal bridge to preserve queued GUI slot delivery; rewrite of QThread-internal tests. |
| **Verdict** | Technically the only primitive that removes the unrecoverable state, but **BLOCKED pending Owner/Mission amendment**. Not automatically compatible with M03. |

### 3.4 Option C — other approved-dependency architectures

| Candidate | Result |
|---|---|
| `QThreadPool`/`QRunnable` | Uses QThread internally → same CreateThread/ResumeThread path; `waitForDone()` at shutdown blocks forever on a suspended thread; M03 forbids thread pools. **Reject.** |
| `concurrent.futures.ThreadPoolExecutor` | Python threads (Option B conflicts) + pool lifecycle; M03 forbids thread pools. **Reject as worse than B.** |
| `multiprocessing` / `subprocess` | Forbidden (M03 §6; M04 §4.2 “no subprocess”). **Reject.** |
| `QtConcurrent` / `QFuture` | Built on QThreadPool; no guarantee it is in the approved PySide6 surface; same failure path. **Reject.** |
| Synchronous GUI call | Violates M03 worker-thread contract and blocks UI. **Reject.** |

**Conclusion:** **No complete safe design exists within the currently approved scope.** This plan therefore reports **BLOCKED** rather than inventing a workaround. A conditional recommendation (not a decision): if an Owner-approved amendment is granted, Option B is the only alternative that eliminates the unrecoverable suspended-native-thread state; otherwise Option A cannot be approved on F-37/F-42.

---

## 4. Formal worker entry, cancellation and dispatch state machine

### 4.1 Controller run lifecycle (M03-preserving)

`PREPARED → START_PENDING → DISPATCH_CONFIRMED → RUNNING → TERMINAL_PERSISTED → FINALIZING → SETTLED`

with legal settle edges: `PREPARED→INDETERMINATE` (launch/no-entry/cancel-before-dispatch), `RUNNING→{PASSED,FAILED,INDETERMINATE}`. **No** `PREPARED→FAILED`; **no** invented `CANCELLED` `JobState` (M03 §3.3 unchanged). Internal dispatch-cancel is **not** a Job state.

### 4.2 Dispatch state (guarded by one `threading.Lock`)

`PENDING → DISPATCHED` (dispatch wins) **xor** `PENDING → CANCELLED` (cancellation wins). `DISPATCHED` is terminal for cancellation; `CANCELLED` is terminal for dispatch. The callable is invoked **only** by the branch that observed `PENDING` and wrote `DISPATCHED` while holding the lock.

### 4.3 Linearization point (exact)

The lock-protected compare-and-set on `PENDING`. Whichever of {worker dispatch, controller cancel} acquires the lock first wins; the loser observes the result and performs no callable invocation.

### 4.4 Race table

| Interleaving | Outcome | Callable? |
|---|---|---|
| cancel before lock | CANCELLED | never |
| dispatch before cancel | DISPATCHED | exactly once |
| simultaneous | lock serializes; one winner | winner-determined |
| cancel after DISPATCHED | cancel returns “already dispatched” | exactly once |
| duplicate completion | ignored (terminal finality) | — |
| completion after cancel | must not overwrite; settle INDETERMINATE only via the legal PREPARED edge | never |

### 4.5 Distinct lifecycle events and their *only* valid evidence

| Event | Valid evidence | Invalid evidence |
|---|---|---|
| native thread created | `Thread.start()` returned / `CreateThread` success | `isRunning()` |
| native thread resumed | (Qt-internal; not observable) | `isRunning()` |
| Python/Qt worker entry observed | `entry_latch` set inside the worker body | `isRunning()`, `isFinished()`, timeout alone |
| callable dispatched | dispatch lock state `DISPATCHED` | started signal alone |
| callable returned | mailbox outcome published | `finished` alone |
| native thread fully exited | `join()` success (B) / successful `wait()` (A, normal case only) | `isFinished()`, `finished` delivery, timeout |

**At-most-once proof:** the DISPATCHED transition is the sole gate; a second dispatch is impossible, and a cancellation that wins precludes any dispatch.

---

## 5. Native completion and idempotent finalization sequence

### 5.1 Verified Qt completion ordering (Qt 6.12.0)

`QThreadPrivate::finish()` executes: `threadState=Finishing` → `emit finished` → `sendPostedEvents(DeferredDelete)` → TLS shutdown → dispatcher teardown → `threadState=Finished` → `if (!waiters) { CloseHandle(handle); handle=0; }` → (thread function returns). Therefore **`finished` and `isFinished()` both occur before the OS thread exits**, and the handle may already be closed before any GUI-thread `wait(0)`.

### 5.2 Idempotent finalization state machine (architecture-agnostic)

`ACTIVE → COMPLETION_OBSERVED → MAILBOX_READ → TERMINAL_STATE_APPLIED(if persistence) → FINISHED_OBSERVED → NATIVE_EXIT_CONFIRMED → REFS_RELEASED → IDLE`

Rules:
1. `active_run_id` is released **only** at `NATIVE_EXIT_CONFIRMED`.
2. Mailbox outcome is published **before** any completion signal.
3. Terminal persistence + audit is one transaction **before** `FINISHED_OBSERVED`; failure ⇒ preserve in-memory outcome, mark NOT SAVED, storage DEGRADED, do **not** fabricate persisted state.
4. Every transition is keyed by `run_id`; duplicate/crossed notifications are no-ops (no double terminal transition, no duplicate audit).
5. No unbounded GUI wait, no busy-spin; GUI uses a `QTimer` tick (e.g. 0–10 ms).
6. `wait(0)` is a **probe only**: `True` ⇒ native exit proven (when the handle is still valid); `False` ⇒ schedule another tick. If the probe can never become `True` (suspended thread), the run is **not** finalized and the reference is **not** released — this is the F-37/F-42 BLOCKED residual, not a success.
7. For Option B: `join(0)`/`is_alive()` replace `wait(0)`; `join(0)==True` proves Python-thread completion and is the release gate.

### 5.3 Under Option A
The normal-path sequence is definable, but the “`wait(0)` stays `False` forever” branch has **no safe terminating action** without forbidden `terminate()`/destroy. Therefore F-38 is **PARTIALLY RESOLVED** and its completion guarantee is **BLOCKED** by F-37.

### 5.4 Under Option B
`is_alive()==False` / `join(0)==True` is a provable, non-blocking completion probe; release is unambiguous. Terminal persistence failure is handled per §5.2 rule 3 without blocking release.

---

## 6. GUI close and application/interpreter shutdown analysis

| Concern | Option A (QThread) | Option B (threading.Thread) |
|---|---|---|
| Close guard (`main_window.py:451-454`) | `is_active()` true while `_active_run_id` set; close rejected. In the suspended case `is_active()` can remain true **forever** → the app can never be closed normally. | `is_active()` clears only after `join(0)`/`is_alive()` proves exit; a runnable thread always eventually exits. |
| Destroy running worker while referenced | Qt warns/crashes; no safe destroy. | Python thread object can be retained safely; non-daemon joined at exit. |
| Suspended thread resume into finalized runtime | **Possible/unprovable** — thread never runs, but QThread destruction risk remains. | Not applicable. |
| Unbounded wait during GUI shutdown | Would occur if `wait()` used; forbidden. | `join(0)` non-blocking; close guard prevents close until exit. |
| Forced termination | Forbidden. | Forbidden. |
| Interpreter finalization | A module-global reference does **not** prove retention through Python/PySide6 finalization → QThread may be destroyed while `Running` → crash risk. **BLOCKED.** | `threading._shutdown()` joins non-daemon threads; a hung callable blocks exit (bounded-task assumption, same as M03). |
| `os._exit()` / process-kill / forced cleanup | **Rejected explicitly.** | **Rejected explicitly.** |

**Verdict:** Option A cannot prove safe GUI/interpreter shutdown (F-42 **BLOCKED**). Option B provides a defensible shutdown story, conditional on the M03/AC-017 amendments and the stated bounded-callable assumption.

---

## 7. SQLite path, handle and WAL/SHM threat model

### 7.1 Path identity and TOCTOU (VERIFIED limits)

- `sqlite3.connect(database, …, uri=False)` accepts a **path/path-like** (or a `file:` URI with `uri=True`); it does **not** accept an already-open Windows `HANDLE`/file descriptor. Therefore SQLite performs its own `CreateFile` on the path.
- Consequence: `os.open(directory)` + `fstat()` before/after `connect()` does **not** prove SQLite opened the same file object; a resolved absolute path string does **not** bind filesystem identity. A replacement/rename/reparse swap between validation and `connect()` is a real TOCTOU window.
- `Path.resolve(strict=False)` canonicalisation reduces but does not eliminate the window.

### 7.2 Would a Win32 `CreateFile` handle help?
Only if SQLite’s connection were bound to that handle. With the approved stdlib interface it is **not**. Using `ctypes`/Win32 to open the DB would create a second handle that does not constrain SQLite’s own open; it cannot prevent the relevant replacement reliably and would add an unapproved mechanism. **No handle-binding claim is made.**

### 7.3 WAL / SHM lifecycle (VERIFIED from SQLite WAL semantics)

- `-wal` may persist after an unclean final close and is **part of persistent database state**; it must **not** be deleted, renamed, discarded or treated as disposable.
- `-shm` is normally removed on last connection close but may persist after a crash; its existence must **not** cause rejection.
- Do **not** perform destructive cleanup before SQLite has opened and recovered the database.

### 7.4 Sidecar behaviour matrix (planned; fail-closed)

| Condition | Required behaviour |
|---|---|
| existing regular `-wal` | allow; SQLite recovery runs |
| existing regular `-shm` | allow |
| directory at sidecar path | fail closed with a typed storage-path error; no deletion |
| symlink/reparse at sidecar | fail closed; do not follow; no deletion (residual: SQLite may follow — documented) |
| inaccessible sidecar | fail closed (SQLite error surfaced) |
| interrupted prior process | allow SQLite recovery; no delete |
| recovery failure | fail closed; non-zero exit; no recreate/truncate/downgrade |

### 7.5 Threat-model boundary (explicit)

The accepted local threat model **assumes** a single Windows user with no adversarial concurrent process under the same account; this is an **assumption, not a technical guarantee**. Any residual requiring the exclusion of a same-account process is **NOT APPROVED** until the Owner gives explicit risk disposition. AC-001 evidence is **partial** if the Windows reparse-point test is skipped.

---

## 8. Deterministic versus native integration test matrix

| Test class | Determinism | What it can prove | What it cannot prove |
|---|---|---|---|
| Fake controller/worker unit tests | deterministic | state-machine transitions, dispatch/cancel linearization, idempotent finalization, persistence rollback | real Windows thread entry, ResumeThread failure, native exit |
| Fake “`Worker.run()` called directly” | deterministic | callable-once logic only | anything about a real suspended QThread |
| Real `threading.Thread` tests (Option B) | deterministic | start-failure raise, entry latch, cancel race, `join(0)` completion | OS-kernel teardown beyond Python `join()` |
| Real QThread normal-path integration | native | normal `started/finished`, `wait()` success, cleanup | the ResumeThread failure path (cannot be forced deterministically without private/Win32 hooks) |
| Windows reparse-point test | native (Windows only) | symlink/junction rejection | non-Windows; **skipped ⇒ SKIPPED, never PASS** |
| Windows GUI persistence/restart | native (Windows only) | AC-020 | — |

**Rule:** a fake test that calls `Worker.run()` does **not** prove real suspended-thread recovery. No test in this plan has been executed.

---

## 9. Updated AC / test / evidence traceability

All 22 canonical ACs are preserved **verbatim in meaning**. Mapping is plan-level only; **no test executed**.

| AC | Requirement (abridged, Mission text) | Planned tests | Primary paths | Evidence |
|---|---|---|---|---|
| 001 | DB only at approved LOCALAPPDATA path, outside repo; no DB/WAL/SHM under worktree | T01, T01b, T01c | `sqlite_database.py` | EV-01 |
| 002 | pinned stdlib sqlite3, pragmas, all DB calls GUI thread | T02, T17, T29 | `sqlite_database.py`, `job_controller.py` | EV-02, EV-17 |
| 003 | schema v1 transactional; unknown/newer fail closed | T03, T03b | `sqlite_migrations.py` | EV-03, EV-04 |
| 004 | three tables, indexes, constraints, user_version | T04 | `sqlite_migrations.py` | EV-04 |
| 005 | fixed typed/ranged settings; reject invalid | T05 | `settings_service.py`, `settings.py` | EV-05 |
| 006 | settings + audit atomic, survive restart | T06 | `sqlite_settings_repository.py` | EV-06 |
| 007 | Settings dialog last-page/window-size; no nav change | T07 | `settings_dialog.py`, `main_window.py` | EV-07 |
| 008 | every real run persisted with unique id/timestamps/safe result | T08, T09 | `sqlite_job_run_repository.py` | EV-08 |
| 009 | M03 transition matrix + terminal finality | T09, T09b | `sqlite_job_run_repository.py` | EV-09 |
| 010 | PREPARED committed before worker; failure ⇒ zero invocations | T10 | `job_controller.py` | EV-10 |
| 011 | transition + audit one transaction | T11 | `sqlite_job_run_repository.py` | EV-11 |
| 012 | all rows stored; UI ≤ latest 50 | T12 | repository + controller | EV-12 |
| 013 | stale PREPARED/RUNNING → INDETERMINATE + recovery event, no fabricated data | **T13** (startup recovery only) | `workbench_services.py` | EV-13 |
| 014 | fixed allowlisted event types/payloads, UTC-aware | T14 | `audit_events.py`, `sqlite_audit_repository.py` | EV-14 |
| 015 | audit UPDATE/DELETE rejected (application-level) | T15 | `sqlite_audit_repository.py` | EV-15 |
| 016 | read-only viewer newest 200, no edit/delete/export | T16 | `audit_log_dialog.py` | EV-16 |
| 017 | **DB never in the Qt worker thread; workers receive no DB/service/UI refs** | **T17, T29 only** (thread-identity + worker-isolation) | `job_controller.py`, `ports.py` | EV-17 |
| 018 | startup/job/settings failures visible, fail-closed, no memory fallback | T18 | `app.py`, `workbench_services.py` | EV-18 |
| 019 | M01/M02/M03 regression clean, no semantic drift | T19 | all | EV-19 |
| 020 | Windows baseline + persist Job across restart | T20 (manual) | `app.py` | EV-20 |
| 021 | no new dependency/network/process/secrets/repo-write/trading | T21 | — | EV-21 |
| 022 | storage status separate from Runtime Health; no capability marked implemented | T22 | `job_center_page.py` | EV-22 |

**F-41 corrections enforced:**
- **AC-017** maps **only** to T17 (thread identity) and T29 (worker isolation). No persistence test is mislabelled as AC-017 evidence.
- **AC-013** maps **only** to actual startup-recovery tests (T13), never to a launch-failure test.
- **T33d** is a `start()` launch-failure test and is **not** startup recovery.
- **T32f / T32g** remain two distinct latch-failure paths (pre-callable failure vs callable-entry failure).
- **Matrix defect corrected:** R9.3 row 24 (`job_center_page.py`) listed a non-existent `AC-031`; the canonical mapping is AC-012, AC-016, AC-018, AC-022 (and T31).

---

## 10. Updated 27-path matrix and separately identified scope expansion

The 26 Owner-approved paths are unchanged (20 CREATE + 6 MODIFY, `Mission04:269-305`). The 27th is a **Mission v0.2.0 proposal only**.

| # | Path | Op | AC / tests |
|---|---|---|---|
| 1 | `src/quantforge_workbench/application/__init__.py` | C | structural |
| 2 | `application/ports.py` | C | 002,008,014,018,022 |
| 3 | `application/settings_service.py` | C | 005,006,007,018 |
| 4 | `application/workbench_services.py` | C | 013,018,020 |
| 5 | `domain/audit_events.py` | C | 014,015 |
| 6 | `domain/settings.py` | C | 005 |
| 7 | `infrastructure/__init__.py` | C | structural |
| 8 | `infrastructure/sqlite_database.py` | C | 001,002,003 |
| 9 | `infrastructure/sqlite_migrations.py` | C | 003,004 |
| 10 | `infrastructure/sqlite_job_run_repository.py` | C | 008,011,012 |
| 11 | `infrastructure/sqlite_settings_repository.py` | C | 005,006 |
| 12 | `infrastructure/sqlite_audit_repository.py` | C | 014,015,016 |
| 13 | `ui/dialogs/__init__.py` | C | structural |
| 14 | `ui/dialogs/settings_dialog.py` | C | 006,007 |
| 15 | `ui/dialogs/audit_log_dialog.py` | C | 016 |
| 16 | `tests/workbench/test_sqlite_database.py` | C | 001–004 |
| 17 | `tests/workbench/test_settings_service.py` | C | 005–007 |
| 18 | `tests/workbench/test_job_run_persistence.py` | C | 008,009,011,012 |
| 19 | `tests/workbench/test_audit_log.py` | C | 014–016 |
| 20 | `tests/workbench/test_workbench_services.py` | C | 013,018,022 |
| 21 | `src/quantforge_workbench/app.py` | M | 018,020 |
| 22 | `job_controller.py` | M | 008,010,011,017,018 |
| 23 | `ui/main_window.py` | M | 006,007,016,022 |
| 24 | `ui/pages/job_center_page.py` | M | 012,016,018,022 (corrected) |
| 25 | `tests/workbench/test_job_controller.py` | M | 010,011,017 |
| 26 | `tests/workbench/test_ui_smoke.py` | M | 007,016,019,022 |
| 27 | `tests/workbench/test_job_center_page.py` | M | **PROPOSED v0.2.0 — NOT APPROVED** |

### SCOPE EXPANSION REQUIRED — NOT APPROVED (only if Option B is selected)

| Item | Why | Status |
|---|---|---|
| `src/quantforge_workbench/domain/job_models.py` | docstrings say “one dedicated Qt worker thread”; outside the 27 paths | **NOT APPROVED** |
| M03 Mission §4 (v1.0.3, OWNER CLOSED) | mandates “worker QObject moved to a QThread” and `finished` cleanup | **NOT APPROVED** |
| M04 AC-017 wording (“Qt worker thread”) | must become “worker thread” | **NOT APPROVED** |
| A GUI-thread `QObject` signal bridge | replaces the QThread signal path; may live in `job_controller.py` (in-scope) but is a contract change | **NOT APPROVED** |

No path is silently added; the matrix is not expanded.

---

## 11. Updated CI evidence and G8 status

| Run | Event | SHA | Job / failed step | Result |
|---|---|---|---|---|
| #237 `49494818719` | push | `2db4c4e6…` | `repository-quality` / “Validate relative Markdown paths and JSON syntax” | **FAILURE** (CI-REPORTED) |
| #238 `49494825467` | pull_request | `2db4c4e6…` | same | **FAILURE** (CI-REPORTED) |

Reported counts (CI-REPORTED): 137 Markdown files, 89 relative targets, **38 missing**, external URL inventory **SKIPPED**, validator unit tests **SKIPPED**. Attribution: **9** targets from `SESSION_ARCHIVE/2026-12-11/session-77b59800-…md`; **29** from `SESSION_ARCHIVE/2026-12-11/session-dcfaeca0-…md`. These are **tracked** files in the remote tree; the failures are **not** attributable to untracked root-level session exports. The validator resolves relative targets against `source.parent` (`validate_repository.py:242-249`), so a file’s location determines breakage; steps after a failed step are skipped (`repository-quality.yml:34-43`).

**PR #2:** OPEN, base `main`, head `assistant/direct-development`, head `2db4c4e6…`, main `2cfe5ce1…`, **not merged**. No PR/merge/close/comment/main operation is authorized.

**G8 — exact-SHA repository-quality Check green:** **BLOCKED**, and **separate** from M04 implementation.

---

## 12. M03/M04 contract amendments and required Owner decisions

| Decision | Scope | Current | Required authority |
|---|---|---|---|
| **D-1 Execution primitive** | QThread vs `threading.Thread` | NOT DECIDED | **Owner + Alice** |
| **D-2 Mission v0.2.0 / 27th path** | `test_job_center_page.py` | **NOT APPROVED** | Owner |
| **D-3 SQLite residual** | same-account concurrent process excluded by *assumption*, not guarantee | **NOT APPROVED** | Owner risk acceptance |
| **D-4 CI debt repair** | 38 missing targets in two tracked archives | **BLOCKED**, separate task | Alice (separate governance action) |
| **D-5 G8** | green exact-SHA CI | **BLOCKED** | Alice post-repair |

If **Option B** is chosen, the following amendments are mandatory *before* any source edit:
1. M03 §4: replace “QThread / worker QObject / thread-finished cleanup” wording; issue M03 v1.0.4 (Owner).
2. M04 AC-017: “Qt worker thread” → “worker thread”; issue Mission amendment (Owner).
3. `domain/job_models.py` docstrings (scope expansion, NOT APPROVED).
4. `job_controller.py` module docstring + QThread-internal tests rewritten (in-scope).
5. A GUI-thread `QObject` bridge to preserve queued slot delivery.

If **Option A** is retained, a proof of safe handling of the ResumeThread-suspended state (without `terminate()`, `TerminateThread`, `os._exit()`, process-kill or private Qt internals) must be produced and separately approved. **No such proof is currently available.**

**Current canonical authority:** Mission v0.1.0; Owner Approval Record v1.2.0; Addendum v1.0.2. Mission v0.2.0 = **PROPOSAL ONLY**. No canonical document is edited by this plan.

---

## 13. Remaining blockers, residuals and stop conditions

**Blockers**
- **B-1 (F-37):** QThread ResumeThread failure ⇒ permanently suspended native thread; `isRunning()` misreports; no public-API resume/wait/destroy; `terminate()` prohibited. **BLOCKED.**
- **B-2 (F-42):** Quarantine cannot prove safe retention through Python/PySide6 interpreter finalization; destroying a `Running` QThread can crash. **BLOCKED.**
- **B-3 (F-39):** no handle binding with stdlib `sqlite3`; path TOCTOU residual; WAL/SHM must be preserved. **Residual NOT APPROVED.**
- **B-4 (F-40):** repository-quality CI red at `2db4c4e6…`; **G8 BLOCKED**.
- **B-5:** Mission v0.2.0 and the 27th path are **NOT APPROVED**; `qf-implementer` **NOT ENABLED**.
- **B-6:** no implementation; all tests **NOT EXECUTED**.

**Stop conditions (unchanged + added)**
- Any path outside the 27; any new dependency; any schema v1 deviation; any `job_models.py`/`diagnostics.py`/capability/navigation change without amendment.
- Any use of `QThread.terminate()`, `TerminateThread`, `os._exit()`, process-kill, deliberate interpreter corruption or hidden forced cleanup.
- Any claim that `isRunning()`/`isFinished()`/`finished`/a timeout proves native entry or native exit.
- Any claim of handle binding with `sqlite3.connect()`.
- Any destructive WAL/SHM cleanup before SQLite recovery.
- Any new non-allowlisted test failure; any secret finding; any stale/dirty baseline.

**Explicit residuals carried forward (not silently accepted):** suspended-thread retention (A); same-account process TOCTOU (SQLite); hung-callable shutdown (B); skipped Windows reparse test ⇒ SKIPPED/partial AC-001.

---

## 14. Explicit implementation and approval gates (all currently closed)

| Gate | Requirement | Status |
|---|---|---|
| G0 | Owner decision D-1 (execution primitive) and D-3 (SQLite risk) | **CLOSED / NOT DECIDED** |
| G1 | Branch `assistant/direct-development`; local HEAD == freshly read remote HEAD | **UNVERIFIED** (no shell) |
| G2 | Tracked worktree/index clean; known untracked policy files preserved | **UNVERIFIED** |
| G3 | 20/20 CREATE absent; 6/6 MODIFY present; 27th path approval | **PARTIAL / NOT APPROVED** |
| G4 | Python 3.14.7 x64, PySide6/Qt 6.12.0, `pip check` exit 0 | HISTORICAL (2026-12-10) |
| G5 | Fresh full Workbench baseline from exact pinned source | **NOT EXECUTED** |
| G6 | OpenCode permissions re-checked; read-only probe | PARTIALLY VERIFIED / INCONCLUSIVE |
| G7 | Mission v0.2.0 Owner-approved (27 paths) | **NOT APPROVED** |
| G8 | exact-SHA repository-quality Check green | **BLOCKED** |
| G9 | Implementation | **NOT STARTED** |
| G10 | Tests/evidence | **NOT EXECUTED** |
| G11 | Alice independent review + integration + exact-SHA CI | **NOT GRANTED** |
| G12 | Owner acceptance / closure | **NOT GRANTED** |

No implementation may begin until G0–G8 are directly evidenced at one exact SHA. This plan grants no technical approval, no Owner approval and no execution authority.

---

**Planner disclosure:** No file was created, modified, deleted, renamed, staged or committed; no test, build, migration, shell, Git, MCP, plugin, Skill or qf-implementer action was performed. Claims marked `VERIFIED` derive from repository source and the exact Qt 6.12.0 source inspected this session; CI figures are `CI-REPORTED`; all tests are `PLANNED / NOT EXECUTED`.

READ-ONLY PLAN REVISION 9.4 COMPLETE — AWAITING ALICE REVIEW.
