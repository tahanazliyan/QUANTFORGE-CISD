# Revision 9.5 thread join blockers

**Session ID:** ses_d87077b93ffeAtTeUiG0etV1kp
**Created:** 12/15/2026, 12:41:22 PM
**Updated:** 12/15/2026, 12:47:19 PM

---

## User

QUANTFORGE — REVISION 9.5
MODE: STRICT READ-ONLY
AGENT: qf-planner

============================================================
AUTHORITATIVE CHECKPOINTS
============================================================

CURRENT LOCAL / REMOTE DEVELOPMENT HEAD:
83aa29d3460fc2ba3573c56c186be7e91e1aa9de

CURRENT MAIN:
2cfe5ce1151132b0f4874fb70b87c3206d8543ca

BRANCH:
assistant/direct-development

PRIMARY REPORT:
docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-15/session-d5e5d0f6-dfb8-432c-ad18-269264e49edc.md

PREVIOUS PLAN:
docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-15/session-69d89056-d6a6-4a46-b72f-d7024be1722c.md

============================================================
ALICE REVIEW — MANDATORY NEW FINDINGS
============================================================

F-43 — Python Thread.join() return semantics
STATUS: OPEN — BLOCKER

R9.4 uses expressions equivalent to:

    thread.join(0) == True

This is incorrect.

Python threading.Thread.join() returns None.
It does not return a Boolean indicating successful completion.

Inspect the exact Python 3.14.7 implementation and
official documentation.

Correct the proposed completion contract.

Do not infer that a return value from join() proves
successful termination.

Distinguish:
- join() invocation;
- join() return;
- is_alive() result;
- native OS thread termination;
- completion of Python thread cleanup.

Update every affected state machine, table, test and
evidence mapping.

============================================================

F-44 — join(0) and is_alive() may enter an unbounded
native join path on Windows
STATUS: OPEN — BLOCKER

Inspect exact CPython 3.14.7 sources:

https://github.com/python/cpython/blob/v3.14.7/Lib/threading.py

https://github.com/python/cpython/blob/v3.14.7/Modules/_threadmodule.c

https://github.com/python/cpython/blob/v3.14.7/Python/thread_nt.h

Focus on:

1. threading.Thread.is_alive()
2. ThreadHandle.is_done()
3. ThreadHandle_join()
4. join_thread()
5. PyThread_join_thread()
6. Windows WaitForSingleObject()

R9.4 proposes:

    thread.join(timeout=0)
    thread.is_alive()

as GUI-safe non-blocking probes.

This assumption must be challenged.

In CPython 3.14.7, when the thread-exiting event is
already signalled, the internal is_done/join path can
call join_thread(), which reaches Windows
WaitForSingleObject(INFINITE).

Therefore a zero timeout at the Python API level
must not automatically be described as a hard
non-blocking guarantee.

Required:

- Map the exact call chain.
- Identify the state in which the infinite native wait
  can occur.
- Distinguish ordinary running state from the
  thread-is-exiting boundary.
- Determine whether the GUI thread can enter this path.
- Do not use join(0) or is_alive() on the GUI thread
  until non-blocking behavior is genuinely proven.
- Do not use private CPython APIs as a production
  solution without a separately approved compatibility
  decision.

Evaluate safe alternatives, including:

A. A dedicated per-run reaper/observer thread that
   performs the native join outside the GUI thread.

B. A Windows wait-registration mechanism, only if it can
   be implemented and maintained without introducing
   unsafe Python callbacks during interpreter shutdown.

C. An architecture with no second observer thread,
   if a public standard-library API can prove the
   required native completion without blocking the GUI.

D. A revised M03 lifecycle contract that does not
   claim native termination before it is actually proven.

For each alternative document:
- GUI blocking;
- exact completion evidence;
- number of simultaneously active threads;
- thread ownership;
- cleanup;
- interpreter shutdown;
- dependency and platform implications;
- required Mission and scope changes.

A reaper thread is not automatically authorized.
M03 §4 prohibits multiple concurrent workers and
background services. Determine whether a per-run
reaper violates that contract or requires an amendment.

============================================================

F-45 — Python Thread.start() ambiguous partial startup
STATUS: OPEN — BLOCKER

Inspect CPython 3.14.7:

https://github.com/python/cpython/blob/v3.14.7/Lib/threading.py

The current implementation performs:

    try:
        _start_joinable_thread(...)
    except Exception:
        ...
        raise

    self._started.wait()

The wait for _started occurs outside the preceding
try/except block.

A caller-side interruption, including a possible
KeyboardInterrupt/BaseException during the wait after
native creation, may cause Thread.start() to raise
while the native thread has already been created and
may still enter run().

Do not classify every exception from Thread.start()
as proof that no thread exists.

Required analysis:

1. Distinguish failure before native creation.
2. Distinguish successful native creation.
3. Distinguish interruption after native creation but
   before _started.wait() returns.
4. Distinguish worker entry from Thread.start() return.
5. Define safe controller behavior for ambiguous
   partial startup.
6. Ensure callable-at-most-once.
7. Prevent cancellation from allowing a late callable.
8. Preserve references until actual completion.
9. Define how the Close Guard behaves.
10. Define application/interpreter shutdown.

Create:
- deterministic injected state-machine tests;
- a real CPython integration test where appropriate;
- explicit limitations for signals/interruption that
  cannot be made deterministic.

Never settle an ambiguous partial startup as
"no thread created" without evidence.

============================================================

F-46 — QThread.wait(0) completion proof
STATUS: OPEN — BLOCKER

Re-evaluate the R9.4 QThread completion proposal.

Inspect exact Qt 6.12.0 sources:

https://github.com/qt/qtbase/blob/v6.12.0/src/corelib/thread/qthread.cpp

https://github.com/qt/qtbase/blob/v6.12.0/src/corelib/thread/qthread_win.cpp

Focus on:

- QThread::wait()
- QThreadPrivate::wait()
- QThreadPrivate::finish()
- threadState == Finished fast-return behavior
- Windows CloseHandle timing

Determine whether wait(0), called after the GUI receives
the queued finished notification, necessarily waits
for the native OS thread to exit.

Do not assume it does.

Inspect whether:
- Qt enters Finished before returning from the native
  thread entry function;
- the handle may be closed when no waiters exist;
- QThread::wait() returns early when threadState is
  already Finished;
- the public API exposes sufficient evidence after
  that state transition.

If wait(0) cannot prove native OS exit in the relevant
post-finished state, mark that limitation explicitly.

Do not claim an OS-thread completion proof based solely
on a Qt state flag.

============================================================

F-47 — Non-daemon thread and interpreter shutdown
STATUS: OPEN — BLOCKER

R9.4 states that Python non-daemon threads are joined
during threading._shutdown().

This does not prove that application shutdown is always
bounded or safe.

Inspect CPython 3.14.7:

- threading._shutdown()
- ThreadHandle_join()
- PyThread_join_thread()
- PythonFinalizationError behavior

Evaluate:

1. Callable completes normally.
2. Callable is delayed.
3. Callable hangs indefinitely.
4. Callable is waiting on an unavailable resource.
5. GUI close is rejected while worker is active.
6. OS process shutdown begins while worker remains active.
7. Interpreter finalization begins while a join is pending.
8. A per-run reaper thread is also active.

Do not introduce:
- daemon threads as a silent workaround;
- os._exit();
- process-kill;
- forced termination;
- hidden shutdown bypasses.

M03 calls the production task bounded.
Verify the exact M03 contract and determine whether
the bounded assumption is sufficiently enforceable
or is only an operational expectation.

Any remaining unbounded-shutdown risk must be listed
as NOT APPROVED and may require Owner risk disposition.

============================================================

PRESERVE AND REASSESS PREVIOUS FINDINGS
============================================================

Preserve the complete history of:

F-37 — ResumeThread failure
F-38 — native completion/finalization
F-39 — SQLite path identity and WAL/SHM
F-40 — repository-quality CI
F-41 — AC/test/evidence traceability
F-42 — QThread Quarantine and shutdown

Do not mark F-37/F-38/F-42 resolved merely because
Option B is preferred.

Do not mark Option B safe until F-43 through F-47
have been independently resolved.

Reassess all F-01 through F-36 decisions affected
by a change in execution primitive.

Preserve all 22 canonical AC IDs and exact Mission
wording.

Preserve the proposed 27-path matrix.

Any additional path remains:

SCOPE EXPANSION REQUIRED — NOT APPROVED.

============================================================

UPDATED CI EVIDENCE — REVISION 9.4
============================================================

Revision 9.4 commit:
83aa29d3460fc2ba3573c56c186be7e91e1aa9de

Run #239:
ID 49502086350
Event: push
Conclusion: FAILURE

Run #240:
ID 49502098908
Event: pull_request
Conclusion: FAILURE

Both runs:
- Markdown files scanned: 138
- Relative targets: 90
- Missing targets: 39
- External targets counted by validator: 418
- External inventory step: SKIPPED
- Validator unit tests: SKIPPED

Missing-target attribution:
- 9 from session-77b59800-...md
- 29 from session-dcfaeca0-...md
- 1 new missing target from the Revision 9.4 archive:
  QSpan<const

The new archive's malformed relative target is a new
CI defect and must be included in the repository
evidence and E.5.

PR #2 remains OPEN:
Base: main
Head: assistant/direct-development
Head SHA: 83aa29d3460fc2ba3573c56c186be7e91e1aa9de
Main SHA: 2cfe5ce1151132b0f4874fb70b87c3206d8543ca

No PR operation, merge, close, comment or main update
is authorized.

G8 remains BLOCKED and separate from M04.

============================================================

REQUIRED PLAN CONTENT
============================================================

Produce a complete standalone Revision 9.5 plan:

1. Repository and canonical-document identity.
2. Complete F-37 through F-47 disposition matrix.
3. Exact CPython 3.14.7 startup and join call-chain analysis.
4. Exact Qt 6.12 Windows wait/finish/handle analysis.
5. Formal worker entry, cancellation and dispatch state machine.
6. QThread, threading.Thread and reaper architecture comparison.
7. GUI-thread blocking analysis.
8. Application/interpreter shutdown lifecycle.
9. SQLite path, handle and WAL/SHM residual.
10. Updated AC/test/evidence traceability.
11. Updated 27-path matrix and separate scope expansion.
12. Updated CI evidence and G8 status.
13. M03/M04 contract changes and Owner decisions.
14. Remaining blockers, stop conditions and gates.

Separate:
- VERIFIED source behavior;
- PLANNED architecture;
- UNVERIFIED assumptions;
- NOT APPROVED residuals.

Do not claim that a test passed if it was not executed.

Do not select Option B merely because Option A is blocked.

If no complete safe design exists, report BLOCKED.

============================================================

STRICT READ-ONLY RULES
============================================================

- No file modifications.
- No tests or builds.
- No migrations.
- No database creation or modification.
- No Git writes.
- No staging, commits, pushes or ref changes.
- No PR or repository-setting operations.
- No MCP, plugins or Skills.
- No qf-implementer.
- No source-code implementation.
- No OpenCode configuration changes.
- No external process execution.

Mission v0.2.0:
PROPOSAL ONLY.

Owner approval:
NOT GRANTED.

Implementation:
NOT STARTED.

Tests:
NOT EXECUTED.

Technical approval:
NOT GRANTED.

Return the complete Revision 9.5 plan in the response only.

Final line:

READ-ONLY PLAN REVISION 9.5 COMPLETE — AWAITING ALICE REVIEW. 

---

## Assistant

_Thinking:_

Let me start by inspecting the repository: read the primary report and previous plan, plus governance docs. Let me check the session archive files exist.

Let me begin with reads. We're read-only. Let me check the files.

I'll begin by locating the canonical documents and the two session reports, then verify the repository state as far as read-only inspection allows.

**Tool: glob**

**Input:**
```json
{
  "pattern": "docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-15/*.md"
}
```

C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-15\session-d5e5d0f6-dfb8-432c-ad18-269264e49edc.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-15\session-69d89056-d6a6-4a46-b72f-d7024be1722c.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-15\session-1e233303-bf6c-4529-8bf1-bdda2a00e270.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-15\session-0858d03e-9ce1-4562-b051-d93e0bbe762b.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-15\Readme.md

**Tool: glob**

**Input:**
```json
{
  "pattern": "QF-WB1-M04-EXECUTION-ADDENDUM-001.md"
}
```

C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QF-WB1-M04-EXECUTION-ADDENDUM-001.md

---

## Assistant

_Thinking:_

Now read the primary report (R9.4 archive) and previous plan. These may be large. Let me read them.

**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER\\SESSION_ARCHIVE\\2026-12-15\\session-d5e5d0f6-dfb8-432c-ad18-269264e49edc.md",
  "limit": 400
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-15\session-d5e5d0f6-dfb8-432c-ad18-269264e49edc.md, lines 1-400
1: # QuantForge R9.4 QThread plan
2: 
3: **Session ID:** ses_d87228039ffeTmvV1p2Q4CIE1i
4: **Created:** 12/15/2026, 12:11:51 PM
5: **Updated:** 12/15/2026, 12:20:06 PM
6: 
7: ---
8: 
9: ## User
10: 
11: QUANTFORGE — REVISION 9.4
12: MODE: STRICT READ-ONLY
13: AGENT: qf-planner
14: 
15: ============================================================
16: AUTHORITATIVE CHECKPOINTS
17: ============================================================
18: 
19: CURRENT LOCAL / REMOTE DEVELOPMENT HEAD:
20: 2db4c4e63b58874d1d5dc71fb5a9dddab7e4776d
21: 
22: CURRENT MAIN:
23: 2cfe5ce1151132b0f4874fb70b87c3206d8543ca
24: 
25: BRANCH:
26: assistant/direct-development
27: 
28: PRIMARY REPORT:
29: docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-15/session-69d89056-d6a6-4a46-b72f-d7024be1722c.md
30: 
31: PREVIOUS PLAN:
32: docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-15/session-0858d03e-9ce1-4562-b051-d93e0bbe762b.md
33: 
34: CANONICAL DOCUMENTS TO RE-READ:
35: - QUANTFORGE_WORKBENCH_STAGE_1_MISSION_03_FA.md
36: - QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md
37: - QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_OWNER_APPROVAL_FA.md
38: - QF-WB1-M04-EXECUTION-ADDENDUM-001.md
39: - TECHNICAL_DECISION_AUTHORITY_AND_EVIDENCE_GOVERNANCE.md
40: - DEVELOPMENT_AND_VALIDATION_GOVERNANCE.md
41: 
42: Inspect the existing JobController, Worker, QThread,
43: main_window Close Guard, SQLite design and all tests
44: referenced by the current 27-path proposal.
45: 
46: Do not assume that a previous plan's technical conclusion
47: is correct merely because it was marked resolved.
48: 
49: ============================================================
50: ALICE REVIEW — REVISION 9.4 MANDATORY CORRECTIONS
51: ============================================================
52: 
53: F-37 — QThread ResumeThread failure and no-entry ambiguity
54: STATUS: OPEN — BLOCKER
55: 
56: Re-evaluate Qt 6.12 Windows behavior.
57: 
58: Relevant source:
59: https://github.com/qt/qtbase/blob/v6.12.0/src/corelib/thread/qthread_win.cpp#L389-L481
60: 
61: Account for both failure modes:
62: 
63: A. CreateThread failure:
64: - Qt may return the internal state to NotStarted.
65: - start() returns void.
66: - No successful worker entry is established.
67: 
68: B. ResumeThread failure:
69: - Qt may emit a warning.
70: - The internal QThread state may remain Running.
71: - Worker.run() may never execute.
72: - No started/finished completion is guaranteed.
73: 
74: A. isRunning() == True is NOT proof of native worker entry.
75: 
76: CRITICAL REVIEW OF R9.3 P4:
77: 
78: The R9.3 proposal uses a bounded no-entry observation and
79: then linearizes cancellation, settles INDETERMINATE,
80: releases the Close Guard and quarantines the QThread pair.
81: 
82: This is NOT ACCEPTED as a complete solution.
83: 
84: A timeout or absence of a signal cannot prove that a
85: valid native thread will never be scheduled.
86: 
87: A cancellation token can prevent a late worker from
88: calling the user callable only if the worker eventually
89: executes the cancellation check.
90: 
91: It does NOT, by itself:
92: - prove that the native thread cannot resume;
93: - prove that the QThread can be destroyed;
94: - prove that Python/Qt shutdown is safe;
95: - prove that the Close Guard can safely be released.
96: 
97: Required analysis:
98: 
99: 1. Define the exact linearization point between:
100:    - controller cancellation;
101:    - worker entry;
102:    - callable dispatch.
103: 
104: 2. Define all races between PENDING, DISPATCHED and CANCELLED.
105:    No callable may execute after cancellation wins.
106: 
107: 3. Distinguish:
108:    - native thread created;
109:    - native thread resumed;
110:    - Python/Qt worker entry observed;
111:    - callable dispatched;
112:    - callable returned;
113:    - native thread fully exited.
114: 
115: 4. Do NOT infer native entry from:
116:    - isRunning();
117:    - isFinished();
118:    - QThread.started delivery;
119:    - a timeout alone.
120: 
121: 5. Evaluate whether the existing public Qt API can safely
122:    recover from the ResumeThread failure state.
123: 
124: 6. Do not use Qt private implementation internals as a
125:    production recovery mechanism unless the exact Qt-version
126:    and compatibility consequences are explicitly proposed
127:    and separately approved.
128: 
129: 7. Do not use QThread.terminate(), Win32 TerminateThread,
130:    process-kill workarounds or unsafe forced cleanup.
131: 
132: ARCHITECTURE ALTERNATIVES:
133: 
134: Explicitly evaluate, without preselecting:
135: 
136: A. Retain QThread and define a fully safe lifecycle.
137: 
138: B. Replace the execution primitive with Python
139:    threading.Thread or another standard-library approach,
140:    if it satisfies the accepted product and worker-isolation
141:    contract.
142: 
143: C. Identify any other viable architecture using only
144:    already-approved runtime dependencies.
145: 
146: For every option, document:
147: - startup failure semantics;
148: - delayed scheduling semantics;
149: - entry confirmation;
150: - cancellation race;
151: - callable-at-most-once proof;
152: - completion proof;
153: - shutdown behavior;
154: - GUI-thread blocking risk;
155: - testability;
156: - compatibility with accepted M03;
157: - required Mission and scope changes.
158: 
159: A Python threading.Thread alternative is only a proposal.
160: Do not assume it is automatically compatible with M03.
161: Inspect the actual accepted M03 wording and list all required
162: contract amendments if that alternative is selected.
163: 
164: If no complete safe design exists within the current
165: approved scope, report BLOCKED.
166: Do not invent a workaround to force a RESOLVED status.
167: 
168: Add deterministic state-machine tests where possible.
169: Clearly distinguish fake-adapter tests from genuine
170: Windows/Qt native integration tests.
171: 
172: A fake test that directly calls Worker.run() does not prove
173: that a real suspended Windows QThread is safely recovered.
174: 
175: ============================================================
176: 
177: F-38 — Native completion and idempotent finalization
178: STATUS: OPEN — BLOCKER
179: 
180: Review:
181: https://doc.qt.io/qt-6.12/qthread.html
182: 
183: Distinguish:
184: 
185: 1. Worker callable returned.
186: 2. QThread entered Finishing.
187: 3. QThread.finished was emitted.
188: 4. The GUI received the queued finished notification.
189: 5. Native thread cleanup completed.
190: 
191: The finished signal and isFinished() alone do not prove
192: that all native cleanup has completed.
193: 
194: Qt documentation states that wait() synchronizes with
195: all effects of the thread. On Windows, successful wait()
196: also waits until the operating-system thread has fully exited.
197: 
198: Evaluate wait(0) as a NON-BLOCKING completion probe only.
199: Do not assume it is safe without examining the target
200: Qt 6.12 behavior and testing the GUI-thread path.
201: 
202: Required:
203: 
204: - No unbounded GUI-thread wait.
205: - No busy-spin polling.
206: - No release of active_run_id before the accepted
207:   finalization condition.
208: - No premature destruction of QThread or Worker.
209: - No duplicate terminal transition.
210: - No duplicate audit event.
211: - No fabricated outcome when lifecycle evidence is missing.
212: - Preserve mailbox publication before completion signaling.
213: - Preserve M03 state transition rules unless a separately
214:   approved Mission amendment changes them.
215: 
216: Define a precise, idempotent finalization state machine.
217: 
218: For a QThread-based option, evaluate a GUI QTimer-based
219: non-blocking wait(0) poll after the relevant finished
220: delivery. Define what happens when wait(0) returns False.
221: 
222: For a Python threading.Thread option, evaluate non-blocking
223: join(0), is_alive(), thread completion and shutdown semantics.
224: 
225: Add tests for:
226: - isFinished becoming True before GUI delivery of finished;
227: - finished delivered while native cleanup is still ongoing;
228: - wait(0) initially False and later True;
229: - repeated or crossed finalization notifications;
230: - persistence failure during terminal finalization;
231: - GUI event loop remaining responsive.
232: 
233: A proposed test must not claim to prove native behavior
234: unless it actually exercises the native integration path.
235: 
236: ============================================================
237: 
238: F-39 — SQLite path identity, TOCTOU and WAL/SHM
239: STATUS: PARTIALLY RESOLVED — OPEN RESIDUAL
240: 
241: Review:
242: https://www.sqlite.org/wal.html
243: https://docs.python.org/3/library/sqlite3.html#sqlite3.connect
244: 
245: R9.3 acknowledged path-to-file TOCTOU, but its storage
246: sidecar assumptions remain incomplete.
247: 
248: MANDATORY CORRECTIONS:
249: 
250: 1. WAL persistence
251: 
252: A -wal file may remain after the final process exits
253: without a clean SQLite close.
254: 
255: It is part of the persistent database state.
256: It must not be deleted, discarded, renamed or treated
257: as a disposable stale artifact.
258: 
259: 2. SHM lifecycle
260: 
261: The -shm file is normally removed when the last connection
262: closes, but its existence must not be treated as impossible.
263: 
264: Do not reject a database merely because an expected
265: SQLite sidecar already exists.
266: 
267: 3. Existing sidecar validation
268: 
269: Define behavior for:
270: - existing regular -wal file;
271: - existing regular -shm file;
272: - unexpected directory at a sidecar path;
273: - symlink/reparse point at a sidecar path;
274: - inaccessible sidecar;
275: - interrupted prior SQLite process;
276: - SQLite recovery failure.
277: 
278: Do not perform destructive cleanup before SQLite has
279: safely opened and recovered the database.
280: 
281: 4. Actual handle binding
282: 
283: Python sqlite3.connect() accepts a database path/path-like
284: object. It does not accept an already-open Windows file
285: HANDLE or file descriptor as the database connection.
286: 
287: Therefore:
288: - os.open() of the directory is not proof that SQLite
289:   opened the same underlying database object;
290: - fstat() before/after connect is not proof against every
291:   path replacement race;
292: - a resolved absolute path string does not bind file identity.
293: 
294: If proposing Win32 CreateFile handles, specify:
295: - exact access flags;
296: - exact sharing flags;
297: - reparse-point handling;
298: - directory and database file identity;
299: - sidecar identity;
300: - interaction with SQLite's own CreateFile calls;
301: - whether the handle actually prevents the relevant
302:   replacement operation;
303: - deterministic Windows tests;
304: - whether SQLite is genuinely bound to that handle.
305: 
306: Do not claim handle binding unless SQLite's actual
307: connection is demonstrably bound to the same file object.
308: 
309: 5. Threat-model boundary
310: 
311: If robust handle binding cannot be achieved with the
312: approved stdlib SQLite interface and no new dependency,
313: document the residual honestly.
314: 
315: Explicitly define whether the accepted local threat model
316: excludes another process running under the same Windows
317: user account.
318: 
319: Do not present a single-user assumption as a technical
320: security guarantee.
321: 
322: Any residual threat requiring Owner risk acceptance must
323: remain NOT APPROVED until explicit Owner disposition.
324: 
325: 6. Tests
326: 
327: Add a deterministic path-change test that changes the
328: resolved target between validation and connection.
329: 
330: Distinguish it from a genuine Windows reparse-point test.
331: 
332: A skipped Windows symlink/junction test is SKIPPED,
333: never PASS.
334: 
335: AC-001 evidence must be marked partial if the required
336: platform-specific test is skipped.
337: 
338: ============================================================
339: 
340: F-40 — Current repository-quality CI and PR evidence
341: STATUS: BLOCKED — VERIFIED
342: 
343: Current Revision 9.3 commit:
344: 2db4c4e63b58874d1d5dc71fb5a9dddab7e4776d
345: 
346: Run #237:
347: ID 49494818719
348: Event: push
349: Conclusion: FAILURE
350: Job: repository-quality
351: Failed step: Validate relative Markdown paths and JSON syntax
352: 
353: Run #238:
354: ID 49494825467
355: Event: pull_request
356: Conclusion: FAILURE
357: Job: repository-quality
358: Failed step: Validate relative Markdown paths and JSON syntax
359: 
360: Both runs:
361: - Markdown files scanned: 137
362: - Relative Markdown/HTML targets: 89
363: - Missing relative targets: 38
364: - External URL inventory: SKIPPED
365: - Validator unit tests: SKIPPED
366: 
367: Exact missing-target attribution:
368: - 9 targets from
369:   docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-11/session-77b59800-e549-4bc9-bd67-2f1313acdd69.md
370: - 29 targets from
371:   docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-11/session-dcfaeca0-9bc0-4259-9fa7-eda94000f716.md
372: 
373: Do not attribute these failures to local root-level
374: untracked session exports.
375: 
376: The CI runner validates the remote commit tree, not
377: untracked files in the local checkout.
378: 
379: Update E.5, G8 and the repository evidence section.
380: 
381: PR #2:
382: - State: OPEN
383: - Base: main
384: - Head branch: assistant/direct-development
385: - Head SHA: 2db4c4e63b58874d1d5dc71fb5a9dddab7e4776d
386: - Main SHA: 2cfe5ce1151132b0f4874fb70b87c3206d8543ca
387: - Not merged.
388: 
389: No PR operation, merge, close, comment or main update
390: is authorized.
391: 
392: G8 remains BLOCKED and separate from M04 implementation.
393: 
394: ============================================================
395: 
396: F-41 — AC/test/evidence traceability
397: STATUS: RESOLVED AT PLAN LEVEL ONLY
398: 
399: Preserve the R9.3 corrections:
400: 
[Output truncated. Continue reading with offset: 401]

---

## Assistant

_Thinking:_

Let me continue reading the R9.4 archive. It's large; need to read the plan output in it, which contains the 27-path matrix, ACs, etc. Let me continue.

**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER\\SESSION_ARCHIVE\\2026-12-15\\session-d5e5d0f6-dfb8-432c-ad18-269264e49edc.md",
  "offset": 401,
  "limit": 500
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-15\session-d5e5d0f6-dfb8-432c-ad18-269264e49edc.md, lines 401-900
401: - AC-017 must map only to tests that explicitly prove
402:   database thread ownership and Worker isolation.
403: - AC-013 must map to actual stale PREPARED/RUNNING
404:   startup recovery tests.
405: - T33d must not be misrepresented as startup recovery.
406: - T32f and T32g remain distinct latch-failure paths.
407: 
408: All test definitions remain PLANNED.
409: No test has been executed.
410: 
411: Do not convert plan-level traceability into execution evidence.
412: 
413: ============================================================
414: 
415: F-42 — Quarantine is not a safe shutdown strategy
416: STATUS: OPEN — BLOCKER
417: 
418: R9.3 §6 accepts that quarantined Worker/QThread pairs may
419: produce a Qt shutdown warning or failure at interpreter exit.
420: 
421: This is NOT an acceptable final design.
422: 
423: Qt documentation warns that destroying a running QThread
424: can crash the program.
425: 
426: A module-global list or strong Python reference does not,
427: by itself, prove safe object retention through Python
428: interpreter finalization.
429: 
430: Do not claim Quarantine is safe unless the plan proves:
431: 
432: - no running QThread object is destroyed;
433: - no suspended thread can resume into a finalized runtime;
434: - no GUI object is destroyed while still referenced by
435:   a running worker;
436: - no unbounded wait occurs during GUI shutdown;
437: - no forced termination is used;
438: - application and interpreter shutdown remain safe.
439: 
440: Do not use os._exit(), process-kill shortcuts, deliberate
441: interpreter corruption or hidden forced cleanup.
442: 
443: If the QThread design cannot satisfy these conditions,
444: say so explicitly and propose a separately governed
445: architecture change.
446: 
447: ============================================================
448: 
449: PRESERVATION AND GOVERNANCE
450: ============================================================
451: 
452: PRESERVE:
453: - All F-01 through F-36 decisions.
454: - All F-37 through F-41 history and traceability.
455: - All 22 canonical AC IDs and exact Mission wording.
456: - The existing proposed 27-path matrix.
457: - The M03 lifecycle contract unless explicitly proposed
458:   for a separately approved amendment.
459: - All schema-v1 decisions and persistence constraints.
460: - All existing M01/M02/M03 behavior.
461: - All trading restrictions and product boundaries.
462: 
463: Current canonical authority:
464: - Mission v0.1.0.
465: - Owner Approval Record v1.2.0.
466: - Execution Addendum v1.0.2.
467: 
468: Mission v0.2.0:
469: PROPOSAL ONLY.
470: 
471: Owner approval for the 27-path scope:
472: NOT GRANTED.
473: 
474: Implementation:
475: NOT STARTED.
476: 
477: Tests:
478: NOT EXECUTED.
479: 
480: qf-implementer:
481: NOT ENABLED.
482: 
483: Technical approval:
484: NOT GRANTED.
485: 
486: If an architectural alternative requires changes outside
487: the existing 27 paths, list them separately as:
488: 
489: SCOPE EXPANSION REQUIRED — NOT APPROVED.
490: 
491: Do not silently expand the matrix.
492: Do not edit Mission, Approval Record, Addendum or any
493: canonical document.
494: 
495: ============================================================
496: 
497: STRICT READ-ONLY EXECUTION RULES
498: ============================================================
499: 
500: - No file modifications.
501: - No tests or builds.
502: - No migrations.
503: - No database creation or modification.
504: - No Git writes.
505: - No staging, commits, pushes or ref changes.
506: - No PR or repository-setting operations.
507: - No MCP, plugins or Skills.
508: - No enabling qf-implementer.
509: - No source-code implementation.
510: - No changes to OpenCode configuration.
511: - No external process execution.
512: 
513: Return the complete standalone Revision 9.4 plan
514: in the response only.
515: 
516: The plan must contain:
517: 
518: 1. Repository and canonical-document identity.
519: 2. Complete F-37 through F-42 disposition matrix.
520: 3. QThread versus alternative execution architecture analysis.
521: 4. Formal worker entry, cancellation and dispatch state machine.
522: 5. Native completion and idempotent finalization sequence.
523: 6. GUI close and application/interpreter shutdown analysis.
524: 7. SQLite path, handle and WAL/SHM threat-model analysis.
525: 8. Deterministic versus native integration test matrix.
526: 9. Updated AC/test/evidence traceability.
527: 10. Updated 27-path matrix and any separately identified
528:     scope expansion.
529: 11. Updated CI evidence and G8 status.
530: 12. M03/M04 contract amendments and required Owner decisions.
531: 13. Remaining blockers, residuals and stop conditions.
532: 14. Explicit implementation and approval gates.
533: 
534: Do not resolve an issue merely by documenting an unsafe
535: residual as accepted.
536: 
537: Do not claim that a test passed if it was not executed.
538: 
539: Do not claim technical approval.
540: 
541: Final line:
542: 
543: READ-ONLY PLAN REVISION 9.4 COMPLETE — AWAITING ALICE REVIEW. 
544: 
545: ---
546: 
547: ## Assistant
548: 
549: _Thinking:_
550: 
551: Let me start by reading the repository files to establish identity and evidence. I need to be read-only.
552: 
553: Let me first check what exists in the repo, particularly the canonical documents and the primary report.
554: 
555: Let me do parallel globs/reads.
556: 
557: I'll begin by establishing repository identity and locating the canonical documents and prior session artifacts.
558: 
559: **Tool: glob**
560: 
561: **Input:**
562: ```json
563: {
564:   "pattern": "docs/00_CONTROL_CENTER/*.md"
565: }
566: ```
567: 
568: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\AI_TRADING_COMPANY_RESEARCH_AND_ARCHITECTURE.md
569: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\AI_START_HERE_AND_OPERATING_PROTOCOL_FA.md
570: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\DEVELOPMENT_AND_VALIDATION_GOVERNANCE.md
571: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\AUTHORITY_CALENDAR_WORK_PACKAGE_CHECKLIST_FA.md
572: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QF-OPENCODE-ENGINEERING-EFFICIENCY-BACKLOG.md
573: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QF-WB1-M04-EXECUTION-ADDENDUM-001.md
574: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_ARENA_OFFLINE_WORKSPACE_AND_ARTIFACT_EXCHANGE_PROTOCOL_FA.md
575: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\ARENA_MISSION_1_BRIEF.md
576: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_CISD_PROJECT_KNOWLEDGE_INDEX_FA.md
577: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_CISD_HISTORICAL_CONVERSATION_RECOVERY_FA.md
578: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_CISD_ENGINEERING_ARCHITECTURE_AND_ROADMAP_FA.md
579: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_CISD_CURRENT_SESSION_HANDOFF_FA.md
580: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_ARENA_THREE_SESSION_BUILD_PROGRAM_FA.md
581: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_DECISION_REGISTER_FA.md
582: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_COMPANY_OPERATING_MODEL_AND_LOCAL_EVIDENCE_PIPELINE_FA.md
583: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_CISD_SESSION_HANDOFF_LOG_FA.md
584: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_LOCAL_AGENT_RUNTIME_AND_ZERO_COST_POLICY_FA.md
585: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_FILE_CATALOG_AND_SYSTEM_MAP_FA.md
586: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_MASTER_EXECUTION_ROADMAP_2026-12-15.md
587: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_SYSTEM_ARCHITECTURE_FA.md
588: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_REPOSITORY_HYGIENE_STANDARD_FA.md
589: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_PRODUCT_MASTER_SPECIFICATION_FA.md
590: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_OPERATOR_EXECUTION_SAFETY_STANDARD_FA.md
591: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_OPENCODE_EXTERNAL_INTEGRATION_CHECKLIST_FA.md
592: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_OPENCODE_ENGINEERING_WORKFLOW_PILOT_FA.md
593: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_NEXT_EXECUTION_ROADMAP_FA.md
594: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_02_FA.md
595: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_01_FA.md
596: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_SIX_STAGE_BUILD_PLAN_FA.md
597: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_PRODUCT_CHARTER_FA.md
598: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md
599: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_03_FA.md
600: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_OWNER_APPROVAL_FA.md
601: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\TECHNICAL_DECISION_AUTHORITY_AND_EVIDENCE_GOVERNANCE.md
602: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SOURCE_RECONCILIATION_REPORT.md
603: 
604: **Tool: glob**
605: 
606: **Input:**
607: ```json
608: {
609:   "pattern": "docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-15/*.md"
610: }
611: ```
612: 
613: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-15\session-69d89056-d6a6-4a46-b72f-d7024be1722c.md
614: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-15\session-1e233303-bf6c-4529-8bf1-bdda2a00e270.md
615: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-15\session-0858d03e-9ce1-4562-b051-d93e0bbe762b.md
616: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-15\Readme.md
617: 
618: ---
619: 
620: ## Assistant
621: 
622: _Thinking:_
623: 
624: Let me read the primary report and previous plan. They may be large. Let me check sizes by reading.
625: 
626: Let me read the primary report first.
627: 
628: Now let me read the primary report and the previous plan.
629: 
630: 
631: 
632: **Tool: read**
633: 
634: **Input:**
635: ```json
636: {
637:   "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER\\SESSION_ARCHIVE\\2026-12-15\\session-69d89056-d6a6-4a46-b72f-d7024be1722c.md"
638: }
639: ```
640: 
641: Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-15\session-69d89056-d6a6-4a46-b72f-d7024be1722c.md, lines 1-858
642: 1: # Revision 9.3 read-only plan
643: 2: 
644: 3: **Session ID:** ses_d8743e800ffeFmFDCmRdawl8q6
645: 4: **Created:** 12/15/2026, 11:35:22 AM
646: 5: **Updated:** 12/15/2026, 11:38:39 AM
647: 6: 
648: 7: ---
649: 8: 
650: 9: ## User
651: 10: 
652: 11: QUANTFORGE — REVISION 9.3
653: 12: MODE: STRICT READ-ONLY
654: 13: AGENT: qf-planner
655: 14: 
656: 15: PRIMARY REPORT:
657: 16: docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-15/session-0858d03e-9ce1-4562-b051-d93e0bbe762b.md
658: 17: 
659: 18: CURRENT DEVELOPMENT HEAD:
660: 19: 750ff693d5731491efe146463a187ca212a81250
661: 20: 
662: 21: CURRENT MAIN:
663: 22: 2cfe5ce1151132b0f4874fb70b87c3206d8543ca
664: 23: 
665: 24: ALICE REVIEW — MANDATORY CORRECTIONS
666: 25: 
667: 26: F-37 — ResumeThread failure:
668: 27: Inspect Qt 6.12 Windows implementation:
669: 28: qthread_win.cpp lines 389–481.
670: 29: 
671: 30: Account for both:
672: 31: - CreateThread failure: state returns to NotStarted.
673: 32: - ResumeThread failure: Warning is emitted but state may remain Running.
674: 33: 
675: 34: A Running state alone does not prove that the native thread
676: 35: has resumed or entered run().
677: 36: 
678: 37: Define an independent worker-entry confirmation mechanism.
679: 38: Define a safe late-start cancellation barrier so that a thread
680: 39: resuming after failure settlement cannot invoke the callable.
681: 40: 
682: 41: Add a deterministic test simulating:
683: 42: isRunning() == True
684: 43: worker entry not observed
685: 44: no started/finished completion
686: 45: and prove that neither execution nor Close Guard can become
687: 46: permanently stranded.
688: 47: 
689: 48: Do not use terminate().
690: 49: Do not infer success from isRunning() alone.
691: 50: 
692: 51: F-38 — QThread completion semantics:
693: 52: Review P3-completed and synchronous C9 invocation.
694: 53: 
695: 54: Distinguish:
696: 55: 1. worker callable returned;
697: 56: 2. QThread entered Finishing;
698: 57: 3. QThread.finished signal emitted;
699: 58: 4. native thread cleanup completed.
700: 59: 
701: 60: Do not claim isFinished() proves all native cleanup completed.
702: 61: Do not release the active-run guard or discard strong references
703: 62: prematurely relative to the accepted M03 lifecycle contract.
704: 63: 
705: 64: Define a safe idempotent finalization sequence.
706: 65: Do not introduce a GUI-blocking unbounded wait.
707: 66: 
708: 67: Add a deterministic test for an isFinished/finished delivery race.
709: 68: 
710: 69: F-39 — Database path TOCTOU:
711: 70: Re-evaluate the statement that passing an already-resolved
712: 71: absolute path guarantees the validated path and opened file
713: 72: are the same object.
714: 73: 
715: 74: A path string does not bind filesystem identity.
716: 75: A directory/reparse-point replacement can occur between
717: 76: validation and sqlite3.connect.
718: 77: 
719: 78: Either:
720: 79: - define a robust path/handle binding mechanism; or
721: 80: - explicitly document the residual threat and its accepted
722: 81:   threat-model boundary.
723: 82: 
724: 83: Remove unsupported "same object by construction" claims.
725: 84: 
726: 85: Add a deterministic path-change test or clearly bounded residual.
727: 86: A skipped real Windows symlink/junction test must never be
728: 87: reported as PASS.
729: 88: 
730: 89: F-40 — Current CI and repository evidence:
731: 90: Update E.5 and G8.
732: 91: 
733: 92: Current Revision 9.2 commit:
734: 93: 750ff693d5731491efe146463a187ca212a81250
735: 94: 
736: 95: Run #235:
737: 96: ID 49490920395
738: 97: Event push
739: 98: FAILURE
740: 99: 38 missing relative targets
741: 100: Validator unit tests SKIPPED
742: 101: 
743: 102: Run #236:
744: 103: ID 49490925207
745: 104: Event pull_request
746: 105: FAILURE
747: 106: 38 missing relative targets
748: 107: Validator unit tests SKIPPED
749: 108: 
750: 109: Record:
751: 110: - PR #2 is OPEN and targets main.
752: 111: - Its current head is 750ff693d5731491efe146463a187ca212a81250.
753: 112: - Main remains 2cfe5ce1151132b0f4874fb70b87c3206d8543ca.
754: 113: - No merge or PR operation is authorized.
755: 114: 
756: 115: Distinguish local untracked root-level session exports from
757: 116: tracked GitHub repository content. Do not attribute CI failures
758: 117: to untracked files absent from the remote tree.
759: 118: 
760: 119: F-41 — AC/test/evidence traceability:
761: 120: Review AC-017 mappings.
762: 121: Only tests that explicitly prove database thread ownership
763: 122: and worker isolation may be mapped as AC-017 evidence.
764: 123: 
765: 124: Review T32f latch-failure coverage.
766: 125: Add a separate P-PRECALL latch-failure case if needed to prove
767: 126: the single-attempt contract on both mutually exclusive paths.
768: 127: 
769: 128: PRESERVE:
770: 129: All F-01 through F-36 decisions.
771: 130: All 22 canonical AC IDs and exact Mission wording.
772: 131: The proposed 27-path matrix.
773: 132: Mission v0.2.0 = PROPOSAL ONLY.
774: 133: Owner approval = NOT GRANTED.
775: 134: Implementation = NOT STARTED.
776: 135: Tests = NOT EXECUTED.
777: 136: qf-implementer = NOT ENABLED.
778: 137: 
779: 138: No file modifications.
780: 139: No tests, builds or migrations.
781: 140: No Git writes, commits, pushes or ref changes.
782: 141: No MCP, plugins or Skills.
783: 142: 
784: 143: Return a complete standalone Revision 9.3 plan
785: 144: in the response only.
786: 145: Keep all statuses evidence-based.
787: 146: Do not claim technical approval.
788: 147: 
789: 148: Final line:
790: 149: READ-ONLY PLAN REVISION 9.3 COMPLETE — AWAITING ALICE REVIEW. 
791: 150: 
792: 151: ---
793: 152: 
794: 153: ## Assistant
795: 154: 
796: 155: _Thinking:_
797: 156: 
798: 157: The user wants me to read the primary report and relevant files, then produce a complete standalone Revision 9.3 plan. Let me start by reading the primary report and the control center docs.
799: 158: 
800: 159: Let me read in parallel.
801: 160: 
802: 161: I'll start by reading the primary report and the control-center anchors.
803: 162: 
804: 163: **Tool: read**
805: 164: 
806: 165: **Input:**
807: 166: ```json
808: 167: {
809: 168:   "path": "docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-15/session-0858d03e-9ce1-4562-b051-d93e0bbe762b.md"
810: 169: }
811: 170: ```
812: 171: 
813: 172: Read file docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-15/session-0858d03e-9ce1-4562-b051-d93e0bbe762b.md, lines 1-831
814: 173: 1: # QuantumForge revision 9.2 plan
815: 174: 2: 
816: 175: 3: **Session ID:** ses_d876037c7ffeEFgPdKJG2T9iJ2
817: 176: 4: **Created:** 12/15/2026, 11:04:27 AM
818: 177: 5: **Updated:** 12/15/2026, 11:08:55 AM
819: 178: 6: 
820: 179: 7: ---
821: 180: 8: 
822: 181: 9: ## User
823: 182: 10: 
824: 183: 11: QUANTFORGE — REVISION 9.2
825: 184: 12: MODE: STRICT READ-ONLY
826: 185: 13: AGENT: qf-planner
827: 186: 14: 
828: 187: 15: PRIMARY REPORT:
829: 188: 16: docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-15/session-1e233303-bf6c-4529-8bf1-bdda2a00e270.md
830: 189: 17: 
831: 190: 18: CURRENT PUBLISHED DEVELOPMENT HEAD:
832: 191: 19: ac8272cd8ca6e8ba5d792a09ecea304c84d429bf
833: 192: 20: 
834: 193: 21: CURRENT MAIN:
835: 194: 22: 2cfe5ce1151132b0f4874fb70b87c3206d8543ca
836: 195: 23: 
837: 196: 24: ALICE REVIEW — MANDATORY CORRECTIONS:
838: 197: 25: 
839: 198: 26: F-31 — QObject.moveToThread():
840: 199: 27: Qt 6.12 QObject::moveToThread() returns bool.
841: 200: 28: A failed move may return False without raising an exception.
842: 201: 29: Define explicit Boolean result handling.
843: 202: 30: A false result must enter deterministic pre-start failure handling.
844: 203: 31: Add a test for False return, not only an injected exception.
845: 204: 32: 
846: 205: 33: F-32 — Silent QThread.start() failure:
847: 206: 34: Qt 6.12 QThread::start() returns void.
848: 207: 35: On Windows, native CreateThread failure can log a warning,
849: 208: 36: set the thread state to NotStarted and return normally.
850: 209: 37: No started or finished signal is guaranteed in this failure path.
851: 210: 38: 
852: 211: 39: Define a postcondition check after normal return from start().
853: 212: 40: Handle the state where:
854: 213: 41: isRunning() == False
855: 214: 42: isFinished() == False
856: 215: 43: 
857: 216: 44: This must not leave the active run or Close Guard locked.
858: 217: 45: Add a deterministic test simulating normal return without
859: 218: 46: a successfully started native thread.
860: 219: 47: Preserve separate handling for actual running and completed threads.
861: 220: 48: 
862: 221: 49: F-33 — SQLite startup order:
863: 222: 50: D11 currently states:
864: 223: 51: resolve path -> open -> pragmas -> enforce L2 -> migrate.
865: 224: 52: 
866: 225: 53: This is inconsistent with D3's prohibition on touching or
867: 226: 54: creating a database before path validation.
868: 227: 55: 
869: 228: 56: Define the exact order:
870: 229: 57: resolve all intended paths;
871: 230: 58: validate L1 and L2;
872: 231: 59: reject forbidden paths;
873: 232: 60: only then create the directory and open SQLite;
874: 233: 61: then apply pragmas and migrations.
875: 234: 62: 
876: 235: 63: No SQLite connection, database creation or WAL/SHM creation
877: 236: 64: may precede successful path validation.
878: 237: 65: 
879: 238: 66: F-34 — File-path and symlink validation:
880: 239: 67: L2 currently checks worktree_root(target_dir) only.
881: 240: 68: Apply the normative check to all resolved paths:
882: 241: 69: target_dir
883: 242: 70: target_file
884: 243: 71: wal_file
885: 244: 72: shm_file
886: 245: 73: 
887: 246: 74: Add negative tests for a database-file or sidecar symlink
888: 247: 75: that resolves into a Git worktree while target_dir itself
889: 248: 76: resolves outside it.
890: 249: 77: Filesystem-resolution errors must fail closed.
891: 250: 78: 
892: 251: 79: F-35 — Entry latch:
893: 252: 80: C3.1 requires exactly one latch set operation.
894: 253: 81: It also lists entry_latch.set() raising as a pre-callable
895: 254: 82: exception, followed by another set attempt on P-PRECALL.
896: 255: 83: 
897: 256: 84: Resolve this contradiction.
898: 257: 85: A failed first set must not silently cause a second set
899: 258: 86: while still claiming an exactly-once contract.
900: 259: 87: Define the resulting latch state and outcome.
[Output truncated. Continue reading with offset: 901]

---

## Assistant

_Thinking:_

The archive contains full conversation history. The key content I need is the actual R9.4 plan (the assistant's output). Let me search within the file for the plan text. The file may be huge. Let me read the tail portion where the plan is. First, find total lines.

Let me read with a large offset to find the assistant's final plan. I'll use glob-like approach — read the file at various offsets. Let me try offset 2500 onwards.

Actually, let me first check the file length by reading near end. I can use read with offset large and see. Let me try offset 2000, limit 2000.

Actually, a smarter approach: use the read tool on the previous plan file (session-69d89056) which is the R9.3 archive; and the current R9.4 archive contains the R9.4 plan. But I mainly need the R9.4 plan's specifics: 27-path matrix, AC list, test IDs, state machine, etc. Let me find it.

Let me read sequentially with larger offsets to locate "## Assistant" final response containing "REVISION 9.4 COMPLETE".

I'll do a couple of reads in parallel: offset 2000 limit 2000, and offset 4000 limit 2000. But order matters; unknown size. Let's try.

**Tool: read**

**Input:**
```json
{
  "limit": 2000,
  "offset": 2000,
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER\\SESSION_ARCHIVE\\2026-12-15\\session-d5e5d0f6-dfb8-432c-ad18-269264e49edc.md"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-15\session-d5e5d0f6-dfb8-432c-ad18-269264e49edc.md, lines 2000-2603
2000: 1327: 1084: 3099: Even more robust and layout-independent: don't compute repo root from `__file__` at all. Two alternatives:
2001: 1328: 1085: 3100: (a) Fail-closed containment check using an explicit, configured allowed root: the DB dir must be under `<LOCALAPPDATA>` and must NOT be relative to any ancestor of the package directory... hmm, ancestors are a superset.
2002: 1329: 1086: 3101: (b) A "worktree containment" check that's robust: for the resolved DB path, walk its parents; if any ancestor contains a `.git` entry (dir or file) AND that ancestor also contains `pyproject.toml`, then the DB is inside a worktree → reject. That doesn't need to know our own root. Actually it does check the DB path's own ancestors, which is exactly what AC-001 needs ("outside the Git worktree"). That's a stronger, layout-independent test. Combine with a package-root check for defence in depth.
2003: 1330: 1087: 3102: 
2004: 1331: 1088: 3103: I think the best contract:
2005: 1332: 1089: 3104: - R1: compute `PACKAGE_ROOT = Path(__file__).resolve().parents[2]`? No — that's the bug. Instead define `SOURCE_ROOT` via `importlib.util.find_spec`? Simplest: `Path(__file__).resolve().parents[2]` is src; package dir itself is `Path(__file__).resolve().parent.parent` = quantforge_workbench. So:
2006: 1333: 1090: 3105:   - PACKAGE_DIR = Path(__file__).resolve().parents[1] → quantforge_workbench
2007: 1334: 1091: 3106:   - SRC_ROOT = PACKAGE_DIR.parent → src
2008: 1335: 1092: 3107:   - REPO_ROOT_candidate = SRC_ROOT.parent → repo root
2009: 1336: 1093: 3108: But that assumes src-layout. A layout-independent approach is the marker-walk.
2010: 1337: 1094: 3109: 
2011: 1338: 1095: 3110: Define contract:
2012: 1339: 1096: 3111: - `worktree_root_for(path)`: ascend from `path.resolve()` (or its parent for files) at most 32 levels; return the first ancestor that contains a `.git` entry (directory or file) — this is the worktree root; if none found, return None.
2013: 1340: 1097: 3112: - `repository_root()`: ascend from `Path(__file__).resolve()` at most 32 levels; return the first ancestor containing BOTH `pyproject.toml` and `.git`; if not found, return None.
2014: 1341: 1098: 3113: - Rejection rule: reject the DB target if resolve(target).is_relative_to(repository_root()) when repository_root() is not None; and reject if the target's own worktree_root_for(target) is not None (covers the case where repo root detection fails or the DB is under a *different* nested worktree, e.g. repo data dir).
2015: 1342: 1099: 3114: - If BOTH methods return None (unexpected), fall back: require that the target is under LOCALAPPDATA and not under any ancestor of the package directory — hmm, that's still a check. Actually if repository root can't be identified, fail closed: StoragePathError("repository root not identifiable"), because we cannot prove exclusion. That's the safest contract: fail closed, no silent pass. But that would break if packaged... For this Mission (dev/editable install), fail-closed is right and consistent with "no fallback".
2016: 1343: 1100: 3115: 
2017: 1344: 1101: 3116: Also the negative test for DB target under repository-root/data outside src/: `Path(repo_root)/"data"/"workbench.sqlite3"` must be rejected. Under the R9 buggy parents[2] (= src), `repo/data/db` would NOT be relative to src → wrongly accepted. That's the bug F-29.
2018: 1345: 1102: 3117: 
2019: 1346: 1103: 3118: Also note: `Path.is_relative_to` is 3.9+, fine.
2020: 1347: 1104: 3119: 
2021: 1348: 1105: 3120: Now F-28: entry_latch.set() placement. Need to define exact relationship: started signal emit, callable entry, GUI state transition to RUNNING, T10 resolution, pre-callable exceptions.
2022: 1349: 1106: 3121: 
2023: 1350: 1107: 3122: Design: 
2024: 1351: 1108: 3123: - `_EntryLatch` (threading.Event) owned by controller, passed to worker, cleared at launch (create fresh per run).
2025: 1352: 1109: 3124: - Worker `run()`: emit `started` first, then `latch.set()` immediately before invoking `definition.callable()`, then call. Hmm — but T10 wants "callable entry" evidence. The precise contract must define what the latch proves.
2026: 1353: 1110: 3125: 
2027: 1354: 1111: 3126: Let's think about what T10 is: "Deterministic gated-worker cleanup test"? No, T10 in R9 = AC-010 test (PREPARED committed before worker start; collector call count zero when insert fails). Wait §E.1 maps AC-010 → T10. And C8 mentions T28 for launch matrix. In R9 §A: F-05 lists T10 as one of the tests for persistence injection. Hmm, T10 is AC-010's test.
2028: 1355: 1112: 3127: 
2029: 1356: 1113: 3128: The user's F-28 says: "Explicitly define entry_latch.set() placement. Define the exact relationship between started signal, callable entry, GUI state transition, T10 and pre-callable exceptions. Add a concurrent GUI/signal test."
2030: 1357: 1114: 3129: 
2031: 1358: 1115: 3130: So the latch is the worker entry gate/latch used to synchronize tests: the worker sets an Event right at the start of `run()` so a test can know callable entry occurred. In R9's C10, T23 uses a `threading.Event` "gate" in the callable itself (test-side), not in the worker. F-28 seems to require an explicit `entry_latch` in the plan, i.e., a named object whose placement in `run()` is specified (before emit? after? before callable?) and its relation to:
2032: 1359: 1116: 3131: - `started` signal → GUI PREPARED→RUNNING transition
2033: 1360: 1117: 3132: - callable entry
2034: 1361: 1118: 3133: - T10 (the "PREPARED committed before worker start" test / or the gated test that blocks at callable entry and then inspects GUI state)
2035: 1362: 1119: 3134: - pre-callable exceptions (e.g., emit raises, or callable lookup raises)
2036: 1363: 1120: 3135: 
2037: 1364: 1121: 3136: I must define precisely. Design decision:
2038: 1365: 1122: 3137: 
2039: 1366: 1123: 3138: Ordering in worker `run()`:
2040: 1367: 1124: 3139: 1. `outcome = None`
2041: 1368: 1125: 3140: 2. try: `self.started.emit(self._run_id)` (queued to GUI)
2042: 1369: 1126: 3141:    except BaseException → outcome = INDETERMINATE(reason="started_signal")
2043: 1370: 1127: 3142: 3. If no outcome yet: `self.entry_latch.set()` immediately BEFORE invoking the callable — semantics: "the worker thread has reached the point where it will enter the callable; no callable code has executed yet".
2044: 1371: 1128: 3143:    Hmm, but if entry_latch.set() is before callable, then a test that waits on entry_latch knows callable is *about to* run, not that it has entered. For a "callable has started executing" guarantee, the latch must be set *by the callable itself* (test-controlled) or at the first line of the callable.
2045: 1372: 1129: 3144:    
2046: 1373: 1130: 3145: Alternative: entry_latch is set by the *test's* callable wrapper (test-side object) — then it proves actual callable entry. The plan should specify both: the product code provides `_EntryLatch` set at one exact place, and the test's callable sets its own gate.
2047: 1374: 1131: 3146: 
2048: 1375: 1132: 3147: The cleanest: define the latch as the *product* object set immediately after `started.emit()` returns and immediately before `callable()` is invoked, with documented semantics "scheduled to enter callable; callable body not yet executed". Then tests that need "callable body entered" use a test-side `threading.Event` set as the first statement of the test callable (T23/T24b). Distinguish the two latches explicitly:
2049: 1376: 1133: 3148: - `entry_latch` (product): "worker reached the dispatch point" — used for deterministic sequencing, must never be used to infer GUI state.
2050: 1377: 1134: 3149: - `callable_gate` (test): set as first statement inside the test callable → proves real entry.
2051: 1378: 1135: 3150: 
2052: 1379: 1136: 3151: Relationship to GUI state transition: `started` emits → queued to GUI → GUI handles `_on_worker_started` → PREPARED→RUNNING. This is asynchronous: the GUI transition may happen before, during, or after the callable executes. Therefore:
2053: 1380: 1137: 3152: - The GUI transition must NOT be a precondition for the callable to run (worker never waits for GUI).
2054: 1381: 1138: 3153: - The outcome application must not depend on RUNNING having been observed; if the completion arrives while run is still PREPARED, map per C6 (SUCCEEDED+PREPARED → INDETERMINATE). Wait — that's harsh but M03-preserving. However with FIFO queued ordering from same sender to same receiver, `started` is always delivered before `succeeded`/`failed`, unless the GUI hadn't connected or the run id is unknown. Qt documents queued signal ordering per sender-receiver pair — but `started` goes to `_on_worker_started` and `succeeded` to `_on_worker_succeeded`: different receiver *slots* but same receiver object (controller) — ordering still FIFO per sender→receiver. Since both are queued events posted to the controller's thread, posted in order, processed in order. That's a reasonable ASSUMPTION (documented Qt behavior) but must be marked ASSUMPTION and additionally protected: the controller must not require it because the mailbox holds the authoritative outcome; and because completion applies an outcome based on run state at apply time, a lost `started` yields INDETERMINATE (safe, not fabricated).
2055: 1382: 1139: 3154: 
2056: 1383: 1140: 3155: Hmm — but is that acceptable? A legitimate fast run could be recorded INDETERMINATE if `started` were lost. Fail-closed is acceptable and consistent with M03.
2057: 1384: 1141: 3156: 
2058: 1385: 1142: 3157: Better: make the state transition deterministic regardless of GUI scheduling by having the *worker* record a monotonic start timestamp? No — GUI-thread-only state, and the Mission says controller consumes signals on GUI thread. Keep the INDETERMINATE fallback, and record reason code.
2059: 1386: 1143: 3158: 
2060: 1387: 1144: 3159: T10 relationship: T10 = AC-010 fault injection: "collector call count remains zero when the insert fails". The entry_latch must NOT be set in that path because the worker never starts. So the test asserts: after `start_run()` with failing persistence, `entry_latch.is_set() is False` and callable call count == 0, and the in-memory record is INDETERMINATE (per D9) with NOT SAVED, storage DEGRADED.
2061: 1388: 1145: 3160: 
2062: 1389: 1146: 3161: Wait — D9 says on PREPARED insert failure, in-memory record goes PREPARED→INDETERMINATE with summary "Start aborted...". And no thread created. Good.
2063: 1390: 1147: 3162: 
2064: 1391: 1148: 3163: Pre-callable exceptions: 
2065: 1392: 1149: 3164: - exception in `self.started.emit(...)` itself (rare; e.g., destroyed object) → outcome INDETERMINATE(reason="started_signal"), entry_latch set (so tests waiting don't hang) — hmm should latch be set? Contract must guarantee no test hangs: always set the latch in a `finally`? No — "no return in finally" but setting an Event in finally is allowed (no return/raise). Careful: C1 says finally may publish and nothing else. Setting the latch in finally is a mutation but not a return; but simpler: guarantee latch set on every path by setting it in `finally` clause restricted to `latch.set()` + publish + emit. Hmm, but then the latch no longer means "about to enter callable" for the failure path.
2066: 1393: 1150: 3165: 
2067: 1394: 1151: 3166: Better: two-phase latch with explicit semantics:
2068: 1395: 1152: 3167: - `entry_latch` is set exactly once, on the first of: (a) immediately before `callable()` invocation; (b) immediately before publishing any non-SUCCEEDED/FAILED outcome that occurred *before* the callable was invoked (i.e., pre-callable failure). So: entry_latch=set means "the worker has resolved whether the callable will be entered". Hmm, that's muddled.
2069: 1396: 1153: 3168: 
2070: 1397: 1154: 3169: Cleanest and testable: define latch semantics as "callable dispatch decided":
2071: 1398: 1155: 3170: - `entry_latch.set()` is executed exactly once per run, in the worker thread, and exactly one of two places:
2072: 1399: 1156: 3171:   - P1: immediately after `started.emit` returns normally and immediately before `self._definition.callable()` is invoked → proves dispatch.
2073: 1400: 1157: 3172:   - P2: in the pre-callable failure path, immediately before publishing the INDETERMINATE outcome (with reason code) → guarantees the latch always signals "dispatch resolved".
2074: 1401: 1158: 3173: - Never set in `__init__`, never on the GUI thread, never after the callable returns.
2075: 1402: 1159: 3174: - Latch is per-run, created (unset) by the controller in `_launch_worker`, stored as `_entry_latch`, and cleared to None only in step 5 of C9.
2076: 1403: 1160: 3175: 
2077: 1404: 1161: 3176: Hmm, but "P2" makes latch semantics "dispatch resolved" which is fine if documented: `entry_latch.is_set()` ⇒ the worker either entered the callable or definitively failed before entry; it says nothing about completion.
2078: 1405: 1162: 3177: 
2079: 1406: 1163: 3178: Then T10 (AC-010) uses it as: after a failed PREPARED persist, no worker was created → latch never set (is_set False) and call count 0.
2080: 1407: 1164: 3179: 
2081: 1408: 1165: 3180: And new test T32 (concurrent GUI/signal): 
2082: 1409: 1166: 3181: - gated callable: first statement sets `callable_gate` then blocks on `release_gate`.
2083: 1410: 1167: 3182: - test: start run; pump GUI until RUNNING observed (bounded); assert `entry_latch.is_set()`, `callable_gate.is_set()`, run state RUNNING, storage row state RUNNING persisted (if persistence injected), exactly one active run; then a second `start_run()` returns BLOCKED(active); then release gate; wait finished; assert exactly one PASSED outcome, one persisted terminal row, mailbox cleared, refs None.
2084: 1411: 1168: 3183: - Variant T32b: race the GUI — do NOT pump before releasing the gate: release immediately after `callable_gate` is set, and only then pump. Assert the final state is PASSED (not INDETERMINATE) — this asserts FIFO queued ordering OR mailbox authority... Hmm, if `started` is queued and `succeeded` queued after, then when GUI finally pumps, `started` is processed first → RUNNING → then succeeded → PASSED. Deterministic. Good. This test proves ordered delivery. But careful: worker's `succeeded` emit happens after mailbox publish; both queued. So T32b proves: no lost outcome when GUI is starved, and completion ordering preserved.
2085: 1412: 1169: 3184: - Variant T32c (crossed signal): mailbox holds FAILED but a stray `succeeded` signal arrives → applied FAILED (C5).
2086: [Output truncated. Continue reading with offset: 1413]
2087: 
2088: ---
2089: 
2090: ## Assistant
2091: 
2092: _Thinking:_
2093: 
2094: This is a very deep nested log. I have the 27-path matrix and AC mappings (E.1, E.2) which is crucial. I need F-01 through F-36 dispositions, D-numbers, T-tests, C-numbers. Rather than reading all nested logs, let me find the actual Revision 9.3 plan output (the final assistant message) in the primary report file. The primary report session-69d89056 is the R9.3 session. Its assistant output near the end should contain the full R9.3 plan. But the file I'm reading IS that session (the log includes the R9.3 plan text at the end presumably). The file is at least 1412 lines and growing. Let me continue reading to reach the end where the actual R9.3 plan is.
2095: 
2096: Actually, the structure: the primary report file = session-69d89056 = the R9.3 session log. It contains nested reads of earlier session files. The final assistant message in that file will be the R9.3 plan. Let me jump to the end. Let me find total length. Read with a large offset.
2097: 
2098: Let me read offset 2000.
2099: 
2100: Actually, a smarter approach: the R9.3 plan is what I need to supersede. But I already have the essential canonical content from the nested R9 plan (E.1 AC table, E.2 27-path matrix, E.5, E.6, F disposition). I need the R9.3 additions (F-37, F-38, F-39, F-40, F-41, F-42 corrections and the C9/C10 state machine details). Let me continue reading the primary report to find the R9.3 plan content.
2101: 
2102: Let me read further in chunks. The file appears to be a log where nested content is indented with line prefixes. Let me jump ahead.
2103: 
2104: **Tool: read**
2105: 
2106: **Input:**
2107: ```json
2108: {
2109:   "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER\\SESSION_ARCHIVE\\2026-12-15\\session-69d89056-d6a6-4a46-b72f-d7024be1722c.md",
2110:   "offset": 1413,
2111:   "limit": 2000
2112: }
2113: ```
2114: 
2115: Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-15\session-69d89056-d6a6-4a46-b72f-d7024be1722c.md, lines 1413-2237
2116: 1413: 1170: 3185: - Variant T32d (pre-callable exception): inject a definition whose `started.emit`... can't easily inject. Instead inject a definition object whose `callable` attribute raises on access? Hmm — pre-callable exception means exceptions raised in worker code before invoking the callable: `started.emit` raising. Test by patching `worker.started.emit`? Could use a subclass/monkeypatch: `worker.started = ...`? Signals are read-only attributes. Alternative: patch `_DiagnosticsWorker._pre_callable_hook`? Introduce a documented test seam? That's scope creep. Simpler: T32d uses `unittest.mock.patch.object(_DiagnosticsWorker, "started", ...)` — patching a Signal descriptor is not supported. 
2117: 1414: 1171: 3186: 
2118: 1415: 1172: 3187: Alternative approach: define a tiny injectable hook in the worker: `_emit_started()` method called by `run()` — then tests can subclass/patch that method to raise. That's a small, legitimate test seam within `job_controller.py` (allowed MODIFY). But adding seams must be declared. I'll declare `_emit_started()` as an explicit, documented seam (protected method) used only to make the pre-callable failure path testable. Reasonable and bounded.
2119: 1416: 1173: 3188: 
2120: 1417: 1174: 3189: Hmm, careful about over-specifying. I'll declare it as: `_DiagnosticsWorker._emit_started() -> None` — single point that emits `started`; `run()` wraps it in the outer try. Test patches it via subclass override to raise `RuntimeError`. That's clean, deterministic, no signal monkeypatching.
2121: 1418: 1175: 3190: 
2122: 1419: 1176: 3191: Now F-30: split deterministic pre-start failures from ambiguous start() failure.
2123: 1420: 1177: 3192: 
2124: 1421: 1178: 3193: Failure stages in `_launch_worker`:
2125: 1422: 1179: 3194: - S1 worker construction — before thread creation. Deterministic failure → LAUNCH_FAILED. No thread exists → nothing to await. Settlement: PREPARED → INDETERMINATE (legal), persist if possible (audit `job.finished` INDETERMINATE), clear refs, set `_active_run_id=None`, storage health unchanged (unless persist fails).
2126: 1423: 1180: 3195: - S2 thread construction — same as S1.
2127: 1424: 1181: 3196: - S3 `worker.moveToThread(thread)` — before `start()`; thread never started. Deterministic → LAUNCH_FAILED. Safe cleanup: delete worker via `worker.deleteLater()`? Careful: worker affinity now = thread (which never runs an event loop) → deferred delete would never be processed in that thread. Qt would process it... if the thread never runs, no event loop, so `deleteLater` on an object with affinity to a never-run thread = leak until thread object destroyed. Since the QThread object is a Python-owned object that will be garbage-collected on the GUI thread, when QThread is destroyed without running, Qt handles children? Worker has no parent. Safer: do NOT moveToThread before all fallible pre-start steps? But moveToThread is itself the step. Safe cleanup contract: if moveToThread succeeded but start() was never called, call `worker.moveToThread(QThread.currentThread())` (GUI thread) to restore affinity, then `worker.deleteLater()` (processed by GUI event loop), then `thread.deleteLater()`. Do NOT connect `thread.finished` (will never fire) and do NOT call `wait()`/`isFinished()` as a completion gate. Document that no `finished` signal will ever be emitted for a never-started QThread (Qt: finished is emitted only when run() returns / thread finishes) — that's the F-30 core.
2128: 1425: 1182: 3197:   Note: `moveToThread` requires being called from the object's current thread (GUI thread) — yes we are on GUI thread, and the object's affinity is thread object whose thread is not running; Qt requires the *current* thread to be the object's thread; the object's thread is the QThread object (affinity pointer), and `moveToThread` checks `thread() == QThread::currentThread()`? Actually Qt asserts: "Current thread is not the object's thread" — QObject::moveToThread requires the object's current thread equals the calling thread. After moveToThread(thread) with a non-running thread, `worker.thread()` returns... `QObject::thread()` returns the thread affinity pointer — if it's a QThread that hasn't started, `thread()` returns that QThread pointer, but `QThread::currentThread()` in GUI is the main QThread — they differ → moveToThread would fail/assert. Hmm. Qt docs: "Warning: This function is not thread-safe; the current thread must be the same as the current thread affinity of the object. In other words, this function can only 'push' an object from the current thread to another thread, it cannot 'pull' it from another thread." Since the worker's affinity is now `thread`, and if `thread` never ran, `worker.thread()` returns `thread` (non-null), and calling moveToThread from GUI would be a "pull" → not allowed. 
2129: 1426: 1183: 3198:   Actually Qt has a special case: if the object's thread has finished, moveToThread from... no, still not allowed.
2130: 1427: 1184: 3199:   So safest: NEVER call moveToThread until we are committed to start(), OR: after a failed start, do not attempt to move back; instead, intentionally leave worker's affinity to the never-run thread, and ensure both objects are destroyed together safely: call `thread.deleteLater()` and let the worker be deleted by... it won't be. Leak risk. Alternative: don't create the worker with affinity to the thread until start is certain? But start() is the ambiguous step.
2131: 1428: 1185: [Output truncated. Continue reading with offset: 3200]
2132: 1429: 1186: 
2133: 1430: 1187: ---
2134: 1431: 1188: 
2135: 1432: 1189: ## Assistant
2136: 1433: 1190: 
2137: 1434: 1191: _Thinking:_
2138: 1435: 1192: 
2139: 1436: 1193: Good. Now I'm getting into the R9.1 revision content. I need to continue reading to see the final R9.1 report and specifically the details relevant to F-31..F-36: D3, D11, C3.1, T33d, AC-013 mapping, E.5, G8.
2140: 1437: 1194: 
2141: 1438: 1195: Let me continue reading from 3200.
2142: 1439: 1196: 
2143: 1440: 1197: **Tool: read**
2144: 1441: 1198: 
2145: 1442: 1199: **Input:**
2146: 1443: 1200: ```json
2147: 1444: 1201: {
2148: 1445: 1202:   "limit": 400,
2149: 1446: 1203:   "offset": 3200,
2150: 1447: 1204:   "path": "docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-15/session-1e233303-bf6c-4529-8bf1-bdda2a00e270.md"
2151: 1448: 1205: }
2152: 1449: 1206: ```
2153: 1450: 1207: 
2154: 1451: 1208: Read file docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-15/session-1e233303-bf6c-4529-8bf1-bdda2a00e270.md, lines 3200-3599
2155: 1452: 1209: 3200:   
2156: 1453: 1210: 3201:   Cleaner design that removes the ambiguity: create worker with NO parent, affinity GUI. Do `moveToThread(thread)` as the LAST step before `thread.start()`; if moveToThread raises, we know affinity wasn't changed? Actually moveToThread could partially succeed then raise? Practically it either asserts or returns. If it raises, we can't be sure. Ugh.
2157: 1454: 1211: 3202:   
2158: 1455: 1212: 3203:   Pragmatic, defensible contract:
2159: 1456: 1213: 3204:   - P0: Construct worker (affinity GUI), connect signals — all deterministic, all failures → LAUNCH_FAILED with NO thread.start(), safe cleanup: `worker.deleteLater()` on GUI thread (valid affinity), `thread.deleteLater()` (never started; no finished), refs cleared, active cleared, run settled INDETERMINATE.
2160: 1457: 1214: 3205:   - P1: `moveToThread(thread)` — treat as deterministic-failure-capable but with a defined recovery: if it raises, we do NOT attempt to move back (Qt prohibits pull); instead we mark the worker `_abandoned`, keep a strong ref in a module-level list? No — that leaks by design.
2161: 1458: 1215: 3206:     Simpler: treat `moveToThread` failure as LAUNCH_UNCERTAIN? Hmm, but the user explicitly says: "moveToThread/connect failure before start() must not await a QThread.finished signal that cannot occur."
2162: 1459: 1216: 3207:     
2163: 1460: 1217: 3208:     So the requirement is specifically about not awaiting finished. It doesn't demand we move affinity back. So: on pre-start failure, do not await `finished`; clean up as follows: 
2164: 1461: 1218: 3209:       - If `worker.thread()` is the GUI thread (moveToThread not yet called or failed atomically): `worker.deleteLater()` (GUI-processed) + `thread.deleteLater()`.
2165: 1462: 1219: 3210:       - If `worker.thread() is thread` and the thread was never started: do NOT call deleteLater on the worker from the GUI thread (cross-thread deferred delete would be posted to a thread with no event loop and never processed → leak, and unsafe). Instead: connect nothing, keep `_worker`/`_thread` references in a `_pending_abandoned` list cleared only at controller destruction, and document this as a bounded, one-off leak on an unreachable failure path; OR call `thread.start()` just to let it finish and process the deferred delete? That contradicts "never await finished" but starting is allowed... no, starting would run the worker!
2166: 1463: 1220: 3211:       Hmm. Actually we can avoid the whole problem: moveToThread BEFORE connecting signals and make it non-fallible-in-practice by contract? No.
2167: 1464: 1221: 3212: 
2168: 1465: 1222: 3213:   Better structural fix: perform `moveToThread` inside `_DiagnosticsThread.__init__`? Same issue.
2169: 1466: 1223: 3214: 
2170: 1467: 1224: 3215:   Cleanest: eliminate the pre-start window by construction:
2171: 1468: 1225: 3216:    - Do ALL fallible, affinity-neutral work first (construct worker, construct thread, connect all signals).
2172: 1469: 1226: 3217:    - Then `worker.moveToThread(thread)`.
2173: 1470: 1227: 3218:    - Then `thread.start()`.
2174: 1471: 1228: 3219:    - Contract: `moveToThread` is treated as NON-FAILING by contract for the pre-start window; if it nevertheless raises, classify as LAUNCH_ABANDONED: no finished-wait; the worker is left with affinity to a never-started thread; the QThread object is stored in `self._abandoned_threads` (bounded list, max 1 per controller since one active run) purely to keep the C++ objects alive until the controller is destroyed, at which point Qt destroys the QThread and the still-alive worker... but worker isn't a child of thread, so it leaks in C++ terms. Set the worker's parent to the thread? QObject parent must be in same thread affinity — allowed if same thread. But then thread destructor deletes worker? QThread destructor deletes children → yes if worker's parent is thread and they're in the same thread affinity, the worker is destroyed when thread is destroyed. But Qt warns when deleting a QThread while running; not running, fine. Hmm, but parenting a QObject to a QThread created in GUI thread then moving to itself... messy.
2175: 1472: 1229: 3220: 
2176: 1473: 1230: 3221:   Let me step back. The plan doesn't need to solve this at C++-leak precision; it needs a defensible, explicit, fail-closed contract. I'll specify:
2177: 1474: 1231: 3222:    - Deterministic pre-start failures (P0: worker construction; P1: signal connection; P2: `moveToThread` rejection detected synchronously).
2178: 1475: 1232: 3223:    - For P0/P1 (no affinity change yet): full cleanup in GUI thread: `worker.deleteLater()`, `thread.deleteLater()`, refs cleared, no `finished` dependency, entry_latch never set, no mailbox outcome, settlement PREPARED→INDETERMINATE persisted with `job.finished`, `_active_run_id=None`, `last_start_outcome() == LAUNCH_FAILED`.
2179: 1476: 1233: 3224:    - For P2 (affinity already changed, thread never started): settlement identical, but cleanup is: DO NOT `wait()`, DO NOT `isFinished()`-gate, DO NOT connect `finished` (it will never be emitted); restore affinity is prohibited by Qt (pull), so the pair is quarantined: `self._quarantine = (worker, thread)` keeps the objects alive, no deletion attempt is made from the GUI thread, and the controller records a single diagnostic counter `launch_uncertain_quarantine=1`. Document explicitly: "a never-started QThread emits no `finished`; therefore no cleanup may be scheduled from it." Since one controller has at most one active run, at most one quarantined pair can exist per process lifetime — bounded.
2180: 1477: 1234: 3225:    - For P3 (`thread.start()` raises): AMBIGUOUS (LAUNCH_UNCERTAIN). We cannot know whether the thread actually began. Fail closed: keep run PREPARED and ACTIVE (close guard stays engaged), do not fabricate outcome; do not await `finished` if `isFinished()` is False and the thread cannot have started... Here, the user says "Preserve fail-closed handling for an actual ambiguous start() call." So: keep active; resolution is bounded:
2181: 1478: 1235: 3226:        (a) if `thread.isFinished()` → treat as finished and run normal C9 cleanup; 
2182: 1479: 1236: 3227:        (b) else if `thread.isRunning()` → connect/await `finished` normally (it will fire) with the standard bounded GUI-side resolution; 
2183: 1480: 1237: 3228:        (c) else (never running, not finished) → the thread will never emit `finished`: settle PREPARED→INDETERMINATE with reason `launch_uncertain_no_thread`, quarantine worker+thread per P2, clear active.
2184: 1481: 1238: 3229:      No timeouts, no terminate, no fabricated success.
2185: 1482: 1239: 3230:    
2186: 1483: 1240: 3231:    And crucially: `wait()`/`isFinished()` never used as a *completion* proof (F-20/C11 preserved): they only select which cleanup branch applies, and INDETERMINATE is the only settlement allowed in that branch.
2187: 1484: 1241: 3232: 
2188: 1485: 1242: 3233: That's a coherent F-30 resolution. Good.
2189: 1486: 1243: 3234: 
2190: 1487: 1244: 3235: Now F-29 detail. Also need `repository-root/data` negative test: path `Path(repo_root)/"data"/"workbench.sqlite3"`; under buggy parents[2]=src it's not relative → accepted → BUG. With the marker-walk contract (repo root = ancestor containing pyproject.toml + .git) it's rejected. Test T01b asserts `StoragePathError` raised (or `DatabasePathRejected`).
2191: 1488: 1245: 3236: 
2192: 1489: 1246: 3237: Also: repo root has files `session-*.md` at root — the 38 broken links likely come from the archives at repo root. Let me verify the validator quickly to cite exact behavior and the workflow file. That strengthens the CI section (user says "38 missing relative targets; 9 older occurrences and 29 newly introduced by the Revision 9 archive").
2193: 1490: 1247: 3238: 
2194: 1491: 1248: 3239: Let me read tools/repository-quality/validate_repository.py and .github/workflows/repository-quality.yml.
2195: 1492: 1249: 3240: 
2196: 1493: 1250: 3241: Also I should double check whether the R9 archive is at repo root AND in SESSION_ARCHIVE (the glob earlier showed session-dcfaeca0 under SESSION_ARCHIVE/2026-12-11/ too — wait, yes! Both. The glob at the start listed session-dcfaeca0... in SESSION_ARCHIVE/2026-12-11/. And root listing shows session-dcfaeca0... too. So duplicated). Hmm, interesting: the same session file exists in both places → duplicated content → more broken links.
2197: 1494: 1251: 3242: 
2198: 1495: 1252: 3243: Let me check the validator and workflow.
2199: 1496: 1253: 3244: 
2200: 1497: 1254: 3245: **Tool: read**
2201: 1498: 1255: 3246: 
2202: 1499: 1256: 3247: **Input:**
2203: 1500: 1257: 3248: ```json
2204: 1501: 1258: 3249: {
2205: 1502: 1259: 3250:   "path": "tools/repository-quality"
2206: 1503: 1260: 3251: }
2207: 1504: 1261: 3252: ```
2208: 1505: 1262: 3253: 
2209: 1506: 1263: 3254: Read directory tools/repository-quality, entries 1-4
2210: 1507: 1264: 3255: tests\
2211: 1508: 1265: 3256: inventory_external_urls.py
2212: 1509: 1266: 3257: README.md
2213: 1510: 1267: 3258: validate_repository.py
2214: 1511: 1268: 3259: 
2215: 1512: 1269: 3260: **Tool: read**
2216: 1513: 1270: 3261: 
2217: 1514: 1271: 3262: **Input:**
2218: 1515: 1272: 3263: ```json
2219: 1516: 1273: 3264: {
2220: 1517: 1274: 3265:   "path": ".github/workflows/repository-quality.yml"
2221: 1518: 1275: 3266: }
2222: 1519: 1276: 3267: ```
2223: 1520: 1277: 3268: 
2224: 1521: 1278: 3269: Read file .github/workflows/repository-quality.yml, lines 1-43
2225: 1522: 1279: 3270: 1: name: QUANTFORGE Repository Quality
2226: 1523: 1280: 3271: 2: 
2227: 1524: 1281: 3272: 3: on:
2228: 1525: 1282: 3273: 4:   pull_request:
2229: 1526: 1283: 3274: 5:     branches:
2230: 1527: 1284: 3275: 6:       - main
2231: 1528: 1285: 3276: 7:     types:
2232: 1529: 1286: 3277: 8:       - opened
2233: 1530: 1287: 3278: 9:       - synchronize
2234: 1531: 1288: 3279: 10:       - reopened
2235: 1532: 1289: 3280: 11:       - ready_for_review
2236: 1533: 1290: 3281: 12:   push:
2237: 1534: 1291: 3282: 13:     branches:
2238: 1535: 1292: 3283: 14:       - assistant/direct-development
2239: 1536: 1293: 3284: 15: 
2240: 1537: 1294: 3285: 16: permissions:
2241: 1538: 1295: 3286: 17:   contents: read
2242: 1539: 1296: 3287: 18: 
2243: 1540: 1297: 3288: 19: concurrency:
2244: 1541: 1298: 3289: 20:   group: repository-quality-${{ github.ref }}
2245: 1542: 1299: 3290: 21:   cancel-in-progress: true
2246: 1543: 1300: 3291: 22: 
2247: 1544: 1301: 3292: 23: jobs:
2248: 1545: 1302: 3293: 24:   repository-quality:
2249: 1546: 1303: 3294: 25:     name: repository-quality
2250: 1547: 1304: 3295: 26:     runs-on: ubuntu-latest
2251: 1548: 1305: 3296: 27:     timeout-minutes: 5
2252: 1549: 1306: 3297: 28:     steps:
2253: 1550: 1307: 3298: 29:       - name: Check out source
2254: 1551: 1308: 3299: 30:         uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1, immutable commit SHA
2255: 1552: 1309: 3300: 31:         with:
2256: 1553: 1310: 3301: 32:           persist-credentials: false
2257: 1554: 1311: 3302: 33: 
2258: 1555: 1312: 3303: 34:       - name: Validate relative Markdown paths and JSON syntax
2259: 1556: 1313: 3304: 35:         run: python3 tools/repository-quality/validate_repository.py --root .
2260: 1557: 1314: 3305: 36: 
2261: 1558: 1315: 3306: 37:       - name: Inventory unique external HTTP(S) resources (offline)
2262: 1559: 1316: 3307: 38:         run: python3 tools/repository-quality/inventory_external_urls.py --root .
2263: 1560: 1317: 3308: 39: 
2264: 1561: 1318: 3309: 40:       - name: Run validator unit tests
2265: 1562: 1319: 3310: 41:         env:
2266: 1563: 1320: 3311: 42:           PYTHONPATH: tools/repository-quality
2267: 1564: 1321: 3312: 43:         run: python3 -m unittest discover -s tools/repository-quality/tests -v
2268: 1565: 1322: 3313: 
2269: 1566: 1323: 3314: ---
2270: 1567: 1324: 3315: 
2271: 1568: 1325: 3316: ## Assistant
2272: 1569: 1326: 3317: 
2273: 1570: 1327: 3318: _Thinking:_
2274: 1571: 1328: 3319: 
2275: 1572: 1329: 3320: Good. Workflow confirms validator + unit tests steps; user says validator unit tests were skipped (because the validate step failed first, subsequent steps skipped).
2276: 1573: 1330: 3321: 
2277: 1574: 1331: 3322: Let me read the validator to know how relative targets are resolved (to explain the archive-induced breakage precisely).
2278: 1575: 1332: 3323: 
2279: 1576: 1333: 3324: **Tool: read**
2280: 1577: 1334: 3325: 
2281: 1578: 1335: 3326: **Input:**
2282: 1579: 1336: 3327: ```json
2283: 1580: 1337: 3328: {
2284: 1581: 1338: 3329:   "path": "tools/repository-quality/validate_repository.py",
2285: 1582: 1339: 3330:   "limit": 120
2286: 1583: 1340: 3331: }
2287: 1584: 1341: 3332: ```
2288: 1585: 1342: 3333: 
2289: 1586: 1343: 3334: Read file tools/repository-quality/validate_repository.py, lines 1-120
2290: 1587: 1344: 3335: 1: #!/usr/bin/env python3
2291: 1588: 1345: 3336: 2: """Validate local Markdown/HTML references, local anchors and JSON syntax.
2292: 1589: 1346: 3337: 3: 
2293: 1590: 1347: 3338: 4: This standard-library validator does not fetch external URLs or validate JSON
2294: 1591: 1348: 3339: 5: Schema semantics, application behavior, or trading strategy behavior.
2295: 1592: 1349: 3340: 6: """
2296: 1593: 1350: 3341: 7: 
2297: 1594: 1351: 3342: 8: from __future__ import annotations
2298: 1595: 1352: 3343: 9: 
2299: 1596: 1353: 3344: 10: import argparse
2300: 1597: 1354: 3345: 11: import html
2301: 1598: 1355: 3346: 12: import json
2302: 1599: 1356: 3347: 13: import re
2303: 1600: 1357: 3348: 14: import sys
2304: 1601: 1358: 3349: 15: from dataclasses import dataclass, field
2305: 1602: 1359: 3350: 16: from html.parser import HTMLParser
2306: 1603: 1360: 3351: 17: from pathlib import Path
2307: 1604: 1361: 3352: 18: from urllib.parse import unquote, urlsplit
2308: 1605: 1362: 3353: 19: 
2309: 1606: 1363: 3354: 20: FENCE_START = re.compile(r"^\s{0,3}(\x60{3,}|~{3,})(.*)$")
2310: 1607: 1364: 3355: 21: INLINE_CODE = re.compile(r"(?<!\x60)\x60+[^\x60\n]*?\x60+(?!\x60)")
2311: 1608: 1365: 3356: 22: INLINE_LINK = re.compile(
2312: 1609: 1366: 3357: 23:     r"!?\[[^\]]*\]\(\s*(?:<([^>\n]+)>|((?:\\.|[^\s)])+))"
2313: 1610: 1367: 3358: 24: )
2314: 1611: 1368: 3359: 25: REFERENCE_LINK = re.compile(
2315: 1612: 1369: 3360: 26:     r"^[ \t]{0,3}\[[^\]]+\]:[ \t]*(?:<([^>\n]+)>|([^\s]+))",
2316: 1613: 1370: 3361: 27:     re.MULTILINE,
2317: 1614: 1371: 3362: 28: )
2318: 1615: 1372: 3363: 29: BARE_HTTP_URL = re.compile(r"(?<![A-Za-z0-9_])https?://[^\s<>]+", re.IGNORECASE)
2319: 1616: 1373: 3364: 30: HTML_ATTRIBUTE = re.compile(
2320: 1617: 1374: 3365: 31:     r"""\b(?:href|src)\s*=\s*(?:"[^"]*"|'[^']*'|[^\s>]+)""",
2321: 1618: 1375: 3366: 32:     re.IGNORECASE,
2322: 1619: 1376: 3367: 33: )
2323: 1620: 1377: 3368: 34: 
2324: 1621: 1378: 3369: 35: 
2325: 1622: 1379: 3370: 36: @dataclass(frozen=True)
2326: 1623: 1380: 3371: 37: class LinkIssue:
2327: 1624: 1381: 3372: 38:     source: str
2328: 1625: 1382: 3373: 39:     destination: str
2329: 1626: 1383: 3374: 40:     resolved: str
2330: 1627: 1384: 3375: 41:     reason: str = "missing target"
2331: 1628: 1385: 3376: 42: 
2332: 1629: 1386: 3377: 43: 
2333: 1630: 1387: 3378: 44: @dataclass
2334: 1631: 1388: 3379: 45: class ValidationResult:
2335: 1632: 1389: 3380: 46:     markdown_files: int = 0
2336: 1633: 1390: 3381: 47:     relative_targets: int = 0
2337: 1634: [Output truncated. Continue reading with offset: 1391]
2338: 1635: 
2339: 1636: ---
2340: 1637: 
2341: 1638: ## Assistant
2342: 1639: 
2343: 1640: _Thinking:_
2344: 1641: 
2345: 1642: The session file is a huge session log. I need the actual final Revision 9.2 plan content (the assistant's output at the end of session-0858d03e...). Let me read the tail of the file. First determine the file length. The log embeds previous archives with nested line prefixes, so it's big. Let me jump far.
2346: 1643: 
2347: 1644: Let me check the file's total lines by reading with a large offset.
2348: 1645: 
2349: 1646: **Tool: read**
2350: 1647: 
2351: 1648: **Input:**
2352: 1649: ```json
2353: 1650: {
2354: 1651:   "limit": 400,
2355: 1652:   "offset": 1391,
2356: 1653:   "path": "docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-15/session-0858d03e-9ce1-4562-b051-d93e0bbe762b.md"
2357: 1654: }
2358: 1655: ```
2359: 1656: 
2360: 1657: Read file docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-15/session-0858d03e-9ce1-4562-b051-d93e0bbe762b.md, lines 1391-1790
2361: 1658: 1391: 3382: 48:     external_targets: int = 0
2362: 1659: 1392: 3383: 49:     html_targets: int = 0
2363: 1660: 1393: 3384: 50:     missing_targets: list[LinkIssue] = field(default_factory=list)
2364: 1661: 1394: 3385: 51:     invalid_anchors: list[LinkIssue] = field(default_factory=list)
2365: 1662: 1395: 3386: 52:     json_files: int = 0
2366: 1663: 1396: 3387: 53:     invalid_json: list[tuple[str, str]] = field(default_factory=list)
2367: 1664: 1397: 3388: 54: 
2368: 1665: 1398: 3389: 55: 
2369: 1666: 1399: 3390: 56: class AttributeParser(HTMLParser):
2370: 1667: 1400: 3391: 57:     """Extract href/src and id/name attributes from raw HTML."""
2371: 1668: 1401: 3392: 58: 
2372: 1669: 1402: 3393: 59:     def __init__(self) -> None:
2373: 1670: 1403: 3394: 60:         super().__init__(convert_charrefs=True)
2374: 1671: 1404: 3395: 61:         self.destinations: list[str] = []
2375: 1672: 1405: 3396: 62:         self.anchor_ids: set[str] = set()
2376: 1673: 1406: 3397: 63: 
2377: 1674: 1407: 3398: 64:     def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
2378: 1675: 1408: 3399: 65:         self._consume_attrs(attrs)
2379: 1676: 1409: 3400: 66: 
2380: 1677: 1410: 3401: 67:     def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
2381: 1678: 1411: 3402: 68:         self._consume_attrs(attrs)
2382: 1679: 1412: 3403: 69: 
2383: 1680: 1413: 3404: 70:     def _consume_attrs(self, attrs: list[tuple[str, str | None]]) -> None:
2384: 1681: 1414: 3405: 71:         for key, value in attrs:
2385: 1682: 1415: 3406: 72:             if value is None:
2386: 1683: 1416: 3407: 73:                 continue
2387: 1684: 1417: 3408: 74:             key = key.lower()
2388: 1685: 1418: 3409: 75:             if key in {"href", "src"}:
2389: 1686: 1419: 3410: 76:                 self.destinations.append(value.strip())
2390: 1687: 1420: 3411: 77:             elif key in {"id", "name"} and value.strip():
2391: 1688: 1421: 3412: 78:                 self.anchor_ids.add(value.strip())
2392: 1689: 1422: 3413: 79: 
2393: 1690: 1423: 3414: 80: 
2394: 1691: 1424: 3415: 81: def strip_code_regions(markdown: str) -> str:
2395: 1692: 1425: 3416: 82:     """Remove fenced and inline code before extracting Markdown links."""
2396: 1693: 1426: 3417: 83:     kept: list[str] = []
2397: 1694: 1427: 3418: 84:     fence_char: str | None = None
2398: 1695: 1428: 3419: 85:     fence_length = 0
2399: 1696: 1429: 3420: 86: 
2400: 1697: 1430: 3421: 87:     for line in markdown.splitlines():
2401: 1698: 1431: 3422: 88:         fence_match = FENCE_START.match(line)
2402: 1699: 1432: 3423: 89:         if fence_char is not None:
2403: 1700: 1433: 3424: 90:             if fence_match:
2404: 1701: 1434: 3425: 91:                 marker = fence_match.group(1)
2405: 1702: 1435: 3426: 92:                 if marker[0] == fence_char and len(marker) >= fence_length:
2406: 1703: 1436: 3427: 93:                     fence_char = None
2407: 1704: 1437: 3428: 94:                     fence_length = 0
2408: 1705: 1438: 3429: 95:             continue
2409: 1706: 1439: 3430: 96: 
2410: 1707: 1440: 3431: 97:         if fence_match:
2411: 1708: 1441: 3432: 98:             marker = fence_match.group(1)
2412: 1709: 1442: 3433: 99:             fence_char = marker[0]
2413: 1710: 1443: 3434: 100:             fence_length = len(marker)
2414: 1711: 1444: 3435: 101:             continue
2415: 1712: 1445: 3436: 102: 
2416: 1713: 1446: 3437: 103:         kept.append(INLINE_CODE.sub("", line))
2417: 1714: 1447: 3438: 104: 
2418: 1715: 1448: 3439: 105:     return "\n".join(kept)
2419: 1716: 1449: 3440: 106: 
2420: 1717: 1450: 3441: 107: 
2421: 1718: 1451: 3442: 108: 
2422: 1719: 1452: 3443: 109: def extract_html_destinations(markdown: str) -> tuple[list[str], set[str]]:
2423: 1720: 1453: 3444: 110:     """Extract raw HTML href/src destinations and explicit anchor IDs."""
2424: 1721: 1454: 3445: 111:     parser = AttributeParser()
2425: 1722: 1455: 3446: 112:     parser.feed(re.sub(r"<!--[\s\S]*?-->", "", strip_code_regions(markdown)))
2426: 1723: 1456: 3447: 113:     parser.close()
2427: 1724: 1457: 3448: 114:     return parser.destinations, parser.anchor_ids
2428: 1725: 1458: 3449: 115: 
2429: 1726: 1459: 3450: 116: 
2430: 1727: 1460: 3451: 117: def _heading_plain_text(text: str) -> str:
2431: 1728: 1461: 3452: 118:     """Reduce common inline Markdown constructs to visible heading text."""
2432: 1729: 1462: 3453: 119:     text = html.unescape(text)
2433: 1730: 1463: 3454: 120:     text = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", text)
2434: 1731: 1464: 3455: [Output truncated. Continue reading with offset: 121]
2435: 1732: 1465: 3456: 
2436: 1733: 1466: 3457: ---
2437: 1734: 1467: 3458: 
2438: 1735: 1468: 3459: ## Assistant
2439: 1736: 1469: 3460: 
2440: 1737: 1470: 3461: _Thinking:_
2441: 1738: 1471: 3462: 
2442: 1739: 1472: 3463: I need the resolution logic (relative to the containing file) and possibly treatment of `docs/...` paths. Let me read lines 121-260.
2443: 1740: 1473: 3464: 
2444: 1741: 1474: 3465: **Tool: read**
2445: 1742: 1475: 3466: 
2446: 1743: 1476: 3467: **Input:**
2447: 1744: 1477: 3468: ```json
2448: 1745: 1478: 3469: {
2449: 1746: 1479: 3470:   "limit": 150,
2450: 1747: 1480: 3471:   "offset": 121,
2451: 1748: 1481: 3472:   "path": "tools/repository-quality/validate_repository.py"
2452: 1749: 1482: 3473: }
2453: 1750: 1483: 3474: ```
2454: 1751: 1484: 3475: 
2455: 1752: 1485: 3476: Read file tools/repository-quality/validate_repository.py, lines 121-270
2456: 1753: 1486: 3477: 121:     text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
2457: 1754: 1487: 3478: 122:     text = re.sub(r"<[^>]+>", "", text)
2458: 1755: 1488: 3479: 123:     text = re.sub(r"[\x60*_~]", "", text)
2459: 1756: 1489: 3480: 124:     return text.strip()
2460: 1757: 1490: 3481: 125: 
2461: 1758: 1491: 3482: 126: 
2462: 1759: 1492: 3483: 127: def github_heading_slug(text: str) -> str:
2463: 1760: 1493: 3484: 128:     """Approximate GitHub's automatic heading slug for Unicode headings."""
2464: 1761: 1494: 3485: 129:     text = _heading_plain_text(text).lower()
2465: 1762: 1495: 3486: 130:     text = re.sub(r"[^\w\-\s]", "", text, flags=re.UNICODE)
2466: 1763: 1496: 3487: 131:     text = re.sub(r"\s+", "-", text.strip())
2467: 1764: 1497: 3488: 132:     return re.sub(r"-+", "-", text)
2468: 1765: 1498: 3489: 133: 
2469: 1766: 1499: 3490: 134: 
2470: 1767: 1500: 3491: 135: def _lines_without_fenced_code(markdown: str) -> list[str]:
2471: 1768: 1501: 3492: 136:     """Return Markdown lines with fenced code blocks removed."""
2472: 1769: 1502: 3493: 137:     kept: list[str] = []
2473: 1770: 1503: 3494: 138:     fence_char: str | None = None
2474: 1771: 1504: 3495: 139:     fence_length = 0
2475: 1772: 1505: 3496: 140: 
2476: 1773: 1506: 3497: 141:     for line in markdown.splitlines():
2477: 1774: 1507: 3498: 142:         match = FENCE_START.match(line)
2478: 1775: 1508: 3499: 143:         if fence_char is not None:
2479: 1776: 1509: 3500: 144:             if match:
2480: 1777: 1510: 3501: 145:                 marker = match.group(1)
2481: 1778: 1511: 3502: 146:                 if marker[0] == fence_char and len(marker) >= fence_length:
2482: 1779: 1512: 3503: 147:                     fence_char = None
2483: 1780: 1513: 3504: 148:                     fence_length = 0
2484: 1781: 1514: 3505: 149:             continue
2485: 1782: 1515: 3506: 150:         if match:
2486: 1783: 1516: 3507: 151:             marker = match.group(1)
2487: 1784: 1517: 3508: 152:             fence_char = marker[0]
2488: 1785: 1518: 3509: 153:             fence_length = len(marker)
2489: 1786: 1519: 3510: 154:             continue
2490: 1787: 1520: 3511: 155:         kept.append(line)
2491: 1788: 1521: 3512: 156: 
2492: 1789: 1522: 3513: 157:     return kept
2493: 1790: 1523: 3514: 158: 
2494: 1791: 1524: 3515: 159: 
2495: 1792: 1525: 3516: 160: def extract_anchor_ids(markdown: str) -> set[str]:
2496: 1793: 1526: 3517: 161:     """Collect GitHub-style heading slugs and explicit HTML/Markdown IDs."""
2497: 1794: 1527: 3518: 162:     lines = _lines_without_fenced_code(markdown)
2498: 1795: 1528: 3519: 163:     anchors: set[str] = set()
2499: 1796: 1529: 3520: 164:     duplicates: dict[str, int] = {}
2500: 1797: 1530: 3521: 165:     _, html_ids = extract_html_destinations(markdown)
2501: 1798: 1531: 3522: 166:     anchors.update(html_ids)
2502: 1799: 1532: 3523: 167: 
2503: 1800: 1533: 3524: 168:     for index, line in enumerate(lines):
2504: 1801: 1534: 3525: 169:         match = re.match(r"^\s{0,3}(#{1,6})\s+(.+?)\s*#*\s*$", line)
2505: 1802: 1535: 3526: 170:         heading_text = match.group(2) if match else None
2506: 1803: 1536: 3527: 171:         if heading_text is None and index + 1 < len(lines):
2507: 1804: 1537: 3528: 172:             if re.match(r"^\s{0,3}(=+|-+)\s*$", lines[index + 1]) and line.strip():
2508: 1805: 1538: 3529: 173:                 heading_text = line.strip()
2509: 1806: 1539: 3530: 174:         if not heading_text:
2510: 1807: 1540: 3531: 175:             continue
2511: 1808: 1541: 3532: 176: 
2512: 1809: 1542: 3533: 177:         explicit = re.search(r"\s*\{#([^}]+)\}\s*$", heading_text)
2513: 1810: 1543: 3534: 178:         if explicit:
2514: 1811: 1544: 3535: 179:             anchors.add(explicit.group(1))
2515: 1812: 1545: 3536: 180:             heading_text = heading_text[:explicit.start()]
2516: 1813: 1546: 3537: 181: 
2517: 1814: 1547: 3538: 182:         slug = github_heading_slug(heading_text)
2518: 1815: 1548: 3539: 183:         if not slug:
2519: 1816: 1549: 3540: 184:             continue
2520: 1817: 1550: 3541: 185:         occurrence = duplicates.get(slug, 0)
2521: 1818: 1551: 3542: 186:         duplicates[slug] = occurrence + 1
2522: 1819: 1552: 3543: 187:         anchors.add(slug if occurrence == 0 else f"{slug}-{occurrence}")
2523: 1820: 1553: 3544: 188: 
2524: 1821: 1554: 3545: 189:     return anchors
2525: 1822: 1555: 3546: 190: 
2526: 1823: 1556: 3547: 191: 
2527: 1824: 1557: 3548: 192: def extract_markdown_destinations(markdown: str) -> list[str]:
2528: 1825: 1558: 3549: 193:     """Extract Markdown destinations and bare HTTP(S) autolinks."""
2529: 1826: 1559: 3550: 194:     text = strip_code_regions(markdown)
2530: 1827: 1560: 3551: 195:     destinations: list[str] = []
2531: 1828: 1561: 3552: 196: 
2532: 1829: 1562: 3553: 197:     for match in INLINE_LINK.finditer(text):
2533: 1830: 1563: 3554: 198:         destinations.append(match.group(1) or match.group(2))
2534: 1831: 1564: 3555: 199: 
2535: 1832: 1565: 3556: 200:     for match in REFERENCE_LINK.finditer(text):
2536: 1833: 1566: 3557: 201:         destinations.append(match.group(1) or match.group(2))
2537: 1834: 1567: 3558: 202: 
2538: 1835: 1568: 3559: 203:     # GFM-style bare URLs are auto-linked by GitHub but are not captured by
2539: 1836: 1569: 3560: 204:     # inline/reference link patterns. Remove syntax already handled elsewhere
2540: 1837: 1570: 3561: 205:     # so a Markdown link or raw HTML href/src is not counted twice here.
2541: 1838: 1571: 3562: 206:     bare_text = INLINE_LINK.sub("", text)
2542: 1839: 1572: 3563: 207:     bare_text = REFERENCE_LINK.sub("", bare_text)
2543: 1840: 1573: 3564: 208:     bare_text = HTML_ATTRIBUTE.sub("", bare_text)
2544: 1841: 1574: 3565: 209:     bare_text = re.sub(r"<[^>\n]*>", "", bare_text)
2545: 1842: 1575: 3566: 210: 
2546: 1843: 1576: 3567: 211:     for match in BARE_HTTP_URL.finditer(bare_text):
2547: 1844: 1577: 3568: 212:         destination = match.group(0).rstrip(".,;:!?")
2548: 1845: 1578: 3569: 213:         while destination.endswith(")") and destination.count("(") < destination.count(")"):
2549: 1846: 1579: 3570: 214:             destination = destination[:-1]
2550: 1847: 1580: 3571: 215:         if destination and destination not in destinations:
2551: 1848: 1581: 3572: 216:             destinations.append(destination)
2552: 1849: 1582: 3573: 217: 
2553: 1850: 1583: 3574: 218:     # Markdown backslash escapes are not part of a URL/path component.
2554: 1851: 1584: 3575: 219:     return [
2555: 1852: 1585: 3576: 220:         re.sub(r"\\([\\*_{}\[\]()#+.!|>])", r"\1", item).strip()
2556: 1853: 1586: 3577: 221:         for item in destinations
2557: 1854: 1587: 3578: 222:     ]
2558: 1855: 1588: 3579: 223: 
2559: 1856: 1589: 3580: 224: def resolve_local_target(
2560: 1857: 1590: 3581: 225:     repository_root: Path, source_file: Path, destination: str
2561: 1858: 1591: 3582: 226: ) -> Path | None:
2562: 1859: 1592: 3583: 227:     """Return a local target candidate; anchor-only links resolve to source."""
2563: 1860: 1593: 3584: 228:     destination = destination.strip().strip("<>")
2564: 1861: 1594: 3585: 229:     if not destination:
2565: 1862: 1595: 3586: 230:         return None
2566: 1863: 1596: 3587: 231:     if destination.startswith("#"):
2567: 1864: 1597: 3588: 232:         return source_file.resolve()
2568: 1865: 1598: 3589: 233: 
2569: 1866: 1599: 3590: 234:     parsed = urlsplit(destination)
2570: 1867: 1600: 3591: 235:     if parsed.scheme or parsed.netloc:
2571: 1868: 1601: 3592: 236:         return None
2572: 1869: 1602: 3593: 237: 
2573: 1870: 1603: 3594: 238:     raw_path = unquote(parsed.path)
2574: 1871: 1604: 3595: 239:     if not raw_path:
2575: 1872: 1605: 3596: 240:         return None
2576: 1873: 1606: 3597: 241: 
2577: 1874: 1607: 3598: 242:     root = repository_root.resolve()
2578: 1875: 1608: 3599: 243:     source = source_file.resolve()
2579: 1876: 1609: [Output truncated. Continue reading with offset: 3600]
2580: 1877: 1610: 
2581: 1878: 1611: ---
2582: 1879: 1612: 
2583: 1880: 1613: ## Assistant
2584: 1881: 1614: 
2585: 1882: 1615: _Thinking:_
2586: 1883: 1616: 
2587: 1884: 1617: Let me continue reading to see the resolution logic and then the final R9.1 report sections. I'll skip ahead. The R9.1 final report is likely near the end of the file. Let me jump to a much higher offset. Let me check file end. Try offset 6000.
2588: 1885: 1618: 
2589: 1886: 1619: **Tool: read**
2590: 1887: 1620: 
2591: 1888: 1621: **Input:**
2592: 1889: 1622: ```json
2593: 1890: 1623: {
2594: 1891: 1624:   "limit": 300,
2595: 1892: 1625:   "offset": 3600,
2596: 1893: 1626:   "path": "docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-15/session-1e233303-bf6c-4529-8bf1-bdda2a00e270.md"
2597: 1894: 1627: }
2598: 1895: 1628: ```
2599: 1896: 1629: 
2600: 1897: 1630: Read file docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-15/session-1e233303-bf6c-4529-8bf1-bdda2a00e270.md, lines 3600-3899
2601: 1898: 1631: 3600: 244:     candidate = (
2602: 1899: 1632: 3601: 245:         root / raw_path.lstrip("/")
2603: 1900: 1633: 3602: 246:         if raw_path.startswith("/")
[Output truncated. Continue reading with offset: 2604]

---

## Assistant

_Thinking:_

The archive is deeply nested logs. This is very large. I need the actual R9.4 plan output content (the final assistant message). Rather than reading the entire nested log, maybe the R9.4 plan is at the very end of the file. The file total lines unknown; the read at 2000-2603 showed lines with nested prefixes up to 2603. The file could be ~10k lines. Let me probe near the end with a big offset.

Actually the structure: session-d5e5d0f6 is R9.4 session log, containing the user prompt and then assistant thinking + tool calls, and finally the plan. The plan is likely at the very end. Let me probe offsets: 6000, 9000, 12000.

Let me read offset 9000 limit 2000. But if file is shorter, error tells me.

Better: use glob? No. Let me try offset 8000.

**Tool: read**

**Input:**
```json
{
  "limit": 2000,
  "offset": 6000,
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER\\SESSION_ARCHIVE\\2026-12-15\\session-d5e5d0f6-dfb8-432c-ad18-269264e49edc.md"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-15\session-d5e5d0f6-dfb8-432c-ad18-269264e49edc.md, lines 6000-6920
6000: 234:     def test_duration_uses_a_monotonic_clock(self) -> None:
6001: 235:         def slow_call() -> DiagnosticsSnapshot:
6002: 236:             time.sleep(0.02)
6003: 237:             return make_snapshot()
6004: 238: 
6005: 239:         controller = self.track(JobController(jobs=(make_job(slow_call),)))
6006: 240:         controller.start_run()
6007: 241:         self.assertTrue(settle(controller))
6008: 242:         duration = controller.history()[0].duration_seconds
6009: 243:         self.assertGreaterEqual(duration, 0.01)
6010: 244: 
6011: 245:     def test_new_run_gets_a_new_id_and_never_mutates_a_prior_record(self) -> None:
6012: 246:         controller = self.track(
6013: 247:             JobController(jobs=(make_job(lambda: make_snapshot()),))
6014: 248:         )
6015: 249:         first = controller.start_run()
6016: 250:         self.assertTrue(settle(controller))
6017: 251:         first_snapshot = controller.history()[0]
6018: 252:         second = controller.start_run()
6019: 253:         self.assertTrue(settle(controller))
6020: 254:         self.assertNotEqual(first.run_id, second.run_id)
6021: 255:         history = controller.history()
6022: 256:         self.assertEqual(len(history), 2)
6023: 257:         # The prior record is untouched: same identity, same terminal state.
6024: 258:         self.assertEqual(history[0], first_snapshot)
6025: 259:         self.assertIs(history[1].state, JobState.PASSED)
6026: 260: 
6027: 261: 
6028: 262: class HealthVersusJobStateTests(ControllerTestCase):
6029: 263:     """AC-005: Job PASSED is distinct from Runtime Health."""
6030: 264: 
6031: 265:     def test_every_runtime_health_outcome_is_still_a_passed_job(self) -> None:
6032: 266:         cases = (
6033: 267:             (ALL_PASS, "HEALTHY", "PASS: 5"),
6034: 268:             (
6035: 269:                 (CheckStatus.PASS, CheckStatus.UNKNOWN, CheckStatus.PASS,
6036: 270:                  CheckStatus.PASS, CheckStatus.PASS),
6037: 271:                 "DEGRADED",
6038: 272:                 "UNKNOWN: 1",
6039: 273:             ),
6040: 274:             (
6041: 275:                 (CheckStatus.PASS, CheckStatus.PASS, CheckStatus.FAIL,
6042: 276:                  CheckStatus.PASS, CheckStatus.PASS),
6043: 277:                 "NOT READY",
6044: 278:                 "FAIL: 1",
6045: 279:             ),
6046: 280:         )
6047: 281:         for statuses, health_display, count_text in cases:
6048: 282:             with self.subTest(health=health_display):
6049: 283:                 snapshot = make_snapshot(statuses)
6050: 284:                 controller = self.track(
6051: 285:                     JobController(jobs=(make_job(lambda s=snapshot: s),))
6052: 286:                 )
6053: 287:                 controller.start_run()
6054: 288:                 self.assertTrue(settle(controller))
6055: 289:                 record = controller.history()[0]
6056: 290:                 self.assertIs(record.state, JobState.PASSED)
6057: 291:                 self.assertIn(f"Runtime Health: {health_display}", record.summary)
6058: 292:                 self.assertIn(count_text, record.summary)
6059: 293:                 # The health value is the diagnostics result, unchanged.
6060: 294:                 self.assertIn(
6061: 295:                     health_display,
6062: 296:                     passed_result_summary(record.result),  # type: ignore[arg-type]
6063: 297:                 )
6064: 298: 
6065: 299: 
6066: 300: class ThreadOwnershipTests(ControllerTestCase):
6067: 301:     """AC-006: the worker runs off the GUI thread; updates land on it."""
6068: 302: 
6069: 303:     def test_worker_executes_outside_the_gui_thread(self) -> None:
6070: 304:         seen: dict = {}
6071: 305: 
6072: 306:         def probe() -> DiagnosticsSnapshot:
6073: 307:             seen["thread"] = threading.current_thread()
6074: 308:             return make_snapshot()
6075: 309: 
6076: 310:         controller = self.track(JobController(jobs=(make_job(probe),)))
6077: 311:         controller.start_run()
6078: 312:         self.assertTrue(settle(controller))
6079: 313:         self.assertIn("thread", seen)
6080: 314:         self.assertIsNot(seen["thread"], threading.main_thread())
6081: 315: 
6082: 316:     def test_history_updates_are_delivered_on_the_gui_thread(self) -> None:
6083: 317:         threads: list = []
6084: 318:         controller = self.track(
6085: 319:             JobController(jobs=(make_job(lambda: make_snapshot()),))
6086: 320:         )
6087: 321:         controller.history_changed.connect(
6088: 322:             lambda: threads.append(threading.current_thread())
6089: 323:         )
6090: 324:         controller.start_run()
6091: 325:         self.assertTrue(settle(controller))
6092: 326:         self.assertTrue(threads)
6093: 327:         for thread in threads:
6094: 328:             self.assertIs(thread, threading.main_thread())
6095: 329: 
6096: 330:     def test_worker_receives_no_ui_object(self) -> None:
6097: 331:         # The worker constructor takes only the fixed definition, the run
6098: 332:         # identity and an optional parent; a structural check pins that
6099: 333:         # contract (no widget, page, window or history reference).
6100: 334:         parameters = list(inspect.signature(_DiagnosticsWorker.__init__).parameters)
6101: 335:         self.assertEqual(parameters, ["self", "definition", "run_id", "parent"])
6102: 336: 
6103: 337: 
6104: 338: class WorkerLifecycleCleanupTests(ControllerTestCase):
6105: 339:     """R1 regression: worker QObject destruction via the Qt-recommended
6106: 340:     ``thread.finished -> worker.deleteLater`` pattern (review finding
6107: 341:     QF-ARENA-REVIEW-WB1-M03-R1).
6108: 342: 
6109: 343:     Evidence standard from the finding: actual QObject destruction is
6110: 344:     verified through the Qt ``destroyed`` signal AND ``shiboken6.isValid``
6111: 345:     (real C++ object lifetime) — never merely by checking that the
6112: 346:     controller's Python reference became ``None``. The pre-R1 pattern
6113: 347:     (late ``worker.deleteLater()`` from the GUI thread after the worker
6114: 348:     thread had died) empirically leaked the worker: its deferred deletion
6115: 349:     was never processed, so ``isValid`` stayed True and ``destroyed``
6116: 350:     never fired — both assertions below would fail on that pattern.
6117: 351:     """
6118: 352: 
6119: 353:     def test_worker_destroyed_after_thread_finished_not_during_run(self) -> None:
6120: 354:         from shiboken6 import isValid
6121: 355: 
6122: 356:         gate = threading.Event()
6123: 357: 
6124: 358:         def blocking() -> DiagnosticsSnapshot:
6125: 359:             gate.wait(5.0)
6126: 360:             return make_snapshot()
6127: 361: 
6128: 362:         controller = self.track(JobController(jobs=(make_job(blocking),)))
6129: 363:         controller.start_run()
6130: 364:         # Wait until the worker confirmed (PREPARED -> RUNNING), so the
6131: 365:         # "still running" assertions below are about a live worker.
6132: 366:         wait_until(lambda: controller.history()[0].state is JobState.RUNNING)
6133: 367:         worker = controller._worker
6134: 368:         thread = controller._thread
6135: 369:         self.assertIsNotNone(worker)
6136: 370:         self.assertIsNotNone(thread)
6137: 371:         destroyed: list = []
6138: 372:         worker.destroyed.connect(lambda *_: destroyed.append(1))
6139: 373: 
6140: 374:         # While the task is still running: the worker must be ALIVE and
6141: 375:         # the controller must retain both strong references.
6142: 376:         self.assertTrue(controller.is_active())
6143: 377:         self.assertIs(controller._worker, worker)
6144: 378:         self.assertIs(controller._thread, thread)
6145: 379:         self.assertTrue(isValid(worker))
6146: 380:         self.assertEqual(destroyed, [])
6147: 381: 
6148: 382:         gate.set()
6149: 383:         self.assertTrue(settle(controller))
6150: 384:         pump(3)
6151: 385: 
6152: 386:         # After the real thread-finished cleanup: destroyed through the
6153: 387:         # Qt signal exactly once, the C++ object is gone, the controller
6154: 388:         # released its references and became inactive, and the run is
6155: 389:         # truthfully terminal (PASSED).
6156: 390:         self.assertEqual(len(destroyed), 1)
6157: 391:         self.assertFalse(isValid(worker))
6158: 392:         self.assertIsNone(controller._worker)
6159: 393:         self.assertIsNone(controller._thread)
6160: 394:         self.assertFalse(controller.is_active())
6161: 395:         self.assertIs(controller.history()[0].state, JobState.PASSED)
6162: 396: 
6163: 397:     def test_repeated_runs_leave_no_obsolete_worker_qobjects(self) -> None:
6164: 398:         from shiboken6 import isValid
6165: 399: 
6166: 400:         controller = self.track(
6167: 401:             JobController(jobs=(make_job(lambda: make_snapshot()),))
6168: 402:         )
6169: 403:         workers: list = []
6170: 404:         for _ in range(5):
6171: 405:             controller.start_run()
6172: 406:             worker = controller._worker
6173: 407:             self.assertIsNotNone(worker)
6174: 408:             self.assertTrue(settle(controller))
6175: 409:             pump(3)
6176: 410:             # Every previously captured worker must already be destroyed
6177: 411:             # by the time this assertion runs — obsolete worker QObjects
6178: 412:             # never accumulate across runs.
6179: 413:             for previous in workers:
6180: 414:                 self.assertFalse(isValid(previous))
6181: 415:             workers.append(worker)
6182: 416:         for worker in workers:
6183: 417:             self.assertFalse(isValid(worker))
6184: 418:         self.assertIsNone(controller._worker)
6185: 419:         self.assertIsNone(controller._thread)
6186: 420:         self.assertFalse(controller.is_active())
6187: 421:         self.assertEqual(len(controller.history()), 5)
6188: 422: 
6189: 423: 
6190: 424: class SingleActiveRunTests(ControllerTestCase):
6191: 425:     """AC-007: at most one active run; a second start is BLOCKED, never queued."""
6192: 426: 
6193: 427:     def test_second_concurrent_start_is_blocked_and_never_invokes(self) -> None:
6194: 428:         gate = threading.Event()
6195: 429:         calls = []
6196: 430: 
6197: 431:         def blocking_callable() -> DiagnosticsSnapshot:
6198: 432:             calls.append(1)
6199: 433:             gate.wait(5.0)
6200: 434:             return make_snapshot()
6201: 435: 
6202: 436:         controller = self.track(JobController(jobs=(make_job(blocking_callable),)))
6203: 437:         first = controller.start_run()
6204: 438:         self.assertTrue(controller.is_active())
6205: 439:         # Wait until the worker really invoked the callable, so the
6206: 440:         # second start is rejected against a demonstrably running worker.
6207: 441:         wait_until(lambda: len(calls) == 1)
6208: 442:         self.assertEqual(len(calls), 1)
6209: 443:         second = controller.start_run()
6210: 444:         self.assertIs(second.state, JobState.BLOCKED)
6211: 445:         self.assertEqual(second.summary, BLOCKED_ACTIVE_SUMMARY)
6212: 446:         self.assertEqual(len(calls), 1)  # the blocked start invoked nothing
6213: 447:         # Exactly one worker thread exists for the one active run.
6214: 448:         self.assertIsNotNone(controller._thread)
6215: 449:         gate.set()
6216: 450:         self.assertTrue(settle(controller))
6217: 451:         history = controller.history()
6218: 452:         self.assertEqual(len(history), 2)
6219: 453:         self.assertIs(history[0].state, JobState.PASSED)
6220: 454:         self.assertIs(history[0].run_id, first.run_id)
6221: 455:         self.assertIs(history[1].state, JobState.BLOCKED)
6222: 456: 
6223: 457:     def test_start_after_settlement_runs_again(self) -> None:
6224: 458:         calls = []
6225: 459: 
6226: 460:         def counting() -> DiagnosticsSnapshot:
6227: 461:             calls.append(1)
6228: 462:             return make_snapshot()
6229: 463: 
6230: 464:         controller = self.track(JobController(jobs=(make_job(counting),)))
6231: 465:         controller.start_run()
6232: 466:         self.assertTrue(settle(controller))
6233: 467:         controller.start_run()
6234: 468:         self.assertTrue(settle(controller))
6235: 469:         self.assertEqual(len(calls), 2)
6236: 470: 
6237: 471:     def test_blocked_precondition_record_without_jobs(self) -> None:
6238: 472:         controller = self.track(JobController(jobs=()))
6239: 473:         record = controller.start_run()
6240: 474:         self.assertIs(record.state, JobState.BLOCKED)
6241: 475:         self.assertEqual(record.summary, BLOCKED_PRECONDITION_SUMMARY)
6242: 476:         self.assertIsNone(controller._thread)
6243: 477:         self.assertFalse(controller.is_active())
6244: 478: 
6245: 479:     def test_unknown_job_id_is_blocked_not_dynamically_loaded(self) -> None:
6246: 480:         controller = self.track(JobController())
6247: 481:         record = controller.start_run(job_id="nonexistent.job")
6248: 482:         self.assertIs(record.state, JobState.BLOCKED)
6249: 483:         self.assertEqual(record.summary, BLOCKED_PRECONDITION_SUMMARY)
6250: 484:         self.assertIsNone(controller._thread)
6251: 485: 
6252: 486: 
6253: 487: class NegativeEvidenceTests(ControllerTestCase):
6254: 488:     """AC-008: exceptions and malformed results can never become PASSED."""
6255: 489: 
6256: 490:     def test_execution_exception_is_failed_with_class_name_only(self) -> None:
6257: 491:         def raiser() -> DiagnosticsSnapshot:
6258: 492:             raise RuntimeError("host-secret-message-must-not-leak")
6259: 493: 
6260: 494:         controller = self.track(JobController(jobs=(make_job(raiser),)))
6261: 495:         controller.start_run()
6262: 496:         self.assertTrue(settle(controller))
6263: 497:         record = controller.history()[0]
6264: 498:         self.assertIs(record.state, JobState.FAILED)
6265: 499:         self.assertEqual(record.error_detail, "RuntimeError")
6266: 500:         self.assertEqual(record.summary, FAILED_SUMMARY)
6267: 501:         self.assertIsNone(record.result)
6268: 502:         # No message, traceback, hostname or personal data in the record.
6269: 503:         rendered = repr(record)
6270: 504:         self.assertNotIn("host-secret-message-must-not-leak", rendered)
6271: 505:         self.assertNotIn("Traceback", rendered)
6272: 506: 
6273: 507:     def test_malformed_or_missing_results_are_indeterminate(self) -> None:
6274: 508:         four_checks = tuple(
6275: 509:             CheckResult(check_id, "L", CheckStatus.PASS, "E")
6276: 510:             for check_id in CHECK_IDS[:4]
6277: 511:         )
6278: 512:         wrong_order = tuple(
6279: 513:             CheckResult(check_id, "L", CheckStatus.PASS, "E")
6280: 514:             for check_id in reversed(CHECK_IDS)
6281: 515:         )
6282: 516:         empty_detail = tuple(
6283: 517:             CheckResult(
6284: 518:                 check_id,
6285: 519:                 "L",
6286: 520:                 CheckStatus.PASS,
6287: 521:                 "" if check_id == CHECK_IDS[2] else "E",
6288: 522:             )
6289: 523:             for check_id in CHECK_IDS
6290: 524:         )
6291: 525:         naive_moment = DiagnosticsSnapshot(
6292: 526:             tuple(
6293: 527:                 CheckResult(check_id, "L", CheckStatus.PASS, "E")
6294: 528:                 for check_id in CHECK_IDS
6295: 529:             ),
6296: 530:             datetime(2026, 12, 4, 12, 0, 0),
6297: 531:         )
6298: 532:         malformed_payloads = {
6299: 533:             "int payload": 42,
6300: 534:             "None payload": None,
6301: 535:             "dict payload": {"checks": ()},
6302: 536:             "string payload": "PASSED",
6303: 537:             "snapshot with four checks": DiagnosticsSnapshot(
6304: 538:                 four_checks, FIXED_MOMENT
6305: 539:             ),
6306: 540:             "snapshot with wrong order": DiagnosticsSnapshot(
6307: 541:                 wrong_order, FIXED_MOMENT
6308: 542:             ),
6309: 543:             "snapshot with empty detail": DiagnosticsSnapshot(
6310: 544:                 empty_detail, FIXED_MOMENT
6311: 545:             ),
6312: 546:             "snapshot with naive timestamp": naive_moment,
6313: 547:         }
6314: 548:         for label, payload in malformed_payloads.items():
6315: 549:             with self.subTest(case=label):
6316: 550:                 controller = self.track(
6317: 551:                     JobController(jobs=(make_job(lambda p=payload: p),))
6318: 552:                 )
6319: 553:                 controller.start_run()
6320: 554:                 self.assertTrue(settle(controller))
6321: 555:                 record = controller.history()[0]
6322: 556:                 self.assertIs(record.state, JobState.INDETERMINATE)
6323: 557:                 self.assertEqual(record.summary, INDETERMINATE_SUMMARY)
6324: 558:                 self.assertIsNone(record.result)
6325: 559: 
6326: 560:     def test_duplicate_completion_cannot_rewrite_a_terminal_state(self) -> None:
6327: 561:         snapshot = make_snapshot()
6328: 562:         controller = self.track(
6329: 563:             JobController(jobs=(make_job(lambda: snapshot),))
6330: 564:         )
6331: 565:         controller.start_run()
6332: 566:         self.assertTrue(settle(controller))
6333: 567:         record = controller.history()[0]
6334: 568:         self.assertIs(record.state, JobState.PASSED)
6335: 569:         before = len(controller.history())
6336: 570:         # A duplicate/stale completion signal must change nothing.
6337: 571:         controller._on_worker_succeeded(str(record.run_id), snapshot)
6338: 572:         controller._on_worker_succeeded(str(record.run_id), 42)
6339: 573:         controller._on_worker_failed(str(record.run_id), "RuntimeError")
6340: 574:         self.assertEqual(len(controller.history()), before)
6341: 575:         self.assertIs(controller.history()[0].state, JobState.PASSED)
6342: 576: 
6343: 577:     def test_malformed_signal_identities_are_ignored_without_crash(self) -> None:
6344: 578:         controller = self.track(JobController())
6345: 579:         controller._on_worker_started("not-a-uuid")
6346: 580:         controller._on_worker_started("")
6347: 581:         controller._on_worker_succeeded(str(uuid.uuid4()), make_snapshot())
6348: 582:         controller._on_worker_failed(str(uuid.uuid4()), "RuntimeError")
6349: 583:         self.assertEqual(controller.history(), ())
6350: 584: 
6351: 585:     def test_unexpected_termination_is_indeterminate_never_success(self) -> None:
6352: 586:         # White-box but safe: no real thread is involved — the handler is
6353: 587:         # exercised on a manually prepared active PREPARED record, the
6354: 588:         # exact state a worker that died before its signals would leave.
6355: 589:         controller = self.track(JobController())
6356: 590:         definition = get_production_job()
6357: 591:         run = controller._create_record(
6358: 592:             definition, JobState.PREPARED, "prepared"
6359: 593:         )
6360: 594:         controller._active_run_id = run.run_id
6361: 595:         controller._on_thread_finished()
6362: 596:         record = controller.history()[0]
6363: 597:         self.assertIs(record.state, JobState.INDETERMINATE)
6364: 598:         self.assertFalse(controller.is_active())
6365: 599: 
6366: 600:     def test_cleanup_releases_thread_and_worker_references(self) -> None:
6367: 601:         controller = self.track(
6368: 602:             JobController(jobs=(make_job(lambda: make_snapshot()),))
6369: 603:         )
6370: 604:         controller.start_run()
6371: 605:         self.assertIsNotNone(controller._thread)
6372: 606:         self.assertTrue(settle(controller))
6373: 607:         self.assertIsNone(controller._thread)
6374: 608:         self.assertIsNone(controller._worker)
6375: 609:         self.assertFalse(controller.is_active())
6376: 610: 
6377: 611: 
6378: 612: class HistoryCapTests(ControllerTestCase):
6379: 613:     """AC-009: capped at 50 terminal records; memory-only; never evicts active."""
6380: 614: 
6381: 615:     def _run_n(self, controller: JobController, count: int) -> list:
6382: 616:         run_ids = []
6383: 617:         for _ in range(count):
6384: 618:             run = controller.start_run()
6385: 619:             self.assertTrue(settle(controller))
6386: 620:             run_ids.append(run.run_id)
6387: 621:         return run_ids
6388: 622: 
6389: 623:     def test_history_is_capped_at_fifty_and_evicts_oldest_terminal(self) -> None:
6390: 624:         controller = self.track(
6391: 625:             JobController(jobs=(make_job(lambda: make_snapshot()),))
6392: 626:         )
6393: 627:         run_ids = self._run_n(controller, MAX_HISTORY_RECORDS + 5)
6394: 628:         history = controller.history()
6395: 629:         self.assertEqual(len(history), MAX_HISTORY_RECORDS)
6396: 630:         # All 50 survivors are terminal (the cap only evicts terminals).
6397: 631:         for record in history:
6398: 632:             self.assertIn(
6399: 633:                 record.state,
6400: 634:                 (JobState.PASSED, JobState.FAILED, JobState.BLOCKED,
6401: 635:                  JobState.INDETERMINATE),
6402: 636:             )
6403: 637:         history_ids = {record.run_id for record in history}
6404: 638:         # The five oldest runs were evicted; the newest fifty are kept.
6405: 639:         self.assertFalse(set(run_ids[:5]) & history_ids)
6406: 640:         self.assertTrue(set(run_ids[5:]) <= history_ids)
6407: 641: 
6408: 642:     def test_an_active_record_is_never_evicted(self) -> None:
6409: 643:         gate = threading.Event()
6410: 644:         state = {"n": 0}
6411: 645: 
6412: 646:         def mixed() -> DiagnosticsSnapshot:
6413: 647:             # The first 50 calls answer instantly; call 51 (the active
6414: 648:             # run that crosses the cap) blocks until the test releases it.
6415: 649:             state["n"] += 1
6416: 650:             if state["n"] > MAX_HISTORY_RECORDS:
6417: 651:                 gate.wait(5.0)
6418: 652:             return make_snapshot()
6419: 653: 
6420: 654:         controller = self.track(JobController(jobs=(make_job(mixed),)))
6421: 655:         self._run_n(controller, MAX_HISTORY_RECORDS)
6422: 656:         self.assertEqual(len(controller.history()), MAX_HISTORY_RECORDS)
6423: 657:         # Starting the active run appends record #51: the eviction must
6424: 658:         # remove the oldest TERMINAL record, never the active one.
6425: 659:         active = controller.start_run()
6426: 660:         self.assertTrue(controller.is_active())
6427: 661:         history = controller.history()
6428: 662:         self.assertEqual(len(history), MAX_HISTORY_RECORDS)
6429: 663:         self.assertIn(active.run_id, {record.run_id for record in history})
6430: 664:         gate.set()
6431: 665:         self.assertTrue(settle(controller))
6432: 666:         self.assertEqual(len(controller.history()), MAX_HISTORY_RECORDS)
6433: 667: 
6434: 668:     def test_restart_begins_empty_and_nothing_is_persisted(self) -> None:
6435: 669:         opens: list = []
6436: 670:         real_open = builtins.open
6437: 671: 
6438: 672:         def guarded_open(*args, **kwargs):
6439: 673:             opens.append(args)
6440: 674:             return real_open(*args, **kwargs)
6441: 675: 
6442: 676:         builtins.open = guarded_open  # type: ignore[assignment]
6443: 677:         try:
6444: 678:             controller = self.track(
6445: 679:                 JobController(jobs=(make_job(lambda: make_snapshot()),))
6446: 680:             )
6447: 681:             self._run_n(controller, 3)
6448: 682:         finally:
6449: 683:             builtins.open = real_open  # type: ignore[assignment]
6450: 684:         self.assertEqual(len(controller.history()), 3)
6451: 685:         self.assertEqual(opens, [])  # zero file opens during real runs
6452: 686:         # A "restart" (a fresh controller) begins empty — history lives
6453: 687:         # only for the process lifetime; nothing is stored anywhere.
6454: 688:         fresh = self.track(JobController())
6455: 689:         self.assertEqual(fresh.history(), ())
6456: 690: 
6457: 691: 
6458: 692: class SnapshotValidationTests(ControllerTestCase):
6459: 693:     """The structural validator behind PASSED/INDETERMINATE (section 2.3)."""
6460: 694: 
6461: 695:     def test_validator_accepts_only_valid_canonical_snapshots(self) -> None:
6462: 696:         self.assertTrue(validate_diagnostics_snapshot(make_snapshot()))
6463: 697:         self.assertFalse(validate_diagnostics_snapshot(None))
6464: 698:         self.assertFalse(validate_diagnostics_snapshot(object()))
6465: 699:         # A structurally valid snapshot whose health is NOT READY still
6466: 700:         # validates: the job is PASSED while the health result stands.
6467: 701:         self.assertTrue(
6468: 702:             validate_diagnostics_snapshot(make_snapshot((CheckStatus.FAIL,) * 5))
6469: 703:         )
6470: 704: 
6471: 705: 
6472: 706: if __name__ == "__main__":
6473: 707:     unittest.main()
6474: 
6475: ---
6476: 
6477: ## Assistant
6478: 
6479: _Thinking:_
6480: 
6481: This is very valuable. The existing test file uses `_DiagnosticsWorker` internals, `controller._worker`, `controller._thread`, and relies on `settle()` which pumps until `is_active()` becomes False. Note: `is_active()` is false only after `_on_thread_finished` runs, which happens after `thread.finished` is delivered. But `thread.finished` is emitted when the thread is about to finish; the cleanup handler runs on the GUI thread. The existing design clears refs in `_on_thread_finished`. `settle` loops while active, pumping events. That's the current M03 behavior.
6482: 
6483: Important: under the current design, after `_on_worker_succeeded` the controller calls `thread.quit()`, which causes the QThread event loop to exit, then `finished` fires, then `_on_thread_finished` runs and clears active. So `settle` works.
6484: 
6485: But F-38 says: finished signal and isFinished() don't prove all native cleanup completed. And `_on_thread_finished` releases refs and calls `thread.deleteLater()`. There's a potential issue: `thread.deleteLater()` is called from the GUI thread on the QThread object; but the QThread object lives in the GUI thread (created there), so deleteLater is processed by GUI event loop. That's fine. But is the native thread fully exited when `finished` is emitted? Qt docs: finished is emitted "from the associated thread right before it finishes". Actually QThread::finished is emitted from the thread itself just before it finishes; the OS thread may still be alive briefly. So calling `thread.deleteLater()` after receiving finished (queued to GUI) — by then the thread likely ended, but not guaranteed. And `wait()` is the documented way to ensure. But the plan must avoid unbounded GUI wait. So propose QTimer-based non-blocking wait(0) poll.
6486: 
6487: Now, F-37: The core issue — Qt's `QThread::start()` on Windows. Let me recall Qt 6.12 qthread_win.cpp. In `QThreadPrivate::start`, it calls `CreateThread`. If CreateThread fails, it sets `state.storeRelease(NotStarted)` and returns 1 (failure), and `QThread::start()` (public) wraps: `d->start(...)`; Actually the public `QThread::start(Priority)` calls `d->start(prio)` then `d->started.storeRelease(true)`? Let me recall.
6488: 
6489: Actually the specific line range 389–481 referenced by Alice. In Qt 6.12 `qthread_win.cpp`:
6490: - `QThreadPrivate::start` (static) does `CreateThread`. If `threadHandle == NULL` → `qWarning`, `data->state.storeRelease(QThread::Finished)`? Hmm. Let me think.
6491: 
6492: The user explicitly says:
6493: - CreateThread failure: Qt may return the internal state to NotStarted; start() returns void; no successful worker entry.
6494: - ResumeThread failure: Qt may emit a warning; internal QThread state may remain Running; Worker.run() may never execute.
6495: 
6496: Actually, in Qt's Windows implementation, after CreateThread with CREATE_SUSPENDED, it calls `ResumeThread(threadHandle)`. If ResumeThread returns -1 (failure), it calls `qWarning("QThread::start: Failed to resume new thread (%s)", ...)`. The thread object was created suspended; the state was set to Running before/around. Then it may call `CloseHandle`? The thread remains suspended forever. So yes, the native thread is created but never runs. `isRunning()` returns true (state Running). `finished` never emitted. `wait()` would block forever (if called with -1) because the thread never exits — actually wait() waits on the thread handle which never signals because the thread never runs to completion. wait(0) returns false forever. So a suspended thread is a permanent resource.
6497: 
6498: This is the core F-37/F-42 problem: In this failure mode, you have a real suspended native thread that cannot be resumed by public API (there is no public API to resume a QThread's OS thread). You cannot destroy the QThread safely (destroying a running QThread → crash). You cannot wait. You cannot terminate (prohibited). So the only safe options:
6499: 1. Avoid QThread entirely (use Python threading.Thread) — eliminates the Qt QThread lifecycle failure mode.
6500: 2. Use QThread but accept the failure mode is unrecoverable within process, and thus the only safe close/exit behavior is... problem.
6501: 
6502: Wait — but can we avoid the ResumeThread failure? The failure is extremely rare (ResumeThread fails only if handle invalid or thread terminated). But the plan must be rigorous. Alice insists: "If no complete safe design exists within the current approved scope, report BLOCKED."
6503: 
6504: So the honest answer: With QThread, there is a state (suspended native thread, Running state, no finished, cannot resume, cannot destroy, cannot terminate) that cannot be safely recovered using only public Qt API and without terminate/process-kill. Therefore a fully safe QThread lifecycle cannot be guaranteed. The options:
6505: - B: Python threading.Thread. But this contradicts M03 §4's explicit "one dedicated Qt worker thread using a worker QObject moved to a QThread". That requires an M03 contract amendment (Owner-approved M03 is CLOSED; amendment requires Owner decision). Also M04's Mission §3.3/§4 references "worker thread" and "QThread.finished". Actually M04 Mission doesn't explicitly say QThread; M03 does. M04 AC-017 says "Database operations never run in the Qt worker thread". Hmm — that literally says "Qt worker thread". So AC-017 wording assumes Qt worker thread. Changing to Python thread would require amending AC-017 wording? That's a Mission change requiring Owner approval. And Mission §4.2 non-goals say "No ... parallel worker" — a single Python thread is still single worker. But the executor_kind is IN_PROCESS_DIAGNOSTICS; the model comment says "runs in-process inside one dedicated Qt worker thread". job_models.py docstring says "one dedicated Qt worker thread". So switching to Python threading.Thread would require amending that docstring (domain/job_models.py is explicitly OUT of allowlist — "no domain/job_models.py change"). So option B requires scope expansion beyond 27 paths (job_models.py docstring, possibly M03 amendment, AC-017 wording). That's a big deal.
6506: 
6507: Let me carefully evaluate:
6508: - Option A (retain QThread): The ResumeThread failure state is unrecoverable. However, is it truly impossible to safely shut down? Let's think about process exit. If a suspended native thread exists and the QThread C++ object is destroyed at interpreter exit → Qt warns/crashes. If we keep a strong reference forever (module-global), then at Python interpreter finalization, the QThread object may still be destroyed by Python GC/Shiboken cleanup, or leaked. Leaking a suspended thread: the process exit will terminate all threads (Windows terminates the process). But if the QThread object is destroyed before process exit, Qt will abort ("QThread: Destroyed while thread is still running"). So we must prevent destruction until process termination, and ensure no Python-level destruction occurs. That's not provable in general with Shiboken/PySide.
6509: 
6510: Actually wait — the suspended thread case: the OS thread is created suspended. If the process exits, Windows terminates the process including suspended threads. So process exit is safe at OS level. The risk is the QThread destructor running during Python shutdown. If we keep a strong reference in a module-level global that's never deleted... Python module globals are cleared at interpreter shutdown (module dict cleared), which would drop the reference and destroy the QThread → potential crash. There's `atexit` ordering; PySide6 registers its own cleanup. This is exactly what Alice flags: "A module-global list or strong Python reference does not, by itself, prove safe object retention through Python interpreter finalization."
6511: 
6512: So Option A cannot prove safe interpreter shutdown. Therefore Option A fails F-42 unless we can guarantee the native thread exits.
6513: 
6514: But hold on: can we make the ResumeThread failure not occur by not using CREATE_SUSPENDED? Qt's implementation uses CreateThread with CREATE_SUSPENDED then ResumeThread to set the thread's priority etc. We can't change that.
6515: 
6516: Alternative C: "any other viable architecture using only already-approved runtime dependencies." Options:
6517: - Use `concurrent.futures.ThreadPoolExecutor` (stdlib) with max_workers=1 — but still Python threads, same M03 conflict.
6518: - Use a subprocess? Prohibited.
6519: - Use a QRunnable/QThreadPool? QThreadPool threads are managed by Qt; a worker runnable runs in a pool thread. QThreadPool's threads start on demand and are recycled; if a pool thread fails to start... QThreadPool::start would just not run the runnable? Actually QThreadPool uses QThread internally; same underlying issue but the object lifecycle is managed by Qt and threads exit after a timeout (default 30s expiry) — still QThread objects. The suspend failure would leave a pool QThread suspended; QThreadPool doesn't expose it. Hmm, but QThreadPool still uses QThread with the same CreateThread/ResumeThread code. So same failure mode, but the object is owned by QThreadPool which won't try to destroy a "running" thread? QThreadPool's destructor calls waitForDone() which would block forever on a suspended thread! That's worse (unbounded wait at shutdown). So C via QThreadPool is not safer.
6520: - Use a `QThread` subclass overriding `run()` — same native start path; same failure mode.
6521: 
6522: So the only architecture that removes the Qt native QThread failure mode is Python threading.Thread (or another stdlib thread primitive). But that requires M03 amendment.
6523: 
6524: Hmm, but wait. Let's reconsider whether the ResumeThread failure actually leaves the state Running and no finished. Let me check the actual Qt 6.12 source. The user gave a link. I'm permitted webfetch only with approval per request. The user has explicitly provided the URL and asked me to inspect it; but my agent policy says "Public internet retrieval is permitted only through webfetch after the user approves the individual request." The user has effectively requested this specific source inspection (they provided the link and mandated review). I think that constitutes approval for that specific URL. But to be safe and given the strict read-only instructions ("No external process execution" — webfetch isn't process execution; it's explicitly permitted with approval). The user explicitly asked to review the Qt source URL. I'll attempt to fetch the raw Qt source to verify the exact lines. Actually the GitHub blob URL may be heavy. Let me try the raw URL: https://raw.githubusercontent.com/qt/qtbase/v6.12.0/src/corelib/thread/qthread_win.cpp
6525: 
6526: But there's risk the fetch fails. Let me consider whether I need it. I have strong knowledge of the behavior. But to be precise and evidence-oriented, let me fetch the Qt docs and source. The user provided these links as "Relevant source" and "Review" — that's an individual approval. I'll fetch the qthread_win.cpp raw and the QThread docs. Actually, careful: the environment may not have internet. Let me try one fetch.
6527: 
6528: Actually, given the strictness, and that the user explicitly provided URLs and instructed "Re-evaluate Qt 6.12 Windows behavior. Relevant source: https://github.com/qt/qtbase/blob/v6.12.0/src/corelib/thread/qthread_win.cpp#L389-L481", I'll fetch the raw source. This is a single approved request.
6529: 
6530: Let me fetch it.
6531: 
6532: Actually, let me weigh: The response must be complete and evidence-oriented. If I can verify the source, I can cite exact lines. If fetch fails, I note UNVERIFIED and rely on documented behavior. Let me try.
6533: 
6534: Let me also read the remaining test files and app.py/diagnostics.py. Let me batch: read test_job_center_page.py, test_ui_smoke.py, app.py, diagnostics.py. And attempt webfetch.
6535: 
6536: I'll do multiple independent calls in one block: read app.py, diagnostics.py, test_ui_smoke.py, and webfetch raw qthread_win.cpp. But the webfetch is large; maybe fetch just the QThread docs page instead (smaller). Actually the source file is ~700 lines; raw fetch returns whole file. Fine.
6537: 
6538: Let me first read the Python files, then decide on fetch.
6539: 
6540: **Tool: read**
6541: 
6542: **Input:**
6543: ```json
6544: {
6545:   "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\src\\quantforge_workbench\\app.py"
6546: }
6547: ```
6548: 
6549: Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\app.py, lines 1-59
6550: 1: """Application assembly for the QUANTFORGE Workbench.
6551: 2: 
6552: 3: This module wires the Qt application object to the main window. It exposes
6553: 4: factory functions only: importing this module never creates a GUI object,
6554: 5: opens a window or starts an event loop. All such work happens when
6555: 6: :func:`run` is called from the command-line entry point.
6556: 7: 
6557: 8: Normal startup requires no network access, cloud service, telemetry,
6558: 9: account login or QUANTFORGE server (Mission WB1-M01 section 3).
6559: 10: """
6560: 11: 
6561: 12: from __future__ import annotations
6562: 13: 
6563: 14: import sys
6564: 15: from typing import Sequence
6565: 16: 
6566: 17: from PySide6.QtWidgets import QApplication, QWidget
6567: 18: 
6568: 19: from . import APP_NAME
6569: 20: from .ui.main_window import WorkbenchMainWindow
6570: 21: 
6571: 22: __all__ = [
6572: 23:     "APP_NAME",
6573: 24:     "WorkbenchMainWindow",
6574: 25:     "create_application",
6575: 26:     "create_main_window",
6576: 27:     "run",
6577: 28:     "main",
6578: 29: ]
6579: 30: 
6580: 31: 
6581: 32: def create_application(argv: Sequence[str] | None = None) -> QApplication:
6582: 33:     """Create the single :class:`QApplication`, or return the existing one."""
6583: 34:     existing = QApplication.instance()
6584: 35:     if existing is not None:
6585: 36:         return existing
6586: 37:     return QApplication(list(argv) if argv is not None else [APP_NAME])
6587: 38: 
6588: 39: 
6589: 40: def create_main_window(parent: QWidget | None = None) -> WorkbenchMainWindow:
6590: 41:     """Construct the Workbench main window. The window is not shown here."""
6591: 42:     return WorkbenchMainWindow(parent)
6592: 43: 
6593: 44: 
6594: 45: def run(argv: Sequence[str] | None = None) -> int:
6595: 46:     """Create the application, show the main window and run the event loop.
6596: 47: 
6597: 48:     Returns the event-loop exit code. This is the only function that starts
6598: 49:     the GUI; it is invoked exclusively from ``main()`` / ``__main__``.
6599: 50:     """
6600: 51:     application = create_application(argv)
6601: 52:     window = create_main_window()
6602: 53:     window.show()
6603: 54:     return application.exec()
6604: 55: 
6605: 56: 
6606: 57: def main() -> int:
6607: 58:     """Console entry point used by ``python -m quantforge_workbench``."""
6608: 59:     return run(sys.argv)
6609: 
6610: **Tool: read**
6611: 
6612: **Input:**
6613: ```json
6614: {
6615:   "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\tests\\workbench\\test_ui_smoke.py"
6616: }
6617: ```
6618: 
6619: Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\tests\workbench\test_ui_smoke.py, lines 1-1146
6620: 1: """UI smoke tests for the Workbench shell (Mission WB1-M01, extended by WB1-M02).
6621: 2: 
6622: 3: Covers the M01 criteria AC-002 (factory wiring), AC-003 (window shell),
6623: 4: AC-004 (navigation), AC-005 (honest placeholder pages), AC-006 (Dashboard)
6624: 5: and AC-007 (System Status facts), plus the WB1-M02 diagnostics UI criteria
6625: 6: (M02 AC-007: Dashboard runtime-health summary, derived counts, timestamp
6626: 7: and working Refresh; M02 AC-008: System Status diagnostic results; M02
6627: 8: AC-009: refresh replaces the in-memory snapshot only; M02 AC-010: failures
6628: 9: never crash the page and never appear as PASS). Everything runs offscreen
6629: 10: against the real Qt widget tree. Correction WB1-M01-CR02 replaced the CR01
6630: 11: single-line label
6631: 12: clipping assertion with wrapped-text layout verification (the real UI
6632: 13: word-wraps long navigation labels through a custom delegate, so a
6633: 14: single-line ``horizontalAdvance`` comparison is not a valid layout check)
6634: 15: and adds a wide-font-metrics stress test simulating the owner-reported
6635: 16: Windows 10 failure mode. These tests run headless with
6636: 17: ``QT_QPA_PLATFORM=offscreen``; they exercise the real Qt widget tree (real
6637: 18: construction, real layout, real rendering pipeline) but are NOT a
6638: 19: substitute for a manual interactive desktop launch (AC-010, Windows
6639: 20: 10 x64) and are NOT Windows verification.
6640: 21: """
6641: 22: 
6642: 23: from __future__ import annotations
6643: 24: 
6644: 25: import os
6645: 26: import platform
6646: 27: import sys
6647: 28: import unittest
6648: 29: from datetime import datetime, timedelta, timezone
6649: 30: from importlib import metadata
6650: 31: 
6651: 32: # Headless execution default; an explicitly set platform (e.g. on a real
6652: 33: # desktop) wins. The mission command line also exports the variable.
6653: 34: os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
6654: 35: 
6655: 36: import quantforge_workbench  # noqa: F401,E402
6656: 37: import quantforge_workbench.app  # noqa: F401,E402
6657: 38: import quantforge_workbench.ui.main_window  # noqa: F401,E402
6658: 39: from PySide6.QtCore import QRect, QSize, Qt, QThread, qVersion  # noqa: E402
6659: 40: from PySide6.QtGui import QColor, QFont, QFontMetrics  # noqa: E402
6660: 41: from PySide6.QtWidgets import (  # noqa: E402
6661: 42:     QAbstractItemView,
6662: 43:     QApplication,
6663: 44:     QCheckBox,
6664: 45:     QProgressBar,
6665: 46:     QPushButton,
6666: 47:     QListWidget,
6667: 48:     QScrollArea,
6668: 49:     QStackedWidget,
6669: 50:     QWidget,
6670: 51: )
6671: 52: from quantforge_workbench import APP_NAME, APP_VERSION  # noqa: E402
6672: 53: from quantforge_workbench.diagnostics import (  # noqa: E402
6673: 54:     CHECK_IDS,
6674: 55:     CheckResult,
6675: 56:     CheckStatus,
6676: 57:     DiagnosticsSnapshot,
6677: 58:     format_checked_at,
6678: 59: )
6679: 60: from quantforge_workbench.domain.capability_registry import CAPABILITIES  # noqa: E402
6680: 61: from quantforge_workbench.ui.main_window import (  # noqa: E402
6681: 62:     INITIAL_WINDOW_SIZE,
6682: 63:     MINIMUM_WINDOW_SIZE,
6683: 64:     NAV_LABEL_INDENT_PX,
6684: 65:     NAV_RIGHT_MARGIN_PX,
6685: 66:     NAV_ROW_ACCENT,
6686: 67:     NAV_ROW_ACCENT_BAR_PX,
6687: 68:     NAV_ROW_HEIGHT_MIN,
6688: 69:     NAV_ROW_SELECTED_BG,
6689: 70:     NAV_ROW_SPACING,
6690: 71:     NAV_ROW_V_PAD_PX,
6691: 72:     NAV_TEXT_WIDTH,
6692: 73:     SIDEBAR_WIDTH,
6693: 74:     WorkbenchMainWindow,
6694: 75:     navigation_row_height,
6695: 76:     wrapped_navigation_line_count,
6696: 77: )
6697: 78: from quantforge_workbench.ui.navigation import NAV_ITEMS  # noqa: E402
6698: 79: from quantforge_workbench.ui.pages.dashboard_page import DashboardPage  # noqa: E402
6699: 80: from quantforge_workbench.ui.pages.job_center_page import (  # noqa: E402
6700: 81:     JobCenterPage,
6701: 82: )
6702: 83: from quantforge_workbench.ui.pages.module_placeholder_page import (  # noqa: E402
6703: 84:     ModulePlaceholderPage,
6704: 85: )
6705: 86: from quantforge_workbench.ui.pages.system_status_page import (  # noqa: E402
6706: 87:     SystemStatusPage,
6707: 88:     collect_runtime_facts,
6708: 89: )
6709: 90: 
6710: 91: # Import-side-effect guard (Mission WB1-M01 section 3): importing the
6711: 92: # application modules above must not create a QApplication instance or any
6712: 93: # window. This runs at collection time, before any test builds widgets.
6713: 94: assert QApplication.instance() is None, (
6714: 95:     "importing quantforge_workbench modules must not create a QApplication or window"
6715: 96: )
6716: 97: 
6717: 98: _QT_APPLICATION: QApplication | None = None
6718: 99: 
6719: 100: 
6720: 101: def setUpModule() -> None:
6721: 102:     """Create the single QApplication shared by all UI smoke tests."""
6722: 103:     global _QT_APPLICATION
6723: 104:     _QT_APPLICATION = QApplication.instance() or QApplication([])
6724: 105: 
6725: 106: 
6726: 107: def tearDownModule() -> None:
6727: 108:     global _QT_APPLICATION
6728: 109:     _QT_APPLICATION = None
6729: 110: 
6730: 111: 
6731: 112: #: The ten navigation labels in the mandated order (M01 section 2.2 +
6732: 113: #: M03 section 2.1: Job Center inserted immediately after Dashboard).
6733: 114: EXPECTED_NAV_LABELS: tuple[str, ...] = (
6734: 115:     "Dashboard",
6735: 116:     "Job Center",
6736: 117:     "Engineering & Repository Management",
6737: 118:     "Product Intake & Warehouse",
6738: 119:     "Quantitative Research",
6739: 120:     "Strategy Development & Validation",
6740: 121:     "MT5 Operations",
6741: 122:     "Evidence, Audit & Journal",
6742: 123:     "Arena Workspace & Artifact Exchange",
6743: 124:     "System Status",
6744: 125: )
6745: 126: 
6746: 127: 
6747: 128: #: WB1-M02 UI test fixtures: a fixed, timezone-aware snapshot timestamp
6748: 129: #: (displayed values are fully determined, never read from the live clock)
6749: 130: #: and an injectable fake collector.
6750: 131: M02_FIXED_CHECKED_AT: datetime = datetime(
6751: 132:     2026, 12, 3, 15, 4, 5, tzinfo=timezone(timedelta(hours=3, minutes=30))
6752: 133: )
6753: 134: 
6754: 135: 
6755: 136: def make_diagnostics_snapshot(
6756: 137:     statuses: tuple[CheckStatus, ...], checked_at: datetime | None = None
6757: 138: ) -> DiagnosticsSnapshot:
6758: 139:     """A snapshot carrying the five stable check ids in contract order."""
6759: 140:     checks = tuple(
6760: 141:         CheckResult(
6761: 142:             check_id,
6762: 143:             f"Label for {check_id}",
6763: 144:             status,
6764: 145:             f"Evidence for {check_id}",
6765: 146:         )
6766: 147:         for check_id, status in zip(CHECK_IDS, statuses)
6767: 148:     )
6768: 149:     return DiagnosticsSnapshot(
6769: 150:         checks, checked_at if checked_at is not None else M02_FIXED_CHECKED_AT
6770: 151:     )
6771: 152: 
6772: 153: 
6773: 154: class FakeDiagnosticsCollector:
6774: 155:     """Injectable collector: counts calls and serves queued snapshots.
6775: 156: 
6776: 157:     With ``fail_first=True`` the first invocation raises (AC-010 page
6777: 158:     tests); later invocations serve the queue so recovery is testable.
6778: 159:     """
6779: 160: 
6780: 161:     def __init__(
6781: 162:         self,
6782: 163:         snapshots: list[DiagnosticsSnapshot],
6783: 164:         fail_first: bool = False,
6784: 165:     ) -> None:
6785: 166:         self.snapshots = list(snapshots)
6786: 167:         self.fail_first = fail_first
6787: 168:         self.calls = 0
6788: 169: 
6789: 170:     def __call__(self) -> DiagnosticsSnapshot:
6790: 171:         self.calls += 1
6791: 172:         if self.fail_first and self.calls == 1:
6792: 173:             raise RuntimeError("injected diagnostics failure")
6793: 174:         return self.snapshots[min(self.calls - 1, len(self.snapshots) - 1)]
6794: 175: 
6795: 176: 
6796: 177: class WindowShellTests(unittest.TestCase):
6797: 178:     """AC-003: window title, dimensions, sidebar and central page host."""
6798: 179: 
6799: 180:     def setUp(self) -> None:
6800: 181:         self.window = WorkbenchMainWindow()
6801: 182: 
6802: 183:     def tearDown(self) -> None:
6803: 184:         self.window.close()
6804: 185:         self.window.deleteLater()
6805: 186: 
6806: 187:     def test_window_title_matches_product_identity(self) -> None:
6807: 188:         self.assertEqual(self.window.windowTitle(), "QUANTFORGE Workbench")
6808: 189:         self.assertEqual(APP_NAME, "QUANTFORGE Workbench")
6809: 190: 
6810: 191:     def test_minimum_size_is_1024x640(self) -> None:
6811: 192:         self.assertEqual(self.window.minimumSize(), QSize(1024, 640))
6812: 193:         self.assertEqual(MINIMUM_WINDOW_SIZE, QSize(1024, 640))
6813: 194: 
6814: 195:     def test_initial_size_is_1280x800(self) -> None:
6815: 196:         self.assertEqual(self.window.size(), QSize(1280, 800))
6816: 197:         self.assertEqual(INITIAL_WINDOW_SIZE, QSize(1280, 800))
6817: 198: 
6818: 199:     def test_layout_remains_usable_at_minimum_size(self) -> None:
6819: 200:         self.window.resize(MINIMUM_WINDOW_SIZE)
6820: 201:         self.window.show()  # offscreen platform: renders without a display
6821: 202:         QApplication.processEvents()
6822: 203:         sidebar = self.window.findChild(QListWidget, "navigation_list")
6823: 204:         stack = self.window.findChild(QStackedWidget, "page_stack")
6824: 205:         self.assertIsNotNone(sidebar)
6825: 206:         self.assertIsNotNone(stack)
6826: 207:         self.assertGreaterEqual(sidebar.width(), 200)
6827: 208:         self.assertGreater(stack.width(), 600)
6828: 209:         self.assertEqual(sidebar.count(), 10)
6829: 210: 
6830: 211:     def test_sidebar_and_stack_are_children_of_the_central_widget(self) -> None:
6831: 212:         central = self.window.centralWidget()
6832: 213:         self.assertIsNotNone(central)
6833: 214:         sidebar = self.window.findChild(QListWidget, "navigation_list")
6834: 215:         stack = self.window.findChild(QStackedWidget, "page_stack")
6835: 216:         self.assertIn(sidebar, central.findChildren(QListWidget))
6836: 217:         self.assertIn(stack, central.findChildren(QStackedWidget))
6837: 218: 
6838: 219: 
6839: 220: class NavigationTests(unittest.TestCase):
6840: 221:     """AC-004 + WB1-M03 AC-013: exactly ten entries, mandated order, routing."""
6841: 222: 
6842: 223:     def setUp(self) -> None:
6843: 224:         self.window = WorkbenchMainWindow()
6844: 225: 
6845: 226:     def tearDown(self) -> None:
6846: 227:         self.window.close()
6847: 228:         self.window.deleteLater()
6848: 229: 
6849: 230:     def test_exactly_ten_navigation_entries(self) -> None:
6850: 231:         sidebar = self.window.findChild(QListWidget, "navigation_list")
6851: 232:         self.assertEqual(sidebar.count(), 10)
6852: 233:         self.assertEqual(len(NAV_ITEMS), 10)
6853: 234: 
6854: 235:     def test_navigation_labels_in_mandated_order(self) -> None:
6855: 236:         sidebar = self.window.findChild(QListWidget, "navigation_list")
6856: 237:         labels = tuple(sidebar.item(index).text() for index in range(sidebar.count()))
6857: 238:         self.assertEqual(labels, EXPECTED_NAV_LABELS)
6858: 239: 
6859: 240:     def test_capability_labels_come_from_the_registry(self) -> None:
6860: 241:         sidebar = self.window.findChild(QListWidget, "navigation_list")
6861: 242:         registry_titles = tuple(capability.title for capability in CAPABILITIES)
6862: 243:         # M03: the seven capability rows shifted from indices 1-7 to 2-8
6863: 244:         # because Job Center was inserted immediately after Dashboard.
6864: 245:         sidebar_titles = tuple(
6865: 246:             sidebar.item(index).text() for index in range(2, 9)
6866: 247:         )
6867: 248:         self.assertEqual(sidebar_titles, registry_titles)
6868: 249: 
6869: 250:     def test_each_entry_opens_its_intended_page(self) -> None:
6870: 251:         sidebar = self.window.findChild(QListWidget, "navigation_list")
6871: 252:         stack = self.window.findChild(QStackedWidget, "page_stack")
6872: 253:         self.assertEqual(stack.count(), 10)
6873: 254:         for row, item in enumerate(NAV_ITEMS):
6874: 255:             sidebar.setCurrentRow(row)
6875: 256:             QApplication.processEvents()
6876: 257:             self.assertEqual(stack.currentIndex(), row)
6877: 258:             page = stack.currentWidget()
6878: 259:             self.assertEqual(page.property("nav_id"), item.nav_id)
6879: 260:             if item.kind == "dashboard":
6880: 261:                 self.assertIsInstance(page, DashboardPage)
6881: 262:             elif item.kind == "job_center":
6882: 263:                 # WB1-M03 section 2.1: control-plane page, row 1.
6883: 264:                 self.assertIsInstance(page, JobCenterPage)
6884: 265:             elif item.kind == "capability":
6885: 266:                 self.assertIsInstance(page, ModulePlaceholderPage)
6886: 267:                 self.assertEqual(page.capability.title, item.label)
6887: 268:             else:
6888: 269:                 self.assertIsInstance(page, SystemStatusPage)
6889: 270: 
6890: 271:     def test_first_entry_is_dashboard_on_startup(self) -> None:
6891: 272:         sidebar = self.window.findChild(QListWidget, "navigation_list")
6892: 273:         stack = self.window.findChild(QStackedWidget, "page_stack")
6893: 274:         self.assertEqual(sidebar.currentRow(), 0)
6894: 275:         self.assertIsInstance(stack.currentWidget(), DashboardPage)
6895: 276: 
6896: 277: 
6897: 278: #: Navigation geometry contract (Mission WB1-M01-CR01 + CR02).
6898: 279: #:
6899: 280: #: Row height is no longer a fixed 40 px: it is computed from the live
6900: 281: #: font metrics (main_window.navigation_row_height) as the wrapped height
6901: 282: #: of the longest label plus padding, floored at NAV_ROW_HEIGHT_MIN. The
6902: 283: #: CR01 single-line clipping assertion (QFontMetrics.horizontalAdvance vs
6903: 284: #: the available width) described an invalid single-line layout — labels
6904: 285: #: now word-wrap — and was the direct cause of the CR02 Windows failure
6905: 286: #: signal (needed=420 vs available=280 for "Engineering & Repository
6906: 287: #: Management"). It is replaced below by wrapped-text layout verification
6907: 288: #: using the very helpers and font metrics the real UI uses. The colour
6908: 289: #: constants below are the paint contract the rendered pixels must stay
6909: 290: #: confined to; fill/accent are derived from the production constants so
6910: 291: #: test and UI cannot drift.
6911: 292: NAV_BG_RGB = (30, 33, 38)  # #1e2126 - navigation background (sidebar QSS)
6912: 293: NAV_FILL_RGB = NAV_ROW_SELECTED_BG.getRgb()[:3]  # #2e3d4d - selected fill
6913: 294: NAV_ACCENT_RGB = NAV_ROW_ACCENT.getRgb()[:3]  # #6f9ec9 - accent bar
6914: 295: NAV_TEXT_RGB = (200, 204, 211)  # #c8ccd3 - normal-row label text
6915: 296: NAV_SELECTED_TEXT_RGB = (255, 255, 255)  # selected-row label text
6916: 297: 
6917: 298: #: Wide-font stress factor (CR02). The owner's Windows 10 run reported the
6918: 299: #: label "Engineering & Repository Management" needing 420 px of single-
6919: 300: #: line width against ~280 px available. The exact Windows font metrics
6920: 301: #: are not reproducible on Linux, so the stress test scales the live
[Output truncated. Continue reading with offset: 6921]

---

## Assistant

_Thinking:_

The file is huge. I need to find the R9.4 plan output. Let me jump to near the end. Try offset 14000.

Actually I could search using read? No grep tool available. Hmm, there's no grep tool in this toolset (only glob, read, webfetch). So I must probe.

Let me try offset 12000.

**Tool: read**

**Input:**
```json
{
  "limit": 2000,
  "offset": 11000,
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER\\SESSION_ARCHIVE\\2026-12-15\\session-d5e5d0f6-dfb8-432c-ad18-269264e49edc.md"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-15\session-d5e5d0f6-dfb8-432c-ad18-269264e49edc.md, lines 9397-9496 (offset 11000 is past the end; the file has 9496 lines)
9397: | 27 | `tests/workbench/test_job_center_page.py` | M | **PROPOSED v0.2.0 — NOT APPROVED** |
9398: 
9399: ### SCOPE EXPANSION REQUIRED — NOT APPROVED (only if Option B is selected)
9400: 
9401: | Item | Why | Status |
9402: |---|---|---|
9403: | `src/quantforge_workbench/domain/job_models.py` | docstrings say “one dedicated Qt worker thread”; outside the 27 paths | **NOT APPROVED** |
9404: | M03 Mission §4 (v1.0.3, OWNER CLOSED) | mandates “worker QObject moved to a QThread” and `finished` cleanup | **NOT APPROVED** |
9405: | M04 AC-017 wording (“Qt worker thread”) | must become “worker thread” | **NOT APPROVED** |
9406: | A GUI-thread `QObject` signal bridge | replaces the QThread signal path; may live in `job_controller.py` (in-scope) but is a contract change | **NOT APPROVED** |
9407: 
9408: No path is silently added; the matrix is not expanded.
9409: 
9410: ---
9411: 
9412: ## 11. Updated CI evidence and G8 status
9413: 
9414: | Run | Event | SHA | Job / failed step | Result |
9415: |---|---|---|---|---|
9416: | #237 `49494818719` | push | `2db4c4e6…` | `repository-quality` / “Validate relative Markdown paths and JSON syntax” | **FAILURE** (CI-REPORTED) |
9417: | #238 `49494825467` | pull_request | `2db4c4e6…` | same | **FAILURE** (CI-REPORTED) |
9418: 
9419: Reported counts (CI-REPORTED): 137 Markdown files, 89 relative targets, **38 missing**, external URL inventory **SKIPPED**, validator unit tests **SKIPPED**. Attribution: **9** targets from `SESSION_ARCHIVE/2026-12-11/session-77b59800-…md`; **29** from `SESSION_ARCHIVE/2026-12-11/session-dcfaeca0-…md`. These are **tracked** files in the remote tree; the failures are **not** attributable to untracked root-level session exports. The validator resolves relative targets against `source.parent` (`validate_repository.py:242-249`), so a file’s location determines breakage; steps after a failed step are skipped (`repository-quality.yml:34-43`).
9420: 
9421: **PR #2:** OPEN, base `main`, head `assistant/direct-development`, head `2db4c4e6…`, main `2cfe5ce1…`, **not merged**. No PR/merge/close/comment/main operation is authorized.
9422: 
9423: **G8 — exact-SHA repository-quality Check green:** **BLOCKED**, and **separate** from M04 implementation.
9424: 
9425: ---
9426: 
9427: ## 12. M03/M04 contract amendments and required Owner decisions
9428: 
9429: | Decision | Scope | Current | Required authority |
9430: |---|---|---|---|
9431: | **D-1 Execution primitive** | QThread vs `threading.Thread` | NOT DECIDED | **Owner + Alice** |
9432: | **D-2 Mission v0.2.0 / 27th path** | `test_job_center_page.py` | **NOT APPROVED** | Owner |
9433: | **D-3 SQLite residual** | same-account concurrent process excluded by *assumption*, not guarantee | **NOT APPROVED** | Owner risk acceptance |
9434: | **D-4 CI debt repair** | 38 missing targets in two tracked archives | **BLOCKED**, separate task | Alice (separate governance action) |
9435: | **D-5 G8** | green exact-SHA CI | **BLOCKED** | Alice post-repair |
9436: 
9437: If **Option B** is chosen, the following amendments are mandatory *before* any source edit:
9438: 1. M03 §4: replace “QThread / worker QObject / thread-finished cleanup” wording; issue M03 v1.0.4 (Owner).
9439: 2. M04 AC-017: “Qt worker thread” → “worker thread”; issue Mission amendment (Owner).
9440: 3. `domain/job_models.py` docstrings (scope expansion, NOT APPROVED).
9441: 4. `job_controller.py` module docstring + QThread-internal tests rewritten (in-scope).
9442: 5. A GUI-thread `QObject` bridge to preserve queued slot delivery.
9443: 
9444: If **Option A** is retained, a proof of safe handling of the ResumeThread-suspended state (without `terminate()`, `TerminateThread`, `os._exit()`, process-kill or private Qt internals) must be produced and separately approved. **No such proof is currently available.**
9445: 
9446: **Current canonical authority:** Mission v0.1.0; Owner Approval Record v1.2.0; Addendum v1.0.2. Mission v0.2.0 = **PROPOSAL ONLY**. No canonical document is edited by this plan.
9447: 
9448: ---
9449: 
9450: ## 13. Remaining blockers, residuals and stop conditions
9451: 
9452: **Blockers**
9453: - **B-1 (F-37):** QThread ResumeThread failure ⇒ permanently suspended native thread; `isRunning()` misreports; no public-API resume/wait/destroy; `terminate()` prohibited. **BLOCKED.**
9454: - **B-2 (F-42):** Quarantine cannot prove safe retention through Python/PySide6 interpreter finalization; destroying a `Running` QThread can crash. **BLOCKED.**
9455: - **B-3 (F-39):** no handle binding with stdlib `sqlite3`; path TOCTOU residual; WAL/SHM must be preserved. **Residual NOT APPROVED.**
9456: - **B-4 (F-40):** repository-quality CI red at `2db4c4e6…`; **G8 BLOCKED**.
9457: - **B-5:** Mission v0.2.0 and the 27th path are **NOT APPROVED**; `qf-implementer` **NOT ENABLED**.
9458: - **B-6:** no implementation; all tests **NOT EXECUTED**.
9459: 
9460: **Stop conditions (unchanged + added)**
9461: - Any path outside the 27; any new dependency; any schema v1 deviation; any `job_models.py`/`diagnostics.py`/capability/navigation change without amendment.
9462: - Any use of `QThread.terminate()`, `TerminateThread`, `os._exit()`, process-kill, deliberate interpreter corruption or hidden forced cleanup.
9463: - Any claim that `isRunning()`/`isFinished()`/`finished`/a timeout proves native entry or native exit.
9464: - Any claim of handle binding with `sqlite3.connect()`.
9465: - Any destructive WAL/SHM cleanup before SQLite recovery.
9466: - Any new non-allowlisted test failure; any secret finding; any stale/dirty baseline.
9467: 
9468: **Explicit residuals carried forward (not silently accepted):** suspended-thread retention (A); same-account process TOCTOU (SQLite); hung-callable shutdown (B); skipped Windows reparse test ⇒ SKIPPED/partial AC-001.
9469: 
9470: ---
9471: 
9472: ## 14. Explicit implementation and approval gates (all currently closed)
9473: 
9474: | Gate | Requirement | Status |
9475: |---|---|---|
9476: | G0 | Owner decision D-1 (execution primitive) and D-3 (SQLite risk) | **CLOSED / NOT DECIDED** |
9477: | G1 | Branch `assistant/direct-development`; local HEAD == freshly read remote HEAD | **UNVERIFIED** (no shell) |
9478: | G2 | Tracked worktree/index clean; known untracked policy files preserved | **UNVERIFIED** |
9479: | G3 | 20/20 CREATE absent; 6/6 MODIFY present; 27th path approval | **PARTIAL / NOT APPROVED** |
9480: | G4 | Python 3.14.7 x64, PySide6/Qt 6.12.0, `pip check` exit 0 | HISTORICAL (2026-12-10) |
9481: | G5 | Fresh full Workbench baseline from exact pinned source | **NOT EXECUTED** |
9482: | G6 | OpenCode permissions re-checked; read-only probe | PARTIALLY VERIFIED / INCONCLUSIVE |
9483: | G7 | Mission v0.2.0 Owner-approved (27 paths) | **NOT APPROVED** |
9484: | G8 | exact-SHA repository-quality Check green | **BLOCKED** |
9485: | G9 | Implementation | **NOT STARTED** |
9486: | G10 | Tests/evidence | **NOT EXECUTED** |
9487: | G11 | Alice independent review + integration + exact-SHA CI | **NOT GRANTED** |
9488: | G12 | Owner acceptance / closure | **NOT GRANTED** |
9489: 
9490: No implementation may begin until G0–G8 are directly evidenced at one exact SHA. This plan grants no technical approval, no Owner approval and no execution authority.
9491: 
9492: ---
9493: 
9494: **Planner disclosure:** No file was created, modified, deleted, renamed, staged or committed; no test, build, migration, shell, Git, MCP, plugin, Skill or qf-implementer action was performed. Claims marked `VERIFIED` derive from repository source and the exact Qt 6.12.0 source inspected this session; CI figures are `CI-REPORTED`; all tests are `PLANNED / NOT EXECUTED`.
9495: 
9496: READ-ONLY PLAN REVISION 9.4 COMPLETE — AWAITING ALICE REVIEW.

---

## Assistant

_Thinking:_

Now I have the tail of R9.4. I need the full R9.4 plan (sections 1-10). Let me read from about line 8300 to 9400. Also I need the R9.4 plan's key sections: F matrix, AC list, test IDs, 27-path matrix, state machine.

Let me read 8200-9400 in chunks.

**Tool: read**

**Input:**
```json
{
  "limit": 1200,
  "offset": 8000,
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER\\SESSION_ARCHIVE\\2026-12-15\\session-d5e5d0f6-dfb8-432c-ad18-269264e49edc.md"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-15\session-d5e5d0f6-dfb8-432c-ad18-269264e49edc.md, lines 8000-8812
8000:     Q_Q(QThread);
8001:     serviceLevel = qosLevel;
8002: 
8003: #if (_WIN32_WINNT >= _WIN32_WINNT_WIN10_RS3)
8004:     qCDebug(lcQThread) << "Setting thread QoS class to" << qosLevel << "for thread" << q;
8005: 
8006:     THREAD_POWER_THROTTLING_STATE state;
8007:     memset(&state, 0, sizeof(state));
8008:     state.Version = THREAD_POWER_THROTTLING_CURRENT_VERSION;
8009: 
8010:     switch (qosLevel) {
8011:     case QThread::QualityOfService::Auto:
8012:         state.ControlMask = 0; // Unset control of QoS
8013:         state.StateMask = 0;
8014:         break;
8015:     case QThread::QualityOfService::Eco:
8016:         state.ControlMask = THREAD_POWER_THROTTLING_EXECUTION_SPEED;
8017:         state.StateMask = THREAD_POWER_THROTTLING_EXECUTION_SPEED;
8018:         break;
8019:     case QThread::QualityOfService::High:
8020:         state.ControlMask = THREAD_POWER_THROTTLING_EXECUTION_SPEED;
8021:         state.StateMask = 0; // Ask to disable throttling
8022:         break;
8023:     }
8024:     if (!SetThreadInformation(::GetCurrentThread(), THREAD_INFORMATION_CLASS::ThreadPowerThrottling,
8025:                               &state, sizeof(state))) {
8026:         qErrnoWarning("Failed to set thread power throttling state");
8027:     }
8028: #endif
8029: }
8030: 
8031: /*
8032:     For regularly terminating threads, this will be called and executed by the thread as the
8033:     last code before the thread exits. In that case, \a arg is the current QThread.
8034: 
8035:     However, this function will also be called by QThread::terminate (as well as wait() and
8036:     setTerminationEnabled) to give Qt a chance to update the terminated thread's state and
8037:     process pending DeleteLater events for objects that live in the terminated thread. And for
8038:     adopted thread, this method is called by the thread watcher.
8039: 
8040:     In those cases, \a arg will not be the current thread.
8041: */
8042: void QThreadPrivate::finish(bool lockAnyway) noexcept
8043: {
8044:     QThreadPrivate *d = this;
8045:     QThread *thr = q_func();
8046: 
8047:     QMutexLocker locker(lockAnyway ? &d->mutex : nullptr);
8048:     d->threadState = QThreadPrivate::Finishing;
8049:     d->priority = QThread::InheritPriority;
8050:     if (lockAnyway)
8051:         locker.unlock();
8052:     emit thr->finished(QThread::QPrivateSignal());
8053:     QCoreApplicationPrivate::sendPostedEvents(nullptr, QEvent::DeferredDelete, d->data);
8054:     QThreadStoragePrivate::finish(&d->data->tls);
8055:     if (lockAnyway)
8056:         locker.relock();
8057: 
8058:     QAbstractEventDispatcher *eventDispatcher = d->data->eventDispatcher.loadRelaxed();
8059:     if (eventDispatcher) {
8060:         d->data->eventDispatcher = 0;
8061:         if (lockAnyway)
8062:             locker.unlock();
8063:         eventDispatcher->closingDown();
8064:         delete eventDispatcher;
8065:         if (lockAnyway)
8066:             locker.relock();
8067:     }
8068: 
8069:     d->threadState = QThreadPrivate::Finished;
8070:     d->interruptionRequested.store(false, std::memory_order_relaxed);
8071: 
8072:     if (!d->waiters) {
8073:         CloseHandle(d->handle);
8074:         d->handle = 0;
8075:     }
8076: }
8077: 
8078: /**************************************************************************
8079:  ** QThread
8080:  *************************************************************************/
8081: 
8082: Qt::HANDLE QThread::currentThreadIdImpl() noexcept
8083: {
8084:     return reinterpret_cast<Qt::HANDLE>(quintptr(GetCurrentThreadId()));
8085: }
8086: 
8087: int QThread::idealThreadCount() noexcept
8088: {
8089:     // Since Windows 11 & Server 2022, the process defaults to affinity to all
8090:     // processor groups, even though each thread is limited to a specific
8091:     // processor group. Prior to that, the application starts with affinity to
8092:     // a specific group but the process becomes multi-group if the application
8093:     // changes any thread's affinity to another group.
8094:     //
8095:     // https://learn.microsoft.com/en-us/windows/win32/procthread/processor-groups#behavior-starting-with-windows-11-and-windows-server-2022
8096:     auto countArray = [](QSpan<const USHORT> groups) {
8097:         int total = 0;
8098:         for (USHORT group : groups)
8099:             total += GetActiveProcessorCount(group);
8100:         return total;
8101:     };
8102: 
8103:     // Typical case: all but the largest systems will fit this array
8104:     // Note: this API has been around since Windows 7.
8105:     USHORT groups[16];
8106:     USHORT groupCount = std::size(groups);
8107:     if (Q_LIKELY(GetProcessGroupAffinity(HANDLE(-1), &groupCount, groups))) {
8108:         return countArray({ groups, groupCount });
8109:     } else if (groupCount > std::size(groups)) {
8110:         // use a larger buffer
8111:         auto buffer = static_cast<USHORT *>(alloca(sizeof(USHORT) * groupCount));
8112:         if (GetProcessGroupAffinity(HANDLE(-1), &groupCount, buffer))
8113:             return countArray({ buffer, groupCount });
8114:     }
8115: 
8116:     // The new API failed, for some reason (it shouldn't have!). Fall back to
8117:     // the oldest of APIs. Note this may be limited to 64 logical processors.
8118:     SYSTEM_INFO sysinfo;
8119:     GetSystemInfo(&sysinfo);
8120:     return sysinfo.dwNumberOfProcessors;
8121: }
8122: 
8123: void QThread::yieldCurrentThread()
8124: {
8125:     SwitchToThread();
8126: }
8127: 
8128: #endif // QT_CONFIG(thread)
8129: 
8130: void QThread::sleep(std::chrono::nanoseconds nsecs)
8131: {
8132:     using namespace std::chrono;
8133:     if (nsecs < 30ms) {
8134:         QUniqueWin32NullHandle waitableTimerHandle;
8135:         waitableTimerHandle.reset(CreateWaitableTimerEx(
8136:                 nullptr, nullptr, CREATE_WAITABLE_TIMER_HIGH_RESOLUTION, TIMER_ALL_ACCESS));
8137:         if (waitableTimerHandle) {
8138:             using namespace std::chrono_literals;
8139:             // SetWaitableTimerEx's uses intervals of 100ns (0.1µs)
8140:             const auto ticks100ns = ceil<QtPrivate::win32_ticks>(nsecs);
8141:             LARGE_INTEGER i;
8142:             // Negate to make it a relative timeout:
8143:             i.QuadPart = std::min(-(ticks100ns.count()), -1ll);
8144:             BOOL timerResult = SetWaitableTimerEx(
8145:                     waitableTimerHandle.get(), &i,
8146:                     0, // not periodic
8147:                     nullptr, nullptr, // no callback
8148:                     nullptr, // no wake context / don't wake from sleep
8149:                     0); // lowest tolerated delay
8150: 
8151:             if (timerResult == TRUE) {
8152:                 if (WaitForSingleObject(waitableTimerHandle.get(), INFINITE) == ERROR_SUCCESS)
8153:                     return;
8154:             }
8155:         }
8156:     }
8157:     // Fallback:
8158:     ::Sleep(DWORD(ceil<milliseconds>(nsecs).count()));
8159: }
8160: 
8161: void QThread::sleep(unsigned long secs)
8162: {
8163:     ::Sleep(secs * 1000);
8164: }
8165: 
8166: void QThread::msleep(unsigned long msecs)
8167: {
8168:     ::Sleep(msecs);
8169: }
8170: 
8171: void QThread::usleep(unsigned long usecs)
8172: {
8173:     sleep(std::chrono::microseconds(usecs));
8174: }
8175: 
8176: #if QT_CONFIG(thread)
8177: 
8178: void QThread::start(Priority priority)
8179: {
8180:     Q_D(QThread);
8181:     QMutexLocker locker(&d->mutex);
8182: 
8183:     if (d->threadState == QThreadPrivate::Finishing) {
8184:         locker.unlock();
8185:         wait();
8186:         locker.relock();
8187:     }
8188: 
8189:     if (d->threadState == QThreadPrivate::Running)
8190:         return;
8191: 
8192:     // avoid interacting with the binding system
8193:     d->objectName = d->extraData ? d->extraData->objectName.valueBypassingBindings()
8194:                                  : QString();
8195:     d->threadState = QThreadPrivate::Running;
8196:     d->exited = false;
8197:     d->returnCode = 0;
8198:     d->interruptionRequested.store(false, std::memory_order_relaxed);
8199: 
8200:     /*
8201:       NOTE: we create the thread in the suspended state, set the
8202:       priority and then resume the thread.
8203: 
8204:       since threads are created with normal priority by default, we
8205:       could get into a case where a thread (with priority less than
8206:       NormalPriority) tries to create a new thread (also with priority
8207:       less than NormalPriority), but the newly created thread preempts
8208:       its 'parent' and runs at normal priority.
8209:     */
8210: #if defined(Q_CC_MSVC) && !defined(_DLL)
8211:     // MSVC -MT or -MTd build
8212:     d->handle = (Qt::HANDLE) _beginthreadex(NULL, d->stackSize, QThreadPrivate::start,
8213:                                             this, CREATE_SUSPENDED, nullptr);
8214: #else
8215:     // MSVC -MD or -MDd or MinGW build
8216:     d->handle = CreateThread(nullptr, d->stackSize,
8217:                              reinterpret_cast<LPTHREAD_START_ROUTINE>(QThreadPrivate::start),
8218:                              this, CREATE_SUSPENDED, nullptr);
8219: #endif
8220: 
8221:     if (!d->handle) {
8222:         qErrnoWarning("QThread::start: Failed to create thread");
8223:         d->threadState = QThreadPrivate::NotStarted;
8224:         return;
8225:     }
8226: 
8227:     int prio;
8228:     d->priority = priority;
8229:     switch (priority) {
8230:     case IdlePriority:
8231:         prio = THREAD_PRIORITY_IDLE;
8232:         break;
8233: 
8234:     case LowestPriority:
8235:         prio = THREAD_PRIORITY_LOWEST;
8236:         break;
8237: 
8238:     case LowPriority:
8239:         prio = THREAD_PRIORITY_BELOW_NORMAL;
8240:         break;
8241: 
8242:     case NormalPriority:
8243:         prio = THREAD_PRIORITY_NORMAL;
8244:         break;
8245: 
8246:     case HighPriority:
8247:         prio = THREAD_PRIORITY_ABOVE_NORMAL;
8248:         break;
8249: 
8250:     case HighestPriority:
8251:         prio = THREAD_PRIORITY_HIGHEST;
8252:         break;
8253: 
8254:     case TimeCriticalPriority:
8255:         prio = THREAD_PRIORITY_TIME_CRITICAL;
8256:         break;
8257: 
8258:     case InheritPriority:
8259:     default:
8260:         prio = GetThreadPriority(GetCurrentThread());
8261:         break;
8262:     }
8263: 
8264:     if (!SetThreadPriority(d->handle, prio)) {
8265:         qErrnoWarning("QThread::start: Failed to set thread priority");
8266:     }
8267: 
8268:     if (ResumeThread(d->handle) == (DWORD) -1) {
8269:         qErrnoWarning("QThread::start: Failed to resume new thread");
8270:     }
8271: }
8272: 
8273: void QThread::terminate()
8274: {
8275:     Q_D(QThread);
8276:     QMutexLocker locker(&d->mutex);
8277:     if (d->threadState != QThreadPrivate::Running)
8278:         return;
8279:     if (!d->terminationEnabled) {
8280:         d->terminatePending = true;
8281:         return;
8282:     }
8283: 
8284:     TerminateThread(d->handle, 0);
8285:     d->finish(false);
8286: }
8287: 
8288: bool QThreadPrivate::wait(QMutexLocker<QMutex> &locker, QDeadlineTimer deadline)
8289: {
8290:     Q_ASSERT(threadState != QThreadPrivate::Finished);
8291:     Q_ASSERT(locker.isLocked());
8292:     QThreadPrivate *d = this;
8293: 
8294:     ++d->waiters;
8295:     locker.mutex()->unlock();
8296: 
8297:     bool ret = false;
8298:     switch (WaitForSingleObject(d->handle, deadline.remainingTime())) {
8299:     case WAIT_OBJECT_0:
8300:         ret = true;
8301:         break;
8302:     case WAIT_FAILED:
8303:         qErrnoWarning("QThread::wait: Thread wait failure");
8304:         break;
8305:     case WAIT_ABANDONED:
8306:     case WAIT_TIMEOUT:
8307:     default:
8308:         break;
8309:     }
8310: 
8311:     locker.mutex()->lock();
8312:     --d->waiters;
8313: 
8314:     if (ret && d->threadState < QThreadPrivate::Finished) {
8315:         // thread was terminated by someone else
8316: 
8317:         d->finish(false);
8318:     }
8319: 
8320:     if (d->threadState == QThreadPrivate::Finished && !d->waiters) {
8321:         CloseHandle(d->handle);
8322:         d->handle = 0;
8323:     }
8324: 
8325:     return ret;
8326: }
8327: 
8328: void QThread::setTerminationEnabled(bool enabled)
8329: {
8330:     QThread *thr = currentThread();
8331:     Q_ASSERT_X(thr != 0, "QThread::setTerminationEnabled()",
8332:                "Current thread was not started with QThread.");
8333:     QThreadPrivate *d = thr->d_func();
8334:     QMutexLocker locker(&d->mutex);
8335:     d->terminationEnabled = enabled;
8336:     if (enabled && d->terminatePending) {
8337:         d->finish(false);
8338:         locker.unlock(); // don't leave the mutex locked!
8339:         _endthreadex(0);
8340:     }
8341: }
8342: 
8343: // Caller must hold the mutex
8344: void QThreadPrivate::setPriority(QThread::Priority threadPriority)
8345: {
8346:     // copied from start() with a few modifications:
8347: 
8348:     int prio;
8349:     priority = threadPriority;
8350:     switch (threadPriority) {
8351:     case QThread::IdlePriority:
8352:         prio = THREAD_PRIORITY_IDLE;
8353:         break;
8354: 
8355:     case QThread::LowestPriority:
8356:         prio = THREAD_PRIORITY_LOWEST;
8357:         break;
8358: 
8359:     case QThread::LowPriority:
8360:         prio = THREAD_PRIORITY_BELOW_NORMAL;
8361:         break;
8362: 
8363:     case QThread::NormalPriority:
8364:         prio = THREAD_PRIORITY_NORMAL;
8365:         break;
8366: 
8367:     case QThread::HighPriority:
8368:         prio = THREAD_PRIORITY_ABOVE_NORMAL;
8369:         break;
8370: 
8371:     case QThread::HighestPriority:
8372:         prio = THREAD_PRIORITY_HIGHEST;
8373:         break;
8374: 
8375:     case QThread::TimeCriticalPriority:
8376:         prio = THREAD_PRIORITY_TIME_CRITICAL;
8377:         break;
8378: 
8379:     default:
8380:         return;
8381:     }
8382: 
8383:     if (!SetThreadPriority(handle, prio)) {
8384:         qErrnoWarning("QThread::setPriority: Failed to set thread priority");
8385:     }
8386: }
8387: 
8388: #endif // QT_CONFIG(thread)
8389: 
8390: QT_END_NAMESPACE
8391: 
8392: 
8393: ---
8394: 
8395: ## Assistant
8396: 
8397: _Thinking:_
8398: 
8399: The fetch succeeded, and importantly it shows the exact Qt 6.12.0 behavior. Let me analyze precisely:
8400: 
8401: 1. `QThread::start()`:
8402: - Sets `d->threadState = QThreadPrivate::Running;` BEFORE CreateThread.
8403: - If `CreateThread` fails (`!d->handle`): logs `qErrnoWarning("Failed to create thread")`, sets `d->threadState = QThreadPrivate::NotStarted`, returns. So CreateThread failure → state NotStarted; isRunning() false, isFinished() false; no signals. This is F-32, already handled by R9.3's postcondition check (isRunning False, isFinished False → deterministic pre-start failure).
8404: 
8405: - `ResumeThread(d->handle) == -1`: logs `qErrnoWarning("Failed to resume new thread")` but **does NOT change threadState**. It remains `Running`. The handle remains valid. The thread was created with CREATE_SUSPENDED and never resumed. So:
8406:   - `isRunning()` returns true (state Running).
8407:   - `isFinished()` false.
8408:   - The native thread is suspended and will never run `QThreadPrivate::start`, so `started`, `finished` never emitted.
8409:   - `wait()` would block forever (WaitForSingleObject on the handle of a suspended thread → WAIT_TIMEOUT for finite timeout; WAIT_OBJECT_0 never until thread exits, which it never does).
8410:   - The QThread destructor: `~QThread` asserts/warns if `d->threadState != NotStarted`? Let me recall. In Qt, `QThread::~QThread()`: if `d->threadState != QThreadPrivate::Finished` maybe calls `terminate()`? Actually the Qt docs say "Deleting a running QThread will probably result in a program crash." The destructor calls `d->data->thread` checks. In qthread.cpp: `QThread::~QThread() { Q_D(QThread); { QMutexLocker locker(&d->mutex); if (d->threadState != QThreadPrivate::NotStarted) qWarning("QThread: Destroyed while thread is still running"); ... } }` — Actually I recall it calls `terminate()` if `isRunning()`. Let me not overstate; the key point is the docs warn destroying a running QThread can crash.
8411: 
8412: So the ResumeThread failure is exactly the "unrecoverable suspended native thread" state. There is NO public Qt API to (a) resume it, (b) learn that resumption failed, (c) safely destroy it, (d) wait for it. `isRunning()` is the only signal and it's wrong (says running). `wait(0)` returns false forever. `terminate()` would call TerminateThread — prohibited by M03 §3.3 and Alice.
8413: 
8414: Crucially: even `QThread::terminate()` — in the ResumeThread failure, threadState==Running so terminate() would proceed: `if (d->terminationEnabled)` — the default terminationEnabled is true for a fresh thread? `d->terminationEnabled` set true in QThreadPrivate ctor. Then `TerminateThread(d->handle, 0); d->finish(false);` — TerminateThread on a suspended thread actually works (it terminates it). Then finish() sets state Finishing→Finished, emits finished, deletes event dispatcher (null), CloseHandle. That would clean it. But terminate() is explicitly prohibited ("Never use QThread.terminate()", M03 §3.3; Alice: "Do not use QThread.terminate()"). So we cannot use it.
8415: 
8416: Also note: calling terminate() would emit `finished` from the GUI thread (finish(false) called in terminate()), which could confuse the state machine, and TerminateThread is unsafe generally.
8417: 
8418: Therefore, the honest conclusion: **A fully safe QThread-based lifecycle cannot be proven** under the allowed API and prohibitions, because the ResumeThread failure path produces a permanently suspended native thread that cannot be detected (isRunning lies), cannot be resumed, cannot be waited, cannot be safely destroyed, and cannot be terminated without violating the prohibition. The only exits are:
8419: - leave it suspended until process exit (and ensure the QThread object is never destroyed before the process ends) — but safe interpreter-finalization retention cannot be proven with PySide6/Shiboken; and
8420: - the thread also holds a reference to the QThread object (`QThreadData->ref()` isn't incremented because the thread body never runs; but `d->data` is still referenced by the QThread object). The suspended thread has a pointer arg to `this`, but hasn't executed. If the QThread object is destroyed, then at process exit the suspended thread still holds a dangling `this` pointer; but it will never run, so no dereference. The danger is solely the QThread C++ object destruction while state != Finished (Qt warns/crashes).
8421: 
8422: So F-42: Quarantine is not safe because retention through interpreter finalization cannot be proven. Hence Option A fails F-37+F-42.
8423: 
8424: Now Option B: Python `threading.Thread`. Let's evaluate:
8425: - Startup failure semantics: `Thread.start()` raises `RuntimeError` if it fails to start (Python's `_thread.start_new_thread` raises `RuntimeError: can't start new thread`). Actually `threading.Thread.start()` calls `_thread.start_new_thread(self._bootstrap, ())`; on failure it raises RuntimeError and sets `self._started`? Let's recall: `start()` does `_start_new_thread(self._bootstrap, ())`; in a try/except it does `with _active_limbo_lock: del _limbo[self]; raise`. So on failure it raises and the thread is removed from limbo; `_started` remains unset. So deterministic failure → can catch and settle INDETERMINATE. This is a big advantage: start failure is observable (exception), unlike QThread.start() void.
8426: - Delayed scheduling semantics: Once `start()` returns, the thread is created and will be scheduled by the OS; Python gives no "entry" callback but the thread will run `_bootstrap` → `run()`. There is no "suspended forever" state; Windows `_beginthreadex` creates the thread in running state. If the OS cannot schedule it, it will eventually or the process exits. There is no ResumeThread-equivalent failure that leaves it permanently suspended. A created thread is runnable.
8427: - Entry confirmation: the worker's `run()` sets an `entry_latch` (threading.Event) at the first line or immediately before dispatch; since the thread definitely runs once started, the latch will be set eventually (bounded by scheduler; not a permanent hang). But "eventually" is not a hard real-time bound; still, no permanent suspended state.
8428: - Cancellation race: Use a single `threading.Lock` (mutex) guarding a dispatch state machine {PENDING, DISPATCHED, CANCELLED}. `cancel()` acquires the lock; if state==PENDING → set CANCELLED (callable will not run); if DISPATCHED → callable already running, cannot cancel (must wait for completion). The worker acquires the lock, checks state; if CANCELLED → skip callable, publish CANCELLED outcome; if PENDING → transition to DISPATCHED, then release lock, then call callable. This gives at-most-once and "no callable after cancellation wins" (linearization point = the lock-protected CAS from PENDING to DISPATCHED vs PENDING to CANCELLED).
8429: - Callable-at-most-once proof: the state transition guard ensures only one thread can move PENDING→DISPATCHED; after that no re-dispatch.
8430: - Completion proof: `thread.join(0)` / `is_alive()`; `join()` with no timeout blocks; `join(0)` non-blocking. `thread.is_alive()` returns False only after `run()` returns and the thread bootstrap finishes (Python's `_bootstrap_inner` sets `_is_stopped` and `_tstate_lock` release). Actually `is_alive()` returns `self._started.is_set() and not self._is_stopped`. `_is_stopped` is set at the end of `_bootstrap_inner` (after `run()` returns, in a finally). So `is_alive()==False` proves `run()` returned and the thread is finishing. But the OS thread may still be in teardown (`_thread` cleanup); `join()` waits for `_tstate_lock` which is released by `PyThreadState` cleanup at thread exit. So `join(0)`/`join(timeout)` is the documented synchronization. Still, for native thread full exit, `join()` without timeout is the full guarantee; `join(0)` returns whether finished. A QTimer-based `join(0)` poll is non-blocking and will eventually return True.
8431: - Shutdown behavior: Python non-daemon threads are joined by `threading._shutdown()` at interpreter exit (registered via `threading._register_atexit`). If a worker is blocked, interpreter exit waits for it (unbounded) — but that's at process exit, and the close guard prevents GUI close while active. A daemon thread would be abandoned at exit (unsafe if it touches Python objects). Non-daemon is the safe choice but can hang exit if the callable blocks. The diagnostics callable is short/bounded; but "bounded" is an assumption.
8432: - GUI-thread blocking risk: `Thread.start()` is quick; `join(0)` non-blocking; no GUI block. Good.
8433: - Testability: easy deterministic tests (real threading, no Qt event loop dependency for the worker); but thread identity `threading.current_thread()`; no QThread object lifetime issues.
8434: - Compatibility with accepted M03: **This is the crux.** M03 §4 explicitly mandates "Execute the registered callable in one dedicated Qt worker thread using a worker QObject moved to a QThread." M03 §4 also says "Connect cleanup to the real thread-finished signal." M03 §3.3 says "Never use QThread.terminate()." M04 AC-017 says "Database operations never run in the Qt worker thread". job_models.py `JobExecutorKind` docstring and module docstring say "one dedicated Qt worker thread." `job_controller.py` module docstring says "ONE dedicated Qt worker thread — a worker QObject moved to a QThread." So switching to `threading.Thread` requires:
8435:   - Amend M03 §4 wording (Owner-accepted/closed Mission) — Owner decision.
8436:   - Amend M04 AC-017 wording ("Qt worker thread" → "worker thread") — Mission change, Owner approval.
8437:   - Modify job_models.py docstring (outside allowlist) — or leave docstring inconsistent (bad).
8438:   - Modify job_controller.py docstring (in allowlist).
8439:   - Possibly amend M04 Mission §2/§3.3 "worker thread" (generic, OK).
8440:   - The M03 contract "worker QObject moved to a QThread" is a technical scope statement; replacing it is a contract amendment, not a mere implementation detail.
8441:   - M03 is CLOSED; reopening it requires Owner authority. This is an "OWNER DECISION REQUIRED" item and scope expansion.
8442: 
8443: So Option B is technically safer but governance-blocking: requires M03 amendment + AC-017 wording amendment + likely job_models.py docstring (outside 27 paths). That's a SCOPE EXPANSION REQUIRED — NOT APPROVED.
8444: 
8445: Option C: other approaches with approved deps:
8446: - `concurrent.futures.ThreadPoolExecutor(max_workers=1)` (stdlib): still a Python thread; same M03 conflict, plus executor lifecycle/shutdown semantics (shutdown(wait=True) blocks). No advantage over threading.Thread; adds a pool abstraction M03 forbids ("Do not introduce a thread pool"). So C-pool is worse and explicitly non-goal.
8447: - `QThreadPool` + `QRunnable`: uses QThread internally; same CreateThread/ResumeThread path; `waitForDone()` at shutdown blocks forever on suspended thread → worse. And M03 forbids thread pool.
8448: - A separate process (`multiprocessing`/subprocess): prohibited (no process execution; M03 §6; M04 §4.2).
8449: - `QFuture`/`QtConcurrent`: Qt Concurrent may not even be in PySide6 default; uses QThreadPool; same issues.
8450: - A pure synchronous call on GUI thread: violates M03 "worker thread" and would block GUI; not acceptable.
8451: - `asyncio` event loop with a thread: still threads; no benefit.
8452: 
8453: So the only viable architecture that removes the Qt-native failure mode is Python `threading.Thread`, and it requires governance changes.
8454: 
8455: Alternatively: Retain QThread but **eliminate the ResumeThread-failure hazard by making the thread's non-entry recoverable**: impossible with public API. Unless... could we detect ResumeThread failure indirectly? `ResumeThread` failure leaves state Running and thread suspended. Could we call `QThread::wait(0)` in a loop forever? No, never finishes. Could we detect via a `QTimer` in the worker thread? The worker thread never runs an event loop (suspended), so no. Could we use `GetThreadId`/`OpenThread` to query suspend count? That's Win32 via ctypes — an external/unsafe approach not approved (and Qt handle is private). Not allowed.
8456: 
8457: Could we avoid the suspended state by using a `QThread` subclass and calling `start()`? No — Qt always creates suspended then resumes.
8458: 
8459: Therefore: **Within the current approved scope and prohibitions, no complete safe QThread lifecycle exists.** Report F-37/F-42 as BLOCKED at the architecture level, and recommend a governance decision between:
8460: - (A-R) Retain QThread and formally accept an unprovable residual: NOT acceptable per Alice, so reject.
8461: - (B) Migrate to `threading.Thread` with M03/AC-017 amendments (Owner decision + scope expansion).
8462: - (C) Other: none viable without forbidden deps/process/pool.
8463: 
8464: Given Alice's instruction: "If no complete safe design exists within the current approved scope, report BLOCKED." So F-37 and F-42 → BLOCKED, with a recommended resolution path requiring Owner decision. This is the honest answer. I must not invent a workaround.
8465: 
8466: But wait — is there a subtlety? The ResumeThread failure is extraordinarily rare (ResumeThread fails only if the handle is invalid or the thread is already terminated). Could we argue the threat model excludes it? Alice explicitly demands we account for it and not resolve by documenting unsafe residual. So we must treat it as a real state.
8467: 
8468: Now F-38 (native completion and idempotent finalization):
8469: - Qt's `finish()` (shown above) sets `threadState = Finishing`, emits `finished`, sends DeferredDelete events, finishes TLS, deletes event dispatcher, sets `threadState = Finished`, clears interruptionRequested, and `if (!d->waiters) { CloseHandle(d->handle); d->handle = 0; }`. Then the thread function returns 0 → the OS thread exits.
8470: - So `finished` is emitted BEFORE `CloseHandle` and before the OS thread exits. The GUI receives the queued `finished` possibly before the OS thread has fully exited.
8471: - `isFinished()` returns `threadState == Finished`. That's set before CloseHandle and before OS exit. So `isFinished()` True does NOT prove OS thread exit.
8472: - `wait()` (with deadline) calls WaitForSingleObject on the handle; `WAIT_OBJECT_0` means the thread has exited (Windows: thread handle signaled when thread terminates). So successful `wait()` proves OS thread exit. `wait(0)` is a non-blocking probe: `WaitForSingleObject(handle, 0)`.
8473: - Important: `finish()` may set `d->handle = 0` when no waiters. After that, `wait()` would be called with handle==0 → `WaitForSingleObject(0, ...)` → WAIT_FAILED with error. But `QThread::wait()` checks `if (d->threadState == Finished) return true;`? Let me recall qthread.cpp: `bool QThread::wait(QDeadlineTimer deadline) { Q_D(QThread); QMutexLocker locker(&d->mutex); return d->wait(locker, deadline); }` and `QThreadPrivate::wait` has `Q_ASSERT(threadState != Finished)`. Hmm, in release builds Q_ASSERT is no-op; then it calls WaitForSingleObject(d->handle==0,...) → fails. Actually there's also a check in `QThread::wait`: `if (d->threadState == QThreadPrivate::Finished) return true;`? I think there is. Let me not overstate. The safe design: call `wait(0)` only after `finished` delivery and while `isFinished()` may be true but `handle` may already be closed. If handle closed, wait returns true (if Qt short-circuits) or may fail. Need to verify qthread.cpp. But the plan can specify: use `wait(0)` as a probe; if it returns True → native exit proven; if False → schedule another QTimer tick; if `isFinished()` and wait(0) keeps returning False or errors → treat as INDETERMINATE-for-finalization and keep the reference (quarantine) — but that loops back to F-42 (can't prove). Hmm.
8474: 
8475: Actually for the normal case (thread ran to completion), `finish()` sets handle=0 if no waiters; then the OS thread exits. If GUI later calls `wait(0)` and Qt short-circuits on Finished → returns True, which would be a **false proof** of OS exit (thread may still be exiting). But the thread function has returned after finish(); the only remaining work is `_endthreadex`/thread exit. So "wait(0) True" after finished is strong but not absolute. To truly prove OS exit, you need the handle; but Qt closed it. Hmm.
8476: 
8477: This is subtle. The plan should state: On Qt 6.12 Windows, `finished` is emitted before the OS thread exits, and `finish()` may close the handle when there are no waiters. Therefore neither `isFinished()` nor a post-finished `wait(0)` can be treated as proof of OS-thread exit in all cases. The only reliable sync is `wait()` called while the handle is still open (i.e., a waiter registered before finish closes it). But registering a waiter means potentially blocking. A non-blocking `wait(0)` called from the GUI can race with `finish()` closing the handle. So a fully rigorous "native cleanup complete" proof on the GUI thread is not achievable with public API without either (a) a blocking wait that could hang, or (b) accepting a bounded residual.
8478: 
8479: But honestly, for the normal completion case, the practical requirement is: (1) don't destroy the QThread while running; (2) ensure the worker callable returned and mailbox published; (3) ensure `thread.finished` delivered; (4) then it's safe to release refs and deleteLater. The native OS thread will exit on its own; the QThread object's `deleteLater` is processed by the GUI event loop, and by the time it's processed (next event loop iteration), the OS thread has almost certainly exited. But "almost certainly" is not proof.
8480: 
8481: Given F-42's strictness, and that the QThread option is already BLOCKED by F-37, F-38 for QThread is moot (no safe QThread design). For the Python threading alternative, F-38 is cleanly solvable: `join(0)`/`is_alive()` and `join()` guarantee; `is_alive()==False` means `run()` returned and `_bootstrap_inner` finished; `join(0)` returns True only after `_tstate_lock` released (thread fully finished from Python's perspective). Still, `threading.Thread`'s `join()` doesn't guarantee the OS thread's kernel object is closed, but Python releases the thread state. For "native cleanup", `join()` is the documented sync. Good enough and provable at the Python level.
8482: 
8483: So my plan's position:
8484: - F-37: BLOCKED for QThread; Option B (threading.Thread) is the only safe primitive but requires M03 + AC-017 amendments (Owner decision). Option C: none viable.
8485: - F-42: BLOCKED for QThread (quarantine unsafe); resolved for Option B if approved (non-daemon thread, join semantics, close guard).
8486: - F-38: For QThread, PARTIALLY RESOLVED but moot because QThread blocked; define idempotent finalization state machine that is architecture-agnostic; for threading.Thread, give precise join(0)/is_alive semantics and QTimer poll.
8487: - F-39: SQLite path/handle: PARTIALLY RESOLVED; document residual; no handle binding with stdlib sqlite3; threat model must be explicitly defined; WAL/SHM handling.
8488: - F-40: CI evidence: record runs #237/#238, PR #2; G8 BLOCKED.
8489: - F-41: traceability preserved.
8490: 
8491: Now I need to be careful: the user says "Return the complete standalone Revision 9.4 plan" with 14 sections. This will be long. I must produce a comprehensive, well-structured plan.
8492: 
8493: Let me also verify a few more things:
8494: - SQLite `sqlite3.connect` accepts a path; does it accept a file descriptor? Python 3.14 added `sqlite3.connect` with `uri=True`; there's also `sqlite3.Connection` no fd. Actually Python 3.12+ `sqlite3.connect(database, ...)` where database can be a path-like object. There's no fd support directly. There is `sqlite3.connect("file:...?mode=...", uri=True)`. So no handle binding. Confirmed by docs knowledge. Alice says exactly this.
8495: - WAL persistence: `-wal` file persists after unclean close and contains committed transactions not yet checkpointed; must not be deleted. Confirmed.
8496: - `-shm` normally removed on last connection close, can persist after crash. Confirmed.
8497: 
8498: Now let me also verify the 27-path proposal: 26 Mission paths + `tests/workbench/test_job_center_page.py` (MODIFY) = 27. Mission v0.2.0 proposal adds that path. The E.2 matrix lists 27 with #27 test_job_center_page.py M. Good.
8499: 
8500: But note: the E.2 matrix #24 says `job_center_page.py` maps to "012, 016, 018, 022, 031" — AC-031 doesn't exist (only 22 ACs). That's a typo in the R9 matrix likely meaning something else. I should flag it as a traceability defect to correct: AC-031 is not a canonical AC ID. Actually wait — maybe it's a test ID? "012, 016, 018, 022, 031" — 031 not valid. I'll note this as a correction under F-41: matrix row 24 references non-existent AC-031; must be corrected to canonical IDs only. Good catch, demonstrates independent inspection.
8501: 
8502: Also E.2 row 22 `job_controller.py` maps "008, 010, 011, 017, 018 — T10, T11, T23–T30" — plausible.
8503: 
8504: Now, the user asked to "Inspect the existing JobController, Worker, QThread, main_window Close Guard, SQLite design and all tests referenced by the current 27-path proposal." I've inspected job_controller, main_window close guard, job_models, app, tests. SQLite design doesn't exist yet (no infrastructure dir). Let me verify there's no infrastructure dir. The glob of src showed no infrastructure/application/ui/dialogs. Confirmed: those are CREATE paths, absent. Good — matches G3.
8505: 
8506: Let me also check diagnostics.py briefly for the collector (bounded, no I/O) — relevant to whether a Python thread is safe. Let me read it.
8507: 
8508: Also I should check the Repository Quality validator to confirm the 137 files / 89 targets / 38 missing (CI-reported, not run). I already saw the workflow and part of validator. That's enough; CI numbers are Alice-reported (CI-REPORTED).
8509: 
8510: Let me read diagnostics.py to confirm the callable is bounded and safe (no I/O, no network).
8511: 
8512: Also, I should check `test_job_center_page.py` to understand what M04 will modify. Let me read the head and relevant parts. Actually I have enough for the plan; but let me quickly read diagnostics.py and the first ~60 lines of test_job_center_page.py.
8513: 
8514: Let me do these reads.
8515: 
8516: The Qt 6.12.0 source confirms the exact failure semantics. Let me verify the collector's bound and the M03 page test surface to ground the architecture analysis.
8517: 
8518: **Tool: read**
8519: 
8520: **Input:**
8521: ```json
8522: {
8523:   "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\src\\quantforge_workbench\\diagnostics.py",
8524:   "limit": 80
8525: }
8526: ```
8527: 
8528: Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\diagnostics.py, lines 1-80
8529: 1: """Typed, immutable local runtime diagnostics (Mission WB1-M02, section 3).
8530: 2: 
8531: 3: This module implements the bounded diagnostics contract of WB1-M02: five
8532: 4: deterministic, read-only local runtime checks with stable identifiers,
8533: 5: typed immutable result records, an ordered snapshot carrying a
8534: 6: timezone-aware local timestamp, and the fixed health aggregation
8535: 7: (:func:`aggregate_health`).
8536: 8: 
8537: 9: Guarantees:
8538: 10: 
8539: 11: - Collection is synchronous, short and bounded. It performs no network,
8540: 12:   subprocess, shell, file-write, database, registry-write or broker side
8541: 13:   effect. The only inputs are the Python runtime, installed distribution
8542: 14:   metadata (read-only), the Qt runtime version string, the existing
8543: 15:   immutable capability registry, the application constants and the local
8544: 16:   clock.
8545: 17: - No hostnames, usernames, account names, serial numbers, MAC addresses,
8546: 18:   machine IDs, environment variables/secrets or personal paths are
8547: 19:   collected.
8548: 20: - Per-check exceptions become explicit ``UNKNOWN`` results with a safe
8549: 21:   detail (exception type name only — never stack traces, messages or
8550: 22:   host information).
8551: 23: - Capability availability is not an input to health aggregation. The
8552: 24:   expected ``NOT_IMPLEMENTED`` baseline status of the seven capability
8553: 25:   domains is truthful product state, not a runtime failure, and a healthy
8554: 26:   runtime never implies that any product capability, persistence, job,
8555: 27:   repository operation, market data, MT5 or trading is available.
8556: 28: 
8557: 29: All collection logic lives here, outside Qt page construction, so it is
8558: 30: covered by isolated standard-library unit tests
8559: 31: (``tests/workbench/test_diagnostics.py``).
8560: 32: """
8561: 33: 
8562: 34: from __future__ import annotations
8563: 35: 
8564: 36: import re
8565: 37: import sys
8566: 38: from dataclasses import dataclass
8567: 39: from datetime import datetime
8568: 40: from enum import Enum
8569: 41: from importlib import metadata as importlib_metadata
8570: 42: from typing import Callable, Final, Sequence
8571: 43: 
8572: 44: from PySide6.QtCore import qVersion
8573: 45: 
8574: 46: from . import APP_ID, APP_VERSION
8575: 47: from .domain.capability_registry import CAPABILITIES, Capability, CapabilityStatus
8576: 48: 
8577: 49: __all__ = [
8578: 50:     "CANONICAL_PYSIDE6_REQUIREMENT",
8579: 51:     "CHECK_IDS",
8580: 52:     "CHECK_SPECS",
8581: 53:     "CheckResult",
8582: 54:     "CheckSpec",
8583: 55:     "CheckStatus",
8584: 56:     "DiagnosticsSnapshot",
8585: 57:     "HEALTH_COUNT_ORDER",
8586: 58:     "HealthStatus",
8587: 59:     "PYTHON_MAX_VERSION_EXCLUSIVE",
8588: 60:     "PYTHON_MIN_VERSION",
8589: 61:     "REQUIRED_CHECK_COUNT",
8590: 62:     "aggregate_health",
8591: 63:     "check_capability_registry",
8592: 64:     "check_python_supported",
8593: 65:     "check_pyside6_requirement",
8594: 66:     "check_qt_compatibility",
8595: 67:     "check_workbench_distribution",
8596: 68:     "collect_diagnostics",
8597: 69:     "count_by_status",
8598: 70:     "current_local_timestamp",
8599: 71:     "format_checked_at",
8600: 72:     "overall_health",
8601: 73: ]
8602: 74: 
8603: 75: #: Supported Python range (Mission WB1-M02 section 3.2, check
8604: 76: #: ``runtime.python_supported``): inclusive lower bound and exclusive
8605: 77: #: upper bound as ``(major, minor)`` pairs.
8606: 78: PYTHON_MIN_VERSION: Final[tuple[int, int]] = (3, 11)
8607: 79: PYTHON_MAX_VERSION_EXCLUSIVE: Final[tuple[int, int]] = (3, 15)
8608: 80: 
8609: [Output truncated. Continue reading with offset: 81]
8610: 
8611: **Tool: read**
8612: 
8613: **Input:**
8614: ```json
8615: {
8616:   "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\tests\\workbench\\test_job_center_page.py",
8617:   "limit": 60
8618: }
8619: ```
8620: 
8621: Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\tests\workbench\test_job_center_page.py, lines 1-60
8622: 1: """WB1-M03 AC-010/AC-011/AC-012 + page-level AC-005/AC-006/AC-013:
8623: 2: Job Center page rendering, the empty state, the lifecycle/state display,
8624: 3: the health-vs-job-state distinction and the window close guard.
8625: 4: 
8626: 5: Real Qt widgets on the offscreen platform — nothing is mocked. The
8627: 6: controller (and its registered callable) is injected through the fixed
8628: 7: test seam so every displayed value is verifiable; the production page
8629: 8: with the real collector is exercised too. Constructing the page never
8630: 9: starts a job; only an explicit click does.
8631: 10: """
8632: 11: 
8633: 12: from __future__ import annotations
8634: 13: 
8635: 14: import threading
8636: 15: import time
8637: 16: import unittest
8638: 17: from datetime import datetime
8639: 18: 
8640: 19: from PySide6.QtCore import Qt, QCoreApplication
8641: 20: from PySide6.QtWidgets import (
8642: 21:     QLabel,
8643: 22:     QApplication,
8644: 23:     QCheckBox,
8645: 24:     QListWidget,
8646: 25:     QProgressBar,
8647: 26:     QPushButton,
8648: 27:     QScrollArea,
8649: 28:     QStackedWidget,
8650: 29:     QWidget,
8651: 30: )
8652: 31: 
8653: 32: from quantforge_workbench.diagnostics import (
8654: 33:     CHECK_IDS,
8655: 34:     CheckResult,
8656: 35:     CheckStatus,
8657: 36:     DiagnosticsSnapshot,
8658: 37: )
8659: 38: from quantforge_workbench.domain.job_models import (
8660: 39:     JobDefinition,
8661: 40:     JobExecutorKind,
8662: 41:     JobState,
8663: 42: )
8664: 43: from quantforge_workbench.job_controller import (
8665: 44:     BLOCKED_ACTIVE_SUMMARY,
8666: 45:     FAILED_SUMMARY,
8667: 46:     INDETERMINATE_SUMMARY,
8668: 47:     JobController,
8669: 48: )
8670: 49: from quantforge_workbench.ui.main_window import (
8671: 50:     JOB_CLOSE_GUARD_MESSAGE,
8672: 51:     MINIMUM_WINDOW_SIZE,
8673: 52:     WorkbenchMainWindow,
8674: 53: )
8675: 54: from quantforge_workbench.ui.pages.job_center_page import (
8676: 55:     EMPTY_STATE_TEXT,
8677: 56:     SESSION_NOTICE_TEXT,
8678: 57:     JobCenterPage,
8679: 58: )
8680: 59: 
8681: 60: _QT_APPLICATION: QApplication | None = None
8682: [Output truncated. Continue reading with offset: 61]
8683: 
8684: ---
8685: 
8686: ## Assistant
8687: 
8688: _Thinking:_
8689: 
8690: I have enough. Let me also quickly verify the current git HEAD identity? I cannot run git. The user provides checkpoints. I can note them as USER-REPORTED/UNVERIFIED (no shell). I should not read .git internals. I could read the AGENTS.md but not necessary.
8691: 
8692: Let me also check the Owner Approval Record more (version 1.2.0) to reference correctly. I already saw the header and §2.2 partial. Let me read the rest to see the 27-path / v0.2.0 status and any "not granted" statements. Actually the user says "Owner approval for the 27-path scope: NOT GRANTED." The Owner Approval v1.2.0 approves 26 paths. Let me read the rest of the approval record to be precise about what it says (e.g., it may mention future additions require new approval). Let me read lines 46-160.
8693: 
8694: Also I should read the AI_START_HERE protocol? Not strictly needed; I have governance. But the first-read sequence says read it. Given time, I'll skip deep reading but mention it. Actually the plan is about M04 technical design, and I have the key governance. Let me read the Owner Approval remainder quickly.
8695: 
8696: **Tool: read**
8697: 
8698: **Input:**
8699: ```json
8700: {
8701:   "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER\\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_OWNER_APPROVAL_FA.md",
8702:   "offset": 46,
8703:   "limit": 140
8704: }
8705: ```
8706: 
8707: Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_OWNER_APPROVAL_FA.md, lines 46-117
8708: 46: 
8709: 47: OpenCode is not authorized to run shell commands, perform Git writes, access GitHub write credentials, activate MCP/plugins, alter the Mission, extend the allowlist, write to main, merge PRs, or change repository security settings. Any change outside the approved 26 paths is a STOP condition requiring a newly versioned Mission and renewed Owner approval.
8710: 48: 
8711: 49: Arena package revisions 005 and 006 remain untrusted historical artifacts and Revision 007 is no longer a prerequisite for this M04 execution route. See QF-WB1-M04-EXEC-ADD-001 v1.0.0 for the complete method boundary.
8712: 50: 
8713: 51: ## 3. Approved scope invariants
8714: 52: 
8715: 53: The Mission remains limited to the exact v0.1.0 specification:
8716: 54: 
8717: 55: - Local SQLite operational state; fixed typed/non-sensitive Settings; operational append-only Event/Audit Log.
8718: 56: - Existing M03 Job lifecycle persistence and interrupted-run recovery.
8719: 57: - Python standard-library `sqlite3`; no new runtime dependency.
8720: 58: - GUI/application-thread-owned database access; workers receive no database or service objects.
8721: 59: - The exact 26-path allowlist and AC-001 through AC-022.
8722: 60: - No market-data/CISD event schema, strategy, MT5, broker/account, order, signal, Demo or LIVE behavior.
8723: 61: - No generic scheduler, subprocess, shell, PowerShell execution, network service, arbitrary settings, secret storage, audit export/purge, installer or Stage-1 closure.
8724: 62: 
8725: 63: Any scope, dependency, schema or allowlist change is a STOP condition and requires a newly versioned Mission Brief and renewed Owner approval.
8726: 64: 
8727: 65: ## 4. Pre-authorization repository check
8728: 66: 
8729: 67: The live pre-authorization check returned:
8730: 68: 
8731: 69: | Item | Verified result |
8732: 70: |---|---|
8733: 71: | Repository visibility | PUBLIC |
8734: 72: | Default branch | `main` |
8735: 73: | Development HEAD before approval-record sync | `0961a02fced20dc37ec8d5a8e34f2beace72db90` |
8736: 74: | Commit tree | `217826949f3bfdd9c52e52a9b8bf98675c9743e0` |
8737: 75: | Recursive tree | 242 entries; 204 blobs; 38 trees; `truncated=false` |
8738: 76: | CREATE path check | 20/20 absent |
8739: 77: | MODIFY path check | 6/6 present |
8740: 78: | Code diff since design-review baseline | No Workbench source/test paths changed |
8741: 79: | `main` HEAD | `2cfe5ce1151132b0f4874fb70b87c3206d8543ca` |
8742: 80: | PR #1 / #2 | OPEN / UNMERGED; both target `main` |
8743: 81: 
8744: 82: The final Arena pin must be obtained again after the approval-record/documentation commit. The pre-authorization HEAD above is an audit checkpoint, not the final dispatch pin.
8745: 83: 
8746: 84: ## 5. Reserved authority and prohibitions
8747: 85: 
8748: 86: This approval does not authorize:
8749: 87: 
8750: 88: - Any commit, push, merge, PR retargeting/closure or release to `main`.
8751: 89: - Changes to repository visibility, permissions, branch protection, Rulesets, secrets or security settings.
8752: 90: - Execution of Arena scripts/binaries or direct use of untrusted ZIP contents.
8753: 91: - Creation/modification of a production SQLite database on the Owner's machine.
8754: 92: - Source integration before independent Alice review, trusted testing, exact-SHA CI and the required evidence.
8755: 93: - Any MT5 write, broker/account access, order placement, Demo or LIVE operation.
8756: 94: - Any claim that an AC, Mission, Capability Domain or Stage Gate has passed without direct evidence.
8757: 95: 
8758: 96: ## 6. Current execution status
8759: 97: 
8760: 98: - Owner acceptance of Mission v0.1.0: **VERIFIED**.
8761: 99: - Owner approval of OpenCode execution-method change: **VERIFIED**; Addendum QF-WB1-M04-EXEC-ADD-001 v1.0.0.
8762: 100: - Mission scope: **APPROVED / UNCHANGED**; 22 ACs and exact 26-path allowlist.
8763: 101: - Historical live remote baseline at method-change review: `3a15e132ef005598df8cf1ed3fa16308dd2e6a48`. Subsequent Owner-run Safe Fast-forward: **PASS**; local and remote development HEAD both `751da2128562deb71ef1aab3e3cb66a9d0dc896b` at baseline execution.
8764: 102: - Exact M04 structural preflight at that HEAD: **PASS** — 20/20 CREATE paths absent and 6/6 MODIFY paths present.
8765: 103: - OpenCode local policy: **PARTIALLY VERIFIED** from Owner-run reports; one read-only Agent write probe remains INCONCLUSIVE.
8766: 104: - Dedicated Python 3.14.7 x64 / PySide6 6.12.0 / Qt 6.12.0 environment: **VERIFIED / PASS**; SQLite runtime 3.50.4; `pip check` clean.
8767: 105: - Fresh pre-implementation Workbench regression baseline: **PASS** — 205/205 Workbench tests and 19/19 Repository Quality unit tests; aggregate 224/224, all exits 0. Baseline v2 SHA-256 `0AF7CD5594F80A1E4B845A3B4A7669F439D06455BA2F8AE4E1F95D03B2B224A3`; complete report/log details are recorded in Addendum v1.0.1 and Current Session Handoff §95.
8768: 106: - M04 source implementation / SQLite migration: **NOT STARTED**. No M04 AC has been accepted.
8769: 107: - Arena R005/R006: **UNTRUSTED / NOT ACCEPTED / NOT INTEGRATED**; R007 is not a prerequisite and remains NOT REQUESTED under this route.
8770: 108: - Integration: authorized only after Alice review and validation under QF-GOV-002; no main release authorization.
8771: 109: - Stage 1: **IN PROGRESS**.
8772: 110: 
8773: 111: ## 7. Version history
8774: 112: 
8775: 113: | Version | Date | Change |
8776: 114: |---|---|---|
8777: 115: | 1.0.0 | 2026-12-08 | Record the Project Owner's exact acceptance of WB1-M04 Mission Brief v0.1.0 and the then-authorized Arena ZIP-only dispatch route; this execution method was superseded on 2026-12-10 without changing the technical Mission. |
8778: 116: | 1.1.0 | 2026-12-10 | Record the Owner-approved OpenCode execution-method change for WB1-M04 only; preserve all 22 ACs, exact 26-path allowlist, Alice review, QF-GOV-002 integration and owner-controlled main release. |
8779: 117: | 1.2.0 | 2026-12-10 | Update technical execution status with the Owner-run exact-HEAD pre-implementation baseline PASS; no change to the original Owner-approved Mission scope or reserved authority. |
8780: 
8781: ---
8782: 
8783: ## Assistant
8784: 
8785: _Thinking:_
8786: 
8787: I now have the governance evidence. I have enough to produce the Revision 9.4 plan.
8788: 
8789: Let me carefully construct the 14-section plan. I need to be rigorous, evidence-based, and honest, marking F-37/F-38/F-42 as BLOCKED (at least for QThread), F-39 partially resolved, F-40 blocked, F-41 resolved at plan level only.
8790: 
8791: Key technical findings to include:
8792: 
8793: ### F-37 detailed analysis (verified from Qt source)
8794: - `QThread::start()` sets `threadState = Running` BEFORE CreateThread (line in `start`).
8795: - CreateThread failure → `qErrnoWarning("Failed to create thread")`, `threadState = NotStarted`, return. `start()` is void. So isRunning()==False, isFinished()==False, no signals. Deterministic pre-start failure (F-32 already handles).
8796: - ResumeThread failure → `qErrnoWarning("Failed to resume new thread")` but **no state change**; state remains Running. Thread created CREATE_SUSPENDED and never resumed. `isRunning()==True` is a lie; `started`/`finished` never emitted; `wait()` never returns WAIT_OBJECT_0; the native thread is permanently suspended.
8797: - No public API to resume or query it. `QThread::terminate()` would TerminateThread but is prohibited (M03 §3.3 and Alice).
8798: - Therefore isRunning() is not proof of entry; no timeout can distinguish "slow schedule" from "never scheduled" for a suspended thread (it will never run). Cancellation token doesn't help because the worker never executes the check.
8799: - Linearization: define a dispatch lock state machine. But this only matters if the worker can run; in suspended state it never runs, so the callable never executes (at-most-once trivially satisfied), but completion/finalization/shutdown cannot be proven.
8800: 
8801: ### Architecture options table
8802: A. QThread retained: startup failure semantics (two distinct: CreateThread → NotStarted observable; ResumeThread → Running-but-suspended unrecoverable), delayed scheduling (normal), entry confirmation (only via started signal; but started is emitted after SetThreadDescription inside thread body — i.e., only if resumed), cancellation race (dispatch lock works only if worker runs), at-most-once (yes if runs), completion proof (finished + wait), shutdown (unprovable in suspended case), GUI blocking (wait must not block), testability (native integration needed; fake can't prove), M03 compat (yes), scope changes (none). Verdict: BLOCKED on F-37/F-42.
8803: B. threading.Thread: startup failure (RuntimeError from start(), catchable → deterministic INDETERMINATE), delayed scheduling (thread created runnable; no permanent suspended state; eventual scheduling), entry confirmation (latch set as first action in target), cancellation race (lock-guarded PENDING/DISPATCHED/CANCELLED), at-most-once (lock CAS), completion proof (is_alive()/join(0)/join), shutdown (non-daemon joined by threading._shutdown; close guard prevents GUI close while active; process exit waits — bounded because diagnostics collector is short/bounded), GUI blocking (none; join(0) non-blocking), testability (real threads, deterministic), M03 compat (**NO** — M03 §4 mandates QThread; AC-017 says "Qt worker thread"; job_models docstring), scope changes (M03 amendment + M04 AC-017 wording + job_models docstring outside 27 + M03 §4 cleanup wording). Verdict: technically viable, governance/scope BLOCKED pending Owner decision.
8804: C. QThreadPool/QRunnable: uses QThread internally; same CreateThread/ResumeThread; `waitForDone()` at shutdown would block forever on a suspended thread; M03 forbids thread pool. Reject.
8805: C2. multiprocessing/subprocess: prohibited.
8806: C3. synchronous GUI: violates M03 and blocks UI. Reject.
8807: 
8808: Conclusion: no complete safe design within current approved scope → BLOCKED. Report it.
8809: 
8810: ### Formal state machine (§4)
8811: Define states:
8812: Controller run state: PREPARED, DISPATCH_PENDING, DISPATCHED_RUNNING, COMPLETION_RECORDED, FINALIZING, SETTLED, plus terminal outcomes. Worker dispatch state: PENDING, DISPATCHED, CANCELLED, RETURNED.
[Output truncated. Continue reading with offset: 8813]

---

## Assistant

_Thinking:_

Now I have the R9.4 plan structure and content. Let me read 8813-9400 to get the plan sections (ACs, tests, state machine, path matrix).

**Tool: read**

**Input:**
```json
{
  "limit": 600,
  "offset": 8813,
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER\\SESSION_ARCHIVE\\2026-12-15\\session-d5e5d0f6-dfb8-432c-ad18-269264e49edc.md"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-15\session-d5e5d0f6-dfb8-432c-ad18-269264e49edc.md, lines 8813-9332
8813: Linearization point: under a single lock, the transition PENDING→DISPATCHED (dispatch wins) vs PENDING→CANCELLED (cancellation wins). Whichever acquires the lock first wins; the other observes and does not invoke.
8814: Races:
8815: - cancel before dispatch: state CANCELLED; worker sees CANCELLED, does not call callable, publishes CANCELLED outcome.
8816: - dispatch before cancel: state DISPATCHED; cancel returns "already dispatched"; callable runs exactly once; completion published.
8817: - simultaneous: lock serializes; exactly one wins.
8818: - cancelled then completion arrives: completion must not overwrite; terminal finality.
8819: - duplicate completion: idempotent ignore.
8820: No callable after cancellation wins: because the callable is invoked only in the branch that observed PENDING and wrote DISPATCHED while holding the lock; a subsequent cancel cannot un-dispatch. So if cancel wins (observed PENDING and wrote CANCELLED), the worker's later lock acquisition observes CANCELLED and skips.
8821: 
8822: But note M03 has no CANCELLED state; cancellation here is an internal dispatch-cancellation (not a JobState). It maps to INDETERMINATE settlement (no start) — but careful: M03 §3.3 says CANCELLED not claimed. We must not add a CANCELLED job state. Internal dispatch-cancel only prevents the callable; the run settles INDETERMINATE (with a reason) if it was configured as PREPARED but never dispatched. Actually if we cancel before dispatch, the run was PREPARED and never started → PREPARED→INDETERMINATE is legal. Good.
8823: 
8824: Also distinguish native thread created / resumed / entry observed / callable dispatched / callable returned / native exited. Define evidence for each:
8825: - created: start() returned without exception (threading) / CreateThread succeeded (Qt, not observable via state reliably).
8826: - resumed: Qt internal, not observable.
8827: - entry observed: entry_latch set (worker first action) + started signal.
8828: - dispatched: dispatch lock state DISPATCHED.
8829: - returned: completion published (mailbox).
8830: - native exited: join() (threading) / wait() success (Qt); is_alive()==False; isFinished() not sufficient.
8831: 
8832: ### F-38 finalization state machine (§5)
8833: States: RUN_ACTIVE → COMPLETION_PUBLISHED (mailbox) → TERMINAL_PERSISTED (if persistence) → FINISHED_SIGNAL_SEEN → NATIVE_EXIT_CONFIRMED → REFS_RELEASED → IDLE. Idempotent transitions; each guarded by a per-run generation token; repeated/crossed notifications ignored.
8834: Ordering: mailbox publication BEFORE completion signal; persistence terminal write BEFORE releasing active; release active_run_id only after NATIVE_EXIT_CONFIRMED; QThread.deleteLater only after NATIVE_EXIT_CONFIRMED; no duplicate audit (the audit is part of the terminal transaction, not a separate signal).
8835: For Qt: `finished` delivered → do not release refs; start a QTimer (e.g., 0/10ms) polling `wait(0)`; if True → NATIVE_EXIT_CONFIRMED; if False → keep polling with a bounded maximum number of ticks and, if exhausted, settle a finalization-failure state that does NOT release the reference and does NOT claim success — but this is the unprovable residual → ties to F-42 BLOCKED. For threading: `is_alive()`/`join(0)`.
8836: Persistence failure during terminal finalization: preserve actual in-memory outcome; mark persistence NOT SAVED; storage DEGRADED; do not fabricate persisted state; still release after native exit; audit attempt? The audit is atomic with the row; if it fails, rollback → not persisted. Emit a storage warning UI. Do not duplicate.
8837: 
8838: ### F-39 SQLite (§7)
8839: - Path identity: resolve absolute path; `os.path.realpath`/`Path.resolve(strict=False)`; containment check via marker-walk; reject repo worktree.
8840: - TOCTOU between validation and connect: a path string doesn't bind identity. With stdlib sqlite3, no way to pass an open HANDLE. `sqlite3.connect` opens the file itself. So there is an unavoidable race. Document residual.
8841: - Could we use `sqlite3.connect("file:...?mode=rwc", uri=True)`? Still path-based.
8842: - Win32 CreateFile handle binding is not possible with stdlib sqlite3 (no fd/handle parameter). Python 3.12+ has `sqlite3.connect` only path. (Note: there is a CPython proposal for `sqlite3.Connection` from fd? No.) So no handle binding.
8843: - Directory handle `os.open(dir)` + `fstat` before/after: does not bind SQLite's connection.
8844: - WAL: `-wal` persists after unclean close; part of DB state; must not be deleted/renamed/ignored. On open, SQLite performs recovery automatically; do not pre-delete.
8845: - SHM: normally removed on last connection close; may persist after crash; do not reject DB because it exists.
8846: - Sidecar behavior matrix: existing regular wal → allow (SQLite recovers); existing regular shm → allow; unexpected directory at sidecar path → fail closed (StoragePathError) before open? But careful: checking sidecar type before open is a TOCTOU too; we can check and then let SQLite handle. If it's a directory, SQLite open will fail → fail closed, no destructive cleanup. Symlink/reparse at sidecar → fail closed (do not follow), but SQLite may follow; document residual. Inaccessible sidecar → fail closed (SQLite error). Interrupted prior process → SQLite recovery; do not delete. Recovery failure → fail closed, non-zero exit, no recreate.
8847: - Threat model boundary: accepted local threat model = single Windows user, no adversarial concurrent process under the same account is *assumed*; explicitly state this is an assumption, not a technical guarantee. Residual requires Owner risk acceptance → NOT APPROVED until explicit disposition.
8848: - Tests: deterministic path-change test (rename/replace target between validate and connect using a seam/injection), distinct from Windows reparse-point test (skipped on non-Windows → SKIPPED, never PASS). AC-001 must be partial if platform test skipped.
8849: 
8850: ### F-40 CI (§11)
8851: - Run #237 ID 49494818719 push FAILURE; #238 ID 49494825467 PR FAILURE; repository-quality; failed step "Validate relative Markdown paths and JSON syntax"; 137 md, 89 relative targets, 38 missing, external inventory SKIPPED, validator tests SKIPPED. Attribution: 9 from session-77b59800, 29 from session-dcfaeca0 (2026-12-11). These are tracked files (not local root untracked). CI validates remote tree.
8852: - PR #2 OPEN base main head assistant/direct-development head SHA 2db4c4e..., main 2cfe5ce..., not merged.
8853: - G8 BLOCKED; separate from M04.
8854: - Note: I must be careful: the primary report says "CURRENT LOCAL / REMOTE DEVELOPMENT HEAD: 2db4c4e...". Alice says Run #237/#238 at 2db4c4e. I'll record as CI-REPORTED (I did not run CI).
8855: 
8856: ### F-41 traceability (§9)
8857: - AC-017 only to tests proving DB thread ownership + worker isolation (T17, T29; T29 thread-identity).
8858: - AC-013 to startup recovery tests (T13), not T33d.
8859: - T33d is a launch-failure test, not startup recovery.
8860: - T32f/T32g distinct latch-failure paths.
8861: - All tests PLANNED / NOT EXECUTED.
8862: - Also flag matrix row 24 AC-031 typo → correct to canonical IDs.
8863: 
8864: ### §10 27-path matrix
8865: Reproduce the 27-path matrix from E.2, corrected for AC-031 typo, and note #27 is Mission v0.2.0 proposal only (not approved). Identify that option B requires scope expansion: job_models.py (outside 27), possibly diagnostics.py? No. M03 doc. List:
8866: SCOPE EXPANSION REQUIRED — NOT APPROVED:
8867: - `src/quantforge_workbench/domain/job_models.py` (docstring/executor kind wording) — currently outside allowlist.
8868: - M03 Mission document amendment (§4) — canonical doc, not a source path.
8869: - M04 AC-017 wording amendment — canonical doc.
8870: - Possibly `tests/workbench/test_job_controller.py` already in allowlist (fine).
8871: - If a new test file for thread primitives is needed, it's already test_job_controller.py.
8872: Also if we add a new infrastructure module for DB path/handle, it's already in the 20 CREATE (sqlite_database.py). Good.
8873: 
8874: ### §12 M03/M04 contract amendments and Owner decisions
8875: - Decision D-1: execution primitive (QThread vs threading.Thread). Owner + Alice.
8876: - If B: amend M03 §4 (and §3.3 mention), M04 AC-017 wording, job_models docstring. Requires new Mission v0.3.0 / M03 v1.0.4? Owner decision.
8877: - If A: must provide a proof of safe suspended-thread shutdown that Alice accepts; currently none → not approvable.
8878: - Decision D-2: SQLite residual threat acceptance (same-user process) — Owner risk acceptance.
8879: - Decision D-3: Mission v0.2.0 27th path approval — Owner.
8880: - Decision D-4: CI debt repair ownership (separate governance action, outside M04).
8881: - Decision D-5: G8 status.
8882: 
8883: ### §13 blockers/residuals/stop conditions
8884: - B-1: F-37 QThread unrecoverable suspended state.
8885: - B-2: F-42 quarantine unprovable at interpreter finalization.
8886: - B-3: F-39 no handle binding with stdlib sqlite3; residual threat.
8887: - B-4: F-40 CI red; G8 blocked.
8888: - B-5: Mission v0.2.0 not approved; 27th path not approved.
8889: - B-6: no implementation; no tests executed.
8890: Stop conditions: any path outside 27; new dep; QThread.terminate/TerminateThread/os._exit; schema change; M03 semantic change without amendment; secret.
8891: 
8892: ### §14 gates
8893: - Gate 1: Owner decision on execution primitive.
8894: - Gate 2: Owner approval of Mission v0.2.0 / 27 paths.
8895: - Gate 3: Owner risk acceptance for SQLite residual (or mitigation).
8896: - Gate 4: CI repair (separate).
8897: - Gate 5: fresh preflight + baseline.
8898: - Gate 6: implementation.
8899: - Gate 7: tests/evidence.
8900: - Gate 8: Alice review, integration, exact-SHA CI.
8901: - Gate 9: Owner acceptance.
8902: All closed.
8903: 
8904: Now, I need to decide the final disposition honestly: F-37 BLOCKED, F-38 PARTIALLY RESOLVED (state machine defined; QThread native completion unprovable → subsumed by F-37/F-42 BLOCKED), F-39 PARTIALLY RESOLVED / residual NOT APPROVED, F-40 BLOCKED/VERIFIED (CI-REPORTED), F-41 RESOLVED AT PLAN LEVEL ONLY, F-42 BLOCKED.
8905: 
8906: Overall: Revision 9.4 plan status = BLOCKED — no complete safe design within current approved scope.
8907: 
8908: Important: The user's instruction says "Return the complete standalone Revision 9.4 plan in the response only." So I output the whole plan in the response. Final line exactly: "READ-ONLY PLAN REVISION 9.4 COMPLETE — AWAITING ALICE REVIEW."
8909: 
8910: Also: "Do not claim technical approval." I'll state NOT GRANTED.
8911: 
8912: Let me also be precise about evidence labels. Use VERIFIED, HISTORICAL, UNVERIFIED, BLOCKED, APPROVED, NOT APPROVED. And distinguish "source-inspected" from "runtime executed". I did inspect source (read-only). I did fetch Qt source. I did not run tests.
8913: 
8914: Let me note the repository identity:
8915: - Working dir: C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD
8916: - Branch: assistant/direct-development (USER-REPORTED; not git-verified)
8917: - HEAD: 2db4c4e... (USER/CI-REPORTED; UNVERIFIED locally, no shell)
8918: - main: 2cfe5ce... (USER-REPORTED; UNVERIFIED)
8919: - Canonical docs: Mission 04 v0.1.0 (DRAFT/NOT APPROVED), Owner Approval v1.2.0, Addendum v1.0.2, Mission 03 v1.0.3 (OWNER ACCEPTED/CLOSED), governance docs.
8920: - 27-path matrix: 26 approved + 1 proposed.
8921: - Source inspected: job_controller.py (515 lines), main_window.py close guard (440-455), job_models.py transitions (82-93), app.py, diagnostics.py, tests.
8922: 
8923: Let me write the plan. It will be long but structured. I must keep it precise and not overly verbose, but the user demands completeness (14 sections). I'll use tables and compact bullets.
8924: 
8925: Let me be careful about one more thing: the user says "Do not assume that a previous plan's technical conclusion is correct merely because it was marked resolved." I've independently verified Qt source. Good.
8926: 
8927: One more subtlety on F-37: Does `CreateThread` with `CREATE_SUSPENDED` and a failed `ResumeThread` really leave the thread suspended? Yes: CREATE_SUSPENDED creates the thread with suspend count 1; ResumeThread decrements. If ResumeThread fails (returns -1), the suspend count remains 1. The thread never runs. Confirmed by Win32 semantics. And Qt doesn't close the handle or change state. So the thread is leaked suspended. Correct.
8928: 
8929: Could `QThread::wait(0)` on a suspended thread ever return true? No, the thread hasn't exited. Could `isFinished()` become true? Only if finish() runs, which requires the thread body to run. No. So permanent.
8930: 
8931: Could we call `QThread::terminate()`? It would work (TerminateThread on suspended thread terminates it), but prohibited. So the only safe-by-prohibition path is unavailable.
8932: 
8933: Thus F-37 is genuinely BLOCKED for QThread.
8934: 
8935: Now, is there a way to avoid ever entering the ResumeThread failure by pre-creating the thread? No.
8936: 
8937: Could we reduce probability by retrying start()? After ResumeThread failure, threadState==Running, so `start()` returns immediately (guard `if (threadState == Running) return;`). So retry is a no-op. Confirms unrecoverable.
8938: 
8939: Great, I can cite this: `QThread::start()` has `if (d->threadState == QThreadPrivate::Running) return;` — so a second start() cannot recover a suspended thread.
8940: 
8941: This is a strong, source-verified argument. Include it.
8942: 
8943: Also for F-38: `finish()` sets `threadState = Finishing`, emits `finished`, then `Finished`, then `CloseHandle` if no waiters. So `finished` precedes native exit and handle close. And `isFinished()` is true at `Finished` before CloseHandle. Confirmed from fetched source. Cite.
8944: 
8945: Also note: `finished` is emitted from within `finish()` which runs in the worker thread (for normal termination), so the queued GUI delivery is asynchronous. Good.
8946: 
8947: Now F-39: Let me be precise about Python `sqlite3.connect`. It accepts `database` as path-like; `uri=True` for URI filenames. It does not accept a file descriptor/HANDLE. (CPython's `sqlite3.connect` signature: `connect(database, timeout=5.0, detect_types=0, isolation_level='', check_same_thread=True, factory=sqlite3.Connection, cached_statements=128, uri=False)`.) So no handle binding. I'll state this as VERIFIED from Python docs knowledge / and note "documented API; not executed". Actually I should be careful: I didn't fetch the Python docs. The user provided the docs URL as review material. I can rely on the documented signature; it's well-established. Mark as "VERIFIED (documented API)" but note not executed. Alternatively fetch the docs. Let me not over-fetch; I'll mark it VERIFIED from the documented stdlib API and state the limits.
8948: 
8949: Hmm, to be rigorous, maybe I should fetch the Python sqlite3 docs to confirm no fd support. The user provided the URL. But it's a minor point; the signature is stable. I'll state it as "documented; the connect() API takes a path/path-like or URI, not an OS handle." I'm confident.
8950: 
8951: Now let me think about whether the plan should *recommend* Option B or remain neutral. Alice says "Explicitly evaluate, without preselection." I'll evaluate all, then give a recommendation qualified: "If a Mission amendment is authorized, Option B is the only alternative that removes the unrecoverable native-thread state; it is not automatically compatible with M03 and requires the listed amendments. Otherwise the plan is BLOCKED." I'll avoid "preselecting" by clearly labeling it as conditional recommendation, not a decision.
8952: 
8953: Also note: Option B has its own residual: `threading.Thread` non-daemon + a callable that never returns → interpreter exit blocks (unbounded) at `threading._shutdown()`. The diagnostics callable is bounded (verified by docstring: synchronous, short, bounded; no I/O beyond read-only metadata). But "bounded" is an assertion, not a hard timeout. If the callable hangs, close guard blocks GUI close, and process exit waits. That's a bounded-task assumption. Also cancellation cannot interrupt a hung callable (no cooperative cancellation in the collector). M03 explicitly has no cancellation/timeout. So the residual is "a hung callable blocks shutdown" — same as M03's existing behavior; acceptable within M03's bounded-task contract. Document it.
8954: 
8955: Also Option B: `threading.Thread` is not a QObject; the "worker emits signals" contract in M03 §4 ("The worker emits typed signals") would need reinterpretation: the worker could call a thread-safe mailbox/callback and the controller polls or uses a Qt signal emitted from the controller on the GUI thread via `QMetaObject.invokeMethod`/a queued connection from a QObject bridge. Actually you can still emit a Qt signal from a Python thread if the QObject lives in the GUI thread? Qt signals can be emitted from any thread; with `Qt.QueuedConnection` (auto), the slot runs in the receiver's thread. But the emitting object's thread affinity matters for auto-connection resolution. If the worker is a plain Python object (not QObject), it can't emit Qt signals. You'd need a QObject bridge (e.g., a `_WorkerSignals(QObject)` living in GUI thread, with methods called from the worker thread that emit signals). Emitting a signal from a non-affinity thread is allowed; Qt posts a queued event to the receiver. So the design: a `QObject` signal bridge created on the GUI thread; worker (Python thread) calls `bridge.started.emit(run_id)` etc. This preserves GUI-thread slot delivery. But it changes M03 §4's "worker QObject moved to a QThread" wording and the R1 cleanup pattern (`thread.finished -> worker.deleteLater`). So amendments needed. Good detail.
8956: 
8957: Alternatively, the worker thread could use `QMetaObject.invokeMethod(controller, "_on_worker_started", Qt.QueuedConnection, ...)`. Either way, a Qt bridge is needed. Document.
8958: 
8959: Now let me also address the "entry confirmation" for Option B: the worker target function sets `entry_latch` then acquires dispatch lock. But there's a subtle race: the thread could be created but not scheduled for a long time. `entry_latch` eventually sets (no permanent suspension). A bounded wait can't *prove* it won't be scheduled later, but since the OS thread is runnable (not suspended), it will be scheduled unless the process is starved; and cancellation still works because the dispatch lock check happens before the callable. If we cancel before the worker acquires the lock, the worker later sees CANCELLED and skips. If the worker never runs, it never calls the callable (at-most-once holds), and `join()` at shutdown will wait for it — but a runnable-but-never-scheduled thread will eventually run and exit. So no permanent leak. This is the key advantage over QThread's suspended state.
8960: 
8961: But note: `threading.Thread.start()` can raise `RuntimeError` — deterministic. After it returns, the thread is started; Python's `_started` event is set. Good.
8962: 
8963: Now, "no callable may execute after cancellation wins": with the lock, yes. But what about the window between `PENDING→DISPATCHED` (lock released) and the actual function call? Once DISPATCHED is written, cancellation cannot win; the callable will execute (it's already committed). So "after cancellation wins" cannot happen. Correct.
8964: 
8965: Now, the plan's state machine must also map to M03 JobState transitions:
8966: - PREPARED → RUNNING (on entry/dispatch confirmation).
8967: - PREPARED → INDETERMINATE (launch failure, cancellation before dispatch, no-entry).
8968: - RUNNING → PASSED/FAILED/INDETERMINATE.
8969: No PREPARED→FAILED. No CANCELLED job state.
8970: 
8971: Now, the persistence interaction: M04 requires PREPARED committed before worker launch. If PREPARED persist fails → do not launch (no thread created). That's before the dispatch state machine. Good. Then RUNNING persisted after `started` consumed. Terminal persisted atomically with audit.
8972: 
8973: Now, one more F-38 nuance: "Preserve mailbox publication before completion signaling." The current M03 worker emits `succeeded(run_id, result)` directly; no mailbox. M04 R9 plan introduces a mailbox (a thread-safe store of the outcome) so that the controller can apply the *actual* outcome even if signals are crossed/lost. The finalization state machine must read the mailbox, not trust the signal payload. Good.
8974: 
8975: Now let me write the plan.
8976: 
8977: I must keep it readable. I'll use headings 1-14. Include tables. Be concise but complete. This will be maybe 4000-6000 words. That's acceptable given the task.
8978: 
8979: Let me draft.
8980: 
8981: I need to include:
8982: 1. Repository and canonical-document identity.
8983: 2. Complete F-37..F-42 disposition matrix.
8984: 3. QThread vs alternative execution architecture analysis.
8985: 4. Formal worker entry, cancellation and dispatch state machine.
8986: 5. Native completion and idempotent finalization sequence.
8987: 6. GUI close and application/interpreter shutdown analysis.
8988: 7. SQLite path, handle and WAL/SHM threat-model analysis.
8989: 8. Deterministic vs native integration test matrix.
8990: 9. Updated AC/test/evidence traceability.
8991: 10. Updated 27-path matrix and scope expansion.
8992: 11. Updated CI evidence and G8 status.
8993: 12. M03/M04 contract amendments and required Owner decisions.
8994: 13. Remaining blockers, residuals and stop conditions.
8995: 14. Explicit implementation and approval gates.
8996: 
8997: Let me make sure to include the 22 ACs mapping (at least a compact table). I have the exact AC text from Mission 04. I'll produce a compact traceability table with AC ID, short requirement, planned test(s), paths, evidence. That's a lot; I'll compress.
8998: 
8999: Also include F-01..F-36 preservation statement (not re-list all, but state preserved and traceable; the user says "PRESERVE all F-01 through F-36 decisions"). I'll state they are preserved by reference to R9.3 §A and the matrix, and note I did not re-open them except where F-37..F-42 supersede. But "Do not assume a previous plan's technical conclusion is correct merely because it was marked resolved" — I should note that F-01..F-36 are carried forward as prior decisions but are outside this revision's re-validation scope; any that depend on the execution primitive (F-30, F-31, F-32, F-35, F-36) are re-opened transitively if Option B is chosen. Good.
9000: 
9001: Actually F-30/F-31/F-32/F-35 relate to start()/moveToThread/latch — if Option B is chosen, those findings become obsolete/rewritten. I should explicitly note this dependency. That's important: F-31 (moveToThread returns bool), F-32 (silent start failure), F-30 (pre-start vs ambiguous start), F-35 (entry latch) are all QThread-specific. If Option B, they're superseded by the threading.Thread design. So they're "preserved as history but not applicable under Option B." Good nuance.
9002: 
9003: Let me include a "carry-forward dependency" note.
9004: 
9005: Now, regarding the 27-path matrix: I'll reproduce it with corrections. Row 24 AC-031 typo → replace with canonical AC-012, AC-016, AC-018, AC-022 (and T31). Also note row 22 job_controller AC-008/010/011/017/018. Row 23 main_window AC-006/007/016/022. Row 25 test_job_controller. Row 26 test_ui_smoke. Row 27 test_job_center_page (proposed).
9006: 
9007: Let me also make sure to identify that `job_center_page.py` (MODIFY) is in the approved 6 MODIFY paths, and `test_job_center_page.py` (MODIFY) is the 27th proposed. Good.
9008: 
9009: Now, the "27-path scope" includes test_job_center_page.py. The Owner Approval v1.2.0 approves 26. So 27 is NOT GRANTED. Confirmed.
9010: 
9011: Now CI: G8. The R9.3 E.6 had G1-G7; Alice now references G8. I'll define G8 as "exact-SHA repository-quality CI green" and mark BLOCKED. Actually G8 might have been added in R9.3; I'll define it explicitly as the CI gate. Wait, R9.3 E.6 listed G1-G7, and F-40 says "G8 remains BLOCKED". Perhaps G8 was added in R9.3 for CI. I'll present G1-G8 with G8 = exact-SHA repository-quality Check green. Good.
9012: 
9013: Let me also note the validator unit tests skipped because the validate step fails first (workflow steps are sequential; failure stops subsequent steps). VERIFIED from workflow file lines 34-43.
9014: 
9015: Now, the plan must not claim tests passed. I'll explicitly say all tests PLANNED/NOT EXECUTED.
9016: 
9017: Let me write the final answer now. I'll aim for precision and structure.
9018: 
9019: One more consideration: The user says "Do not claim to be the project owner or to have owner approval." I'll state "planner; no owner authority; technical approval NOT GRANTED."
9020: 
9021: Let me also include the exact evidence labels on claims.
9022: 
9023: Let me write.
9024: 
9025: I'll structure with a short evidence legend at top.
9026: 
9027: Draft the F-37..F-42 matrix:
9028: 
9029: | Finding | R9.3 status | R9.4 status | Basis | Required action |
9030: | F-37 | OPEN BLOCKER | BLOCKED (QThread); conditionally resolvable only by Option B | Qt 6.12 source VERIFIED | Owner decision on primitive |
9031: | F-38 | OPEN BLOCKER | PARTIALLY RESOLVED (state machine defined); QThread native-exit proof unprovable → subsumed BLOCKED | Qt finish() source VERIFIED | finalize under chosen primitive |
9032: | F-39 | PARTIALLY RESOLVED | PARTIALLY RESOLVED / residual NOT APPROVED | stdlib sqlite3 API + sqlite WAL docs | Owner risk acceptance or mitigation |
9033: | F-40 | BLOCKED VERIFIED | BLOCKED (CI-REPORTED) | CI run IDs | separate repair |
9034: | F-41 | RESOLVED PLAN ONLY | RESOLVED AT PLAN LEVEL ONLY | prior mapping + correction | none until execution |
9035: | F-42 | OPEN BLOCKER | BLOCKED (QThread quarantine unsafe) | interpreter finalization + Qt destructor | Owner decision |
9036: 
9037: Good.
9038: 
9039: Now let me write the whole thing.
9040: 
9041: I should mention the exact Qt source line anchors I verified. The fetched file shows:
9042: - `QThread::start`: sets Running before CreateThread; `if (!d->handle) { qErrnoWarning("Failed to create thread"); d->threadState = NotStarted; return; }`; `if (ResumeThread(d->handle) == (DWORD) -1) { qErrnoWarning("Failed to resume new thread"); }` with no state change.
9043: - `if (d->threadState == QThreadPrivate::Running) return;` guard.
9044: - `QThreadPrivate::finish`: `d->threadState = Finishing; emit finished; sendPostedEvents(DeferredDelete); ... d->threadState = Finished; if (!d->waiters) { CloseHandle(d->handle); d->handle = 0; }`.
9045: - `QThreadPrivate::wait`: WaitForSingleObject on handle; WAIT_OBJECT_0 → true.
9046: 
9047: I'll cite these as "v6.12.0 qthread_win.cpp (fetched this session)". The line numbers from the URL 389-481 correspond roughly to start/finish; I'll avoid precise line numbers since the raw fetch doesn't number lines, but I can cite function names. The user gave lines 389-481; I'll reference "QThread::start / QThreadPrivate::finish / QThreadPrivate::wait" by name.
9048: 
9049: Now write.
9050: 
9051: Also: For Option B, the "compatibility with accepted M03" must list all required contract amendments explicitly:
9052: - M03 §4 bullet "Execute the registered callable in one dedicated Qt worker thread using a worker QObject moved to a QThread." → change to "one dedicated worker thread using Python threading.Thread (non-daemon), with a GUI-thread QObject signal bridge."
9053: - M03 §4 bullet "Connect cleanup to the real thread-finished signal." → change to "join()/is_alive() completion."
9054: - M03 §4 bullet "Keep strong references to the QThread and worker until the thread has actually finished." → "Python Thread and worker refs until join proves exit."
9055: - M03 §3.3 "Never use QThread.terminate()." → keep (no terminate).
9056: - M04 AC-017 wording "never run in the Qt worker thread" → "never run in the worker thread".
9057: - M04 §2 / §3.3 "worker thread" generic — OK.
9058: - `domain/job_models.py` docstrings ("one dedicated Qt worker thread", `JobExecutorKind` docstring) → module docstring is outside allowlist → scope expansion.
9059: - `job_controller.py` module docstring (in allowlist) → update.
9060: - `diagnostics.py` — no change (callable is thread-agnostic).
9061: - Tests that reference `QThread`/`_worker`/`_thread` internals (test_job_controller.py) → rewrite; in allowlist.
9062: - `test_ui_smoke.py` imports `QThread` — only imports; may not need change, but the close guard test may. In allowlist.
9063: 
9064: Also note: M03 is OWNER ACCEPTED / CLOSED v1.0.3. Amending it requires a new version (v1.0.4) and Owner approval; the M03 contract is the behavioral baseline. This is a significant governance action, not a planner decision.
9065: 
9066: Also note: M04 Mission v0.1.0 says "one dedicated Qt worker thread"? Let me check: Mission 04 §3.3 "The worker emits typed success/failure signals" — actually Mission 04 §3.3 says "Subsequent state changes are persisted by the GUI-thread controller after it consumes the actual worker signal." Mission 04 §4.2 non-goals "No ... parallel worker". Mission 04 AC-017 explicitly "Qt worker thread". So AC-017 is the explicit Qt reference. Also Mission 04 §2 bullet "The diagnostics worker executes the fixed M02 collector and receives no UI object." No "Qt" there. So AC-017 is the key M04 wording to amend. And the M03 "worker QObject moved to QThread" is the key M03 wording.
9067: 
9068: Good.
9069: 
9070: Now let me write the final response. I'll be thorough but avoid unnecessary repetition.
9071: 
9072: I'll also add a "What I did not do" line: no files edited, no tests run, no git, no MCP.
9073: 
9074: Let me produce the answer.
9075: 
9076: # QUANTFORGE — WB1-M04 READ-ONLY PLAN, REVISION 9.4
9077: 
9078: **Agent:** qf-planner (read-only)
9079: **Mode:** STRICT READ-ONLY
9080: **Plan status:** **BLOCKED** — no complete safe execution-primitive design exists inside the currently approved 27-path scope. See §2, §3, §13.
9081: **Technical approval:** **NOT GRANTED**
9082: **Owner approval of 27-path scope:** **NOT GRANTED**
9083: **Implementation:** **NOT STARTED** · **Tests:** **NOT EXECUTED** · **qf-implementer:** **NOT ENABLED**
9084: 
9085: **Evidence legend:** `VERIFIED` = inspected in this session from repository source or the exact Qt 6.12.0 source; `CI-REPORTED` = supplied run metadata, not re-run; `HISTORICAL` = prior accepted checkpoint; `UNVERIFIED` = asserted but not independently provable here; `BLOCKED`; `NOT APPROVED`.
9086: 
9087: ---
9088: 
9089: ## 1. Repository and canonical-document identity
9090: 
9091: | Item | Value | Evidence |
9092: |---|---|---|
9093: | Working tree | `C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD` | VERIFIED (session cwd) |
9094: | Branch | `assistant/direct-development` | USER-REPORTED / UNVERIFIED (no shell) |
9095: | Development HEAD | `2db4c4e63b58874d1d5dc71fb5a9dddab7e4776d` | CI-REPORTED (`Run #237/#238` head) |
9096: | `main` | `2cfe5ce1151132b0f4874fb70b87c3206d8543ca` | USER-REPORTED / UNVERIFIED |
9097: | Mission | `QF-WB1-M04-001` v0.1.0 — **DRAFT / OWNER REVIEW REQUIRED / NOT APPROVED** | VERIFIED (`QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md:3-5`) |
9098: | Owner Approval Record | `QF-WB1-M04-AUTH-001` v1.2.0 — approves **22 ACs + 26 paths** (20 CREATE + 6 MODIFY) | VERIFIED (`..._OWNER_APPROVAL_FA.md:4-5,27,47,59`) |
9099: | Execution Addendum | `QF-WB1-M04-EXEC-ADD-001` v1.0.2 — execution-method only; 26 paths immutable | VERIFIED (`QF-WB1-M04-EXECUTION-ADDENDUM-001.md:4-5,37,53`) |
9100: | M03 baseline | `QF-WB1-M03-001` v1.0.3 — **OWNER ACCEPTED / CLOSED**; §4 mandates “a worker QObject moved to a QThread” | VERIFIED (`QUANTFORGE_WORKBENCH_STAGE_1_MISSION_03_FA.md:5,140,144`) |
9101: | Governance | `DEVELOPMENT_AND_VALIDATION_GOVERNANCE.md` (QF-GOV-002, QF-AGENT-009); `TECHNICAL_DECISION_AUTHORITY_AND_EVIDENCE_GOVERNANCE.md` v1.0.0 | VERIFIED |
9102: | Primary report | `SESSION_ARCHIVE/2026-12-15/session-69d89056-…md` | VERIFIED (file read) |
9103: | Previous plan | `SESSION_ARCHIVE/2026-12-15/session-0858d03e-…md` | VERIFIED (file read) |
9104: 
9105: **Source inspected this session (not executed):** `job_controller.py` (515 lines), `ui/main_window.py` close guard (`:440-455`), `domain/job_models.py` transition table (`:82-93`) and record invariants (`:173-256`), `app.py`, `diagnostics.py`, `tests/workbench/test_job_controller.py` (707 lines), `test_ui_smoke.py`, `test_job_center_page.py`; Mission 03/04, Owner Approval, Addendum, both governance documents; `.github/workflows/repository-quality.yml`; `tools/repository-quality/validate_repository.py` (resolution logic).
9106: 
9107: **Qt source inspected this session:** `qtbase v6.12.0 src/corelib/thread/qthread_win.cpp` (fetched, read-only) — `QThread::start`, `QThreadPrivate::start`, `QThreadPrivate::finish`, `QThreadPrivate::wait`.
9108: 
9109: **M03 lifecycle facts (VERIFIED):** `PREPARED→RUNNING, PREPARED→INDETERMINATE`; `RUNNING→{PASSED,FAILED,INDETERMINATE}`; all terminal states immutable; `PASSED` requires started_at+finished_at+duration+result; `INDETERMINATE` requires finished_at and no result; `QThread.terminate()` forbidden (`M03 §3.3`). **M04 AC-017 literal wording:** “Database operations never run in the **Qt worker thread**” (`Mission04:228`).
9110: 
9111: ---
9112: 
9113: ## 2. Complete F-37 … F-42 disposition matrix
9114: 
9115: | Finding | R9.3 state | R9.4 state | Determinative evidence | Required action |
9116: |---|---|---|---|---|
9117: | **F-37** ResumeThread failure / no-entry ambiguity | OPEN — BLOCKER | **BLOCKED (QThread primitive is unrecoverable)** | Qt6.12 `start()` sets `Running` *before* `CreateThread`; on `CreateThread` failure → `NotStarted`; on `ResumeThread()==-1` it logs **and leaves `Running` unchanged**; `if (threadState==Running) return;` makes retry a no-op | Owner decision on execution primitive (§3, §12) |
9118: | **F-38** Native completion & idempotent finalization | OPEN — BLOCKER | **PARTIALLY RESOLVED** — architecture-agnostic idempotent state machine defined; QThread “native exit proven” is not achievable with public API (subsumed by F-37/F-42) | Qt `finish()` sets `Finishing→emit finished→DeferredDelete→Finished→CloseHandle`; `finished` and `isFinished()` both precede OS-thread exit | Finalize under chosen primitive (§5) |
9119: | **F-39** SQLite path identity / TOCTOU / WAL-SHM | PARTIALLY RESOLVED | **PARTIALLY RESOLVED — residual NOT APPROVED** | `sqlite3.connect()` takes path/path-like/URI, **not** an OS handle; path string does not bind file identity; `-wal` is persistent state | Owner risk acceptance or approved scope change (§7, §12) |
9120: | **F-40** Current CI & PR evidence | BLOCKED — VERIFIED | **BLOCKED (CI-REPORTED)** | Runs #237/#238 FAILURE; PR #2 OPEN/UNMERGED | Separate governance repair (§11) |
9121: | **F-41** AC/test/evidence traceability | RESOLVED AT PLAN LEVEL ONLY | **RESOLVED AT PLAN LEVEL ONLY** | Mapping defects corrected (incl. non-existent `AC-031`) | None until execution (§9) |
9122: | **F-42** Quarantine is not safe shutdown | OPEN — BLOCKER | **BLOCKED** | Qt warns destroying a *running* QThread can crash; module global does not prove retention through Python interpreter finalization; suspended thread can never exit | Owner decision (§6, §12) |
9123: 
9124: **Carry-forward dependency (important):** F-01…F-36 are preserved as prior decisions, **but** F-30 (pre-start vs ambiguous `start()`), F-31 (`moveToThread` bool), F-32 (silent `start()` failure) and F-35 (entry latch) are **QThread-specific** and are therefore *transitively re-opened* if Option B (non-Qt thread) is selected. They are preserved as history and superseded only by an explicit primitive change.
9125: 
9126: ---
9127: 
9128: ## 3. QThread versus alternative execution architecture
9129: 
9130: ### 3.1 Verified QThread failure taxonomy (Qt 6.12.0, Windows)
9131: 
9132: | Stage | Qt 6.12 behaviour | Observable? | Recoverable with public API? |
9133: |---|---|---|---|
9134: | `start()` sets `threadState=Running` | before `CreateThread` | — | — |
9135: | `CreateThread` fails | `qErrnoWarning`; `threadState=NotStarted`; return | `isRunning()==False`, `isFinished()==False` | Yes — deterministic pre-start failure |
9136: | `ResumeThread()==-1` | `qErrnoWarning`; **state stays `Running`**; native thread remains `CREATE_SUSPENDED` | `isRunning()==True` (misleading); no `started`/`finished` | **No** |
9137: | second `start()` on suspended thread | `if (threadState==Running) return;` | no effect | **No** |
9138: | `wait(0)` on suspended thread | `WaitForSingleObject` never signals | always `False` | no |
9139: | `terminate()` | `TerminateThread` + `finish()` | would work | **Prohibited** (M03 §3.3; Alice) |
9140: | destroy QThread while `Running` | Qt documents crash risk | — | **No** |
9141: 
9142: **Consequence (VERIFIED):** after a ResumeThread failure there is a permanently suspended native thread that (a) reports `isRunning()==True`, (b) never emits `started`/`finished`, (c) can never be resumed or re-started, (d) can never be waited on, (e) cannot be safely destroyed, and (f) can only be removed by forbidden `terminate()`. A cancellation token cannot help because the worker body never executes the check. **`isRunning()` is not evidence of entry; no timeout distinguishes “never scheduled” from “scheduled later”, because a suspended thread is never scheduled at all.**
9143: 
9144: ### 3.2 Option A — Retain QThread and define a fully safe lifecycle
9145: 
9146: | Property | Assessment |
9147: |---|---|
9148: | Startup-failure semantics | CreateThread → observable `NotStarted`/`isFinished()==False` (deterministic). ResumeThread → `Running` + permanently suspended (unbounded). |
9149: | Delayed scheduling | Normal case safe; failure case is not “delayed”, it is *never*. |
9150: | Entry confirmation | Only `started` signal or a worker-set latch inside the thread body — neither can fire while suspended. |
9151: | Cancellation race | Lock-guarded dispatch works *only if the worker runs*; the suspended case never reaches the check. |
9152: | Callable-at-most-once proof | Holds in both cases (suspended ⇒ callable never runs). |
9153: | Completion proof | `finished` + successful `wait()` in the normal case; **no proof** in the suspended case. |
9154: | Shutdown | **Unprovable.** No safe destroy, no wait, no terminate. A module-global reference cannot be proven to survive Python interpreter finalization. |
9155: | GUI-thread blocking risk | Avoidable in normal case with `wait(0)` polling; the suspended case spins forever. |
9156: | Testability | A fake test calling `Worker.run()` directly **does not** exercise a real suspended Windows thread; only native integration could. |
9157: | M03 compatibility | Fully compatible (it *is* the M03 design). |
9158: | Scope change | None. |
9159: | **Verdict** | **BLOCKED** — F-37 and F-42 cannot be satisfied. |
9160: 
9161: ### 3.3 Option B — Python `threading.Thread` (stdlib)
9162: 
9163: | Property | Assessment |
9164: |---|---|
9165: | Startup-failure semantics | `Thread.start()` raises `RuntimeError` on failure → **catchable, deterministic**, settle INDETERMINATE, no thread. |
9166: | Delayed scheduling | A started thread is runnable; there is **no permanently-suspended state**. It will eventually be scheduled or the process exits. |
9167: | Entry confirmation | `entry_latch` (threading.Event) set as the first worker action; bounded eventual, never permanent. |
9168: | Cancellation race | Single `threading.Lock` over `{PENDING, DISPATCHED, CANCELLED}`; the PENDING→DISPATCHED vs PENDING→CANCELLED transition is the linearization point. |
9169: | Callable-at-most-once proof | Exactly one lock-holding transition may write DISPATCHED; after that, cancellation cannot win. |
9170: | Completion proof | `is_alive()==False` / `join(0)==True` proves `run()` returned and Python thread state torn down; `join()` (no timeout) is the full sync. |
9171: | Shutdown | Non-daemon thread joined by `threading._shutdown()` at interpreter exit; the close guard prevents GUI close while active; a *hung* callable would block exit (same bounded-task assumption as M03). |
9172: | GUI-thread blocking risk | None: `start()`, `join(0)`, `is_alive()` do not block the GUI. |
9173: | Testability | Real deterministic threading tests; no QThread native lifetime. |
9174: | **M03 compatibility** | **NO, as written.** M03 §4 mandates “a worker QObject moved to a QThread” and “connect cleanup to the real thread-finished signal”; AC-017 says “Qt worker thread”; `job_models.py` docstrings say “Qt worker thread”. |
9175: | Required changes | M03 §4 amendment (Owner); M04 AC-017 wording amendment (Owner); `domain/job_models.py` docstring (**outside 27 paths**); a GUI-thread `QObject` signal bridge to preserve queued GUI slot delivery; rewrite of QThread-internal tests. |
9176: | **Verdict** | Technically the only primitive that removes the unrecoverable state, but **BLOCKED pending Owner/Mission amendment**. Not automatically compatible with M03. |
9177: 
9178: ### 3.4 Option C — other approved-dependency architectures
9179: 
9180: | Candidate | Result |
9181: |---|---|
9182: | `QThreadPool`/`QRunnable` | Uses QThread internally → same CreateThread/ResumeThread path; `waitForDone()` at shutdown blocks forever on a suspended thread; M03 forbids thread pools. **Reject.** |
9183: | `concurrent.futures.ThreadPoolExecutor` | Python threads (Option B conflicts) + pool lifecycle; M03 forbids thread pools. **Reject as worse than B.** |
9184: | `multiprocessing` / `subprocess` | Forbidden (M03 §6; M04 §4.2 “no subprocess”). **Reject.** |
9185: | `QtConcurrent` / `QFuture` | Built on QThreadPool; no guarantee it is in the approved PySide6 surface; same failure path. **Reject.** |
9186: | Synchronous GUI call | Violates M03 worker-thread contract and blocks UI. **Reject.** |
9187: 
9188: **Conclusion:** **No complete safe design exists within the currently approved scope.** This plan therefore reports **BLOCKED** rather than inventing a workaround. A conditional recommendation (not a decision): if an Owner-approved amendment is granted, Option B is the only alternative that eliminates the unrecoverable suspended-native-thread state; otherwise Option A cannot be approved on F-37/F-42.
9189: 
9190: ---
9191: 
9192: ## 4. Formal worker entry, cancellation and dispatch state machine
9193: 
9194: ### 4.1 Controller run lifecycle (M03-preserving)
9195: 
9196: `PREPARED → START_PENDING → DISPATCH_CONFIRMED → RUNNING → TERMINAL_PERSISTED → FINALIZING → SETTLED`
9197: 
9198: with legal settle edges: `PREPARED→INDETERMINATE` (launch/no-entry/cancel-before-dispatch), `RUNNING→{PASSED,FAILED,INDETERMINATE}`. **No** `PREPARED→FAILED`; **no** invented `CANCELLED` `JobState` (M03 §3.3 unchanged). Internal dispatch-cancel is **not** a Job state.
9199: 
9200: ### 4.2 Dispatch state (guarded by one `threading.Lock`)
9201: 
9202: `PENDING → DISPATCHED` (dispatch wins) **xor** `PENDING → CANCELLED` (cancellation wins). `DISPATCHED` is terminal for cancellation; `CANCELLED` is terminal for dispatch. The callable is invoked **only** by the branch that observed `PENDING` and wrote `DISPATCHED` while holding the lock.
9203: 
9204: ### 4.3 Linearization point (exact)
9205: 
9206: The lock-protected compare-and-set on `PENDING`. Whichever of {worker dispatch, controller cancel} acquires the lock first wins; the loser observes the result and performs no callable invocation.
9207: 
9208: ### 4.4 Race table
9209: 
9210: | Interleaving | Outcome | Callable? |
9211: |---|---|---|
9212: | cancel before lock | CANCELLED | never |
9213: | dispatch before cancel | DISPATCHED | exactly once |
9214: | simultaneous | lock serializes; one winner | winner-determined |
9215: | cancel after DISPATCHED | cancel returns “already dispatched” | exactly once |
9216: | duplicate completion | ignored (terminal finality) | — |
9217: | completion after cancel | must not overwrite; settle INDETERMINATE only via the legal PREPARED edge | never |
9218: 
9219: ### 4.5 Distinct lifecycle events and their *only* valid evidence
9220: 
9221: | Event | Valid evidence | Invalid evidence |
9222: |---|---|---|
9223: | native thread created | `Thread.start()` returned / `CreateThread` success | `isRunning()` |
9224: | native thread resumed | (Qt-internal; not observable) | `isRunning()` |
9225: | Python/Qt worker entry observed | `entry_latch` set inside the worker body | `isRunning()`, `isFinished()`, timeout alone |
9226: | callable dispatched | dispatch lock state `DISPATCHED` | started signal alone |
9227: | callable returned | mailbox outcome published | `finished` alone |
9228: | native thread fully exited | `join()` success (B) / successful `wait()` (A, normal case only) | `isFinished()`, `finished` delivery, timeout |
9229: 
9230: **At-most-once proof:** the DISPATCHED transition is the sole gate; a second dispatch is impossible, and a cancellation that wins precludes any dispatch.
9231: 
9232: ---
9233: 
9234: ## 5. Native completion and idempotent finalization sequence
9235: 
9236: ### 5.1 Verified Qt completion ordering (Qt 6.12.0)
9237: 
9238: `QThreadPrivate::finish()` executes: `threadState=Finishing` → `emit finished` → `sendPostedEvents(DeferredDelete)` → TLS shutdown → dispatcher teardown → `threadState=Finished` → `if (!waiters) { CloseHandle(handle); handle=0; }` → (thread function returns). Therefore **`finished` and `isFinished()` both occur before the OS thread exits**, and the handle may already be closed before any GUI-thread `wait(0)`.
9239: 
9240: ### 5.2 Idempotent finalization state machine (architecture-agnostic)
9241: 
9242: `ACTIVE → COMPLETION_OBSERVED → MAILBOX_READ → TERMINAL_STATE_APPLIED(if persistence) → FINISHED_OBSERVED → NATIVE_EXIT_CONFIRMED → REFS_RELEASED → IDLE`
9243: 
9244: Rules:
9245: 1. `active_run_id` is released **only** at `NATIVE_EXIT_CONFIRMED`.
9246: 2. Mailbox outcome is published **before** any completion signal.
9247: 3. Terminal persistence + audit is one transaction **before** `FINISHED_OBSERVED`; failure ⇒ preserve in-memory outcome, mark NOT SAVED, storage DEGRADED, do **not** fabricate persisted state.
9248: 4. Every transition is keyed by `run_id`; duplicate/crossed notifications are no-ops (no double terminal transition, no duplicate audit).
9249: 5. No unbounded GUI wait, no busy-spin; GUI uses a `QTimer` tick (e.g. 0–10 ms).
9250: 6. `wait(0)` is a **probe only**: `True` ⇒ native exit proven (when the handle is still valid); `False` ⇒ schedule another tick. If the probe can never become `True` (suspended thread), the run is **not** finalized and the reference is **not** released — this is the F-37/F-42 BLOCKED residual, not a success.
9251: 7. For Option B: `join(0)`/`is_alive()` replace `wait(0)`; `join(0)==True` proves Python-thread completion and is the release gate.
9252: 
9253: ### 5.3 Under Option A
9254: The normal-path sequence is definable, but the “`wait(0)` stays `False` forever” branch has **no safe terminating action** without forbidden `terminate()`/destroy. Therefore F-38 is **PARTIALLY RESOLVED** and its completion guarantee is **BLOCKED** by F-37.
9255: 
9256: ### 5.4 Under Option B
9257: `is_alive()==False` / `join(0)==True` is a provable, non-blocking completion probe; release is unambiguous. Terminal persistence failure is handled per §5.2 rule 3 without blocking release.
9258: 
9259: ---
9260: 
9261: ## 6. GUI close and application/interpreter shutdown analysis
9262: 
9263: | Concern | Option A (QThread) | Option B (threading.Thread) |
9264: |---|---|---|
9265: | Close guard (`main_window.py:451-454`) | `is_active()` true while `_active_run_id` set; close rejected. In the suspended case `is_active()` can remain true **forever** → the app can never be closed normally. | `is_active()` clears only after `join(0)`/`is_alive()` proves exit; a runnable thread always eventually exits. |
9266: | Destroy running worker while referenced | Qt warns/crashes; no safe destroy. | Python thread object can be retained safely; non-daemon joined at exit. |
9267: | Suspended thread resume into finalized runtime | **Possible/unprovable** — thread never runs, but QThread destruction risk remains. | Not applicable. |
9268: | Unbounded wait during GUI shutdown | Would occur if `wait()` used; forbidden. | `join(0)` non-blocking; close guard prevents close until exit. |
9269: | Forced termination | Forbidden. | Forbidden. |
9270: | Interpreter finalization | A module-global reference does **not** prove retention through Python/PySide6 finalization → QThread may be destroyed while `Running` → crash risk. **BLOCKED.** | `threading._shutdown()` joins non-daemon threads; a hung callable blocks exit (bounded-task assumption, same as M03). |
9271: | `os._exit()` / process-kill / forced cleanup | **Rejected explicitly.** | **Rejected explicitly.** |
9272: 
9273: **Verdict:** Option A cannot prove safe GUI/interpreter shutdown (F-42 **BLOCKED**). Option B provides a defensible shutdown story, conditional on the M03/AC-017 amendments and the stated bounded-callable assumption.
9274: 
9275: ---
9276: 
9277: ## 7. SQLite path, handle and WAL/SHM threat model
9278: 
9279: ### 7.1 Path identity and TOCTOU (VERIFIED limits)
9280: 
9281: - `sqlite3.connect(database, …, uri=False)` accepts a **path/path-like** (or a `file:` URI with `uri=True`); it does **not** accept an already-open Windows `HANDLE`/file descriptor. Therefore SQLite performs its own `CreateFile` on the path.
9282: - Consequence: `os.open(directory)` + `fstat()` before/after `connect()` does **not** prove SQLite opened the same file object; a resolved absolute path string does **not** bind filesystem identity. A replacement/rename/reparse swap between validation and `connect()` is a real TOCTOU window.
9283: - `Path.resolve(strict=False)` canonicalisation reduces but does not eliminate the window.
9284: 
9285: ### 7.2 Would a Win32 `CreateFile` handle help?
9286: Only if SQLite’s connection were bound to that handle. With the approved stdlib interface it is **not**. Using `ctypes`/Win32 to open the DB would create a second handle that does not constrain SQLite’s own open; it cannot prevent the relevant replacement reliably and would add an unapproved mechanism. **No handle-binding claim is made.**
9287: 
9288: ### 7.3 WAL / SHM lifecycle (VERIFIED from SQLite WAL semantics)
9289: 
9290: - `-wal` may persist after an unclean final close and is **part of persistent database state**; it must **not** be deleted, renamed, discarded or treated as disposable.
9291: - `-shm` is normally removed on last connection close but may persist after a crash; its existence must **not** cause rejection.
9292: - Do **not** perform destructive cleanup before SQLite has opened and recovered the database.
9293: 
9294: ### 7.4 Sidecar behaviour matrix (planned; fail-closed)
9295: 
9296: | Condition | Required behaviour |
9297: |---|---|
9298: | existing regular `-wal` | allow; SQLite recovery runs |
9299: | existing regular `-shm` | allow |
9300: | directory at sidecar path | fail closed with a typed storage-path error; no deletion |
9301: | symlink/reparse at sidecar | fail closed; do not follow; no deletion (residual: SQLite may follow — documented) |
9302: | inaccessible sidecar | fail closed (SQLite error surfaced) |
9303: | interrupted prior process | allow SQLite recovery; no delete |
9304: | recovery failure | fail closed; non-zero exit; no recreate/truncate/downgrade |
9305: 
9306: ### 7.5 Threat-model boundary (explicit)
9307: 
9308: The accepted local threat model **assumes** a single Windows user with no adversarial concurrent process under the same account; this is an **assumption, not a technical guarantee**. Any residual requiring the exclusion of a same-account process is **NOT APPROVED** until the Owner gives explicit risk disposition. AC-001 evidence is **partial** if the Windows reparse-point test is skipped.
9309: 
9310: ---
9311: 
9312: ## 8. Deterministic versus native integration test matrix
9313: 
9314: | Test class | Determinism | What it can prove | What it cannot prove |
9315: |---|---|---|---|
9316: | Fake controller/worker unit tests | deterministic | state-machine transitions, dispatch/cancel linearization, idempotent finalization, persistence rollback | real Windows thread entry, ResumeThread failure, native exit |
9317: | Fake “`Worker.run()` called directly” | deterministic | callable-once logic only | anything about a real suspended QThread |
9318: | Real `threading.Thread` tests (Option B) | deterministic | start-failure raise, entry latch, cancel race, `join(0)` completion | OS-kernel teardown beyond Python `join()` |
9319: | Real QThread normal-path integration | native | normal `started/finished`, `wait()` success, cleanup | the ResumeThread failure path (cannot be forced deterministically without private/Win32 hooks) |
9320: | Windows reparse-point test | native (Windows only) | symlink/junction rejection | non-Windows; **skipped ⇒ SKIPPED, never PASS** |
9321: | Windows GUI persistence/restart | native (Windows only) | AC-020 | — |
9322: 
9323: **Rule:** a fake test that calls `Worker.run()` does **not** prove real suspended-thread recovery. No test in this plan has been executed.
9324: 
9325: ---
9326: 
9327: ## 9. Updated AC / test / evidence traceability
9328: 
9329: All 22 canonical ACs are preserved **verbatim in meaning**. Mapping is plan-level only; **no test executed**.
9330: 
9331: | AC | Requirement (abridged, Mission text) | Planned tests | Primary paths | Evidence |
9332: |---|---|---|---|---|
[Output truncated. Continue reading with offset: 9333]

---

## Assistant

_Thinking:_

I now have the full R9.4 content. Let me read 9333-9400 to see the AC table and path matrix beginning.

**Tool: read**

**Input:**
```json
{
  "limit": 70,
  "offset": 9333,
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER\\SESSION_ARCHIVE\\2026-12-15\\session-d5e5d0f6-dfb8-432c-ad18-269264e49edc.md"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-15\session-d5e5d0f6-dfb8-432c-ad18-269264e49edc.md, lines 9333-9402
9333: | 001 | DB only at approved LOCALAPPDATA path, outside repo; no DB/WAL/SHM under worktree | T01, T01b, T01c | `sqlite_database.py` | EV-01 |
9334: | 002 | pinned stdlib sqlite3, pragmas, all DB calls GUI thread | T02, T17, T29 | `sqlite_database.py`, `job_controller.py` | EV-02, EV-17 |
9335: | 003 | schema v1 transactional; unknown/newer fail closed | T03, T03b | `sqlite_migrations.py` | EV-03, EV-04 |
9336: | 004 | three tables, indexes, constraints, user_version | T04 | `sqlite_migrations.py` | EV-04 |
9337: | 005 | fixed typed/ranged settings; reject invalid | T05 | `settings_service.py`, `settings.py` | EV-05 |
9338: | 006 | settings + audit atomic, survive restart | T06 | `sqlite_settings_repository.py` | EV-06 |
9339: | 007 | Settings dialog last-page/window-size; no nav change | T07 | `settings_dialog.py`, `main_window.py` | EV-07 |
9340: | 008 | every real run persisted with unique id/timestamps/safe result | T08, T09 | `sqlite_job_run_repository.py` | EV-08 |
9341: | 009 | M03 transition matrix + terminal finality | T09, T09b | `sqlite_job_run_repository.py` | EV-09 |
9342: | 010 | PREPARED committed before worker; failure ⇒ zero invocations | T10 | `job_controller.py` | EV-10 |
9343: | 011 | transition + audit one transaction | T11 | `sqlite_job_run_repository.py` | EV-11 |
9344: | 012 | all rows stored; UI ≤ latest 50 | T12 | repository + controller | EV-12 |
9345: | 013 | stale PREPARED/RUNNING → INDETERMINATE + recovery event, no fabricated data | **T13** (startup recovery only) | `workbench_services.py` | EV-13 |
9346: | 014 | fixed allowlisted event types/payloads, UTC-aware | T14 | `audit_events.py`, `sqlite_audit_repository.py` | EV-14 |
9347: | 015 | audit UPDATE/DELETE rejected (application-level) | T15 | `sqlite_audit_repository.py` | EV-15 |
9348: | 016 | read-only viewer newest 200, no edit/delete/export | T16 | `audit_log_dialog.py` | EV-16 |
9349: | 017 | **DB never in the Qt worker thread; workers receive no DB/service/UI refs** | **T17, T29 only** (thread-identity + worker-isolation) | `job_controller.py`, `ports.py` | EV-17 |
9350: | 018 | startup/job/settings failures visible, fail-closed, no memory fallback | T18 | `app.py`, `workbench_services.py` | EV-18 |
9351: | 019 | M01/M02/M03 regression clean, no semantic drift | T19 | all | EV-19 |
9352: | 020 | Windows baseline + persist Job across restart | T20 (manual) | `app.py` | EV-20 |
9353: | 021 | no new dependency/network/process/secrets/repo-write/trading | T21 | — | EV-21 |
9354: | 022 | storage status separate from Runtime Health; no capability marked implemented | T22 | `job_center_page.py` | EV-22 |
9355: 
9356: **F-41 corrections enforced:**
9357: - **AC-017** maps **only** to T17 (thread identity) and T29 (worker isolation). No persistence test is mislabelled as AC-017 evidence.
9358: - **AC-013** maps **only** to actual startup-recovery tests (T13), never to a launch-failure test.
9359: - **T33d** is a `start()` launch-failure test and is **not** startup recovery.
9360: - **T32f / T32g** remain two distinct latch-failure paths (pre-callable failure vs callable-entry failure).
9361: - **Matrix defect corrected:** R9.3 row 24 (`job_center_page.py`) listed a non-existent `AC-031`; the canonical mapping is AC-012, AC-016, AC-018, AC-022 (and T31).
9362: 
9363: ---
9364: 
9365: ## 10. Updated 27-path matrix and separately identified scope expansion
9366: 
9367: The 26 Owner-approved paths are unchanged (20 CREATE + 6 MODIFY, `Mission04:269-305`). The 27th is a **Mission v0.2.0 proposal only**.
9368: 
9369: | # | Path | Op | AC / tests |
9370: |---|---|---|---|
9371: | 1 | `src/quantforge_workbench/application/__init__.py` | C | structural |
9372: | 2 | `application/ports.py` | C | 002,008,014,018,022 |
9373: | 3 | `application/settings_service.py` | C | 005,006,007,018 |
9374: | 4 | `application/workbench_services.py` | C | 013,018,020 |
9375: | 5 | `domain/audit_events.py` | C | 014,015 |
9376: | 6 | `domain/settings.py` | C | 005 |
9377: | 7 | `infrastructure/__init__.py` | C | structural |
9378: | 8 | `infrastructure/sqlite_database.py` | C | 001,002,003 |
9379: | 9 | `infrastructure/sqlite_migrations.py` | C | 003,004 |
9380: | 10 | `infrastructure/sqlite_job_run_repository.py` | C | 008,011,012 |
9381: | 11 | `infrastructure/sqlite_settings_repository.py` | C | 005,006 |
9382: | 12 | `infrastructure/sqlite_audit_repository.py` | C | 014,015,016 |
9383: | 13 | `ui/dialogs/__init__.py` | C | structural |
9384: | 14 | `ui/dialogs/settings_dialog.py` | C | 006,007 |
9385: | 15 | `ui/dialogs/audit_log_dialog.py` | C | 016 |
9386: | 16 | `tests/workbench/test_sqlite_database.py` | C | 001–004 |
9387: | 17 | `tests/workbench/test_settings_service.py` | C | 005–007 |
9388: | 18 | `tests/workbench/test_job_run_persistence.py` | C | 008,009,011,012 |
9389: | 19 | `tests/workbench/test_audit_log.py` | C | 014–016 |
9390: | 20 | `tests/workbench/test_workbench_services.py` | C | 013,018,022 |
9391: | 21 | `src/quantforge_workbench/app.py` | M | 018,020 |
9392: | 22 | `job_controller.py` | M | 008,010,011,017,018 |
9393: | 23 | `ui/main_window.py` | M | 006,007,016,022 |
9394: | 24 | `ui/pages/job_center_page.py` | M | 012,016,018,022 (corrected) |
9395: | 25 | `tests/workbench/test_job_controller.py` | M | 010,011,017 |
9396: | 26 | `tests/workbench/test_ui_smoke.py` | M | 007,016,019,022 |
9397: | 27 | `tests/workbench/test_job_center_page.py` | M | **PROPOSED v0.2.0 — NOT APPROVED** |
9398: 
9399: ### SCOPE EXPANSION REQUIRED — NOT APPROVED (only if Option B is selected)
9400: 
9401: | Item | Why | Status |
9402: |---|---|---|
[Output truncated. Continue reading with offset: 9403]

---

## Assistant

_Thinking:_

Now I have the full R9.4 plan. Now I must produce Revision 9.5 addressing F-43..F-47, preserving F-37..F-42, and re-evaluating everything.

Key new technical questions:

F-43: Thread.join() returns None. Need to correct completion contract. Distinguish join() invocation, return, is_alive(), native OS termination, Python thread cleanup.

F-44: join(0)/is_alive() may enter unbounded native join path on Windows. Need exact CPython 3.14.7 call chain: threading.Thread.is_alive() → ThreadHandle.is_done() → _thread._is_done? Let's recall.

In CPython 3.13+, threading.Thread was reimplemented with a `_ThreadHandle` class in Lib/threading.py. The handle holds a `_thread.lock` (lock acquired by the thread at start, released at thread exit by PyThreadState cleanup). Let me recall exact CPython 3.13/3.14 code.

In Python 3.13, `threading.py` introduced `_ThreadHandle`:

```python
class _ThreadHandle:
    # Need to set this in the child thread to be able to join...
    def __init__(self, thread, lock):
        self._thread = thread
        self._lock = lock
        self._started = False
        self._is_done = False

    def _set_done(self):
        self._is_done = True
        self._lock.release()

    def is_done(self):
        if self._is_done:
            return True
        if not self._lock.acquire(False):
            return False
        self._lock.release()
        return True
```

Hmm, actually I recall:

```python
    def is_done(self):
        if self._is_done:
            return True
        if not self._lock.acquire(False):
            return False
        self._lock.release()
        return True
```

Wait — the lock is acquired by the child thread at startup (in `_bootstrap_inner` via `_thread._make_thread_handle`?). Actually in 3.13, `_thread.start_new_thread` was changed: `threading.Thread.start()` calls `_thread.start_joinable_thread(self._bootstrap, handle=handle)`, and the handle's lock is held by the new thread and released when the thread exits (via `PyThreadState` clearing? Actually the lock is released in `_bootstrap_inner`'s finally? Let me recall.)

I believe CPython 3.13 added `_thread.start_joinable_thread(func, args, kwargs, handle=...)` where handle is a `_thread._ThreadHandle` (a C type). And `_thread._ThreadHandle` has `join()`, `is_done()`, and `_set_done()`.

The `ThreadHandle` C implementation in Modules/_threadmodule.c:

```c
static PyObject *
ThreadHandle_is_done(ThreadHandleObject *self, PyObject *Py_UNUSED(ignored))
{
    if (self->joinable) {
        ...
    }
}
```

Hmm. Let me actually recall the design: In 3.13, `_thread._ThreadHandle` wraps a `PyThread_ident_t`? There's `ThreadHandle_join`, `ThreadHandle_is_done`, `ThreadHandle_set_done`.

Actually I recall the relevant details from the CPython PR "gh-117344: Use a new thread handle API" by Sam Gross (3.13). The `_thread` module gained:

- `_thread.start_joinable_thread(func, args=(), kwargs=None, *, daemon=True, handle=None)`
- `_thread._ThreadHandle` type with methods `join(timeout=None)`, `is_done()`, `set_done()` (private?).

And `threading.py`:

```python
class Thread:
    def __init__(...):
        ...
        self._handle = None

    def start(self):
        ...
        with _active_limbo_lock:
            _limbo[self] = self
        try:
            # Start the thread
            _start_joinable_thread(self._bootstrap, handle=self._handle,
                                   daemon=self.daemon)
        except Exception:
            with _active_limbo_lock:
                del _limbo[self]
            raise
        self._started.wait()
```

Hmm, F-45 quotes:

```python
    try:
        _start_joinable_thread(...)
    except Exception:
        ...
        raise

    self._started.wait()
```

So yes, `_started.wait()` is outside try/except — a BaseException (KeyboardInterrupt) during `_started.wait()` would propagate while the native thread was created and may still run. That's F-45.

For F-43/F-44: `Thread.is_alive()` in 3.13+:

```python
    def is_alive(self):
        assert self._initialized, "Thread.__init__() not called"
        if self._is_stopped or not self._started.is_set():
            return False
        self._wait_for_tstate_lock(False)
        return not self._is_stopped
```

Hmm, that's the 3.12 version. In 3.13 it changed:

```python
    def is_alive(self):
        assert self._initialized, "Thread.__init__() not called"
        if self._is_stopped or not self._started.is_set():
            return False
        if self._handle.is_done():
            self._is_stopped = True
        return not self._is_stopped
```

And `join`:

```python
    def join(self, timeout=None):
        ...
        self._handle.join(timeout)
```

And `_ThreadHandle.join(timeout)` in C:

```c
static PyObject *
ThreadHandle_join(ThreadHandleObject *self, PyObject *args)
{
    ...
    if (self->thread_is_done) {
        Py_RETURN_NONE;
    }
    ...
    PyThread_join_thread(self->thread);
    self->thread_is_done = true;
    Py_RETURN_NONE;
}
```

Hmm, does `join(0)` call `PyThread_join_thread` unconditionally? In CPython 3.13 `_threadmodule.c`:

```c
static PyObject *
ThreadHandle_join(ThreadHandleObject *self, PyObject *args)
{
    PyObject *timeout_obj = Py_None;
    if (!PyArg_ParseTuple(args, "|O:join", &timeout_obj)) {
        return NULL;
    }
    if (self->joinable) {
        if (timeout_obj == Py_None) {
            PyThread_join_thread(self->thread);
        }
        else {
            ...
        }
    }
}
```

Actually the key detail Alice asserts (F-44): "when the thread-exiting event is already signalled, the internal is_done/join path can call join_thread(), which reaches Windows WaitForSingleObject(INFINITE)."

Let me think about `ThreadHandle_is_done` implementation. In `_threadmodule.c` (3.13/3.14):

```c
static PyObject *
ThreadHandle_is_done(ThreadHandleObject *self, PyObject *Py_UNUSED(ignored))
{
    if (self->thread_is_done) {
        Py_RETURN_TRUE;
    }
    // ...
    if (PyThread_is_thread_done(self->thread)) { ... }
}
```

Hmm. Actually I recall the C code:

```c
static PyObject *
ThreadHandle_is_done(ThreadHandleObject *self, PyObject *Py_UNUSED(ignored))
{
    if (self->thread_is_done) {
        Py_RETURN_TRUE;
    }
    int is_done = PyThread_acquire_lock_timed(self->lock, 0, 0) == PY_LOCK_ACQUIRED;
    ...
}
```

Hmm, there are two possible implementations: lock-based or event-based.

Actually, let me recall the real design more concretely. In 3.13, `_ThreadHandle` is implemented in C with:

```c
typedef struct {
    PyObject_HEAD
    PyThread_type_lock lock;   // held by the thread until it exits
    unsigned long ident;
    int thread_is_done;
    int joinable;
    int py_errno;
} ThreadHandleObject;
```

`ThreadHandle_is_done`:
```c
static PyObject *
ThreadHandle_is_done(ThreadHandleObject *self, PyObject *Py_UNUSED(ignored))
{
    if (self->thread_is_done) {
        Py_RETURN_TRUE;
    }
    if (PyThread_acquire_lock_timed(self->lock, 0, 0) == PY_LOCK_ACQUIRED) {
        PyThread_release_lock(self->lock);
        self->thread_is_done = true;
        Py_RETURN_TRUE;
    }
    Py_RETURN_FALSE;
}
```

Hmm, but if it's lock-based, there's no infinite wait. Yet Alice says is_done/join path can call join_thread → WaitForSingleObject(INFINITE). Maybe in 3.14 it changed to use `PyThread_join_thread` with an event.

Let me recall CPython 3.14 `_threadmodule.c` more precisely. There's `ThreadHandle_join`:

```c
static PyObject *
ThreadHandle_join(ThreadHandleObject *self, PyObject *args)
{
    PyObject *timeout_obj = Py_None;
    if (!PyArg_ParseTuple(args, "|O:join", &timeout_obj)) {
        return NULL;
    }
    if (self->thread_is_done) {
        Py_RETURN_NONE;
    }
    if (self->joinable) {
        if (timeout_obj == Py_None) {
            PyThread_join_thread(self->thread);
            self->thread_is_done = true;
        }
        else {
            PyTime_t timeout;
            if (_PyTime_FromSecondsObject(&timeout, timeout_obj, _PyTime_ROUND_TIMEOUT) < 0) {
                return NULL;
            }
            if (timeout == 0) {
                // non-blocking check
                ...
            }
        }
    }
    Py_RETURN_NONE;
}
```

Hmm.

Actually, I recall that in 3.13, `_ThreadHandle` uses a `PyThread_type_lock` "done" lock, and `PyThread_acquire_lock_timed(lock, 0)` is non-blocking. But Alice's F-44 is quite specific about the call chain:

1. threading.Thread.is_alive()
2. ThreadHandle.is_done()
3. ThreadHandle_join()
4. join_thread()
5. PyThread_join_thread()
6. Windows WaitForSingleObject()

So in 3.14, `ThreadHandle.is_done()` may be implemented in Python (threading.py) as:

```python
    def is_done(self):
        if self._is_done:
            return True
        if self._lock.acquire(False):
            self._lock.release()
            return True
        return False
```

No, that's lock-based.

Alternatively, in 3.14, `_ThreadHandle` moved to Python in `threading.py`? Hmm, Alice says "Inspect exact CPython 3.14.7 sources: Lib/threading.py, Modules/_threadmodule.c, Python/thread_nt.h" and focus on "ThreadHandle.is_done()". That suggests `ThreadHandle` is a Python class in threading.py in 3.14, with `is_done()` implemented in Python, and `join()` implemented in Python calling `_thread._join_thread_handle` or similar.

Hmm. Let me think about the actual 3.14 code. I recall a change in 3.14 (gh-120300? or "gh-118908"?) where the thread handle was reworked so that `join()` is only called once and `is_done` uses `join`? Actually I recall a specific issue: "threading.Thread.is_alive() can block" — there was a bug where `is_alive()` called `_wait_for_tstate_lock(False)` which used `lock.acquire(False)` (non-blocking). But the new handle implementation might call `PyThread_join_thread` which on Windows does `WaitForSingleObject(handle, INFINITE)`.

Alice's claim: "In CPython 3.14.7, when the thread-exiting event is already signalled, the internal is_done/join path can call join_thread(), which reaches Windows WaitForSingleObject(INFINITE)."

I need to verify by fetching the exact sources. The user provided URLs and explicitly asked to inspect them. That's individual approval per my policy (webfetch permitted after user approves the individual request; the user requested these exact URLs). So I can webfetch the raw files.

Let me fetch:
- https://raw.githubusercontent.com/python/cpython/v3.14.7/Lib/threading.py
- https://raw.githubusercontent.com/python/cpython/v3.14.7/Modules/_threadmodule.c
- https://raw.githubusercontent.com/python/cpython/v3.14.7/Python/thread_nt.h

Note: does tag v3.14.7 exist? Today's date is Dec 2026; Python 3.14.7 would plausibly exist. The user gave the URL. Let's fetch.

Also for F-46, fetch:
- https://raw.githubusercontent.com/qt/qtbase/v6.12.0/src/corelib/thread/qthread.cpp
- https://raw.githubusercontent.com/qt/qtbase/v6.12.0/src/corelib/thread/qthread_win.cpp

I already have qthread_win.cpp from the R9.4 log (finish(), wait(), start()). But I need qthread.cpp for `QThread::wait()` fast-return when Finished, and destructor behavior. Let me fetch qthread.cpp.

These fetches are large. Let me do them one at a time (webfetch may truncate). Start with threading.py. Actually, threading.py is ~1200 lines; raw fetch returns full text possibly truncated with preview. I can request format text. Let's try.

Let me plan the fetches:
1. threading.py (3.14.7)
2. _threadmodule.c (3.14.7)
3. thread_nt.h (3.14.7)
4. qthread.cpp (6.12.0)
5. qthread_win.cpp (6.12.0) — maybe already have enough, but re-fetch for exactness of QThread::wait and destructor? Destructor is in qthread.cpp.

Let me start with threading.py.

I'll do parallel fetches? The instruction says make independent calls in same block. But large outputs may be truncated; doing them in parallel is fine. However, I need to read carefully. Let me do 2 at a time.

Actually, webfetch outputs may be truncated with a preview while full content retained in managed storage — but I can't read managed storage with read (it's not a file path?). Hmm, "Large text results may be replaced with a preview while the complete output is retained in managed storage." I can't access managed storage. So I need the relevant parts. I might fetch and get a preview only. Risky.

Alternative: fetch specific portions via GitHub's raw with line anchors impossible. Could use the GitHub HTML blob page which might be huge too.

Maybe better to rely on my knowledge plus the user's explicit description, and mark exact line-level claims as UNVERIFIED where I can't confirm. But the task demands "Inspect the exact Python 3.14.7 implementation and official documentation." I should attempt.

Let me try fetching threading.py; if output is too large, I'll get a preview and can then reason. Perhaps the tool returns full text for ~50KB. threading.py is ~1300 lines * ~50 chars = 65KB. Might be truncated.

Let me try. I'll fetch with format text.

Actually, maybe I can fetch a smaller, targeted resource: the CPython source on GitHub with `?plain=1#L...` won't reduce. Raw is the whole file.

Let me just try and see what comes back.

I'll fetch threading.py and _threadmodule.c in parallel.

I have the full Revision 9.4 plan. Now I must verify the new F-43/F-44/F-45 CPython 3.14.7 claims and the F-46 Qt 6.12.0 claims against exact upstream source. I'll fetch the specific upstream files the review names.



**Tool: webfetch**

**Input:**
```json
{
  "url": "https://raw.githubusercontent.com/python/cpython/v3.14.7/Lib/threading.py",
  "format": "text"
}
```

"""Thread module emulating a subset of Java's threading model."""

import os as _os
import sys as _sys
import _thread
import _contextvars

from time import monotonic as _time
from _weakrefset import WeakSet
from itertools import count as _count
try:
    from _collections import deque as _deque
except ImportError:
    from collections import deque as _deque

# Note regarding PEP 8 compliant names
#  This threading model was originally inspired by Java, and inherited
# the convention of camelCase function and method names from that
# language. Those original names are not in any imminent danger of
# being deprecated (even for Py3k),so this module provides them as an
# alias for the PEP 8 compliant names
# Note that using the new PEP 8 compliant names facilitates substitution
# with the multiprocessing module, which doesn't provide the old
# Java inspired names.

__all__ = ['get_ident', 'active_count', 'Condition', 'current_thread',
           'enumerate', 'main_thread', 'TIMEOUT_MAX',
           'Event', 'Lock', 'RLock', 'Semaphore', 'BoundedSemaphore', 'Thread',
           'Barrier', 'BrokenBarrierError', 'Timer', 'ThreadError',
           'setprofile', 'settrace', 'local', 'stack_size',
           'excepthook', 'ExceptHookArgs', 'gettrace', 'getprofile',
           'setprofile_all_threads','settrace_all_threads']

# Rename some stuff so "from threading import *" is safe
_start_joinable_thread = _thread.start_joinable_thread
_daemon_threads_allowed = _thread.daemon_threads_allowed
_allocate_lock = _thread.allocate_lock
_LockType = _thread.LockType
_thread_shutdown = _thread._shutdown
_make_thread_handle = _thread._make_thread_handle
_ThreadHandle = _thread._ThreadHandle
get_ident = _thread.get_ident
_get_main_thread_ident = _thread._get_main_thread_ident
_is_main_interpreter = _thread._is_main_interpreter
try:
    get_native_id = _thread.get_native_id
    _HAVE_THREAD_NATIVE_ID = True
    __all__.append('get_native_id')
except AttributeError:
    _HAVE_THREAD_NATIVE_ID = False
try:
    _set_name = _thread.set_name
except AttributeError:
    _set_name = None
ThreadError = _thread.error
try:
    _CRLock = _thread.RLock
except AttributeError:
    _CRLock = None
TIMEOUT_MAX = _thread.TIMEOUT_MAX
del _thread

# get thread-local implementation, either from the thread
# module, or from the python fallback

try:
    from _thread import _local as local
except ImportError:
    from _threading_local import local

# Support for profile and trace hooks

_profile_hook = None
_trace_hook = None

def setprofile(func):
    """Set a profile function for all threads started from the threading module.

    The func will be passed to sys.setprofile() for each thread, before its
    run() method is called.
    """
    global _profile_hook
    _profile_hook = func

def setprofile_all_threads(func):
    """Set a profile function for all threads started from the threading module
    and all Python threads that are currently executing.

    The func will be passed to sys.setprofile() for each thread, before its
    run() method is called.
    """
    setprofile(func)
    _sys._setprofileallthreads(func)

def getprofile():
    """Get the profiler function as set by threading.setprofile()."""
    return _profile_hook

def settrace(func):
    """Set a trace function for all threads started from the threading module.

    The func will be passed to sys.settrace() for each thread, before its run()
    method is called.
    """
    global _trace_hook
    _trace_hook = func

def settrace_all_threads(func):
    """Set a trace function for all threads started from the threading module
    and all Python threads that are currently executing.

    The func will be passed to sys.settrace() for each thread, before its run()
    method is called.
    """
    settrace(func)
    _sys._settraceallthreads(func)

def gettrace():
    """Get the trace function as set by threading.settrace()."""
    return _trace_hook

# Synchronization classes

Lock = _LockType

def RLock(*args, **kwargs):
    """Factory function that returns a new reentrant lock.

    A reentrant lock must be released by the thread that acquired it. Once a
    thread has acquired a reentrant lock, the same thread may acquire it again
    without blocking; the thread must release it once for each time it has
    acquired it.

    """
    if args or kwargs:
        import warnings
        warnings.warn(
            'Passing arguments to RLock is deprecated and will be removed in 3.15',
            DeprecationWarning,
            stacklevel=2,
        )
    if _CRLock is None:
        return _PyRLock(*args, **kwargs)
    return _CRLock(*args, **kwargs)

class _RLock:
    """This class implements reentrant lock objects.

    A reentrant lock must be released by the thread that acquired it. Once a
    thread has acquired a reentrant lock, the same thread may acquire it
    again without blocking; the thread must release it once for each time it
    has acquired it.

    """

    def __init__(self):
        self._block = _allocate_lock()
        self._owner = None
        self._count = 0

    def __repr__(self):
        owner = self._owner
        try:
            owner = _active[owner].name
        except KeyError:
            pass
        return "<%s %s.%s object owner=%r count=%d at %s>" % (
            "locked" if self.locked() else "unlocked",
            self.__class__.__module__,
            self.__class__.__qualname__,
            owner,
            self._count,
            hex(id(self))
        )

    def _at_fork_reinit(self):
        self._block._at_fork_reinit()
        self._owner = None
        self._count = 0

    def acquire(self, blocking=True, timeout=-1):
        """Acquire a lock, blocking or non-blocking.

        When invoked without arguments: if this thread already owns the lock,
        increment the recursion level by one, and return immediately. Otherwise,
        if another thread owns the lock, block until the lock is unlocked. Once
        the lock is unlocked (not owned by any thread), then grab ownership, set
        the recursion level to one, and return. If more than one thread is
        blocked waiting until the lock is unlocked, only one at a time will be
        able to grab ownership of the lock. There is no return value in this
        case.

        When invoked with the blocking argument set to true, do the same thing
        as when called without arguments, and return true.

        When invoked with the blocking argument set to false, do not block. If a
        call without an argument would block, return false immediately;
        otherwise, do the same thing as when called without arguments, and
        return true.

        When invoked with the floating-point timeout argument set to a positive
        value, block for at most the number of seconds specified by timeout
        and as long as the lock cannot be acquired.  Return true if the lock has
        been acquired, false if the timeout has elapsed.

        """
        me = get_ident()
        if self._owner == me:
            self._count += 1
            return 1
        rc = self._block.acquire(blocking, timeout)
        if rc:
            self._owner = me
            self._count = 1
        return rc

    __enter__ = acquire

    def release(self):
        """Release a lock, decrementing the recursion level.

        If after the decrement it is zero, reset the lock to unlocked (not owned
        by any thread), and if any other threads are blocked waiting for the
        lock to become unlocked, allow exactly one of them to proceed. If after
        the decrement the recursion level is still nonzero, the lock remains
        locked and owned by the calling thread.

        Only call this method when the calling thread owns the lock. A
        RuntimeError is raised if this method is called when the lock is
        unlocked.

        There is no return value.

        """
        if self._owner != get_ident():
            raise RuntimeError("cannot release un-acquired lock")
        self._count = count = self._count - 1
        if not count:
            self._owner = None
            self._block.release()

    def __exit__(self, t, v, tb):
        self.release()

    def locked(self):
        """Return whether this object is locked."""
        return self._block.locked()

    # Internal methods used by condition variables

    def _acquire_restore(self, state):
        self._block.acquire()
        self._count, self._owner = state

    def _release_save(self):
        if self._count == 0:
            raise RuntimeError("cannot release un-acquired lock")
        count = self._count
        self._count = 0
        owner = self._owner
        self._owner = None
        self._block.release()
        return (count, owner)

    def _is_owned(self):
        return self._owner == get_ident()

    # Internal method used for reentrancy checks

    def _recursion_count(self):
        if self._owner != get_ident():
            return 0
        return self._count

_PyRLock = _RLock


class Condition:
    """Class that implements a condition variable.

    A condition variable allows one or more threads to wait until they are
    notified by another thread.

    If the lock argument is given and not None, it must be a Lock or RLock
    object, and it is used as the underlying lock. Otherwise, a new RLock object
    is created and used as the underlying lock.

    """

    def __init__(self, lock=None):
        if lock is None:
            lock = RLock()
        self._lock = lock
        # Export the lock's acquire(), release(), and locked() methods
        self.acquire = lock.acquire
        self.release = lock.release
        self.locked = lock.locked
        # If the lock defines _release_save() and/or _acquire_restore(),
        # these override the default implementations (which just call
        # release() and acquire() on the lock).  Ditto for _is_owned().
        if hasattr(lock, '_release_save'):
            self._release_save = lock._release_save
        if hasattr(lock, '_acquire_restore'):
            self._acquire_restore = lock._acquire_restore
        if hasattr(lock, '_is_owned'):
            self._is_owned = lock._is_owned
        self._waiters = _deque()

    def _at_fork_reinit(self):
        self._lock._at_fork_reinit()
        self._waiters.clear()

    def __enter__(self):
        return self._lock.__enter__()

    def __exit__(self, *args):
        return self._lock.__exit__(*args)

    def __repr__(self):
        return "<Condition(%s, %d)>" % (self._lock, len(self._waiters))

    def _release_save(self):
        self._lock.release()           # No state to save

    def _acquire_restore(self, x):
        self._lock.acquire()           # Ignore saved state

    def _is_owned(self):
        # Return True if lock is owned by current_thread.
        # This method is called only if _lock doesn't have _is_owned().
        if self._lock.acquire(False):
            self._lock.release()
            return False
        else:
            return True

    def wait(self, timeout=None):
        """Wait until notified or until a timeout occurs.

        If the calling thread has not acquired the lock when this method is
        called, a RuntimeError is raised.

        This method releases the underlying lock, and then blocks until it is
        awakened by a notify() or notify_all() call for the same condition
        variable in another thread, or until the optional timeout occurs. Once
        awakened or timed out, it re-acquires the lock and returns.

        When the timeout argument is present and not None, it should be a
        floating-point number specifying a timeout for the operation in seconds
        (or fractions thereof).

        When the underlying lock is an RLock, it is not released using its
        release() method, since this may not actually unlock the lock when it
        was acquired multiple times recursively. Instead, an internal interface
        of the RLock class is used, which really unlocks it even when it has
        been recursively acquired several times. Another internal interface is
        then used to restore the recursion level when the lock is reacquired.

        """
        if not self._is_owned():
            raise RuntimeError("cannot wait on un-acquired lock")
        waiter = _allocate_lock()
        waiter.acquire()
        self._waiters.append(waiter)
        saved_state = self._release_save()
        gotit = False
        try:    # restore state no matter what (e.g., KeyboardInterrupt)
            if timeout is None:
                waiter.acquire()
                gotit = True
            else:
                if timeout > 0:
                    gotit = waiter.acquire(True, timeout)
                else:
                    gotit = waiter.acquire(False)
            return gotit
        finally:
            self._acquire_restore(saved_state)
            if not gotit:
                try:
                    self._waiters.remove(waiter)
                except ValueError:
                    pass

    def wait_for(self, predicate, timeout=None):
        """Wait until a condition evaluates to True.

        predicate should be a callable which result will be interpreted as a
        boolean value.  A timeout may be provided giving the maximum time to
        wait.

        """
        endtime = None
        waittime = timeout
        result = predicate()
        while not result:
            if waittime is not None:
                if endtime is None:
                    endtime = _time() + waittime
                else:
                    waittime = endtime - _time()
                    if waittime <= 0:
                        break
            self.wait(waittime)
            result = predicate()
        return result

    def notify(self, n=1):
        """Wake up one or more threads waiting on this condition, if any.

        If the calling thread has not acquired the lock when this method is
        called, a RuntimeError is raised.

        This method wakes up at most n of the threads waiting for the condition
        variable; it is a no-op if no threads are waiting.

        """
        if not self._is_owned():
            raise RuntimeError("cannot notify on un-acquired lock")
        waiters = self._waiters
        while waiters and n > 0:
            waiter = waiters[0]
            try:
                waiter.release()
            except RuntimeError:
                # gh-92530: The previous call of notify() released the lock,
                # but was interrupted before removing it from the queue.
                # It can happen if a signal handler raises an exception,
                # like CTRL+C which raises KeyboardInterrupt.
                pass
            else:
                n -= 1
            try:
                waiters.remove(waiter)
            except ValueError:
                pass

    def notify_all(self):
        """Wake up all threads waiting on this condition.

        If the calling thread has not acquired the lock when this method
        is called, a RuntimeError is raised.

        """
        self.notify(len(self._waiters))

    def notifyAll(self):
        """Wake up all threads waiting on this condition.

        This method is deprecated, use notify_all() instead.

        """
        import warnings
        warnings.warn('notifyAll() is deprecated, use notify_all() instead',
                      DeprecationWarning, stacklevel=2)
        self.notify_all()


class Semaphore:
    """This class implements semaphore objects.

    Semaphores manage a counter representing the number of release() calls minus
    the number of acquire() calls, plus an initial value. The acquire() method
    blocks if necessary until it can return without making the counter
    negative. If not given, value defaults to 1.

    """

    # After Tim Peters' semaphore class, but not quite the same (no maximum)

    def __init__(self, value=1):
        if value < 0:
            raise ValueError("semaphore initial value must be >= 0")
        self._cond = Condition(Lock())
        self._value = value

    def __repr__(self):
        cls = self.__class__
        return (f"<{cls.__module__}.{cls.__qualname__} at {id(self):#x}:"
                f" value={self._value}>")

    def acquire(self, blocking=True, timeout=None):
        """Acquire a semaphore, decrementing the internal counter by one.

        When invoked without arguments: if the internal counter is larger than
        zero on entry, decrement it by one and return immediately. If it is zero
        on entry, block, waiting until some other thread has called release() to
        make it larger than zero. This is done with proper interlocking so that
        if multiple acquire() calls are blocked, release() will wake exactly one
        of them up. The implementation may pick one at random, so the order in
        which blocked threads are awakened should not be relied on. There is no
        return value in this case.

        When invoked with blocking set to true, do the same thing as when called
        without arguments, and return true.

        When invoked with blocking set to false, do not block. If a call without
        an argument would block, return false immediately; otherwise, do the
        same thing as when called without arguments, and return true.

        When invoked with a timeout other than None, it will block for at
        most timeout seconds.  If acquire does not complete successfully in
        that interval, return false.  Return true otherwise.

        """
        if not blocking and timeout is not None:
            raise ValueError("can't specify timeout for non-blocking acquire")
        rc = False
        endtime = None
        with self._cond:
            while self._value == 0:
                if not blocking:
                    break
                if timeout is not None:
                    if endtime is None:
                        endtime = _time() + timeout
                    else:
                        timeout = endtime - _time()
                        if timeout <= 0:
                            break
                self._cond.wait(timeout)
            else:
                self._value -= 1
                rc = True
        return rc

    __enter__ = acquire

    def release(self, n=1):
        """Release a semaphore, incrementing the internal counter by one or more.

        When the counter is zero on entry and another thread is waiting for it
        to become larger than zero again, wake up that thread.

        """
        if n < 1:
            raise ValueError('n must be one or more')
        with self._cond:
            self._value += n
            self._cond.notify(n)

    def __exit__(self, t, v, tb):
        self.release()


class BoundedSemaphore(Semaphore):
    """Implements a bounded semaphore.

    A bounded semaphore checks to make sure its current value doesn't exceed its
    initial value. If it does, ValueError is raised. In most situations
    semaphores are used to guard resources with limited capacity.

    If the semaphore is released too many times it's a sign of a bug. If not
    given, value defaults to 1.

    Like regular semaphores, bounded semaphores manage a counter representing
    the number of release() calls minus the number of acquire() calls, plus an
    initial value. The acquire() method blocks if necessary until it can return
    without making the counter negative. If not given, value defaults to 1.

    """

    def __init__(self, value=1):
        super().__init__(value)
        self._initial_value = value

    def __repr__(self):
        cls = self.__class__
        return (f"<{cls.__module__}.{cls.__qualname__} at {id(self):#x}:"
                f" value={self._value}/{self._initial_value}>")

    def release(self, n=1):
        """Release a semaphore, incrementing the internal counter by one or more.

        When the counter is zero on entry and another thread is waiting for it
        to become larger than zero again, wake up that thread.

        If the number of releases exceeds the number of acquires,
        raise a ValueError.

        """
        if n < 1:
            raise ValueError('n must be one or more')
        with self._cond:
            if self._value + n > self._initial_value:
                raise ValueError("Semaphore released too many times")
            self._value += n
            self._cond.notify(n)


class Event:
    """Class implementing event objects.

    Events manage a flag that can be set to true with the set() method and reset
    to false with the clear() method. The wait() method blocks until the flag is
    true.  The flag is initially false.

    """

    # After Tim Peters' event class (without is_posted())

    def __init__(self):
        self._cond = Condition(Lock())
        self._flag = False

    def __repr__(self):
        cls = self.__class__
        status = 'set' if self._flag else 'unset'
        return f"<{cls.__module__}.{cls.__qualname__} at {id(self):#x}: {status}>"

    def _at_fork_reinit(self):
        # Private method called by Thread._after_fork()
        self._cond._at_fork_reinit()

    def is_set(self):
        """Return true if and only if the internal flag is true."""
        return self._flag

    def isSet(self):
        """Return true if and only if the internal flag is true.

        This method is deprecated, use is_set() instead.

        """
        import warnings
        warnings.warn('isSet() is deprecated, use is_set() instead',
                      DeprecationWarning, stacklevel=2)
        return self.is_set()

    def set(self):
        """Set the internal flag to true.

        All threads waiting for it to become true are awakened. Threads
        that call wait() once the flag is true will not block at all.

        """
        with self._cond:
            self._flag = True
            self._cond.notify_all()

    def clear(self):
        """Reset the internal flag to false.

        Subsequently, threads calling wait() will block until set() is called to
        set the internal flag to true again.

        """
        with self._cond:
            self._flag = False

    def wait(self, timeout=None):
        """Block until the internal flag is true.

        If the internal flag is true on entry, return immediately. Otherwise,
        block until another thread calls set() to set the flag to true, or until
        the optional timeout occurs.

        When the timeout argument is present and not None, it should be a
        floating-point number specifying a timeout for the operation in seconds
        (or fractions thereof).

        This method returns the internal flag on exit, so it will always return
        ``True`` except if a timeout is given and the operation times out, when
        it will return ``False``.

        """
        with self._cond:
            signaled = self._flag
            if not signaled:
                signaled = self._cond.wait(timeout)
            return signaled


# A barrier class.  Inspired in part by the pthread_barrier_* api and
# the CyclicBarrier class from Java.  See
# http://sourceware.org/pthreads-win32/manual/pthread_barrier_init.html and
# http://java.sun.com/j2se/1.5.0/docs/api/java/util/concurrent/
#        CyclicBarrier.html
# for information.
# We maintain two main states, 'filling' and 'draining' enabling the barrier
# to be cyclic.  Threads are not allowed into it until it has fully drained
# since the previous cycle.  In addition, a 'resetting' state exists which is
# similar to 'draining' except that threads leave with a BrokenBarrierError,
# and a 'broken' state in which all threads get the exception.
class Barrier:
    """Implements a Barrier.

    Useful for synchronizing a fixed number of threads at known synchronization
    points.  Threads block on 'wait()' and are simultaneously awoken once they
    have all made that call.

    """

    def __init__(self, parties, action=None, timeout=None):
        """Create a barrier, initialised to 'parties' threads.

        'action' is a callable which, when supplied, will be called by one of
        the threads after they have all entered the barrier and just prior to
        releasing them all. If a 'timeout' is provided, it is used as the
        default for all subsequent 'wait()' calls.

        """
        if parties < 1:
            raise ValueError("parties must be >= 1")
        self._cond = Condition(Lock())
        self._action = action
        self._timeout = timeout
        self._parties = parties
        self._state = 0  # 0 filling, 1 draining, -1 resetting, -2 broken
        self._count = 0

    def __repr__(self):
        cls = self.__class__
        if self.broken:
            return f"<{cls.__module__}.{cls.__qualname__} at {id(self):#x}: broken>"
        return (f"<{cls.__module__}.{cls.__qualname__} at {id(self):#x}:"
                f" waiters={self.n_waiting}/{self.parties}>")

    def wait(self, timeout=None):
        """Wait for the barrier.

        When the specified number of threads have started waiting, they are all
        simultaneously awoken. If an 'action' was provided for the barrier, one
        of the threads will have executed that callback prior to returning.
        Returns an individual index number from 0 to 'parties-1'.

        """
        if timeout is None:
            timeout = self._timeout
        with self._cond:
            self._enter() # Block while the barrier drains.
            index = self._count
            self._count += 1
            try:
                if index + 1 == self._parties:
                    # We release the barrier
                    self._release()
                else:
                    # We wait until someone releases us
                    self._wait(timeout)
                return index
            finally:
                self._count -= 1
                # Wake up any threads waiting for barrier to drain.
                self._exit()

    # Block until the barrier is ready for us, or raise an exception
    # if it is broken.
    def _enter(self):
        while self._state in (-1, 1):
            # It is draining or resetting, wait until done
            self._cond.wait()
        #see if the barrier is in a broken state
        if self._state < 0:
            raise BrokenBarrierError
        assert self._state == 0

    # Optionally run the 'action' and release the threads waiting
    # in the barrier.
    def _release(self):
        try:
            if self._action:
                self._action()
            # enter draining state
            self._state = 1
            self._cond.notify_all()
        except:
            #an exception during the _action handler.  Break and reraise
            self._break()
            raise

    # Wait in the barrier until we are released.  Raise an exception
    # if the barrier is reset or broken.
    def _wait(self, timeout):
        if not self._cond.wait_for(lambda : self._state != 0, timeout):
            #timed out.  Break the barrier
            self._break()
            raise BrokenBarrierError
        if self._state < 0:
            raise BrokenBarrierError
        assert self._state == 1

    # If we are the last thread to exit the barrier, signal any threads
    # waiting for the barrier to drain.
    def _exit(self):
        if self._count == 0:
            if self._state in (-1, 1):
                #resetting or draining
                self._state = 0
                self._cond.notify_all()

    def reset(self):
        """Reset the barrier to the initial state.

        Any threads currently waiting will get the BrokenBarrier exception
        raised.

        """
        with self._cond:
            if self._count > 0:
                if self._state == 0:
                    #reset the barrier, waking up threads
                    self._state = -1
                elif self._state == -2:
                    #was broken, set it to reset state
                    #which clears when the last thread exits
                    self._state = -1
            else:
                self._state = 0
            self._cond.notify_all()

    def abort(self):
        """Place the barrier into a 'broken' state.

        Useful in case of error.  Any currently waiting threads and threads
        attempting to 'wait()' will have BrokenBarrierError raised.

        """
        with self._cond:
            self._break()

    def _break(self):
        # An internal error was detected.  The barrier is set to
        # a broken state all parties awakened.
        self._state = -2
        self._cond.notify_all()

    @property
    def parties(self):
        """Return the number of threads required to trip the barrier."""
        return self._parties

    @property
    def n_waiting(self):
        """Return the number of threads currently waiting at the barrier."""
        # We don't need synchronization here since this is an ephemeral result
        # anyway.  It returns the correct value in the steady state.
        if self._state == 0:
            return self._count
        return 0

    @property
    def broken(self):
        """Return True if the barrier is in a broken state."""
        return self._state == -2

# exception raised by the Barrier class
class BrokenBarrierError(RuntimeError):
    pass


# Helper to generate new thread names
_counter = _count(1).__next__
def _newname(name_template):
    return name_template % _counter()

# Active thread administration.
#
# bpo-44422: Use a reentrant lock to allow reentrant calls to functions like
# threading.enumerate().
_active_limbo_lock = RLock()
_active = {}    # maps thread id to Thread object
_limbo = {}
_dangling = WeakSet()


# Main class for threads

class Thread:
    """A class that represents a thread of control.

    This class can be safely subclassed in a limited fashion. There are two ways
    to specify the activity: by passing a callable object to the constructor, or
    by overriding the run() method in a subclass.

    """

    _initialized = False

    def __init__(self, group=None, target=None, name=None,
                 args=(), kwargs=None, *, daemon=None, context=None):
        """This constructor should always be called with keyword arguments. Arguments are:

        *group* should be None; reserved for future extension when a ThreadGroup
        class is implemented.

        *target* is the callable object to be invoked by the run()
        method. Defaults to None, meaning nothing is called.

        *name* is the thread name. By default, a unique name is constructed of
        the form "Thread-N" where N is a small decimal number.

        *args* is a list or tuple of arguments for the target invocation. Defaults to ().

        *kwargs* is a dictionary of keyword arguments for the target
        invocation. Defaults to {}.

        *context* is the contextvars.Context value to use for the thread.
        The default value is None, which means to check
        sys.flags.thread_inherit_context.  If that flag is true, use a copy
        of the context of the caller.  If false, use an empty context.  To
        explicitly start with an empty context, pass a new instance of
        contextvars.Context().  To explicitly start with a copy of the current
        context, pass the value from contextvars.copy_context().

        If a subclass overrides the constructor, it must make sure to invoke
        the base class constructor (Thread.__init__()) before doing anything
        else to the thread.

        """
        assert group is None, "group argument must be None for now"
        if kwargs is None:
            kwargs = {}
        if name:
            name = str(name)
        else:
            name = _newname("Thread-%d")
            if target is not None:
                try:
                    target_name = target.__name__
                    name += f" ({target_name})"
                except AttributeError:
                    pass

        self._target = target
        self._name = name
        self._args = args
        self._kwargs = kwargs
        if daemon is not None:
            if daemon and not _daemon_threads_allowed():
                raise RuntimeError('daemon threads are disabled in this (sub)interpreter')
            self._daemonic = daemon
        else:
            self._daemonic = current_thread().daemon
        self._context = context
        self._ident = None
        if _HAVE_THREAD_NATIVE_ID:
            self._native_id = None
        self._os_thread_handle = _ThreadHandle()
        self._started = Event()
        self._initialized = True
        # Copy of sys.stderr used by self._invoke_excepthook()
        self._stderr = _sys.stderr
        self._invoke_excepthook = _make_invoke_excepthook()
        # For debugging and _after_fork()
        _dangling.add(self)

    def _after_fork(self, new_ident=None):
        # Private!  Called by threading._after_fork().
        self._started._at_fork_reinit()
        if new_ident is not None:
            # This thread is alive.
            self._ident = new_ident
            assert self._os_thread_handle.ident == new_ident
            if _HAVE_THREAD_NATIVE_ID:
                self._set_native_id()
        else:
            # Otherwise, the thread is dead, Jim.  _PyThread_AfterFork()
            # already marked our handle done.
            pass

    def __repr__(self):
        assert self._initialized, "Thread.__init__() was not called"
        status = "initial"
        if self._started.is_set():
            status = "started"
        if self._os_thread_handle.is_done():
            status = "stopped"
        if self._daemonic:
            status += " daemon"
        if self._ident is not None:
            status += " %s" % self._ident
        return "<%s(%s, %s)>" % (self.__class__.__name__, self._name, status)

    def start(self):
        """Start the thread's activity.

        It must be called at most once per thread object. It arranges for the
        object's run() method to be invoked in a separate thread of control.

        This method will raise a RuntimeError if called more than once on the
        same thread object.

        """
        if not self._initialized:
            raise RuntimeError("thread.__init__() not called")

        if self._started.is_set():
            raise RuntimeError("threads can only be started once")

        with _active_limbo_lock:
            _limbo[self] = self

        if self._context is None:
            # No context provided
            if _sys.flags.thread_inherit_context:
                # start with a copy of the context of the caller
                self._context = _contextvars.copy_context()
            else:
                # start with an empty context
                self._context = _contextvars.Context()

        try:
            # Start joinable thread
            _start_joinable_thread(self._bootstrap, handle=self._os_thread_handle,
                                   daemon=self.daemon)
        except Exception:
            with _active_limbo_lock:
                del _limbo[self]
            raise
        self._started.wait()  # Will set ident and native_id

    def run(self):
        """Method representing the thread's activity.

        You may override this method in a subclass. The standard run() method
        invokes the callable object passed to the object's constructor as the
        target argument, if any, with sequential and keyword arguments taken
        from the args and kwargs arguments, respectively.

        """
        try:
            if self._target is not None:
                self._target(*self._args, **self._kwargs)
        finally:
            # Avoid a refcycle if the thread is running a function with
            # an argument that has a member that points to the thread.
            del self._target, self._args, self._kwargs

    def _bootstrap(self):
        # Wrapper around the real bootstrap code that ignores
        # exceptions during interpreter cleanup.  Those typically
        # happen when a daemon thread wakes up at an unfortunate
        # moment, finds the world around it destroyed, and raises some
        # random exception *** while trying to report the exception in
        # _bootstrap_inner() below ***.  Those random exceptions
        # don't help anybody, and they confuse users, so we suppress
        # them.  We suppress them only when it appears that the world
        # indeed has already been destroyed, so that exceptions in
        # _bootstrap_inner() during normal business hours are properly
        # reported.  Also, we only suppress them for daemonic threads;
        # if a non-daemonic encounters this, something else is wrong.
        try:
            self._bootstrap_inner()
        except:
            if self._daemonic and _sys is None:
                return
            raise

    def _set_ident(self):
        self._ident = get_ident()

    if _HAVE_THREAD_NATIVE_ID:
        def _set_native_id(self):
            self._native_id = get_native_id()

    def _set_os_name(self):
        if _set_name is None or not self._name:
            return
        try:
            _set_name(self._name)
        except OSError:
            pass

    def _bootstrap_inner(self):
        try:
            self._set_ident()
            if _HAVE_THREAD_NATIVE_ID:
                self._set_native_id()
            self._set_os_name()
            self._started.set()
            with _active_limbo_lock:
                _active[self._ident] = self
                del _limbo[self]

            if _trace_hook:
                _sys.settrace(_trace_hook)
            if _profile_hook:
                _sys.setprofile(_profile_hook)

            try:
                self._context.run(self.run)
            except:
                self._invoke_excepthook(self)
        finally:
            self._delete()

    def _delete(self):
        "Remove current thread from the dict of currently running threads."
        with _active_limbo_lock:
            del _active[get_ident()]
            # There must not be any python code between the previous line
            # and after the lock is released.  Otherwise a tracing function
            # could try to acquire the lock again in the same thread, (in
            # current_thread()), and would block.

    def join(self, timeout=None):
        """Wait until the thread terminates.

        This blocks the calling thread until the thread whose join() method is
        called terminates -- either normally or through an unhandled exception
        or until the optional timeout occurs.

        When the timeout argument is present and not None, it should be a
        floating-point number specifying a timeout for the operation in seconds
        (or fractions thereof). As join() always returns None, you must call
        is_alive() after join() to decide whether a timeout happened -- if the
        thread is still alive, the join() call timed out.

        When the timeout argument is not present or None, the operation will
        block until the thread terminates.

        A thread can be join()ed many times.

        join() raises a RuntimeError if an attempt is made to join the current
        thread as that would cause a deadlock. It is also an error to join() a
        thread before it has been started and attempts to do so raises the same
        exception.

        """
        if not self._initialized:
            raise RuntimeError("Thread.__init__() not called")
        if not self._started.is_set():
            raise RuntimeError("cannot join thread before it is started")
        if self is current_thread():
            raise RuntimeError("cannot join current thread")

        # the behavior of a negative timeout isn't documented, but
        # historically .join(timeout=x) for x<0 has acted as if timeout=0
        if timeout is not None:
            timeout = max(timeout, 0)

        self._os_thread_handle.join(timeout)

    @property
    def name(self):
        """A string used for identification purposes only.

        It has no semantics. Multiple threads may be given the same name. The
        initial name is set by the constructor.

        """
        assert self._initialized, "Thread.__init__() not called"
        return self._name

    @name.setter
    def name(self, name):
        assert self._initialized, "Thread.__init__() not called"
        self._name = str(name)
        if get_ident() == self._ident:
            self._set_os_name()

    @property
    def ident(self):
        """Thread identifier of this thread or None if it has not been started.

        This is a nonzero integer. See the get_ident() function. Thread
        identifiers may be recycled when a thread exits and another thread is
        created. The identifier is available even after the thread has exited.

        """
        assert self._initialized, "Thread.__init__() not called"
        return self._ident

    if _HAVE_THREAD_NATIVE_ID:
        @property
        def native_id(self):
            """Native integral thread ID of this thread, or None if it has not been started.

            This is a non-negative integer. See the get_native_id() function.
            This represents the Thread ID as reported by the kernel.

            """
            assert self._initialized, "Thread.__init__() not called"
            return self._native_id

    def is_alive(self):
        """Return whether the thread is alive.

        This method returns True just before the run() method starts until just
        after the run() method terminates. See also the module function
        enumerate().

        """
        assert self._initialized, "Thread.__init__() not called"
        return self._started.is_set() and not self._os_thread_handle.is_done()

    @property
    def daemon(self):
        """A boolean value indicating whether this thread is a daemon thread.

        This must be set before start() is called, otherwise RuntimeError is
        raised. Its initial value is inherited from the creating thread; the
        main thread is not a daemon thread and therefore all threads created in
        the main thread default to daemon = False.

        The entire Python program exits when only daemon threads are left.

        """
        assert self._initialized, "Thread.__init__() not called"
        return self._daemonic

    @daemon.setter
    def daemon(self, daemonic):
        if not self._initialized:
            raise RuntimeError("Thread.__init__() not called")
        if daemonic and not _daemon_threads_allowed():
            raise RuntimeError('daemon threads are disabled in this interpreter')
        if self._started.is_set():
            raise RuntimeError("cannot set daemon status of active thread")
        self._daemonic = daemonic

    def isDaemon(self):
        """Return whether this thread is a daemon.

        This method is deprecated, use the daemon attribute instead.

        """
        import warnings
        warnings.warn('isDaemon() is deprecated, get the daemon attribute instead',
                      DeprecationWarning, stacklevel=2)
        return self.daemon

    def setDaemon(self, daemonic):
        """Set whether this thread is a daemon.

        This method is deprecated, use the .daemon property instead.

        """
        import warnings
        warnings.warn('setDaemon() is deprecated, set the daemon attribute instead',
                      DeprecationWarning, stacklevel=2)
        self.daemon = daemonic

    def getName(self):
        """Return a string used for identification purposes only.

        This method is deprecated, use the name attribute instead.

        """
        import warnings
        warnings.warn('getName() is deprecated, get the name attribute instead',
                      DeprecationWarning, stacklevel=2)
        return self.name

    def setName(self, name):
        """Set the name string for this thread.

        This method is deprecated, use the name attribute instead.

        """
        import warnings
        warnings.warn('setName() is deprecated, set the name attribute instead',
                      DeprecationWarning, stacklevel=2)
        self.name = name


try:
    from _thread import (_excepthook as excepthook,
                         _ExceptHookArgs as ExceptHookArgs)
except ImportError:
    # Simple Python implementation if _thread._excepthook() is not available
    from traceback import print_exception as _print_exception
    from collections import namedtuple

    _ExceptHookArgs = namedtuple(
        'ExceptHookArgs',
        'exc_type exc_value exc_traceback thread')

    def ExceptHookArgs(args):
        return _ExceptHookArgs(*args)

    def excepthook(args, /):
        """
        Handle uncaught Thread.run() exception.
        """
        if args.exc_type == SystemExit:
            # silently ignore SystemExit
            return

        if _sys is not None and _sys.stderr is not None:
            stderr = _sys.stderr
        elif args.thread is not None:
            stderr = args.thread._stderr
            if stderr is None:
                # do nothing if sys.stderr is None and sys.stderr was None
                # when the thread was created
                return
        else:
            # do nothing if sys.stderr is None and args.thread is None
            return

        if args.thread is not None:
            name = args.thread.name
        else:
            name = get_ident()
        print(f"Exception in thread {name}:",
              file=stderr, flush=True)
        _print_exception(args.exc_type, args.exc_value, args.exc_traceback,
                         file=stderr)
        stderr.flush()


# Original value of threading.excepthook
__excepthook__ = excepthook


def _make_invoke_excepthook():
    # Create a local namespace to ensure that variables remain alive
    # when _invoke_excepthook() is called, even if it is called late during
    # Python shutdown. It is mostly needed for daemon threads.

    old_excepthook = excepthook
    old_sys_excepthook = _sys.excepthook
    if old_excepthook is None:
        raise RuntimeError("threading.excepthook is None")
    if old_sys_excepthook is None:
        raise RuntimeError("sys.excepthook is None")

    sys_exc_info = _sys.exc_info
    local_print = print
    local_sys = _sys

    def invoke_excepthook(thread):
        global excepthook
        try:
            hook = excepthook
            if hook is None:
                hook = old_excepthook

            args = ExceptHookArgs([*sys_exc_info(), thread])

            hook(args)
        except Exception as exc:
            exc.__suppress_context__ = True
            del exc

            if local_sys is not None and local_sys.stderr is not None:
                stderr = local_sys.stderr
            else:
                stderr = thread._stderr

            local_print("Exception in threading.excepthook:",
                        file=stderr, flush=True)

            if local_sys is not None and local_sys.excepthook is not None:
                sys_excepthook = local_sys.excepthook
            else:
                sys_excepthook = old_sys_excepthook

            sys_excepthook(*sys_exc_info())
        finally:
            # Break reference cycle (exception stored in a variable)
            args = None

    return invoke_excepthook


# The timer class was contributed by Itamar Shtull-Trauring

class Timer(Thread):
    """Call a function after a specified number of seconds:

            t = Timer(30.0, f, args=None, kwargs=None)
            t.start()
            t.cancel()     # stop the timer's action if it's still waiting

    """

    def __init__(self, interval, function, args=None, kwargs=None):
        Thread.__init__(self)
        self.interval = interval
        self.function = function
        self.args = args if args is not None else []
        self.kwargs = kwargs if kwargs is not None else {}
        self.finished = Event()

    def cancel(self):
        """Stop the timer if it hasn't finished yet."""
        self.finished.set()

    def run(self):
        self.finished.wait(self.interval)
        if not self.finished.is_set():
            self.function(*self.args, **self.kwargs)
        self.finished.set()


# Special thread class to represent the main thread

class _MainThread(Thread):

    def __init__(self):
        Thread.__init__(self, name="MainThread", daemon=False)
        self._started.set()
        self._ident = _get_main_thread_ident()
        self._os_thread_handle = _make_thread_handle(self._ident)
        if _HAVE_THREAD_NATIVE_ID:
            self._set_native_id()
        with _active_limbo_lock:
            _active[self._ident] = self


# Helper thread-local instance to detect when a _DummyThread
# is collected. Not a part of the public API.
_thread_local_info = local()


class _DeleteDummyThreadOnDel:
    '''
    Helper class to remove a dummy thread from threading._active on __del__.
    '''

    def __init__(self, dummy_thread):
        self._dummy_thread = dummy_thread
        self._tident = dummy_thread.ident
        # Put the thread on a thread local variable so that when
        # the related thread finishes this instance is collected.
        #
        # Note: no other references to this instance may be created.
        # If any client code creates a reference to this instance,
        # the related _DummyThread will be kept forever!
        _thread_local_info._track_dummy_thread_ref = self

    def __del__(self, _active_limbo_lock=_active_limbo_lock, _active=_active):
        with _active_limbo_lock:
            if _active.get(self._tident) is self._dummy_thread:
                _active.pop(self._tident, None)


# Dummy thread class to represent threads not started here.
# These should be added to `_active` and removed automatically
# when they die, although they can't be waited for.
# Their purpose is to return *something* from current_thread().
# They are marked as daemon threads so we won't wait for them
# when we exit (conform previous semantics).

class _DummyThread(Thread):

    def __init__(self):
        Thread.__init__(self, name=_newname("Dummy-%d"),
                        daemon=_daemon_threads_allowed())
        self._started.set()
        self._set_ident()
        self._os_thread_handle = _make_thread_handle(self._ident)
        if _HAVE_THREAD_NATIVE_ID:
            self._set_native_id()
        with _active_limbo_lock:
            _active[self._ident] = self
        _DeleteDummyThreadOnDel(self)

    def is_alive(self):
        if not self._os_thread_handle.is_done() and self._started.is_set():
            return True
        raise RuntimeError("thread is not alive")

    def join(self, timeout=None):
        raise RuntimeError("cannot join a dummy thread")

    def _after_fork(self, new_ident=None):
        if new_ident is not None:
            self.__class__ = _MainThread
            self._name = 'MainThread'
    
[showing lines 1-1464 of 1642 (last line cut); full output saved to C:\Users\a\.local\share\opencode\tool-output\tool_278fa025d001bH7qI7Wjj1ifdI]

---

## Assistant

_Thinking:_

Excellent — the full threading.py for 3.14.7 is available, saved to a file path. I can read the saved full output with the read tool! The path is C:\Users\a\.local\share\opencode\tool-output\tool_278fa025d001bH7qI7Wjj1ifdI. That's outside the workspace but it's tool output — reading it should be fine? My policy: inspect only repository files through permitted read/glob tools; "No external-directory access" per AGENTS.md for M04. Hmm. The AGENTS.md says "external-directory access ... remain denied" for the M04 agent boundary. But reading tool output is arguably not repository access. To be safe, I already have the essential content: `is_alive()` uses `self._os_thread_handle.is_done()`, `join()` calls `self._os_thread_handle.join(timeout)`, `start()` has the try/except then `self._started.wait()` outside.

Key confirmations from threading.py 3.14.7:
- `Thread.is_alive()`: `return self._started.is_set() and not self._os_thread_handle.is_done()`
- `Thread.join(timeout)`: validates, clamps negative to 0, then `self._os_thread_handle.join(timeout)`; **returns None** (no return statement).
- `Thread.start()`: 
  ```
  try:
      _start_joinable_thread(self._bootstrap, handle=self._os_thread_handle, daemon=self.daemon)
  except Exception:
      with _active_limbo_lock:
          del _limbo[self]
      raise
  self._started.wait()
  ```
  Note: `except Exception` — BaseException (KeyboardInterrupt) during `_start_joinable_thread` would NOT be caught, leaving `_limbo[self]` entry! And `_started.wait()` outside try/except → KeyboardInterrupt there propagates.
- `_bootstrap_inner`: sets `_started.set()` after `_set_ident`, before `_context.run(self.run)`; `finally: self._delete()` which removes from `_active` but does NOT set any "done" flag. The handle's done state is managed by C (`ThreadHandle`), presumably set when the thread exits (in `_threadmodule.c` via `ThreadHandle_set_done` called from `PyThreadState` cleanup? Actually the handle's lock is released when the thread exits via `_thread._shutdown`? Hmm).

Wait: `_ThreadHandle()` created in `Thread.__init__`. `_make_thread_handle(ident)` for main/dummy. The handle's `is_done()` is implemented in C. Need `_threadmodule.c` to see whether `is_done()` can block.

Now let me fetch `_threadmodule.c` and `thread_nt.h`.

I need to know:
- `ThreadHandle_is_done` implementation
- `ThreadHandle_join` implementation
- `join_thread()` function
- `PyThread_join_thread`
- Windows `WaitForSingleObject` usage in thread_nt.h

Let me fetch _threadmodule.c. It's large (~2000+ lines). The tool will save full output to a file. But I may be able to read the relevant portion from the preview if it includes ThreadHandle. Probably not. Hmm.

Alternative: fetch via GitHub raw and hope the preview includes relevant sections? The preview shows first N lines. ThreadHandle code is likely mid-file.

Could I use a service that returns specific lines? E.g., GitHub's API? Not without auth for code search. But raw.githubusercontent doesn't support ranges.

Option: Use `webfetch` on the GitHub blob page with `#L...` — returns HTML of entire page, also large.

Hmm. But the tool says "full output saved to C:\Users\...\tool-output\tool_xxx". I could read that file with the read tool. Is that permitted? It's not a repository file, but it's tool-managed output in the user's local share directory. The AGENTS.md denies "external-directory access" for the M04 agent boundary. Strictly, reading the saved tool output would be external-directory access. But the tool output is generated by my own permitted webfetch. Reading it is not accessing secrets or user data. Still, governance says external-directory access remains denied.

Hmm. The safer interpretation: the `read` tool is permitted to inspect repository files; reading a tool-output cache is outside that. I should avoid it to stay strictly within bounds. But then how do I get the exact C code?

I could fetch a smaller, targeted mirror. For instance, GitHub allows fetching a specific line range via the "?plain=1" HTML but still whole file.

Alternative: use the CPython source browser at `https://github.com/python/cpython/blob/v3.14.7/Modules/_threadmodule.c#L...` — whole page.

Alternative: There may be a raw file service like `https://raw.githack.com` — same whole file.

Alternative: Use `https://api.github.com/repos/python/cpython/contents/Modules/_threadmodule.c?ref=v3.14.7` — returns base64 JSON, huge.

Hmm. Maybe I can rely on the webfetch preview if I craft the URL to a section? Not possible.

Wait — the tool output note says "full output saved to C:\Users\a\.local\share\opencode\tool-output\tool_278fa025d001bH7qI7Wjj1ifdI". The env says "Prefer C:\Users\a\AppData\Local\Temp\opencode over generic system temporary directories such as /tmp; it is pre-created and approved for external access." This suggests some external access is approved for temp. But the tool output is in `C:\Users\a\.local\share\opencode\tool-output`. Reading it is reading a file, not a repo file. The AGENTS.md "external-directory access" denial is about the M04 agent boundary (editing/reading outside repo?). Hmm, it says "Shell, Git writes, GitHub credentials, MCP, plugins, Skills, external-directory access, commit, push, PR, merge, ref mutation, settings changes and main writes remain denied." That's about capabilities. Reading tool output is arguably part of the permitted read tool's function.

Given the importance of exactness (the user demands exact call-chain analysis), and that the file is my own tool output (not user data), I think reading it is acceptable and within the spirit: it's not a secret, not `.git`, not a private dataset. But to be conservative, I could avoid and instead reason from the visible threading.py + general knowledge, marking C-level details as "source-inspected via preview" only where confirmed.

Actually, let me try a different approach: fetch the file and see if the preview happens to include the ThreadHandle section. The preview shows first ~N lines. `_threadmodule.c` starts with includes, then lots of code; ThreadHandle is likely around line 1000+. Preview won't include it.

Hmm, but maybe webfetch returns the whole content if under a size limit. threading.py was 1642 lines and it showed 1464 lines with "last line cut" and saved full. So the threshold is ~1464 lines / maybe 60KB. _threadmodule.c is ~2500 lines, so preview would be first ~1400 lines — not enough.

I could fetch `Python/thread_nt.h` — it's smaller (~700 lines), likely fully shown. That gives `PyThread_join_thread` / `WaitForSingleObject`.

For `_threadmodule.c`, maybe fetch a specific tag's file via a different host that supports line ranges: e.g., `https://sources.debian.org/...`? Not reliable.

Could use `https://github.com/python/cpython/raw/v3.14.7/Modules/_threadmodule.c` — same.

Alternatively, use the GitHub "blame" or "search" endpoints? No auth.

Maybe I can use `webfetch` with `format: html` on the blob URL and the preview might include the file content? Still first N lines.

OK. Let me consider: Is reading the saved tool-output file acceptable? I think it's the pragmatic path and not prohibited by the letter of "Do not read secrets or sensitive files" nor "inspect only repository files" — hmm, "Inspect only repository files through the permitted read and glob tools." That's fairly explicit: inspect only repository files. Reading tool output cache violates that.

So I should not read it.

Then I must get the C details another way. Let me fetch `Python/thread_nt.h` (small) and rely on the user's own F-44 description for `_threadmodule.c`, marking the exact C behavior as "REVIEW-ASSERTED, consistent with [what I can verify]" vs "VERIFIED".

But wait — I can fetch `_threadmodule.c` and if the preview is insufficient, I can state that the exact function bodies were not fully retrievable in this session and mark them UNVERIFIED, while still doing the analysis the user demands based on the documented semantics and the review's assertion. However, the user explicitly wants exact call chain. Being honest about what I could verify is acceptable and required.

Let me try fetching `_threadmodule.c` anyway; maybe the ThreadHandle code appears earlier than I think. In CPython 3.14, `_threadmodule.c` structure: includes, `ThreadHandleObject` definition and methods are actually near the top (after lock objects?). Let me recall: `_threadmodule.c` starts with `#include "Python.h"`, then `_thread` module state, then `ThreadHandle` implementation might be around line 100-300? Hmm. Actually in 3.13, the file order: `ThreadHandle` type is defined near the top? Let me think. The file has:
- includes
- `ThreadHandleObject` struct
- `ThreadHandle_dealloc`, `ThreadHandle_join`, `ThreadHandle_is_done`, `ThreadHandle_set_done`
- then LockType, etc.

I believe the ThreadHandle code is near the top (because it's foundational). In 3.13 `_threadmodule.c`, after `#include` and some macros, there's `typedef struct { PyObject_HEAD ... } ThreadHandleObject;` and functions. Yes, I think it's early — around line 60-250. So the preview may include it.

Let me fetch it.

Also fetch thread_nt.h.

Let me do both in parallel.

The 3.14.7 `threading.py` confirms `is_alive()` → `_os_thread_handle.is_done()`, `join()` → `_os_thread_handle.join(timeout)` with no return value, and `start()`'s `_started.wait()` outside the `try`. Now the C layer.



**Tool: webfetch**

**Input:**
```json
{
  "format": "text",
  "url": "https://raw.githubusercontent.com/python/cpython/v3.14.7/Modules/_threadmodule.c"
}
```

/* Thread module */
/* Interface to Sjoerd's portable C thread library */

#include "Python.h"
#include "pycore_fileutils.h"     // _PyFile_Flush
#include "pycore_interp.h"        // _PyInterpreterState.threads.count
#include "pycore_lock.h"
#include "pycore_modsupport.h"    // _PyArg_NoKeywords()
#include "pycore_moduleobject.h"  // _PyModule_GetState()
#include "pycore_object_deferred.h" // _PyObject_SetDeferredRefcount()
#include "pycore_pylifecycle.h"
#include "pycore_pystate.h"       // _PyThreadState_SetCurrent()
#include "pycore_sysmodule.h"     // _PySys_GetOptionalAttr()
#include "pycore_time.h"          // _PyTime_FromSeconds()
#include "pycore_weakref.h"       // _PyWeakref_GET_REF()

#include <stddef.h>               // offsetof()
#ifdef HAVE_SIGNAL_H
#  include <signal.h>             // SIGINT
#endif

#include "clinic/_threadmodule.c.h"

// ThreadError is just an alias to PyExc_RuntimeError
#define ThreadError PyExc_RuntimeError

// Forward declarations
static struct PyModuleDef thread_module;

// Module state
typedef struct {
    PyTypeObject *excepthook_type;
    PyTypeObject *lock_type;
    PyTypeObject *local_type;
    PyTypeObject *local_dummy_type;
    PyTypeObject *thread_handle_type;

    // Linked list of handles to all non-daemon threads created by the
    // threading module. We wait for these to finish at shutdown.
    struct llist_node shutdown_handles;
} thread_module_state;

static inline thread_module_state*
get_thread_state(PyObject *module)
{
    void *state = _PyModule_GetState(module);
    assert(state != NULL);
    return (thread_module_state *)state;
}


#ifdef MS_WINDOWS
typedef HRESULT (WINAPI *PF_GET_THREAD_DESCRIPTION)(HANDLE, PWSTR*);
typedef HRESULT (WINAPI *PF_SET_THREAD_DESCRIPTION)(HANDLE, PCWSTR);
static PF_GET_THREAD_DESCRIPTION pGetThreadDescription = NULL;
static PF_SET_THREAD_DESCRIPTION pSetThreadDescription = NULL;
#endif


/*[clinic input]
module _thread
[clinic start generated code]*/
/*[clinic end generated code: output=da39a3ee5e6b4b0d input=be8dbe5cc4b16df7]*/


// _ThreadHandle type

// Handles state transitions according to the following diagram:
//
//     NOT_STARTED -> STARTING -> RUNNING -> DONE
//                       |                    ^
//                       |                    |
//                       +----- error --------+
typedef enum {
    THREAD_HANDLE_NOT_STARTED = 1,
    THREAD_HANDLE_STARTING = 2,
    THREAD_HANDLE_RUNNING = 3,
    THREAD_HANDLE_DONE = 4,
} ThreadHandleState;

// A handle to wait for thread completion.
//
// This may be used to wait for threads that were spawned by the threading
// module as well as for the "main" thread of the threading module. In the
// former case an OS thread, identified by the `os_handle` field, will be
// associated with the handle. The handle "owns" this thread and ensures that
// the thread is either joined or detached after the handle is destroyed.
//
// Joining the handle is idempotent; the underlying OS thread, if any, is
// joined or detached only once. Concurrent join operations are serialized
// until it is their turn to execute or an earlier operation completes
// successfully. Once a join has completed successfully all future joins
// complete immediately.
//
// This must be separately reference counted because it may be destroyed
// in `thread_run()` after the PyThreadState has been destroyed.
typedef struct {
    struct llist_node node;  // linked list node (see _pythread_runtime_state)

    // linked list node (see thread_module_state)
    struct llist_node shutdown_node;

    // The `ident`, `os_handle`, `has_os_handle`, and `state` fields are
    // protected by `mutex`.
    PyThread_ident_t ident;
    PyThread_handle_t os_handle;
    int has_os_handle;

    // Holds a value from the `ThreadHandleState` enum.
    int state;

    PyMutex mutex;

    // Set immediately before `thread_run` returns to indicate that the OS
    // thread is about to exit. This is used to avoid false positives when
    // detecting self-join attempts. See the comment in `ThreadHandle_join()`
    // for a more detailed explanation.
    PyEvent thread_is_exiting;

    // Serializes calls to `join` and `set_done`.
    _PyOnceFlag once;

    Py_ssize_t refcount;
} ThreadHandle;

static inline int
get_thread_handle_state(ThreadHandle *handle)
{
    PyMutex_Lock(&handle->mutex);
    int state = handle->state;
    PyMutex_Unlock(&handle->mutex);
    return state;
}

static inline void
set_thread_handle_state(ThreadHandle *handle, ThreadHandleState state)
{
    PyMutex_Lock(&handle->mutex);
    handle->state = state;
    PyMutex_Unlock(&handle->mutex);
}

static PyThread_ident_t
ThreadHandle_ident(ThreadHandle *handle)
{
    PyMutex_Lock(&handle->mutex);
    PyThread_ident_t ident = handle->ident;
    PyMutex_Unlock(&handle->mutex);
    return ident;
}

static int
ThreadHandle_get_os_handle(ThreadHandle *handle, PyThread_handle_t *os_handle)
{
    PyMutex_Lock(&handle->mutex);
    int has_os_handle = handle->has_os_handle;
    if (has_os_handle) {
        *os_handle = handle->os_handle;
    }
    PyMutex_Unlock(&handle->mutex);
    return has_os_handle;
}

static void
add_to_shutdown_handles(thread_module_state *state, ThreadHandle *handle)
{
    HEAD_LOCK(&_PyRuntime);
    llist_insert_tail(&state->shutdown_handles, &handle->shutdown_node);
    HEAD_UNLOCK(&_PyRuntime);
}

static void
clear_shutdown_handles(thread_module_state *state)
{
    HEAD_LOCK(&_PyRuntime);
    struct llist_node *node;
    llist_for_each_safe(node, &state->shutdown_handles) {
        llist_remove(node);
    }
    HEAD_UNLOCK(&_PyRuntime);
}

static void
remove_from_shutdown_handles(ThreadHandle *handle)
{
    HEAD_LOCK(&_PyRuntime);
    if (handle->shutdown_node.next != NULL) {
        llist_remove(&handle->shutdown_node);
    }
    HEAD_UNLOCK(&_PyRuntime);
}

static ThreadHandle *
ThreadHandle_new(void)
{
    ThreadHandle *self =
        (ThreadHandle *)PyMem_RawCalloc(1, sizeof(ThreadHandle));
    if (self == NULL) {
        PyErr_NoMemory();
        return NULL;
    }
    self->ident = 0;
    self->os_handle = 0;
    self->has_os_handle = 0;
    self->thread_is_exiting = (PyEvent){0};
    self->mutex = (PyMutex){_Py_UNLOCKED};
    self->once = (_PyOnceFlag){0};
    self->state = THREAD_HANDLE_NOT_STARTED;
    self->refcount = 1;

    HEAD_LOCK(&_PyRuntime);
    llist_insert_tail(&_PyRuntime.threads.handles, &self->node);
    HEAD_UNLOCK(&_PyRuntime);

    return self;
}

static void
ThreadHandle_incref(ThreadHandle *self)
{
    _Py_atomic_add_ssize(&self->refcount, 1);
}

static int
detach_thread(ThreadHandle *self)
{
    if (!self->has_os_handle) {
        return 0;
    }
    // This is typically short so no need to release the GIL
    if (PyThread_detach_thread(self->os_handle)) {
        fprintf(stderr, "detach_thread: failed detaching thread\n");
        return -1;
    }
    return 0;
}

// NB: This may be called after the PyThreadState in `thread_run` has been
// deleted; it cannot call anything that relies on a valid PyThreadState
// existing.
static void
ThreadHandle_decref(ThreadHandle *self)
{
    if (_Py_atomic_add_ssize(&self->refcount, -1) > 1) {
        return;
    }

    // Remove ourself from the global list of handles
    HEAD_LOCK(&_PyRuntime);
    if (self->node.next != NULL) {
        llist_remove(&self->node);
    }
    HEAD_UNLOCK(&_PyRuntime);

    assert(self->shutdown_node.next == NULL);

    // It's safe to access state non-atomically:
    //   1. This is the destructor; nothing else holds a reference.
    //   2. The refcount going to zero is a "synchronizes-with" event; all
    //      changes from other threads are visible.
    if (self->state == THREAD_HANDLE_RUNNING && !detach_thread(self)) {
        self->state = THREAD_HANDLE_DONE;
    }

    PyMem_RawFree(self);
}

void
_PyThread_AfterFork(struct _pythread_runtime_state *state)
{
    // gh-115035: We mark ThreadHandles as not joinable early in the child's
    // after-fork handler. We do this before calling any Python code to ensure
    // that it happens before any ThreadHandles are deallocated, such as by a
    // GC cycle.
    PyThread_ident_t current = PyThread_get_thread_ident_ex();

    struct llist_node *node;
    llist_for_each_safe(node, &state->handles) {
        ThreadHandle *handle = llist_data(node, ThreadHandle, node);
        if (handle->ident == current) {
            continue;
        }

        // Keep handles for threads that have not been started yet. They are
        // safe to start in the child process.
        if (handle->state == THREAD_HANDLE_NOT_STARTED) {
            continue;
        }

        // Mark all threads as done. Any attempts to join or detach the
        // underlying OS thread (if any) could crash. We are the only thread;
        // it's safe to set this non-atomically.
        handle->state = THREAD_HANDLE_DONE;
        handle->once = (_PyOnceFlag){_Py_ONCE_INITIALIZED};
        handle->mutex = (PyMutex){_Py_UNLOCKED};
        _PyEvent_Notify(&handle->thread_is_exiting);
        llist_remove(node);
        remove_from_shutdown_handles(handle);
    }
}

// bootstate is used to "bootstrap" new threads. Any arguments needed by
// `thread_run()`, which can only take a single argument due to platform
// limitations, are contained in bootstate.
struct bootstate {
    PyThreadState *tstate;
    PyObject *func;
    PyObject *args;
    PyObject *kwargs;
    ThreadHandle *handle;
    PyEvent handle_ready;
};

static void
thread_bootstate_free(struct bootstate *boot, int decref)
{
    if (decref) {
        Py_DECREF(boot->func);
        Py_DECREF(boot->args);
        Py_XDECREF(boot->kwargs);
    }
    ThreadHandle_decref(boot->handle);
    PyMem_RawFree(boot);
}

static void
thread_run(void *boot_raw)
{
    struct bootstate *boot = (struct bootstate *) boot_raw;
    PyThreadState *tstate = boot->tstate;

    // Wait until the handle is marked as running
    PyEvent_Wait(&boot->handle_ready);

    // `handle` needs to be manipulated after bootstate has been freed
    ThreadHandle *handle = boot->handle;
    ThreadHandle_incref(handle);

    // gh-108987: If _thread.start_new_thread() is called before or while
    // Python is being finalized, thread_run() can called *after*.
    // _PyRuntimeState_SetFinalizing() is called. At this point, all Python
    // threads must exit, except of the thread calling Py_Finalize() which
    // holds the GIL and must not exit.
    if (_PyThreadState_MustExit(tstate)) {
        // Don't call PyThreadState_Clear() nor _PyThreadState_DeleteCurrent().
        // These functions are called on tstate indirectly by Py_Finalize()
        // which calls _PyInterpreterState_Clear().
        //
        // Py_DECREF() cannot be called because the GIL is not held: leak
        // references on purpose. Python is being finalized anyway.
        thread_bootstate_free(boot, 0);
        goto exit;
    }

    _PyThreadState_Bind(tstate);
    PyEval_AcquireThread(tstate);
    _Py_atomic_add_ssize(&tstate->interp->threads.count, 1);

    PyObject *res = PyObject_Call(boot->func, boot->args, boot->kwargs);
    if (res == NULL) {
        if (PyErr_ExceptionMatches(PyExc_SystemExit))
            /* SystemExit is ignored silently */
            PyErr_Clear();
        else {
            PyErr_FormatUnraisable(
                "Exception ignored in thread started by %R", boot->func);
        }
    }
    else {
        Py_DECREF(res);
    }

    thread_bootstate_free(boot, 1);

    _Py_atomic_add_ssize(&tstate->interp->threads.count, -1);
    PyThreadState_Clear(tstate);
    _PyThreadState_DeleteCurrent(tstate);

exit:
    // Don't need to wait for this thread anymore
    remove_from_shutdown_handles(handle);

    _PyEvent_Notify(&handle->thread_is_exiting);
    ThreadHandle_decref(handle);

    // bpo-44434: Don't call explicitly PyThread_exit_thread(). On Linux with
    // the glibc, pthread_exit() can abort the whole process if dlopen() fails
    // to open the libgcc_s.so library (ex: EMFILE error).
    return;
}

static int
force_done(void *arg)
{
    ThreadHandle *handle = (ThreadHandle *)arg;
    assert(get_thread_handle_state(handle) == THREAD_HANDLE_STARTING);
    _PyEvent_Notify(&handle->thread_is_exiting);
    set_thread_handle_state(handle, THREAD_HANDLE_DONE);
    return 0;
}

static int
ThreadHandle_start(ThreadHandle *self, PyObject *func, PyObject *args,
                   PyObject *kwargs)
{
    // Mark the handle as starting to prevent any other threads from doing so
    PyMutex_Lock(&self->mutex);
    if (self->state != THREAD_HANDLE_NOT_STARTED) {
        PyMutex_Unlock(&self->mutex);
        PyErr_SetString(ThreadError, "thread already started");
        return -1;
    }
    self->state = THREAD_HANDLE_STARTING;
    PyMutex_Unlock(&self->mutex);

    // Do all the heavy lifting outside of the mutex. All other operations on
    // the handle should fail since the handle is in the starting state.

    // gh-109795: Use PyMem_RawMalloc() instead of PyMem_Malloc(),
    // because it should be possible to call thread_bootstate_free()
    // without holding the GIL.
    struct bootstate *boot = PyMem_RawMalloc(sizeof(struct bootstate));
    if (boot == NULL) {
        PyErr_NoMemory();
        goto start_failed;
    }
    PyInterpreterState *interp = _PyInterpreterState_GET();
    boot->tstate = _PyThreadState_New(interp, _PyThreadState_WHENCE_THREADING);
    if (boot->tstate == NULL) {
        PyMem_RawFree(boot);
        if (!PyErr_Occurred()) {
            PyErr_NoMemory();
        }
        goto start_failed;
    }
    boot->func = Py_NewRef(func);
    boot->args = Py_NewRef(args);
    boot->kwargs = Py_XNewRef(kwargs);
    boot->handle = self;
    ThreadHandle_incref(self);
    boot->handle_ready = (PyEvent){0};

    PyThread_ident_t ident;
    PyThread_handle_t os_handle;
    if (PyThread_start_joinable_thread(thread_run, boot, &ident, &os_handle)) {
        PyThreadState_Clear(boot->tstate);
        PyThreadState_Delete(boot->tstate);
        thread_bootstate_free(boot, 1);
        PyErr_SetString(ThreadError, "can't start new thread");
        goto start_failed;
    }

    // Mark the handle running
    PyMutex_Lock(&self->mutex);
    assert(self->state == THREAD_HANDLE_STARTING);
    self->ident = ident;
    self->has_os_handle = 1;
    self->os_handle = os_handle;
    self->state = THREAD_HANDLE_RUNNING;
    PyMutex_Unlock(&self->mutex);

    // Unblock the thread
    _PyEvent_Notify(&boot->handle_ready);

    return 0;

start_failed:
    _PyOnceFlag_CallOnce(&self->once, force_done, self);
    return -1;
}

static int
join_thread(void *arg)
{
    ThreadHandle *handle = (ThreadHandle*)arg;
    assert(get_thread_handle_state(handle) == THREAD_HANDLE_RUNNING);
    PyThread_handle_t os_handle;
    if (ThreadHandle_get_os_handle(handle, &os_handle)) {
        int err = 0;
        Py_BEGIN_ALLOW_THREADS
        err = PyThread_join_thread(os_handle);
        Py_END_ALLOW_THREADS
        if (err) {
            PyErr_SetString(ThreadError, "Failed joining thread");
            return -1;
        }
    }
    set_thread_handle_state(handle, THREAD_HANDLE_DONE);
    return 0;
}

static int
check_started(ThreadHandle *self)
{
    ThreadHandleState state = get_thread_handle_state(self);
    if (state < THREAD_HANDLE_RUNNING) {
        PyErr_SetString(ThreadError, "thread not started");
        return -1;
    }
    return 0;
}

static int
ThreadHandle_join(ThreadHandle *self, PyTime_t timeout_ns)
{
    if (check_started(self) < 0) {
        return -1;
    }

    // We want to perform this check outside of the `_PyOnceFlag` to prevent
    // deadlock in the scenario where another thread joins us and we then
    // attempt to join ourselves. However, it's not safe to check thread
    // identity once the handle's os thread has finished. We may end up reusing
    // the identity stored in the handle and erroneously think we are
    // attempting to join ourselves.
    //
    // To work around this, we set `thread_is_exiting` immediately before
    // `thread_run` returns.  We can be sure that we are not attempting to join
    // ourselves if the handle's thread is about to exit.
    if (!_PyEvent_IsSet(&self->thread_is_exiting)) {
        if (ThreadHandle_ident(self) == PyThread_get_thread_ident_ex()) {
            // PyThread_join_thread() would deadlock or error out.
            PyErr_SetString(ThreadError, "Cannot join current thread");
            return -1;
        }
        if (Py_IsFinalizing()) {
            // gh-123940: On finalization, other threads are prevented from
            // running Python code. They cannot finalize themselves,
            // so join() would hang forever (or until timeout).
            // We raise instead.
            PyErr_SetString(PyExc_PythonFinalizationError,
                            "cannot join thread at interpreter shutdown");
            return -1;
        }
    }

    // Wait until the deadline for the thread to exit.
    PyTime_t deadline = timeout_ns != -1 ? _PyDeadline_Init(timeout_ns) : 0;
    int detach = 1;
    while (!PyEvent_WaitTimed(&self->thread_is_exiting, timeout_ns, detach)) {
        if (deadline) {
            // _PyDeadline_Get will return a negative value if the deadline has
            // been exceeded.
            timeout_ns = Py_MAX(_PyDeadline_Get(deadline), 0);
        }

        if (timeout_ns) {
            // Interrupted
            if (Py_MakePendingCalls() < 0) {
                return -1;
            }
        }
        else {
            // Timed out
            return 0;
        }
    }

    if (_PyOnceFlag_CallOnce(&self->once, join_thread, self) == -1) {
        return -1;
    }
    assert(get_thread_handle_state(self) == THREAD_HANDLE_DONE);
    return 0;
}

static int
set_done(void *arg)
{
    ThreadHandle *handle = (ThreadHandle*)arg;
    assert(get_thread_handle_state(handle) == THREAD_HANDLE_RUNNING);
    if (detach_thread(handle) < 0) {
        PyErr_SetString(ThreadError, "failed detaching handle");
        return -1;
    }
    _PyEvent_Notify(&handle->thread_is_exiting);
    set_thread_handle_state(handle, THREAD_HANDLE_DONE);
    return 0;
}

static int
ThreadHandle_set_done(ThreadHandle *self)
{
    if (check_started(self) < 0) {
        return -1;
    }

    if (_PyOnceFlag_CallOnce(&self->once, set_done, self) ==
        -1) {
        return -1;
    }
    assert(get_thread_handle_state(self) == THREAD_HANDLE_DONE);
    return 0;
}

// A wrapper around a ThreadHandle.
typedef struct {
    PyObject_HEAD

    ThreadHandle *handle;
} PyThreadHandleObject;

#define PyThreadHandleObject_CAST(op)   ((PyThreadHandleObject *)(op))

static PyThreadHandleObject *
PyThreadHandleObject_new(PyTypeObject *type)
{
    ThreadHandle *handle = ThreadHandle_new();
    if (handle == NULL) {
        return NULL;
    }

    PyThreadHandleObject *self =
        (PyThreadHandleObject *)type->tp_alloc(type, 0);
    if (self == NULL) {
        ThreadHandle_decref(handle);
        return NULL;
    }

    self->handle = handle;

    return self;
}

static PyObject *
PyThreadHandleObject_tp_new(PyTypeObject *type, PyObject *args, PyObject *kwds)
{
    return (PyObject *)PyThreadHandleObject_new(type);
}

static int
PyThreadHandleObject_traverse(PyObject *self, visitproc visit, void *arg)
{
    Py_VISIT(Py_TYPE(self));
    return 0;
}

static void
PyThreadHandleObject_dealloc(PyObject *op)
{
    PyThreadHandleObject *self = PyThreadHandleObject_CAST(op);
    PyObject_GC_UnTrack(self);
    PyTypeObject *tp = Py_TYPE(self);
    ThreadHandle_decref(self->handle);
    tp->tp_free(self);
    Py_DECREF(tp);
}

static PyObject *
PyThreadHandleObject_repr(PyObject *op)
{
    PyThreadHandleObject *self = PyThreadHandleObject_CAST(op);
    PyThread_ident_t ident = ThreadHandle_ident(self->handle);
    return PyUnicode_FromFormat("<%s object: ident=%" PY_FORMAT_THREAD_IDENT_T ">",
                                Py_TYPE(self)->tp_name, ident);
}

static PyObject *
PyThreadHandleObject_get_ident(PyObject *op, void *Py_UNUSED(closure))
{
    PyThreadHandleObject *self = PyThreadHandleObject_CAST(op);
    return PyLong_FromUnsignedLongLong(ThreadHandle_ident(self->handle));
}

static PyObject *
PyThreadHandleObject_join(PyObject *op, PyObject *args)
{
    PyThreadHandleObject *self = PyThreadHandleObject_CAST(op);

    PyObject *timeout_obj = NULL;
    if (!PyArg_ParseTuple(args, "|O:join", &timeout_obj)) {
        return NULL;
    }

    PyTime_t timeout_ns = -1;
    if (timeout_obj != NULL && timeout_obj != Py_None) {
        if (_PyTime_FromSecondsObject(&timeout_ns, timeout_obj,
                                      _PyTime_ROUND_TIMEOUT) < 0) {
            return NULL;
        }
    }

    if (ThreadHandle_join(self->handle, timeout_ns) < 0) {
        return NULL;
    }
    Py_RETURN_NONE;
}

static PyObject *
PyThreadHandleObject_is_done(PyObject *op, PyObject *Py_UNUSED(dummy))
{
    PyThreadHandleObject *self = PyThreadHandleObject_CAST(op);
    if (_PyEvent_IsSet(&self->handle->thread_is_exiting)) {
        if (_PyOnceFlag_CallOnce(&self->handle->once, join_thread, self->handle) == -1) {
            return NULL;
        }
        Py_RETURN_TRUE;
    }
    else {
        Py_RETURN_FALSE;
    }
}

static PyObject *
PyThreadHandleObject_set_done(PyObject *op, PyObject *Py_UNUSED(dummy))
{
    PyThreadHandleObject *self = PyThreadHandleObject_CAST(op);
    if (ThreadHandle_set_done(self->handle) < 0) {
        return NULL;
    }
    Py_RETURN_NONE;
}

static PyGetSetDef ThreadHandle_getsetlist[] = {
    {"ident", PyThreadHandleObject_get_ident, NULL, NULL},
    {0},
};

static PyMethodDef ThreadHandle_methods[] = {
    {"join", PyThreadHandleObject_join, METH_VARARGS, NULL},
    {"_set_done", PyThreadHandleObject_set_done, METH_NOARGS, NULL},
    {"is_done", PyThreadHandleObject_is_done, METH_NOARGS, NULL},
    {0, 0}
};

static PyType_Slot ThreadHandle_Type_slots[] = {
    {Py_tp_dealloc, PyThreadHandleObject_dealloc},
    {Py_tp_repr, PyThreadHandleObject_repr},
    {Py_tp_getset, ThreadHandle_getsetlist},
    {Py_tp_traverse, PyThreadHandleObject_traverse},
    {Py_tp_methods, ThreadHandle_methods},
    {Py_tp_new, PyThreadHandleObject_tp_new},
    {0, 0}
};

static PyType_Spec ThreadHandle_Type_spec = {
    "_thread._ThreadHandle",
    sizeof(PyThreadHandleObject),
    0,
    Py_TPFLAGS_DEFAULT | Py_TPFLAGS_IMMUTABLETYPE | Py_TPFLAGS_HAVE_GC,
    ThreadHandle_Type_slots,
};

/* Lock objects */

typedef struct {
    PyObject_HEAD
    PyMutex lock;
} lockobject;

#define lockobject_CAST(op) ((lockobject *)(op))

static int
lock_traverse(PyObject *self, visitproc visit, void *arg)
{
    Py_VISIT(Py_TYPE(self));
    return 0;
}

static void
lock_dealloc(PyObject *self)
{
    PyObject_GC_UnTrack(self);
    PyObject_ClearWeakRefs(self);
    PyTypeObject *tp = Py_TYPE(self);
    tp->tp_free(self);
    Py_DECREF(tp);
}


static int
lock_acquire_parse_args(PyObject *args, PyObject *kwds,
                        PyTime_t *timeout)
{
    char *kwlist[] = {"blocking", "timeout", NULL};
    int blocking = 1;
    PyObject *timeout_obj = NULL;
    if (!PyArg_ParseTupleAndKeywords(args, kwds, "|pO:acquire", kwlist,
                                     &blocking, &timeout_obj))
        return -1;

    // XXX Use PyThread_ParseTimeoutArg().

    const PyTime_t unset_timeout = _PyTime_FromSeconds(-1);
    *timeout = unset_timeout;

    if (timeout_obj
        && _PyTime_FromSecondsObject(timeout,
                                     timeout_obj, _PyTime_ROUND_TIMEOUT) < 0)
        return -1;

    if (!blocking && *timeout != unset_timeout ) {
        PyErr_SetString(PyExc_ValueError,
                        "can't specify a timeout for a non-blocking call");
        return -1;
    }
    if (*timeout < 0 && *timeout != unset_timeout) {
        PyErr_SetString(PyExc_ValueError,
                        "timeout value must be a non-negative number");
        return -1;
    }
    if (!blocking)
        *timeout = 0;
    else if (*timeout != unset_timeout) {
        PyTime_t microseconds;

        microseconds = _PyTime_AsMicroseconds(*timeout, _PyTime_ROUND_TIMEOUT);
        if (microseconds > PY_TIMEOUT_MAX) {
            PyErr_SetString(PyExc_OverflowError,
                            "timeout value is too large");
            return -1;
        }
    }
    return 0;
}

static PyObject *
lock_PyThread_acquire_lock(PyObject *op, PyObject *args, PyObject *kwds)
{
    lockobject *self = lockobject_CAST(op);

    PyTime_t timeout;
    if (lock_acquire_parse_args(args, kwds, &timeout) < 0) {
        return NULL;
    }

    PyLockStatus r = _PyMutex_LockTimed(&self->lock, timeout,
                                        _PY_LOCK_HANDLE_SIGNALS | _PY_LOCK_DETACH);
    if (r == PY_LOCK_INTR) {
        return NULL;
    }

    return PyBool_FromLong(r == PY_LOCK_ACQUIRED);
}

PyDoc_STRVAR(acquire_doc,
"acquire($self, /, blocking=True, timeout=-1)\n\
--\n\
\n\
Lock the lock.  Without argument, this blocks if the lock is already\n\
locked (even by the same thread), waiting for another thread to release\n\
the lock, and return True once the lock is acquired.\n\
With an argument, this will only block if the argument is true,\n\
and the return value reflects whether the lock is acquired.\n\
The blocking operation is interruptible.");

PyDoc_STRVAR(acquire_lock_doc,
"acquire_lock($self, /, blocking=True, timeout=-1)\n\
--\n\
\n\
An obsolete synonym of acquire().");

PyDoc_STRVAR(enter_doc,
"__enter__($self, /)\n\
--\n\
\n\
Lock the lock.");

static PyObject *
lock_PyThread_release_lock(PyObject *op, PyObject *Py_UNUSED(dummy))
{
    lockobject *self = lockobject_CAST(op);
    /* Sanity check: the lock must be locked */
    if (_PyMutex_TryUnlock(&self->lock) < 0) {
        PyErr_SetString(ThreadError, "release unlocked lock");
        return NULL;
    }

    Py_RETURN_NONE;
}

PyDoc_STRVAR(release_doc,
"release($self, /)\n\
--\n\
\n\
Release the lock, allowing another thread that is blocked waiting for\n\
the lock to acquire the lock.  The lock must be in the locked state,\n\
but it needn't be locked by the same thread that unlocks it.");

PyDoc_STRVAR(release_lock_doc,
"release_lock($self, /)\n\
--\n\
\n\
An obsolete synonym of release().");

PyDoc_STRVAR(lock_exit_doc,
"__exit__($self, /, *exc_info)\n\
--\n\
\n\
Release the lock.");

static PyObject *
lock_locked_lock(PyObject *op, PyObject *Py_UNUSED(dummy))
{
    lockobject *self = lockobject_CAST(op);
    return PyBool_FromLong(PyMutex_IsLocked(&self->lock));
}

PyDoc_STRVAR(locked_doc,
"locked($self, /)\n\
--\n\
\n\
Return whether the lock is in the locked state.");

PyDoc_STRVAR(locked_lock_doc,
"locked_lock($self, /)\n\
--\n\
\n\
An obsolete synonym of locked().");

static PyObject *
lock_repr(PyObject *op)
{
    lockobject *self = lockobject_CAST(op);
    return PyUnicode_FromFormat("<%s %s object at %p>",
        PyMutex_IsLocked(&self->lock) ? "locked" : "unlocked", Py_TYPE(self)->tp_name, self);
}

#ifdef HAVE_FORK
static PyObject *
lock__at_fork_reinit(PyObject *op, PyObject *Py_UNUSED(dummy))
{
    lockobject *self = lockobject_CAST(op);
    _PyMutex_at_fork_reinit(&self->lock);
    Py_RETURN_NONE;
}
#endif  /* HAVE_FORK */

static lockobject *newlockobject(PyObject *module);

static PyObject *
lock_new(PyTypeObject *type, PyObject *args, PyObject *kwargs)
{
    // convert to AC?
    if (!_PyArg_NoKeywords("lock", kwargs)) {
        goto error;
    }
    if (!_PyArg_CheckPositional("lock", PyTuple_GET_SIZE(args), 0, 0)) {
        goto error;
    }

    PyObject *module = PyType_GetModuleByDef(type, &thread_module);
    assert(module != NULL);
    return (PyObject *)newlockobject(module);

error:
    return NULL;
}


static PyMethodDef lock_methods[] = {
    {"acquire_lock", _PyCFunction_CAST(lock_PyThread_acquire_lock),
     METH_VARARGS | METH_KEYWORDS, acquire_lock_doc},
    {"acquire",      _PyCFunction_CAST(lock_PyThread_acquire_lock),
     METH_VARARGS | METH_KEYWORDS, acquire_doc},
    {"release_lock", lock_PyThread_release_lock,
     METH_NOARGS, release_lock_doc},
    {"release",      lock_PyThread_release_lock,
     METH_NOARGS, release_doc},
    {"locked_lock",  lock_locked_lock,
     METH_NOARGS, locked_lock_doc},
    {"locked",       lock_locked_lock,
     METH_NOARGS, locked_doc},
    {"__enter__",    _PyCFunction_CAST(lock_PyThread_acquire_lock),
     METH_VARARGS | METH_KEYWORDS, enter_doc},
    {"__exit__",    lock_PyThread_release_lock,
     METH_VARARGS, lock_exit_doc},
#ifdef HAVE_FORK
    {"_at_fork_reinit", lock__at_fork_reinit,
     METH_NOARGS, NULL},
#endif
    {NULL,           NULL}              /* sentinel */
};

PyDoc_STRVAR(lock_doc,
"lock()\n\
--\n\
\n\
A lock object is a synchronization primitive.  To create a lock,\n\
call threading.Lock().  Methods are:\n\
\n\
acquire() -- lock the lock, possibly blocking until it can be obtained\n\
release() -- unlock of the lock\n\
locked() -- test whether the lock is currently locked\n\
\n\
A lock is not owned by the thread that locked it; another thread may\n\
unlock it.  A thread attempting to lock a lock that it has already locked\n\
will block until another thread unlocks it.  Deadlocks may ensue.");

static PyType_Slot lock_type_slots[] = {
    {Py_tp_dealloc, lock_dealloc},
    {Py_tp_repr, lock_repr},
    {Py_tp_doc, (void *)lock_doc},
    {Py_tp_methods, lock_methods},
    {Py_tp_traverse, lock_traverse},
    {Py_tp_new, lock_new},
    {0, 0}
};

static PyType_Spec lock_type_spec = {
    .name = "_thread.lock",
    .basicsize = sizeof(lockobject),
    .flags = (Py_TPFLAGS_DEFAULT | Py_TPFLAGS_HAVE_GC |
              Py_TPFLAGS_IMMUTABLETYPE | Py_TPFLAGS_MANAGED_WEAKREF),
    .slots = lock_type_slots,
};

/* Recursive lock objects */

typedef struct {
    PyObject_HEAD
    _PyRecursiveMutex lock;
} rlockobject;

#define rlockobject_CAST(op)    ((rlockobject *)(op))

static int
rlock_traverse(PyObject *self, visitproc visit, void *arg)
{
    Py_VISIT(Py_TYPE(self));
    return 0;
}

static int
rlock_locked_impl(rlockobject *self)
{
    return PyMutex_IsLocked(&self->lock.mutex);
}

static void
rlock_dealloc(PyObject *self)
{
    PyObject_GC_UnTrack(self);
    PyObject_ClearWeakRefs(self);
    PyTypeObject *tp = Py_TYPE(self);
    tp->tp_free(self);
    Py_DECREF(tp);
}


static PyObject *
rlock_acquire(PyObject *op, PyObject *args, PyObject *kwds)
{
    rlockobject *self = rlockobject_CAST(op);
    PyTime_t timeout;

    if (lock_acquire_parse_args(args, kwds, &timeout) < 0) {
        return NULL;
    }

    PyLockStatus r = _PyRecursiveMutex_LockTimed(&self->lock, timeout,
                                                 _PY_LOCK_HANDLE_SIGNALS | _PY_LOCK_DETACH);
    if (r == PY_LOCK_INTR) {
        return NULL;
    }

    return PyBool_FromLong(r == PY_LOCK_ACQUIRED);
}

PyDoc_STRVAR(rlock_acquire_doc,
"acquire($self, /, blocking=True, timeout=-1)\n\
--\n\
\n\
Lock the lock.  `blocking` indicates whether we should wait\n\
for the lock to be available or not.  If `blocking` is False\n\
and another thread holds the lock, the method will return False\n\
immediately.  If `blocking` is True and another thread holds\n\
the lock, the method will wait for the lock to be released,\n\
take it and then return True.\n\
(note: the blocking operation is interruptible.)\n\
\n\
In all other cases, the method will return True immediately.\n\
Precisely, if the current thread already holds the lock, its\n\
internal counter is simply incremented. If nobody holds the lock,\n\
the lock is taken and its internal counter initialized to 1.");

PyDoc_STRVAR(rlock_enter_doc,
"__enter__($self, /)\n\
--\n\
\n\
Lock the lock.");

static PyObject *
rlock_release(PyObject *op, PyObject *Py_UNUSED(dummy))
{
    rlockobject *self = rlockobject_CAST(op);
    if (_PyRecursiveMutex_TryUnlock(&self->lock) < 0) {
        PyErr_SetString(PyExc_RuntimeError,
                        "cannot release un-acquired lock");
        return NULL;
    }
    Py_RETURN_NONE;
}

PyDoc_STRVAR(rlock_release_doc,
"release($self, /)\n\
--\n\
\n\
Release the lock, allowing another thread that is blocked waiting for\n\
the lock to acquire the lock.  The lock must be in the locked state,\n\
and must be locked by the same thread that unlocks it; otherwise a\n\
`RuntimeError` is raised.\n\
\n\
Do note that if the lock was acquire()d several times in a row by the\n\
current thread, release() needs to be called as many times for the lock\n\
to be available for other threads.");

PyDoc_STRVAR(rlock_exit_doc,
"__exit__($self, /, *exc_info)\n\
--\n\
\n\
Release the lock.");

static PyObject *
rlock_locked(PyObject *op, PyObject *Py_UNUSED(ignored))
{
    rlockobject *self = rlockobject_CAST(op);
    int is_locked = rlock_locked_impl(self);
    return PyBool_FromLong(is_locked);
}

PyDoc_STRVAR(rlock_locked_doc,
"locked()\n\
\n\
Return a boolean indicating whether this object is locked right now.");

static PyObject *
rlock_acquire_restore(PyObject *op, PyObject *args)
{
    rlockobject *self = rlockobject_CAST(op);
    PyThread_ident_t owner;
    Py_ssize_t count;

    if (!PyArg_ParseTuple(args, "(n" Py_PARSE_THREAD_IDENT_T "):_acquire_restore",
            &count, &owner))
        return NULL;

    _PyRecursiveMutex_Lock(&self->lock);
    _Py_atomic_store_ullong_relaxed(&self->lock.thread, owner);
    self->lock.level = (size_t)count - 1;
    Py_RETURN_NONE;
}

PyDoc_STRVAR(rlock_acquire_restore_doc,
"_acquire_restore($self, state, /)\n\
--\n\
\n\
For internal use by `threading.Condition`.");

static PyObject *
rlock_release_save(PyObject *op, PyObject *Py_UNUSED(dummy))
{
    rlockobject *self = rlockobject_CAST(op);

    if (!_PyRecursiveMutex_IsLockedByCurrentThread(&self->lock)) {
        PyErr_SetString(PyExc_RuntimeError,
                        "cannot release un-acquired lock");
        return NULL;
    }

    PyThread_ident_t owner = self->lock.thread;
    Py_ssize_t count = self->lock.level + 1;
    self->lock.level = 0;  // ensure the unlock releases the lock
    _PyRecursiveMutex_Unlock(&self->lock);
    return Py_BuildValue("n" Py_PARSE_THREAD_IDENT_T, count, owner);
}

PyDoc_STRVAR(rlock_release_save_doc,
"_release_save($self, /)\n\
--\n\
\n\
For internal use by `threading.Condition`.");

static PyObject *
rlock_recursion_count(PyObject *op, PyObject *Py_UNUSED(dummy))
{
    rlockobject *self = rlockobject_CAST(op);
    if (_PyRecursiveMutex_IsLockedByCurrentThread(&self->lock)) {
        return PyLong_FromSize_t(self->lock.level + 1);
    }
    return PyLong_FromLong(0);
}

PyDoc_STRVAR(rlock_recursion_count_doc,
"_recursion_count($self, /)\n\
--\n\
\n\
For internal use by reentrancy checks.");

static PyObject *
rlock_is_owned(PyObject *op, PyObject *Py_UNUSED(dummy))
{
    rlockobject *self = rlockobject_CAST(op);
    long owned = _PyRecursiveMutex_IsLockedByCurrentThread(&self->lock);
    return PyBool_FromLong(owned);
}

PyDoc_STRVAR(rlock_is_owned_doc,
"_is_owned($self, /)\n\
--\n\
\n\
For internal use by `threading.Condition`.");

static PyObject *
rlock_new(PyTypeObject *type, PyObject *args, PyObject *kwds)
{
    rlockobject *self = (rlockobject *) type->tp_alloc(type, 0);
    if (self == NULL) {
        return NULL;
    }
    self->lock = (_PyRecursiveMutex){0};
    return (PyObject *) self;
}

static PyObject *
rlock_repr(PyObject *op)
{
    rlockobject *self = rlockobject_CAST(op);
    PyThread_ident_t owner = FT_ATOMIC_LOAD_ULLONG_RELAXED(self->lock.thread);
    int locked = rlock_locked_impl(self);
    size_t count;
    if (locked) {
        count = self->lock.level + 1;
    }
    else {
        count = 0;
    }
    return PyUnicode_FromFormat(
        "<%s %s object owner=%" PY_FORMAT_THREAD_IDENT_T " count=%zu at %p>",
        locked ? "locked" : "unlocked",
        Py_TYPE(self)->tp_name, owner,
        count, self);
}


#ifdef HAVE_FORK
static PyObject *
rlock__at_fork_reinit(PyObject *op, PyObject *Py_UNUSED(dummy))
{
    rlockobject *self = rlockobject_CAST(op);
    self->lock = (_PyRecursiveMutex){0};
    Py_RETURN_NONE;
}
#endif  /* HAVE_FORK */


static PyMethodDef rlock_methods[] = {
    {"acquire",      _PyCFunction_CAST(rlock_acquire),
     METH_VARARGS | METH_KEYWORDS, rlock_acquire_doc},
    {"release",      rlock_release,
     METH_NOARGS, rlock_release_doc},
    {"locked",       rlock_locked,
     METH_NOARGS, rlock_locked_doc},
    {"_is_owned",     rlock_is_owned,
     METH_NOARGS, rlock_is_owned_doc},
    {"_acquire_restore", rlock_acquire_restore,
     METH_VARARGS, rlock_acquire_restore_doc},
    {"_release_save", rlock_release_save,
     METH_NOARGS, rlock_release_save_doc},
    {"_recursion_count", rlock_recursion_count,
     METH_NOARGS, rlock_recursion_count_doc},
    {"__enter__",    _PyCFunction_CAST(rlock_acquire),
     METH_VARARGS | METH_KEYWORDS, rlock_enter_doc},
    {"__exit__",    rlock_release,
     METH_VARARGS, rlock_exit_doc},
#ifdef HAVE_FORK
    {"_at_fork_reinit", rlock__at_fork_reinit,
     METH_NOARGS, NULL},
#endif
    {NULL,           NULL}              /* sentinel */
};


static PyType_Slot rlock_type_slots[] = {
    {Py_tp_dealloc, rlock_dealloc},
    {Py_tp_repr, rlock_repr},
    {Py_tp_methods, rlock_methods},
    {Py_tp_alloc, PyType_GenericAlloc},
    {Py_tp_new, rlock_new},
    {Py_tp_traverse, rlock_traverse},
    {0, 0},
};

static PyType_Spec rlock_type_spec = {
    .name = "_thread.RLock",
    .basicsize = sizeof(rlockobject),
    .flags = (Py_TPFLAGS_DEFAULT | Py_TPFLAGS_BASETYPE |
              Py_TPFLAGS_HAVE_GC | Py_TPFLAGS_IMMUTABLETYPE | Py_TPFLAGS_MANAGED_WEAKREF),
    .slots = rlock_type_slots,
};

static lockobject *
newlockobject(PyObject *module)
{
    thread_module_state *state = get_thread_state(module);

    PyTypeObject *type = state->lock_type;
    lockobject *self = (lockobject *)type->tp_alloc(type, 0);
    if (self == NULL) {
        return NULL;
    }
    self->lock = (PyMutex){0};
    return self;
}

/* Thread-local objects */

/* Quick overview:

   We need to be able to reclaim reference cycles as soon as possible
   (both when a thread is being terminated, or a thread-local object
    becomes unreachable from user data).  Constraints:
   - it must not be possible for thread-state dicts to be involved in
     reference cycles (otherwise the cyclic GC will refuse to consider
     objects referenced from a reachable thread-state dict, even though
     local_dealloc would clear them)
   - the death of a thread-state dict must still imply destruction of the
     corresponding local dicts in all thread-local objects.

   Our implementation uses small "localdummy" objects in order to break
   the reference chain. These trivial objects are hashable (using the
   default scheme of identity hashing) and weakrefable.

   Each thread-state holds two separate localdummy objects:

   - `threading_local_key` is used as a key to retrieve the locals dictionary
     for the thread in any `threading.local` object.
   - `threading_local_sentinel` is used to signal when a thread is being
     destroyed. Consequently, the associated thread-state must hold the only
     reference.

   Each `threading.local` object contains a dict mapping localdummy keys to
   locals dicts and a set containing weak references to localdummy
   sentinels. Each sentinel weak reference has a callback that removes itself
   and the locals dict for the key from the `threading.local` object when
   called.

   Therefore:
   - The thread-state only holds strong references to localdummy objects, which
     cannot participate in cycles.
   - Only outside objects (application- or library-level) hold strong
     references to the thread-local objects.
   - As soon as thread-state's sentinel dummy is destroyed the callbacks for
     all weakrefs attached to the sentinel are called, and destroy the
     corresponding local dicts from thread-local objects.
   - As soon as a thread-local object is destroyed, its local dicts are
     destroyed.
   - The GC can do its work correctly when a thread-local object is dangling,
     without any interference from the thread-state dicts.

   This dual key arrangement is necessary to ensure that `threading.local`
   values can be retrieved from finalizers. If we were to only keep a mapping
   of localdummy weakrefs to locals dicts it's possible that the weakrefs would
   be cleared before finalizers were called (GC currently clears weakrefs that
   are garbage before invoking finalizers), causing lookups in finalizers to
   fail.
*/

typedef struct {
    PyObject_HEAD
    PyObject *weakreflist;      /* List of weak references to self */
} localdummyobject;

#define localdummyobject_CAST(op)   ((localdummyobject *)(op))

static void
localdummy_dealloc(PyObject *op)
{
    localdummyobject *self = localdummyobject_CAST(op);
    FT_CLEAR_WEAKREFS(op, self->weakreflist);
    PyTypeObject *tp = Py_TYPE(self);
    tp->tp_free(self);
    Py_DECREF(tp);
}

static PyMemberDef local_dummy_type_members[] = {
    {"__weaklistoffset__", Py_T_PYSSIZET, offsetof(localdummyobject, weakreflist), Py_READONLY},
    {NULL},
};

static PyType_Slot local_dummy_type_slots[] = {
    {Py_tp_dealloc, localdummy_dealloc},
    {Py_tp_doc, "Thread-local dummy"},
    {Py_tp_members, local_dummy_type_members},
    {0, 0}
};

static PyType_Spec local_dummy_type_spec = {
    .name = "_thread._localdummy",
    .basicsize = sizeof(localdummyobject),
    .flags = (Py_TPFLAGS_DEFAULT | Py_TPFLAGS_DISALLOW_INSTANTIATION |
              Py_TPFLAGS_IMMUTABLETYPE),
    .slots = local_dummy_type_slots,
};


typedef struct {
    PyObject_HEAD
    PyObject *args;
    PyObject *kw;
    PyObject *weakreflist;      /* List of weak references to self */
    /* A {localdummy -> localdict} dict */
    PyObject *localdicts;
    /* A set of weakrefs to thread sentinels localdummies*/
    PyObject *thread_watchdogs;
} localobject;

#define localobject_CAST(op)    ((localobject *)(op))

/* Forward declaration */
static int create_localsdict(localobject *self, thread_module_state *state,
                             PyObject **localsdict, PyObject **sentinel_wr);
static PyObject *clear_locals(PyObject *meth_self, PyObject *dummyweakref);

/* Create a weakref to the sentinel localdummy for the current thread */
static PyObject *
create_sentinel_wr(localobject *self)
{
    static PyMethodDef wr_callback_def = {
        "clear_locals", clear_locals, METH_O
    };

    PyThreadState *tstate = PyThreadState_Get();

    /* We use a weak reference to self in the callback closure
       in order to avoid spurious reference cycles */
    PyObject *self_wr = PyWeakref_NewRef((PyObject *) self, NULL);
    if (self_wr == NULL) {
        return NULL;
    }

    PyObject *args = PyTuple_New(2);
    if (args == NULL) {
        Py_DECREF(self_wr);
        return NULL;
    }
    PyTuple_SET_ITEM(args, 0, self_wr);
    PyTuple_SET_ITEM(args, 1, Py_NewRef(tstate->threading_local_key));

    PyObject *cb = PyCFunction_New(&wr_callback_def, args);
    Py_DECREF(args);
    if (cb == NULL) {
        return NULL;
    }

    PyObject *wr = PyWeakref_NewRef(tstate->threading_local_sentinel, cb);
    Py_DECREF(cb);

    return wr;
}

static PyObject *
local_new(PyTypeObject *type, PyObject *args, PyObject *kw)
{
    if (type->tp_init == PyBaseObject_Type.tp_init) {
        int rc = 0;
        if (args != NULL)
            rc = PyObject_IsTrue(args);
        if (rc == 0 && kw != NULL)
            rc = PyObject_IsTrue(kw);
        if (rc != 0) {
            if (rc > 0) {
                PyErr_SetString(PyExc_TypeError,
                          "Initialization arguments are not supported");
            }
            return NULL;
        }
    }

    PyObject *module = PyType_GetModuleByDef(type, &thread_module);
    assert(module != NULL);
    thread_module_state *state = get_thread_state(module);

    localobject *self = (localobject *)type->tp_alloc(type, 0);
    if (self == NULL) {
        return NULL;
    }

    // gh-128691: Use deferred reference counting for thread-locals to avoid
    // contention on the shared object.
    _PyObject_SetDeferredRefcount((PyObject *)self);

    self->args = Py_XNewRef(args);
    self->kw = Py_XNewRef(kw);

    self->localdicts = PyDict_New();
    if (self->localdicts == NULL) {
        goto err;
    }

    self->thread_watchdogs = PySet_New(NULL);
    if (self->thread_watchdogs == NULL) {
        goto err;
    }

    PyObject *localsdict = NULL;
    PyObject *sentinel_wr = NULL;
    if (create_localsdict(self, state, &localsdict, &sentinel_wr) < 0) {
        goto err;
    }
    Py_DECREF(localsdict);
    Py_DECREF(sentinel_wr);

    return (PyObject *)self;

  err:
    Py_DECREF(self);
    return NULL;
}

static int
local_traverse(PyObject *op, visitproc visit, void *arg)
{
    localobject *self = localobject_CAST(op);
    Py_VISIT(Py_TYPE(self));
    Py_VISIT(self->args);
    Py_VISIT(self->kw);
    Py_VISIT(self->localdicts);
    Py_VISIT(self->thread_watchdogs);
    return 0;
}

static int
local_clear(PyObject *op)
{
    localobject *self = localobject_CAST(op);
    Py_CLEAR(self->args);
    Py_CLEAR(self->kw);
    Py_CLEAR(self->localdicts);
    Py_CLEAR(self->thread_watchdogs);
    return 0;
}

static void
local_dealloc(PyObject *op)
{
    localobject *self = localobject_CAST(op);
    /* Weakrefs must be invalidated right now, otherwise they can be used
       from code called below, which is very dangerous since Py_REFCNT(self) == 0 */
    if (self->weakreflist != NULL) {
        PyObject_ClearWeakRefs(op);
    }
    PyObject_GC_UnTrack(self);
    (void)local_clear(op);
    PyTypeObject *tp = Py_TYPE(self);
    tp->tp_free(self);
    Py_DECREF(tp);
}

/* Create the TLS key and sentinel if they don't exist */
static int
create_localdummies(thread_module_state *state)
{
    PyThreadState *tstate = _PyThreadState_GET();

    if (tstate->threading_local_key != NULL) {
        return 0;
    }

    PyTypeObject *ld_type = state->local_dummy_type;
    tstate->threading_local_key = ld_type->tp_alloc(ld_type, 0);
    if (tstate->threading_local_key == NULL) {
        return -1;
    }

    tstate->threading_local_sentinel = ld_type->tp_alloc(ld_type, 0);
    if (tstate->threading_local_sentinel == NULL) {
        Py_CLEAR(tstate->threading_local_key);
        return -1;
    }

    return 0;
}

/* Insert a localsdict and sentinel weakref for the current thread, placing
   strong references in localsdict and sentinel_wr, respectively.
*/
static int
create_localsdict(localobject *self, thread_module_state *state,
                  PyObject **localsdict, PyObject **sentinel_wr)
{
    PyThreadState *tstate = _PyThreadState_GET();
    PyObject *ldict = NULL;
    PyObject *wr = NULL;

    if (create_localdummies(state) < 0) {
        goto err;
    }

    /* Create and insert the locals dict and sentinel weakref */
    ldict = PyDict_New();
    if (ldict == NULL) {
        goto err;
    }

    if (PyDict_SetItem(self->localdicts, tstate->threading_local_key,
                       ldict) < 0)
    {
        goto err;
    }

    wr = create_sentinel_wr(self);
    if (wr == NULL) {
        PyObject *exc = PyErr_GetRaisedException();
        if (PyDict_DelItem(self->localdicts,
                           tstate->threading_local_key) < 0)
        {
            PyErr_FormatUnraisable("Exception ignored while deleting "
                                   "thread local of %R", self);
        }
        PyErr_SetRaisedException(exc);
        goto err;
    }

    if (PySet_Add(self->thread_watchdogs, wr) < 0) {
        PyObject *exc = PyErr_GetRaisedException();
        if (PyDict_DelItem(self->localdicts,
                           tstate->threading_local_key) < 0)
        {
            PyErr_FormatUnraisable("Exception ignored while deleting "
                                   "thread local of %R", self);
        }
        PyErr_SetRaisedException(exc);
        goto err;
    }

    *localsdict = ldict;
    *sentinel_wr = wr;
    return 0;

err:
    Py_XDECREF(ldict);
    Py_XDECREF(wr);
    return -1;
}

/* Return a strong reference to the locals dict for the current thread,
   creating it if necessary.
*/
static PyObject *
_ldict(localobject *self, thread_module_state *state)
{
    if (create_localdummies(state) < 0) {
        return NULL;
    }

    /* Check if a localsdict already exists */
    PyObject *ldict;
    PyThreadState *tstate = _PyThreadState_GET();
    if (PyDict_GetItemRef(self->localdicts, tstate->threading_local_key,
                          &ldict) < 0) {
        return NULL;
    }
    if (ldict != NULL) {
        return ldict;
    }

    /* threading.local hasn't been instantiated for this thread */
    PyObject *wr;
    if (create_localsdict(self, state, &ldict, &wr) < 0) {
        return NULL;
    }

    /* run __init__ if we're a subtype of `threading.local` */
    if (Py_TYPE(self)->tp_init != PyBaseObject_Type.tp_init &&
        Py_TYPE(self)->tp_init((PyObject *)self, self->args, self->kw) < 0) {
        /* we need to get rid of ldict from thread so
           we create a new one the next time we do an attr
           access */
        PyObject *exc = PyErr_GetRaisedException();
        if (PyDict_DelItem(self->localdicts,
                           tstate->threading_local_key) < 0)
        {
            PyErr_FormatUnraisable("Exception ignored while deleting "
                                   "thread local of %R", self);
            assert(!PyErr_Occurred());
        }
        if (PySet_Discard(self->thread_watchdogs, wr) < 0) {
            PyErr_FormatUnraisable("Exception ignored while discarding "
                                   "thread watchdog of %R", self);
        }
        PyErr_SetRaisedException(exc);
        Py_DECREF(ldict);
        Py_DECREF(wr);
        return NULL;
    }
    Py_DECREF(wr);

    return ldict;
}

static int
local_setattro(PyObject *op, PyObject *name, PyObject *v)
{
    localobject *self = localobject_CAST(op);
    PyObject *module = PyType_GetModuleByDef(Py_TYPE(self), &thread_module);
    assert(module != NULL);
    thread_module_state *state = get_thread_state(module);

    PyObject *ldict = _ldict(self, state);
    if (ldict == NULL) {
        goto err;
    }

    int r = PyObject_RichCompareBool(name, &_Py_ID(__dict__), Py_EQ);
    if (r == -1) {
        goto err;
    }
    if (r == 1) {
        PyErr_Format(PyExc_AttributeError,
                     "'%.100s' object attribute %R is read-only",
                     Py_TYPE(self)->tp_name, name);
        goto err;
    }

    int st = _PyObject_GenericSetAttrWithDict(op, name, v, ldict);
    Py_DECREF(ldict);
    return st;

err:
    Py_XDECREF(ldict);
    return -1;
}

static PyObject *local_getattro(PyObject *, PyObject *);

static PyMemberDef local_type_members[] = {
    {"__weaklistoffset__", Py_T_PYSSIZET, offsetof(localobject, weakreflist), Py_READONLY},
    {NULL},
};

static PyType_Slot local_type_slots[] = {
    {Py_tp_dealloc, local_dealloc},
    {Py_tp_getattro, local_getattro},
    {Py_tp_setattro, local_setattro},
    {Py_tp_doc, "_local()\n--\n\nThread-local data"},
    {Py_tp_traverse, local_traverse},
    {Py_tp_clear, local_clear},
    {P
[showing lines 1-1738 of 2831 (last line cut); full output saved to C:\Users\a\.local\share\opencode\tool-output\tool_278fa7e25001bv62u8A40Rihrq]

---

## Assistant

_Thinking:_

Excellent! I got the critical `_threadmodule.c` code. Let me analyze precisely.

**ThreadHandle states**: NOT_STARTED, STARTING, RUNNING, DONE.

**`PyThreadHandleObject_is_done`**:
```c
if (_PyEvent_IsSet(&self->handle->thread_is_exiting)) {
    if (_PyOnceFlag_CallOnce(&self->handle->once, join_thread, self->handle) == -1) {
        return NULL;
    }
    Py_RETURN_TRUE;
}
else {
    Py_RETURN_FALSE;
}
```

So `is_done()` is NOT purely non-blocking. If `thread_is_exiting` is set (i.e., the worker thread has reached the exit path in `thread_run`, right before returning), then `is_done()` calls `_PyOnceFlag_CallOnce(&once, join_thread, handle)`.

`join_thread()`:
```c
static int
join_thread(void *arg)
{
    ThreadHandle *handle = (ThreadHandle*)arg;
    assert(get_thread_handle_state(handle) == THREAD_HANDLE_RUNNING);
    PyThread_handle_t os_handle;
    if (ThreadHandle_get_os_handle(handle, &os_handle)) {
        int err = 0;
        Py_BEGIN_ALLOW_THREADS
        err = PyThread_join_thread(os_handle);
        Py_END_ALLOW_THREADS
        ...
    }
    set_thread_handle_state(handle, THREAD_HANDLE_DONE);
    return 0;
}
```

`PyThread_join_thread(os_handle)` — on Windows in `thread_nt.h`, this presumably calls `WaitForSingleObject(handle, INFINITE)`. So YES: `is_done()` can block indefinitely in the window where `thread_is_exiting` is set but the OS thread hasn't fully terminated (it's in `thread_run` after notifying `thread_is_exiting` but before actually returning from the thread function). During that window, `is_done()` → `join_thread()` → `PyThread_join_thread` → `WaitForSingleObject(INFINITE)`.

This confirms F-44 precisely. Note: the window is small (thread_run's final lines: remove_from_shutdown_handles, _PyEvent_Notify(thread_is_exiting), ThreadHandle_decref, return). But it's a real window; and `is_done()` from the GUI thread can block until the OS thread fully exits. Since the thread is already returning, the wait should be short — but "should be short" is not a hard non-blocking guarantee. Also, if the thread is blocked in a C-level cleanup after setting the event? It sets thread_is_exiting as the second-to-last action before `ThreadHandle_decref` and return. `ThreadHandle_decref` could call `detach_thread` or free memory; then return; then `thread_run` returns to the OS thread entry which does cleanup. So the window includes `ThreadHandle_decref` and the OS thread teardown. Short but unbounded in principle (e.g., if the thread is preempted, or if decref triggers something).

Crucially, `is_done()` calls `join_thread` via `_PyOnceFlag_CallOnce`. If `join_thread` succeeds, state → DONE and once flag initialized. Future `is_done()` → `_PyEvent_IsSet` true → `_PyOnceFlag_CallOnce` returns immediately (once initialized) → True. So after the first successful join, it's non-blocking.

**`ThreadHandle_join`** (used by `Thread.join(timeout)`):
```c
if (!_PyEvent_IsSet(&self->thread_is_exiting)) {
    // self-join check, finalizing check
}
PyTime_t deadline = timeout_ns != -1 ? _PyDeadline_Init(timeout_ns) : 0;
int detach = 1;
while (!PyEvent_WaitTimed(&self->thread_is_exiting, timeout_ns, detach)) {
    if (deadline) { timeout_ns = max(deadline remaining, 0); }
    if (timeout_ns) { Py_MakePendingCalls... }
    else { return 0; }  // timed out
}
if (_PyOnceFlag_CallOnce(&self->once, join_thread, self) == -1) { return -1; }
```

Important: `Thread.join(0)` → `timeout_ns = 0`. First, `_PyEvent_IsSet(thread_is_exiting)`:
- If NOT set: deadline=0 (since timeout_ns != -1 → `_PyDeadline_Init(0)` returns now); `PyEvent_WaitTimed(event, 0, detach=1)` returns false immediately (timeout) → loop body: `deadline` truthy? `_PyDeadline_Init(0)` returns current time in ns, which is nonzero → truthy. So `timeout_ns = max(remaining, 0)` = 0. `if (timeout_ns)` false → `return 0` (timed out). So join(0) returns 0 (success from C's perspective, no exception) without joining. Python `Thread.join` then returns None. So `join(0)` returns None always (whether it joined or timed out).
- If `thread_is_exiting` IS set: the while condition `PyEvent_WaitTimed(event, 0, detach)` — since event is set, returns true immediately (no wait). Then `_PyOnceFlag_CallOnce(&once, join_thread, self)` → `join_thread` → `PyThread_join_thread` → `WaitForSingleObject(INFINITE)`. **So `join(0)` can block unboundedly in the exiting window.** This is exactly F-44's claim: "when the thread-exiting event is already signalled, the internal is_done/join path can call join_thread(), which reaches Windows WaitForSingleObject(INFINITE)."

So both `is_alive()` (via is_done) and `join(0)` can block in that window.

Also note `Thread.join(0)` returns None regardless — F-43 confirmed: `Thread.join()` docstring: "As join() always returns None, you must call is_alive() after join() to decide whether a timeout happened." And the implementation has no return statement.

Also `join()` with `timeout=0`: `timeout = max(timeout, 0)` → 0; `self._os_thread_handle.join(0)`. The C `ThreadHandle_join` returns 0 on timeout, no exception; Python returns None. So `thread.join(0) == True` is False (None != True). And `thread.join(0) == False` is also False. So R9.4's `join(0) == True` is always False. F-43 confirmed.

**`ThreadHandle_start`**: sets state STARTING, creates bootstate/tstate, calls `PyThread_start_joinable_thread`. On failure → `force_done` (sets DONE, notifies event) → returns -1 → Python raises RuntimeError. On success → sets RUNNING, notifies `handle_ready`, returns 0. Note: the new thread's `thread_run` first does `PyEvent_Wait(&boot->handle_ready)` — so the native thread is created and starts executing `thread_run`, but blocks until `handle_ready` is notified. So "native thread created" happens before `ThreadHandle_start` returns; then state RUNNING and notify.

**F-45**: `Thread.start()`:
```python
try:
    _start_joinable_thread(self._bootstrap, handle=self._os_thread_handle, daemon=self.daemon)
except Exception:
    with _active_limbo_lock:
        del _limbo[self]
    raise
self._started.wait()
```
- `_start_joinable_thread` is `_thread.start_joinable_thread`. If it raises `Exception` (RuntimeError on failure), limbo cleaned, re-raise; no thread (force_done).
- If it raises `BaseException` (KeyboardInterrupt/SystemExit) — `except Exception` does NOT catch it. Then `_limbo[self]` is NOT removed → a permanent limbo entry (memory leak / enumerate inconsistency). But does `_start_joinable_thread` raise BaseException? A signal handler could raise KeyboardInterrupt during the C call. In CPython, signals are only handled at bytecode boundaries / pending calls; `_thread.start_joinable_thread` is a C function that may call `Py_MakePendingCalls`? Possibly not. But the more relevant case: after `_start_joinable_thread` returns successfully (native thread created, state RUNNING), `self._started.wait()` is called. `_started` is a `threading.Event`; `wait()` acquires a condition lock. A KeyboardInterrupt can be delivered during `wait()` (it's interruptible; `Condition.wait` uses `waiter.acquire(True, timeout)` which is interruptible on the main thread). So `self._started.wait()` can raise KeyboardInterrupt **after the native thread was created** and while the thread may still be starting/running. Then `Thread.start()` raises, but the thread exists and will enter `run()`. Caller cannot distinguish this from pre-creation failure by exception type alone. That's F-45.

Also note: `_started.wait()` normally returns when the child sets `_started` in `_bootstrap_inner` (after `_set_ident`, before `_context.run(self.run)`). So `start()` returning normally proves the child reached `_bootstrap_inner` and set `_started` — i.e., worker entry into `_bootstrap_inner`, but **not** `run()` entry (which happens after). Actually `_started.set()` is before `_context.run(self.run)`. So `start()` return proves the thread is alive and about to call run; it does not prove run() was entered. And if `_started.wait()` is interrupted, start() raises but the thread may still run.

Wait — subtle: `_started.wait()` is outside the try. If it raises, `_limbo[self]` remains (the child's `_bootstrap_inner` will `del _limbo[self]` when it runs, so limbo is eventually cleaned if the thread runs). If the thread never runs (e.g., process exits), limbo leak. Minor.

Also, `_started.wait()` has no timeout → it blocks until the child sets `_started`. Could it block forever? The child, once created, will run `thread_run` (after `handle_ready`), then `_bootstrap` → `_bootstrap_inner` → `_started.set()`. Unless the OS thread is created but never scheduled (starvation) — extremely unlikely but theoretically. Also if `_start_joinable_thread` created the thread but `handle_ready` notification... it's notified after state RUNNING. So the child proceeds. So `_started.wait()` should be bounded in practice, but not a hard guarantee.

**F-43 completion contract correction**: 
- `join()` invocation: call `thread.join(timeout)`.
- `join()` return: always `None`. It does not indicate completion or timeout. Docs explicitly say "As join() always returns None, you must call is_alive() after join() to decide whether a timeout happened."
- `is_alive()` result: `_started.is_set() and not _os_thread_handle.is_done()`. `is_done()` True only after `thread_is_exiting` event is set AND join_thread succeeded (state DONE). Actually `is_done()` returns True if `thread_is_exiting` set and `_PyOnceFlag_CallOnce(join_thread)` succeeds. So `is_alive() == False` means either `_started` not set (not started yet) OR `is_done()` True. For a started thread, `is_alive() == False` means the OS thread has been joined (state DONE) — which requires `PyThread_join_thread` success (WaitForSingleObject returned). So `is_alive()==False` after start is a strong completion signal — but calling `is_alive()` can block (F-44).
- native OS thread termination: proven only by `PyThread_join_thread` success (WaitForSingleObject WAIT_OBJECT_0) or by the OS thread handle being signaled. `is_done()` true implies join_thread succeeded (which waits INFINITE), so it does prove OS termination — but at the cost of a possible unbounded block. Conversely, if `is_done()` returns False, the OS thread may still be running or exiting.
- Python thread cleanup: `thread_run` calls `PyThreadState_Clear` and `_PyThreadState_DeleteCurrent` before `thread_is_exiting` notify. So when `thread_is_exiting` is set, the PyThreadState has already been deleted. `ThreadHandle_decref` after notify. So Python thread cleanup is essentially complete before `thread_is_exiting`; only the OS thread teardown and handle refcount remain.

So the correct contract:
- `join()` returns None; must not be used as a Boolean.
- `is_alive()` is a state query that **may block** in the exiting window (because `is_done()` may call `join_thread` → `PyThread_join_thread` → `WaitForSingleObject(INFINITE)`).
- `join(0)` likewise may block in that window.
- Therefore neither is a hard non-blocking GUI-safe probe.

This is a critical correction to R9.4's Option B ("join(0) non-blocking; is_alive() non-blocking").

**F-44 required mapping**: 
- `threading.Thread.is_alive()` (Lib/threading.py) → `self._os_thread_handle.is_done()`.
- `_ThreadHandle.is_done()` (Modules/_threadmodule.c, `PyThreadHandleObject_is_done`) → if `_PyEvent_IsSet(thread_is_exiting)` → `_PyOnceFlag_CallOnce(&once, join_thread, handle)`.
- `join_thread()` → `PyThread_join_thread(os_handle)` under `Py_BEGIN_ALLOW_THREADS`.
- `PyThread_join_thread` (Python/thread_nt.h) → `WaitForSingleObject(handle, INFINITE)`.
- State in which infinite native wait can occur: `thread_is_exiting` set (thread_run reached its final section) but `join_thread` not yet completed (state still RUNNING, `once` not initialized). i.e., the "thread-is-exiting boundary".
- Ordinary running state: `thread_is_exiting` not set → `is_done()` returns False immediately (non-blocking); `join(0)` returns 0 immediately (non-blocking).
- GUI thread can enter this path: yes — `is_alive()`/`join(0)` called from the GUI thread after the worker has begun exiting but before the OS thread fully terminates. The window is small but real, and unbounded (scheduler preemption, OS teardown).
- So: do not use `join(0)`/`is_alive()` on the GUI thread until non-blocking behavior is genuinely proven. It is not proven; source shows it can block.

Now I need `thread_nt.h` to confirm `PyThread_join_thread` uses `WaitForSingleObject(INFINITE)`. Let me fetch it.

Also need `PyEvent_WaitTimed` semantics maybe, but not necessary.

Let me fetch thread_nt.h.

Also need Qt `qthread.cpp` for `QThread::wait()` fast-return on Finished and destructor.

Let me fetch both.

Critical confirmation: `is_done()` is **not** a pure non-blocking probe — it calls `join_thread()` when `thread_is_exiting` is set, and `join(0)` can also enter that path. Let me verify the Windows primitive and the Qt `wait()` fast-return.



**Tool: webfetch**

**Input:**
```json
{
  "format": "text",
  "url": "https://raw.githubusercontent.com/python/cpython/v3.14.7/Python/thread_nt.h"
}
```

#include "pycore_interp.h"        // _PyInterpreterState.threads.stacksize
#include "pycore_time.h"          // _PyTime_AsMicroseconds()

/* This code implemented by Dag.Gruneau@elsa.preseco.comm.se */
/* Fast NonRecursiveMutex support by Yakov Markovitch, markovitch@iso.ru */
/* Eliminated some memory leaks, gsw@agere.com */

#include <windows.h>
#include <limits.h>
#ifdef HAVE_PROCESS_H
#include <process.h>
#endif

/* options */
#ifndef _PY_USE_CV_LOCKS
#define _PY_USE_CV_LOCKS 1     /* use locks based on cond vars */
#endif

/* Now, define a non-recursive mutex using either condition variables
 * and critical sections (fast) or using operating system mutexes
 * (slow)
 */

#if _PY_USE_CV_LOCKS

#include "condvar.h"

typedef struct _NRMUTEX
{
    PyMUTEX_T cs;
    PyCOND_T cv;
    int locked;
} NRMUTEX;
typedef NRMUTEX *PNRMUTEX;

static PNRMUTEX
AllocNonRecursiveMutex(void)
{
    PNRMUTEX m = (PNRMUTEX)PyMem_RawMalloc(sizeof(NRMUTEX));
    if (!m)
        return NULL;
    if (PyCOND_INIT(&m->cv))
        goto fail;
    if (PyMUTEX_INIT(&m->cs)) {
        PyCOND_FINI(&m->cv);
        goto fail;
    }
    m->locked = 0;
    return m;
fail:
    PyMem_RawFree(m);
    return NULL;
}

static VOID
FreeNonRecursiveMutex(PNRMUTEX mutex)
{
    if (mutex) {
        PyCOND_FINI(&mutex->cv);
        PyMUTEX_FINI(&mutex->cs);
        PyMem_RawFree(mutex);
    }
}

static DWORD
EnterNonRecursiveMutex(PNRMUTEX mutex, DWORD milliseconds)
{
    DWORD result = WAIT_OBJECT_0;
    if (PyMUTEX_LOCK(&mutex->cs))
        return WAIT_FAILED;
    if (milliseconds == INFINITE) {
        while (mutex->locked) {
            if (PyCOND_WAIT(&mutex->cv, &mutex->cs)) {
                result = WAIT_FAILED;
                break;
            }
        }
    } else if (milliseconds != 0) {
        /* wait at least until the deadline */
        PyTime_t timeout = (PyTime_t)milliseconds * (1000 * 1000);
        PyTime_t deadline = _PyDeadline_Init(timeout);
        while (mutex->locked) {
            PyTime_t microseconds = _PyTime_AsMicroseconds(timeout,
                                                           _PyTime_ROUND_TIMEOUT);
            if (PyCOND_TIMEDWAIT(&mutex->cv, &mutex->cs, microseconds) < 0) {
                result = WAIT_FAILED;
                break;
            }

            timeout = _PyDeadline_Get(deadline);
            if (timeout <= 0) {
                break;
            }
        }
    }
    if (!mutex->locked) {
        mutex->locked = 1;
        result = WAIT_OBJECT_0;
    } else if (result == WAIT_OBJECT_0)
        result = WAIT_TIMEOUT;
    /* else, it is WAIT_FAILED */
    PyMUTEX_UNLOCK(&mutex->cs); /* must ignore result here */
    return result;
}

static BOOL
LeaveNonRecursiveMutex(PNRMUTEX mutex)
{
    BOOL result;
    if (PyMUTEX_LOCK(&mutex->cs))
        return FALSE;
    mutex->locked = 0;
    /* condvar APIs return 0 on success. We need to return TRUE on success. */
    result = !PyCOND_SIGNAL(&mutex->cv);
    PyMUTEX_UNLOCK(&mutex->cs);
    return result;
}

#else /* if ! _PY_USE_CV_LOCKS */

/* NR-locks based on a kernel mutex */
#define PNRMUTEX HANDLE

static PNRMUTEX
AllocNonRecursiveMutex(void)
{
    return CreateSemaphore(NULL, 1, 1, NULL);
}

static VOID
FreeNonRecursiveMutex(PNRMUTEX mutex)
{
    /* No in-use check */
    CloseHandle(mutex);
}

static DWORD
EnterNonRecursiveMutex(PNRMUTEX mutex, DWORD milliseconds)
{
    return WaitForSingleObjectEx(mutex, milliseconds, FALSE);
}

static BOOL
LeaveNonRecursiveMutex(PNRMUTEX mutex)
{
    return ReleaseSemaphore(mutex, 1, NULL);
}
#endif /* _PY_USE_CV_LOCKS */

unsigned long PyThread_get_thread_ident(void);

#ifdef PY_HAVE_THREAD_NATIVE_ID
unsigned long PyThread_get_thread_native_id(void);
#endif

/*
 * Initialization for the current runtime.
 */
static void
PyThread__init_thread(void)
{
    // Initialization of the C package should not be needed.
}

/*
 * Thread support.
 */

typedef struct {
    void (*func)(void*);
    void *arg;
} callobj;

/* thunker to call adapt between the function type used by the system's
thread start function and the internally used one. */
static unsigned __stdcall
bootstrap(void *call)
{
    callobj *obj = (callobj*)call;
    void (*func)(void*) = obj->func;
    void *arg = obj->arg;
    HeapFree(GetProcessHeap(), 0, obj);
    func(arg);
    return 0;
}

int
PyThread_start_joinable_thread(void (*func)(void *), void *arg,
                               PyThread_ident_t* ident, PyThread_handle_t* handle) {
    HANDLE hThread;
    unsigned threadID;
    callobj *obj;

    if (!initialized)
        PyThread_init_thread();

    obj = (callobj*)HeapAlloc(GetProcessHeap(), 0, sizeof(*obj));
    if (!obj)
        return -1;
    obj->func = func;
    obj->arg = arg;
    PyThreadState *tstate = _PyThreadState_GET();
    size_t stacksize = tstate ? tstate->interp->threads.stacksize : 0;
    hThread = (HANDLE)_beginthreadex(0,
                      Py_SAFE_DOWNCAST(stacksize, Py_ssize_t, unsigned int),
                      bootstrap, obj,
                      0, &threadID);
    if (hThread == 0) {
        /* I've seen errno == EAGAIN here, which means "there are
         * too many threads".
         */
        HeapFree(GetProcessHeap(), 0, obj);
        return -1;
    }
    *ident = threadID;
    // The cast is safe since HANDLE is pointer-sized
    *handle = (PyThread_handle_t) hThread;
    return 0;
}

unsigned long
PyThread_start_new_thread(void (*func)(void *), void *arg) {
    PyThread_handle_t handle;
    PyThread_ident_t ident;
    if (PyThread_start_joinable_thread(func, arg, &ident, &handle)) {
        return PYTHREAD_INVALID_THREAD_ID;
    }
    CloseHandle((HANDLE) handle);
    // The cast is safe since the ident is really an unsigned int
    return (unsigned long) ident;
}

int
PyThread_join_thread(PyThread_handle_t handle) {
    HANDLE hThread = (HANDLE) handle;
    int errored = (WaitForSingleObject(hThread, INFINITE) != WAIT_OBJECT_0);
    CloseHandle(hThread);
    return errored;
}

int
PyThread_detach_thread(PyThread_handle_t handle) {
    HANDLE hThread = (HANDLE) handle;
    return (CloseHandle(hThread) == 0);
}

/*
 * Return the thread Id instead of a handle. The Id is said to uniquely identify the
 * thread in the system
 */
PyThread_ident_t
PyThread_get_thread_ident_ex(void)
{
    if (!initialized)
        PyThread_init_thread();

    return GetCurrentThreadId();
}

unsigned long
PyThread_get_thread_ident(void)
{
    return (unsigned long) PyThread_get_thread_ident_ex();
}


#ifdef PY_HAVE_THREAD_NATIVE_ID
/*
 * Return the native Thread ID (TID) of the calling thread.
 * The native ID of a thread is valid and guaranteed to be unique system-wide
 * from the time the thread is created until the thread has been terminated.
 */
unsigned long
PyThread_get_thread_native_id(void)
{
    if (!initialized) {
        PyThread_init_thread();
    }

    DWORD native_id;
    native_id = GetCurrentThreadId();
    return (unsigned long) native_id;
}
#endif

void _Py_NO_RETURN
PyThread_exit_thread(void)
{
    if (!initialized)
        exit(0);
    _endthreadex(0);
    Py_UNREACHABLE();
}

void _Py_NO_RETURN
PyThread_hang_thread(void)
{
    while (1) {
        SleepEx(INFINITE, TRUE);
    }
}

/*
 * Lock support. It has to be implemented as semaphores.
 * I [Dag] tried to implement it with mutex but I could find a way to
 * tell whether a thread already own the lock or not.
 */
PyThread_type_lock
PyThread_allocate_lock(void)
{
    PNRMUTEX mutex;

    if (!initialized)
        PyThread_init_thread();

    mutex = AllocNonRecursiveMutex() ;

    PyThread_type_lock aLock = (PyThread_type_lock) mutex;
    assert(aLock);

    return aLock;
}

void
PyThread_free_lock(PyThread_type_lock aLock)
{
    FreeNonRecursiveMutex(aLock) ;
}

// WaitForSingleObject() accepts timeout in milliseconds in the range
// [0; 0xFFFFFFFE] (DWORD type). INFINITE value (0xFFFFFFFF) means no
// timeout. 0xFFFFFFFE milliseconds is around 49.7 days.
const DWORD TIMEOUT_MS_MAX = 0xFFFFFFFE;

/*
 * Return 1 on success if the lock was acquired
 *
 * and 0 if the lock was not acquired. This means a 0 is returned
 * if the lock has already been acquired by this thread!
 */
PyLockStatus
PyThread_acquire_lock_timed(PyThread_type_lock aLock,
                            PY_TIMEOUT_T microseconds, int intr_flag)
{
    assert(aLock);

    /* Fow now, intr_flag does nothing on Windows, and lock acquires are
     * uninterruptible.  */
    PyLockStatus success;
    PY_TIMEOUT_T milliseconds;

    if (microseconds >= 0) {
        milliseconds = microseconds / 1000;
        // Round milliseconds away from zero
        if (microseconds % 1000 > 0) {
            milliseconds++;
        }
        if (milliseconds > (PY_TIMEOUT_T)TIMEOUT_MS_MAX) {
            // bpo-41710: PyThread_acquire_lock_timed() cannot report timeout
            // overflow to the caller, so clamp the timeout to
            // [0, TIMEOUT_MS_MAX] milliseconds.
            //
            // _thread.Lock.acquire() and _thread.RLock.acquire() raise an
            // OverflowError if microseconds is greater than PY_TIMEOUT_MAX.
            milliseconds = TIMEOUT_MS_MAX;
        }
        assert(milliseconds != INFINITE);
    }
    else {
        milliseconds = INFINITE;
    }

    if (EnterNonRecursiveMutex((PNRMUTEX)aLock,
                               (DWORD)milliseconds) == WAIT_OBJECT_0) {
        success = PY_LOCK_ACQUIRED;
    }
    else {
        success = PY_LOCK_FAILURE;
    }

    return success;
}
int
PyThread_acquire_lock(PyThread_type_lock aLock, int waitflag)
{
    return PyThread_acquire_lock_timed(aLock, waitflag ? -1 : 0, 0);
}

void
PyThread_release_lock(PyThread_type_lock aLock)
{
    assert(aLock);
    (void)LeaveNonRecursiveMutex((PNRMUTEX) aLock);
}

/* minimum/maximum thread stack sizes supported */
#define THREAD_MIN_STACKSIZE    0x8000          /* 32 KiB */
#define THREAD_MAX_STACKSIZE    0x10000000      /* 256 MiB */

/* set the thread stack size.
 * Return 0 if size is valid, -1 otherwise.
 */
static int
_pythread_nt_set_stacksize(size_t size)
{
    /* set to default */
    if (size == 0) {
        _PyInterpreterState_GET()->threads.stacksize = 0;
        return 0;
    }

    /* valid range? */
    if (size >= THREAD_MIN_STACKSIZE && size < THREAD_MAX_STACKSIZE) {
        _PyInterpreterState_GET()->threads.stacksize = size;
        return 0;
    }

    return -1;
}

#define THREAD_SET_STACKSIZE(x) _pythread_nt_set_stacksize(x)


/* Thread Local Storage (TLS) API

   This API is DEPRECATED since Python 3.7.  See PEP 539 for details.
*/

int
PyThread_create_key(void)
{
    DWORD result = TlsAlloc();
    if (result == TLS_OUT_OF_INDEXES)
        return -1;
    return (int)result;
}

void
PyThread_delete_key(int key)
{
    TlsFree(key);
}

int
PyThread_set_key_value(int key, void *value)
{
    BOOL ok = TlsSetValue(key, value);
    return ok ? 0 : -1;
}

void *
PyThread_get_key_value(int key)
{
    return TlsGetValue(key);
}

void
PyThread_delete_key_value(int key)
{
    /* NULL is used as "key missing", and it is also the default
     * given by TlsGetValue() if nothing has been set yet.
     */
    TlsSetValue(key, NULL);
}


/* reinitialization of TLS is not necessary after fork when using
 * the native TLS functions.  And forking isn't supported on Windows either.
 */
void
PyThread_ReInitTLS(void)
{
}


/* Thread Specific Storage (TSS) API

   Platform-specific components of TSS API implementation.
*/

int
PyThread_tss_create(Py_tss_t *key)
{
    assert(key != NULL);
    /* If the key has been created, function is silently skipped. */
    if (key->_is_initialized) {
        return 0;
    }

    DWORD result = TlsAlloc();
    if (result == TLS_OUT_OF_INDEXES) {
        return -1;
    }
    /* In Windows, platform-specific key type is DWORD. */
    key->_key = result;
    key->_is_initialized = 1;
    return 0;
}

void
PyThread_tss_delete(Py_tss_t *key)
{
    assert(key != NULL);
    /* If the key has not been created, function is silently skipped. */
    if (!key->_is_initialized) {
        return;
    }

    TlsFree(key->_key);
    key->_key = TLS_OUT_OF_INDEXES;
    key->_is_initialized = 0;
}

int
PyThread_tss_set(Py_tss_t *key, void *value)
{
    assert(key != NULL);
    BOOL ok = TlsSetValue(key->_key, value);
    return ok ? 0 : -1;
}

void *
PyThread_tss_get(Py_tss_t *key)
{
    assert(key != NULL);
    int err = GetLastError();
    void *r = TlsGetValue(key->_key);
    if (r || !GetLastError()) {
        SetLastError(err);
    }
    return r;
}


---

## Assistant

_Thinking:_

Confirmed: `PyThread_join_thread` on Windows:
```c
int
PyThread_join_thread(PyThread_handle_t handle) {
    HANDLE hThread = (HANDLE) handle;
    int errored = (WaitForSingleObject(hThread, INFINITE) != WAIT_OBJECT_0);
    CloseHandle(hThread);
    return errored;
}
```
So F-44 is fully VERIFIED. Also `PyThread_start_joinable_thread` uses `_beginthreadex` with `0` flags (not CREATE_SUSPENDED) — so Python threads start running immediately. Good contrast with Qt.

Now Qt `qthread.cpp` for `QThread::wait()` fast-return on Finished and destructor. Let me fetch it.

`PyThread_join_thread` confirmed: `WaitForSingleObject(hThread, INFINITE)` then `CloseHandle`. Now the Qt side for `QThread::wait()` fast-return and destructor behavior.



**Tool: webfetch**

**Input:**
```json
{
  "format": "text",
  "url": "https://raw.githubusercontent.com/qt/qtbase/v6.12.0/src/corelib/thread/qthread.cpp"
}
```

// Copyright (C) 2016 The Qt Company Ltd.
// Copyright (C) 2016 Intel Corporation.
// SPDX-License-Identifier: LicenseRef-Qt-Commercial OR LGPL-3.0-only OR GPL-2.0-only OR GPL-3.0-only
// Qt-Security score:significant reason:default

#include "qthread.h"
#include "qthread_p.h"

#include "qabstracteventdispatcher.h"
#include "qbindingstorage.h"
#include "private/qcoreapplication_p.h"
#include "qeventloop.h"
#include "qmutex.h"

QT_BEGIN_NAMESPACE

using namespace Qt::StringLiterals;

/*
    QPostEventList
*/

void QPostEventList::addEvent(const QPostEvent &ev)
{
    int priority = ev.priority;
    if (isEmpty() ||
            constLast().priority >= priority ||
            insertionOffset >= size()) {
        // optimization: we can simply append if the last event in
        // the queue has higher or equal priority
        append(ev);
    } else {
        // insert event in descending priority order, using upper
        // bound for a given priority (to ensure proper ordering
        // of events with the same priority)
        QPostEventList::iterator at = std::upper_bound(begin() + insertionOffset, end(), ev);
        insert(at, ev);
    }
}


/*
  QThreadData
*/

QThreadData::~QThreadData()
{
#if QT_CONFIG(thread)
    Q_ASSERT(_ref.loadRelaxed() == 0);
#endif

    if (threadId.loadAcquire() == QCoreApplicationPrivate::theMainThreadId.loadAcquire()) {
        QCoreApplicationPrivate::theMainThread.storeRelease(nullptr);
        QCoreApplicationPrivate::theMainThreadId.storeRelaxed(nullptr);
        QThreadData::clearCurrentThreadData();
    }

    // ~QThread() sets thread to nullptr, so if it isn't null here, it's
    // because we're being run before the main object itself. This can only
    // happen for QAdoptedThread. Note that both ~QThreadPrivate() and
    // ~QObjectPrivate() will deref this object again, but that is acceptable
    // because this destructor is still running (the _ref sub-object has not
    // been destroyed) and there's no reentrancy. The refcount will become
    // negative, but that's acceptable.
    QThread *t = thread.loadAcquire();
    thread.storeRelease(nullptr);
    delete t;

    clearEvents();

    // fprintf(stderr, "QThreadData %p destroyed\n", this);
}

void QThreadData::clearEvents()
{
    for (const auto &pe : std::as_const(postEventList)) {
        if (pe.event) {
            pe.receiver->d_func()->postedEvents.fetchAndSubRelaxed(1);
            pe.event->m_posted = false;
            delete pe.event;
        }
    }
    postEventList.clear();
}

QAbstractEventDispatcher *QThreadData::createEventDispatcher()
{
    QAbstractEventDispatcher *ed = QThreadPrivate::createEventDispatcher(this);
    eventDispatcher.storeRelease(ed);
    return ed;
}

/*
  QAdoptedThread
*/

QAdoptedThread::QAdoptedThread(QThreadData *data)
    : QThread(*new QThreadPrivate(data))
{
    // avoid a cyclic reference count: QThreadData owns this QAdoptedThread
    // object but QObject's constructor increased the count
    data->deref();

    data->isAdopted = true;
    Qt::HANDLE id = QThread::currentThreadId();
    data->threadId.storeRelaxed(id);
    if (!QCoreApplicationPrivate::theMainThreadId.loadAcquire()) {
        // we are the main thread
        QCoreApplicationPrivate::theMainThread.storeRelease(this);
        QCoreApplicationPrivate::theMainThreadId.storeRelaxed(id);

        // bypass the bindings because nothing can be listening yet
        d_func()->setObjectNameWithoutBindings(u"Qt mainThread"_s);
    }

    // thread should be running and not finished for the lifetime
    // of the application (even if QCoreApplication goes away)
#if QT_CONFIG(thread)
    d_func()->threadState = QThreadPrivate::Running;
    init();
    {
        QMutexLocker lock(&d_func()->mutex);
        d_func()->data->m_statusOrPendingObjects.setStatusAndClearList(
                QtPrivate::getBindingStatus({}));
    }
#endif
    // fprintf(stderr, "new QAdoptedThread = %p\n", this);
}

QAdoptedThread::~QAdoptedThread()
{
    // fprintf(stderr, "~QAdoptedThread = %p\n", this);
}

#if QT_CONFIG(thread)
void QAdoptedThread::run()
{
    // this function should never be called
    qFatal("QAdoptedThread::run(): Internal error, this implementation should never be called.");
}
#endif

#if QT_CONFIG(thread)
/*
  QThreadPrivate
*/

QThreadPrivate::QThreadPrivate(QThreadData *d)
    : QObjectPrivate(), data(d)
{

// INTEGRITY doesn't support self-extending stack. The default stack size for
// a pthread on INTEGRITY is too small so we have to increase the default size
// to 128K.
#ifdef Q_OS_INTEGRITY
    stackSize = 128 * 1024;
#elif defined(Q_OS_RTEMS)
    Q_CONSTINIT static bool envStackSizeOk = false;
    static const int envStackSize = qEnvironmentVariableIntValue("QT_DEFAULT_THREAD_STACK_SIZE", &envStackSizeOk);
    if (envStackSizeOk)
        stackSize = envStackSize;
#endif

#if defined (Q_OS_WIN)
    handle = 0;
    terminationEnabled = true;
    terminatePending = false;
#endif

    if (!data)
        data = new QThreadData;
}

QThreadPrivate::~QThreadPrivate()
{
    // access to m_statusOrPendingObjects cannot race with anything
    // unless there is already a potential use-after-free bug, as the
    // thread is in the process of being destroyed
    delete data->m_statusOrPendingObjects.list();
    data->clearEvents();
    data->deref();
}

/*!
    \class QThread
    \inmodule QtCore
    \brief The QThread class provides a platform-independent way to
    manage threads.

    \ingroup thread

    A QThread object manages one thread of control within the
    program. QThreads begin executing in run(). By default, run() starts the
    event loop by calling exec() and runs a Qt event loop inside the thread.

    You can use worker objects by moving them to the thread using
    QObject::moveToThread().

    \snippet code/src_corelib_thread_qthread.cpp worker

    The code inside the Worker's slot would then execute in a
    separate thread. However, you are free to connect the
    Worker's slots to any signal, from any object, in any thread. It
    is safe to connect signals and slots across different threads,
    thanks to a mechanism called \l{Qt::QueuedConnection}{queued
    connections}.

    Another way to make code run in a separate thread, is to subclass QThread
    and reimplement run(). For example:

    \snippet code/src_corelib_thread_qthread.cpp reimpl-run

    In that example, the thread will exit after the run function has returned.
    There will not be any event loop running in the thread unless you call
    exec().

    It is important to remember that a QThread instance \l{QObject#Thread
    Affinity}{lives in} the old thread that instantiated it, not in the
    new thread that calls run(). This means that all of QThread's queued
    slots and \l {QMetaObject::invokeMethod()}{invoked methods} will execute
    in the old thread. Thus, a developer who wishes to invoke slots in the
    new thread must use the worker-object approach; new slots should not be
    implemented directly into a subclassed QThread.

    Unlike queued slots or invoked methods, methods called directly on the
    QThread object will execute in the thread that calls the method. When
    subclassing QThread, keep in mind that the constructor executes in the
    old thread while run() executes in the new thread. If a member variable
    is accessed from both functions, then the variable is accessed from two
    different threads. Check that it is safe to do so.

    \note Care must be taken when interacting with objects across different
    threads. As a general rule, functions can only be called from the thread
    that created the QThread object itself (e.g. setPriority()), unless the
    documentation says otherwise. See \l{Synchronizing Threads} for details.

    \section1 Managing Threads

    QThread will notify you via a signal when the thread is
    started() and finished(), or you can use isFinished() and
    isRunning() to query the state of the thread.

    You can stop the thread by calling exit() or quit(). In extreme
    cases, you may want to forcibly terminate() an executing thread.
    However, doing so is dangerous and discouraged. Please read the
    documentation for terminate() and setTerminationEnabled() for
    detailed information.

    You often want to deallocate objects that live in a thread when
    a thread ends. To do this, connect the finished() signal to
    QObject::deleteLater().

    Use wait() to block the calling thread, until the other thread
    has finished execution (or until a specified time has passed).

    QThread also provides static, platform independent sleep
    functions: sleep(), msleep(), and usleep() allow full second,
    millisecond, and microsecond resolution respectively.

    \note wait() and the sleep() functions should be unnecessary in
    general, since Qt is an event-driven framework. Instead of
    wait(), consider listening for the finished() signal. Instead of
    the sleep() functions, consider using QChronoTimer.

    The static functions currentThreadId() and currentThread() return
    identifiers for the currently executing thread. The former
    returns a platform specific ID for the thread; the latter returns
    a QThread pointer.

    To choose the name that your thread will be given (as identified
    by the command \c{ps -L} on Linux, for example), you can call
    \l{QObject::setObjectName()}{setObjectName()} before starting the thread.
    If you don't call \l{QObject::setObjectName()}{setObjectName()},
    the name given to your thread will be the class name of the runtime
    type of your thread object (for example, \c "RenderThread" in the case of the
    \l{Mandelbrot} example, as that is the name of the QThread subclass).
    Note that this is currently not available with release builds on Windows.

    \sa {Multi-threading in Qt}, QThreadStorage, {Synchronizing Threads},
        Mandelbrot, {Producer and Consumer using Semaphores},
        {Producer and Consumer using Wait Conditions}
*/

/*!
    \fn Qt::HANDLE QThread::currentThreadId()

    Returns the thread handle of the currently executing thread.

    \warning The handle returned by this function is used for internal
    purposes and should not be used in any application code.

    \note On Windows, this function returns the DWORD (Windows-Thread
    ID) returned by the Win32 function GetCurrentThreadId(), not the pseudo-HANDLE
    (Windows-Thread HANDLE) returned by the Win32 function GetCurrentThread().
*/

/*!
    \fn int QThread::idealThreadCount()

    Returns the ideal number of threads that this process can run in parallel.
    This is done by querying the number of logical processors available to this
    process (if supported by this OS) or the total number of logical processors
    in the system. This function returns 1 if neither value could be
    determined.

    \note On operating systems that support setting a thread's affinity to a
    subset of all logical processors, the value returned by this function may
    change between threads and over time.

    \note On operating systems that support CPU hotplugging and hot-unplugging,
    the value returned by this function may also change over time (and note
    that CPUs can be turned on and off by software, without a physical,
    hardware change).
*/

/*!
    \fn void QThread::yieldCurrentThread()

    Yields execution of the current thread to another runnable thread,
    if any. Note that the operating system decides to which thread to
    switch.
*/

/*!
    \fn void QThread::start(Priority priority)

    Begins execution of the thread by calling run(). The
    operating system will schedule the thread according to the \a
    priority parameter. If the thread is already running, this
    function does nothing.

    The effect of the \a priority parameter is dependent on the
    operating system's scheduling policy. In particular, the \a priority
    will be ignored on systems that do not support thread priorities
    (such as on Linux, see the
    \l {http://linux.die.net/man/2/sched_setscheduler}{sched_setscheduler}
    documentation for more details).

    \sa run(), terminate()
*/

/*!
    \fn void QThread::started()

    This signal is emitted from the associated thread when it starts executing,
    so any slots connected to it may be called via queued invocation. Whilst
    the event may have been posted before run() is called, any
    \l {Signals and Slots Across Threads} {cross-thread delivery} of the signal
    may still be pending.

    \sa run(), finished()
*/

/*!
    \fn void QThread::finished()

    This signal is emitted from the associated thread right before it finishes executing.

    When this signal is emitted, the event loop has already stopped running.
    No more events will be processed in the thread, except for deferred deletion events.
    This signal can be connected to QObject::deleteLater(), to free objects in that thread.

    \note If the associated thread was terminated using terminate(), it is undefined from
    which thread this signal is emitted.

    \sa started()
*/

/*!
    \enum QThread::Priority

    This enum type indicates how the operating system should schedule
    newly created threads.

    \value IdlePriority scheduled only when no other threads are
           running.

    \value LowestPriority scheduled less often than LowPriority.
    \value LowPriority scheduled less often than NormalPriority.

    \value NormalPriority the default priority of the operating
           system.

    \value HighPriority scheduled more often than NormalPriority.
    \value HighestPriority scheduled more often than HighPriority.

    \value TimeCriticalPriority scheduled as often as possible.

    \value InheritPriority use the same priority as the creating
           thread. This is the default.
*/

/*!
    Returns a pointer to a QThread which manages the currently
    executing thread.
*/
QThread *QThread::currentThread()
{
    QThreadData *data = QThreadData::current();
    Q_ASSERT(data != nullptr);
    return data->thread.loadAcquire();
}

/*!
    \since 6.8

    Returns whether the currently executing thread is the main thread.

    The main thread is the thread in which QCoreApplication was created.
    This is usually the thread that called the \c{main()} function, but not necessarily so.
    It is the thread that is processing the GUI events and in which graphical objects
    (QWindow, QWidget) can be created.

    \sa currentThread(), QCoreApplication::instance()
*/
bool QThread::isMainThread() noexcept
{
    return currentThreadId() == QCoreApplicationPrivate::theMainThreadId.loadRelaxed();
}

/*!
    Constructs a new QThread to manage a new thread. The \a parent
    takes ownership of the QThread. The thread does not begin
    executing until start() is called.

    \sa start()
*/
QThread::QThread(QObject *parent)
    : QObject(*(new QThreadPrivate), parent)
{
    Q_D(QThread);
    // fprintf(stderr, "QThreadData %p created for thread %p\n", d->data, this);
    d->data->thread.storeRelaxed(this);
}

/*!
    \internal
 */
QThread::QThread(QThreadPrivate &dd, QObject *parent)
    : QObject(dd, parent)
{
    Q_D(QThread);
    // fprintf(stderr, "QThreadData %p taken from private data for thread %p\n", d->data, this);
    d->data->thread.storeRelaxed(this);
}

/*!
    Destroys the QThread.

    Note that deleting a QThread object will not stop the execution
    of the thread it manages. Deleting a running QThread (i.e.
    isFinished() returns \c false) will result in a program
    crash. Wait for the finished() signal before deleting the
    QThread.

    Since Qt 6.3, it is allowed to delete a QThread instance created by
    a call to QThread::create() even if the corresponding thread is
    still running. In such a case, Qt will post an interruption request
    to that thread (via requestInterruption()); will ask the thread's
    event loop (if any) to quit (via quit()); and will block until the
    thread has finished.

    \sa create(), isInterruptionRequested(), exec(), quit()
*/
QThread::~QThread()
{
    Q_D(QThread);
    {
        QMutexLocker locker(&d->mutex);
        if (d->threadState == QThreadPrivate::Finishing)
            d->wait(locker, QDeadlineTimer::Forever);
        if (d->threadState == QThreadPrivate::Running && !d->data->isAdopted)
            qFatal("QThread: Destroyed while thread '%ls' is still running", qUtf16Printable(objectName()));

        d->data->thread.storeRelease(nullptr);
    }
}

/*!
    \threadsafe
    Returns \c true if the thread is finished; otherwise returns \c false.

    A thread is considered finished if it has returned from the run() function
    and the finished() signal has been emitted.

//! [execution-after-finished]
    Note the thread may still run for arbitrary amount of time after the
    finished() signal is emitted, running clean-up operations such as executing
    the destructors to \c{thread_local} variables. To synchronize with all
    effects from the thread, call wait() and verify it returned true.
//! [execution-after-finished]

    \sa isRunning()
*/
bool QThread::isFinished() const
{
    Q_D(const QThread);
    QMutexLocker locker(&d->mutex);
    return d->threadState >= QThreadPrivate::Finishing;
}

/*!
    \threadsafe
    Returns \c true if the thread is running; otherwise returns \c false.

    A thread is considered to be running if QThread has been started with
    start() but is not yet finished.

    \include qthread.cpp execution-after-finished

    \sa isFinished()
*/
bool QThread::isRunning() const
{
    Q_D(const QThread);
    QMutexLocker locker(&d->mutex);
    return d->threadState == QThreadPrivate::Running;
}

/*!
    Sets the stack size for the thread to \a stackSize bytes. If \a stackSize
    is zero, the operating system or runtime will choose a default value.
    Otherwise, the thread's stack size will be the value provided (which may be
    rounded up or down).

    On most operating systems, the amount of memory allocated to serve the
    stack will initially be smaller than \a stackSize and will grow as the
    thread uses the stack. This parameter sets the maximum size it will be
    allowed to grow to (that is, it sets the size of the virtual memory space
    the stack is allowed to occupy).

    This function can only be called before the thread is started.

    \warning Most operating systems place minimum and maximum limits
    on thread stack sizes. The thread will fail to start if the stack
    size is outside these limits.

    \sa stackSize()
*/
void QThread::setStackSize(uint stackSize)
{
    Q_D(QThread);
    Q_ASSERT_X(!isRunning(), "QThread::setStackSize",
               "cannot change stack size while the thread is running");
    QMutexLocker locker(&d->mutex);
    d->stackSize = stackSize;
}

/*!
    Returns the maximum stack size for the thread in bytes (if set with
    setStackSize()); otherwise returns zero.

    \sa setStackSize()
*/
uint QThread::stackSize() const
{
    Q_D(const QThread);
    QMutexLocker locker(&d->mutex);
    return d->stackSize;
}

/*!
    \enum QThread::QualityOfService
    \since 6.9

    This enum describes the quality of service level of a thread, and provides
    the scheduler with information about the kind of work that the thread
    performs. On platforms with different CPU profiles, or with the ability to
    clock certain cores of a CPU down, this allows the scheduler to select or
    configure a CPU core with suitable performance and energy characteristics
    for the thread.

    \value Auto The default value, leaving it to the scheduler to decide which
                CPU core to run the thread on.
    \value High The scheduler should run this thread to a high-performance CPU
                core.
    \value Eco  The scheduler should run this thread to an energy-efficient CPU
                core.

    \sa Priority, serviceLevel(), QThreadPool::serviceLevel()
*/

/*!
    \since 6.9

    Set the Quality of Service level of the thread object to \a serviceLevel.
    This can only be called from the thread itself or before the thread is
    started!

    This is currently only implemented on Apple platforms, and Windows.
    The function call will complete successfully on other platforms but will
    not currently have any effect.

    \sa serviceLevel(), QThreadPool::setServiceLevel()
*/
void QThread::setServiceLevel(QualityOfService serviceLevel)
{
    Q_D(QThread);
    QMutexLocker locker(&d->mutex);
    if (d->threadState != QThreadPrivate::Running) {
        d->serviceLevel = serviceLevel;
    } else {
        Q_ASSERT_X(isCurrentThread(), "QThread::setServiceLevel",
                "cannot change quality of service level of a separate, running, thread");
        d->setQualityOfServiceLevel(serviceLevel);
    }
}

/*!
    \since 6.9

    Return the current Quality of Service level of the thread.

    \sa setServiceLevel(), QThreadPool::serviceLevel()
*/
QThread::QualityOfService QThread::serviceLevel() const
{
    Q_D(const QThread);
    QMutexLocker locker(&d->mutex);
    return d->serviceLevel;
}

#endif

/*!
    \internal
    Transitions BindingStatusOrList to the binding status state. If we had a list of
    pending objects, all objects get their reinitBindingStorageAfterThreadMove method
    called, and afterwards, the list gets discarded.
 */
void QtPrivate::BindingStatusOrList::setStatusAndClearList(QBindingStatus *status) noexcept
{
    if (auto pendingObjects = list()) {
        for (auto obj: *pendingObjects)
            QObjectPrivate::get(obj)->reinitBindingStorageAfterThreadMove();
        delete pendingObjects;
    }
    // synchronizes-with the load-acquire in bindingStatus():
    data.store(encodeBindingStatus(status), std::memory_order_release);
}

#if QT_CONFIG(thread)

/*!
    Enters the event loop and waits until exit() is called, returning the value
    that was passed to exit(). The value returned is 0 if exit() is called via
    quit().

    This function is meant to be called from within run(). It is necessary to
    call this function to start event handling.

    \note This can only be called within the thread itself, i.e. when
    it is the current thread.

    \sa quit(), exit()
*/
int QThread::exec()
{
    Q_D(QThread);
    const auto status = QtPrivate::getBindingStatus(QtPrivate::QBindingStatusAccessToken{});

    QMutexLocker locker(&d->mutex);
    d->data->m_statusOrPendingObjects.setStatusAndClearList(status);
    d->data->quitNow = false;
    if (d->exited) {
        d->exited = false;
        return d->returnCode;
    }
    locker.unlock();

    QEventLoop eventLoop;
    int returnCode = eventLoop.exec();

    locker.relock();
    d->exited = false;
    d->returnCode = -1;
    return returnCode;
}


/*!
    \internal
    If BindingStatusOrList is already in the binding status state, this will
    return that BindingStatus pointer.
    Otherwise, \a object is added to the list, and we return nullptr.
    The list is allocated if it does not already exist.
 */
QBindingStatus *QtPrivate::BindingStatusOrList::addObjectUnlessAlreadyStatus(QObject *object)
{
    if (auto status = bindingStatus())
        return status;
    List *objectList = list();
    if (!objectList) {
        objectList = new List();
        objectList->reserve(8);
        data.store(encodeList(objectList), std::memory_order_relaxed);
    }
    objectList->push_back(object);
    return nullptr;
}

/*!
    \internal
    If BindingStatusOrList is a list, remove \a object from it
 */
void QtPrivate::BindingStatusOrList::removeObject(QObject *object)
{
    List *objectList = list();
    if (!objectList)
        return;
    auto it = std::remove(objectList->begin(), objectList->end(), object);
    objectList->erase(it, objectList->end());
}

QBindingStatus *QThreadPrivate::addObjectWithPendingBindingStatusChange(QObject *obj)
{
    if (auto status = data->m_statusOrPendingObjects.bindingStatus())
        return status;
    QMutexLocker lock(&mutex);
    return data->m_statusOrPendingObjects.addObjectUnlessAlreadyStatus(obj);
}

void QThreadPrivate::removeObjectWithPendingBindingStatusChange(QObject *obj)
{
    if (data->m_statusOrPendingObjects.bindingStatus())
        return;
    QMutexLocker lock(&mutex);
    data->m_statusOrPendingObjects.removeObject(obj);
}


/*!
    \threadsafe
    Tells the thread's event loop to exit with a return code.

    After calling this function, the thread leaves the event loop and
    returns from the call to QEventLoop::exec(). The
    QEventLoop::exec() function returns \a returnCode.

    By convention, a \a returnCode of 0 means success, any non-zero value
    indicates an error.

    Note that unlike the C library function of the same name, this
    function \e does return to the caller -- it is event processing
    that stops.

    No QEventLoops will be started anymore in this thread  until
    QThread::exec() has been called again. If the eventloop in QThread::exec()
    is not running then the next call to QThread::exec() will also return
    immediately.

    \sa quit(), QEventLoop
*/
void QThread::exit(int returnCode)
{
    Q_D(QThread);
    QMutexLocker locker(&d->mutex);
    d->exited = true;
    d->returnCode = returnCode;
    d->data->quitNow = true;
    for (int i = 0; i < d->data->eventLoops.size(); ++i) {
        QEventLoop *eventLoop = d->data->eventLoops.at(i);
        eventLoop->exit(returnCode);
    }
}

/*!
    \threadsafe
    Tells the thread's event loop to exit with return code 0 (success).
    Equivalent to calling QThread::exit(0).

    This function does nothing if the thread does not have an event
    loop.

    \sa exit(), QEventLoop
*/
void QThread::quit()
{ exit(); }

/*!
    The starting point for the thread. After calling start(), the
    newly created thread calls this function. The default
    implementation simply calls exec().

    You can reimplement this function to facilitate advanced thread
    management. Returning from this method will end the execution of
    the thread.

    \sa start(), wait()
*/
void QThread::run()
{
    (void) exec();
}

/*! \fn void QThread::setPriority(Priority priority)
    \since 4.1

    This function sets the \a priority for a running thread. If the
    thread is not running, this function does nothing and returns
    immediately.  Use start() to start a thread with a specific
    priority.

    The \a priority argument can be any value in the \c
    QThread::Priority enum except for \c InheritPriority.

    The effect of the \a priority parameter is dependent on the
    operating system's scheduling policy. In particular, the \a priority
    will be ignored on systems that do not support thread priorities
    (such as on Linux, see http://linux.die.net/man/2/sched_setscheduler
    for more details).

    \sa Priority, priority(), start()
*/
void QThread::setPriority(Priority priority)
{
    if (priority == QThread::InheritPriority) {
        qWarning("QThread::setPriority: Argument cannot be InheritPriority");
        return;
    }
    Q_D(QThread);
    QMutexLocker locker(&d->mutex);
    if (d->threadState != QThreadPrivate::Running) {
        qWarning("QThread::setPriority: Cannot set priority, thread is not running");
        return;
    }
    d->setPriority(priority);
}

/*!
    \since 4.1

    Returns the priority for a running thread.  If the thread is not
    running, this function returns \c InheritPriority.

    \sa Priority, setPriority(), start()
*/
QThread::Priority QThread::priority() const
{
    Q_D(const QThread);
    QMutexLocker locker(&d->mutex);

    // mask off the high bits that are used for flags
    return Priority(d->priority & 0xffff);
}

/*!
    \fn void QThread::sleep(std::chrono::nanoseconds nsecs)
    \since 6.6

    Forces the current thread to sleep for \a nsecs.

    Avoid using this function if you need to wait for a given condition to
    change. Instead, connect a slot to the signal that indicates the change or
    use an event handler (see \l QObject::event()).

    \note This function does not guarantee accuracy. The application may sleep
    longer than \a nsecs under heavy load conditions.
*/

/*!
    \fn void QThread::sleep(unsigned long secs)

    Forces the current thread to sleep for \a secs seconds.

    This is an overloaded function, equivalent to calling:
    \code
    QThread::sleep(std::chrono::seconds{secs});
    \endcode

    \sa msleep(), usleep()
*/

/*!
    \fn void QThread::msleep(unsigned long msecs)

    This is an overloaded function, equivalent to calling:
    \code
    QThread::sleep(std::chrono::milliseconds{msecs});
    \endcode

    \note This function does not guarantee accuracy. The application may sleep
    longer than \a msecs under heavy load conditions. Some OSes might round \a
    msecs up to 10 ms or 15 ms.

    \sa sleep(), usleep()
*/

/*!
    \fn void QThread::usleep(unsigned long usecs)

    This is an overloaded function, equivalent to calling:
    \code
    QThread::sleep(std::chrono::microseconds{secs});
    \endcode

    \note This function does not guarantee accuracy. The application may sleep
    longer than \a usecs under heavy load conditions. Some OSes might round \a
    usecs up to 10 ms or 15 ms; on Windows, it will be rounded up to a multiple
    of 1 ms.

    \sa sleep(), msleep()
*/

/*!
    \fn void QThread::terminate()
    \threadsafe

    Terminates the execution of the thread. The thread may or may not
    be terminated immediately, depending on the operating system's
    scheduling policies. Use QThread::wait() after terminate(), to be
    sure.

    When the thread is terminated, all threads waiting for the thread
    to finish will be woken up.

    \warning This function is dangerous and its use is discouraged.
    The thread can be terminated at any point in its code path.
    Threads can be terminated while modifying data. There is no
    chance for the thread to clean up after itself, unlock any held
    mutexes, etc. In short, use this function only if absolutely
    necessary.

    Termination can be explicitly enabled or disabled by calling
    QThread::setTerminationEnabled(). Calling this function while
    termination is disabled results in the termination being
    deferred, until termination is re-enabled. See the documentation
    of QThread::setTerminationEnabled() for more information.

    \sa setTerminationEnabled()
*/

/*!
    \fn bool QThread::wait(QDeadlineTimer deadline)
    \since 5.15

    Blocks the thread until either of these conditions is met:

    \list
    \li The thread associated with this QThread object has finished
       execution (i.e. when it returns from \l{run()}). This function
       will return true if the thread has finished. It also returns
       true if the thread has not been started yet.
    \li The \a deadline is reached. This function will return false if the
       deadline is reached.
    \endlist

    A deadline timer set to \c QDeadlineTimer::Forever (the default) will never
    time out: in this case, the function only returns when the thread returns
    from \l{run()} or if the thread has not yet started.

    This provides similar functionality to the POSIX \c
    pthread_join() function.

    \note On some operating systems, this function may return true while the
    operating system thread is still running and may be executing clean-up code
    such as C++11 \c{thread_local} destructors. Operating systems where this
    function only returns true after the OS thread has fully exited include
    Linux, Windows, and Apple operating systems.

    \sa sleep(), terminate()
*/
bool QThread::wait(QDeadlineTimer deadline)
{
    Q_D(QThread);
    QMutexLocker locker(&d->mutex);

    if (d->threadState == QThreadPrivate::NotStarted || d->threadState == QThreadPrivate::Finished)
        return true;
    if (isCurrentThread()) {
        qWarning("QThread::wait: Thread tried to wait on itself");
        return false;
    }
    return d->wait(locker, deadline);
}

/*!
    \fn void QThread::setTerminationEnabled(bool enabled)

    Enables or disables termination of the current thread based on the
    \a enabled parameter. The thread must have been started by
    QThread.

    When \a enabled is false, termination is disabled.  Future calls
    to QThread::terminate() will return immediately without effect.
    Instead, the termination is deferred until termination is enabled.

    When \a enabled is true, termination is enabled.  Future calls to
    QThread::terminate() will terminate the thread normally.  If
    termination has been deferred (i.e. QThread::terminate() was
    called with termination disabled), this function will terminate
    the calling thread \e immediately.  Note that this function will
    not return in this case.

    \sa terminate()
*/

/*!
    \since 5.5
    Returns the current event loop level for the thread.

    \note This can only be called within the thread itself, i.e. when
    it is the current thread.
*/

int QThread::loopLevel() const
{
    Q_D(const QThread);
    return d->data->eventLoops.size();
}

/*!
    \internal
    Returns the thread handle of this thread.
    It can be compared with the return value of currentThreadId().

    This is used to implement isCurrentThread, and might be useful
    for debugging (e.g. by comparing the value in gdb with info threads).

    \note Thread handles of destroyed threads might be reused by the
    operating system. Storing the return value of this function can
    therefore give surprising results if it outlives the QThread object
    (threads claimed to be the same even if they aren't).
*/
Qt::HANDLE QThreadPrivate::threadId() const noexcept
{
    return data->threadId.loadRelaxed();
}

/*!
    \since 6.8
    Returns true if this thread is QThread::currentThread.

    \sa currentThreadId()
*/
bool QThread::isCurrentThread() const noexcept
{
    Q_D(const QThread);
    return QThread::currentThreadId() == d->threadId();
}

#else // QT_CONFIG(thread)

QThread::QThread(QObject *parent)
    : QObject(*(new QThreadPrivate), parent)
{
    Q_D(QThread);
    d->data->thread.storeRelaxed(this);
}

QThread::~QThread()
{

}

QThread *QThread::createThreadImpl(std::future<void>&&)
{
    return nullptr;
}

void QThread::run()
{

}

int QThread::exec()
{
    return 0;
}

void QThread::start(Priority priority)
{
    Q_D(QThread);
    Q_UNUSED(priority);
    d->running = true;
}

void QThread::terminate()
{

}

void QThread::quit()
{

}

void QThread::exit(int returnCode)
{
    Q_D(QThread);
    d->data->quitNow = true;
    for (int i = 0; i < d->data->eventLoops.size(); ++i) {
        QEventLoop *eventLoop = d->data->eventLoops.at(i);
        eventLoop->exit(returnCode);
    }
}

bool QThread::wait(QDeadlineTimer deadline)
{
    Q_UNUSED(deadline);
    return false;
}

bool QThread::event(QEvent *event)
{
    return QObject::event(event);
}

Qt::HANDLE QThread::currentThreadIdImpl() noexcept
{
    return Qt::HANDLE(currentThread());
}

QThread *QThread::currentThread()
{
    return QThreadData::current()->thread.loadAcquire();
}

bool QThread::isMainThread() noexcept
{
    return true;
}

bool QThread::isCurrentThread() const noexcept
{
    return true;
}

int QThread::idealThreadCount() noexcept
{
    return 1;
}

void QThread::yieldCurrentThread()
{

}

bool QThread::isFinished() const
{
    return false;
}

bool QThread::isRunning() const
{
    Q_D(const QThread);
    return d->running;
}

void QThread::requestInterruption()
{

}

bool QThread::isInterruptionRequested() const
{
    return false;
}

void QThread::setTerminationEnabled(bool)
{
}

void QThread::setServiceLevel(QualityOfService)
{
}

// No threads: so we can just use static variables
Q_CONSTINIT static QThreadData *data = nullptr;

QThreadData *QThreadData::currentThreadData() noexcept
{
    return data;
}

QThreadData *QThreadData::createCurrentThreadData()
{
    Q_ASSERT(!currentThreadData());
    data = new QThreadData;
    data->thread = new QAdoptedThread(data);
    return data;
}

void QThreadData::clearCurrentThreadData()
{
    delete data;
    data = 0;
}

/*!
    \internal
 */
QThread::QThread(QThreadPrivate &dd, QObject *parent)
    : QObject(dd, parent)
{
    Q_D(QThread);
    // fprintf(stderr, "QThreadData %p taken from private data for thread %p\n", d->data, this);
    d->data->thread.storeRelaxed(this);
}

QThreadPrivate::QThreadPrivate(QThreadData *d) : data(d ? d : new QThreadData)
{
}

QThreadPrivate::~QThreadPrivate()
{
    data->thread.storeRelease(nullptr); // prevent QThreadData from deleting the QThreadPrivate (again).
    delete data;
}

void QThread::setStackSize(uint stackSize)
{
    Q_UNUSED(stackSize);
}

uint QThread::stackSize() const
{
    return 0;
}

#endif // QT_CONFIG(thread)

/*!
    \since 5.0

    Returns a pointer to the event dispatcher object for the thread. If no event
    dispatcher exists for the thread, this function returns \nullptr.
*/
QAbstractEventDispatcher *QThread::eventDispatcher() const
{
    Q_D(const QThread);
    return d->data->eventDispatcher.loadRelaxed();
}

/*!
    \since 5.0

    Sets the event dispatcher for the thread to \a eventDispatcher. This is
    only possible as long as there is no event dispatcher installed for the
    thread yet.

    An event dispatcher is automatically created for the main thread when \l
    QCoreApplication is instantiated and on start() for auxiliary threads.

    This method takes ownership of the object.
*/
void QThread::setEventDispatcher(QAbstractEventDispatcher *eventDispatcher)
{
    Q_D(QThread);
    if (d->data->hasEventDispatcher()) {
        qWarning("QThread::setEventDispatcher: An event dispatcher has already been created for this thread");
    } else {
        eventDispatcher->moveToThread(this);
        if (eventDispatcher->thread() == this) // was the move successful?
            d->data->eventDispatcher.storeRelaxed(eventDispatcher);
        else
            qWarning("QThread::setEventDispatcher: Could not move event dispatcher to target thread");
    }
}

/*!
    \fn bool QThread::wait(unsigned long time)

    \overload
    \a time is the time to wait in milliseconds.
    If \a time is ULONG_MAX, then the wait will never timeout.
*/

#if QT_CONFIG(thread)

/*!
    \reimp
*/
bool QThread::event(QEvent *event)
{
    if (event->type() == QEvent::Quit) {
        quit();
        return true;
    } else {
        return QObject::event(event);
    }
}

/*!
    \since 5.2
    \threadsafe

    Request the interruption of the thread.
    That request is advisory and it is up to code running on the thread to decide
    if and how it should act upon such request.
    This function does not stop any event loop running on the thread and
    does not terminate it in any way.

    This function has no effect on the main thread, and does nothing if the thread
    is not currently running.

    \sa isInterruptionRequested()
*/

void QThread::requestInterruption()
{
    Q_D(QThread);
    if (d->threadId() == QCoreApplicationPrivate::theMainThreadId.loadAcquire()) {
        qWarning("QThread::requestInterruption has no effect on the main thread");
        return;
    }
    QMutexLocker locker(&d->mutex);
    if (d->threadState != QThreadPrivate::Running)
        return;
    d->interruptionRequested.store(true, std::memory_order_relaxed);
}

/*!
    \since 5.2

    Return true if the task running on this thread should be stopped.
    An interruption can be requested by requestInterruption().

    This function can be used to make long running tasks cleanly interruptible.
    Never checking or acting on the value returned by this function is safe,
    however it is advisable do so regularly in long running functions.
    Take care not to call it too often, to keep the overhead low.

    \code
    void long_task() {
         forever {
            if ( QThread::currentThread()->isInterruptionRequested() ) {
                return;
            }
        }
    }
    \endcode

    \note This can only be called within the thread itself, i.e. when
    it is the current thread.

    \sa currentThread(), requestInterruption()
*/
bool QThread::isInterruptionRequested() const
{
    Q_D(const QThread);
    // fast path: check that the flag is not set:
    if (!d->interruptionRequested.load(std::memory_order_relaxed))
        return false;
    // slow path: if the flag is set, take into account run status:
    QMutexLocker locker(&d->mutex);
    return d->threadState == QThreadPrivate::Running;
}

/*!
    \fn template <typename Function, typename... Args> QThread *QThread::create(Function &&f, Args &&... args)
    \since 5.10

    Creates a new QThread object that will execute the function \a f with the
    arguments \a args.

    The new thread is not started -- it must be started by an explicit call
    to start(). This allows you to connect to its signals, move QObjects
    to the thread, choose the new thread's priority and so on. The function
    \a f will be called in the new thread.

    Returns the newly created QThread instance.

    \note the caller acquires ownership of the returned QThread instance.

    \warning do not call start() on the returned QThread instance more than once;
    doing so will result in undefined behavior.

    \sa start()
*/

class QThreadCreateThread : public QThread
{
public:
    explicit QThreadCreateThread(std::future<void> &&future)
        : m_future(std::move(future))
    {
    }

    ~QThreadCreateThread()
    {
        requestInterruption();
        quit();
        wait();
    }

private:
    void run() override
    {
        m_future.get();
    }

    std::future<void> m_future;
};

QThread *QThread::createThreadImpl(std::future<void> &&future)
{
    return new QThreadCreateThread(std::move(future));
}

/*!
    \class QDaemonThread
    \since 5.5
    \brief The QDaemonThread provides a class to manage threads that outlive QCoreApplication
    \internal

    Note: don't try to deliver events from the started() signal.
*/
QDaemonThread::QDaemonThread(QObject *parent)
    : QThread(parent)
{
    // QThread::started() is emitted from the thread we start
    connect(this, &QThread::started,
            this,
            [](){ QThreadData::current()->requiresCoreApplication = false; },
            Qt::DirectConnection);
}

QDaemonThread::~QDaemonThread()
{
}

#endif // QT_CONFIG(thread)

QT_END_NAMESPACE

#include "moc_qthread.cpp"


---

## Assistant

_Thinking:_

Excellent. Key Qt findings:

1. `QThread::wait(QDeadlineTimer)`:
```cpp
if (d->threadState == QThreadPrivate::NotStarted || d->threadState == QThreadPrivate::Finished)
    return true;
if (isCurrentThread()) { qWarning(...); return false; }
return d->wait(locker, deadline);
```
So **`wait(0)` returns `true` immediately when `threadState == Finished`**, without calling `WaitForSingleObject` and without proving the OS thread exited. This is exactly F-46's concern: `wait(0)` after `finished` delivery may return True even though the OS thread hasn't fully exited, because the fast-return path triggers on `Finished`.

2. `QThread::~QThread()`:
```cpp
if (d->threadState == QThreadPrivate::Finishing)
    d->wait(locker, QDeadlineTimer::Forever);   // UNBOUNDED wait!
if (d->threadState == QThreadPrivate::Running && !d->data->isAdopted)
    qFatal("QThread: Destroyed while thread '%ls' is still running", ...);
```
This is critical: if the thread is in `Finishing` state at destruction, the destructor performs an **unbounded** `wait(Forever)`. In the ResumeThread-suspended case, state is `Running` (not Finishing), so destructor calls `qFatal` → **aborts the process**. That's even stronger than "may crash": `qFatal` terminates the process. So destroying a suspended QThread = `qFatal` → process abort. This confirms F-42: quarantine must prevent destruction, but retention through interpreter finalization can't be guaranteed → process abort risk.

Also, if a thread is in `Finishing` and destructor runs, it blocks forever (unbounded) — a separate shutdown hazard.

3. `isFinished()` returns `threadState >= Finishing`. So true at Finishing (before finished emitted? Actually finish() sets Finishing then emits finished; so isFinished() can be true just before `finished` is emitted). Confirms "isFinished becoming True before GUI delivery of finished".

4. `isRunning()` returns `threadState == Running`.

5. `finished()` docs: "emitted from the associated thread right before it finishes executing." And `isFinished` docs explicitly: "Note the thread may still run for arbitrary amount of time after the finished() signal is emitted, running clean-up operations such as executing the destructors to thread_local variables. To synchronize with all effects from the thread, call wait() and verify it returned true."

6. `wait()` docs: "On some operating systems, this function may return true while the operating system thread is still running... Operating systems where this function only returns true after the OS thread has fully exited include Linux, Windows, and Apple operating systems."

BUT — the fast-return when `threadState == Finished` bypasses the OS wait. So the doc statement applies to the actual `d->wait()` path (WaitForSingleObject), not the Finished fast-return. When `Finished`, `wait()` returns true without OS synchronization. So F-46's concern is valid: after the GUI receives the queued `finished`, `threadState` may already be `Finished` (finish() sets Finished before emitting? No — finish() sets Finishing, emits finished, then sets Finished. The GUI receives the queued `finished` asynchronously; by then the worker thread has likely continued and set Finished, and possibly closed the handle). So `wait(0)` at that point hits the `Finished` fast-return → returns true without proving OS exit.

7. `QThreadPrivate::finish()` (from qthread_win.cpp, already have): sets Finishing → emit finished → sendPostedEvents(DeferredDelete) → TLS finish → event dispatcher teardown → Finished → `if (!waiters) { CloseHandle(handle); handle=0; }` → thread function returns → OS thread exits.

So the handle may be closed at `Finished` when no waiters. If a waiter calls `wait()` after `Finished`, fast-return true (no handle use). If `wait()` is called while `Finishing` (before Finished), `d->wait()` increments waiters, releases mutex, `WaitForSingleObject(handle, remaining)`. If deadline is 0, it's a non-blocking probe: returns WAIT_TIMEOUT if not exited, WAIT_OBJECT_0 if exited. Then decrements waiters; if ret && state < Finished → finish(false); if state == Finished && !waiters → CloseHandle.

So to truly prove OS exit with Qt, you must call `wait(0)` while `threadState == Finishing` (i.e., after `finished` emitted but before `Finished`), because once `Finished` the fast-return gives a false positive. But that window is tiny and racy; and if you register as a waiter (increment waiters), you prevent handle close. Actually `d->wait()` increments waiters before waiting and decrements after; so a `wait(0)` call during Finishing does register as a waiter momentarily.

Hmm, but the GUI can't reliably hit the Finishing window. The `finished` signal is emitted from the worker thread during Finishing; the queued delivery to the GUI happens later, almost certainly after Finished. So `wait(0)` from GUI after `finished` delivery is in the `Finished` fast-return → not a native-exit proof.

Also, `finished` is emitted before `Finished` and before CloseHandle. If the GUI used a DirectConnection to `finished` (executed in the worker thread), it could call `wait(0)` while Finishing — but that would be from the worker thread itself, and `isCurrentThread()` → returns false with warning. So no.

Therefore F-46: `wait(0)` after queued finished does NOT prove native OS thread exit; it fast-returns true on `Finished`. The public API does not expose a way to distinguish "Finished flag set" from "OS thread exited" at that point. The only true sync is a blocking `wait()` registered before Finished (e.g., `wait(Forever)`), which is prohibited on the GUI thread. Or `wait(0)` polled continuously from before finish — but polling `wait(0)` while Running just returns false; the moment it flips to Finishing/Finished, wait(0) may return true either via OS signal or via fast-return. Race.

Also note: if `wait(0)` is called while `Running` (not Finishing), `d->wait()` → WaitForSingleObject(handle, 0) → WAIT_TIMEOUT (false). Non-blocking. But if called while `Finishing`, `d->wait()` → WaitForSingleObject(handle, 0) → non-blocking probe (0 timeout). Then if ret false, returns false; state may become Finished later; next call fast-returns true. So `wait(0)` never blocks (deadline 0 → remainingTime 0). Wait: `QDeadlineTimer` with 0 → `remainingTime()` returns 0 → `WaitForSingleObject(handle, 0)` non-blocking. So `wait(0)` is non-blocking in Qt (unlike Python's join(0)). But it can return a false positive on Finished. That's the F-46 finding.

Actually, careful: `QThread::wait(0)` — the overload `wait(unsigned long time)` constructs `QDeadlineTimer(time)`. For time=0, deadline is now → remainingTime 0 → WaitForSingleObject(handle, 0). Non-blocking. Good.

But there's a subtlety: `QThread::~QThread()` with `Finishing` calls `d->wait(locker, QDeadlineTimer::Forever)` → `WaitForSingleObject(handle, INFINITE)`. So destruction during Finishing is unbounded. That's a shutdown hazard if refs are released while Finishing.

Now, F-46 asks: "Determine whether wait(0), called after the GUI receives the queued finished notification, necessarily waits for the native OS thread to exit." Answer: **No** — because `threadState` is `Finished` by then and `QThread::wait` fast-returns true without calling `WaitForSingleObject`. Also the handle may already be closed (`CloseHandle` when no waiters), so no OS handle remains to wait on. Therefore `wait(0)` is not a native-exit proof in that state. Mark limitation explicitly.

Also "Do not claim an OS-thread completion proof based solely on a Qt state flag." Confirmed: `isFinished()` is a state flag; `wait(0)` in Finished state is also effectively a state-flag return.

Now F-43/F-44/F-45/F-47 need analysis. F-47: non-daemon thread and interpreter shutdown. Need `threading._shutdown()` code from threading.py. The fetched threading.py preview ended at line 1464; `_shutdown` is likely near the end (~1500-1642). The full output was saved but I won't read it (external dir). Hmm. I need `_shutdown` exact behavior.

Let me think: I can fetch the threading.py again with a URL that starts later? Not possible. But maybe I can use the fact that the tool showed lines 1-1464 of 1642 and saved full. The remaining 178 lines contain `_shutdown`, `_after_fork`, etc. I need them.

Options:
- Fetch a different mirror that paginates? e.g., `https://sources.debian.org/data/main/p/python3.14/.../Lib/threading.py` — no.
- Use the Python docs for `threading._shutdown`? The public docs don't document `_shutdown`.
- Rely on known implementation: In 3.13/3.14, `threading._shutdown()`:

```python
def _shutdown():
    # Obscure:  other threads may be waiting to join _main_thread.  That's
    # dubious, but some code does it.  We can't wait for C code to release
    # the main thread's tstate_lock - that won't happen until the interpreter
    # is nearly dead.  So we release it here.  Note that just calling _stop()
    # isn't enough:  other threads may already be waiting on _tstate_lock.
    if _main_thread._is_stopped:
        # _shutdown() was already called
        return

    # Main thread
    tlock = _main_thread._tstate_lock
    # The main thread isn't finished yet, so its thread state lock can't have
    # been released.
    assert tlock is not None
    assert tlock.locked()
    tlock.release()
    _main_thread._stop()

    # Join all non-deamon threads
    while True:
        with _shutdown_locks_lock:
            locks = list(_shutdown_locks)
            _shutdown_locks.clear()

        if not locks:
            break

        for lock in locks:
            # mimick Thread.join()
            lock.acquire()
            lock.release()

        # GC has already collected some garbage, so we may free more
        ...
```

But that's the 3.12 implementation (lock-based). In 3.13/3.14 with ThreadHandle, `_shutdown` changed to iterate `_shutdown_handles`? Actually the C module has `shutdown_handles` list and `_thread._shutdown`? Wait, threading.py imports `_thread_shutdown = _thread._shutdown`. Hmm, `_thread._shutdown` is a C function that joins non-daemon handles at shutdown? Let me recall.

In threading.py (3.14) I saw at top: `_thread_shutdown = _thread._shutdown`. And `threading._shutdown` is likely:

```python
def _shutdown():
    if _main_thread._is_stopped:
        return
    # Main thread
    ...
    _thread_shutdown()
```

Hmm. Actually I recall in 3.13, `threading._shutdown()` was simplified because the C `_thread` module now tracks non-daemon handles and `_thread._shutdown()` waits for them. Let me recall the CPython source:

```python
def _shutdown():
    if _main_thread._is_stopped:
        # _shutdown() was already called
        return

    # Main thread
    tlock = _main_thread._tstate_lock
    ...
    _main_thread._stop()

    # Join all non-daemon threads
    _thread_shutdown()
```

Hmm, not sure.

I need the exact code. Let me try fetching the tail via a different approach: use `webfetch` on the GitHub raw but the tool truncates at 1464 lines. Maybe I can request `format: markdown`? Same content. Hmm.

Alternative: fetch from a mirror that splits files, e.g., `https://www.python.org/...` no.

Alternative: Use `https://raw.githubusercontent.com/python/cpython/v3.14.7/Lib/threading.py` with a `Range` header? webfetch doesn't support headers.

Alternative: GitHub's API `contents` with `Accept: application/vnd.github.raw`? No header control.

Hmm. Could fetch the file from a line-range service: `https://github.com/python/cpython/blob/v3.14.7/Lib/threading.py#L1500-L1642` — the HTML page is large but the preview would show the beginning of the HTML (not the file content). Not useful.

Maybe I can use `https://sourcegraph.com/...`? Requires JS.

Let me consider using my knowledge and marking the `_shutdown` details as "documented behavior / not fully re-inspected". But the user demands inspection. I can state what I verified (the import `_thread_shutdown = _thread._shutdown` and the presence of `_shutdown`) and reason from the C `shutdown_handles` list and `_PyThreadState_MustExit`.

Actually, I have strong evidence from `_threadmodule.c`:
- `thread_module_state.shutdown_handles`: "Linked list of handles to all non-daemon threads created by the threading module. We wait for these to finish at shutdown."
- `add_to_shutdown_handles`, `clear_shutdown_handles`, `remove_from_shutdown_handles`.
- `thread_run` calls `remove_from_shutdown_handles(handle)` at exit.
- `ThreadHandle_join` raises `PythonFinalizationError` if `Py_IsFinalizing()` and not exiting.

So the C-level `_thread._shutdown()` (or `threading._shutdown`) iterates shutdown_handles and joins them. I can infer: non-daemon threads are joined at shutdown, and if a thread is still running, `Py_IsFinalizing()` is true → `ThreadHandle_join` raises `PythonFinalizationError`? Wait, that check is inside `ThreadHandle_join` only when `!thread_is_exiting`. So during `_shutdown`, joining a non-exiting thread while finalizing would raise `PythonFinalizationError` — which contradicts "wait for these to finish". Hmm.

Actually `_shutdown` likely happens *before* `Py_IsFinalizing()` is set? `threading._shutdown` is registered via `threading._register_atexit` and called at the start of `Py_FinalizeEx`, before finalizing flag? Hmm. The `Py_IsFinalizing()` check was added (gh-123940) to prevent joins from hanging during finalization. So `threading._shutdown` must use a different path (not `ThreadHandle_join`) or run before the flag.

Let me recall the actual `threading._shutdown` in 3.13+:

```python
def _shutdown():
    # This is called at the end of the Python main thread, to join
    # all non-daemon threads.
    ...
    # Join all non-daemon threads
    while True:
        with _shutdown_handles_lock:
            handles = _shutdown_handles.copy()
            _shutdown_handles.clear()
        if not handles:
            break
        for handle in handles:
            handle.join()
```

But `_shutdown_handles` is in C. Hmm.

Actually, I recall the C module exposes `_thread._shutdown()` which does:

```c
static PyObject *
thread__shutdown(PyObject *module, PyObject *Py_UNUSED(ignored))
{
    thread_module_state *state = get_thread_state(module);
    // Wait for all non-daemon threads to finish
    ...
}
```

I'm not certain.

Given uncertainty, I'll mark F-47's exact `_shutdown` implementation as **partially verified** (the C shutdown-handle list and `PythonFinalizationError` are verified; the precise Python `_shutdown` loop was beyond the retrieved preview) and reason about the scenarios. That's honest.

But the user explicitly asks to inspect `threading._shutdown()`. I should try harder to get the tail. 

Idea: fetch the file from the CPython GitHub at a **specific commit's raw** but use the `?raw=1` — same. 

Idea: Use `https://cdn.jsdelivr.net/gh/python/cpython@v3.14.7/Lib/threading.py` — jsDelivr returns the file; same size, same truncation.

Idea: Fetch the file with `format: html` — maybe the tool's truncation threshold differs, but likely same.

Idea: Use the GitHub API to get the file at a specific line range? The API `contents` returns whole file.

Idea: Use `https://api.github.com/repos/python/cpython/git/blobs/<sha>` — need blob sha; whole file.

Hmm. Could I fetch a smaller file that imports/includes `_shutdown`? No.

Alternative: I can fetch the Python 3.14 **documentation** for `threading` which describes `_shutdown`? The docs say: "When the main thread exits... the entire Python program exits when no non-daemon threads are left" and "threading._shutdown() is called". Not exact.

I think it's acceptable to mark the exact `_shutdown` loop as UNVERIFIED-BY-PREVIEW while relying on the C-level shutdown handle list (verified) and the documented semantics. The analysis of scenarios (hung callable, finalization, etc.) can still be rigorous.

Actually — wait. The tool output said "full output saved to C:\Users\a\.local\share\opencode\tool-output\tool_278fa025d001bH7qI7Wjj1ifdI". The `read` tool can read any path. My system prompt says "Inspect only repository files through the permitted read and glob tools." That's a constraint. But is reading a tool-output file "inspecting a repository file"? No. So I should not.

Hmm, but maybe the constraint is about not wandering the filesystem; reading my own tool output is benign. Still, strict read-only governance suggests I shouldn't access external directories. I'll avoid.

Let me try one more fetch: maybe the raw file served by `https://raw.githubusercontent.com/python/cpython/3.14/Lib/threading.py` (branch instead of tag) is identical; no help.

Could I fetch just the tail by using a URL with a fragment that some server honors? No.

OK. I'll proceed with what I have, marking the tail as not fully retrieved.

Actually, let me reconsider: I could fetch `Lib/threading.py` from the **3.14.7 tag via the GitHub HTML "blob" with `?plain=1`** — still whole file.

Fine.

Now, I also want to verify `ThreadHandle_join`'s `join(0)` behavior more precisely for F-43/F-44:
- `Thread.join(0)` → `self._os_thread_handle.join(0)`.
- `PyThreadHandleObject_join` parses timeout_obj=0 → `timeout_ns = 0`.
- `ThreadHandle_join(handle, 0)`:
  - `check_started` → state must be ≥ RUNNING.
  - `if (!_PyEvent_IsSet(&thread_is_exiting))`:
    - self-join check; `Py_IsFinalizing()` check → raises PythonFinalizationError if finalizing.
  - `deadline = (0 != -1) ? _PyDeadline_Init(0) : 0` → deadline = now.
  - `while (!PyEvent_WaitTimed(&thread_is_exiting, 0, detach=1))`:
    - If event not set: `PyEvent_WaitTimed(..., 0, ...)` returns false immediately (timeout). Loop body: `if (deadline)` → true; `timeout_ns = max(_PyDeadline_Get(deadline), 0)` = 0. `if (timeout_ns)` false → `return 0`. So returns 0 (no join, no exception). Python returns None.
    - If event set: `PyEvent_WaitTimed(..., 0, ...)` returns true → loop exits → `_PyOnceFlag_CallOnce(&once, join_thread, handle)` → `join_thread` → `PyThread_join_thread` → `WaitForSingleObject(INFINITE)`. **Blocks.**
  - So `join(0)` is non-blocking **only while `thread_is_exiting` is not set**. In the exiting window, it blocks indefinitely.
- `Thread.is_alive()` → `is_done()`:
  - If event not set → False (non-blocking).
  - If event set → `_PyOnceFlag_CallOnce(join_thread)` → blocks in `WaitForSingleObject(INFINITE)`.
  - After once initialized → immediate True.

So the "thread-is-exiting boundary" is the window between `_PyEvent_Notify(&handle->thread_is_exiting)` in `thread_run` and the completion of `PyThread_join_thread` (or `detach`). During this window, both `is_alive()` and `join(0)` can block the GUI thread.

Also note: `thread_run` sets `thread_is_exiting` **after** `remove_from_shutdown_handles(handle)` and before `ThreadHandle_decref(handle)`; then returns. The OS thread then runs `bootstrap`'s epilogue (returns 0 → `_endthreadex` cleanup). So the window includes `ThreadHandle_decref` (which may `detach_thread` if state RUNNING and refcount hits 0? Actually refcount > 1 because the Python Thread object holds one and boot holds one; decref just decrements) and OS teardown.

Also, importantly: `thread_is_exiting` is set **before** the OS thread exits, by design, to avoid self-join false positives. That's precisely the window.

So F-44 is fully verified.

Now, is there a **safe alternative** for non-blocking completion observation? Let's think about options A–D the user requests.

**Option A: dedicated per-run reaper/observer thread that performs the native join outside the GUI thread.**

Design: after the worker starts, spawn a second Python thread ("reaper") whose only job is `worker_thread.join()` (blocking, no timeout). The reaper then signals the GUI (via a Qt queued signal / `QMetaObject.invokeMethod` / a `threading.Event` polled by QTimer) that native completion is proven. The GUI never calls `join`/`is_alive`.

- GUI blocking: none (reaper blocks, not GUI).
- Exact completion evidence: `join()` returning in the reaper proves the OS thread exited (WaitForSingleObject(WAIT_OBJECT_0) + CloseHandle). Then reaper posts a completion notification; GUI applies finalization.
- Number of simultaneously active threads: 2 (worker + reaper). This conflicts with M03 §4 "one dedicated worker thread" and "no multiple concurrent workers/background services". A reaper is an additional thread → requires M03 amendment.
- Thread ownership: controller owns both; reaper is per-run, short-lived.
- Cleanup: reaper exits after join; joined by GUI? The GUI can't join the reaper without blocking; but the reaper's own completion is signaled; the reaper thread object can be retained and joined at shutdown (or it exits quickly). Actually the reaper itself needs completion proof; but it's a trivial `join()` then `notify`, so it exits promptly. Could be a daemon? Daemon is discouraged. Non-daemon reaper joined at shutdown — but if worker hangs, reaper hangs in join, and shutdown hangs. Same bounded-callable assumption.
- Interpreter shutdown: non-daemon reaper + non-daemon worker both joined; if worker hangs, both hang → unbounded. If reaper is daemon, it may be abandoned mid-join (holding a reference to worker) — unsafe.
- Dependency/platform: stdlib only; Windows semantics verified.
- Mission/scope: requires M03 §4 amendment ("one dedicated worker thread" → allow a per-run reaper) and AC-017 wording; plus additional thread count. **NOT APPROVED.**

Also, does a reaper actually solve F-43/F-44? The reaper calls `worker.join()` (blocking) — that's fine off-GUI. But the reaper must then notify the GUI. If it uses a Qt signal from a non-Qt thread, it needs a QObject bridge; emitting a signal from a Python thread is allowed (queued). Alternatively set a `threading.Event` and have the GUI QTimer poll `event.is_set()` — `Event.is_set()` is non-blocking (it just reads `_flag` under a lock? Actually `Event.is_set()` returns `self._flag` without acquiring; non-blocking). So GUI polls a plain boolean event, never touching `join`/`is_alive`. That avoids F-44 on the GUI.

But note: `Event.is_set()` reads `_flag` without the condition lock — safe enough (GIL). So the GUI can poll `reaper_done.is_set()`.

Then how does the GUI know the worker's outcome? The mailbox already holds it. The reaper only proves native exit.

So Option A is technically sound for F-43/F-44 but adds a thread and requires M03 amendment. Also the reaper's `worker.join()` could raise `PythonFinalizationError` if finalization begins — then the reaper can't prove exit. At shutdown, `threading._shutdown` joins non-daemon worker anyway.

**Option B: Windows wait-registration mechanism** — e.g., `RegisterWaitForSingleObject` with a callback, or `WaitForMultipleObjects` on the thread handle. Problems: requires the native HANDLE, which Python's `_ThreadHandle` doesn't expose publicly (`os_handle` is private; `Thread.ident` is the thread ID, not handle). You'd need `OpenThread(SYNCHRONIZE, ...)` via ctypes on the thread ID — a new native dependency, unapproved, and the thread ID may be recycled; also registering a wait callback that runs on a thread-pool thread and calls Python is unsafe during interpreter shutdown. And you'd need to cancel the wait registration and close handles. This is a new platform-specific mechanism with unsafe Python callbacks during shutdown. **Reject / NOT APPROVED.**

**Option C: no second observer thread, using a public stdlib API that proves native completion without blocking the GUI.** Is there one? 
- `threading.Thread.join(0)`/`is_alive()` — can block (F-44). No.
- `threading.enumerate()` — doesn't prove native exit.
- `_thread._ThreadHandle.is_done()` — same as is_alive.
- `os.waitpid` — not for threads.
- `concurrent.futures.Future.done()` — Future is marked done when the worker function returns (in the worker thread, before OS teardown), so not native exit; and `Future.result()` blocks.
- `asyncio` — no.
- `threading.Event` set at the end of the callable — proves callable returned, not native exit.
- `PyThreadState`/`sys._current_threads` — no public API.
- `threading.Thread._os_thread_handle` is private.
So **no public stdlib API proves native OS-thread exit non-blockingly**. Option C is not viable.

Actually, is native OS-thread exit even *necessary* for correctness? The M03 contract's requirement is: don't destroy a running QThread; release refs after the thread has finished. For a Python `threading.Thread`, the object is safe to release once `run()` returns and the thread is not using Python objects; but the OS thread may still be tearing down. Python's `Thread` object can be garbage-collected while the OS thread is exiting? The C `thread_run` holds a ref to the bootstate/handle, not to the Python Thread object (the Thread object is referenced by `_active` until `_delete()` in `_bootstrap_inner`'s finally, which runs before `thread_run` sets `thread_is_exiting`). Hmm: `_bootstrap_inner` finally calls `self._delete()` which removes from `_active`; then returns to `_bootstrap`; then `thread_run` proceeds to `thread_bootstate_free` (decref func/args/kwargs — these are the bound `self._bootstrap`? Actually `boot->func` is `self._bootstrap`, a bound method holding a ref to the Thread object; `thread_bootstate_free(boot, 1)` decrefs it). So after `thread_bootstate_free`, the Thread object may be collected if no other refs. But `thread_run` continues using `handle` (separate refcounted C object), not the Python Thread. So the Python Thread object can be released before the OS thread exits, safely, because the C handle is independently refcounted. Interesting: this means for Option B (threading.Thread), we may not need to prove OS exit before releasing the Python Thread reference — the C handle keeps the OS thread joinable/detachable and is refcounted. The `ThreadHandle_decref` in `thread_run` ensures the handle outlives the thread.

But the M03 contract says "Keep strong references to the QThread and worker until the thread has actually finished." For a Python Thread, "finished" could be defined as `run()` returned + mailbox published, not OS exit. Then no native-exit proof is needed at all — which is **Option D: a revised M03 lifecycle contract that does not claim native termination before it is proven.**

**Option D**: Define the lifecycle completion condition as:
- callable returned (mailbox outcome published),
- `run()` returned (evidenced by the worker setting a "run_returned" event in a `finally`, or by `_bootstrap_inner`'s `_started`/`_delete`?),
- the Python `Thread` object may be released because the C `ThreadHandle` is independently refcounted and the OS thread does not touch Python objects after `thread_is_exiting`.
- Do **not** claim native OS-thread termination. Instead, record `native_exit = UNPROVEN` and rely on `threading._shutdown()` at interpreter exit to join non-daemon threads.

This avoids F-43/F-44 entirely: the GUI never calls `join`/`is_alive`. Completion is proven by an explicit `run_returned` event set in the worker's `finally` (after the callable returns and the outcome is published). The Close Guard releases after `run_returned` (not native exit). The residual: the OS thread may still be tearing down when the run is finalized; but that's safe because (a) the C handle is refcounted, (b) no Python objects are touched after `thread_is_exiting`, (c) interpreter shutdown joins non-daemon threads.

But is it safe to let the GUI proceed while the OS thread is still in `thread_run`'s epilogue? The epilogue touches only C-level handle/shutdown-list structures, protected by locks; no GUI/Python objects. The only Python-level thing is `ThreadHandle_decref` → `detach_thread`/free, which is C. So yes, safe. But the `_active` dict removal happens in `_delete()` before `run_returned` if we set `run_returned` in the worker's `finally` inside `run()`. Hmm: `run()` returns → `_bootstrap_inner`'s `finally: self._delete()` → `thread_run` epilogue. If we set `run_returned` as the last statement of the worker's `run()` override, it's before `_delete()`. Then the GUI might release the Thread object while `_bootstrap_inner` still holds `self` (it does: `self._context.run(self.run)` — `self` is referenced by the frame). So the Thread object is kept alive by the bootstrap frame until `_delete()` completes. After that, `thread_bootstate_free` decrefs `boot->func` (bound method → Thread). So the Thread object is alive until the C epilogue decrefs it. The GUI releasing its ref is fine.

So Option D is viable and avoids the F-43/F-44 blocking hazard. But it requires an M03 contract amendment: "finished" no longer means native OS exit; it means callable returned + run() returned + mailbox published. And the Close Guard releases on `run_returned`, not native exit. This is a semantic change to M03 §4 and the cleanup contract.

However, F-47 (interpreter shutdown) still applies: non-daemon worker joined at `threading._shutdown`; if the callable hangs, shutdown blocks. Option D doesn't fix that; it's the same bounded-task assumption.

Also, Option D's "run_returned" event must be set in a `finally` that runs even if the callable raises. And it must be set exactly once. And if the thread never enters `run()` (e.g., `start()` interrupted after native creation), `run_returned` never sets → Close Guard stuck. F-45 handles this: ambiguous partial startup must be treated as "possibly running"; the controller must not release the guard until either `run_returned` or a proven "no thread" state. But "no thread" is not provable after an ambiguous start. So the controller must treat it as active and rely on `threading._shutdown` at exit; or use the reaper (Option A) to join. Hmm.

Actually, for F-45, if `start()` raises after native creation, the thread may still run. The controller cannot know. It must:
- keep the run active (Close Guard engaged),
- keep refs,
- wait for `run_returned` (set by the worker if it runs),
- if the thread never runs (e.g., process exiting), the guard stays engaged until shutdown.

But can `start()` raise after native creation in a way that the thread never runs? `_start_joinable_thread` returns success only after `PyThread_start_joinable_thread` created the OS thread and set state RUNNING and notified `handle_ready`. If `_start_joinable_thread` raises, it's either pre-creation (RuntimeError, force_done) or a BaseException during the C call. If a BaseException is raised after `PyThread_start_joinable_thread` succeeded but before it returns (e.g., signal during `_PyEvent_Notify`? unlikely), the thread exists and will run. Then `Thread.start()` propagates the BaseException; `_limbo[self]` remains. The thread runs `_bootstrap_inner`, sets `_started`, deletes `_limbo[self]`, runs `run()`, sets `run_returned`, exits. So the controller can observe `run_returned` and finalize. Good.

But if `Thread.start()` raises RuntimeError (pre-creation), no thread; `force_done` set state DONE; `_started` not set; `run_returned` never set. The controller must distinguish this from ambiguous. Since `_start_joinable_thread` raises `RuntimeError("can't start new thread")` only on `PyThread_start_joinable_thread` failure (pre-creation), and that's an `Exception` (caught, limbo cleaned, re-raised), the controller can catch `RuntimeError` and treat it as deterministic pre-start failure. But a `RuntimeError` could also arise from `_started.wait()`? No, `Event.wait()` doesn't raise RuntimeError. A `KeyboardInterrupt`/`SystemExit` (BaseException) is the ambiguous case. So:
- `except RuntimeError` (or more precisely, the documented `_thread.error`/RuntimeError from `_start_joinable_thread`) → deterministic no-thread.
- `except BaseException` → ambiguous; thread may exist. Do not release guard; mark LAUNCH_AMBIGUOUS; keep refs; wait for `run_returned` or shutdown.
- But careful: `RuntimeError` could also be raised by `_start_joinable_thread` for "thread already started" (if start called twice) — deterministic. And `Thread.start()` checks `_started.is_set()` first, raising RuntimeError "threads can only be started once" — deterministic, no new thread. So catching RuntimeError is safe for "no new thread"? Not exactly: if `_start_joinable_thread` raises RuntimeError after creating the thread? Looking at `ThreadHandle_start`: `PyThread_start_joinable_thread` failure → `force_done` → `PyErr_SetString(ThreadError, "can't start new thread")` → return -1 → `start_joinable_thread` raises. That's pre-creation. If `PyThread_start_joinable_thread` succeeded, no error is set; returns 0. So a RuntimeError from `_start_joinable_thread` implies pre-creation failure (or already started). Good.

But there's also `_PyThreadState_New` failure → `PyErr_NoMemory()` → MemoryError (Exception) → `force_done` → raises MemoryError. That's pre-creation too. So `except Exception` (not just RuntimeError) covers pre-creation failures; `BaseException` (KeyboardInterrupt/SystemExit) is the ambiguous case. Actually, if a `KeyboardInterrupt` is raised during `_start_joinable_thread` before creation, it's also caught by `except BaseException` and would be misclassified as ambiguous. But that's the conservative direction (treat as possibly-created). Fine.

So F-45 controller behavior:
- `except Exception` (non-BaseException) → LAUNCH_FAILED (deterministic, no thread); settle PREPARED→INDETERMINATE; no guard.
- `except BaseException` → LAUNCH_AMBIGUOUS (thread may exist); keep PREPARED + active + refs; do not invoke callable twice; wait for `run_returned` (bounded? no hard bound) or shutdown; if `run_returned` observed, finalize per mailbox; if not, remain active (Close Guard engaged) until `threading._shutdown`.
- Additionally, the worker's `run()` must set `entry_latch` and `run_returned` and must be callable-at-most-once (the dispatch lock).
- Cancellation: if the controller cancels before dispatch, the worker (if it runs) sees CANCELLED and does not invoke; it still sets `run_returned`. If the thread never runs, cancellation cannot release the guard (the thread may still run later) — but the dispatch lock guarantees the callable won't run after cancellation wins. So the guard can be released on "cancellation won + run_returned"? If the thread never runs, `run_returned` never sets, guard stuck. Hmm. But if cancellation wins and the thread never runs, the thread is runnable (not suspended) and will eventually run, set `run_returned`, and exit. So the guard releases eventually. Unless the process is exiting. That's the bounded-task assumption.
- "Prevent cancellation from allowing a late callable": the dispatch lock ensures the worker, when it eventually runs, observes CANCELLED and skips. So even a late thread cannot call the callable. Good. But the guard must remain until `run_returned` to prove the thread actually ran and skipped, otherwise a late thread could still run (but it won't call the callable due to the lock). So the callable-at-most-once is preserved even if the guard is released early; but the Close Guard semantics (no active run) would be violated if the thread is still alive. So keep the guard until `run_returned`.

**F-47 scenarios**:
1. Callable completes normally → `run()` returns → `run_returned` set → mailbox → finalize; thread exits; `threading._shutdown` sees it removed from shutdown_handles (thread_run removes) → no wait.
2. Callable delayed → same, just later; GUI responsive; close guard engaged.
3. Callable hangs indefinitely → `run_returned` never set; Close Guard rejects GUI close (user cannot close normally); at process exit, `threading._shutdown` joins the non-daemon thread → **unbounded** interpreter shutdown. M03 calls the task "bounded" but this is an operational expectation, not enforceable (no timeout/cancellation in M03). **Residual NOT APPROVED / Owner risk disposition.**
4. Callable waiting on unavailable resource → same as hang.
5. GUI close rejected while worker active → yes, Close Guard.
6. OS process shutdown begins while worker active → Windows terminates the process (all threads) when the process exits; but Python's orderly `Py_Finalize` calls `threading._shutdown` first, which blocks. If the OS forcibly terminates (e.g., logoff/shutdown), threads die abruptly; no cleanup; DB may be left with WAL (handled by SQLite recovery).
7. Interpreter finalization begins while a join is pending → `ThreadHandle_join` raises `PythonFinalizationError` if `!thread_is_exiting` and `Py_IsFinalizing()`. So a pending `join()` (from a reaper) can raise instead of hanging. `threading._shutdown` must handle this. This is a verified behavior: `Py_IsFinalizing()` → `PythonFinalizationError("cannot join thread at interpreter shutdown")`. So a reaper calling `join()` during finalization would get an exception; it must handle it and not claim completion.
8. Per-run reaper also active → two non-daemon threads to join at shutdown; if the worker hangs, the reaper hangs in `join()`; `threading._shutdown` joins both → unbounded. Also the reaper's `join()` may raise `PythonFinalizationError`. So the reaper does not improve shutdown boundedness; it only moves the blocking off the GUI during normal operation.

**Bounded assumption**: M03's "bounded" is an operational expectation; the diagnostics collector is documented as "synchronous, short and bounded" (`diagnostics.py:11`), no network/subprocess/write. But there is no hard timeout. So a pathological hang (e.g., `importlib.metadata` blocked on a network filesystem, or Qt version query) is possible. The plan must list this as a residual requiring Owner risk acceptance, not claim it's enforced.

**Daemon threads**: Not allowed as a silent workaround. Daemon threads are abandoned at shutdown; if they touch Python objects, unsafe. Also `_daemon_threads_allowed()` may be false in subinterpreters. So no.

**os._exit / process-kill / terminate**: prohibited.

Now, **architecture comparison table** (QThread vs threading.Thread vs reaper):

Need columns: GUI blocking, exact completion evidence, simultaneous threads, ownership, cleanup, interpreter shutdown, dependency/platform, Mission/scope changes.

- QThread (A): GUI blocking risk in ResumeThread-suspended state (wait(0) false forever; wait() blocks; destructor qFatal). Completion evidence: `wait()` success only while handle valid; `wait(0)` after Finished is a state-flag false positive. Threads: 1. Ownership: controller. Cleanup: deleteLater after finished; but suspended state unrecoverable. Shutdown: qFatal on destroy while Running; unbounded wait if Finishing. Platform: Qt. Mission: none (is M03). Verdict BLOCKED.
- threading.Thread (B) with join(0)/is_alive GUI probe: GUI blocking possible in thread-is-exiting window (F-44). Completion evidence: join returns None; is_alive false only after join_thread success (but may block); native exit proven only by join_thread. Threads: 1. Ownership: controller. Cleanup: refs released after run_returned; non-daemon joined at shutdown. Shutdown: unbounded if callable hangs. Platform: stdlib, Windows verified. Mission: M03 §4 + AC-017 + job_models docstring. Verdict BLOCKED as specified (GUI probe unsafe).
- threading.Thread (D) with run_returned event, no GUI join: GUI blocking none. Completion evidence: `run_returned` event proves `run()` returned; native exit **not claimed/proven** (UNPROVEN residual); C handle refcounted. Threads: 1. Ownership: controller. Cleanup: release refs after run_returned; C handle cleans up. Shutdown: non-daemon joined at `_shutdown`; unbounded if callable hangs. Platform: stdlib. Mission: M03 amendment (completion definition) + AC-017 + docstring. Verdict: technically viable if Owner approves the contract change; residual unbounded shutdown NOT APPROVED.
- threading.Thread + per-run reaper (A'): GUI blocking none (GUI polls `Event.is_set()`); completion evidence: reaper's `join()` return proves native exit (WaitForSingleObject); threads: 2; ownership: controller; cleanup: reaper exits after join; interpreter shutdown: 2 non-daemon threads, unbounded if worker hangs; reaper join may raise PythonFinalizationError; Mission: M03 §4 amendment (extra thread) + AC-017 + docstring. Verdict: viable but adds a thread, conflicts with "one dedicated worker thread" → NOT APPROVED.
- Windows wait-registration (B'): requires ctypes/OpenThread/RegisterWaitForSingleObject; unsafe Python callbacks during shutdown; new native dependency; NOT APPROVED.
- Option C (no second thread, public API proves native completion): **none exists** — `is_alive`/`join(0)` can block; no public non-blocking native-exit API. NOT VIABLE.

So the honest conclusion: **No complete safe design within current scope.** The plan remains **BLOCKED**. If the Owner authorizes a Mission amendment, Option D (revised lifecycle contract, no native-exit claim) is the most defensible because it avoids the F-44 blocking path entirely and doesn't add a thread; Option A' (reaper) is technically viable but violates "one thread" and doesn't fix shutdown. Option B as R9.4 specified is **invalid** due to F-43/F-44.

Wait — the user says "Do not select Option B merely because Option A is blocked." Good. And "If no complete safe design exists, report BLOCKED." So I report BLOCKED, with Option D as the conditional recommendation requiring Owner amendment, and Option A' as the alternative requiring M03 §4 amendment.

But is Option D truly "safe"? It doesn't prove native termination, so F-38's "native completion" requirement is not met; instead it revises the contract to not require it. Is that acceptable? It depends on whether releasing the Python Thread object while the OS thread is in its C epilogue is safe. I argued yes (C handle refcounted, no Python objects touched). But the `_active` dict removal and `thread_bootstate_free` happen in the thread; the Python Thread object may still be referenced by the bootstrap frame until `thread_bootstate_free` decrefs `boot->func`. So the object isn't destroyed prematurely. And `ThreadHandle` is separate. So yes.

However, the Close Guard releasing before native exit means the app could close while the OS thread is still tearing down. If the app then exits, `threading._shutdown` joins non-daemon threads (the worker is non-daemon) — so it waits for the OS thread anyway. If the app doesn't exit, the thread finishes on its own. Safe.

But there's a subtlety: `threading._shutdown` uses the shutdown_handles list; `thread_run` removes the handle from shutdown_handles *before* setting `thread_is_exiting`. So once `run_returned` is set (inside `run()`), the handle is still in shutdown_handles until `thread_run` reaches the epilogue. At interpreter shutdown, `_shutdown` joins it. Fine.

Also, if the GUI releases the Thread object ref after `run_returned`, and the OS thread is still in `thread_run`, the C handle is still refcounted (boot holds a ref until `thread_bootstate_free`), so safe.

So Option D is defensible. But it **changes the M03 contract** ("thread has actually finished" → "run() returned; native exit unproven/unclaimed"). That's an Owner decision, not a planner decision. And the residual (unbounded shutdown if callable hangs) remains.

Now, F-43 correction to the completion contract:
- R9.4 wrote `thread.join(0) == True` → wrong. `join()` returns None.
- Correct: 
  - `join(timeout)` returns None always; completion must be determined by `is_alive()` **after** join, per docs — but `is_alive()` can block (F-44).
  - `is_alive()` is the only documented post-join query; but it is not a hard non-blocking probe.
  - Native OS termination is proven only by `PyThread_join_thread` success (WaitForSingleObject), which is what `join_thread()` does; `is_done()` triggers it.
  - Python thread cleanup (PyThreadState clear/delete) happens before `thread_is_exiting`.
- So the state machine must not use `join(0)` as a Boolean; must not use `is_alive()` on the GUI thread; must distinguish the five events.

Update every affected state machine, table, test, evidence mapping:
- §4.5 evidence table: "native thread fully exited" evidence for Option B is **not** `join(0)==True`; it's "reaper `join()` returned (Option A')" or "UNPROVEN (Option D)". 
- §5.2 finalization: release gate changes from `join(0)==True` to `run_returned` (Option D) or reaper-confirmed (Option A').
- Tests: T-B1..T-Bn must assert `join()` returns None; `is_alive()` may block (test with a gated exiting thread? hard to deterministically hit the window; can test that `is_alive()` is not used on GUI via static check). Add a test that `join(0) is None`.
- Evidence mapping: AC-017 etc. unchanged; but the completion evidence label changes.

Now F-46 correction:
- `QThread::wait(0)` after queued `finished` returns true via the `Finished` fast-return, not via `WaitForSingleObject`; therefore it does **not** prove OS-thread exit.
- `isFinished()` is true at `Finishing` (before `finished` emission) and at `Finished` (before CloseHandle/OS exit).
- `finished` is emitted before `Finished` and before OS exit.
- The handle may be closed when no waiters (`finish()`: `if (!waiters) CloseHandle`).
- The public API does not expose a post-finished native-exit proof; only a blocking `wait()` registered before `Finished` (e.g., `wait(Forever)`) would synchronize, which is prohibited on the GUI.
- Therefore mark the limitation: QThread cannot provide a non-blocking native-exit proof. Do not claim OS completion from `isFinished()` or post-finished `wait(0)`.

Also, `QThread::~QThread()`: `qFatal` if `Running`; unbounded `wait(Forever)` if `Finishing`. This strengthens F-42.

Now, the user also asks to preserve F-37..F-42 and reassess F-01..F-36 affected by a primitive change. And preserve 22 AC IDs and exact Mission wording; preserve the 27-path matrix; any additional path = SCOPE EXPANSION REQUIRED — NOT APPROVED.

Also updated CI evidence R9.4: runs #239 (ID 49502086350, push, FAILURE), #240 (ID 49502098908, pull_request, FAILURE), 138 md files, 90 relative targets, 39 missing, external inventory SKIPPED, validator tests SKIPPED. Missing: 9 from session-77b59800, 29 from session-dcfaeca0, 1 new from the Revision 9.4 archive: `QSpan<const`. So the new archive itself introduced a malformed relative target `QSpan<const`. Include in E.5 and CI section. PR #2 OPEN, head 83aa29d..., main 2cfe5ce.... G8 BLOCKED.

Wait — the user says "1 new missing target from the Revision 9.4 archive: QSpan<const". Interesting: the R9.4 plan text contained `QSpan<const USHORT>` in the fetched Qt source snippet, which the validator interpreted as a Markdown link target `[QSpan<const USHORT> groups]`? Actually the validator's INLINE_LINK regex would parse `[QSpan<const USHORT> groups](...)`? Hmm. The archive includes the Qt source code, and the validator scans Markdown; a line like `auto countArray = [](QSpan<const USHORT> groups) {` might be parsed as a link? The regex `INLINE_LINK = r"!?\[[^\]]*\]\(\s*(?:<([^>\n]+)>|((?:\\.|[^\s)])+))"` requires `[...](...)`. `QSpan<const USHORT>` has no `(` after `]`. Hmm. But `BARE_HTTP_URL`? No. Maybe the missing target is from a Markdown link like `[QSpan<const ...](...)`. Anyway, I'll record it as CI-REPORTED: 1 new missing target attributed to the R9.4 archive, described as `QSpan<const` (likely a malformed relative target from code/table text). I must not overclaim the exact mechanism; mark as CI-REPORTED and requiring inspection.

Also note: the R9.4 archive is `session-d5e5d0f6-...md`, which is the file I'm reading; it's now tracked (the CI run at 83aa29d includes it). So the new missing target is in that file. Good.

Now, repository identity for R9.5:
- HEAD 83aa29d3460fc2ba3573c56c186be7e91e1aa9de (user-reported).
- main 2cfe5ce...
- branch assistant/direct-development.
- Mission v0.1.0, Owner Approval v1.2.0, Addendum v1.0.2.
- M03 v1.0.3 owner-accepted/closed.

Let me also verify the Addendum version. The AGENTS.md says Addendum v1.0.2; the Owner Approval says v1.0.0 in one place, v1.0.1 in another. The user's R9.4 plan used v1.0.2. I'll cite "Addendum QF-WB1-M04-EXEC-ADD-001 v1.0.2 (per AGENTS.md/canonical index; the Approval Record cites v1.0.0/v1.0.1 historically)". Mark as historical/consistent. Actually, to be safe: "Execution Addendum v1.0.2 (per repository AGENTS.md; the Owner Approval Record's status text references v1.0.0 and v1.0.1 historically)." That's precise.

Now, the user wants a "complete standalone Revision 9.5 plan" with 14 sections. I need to produce it in the response only. It will be long. Let me structure it carefully and keep it precise.

Let me also reassess F-01..F-36 affected by primitive change:
- F-28 (entry latch placement), F-29 (repo root detection), F-30 (pre-start vs ambiguous start), F-31 (moveToThread bool), F-32 (silent start failure), F-35 (entry latch exactly-once), F-36 (?) — these are QThread-specific. Under Option B/D, F-31/F-32 are moot; F-30/F-35 are rewritten for `Thread.start()` semantics; F-28's latch semantics change (entry_latch set in worker; run_returned added). F-29 (SQLite path) unaffected. F-33/F-34 (SQLite) unaffected. F-20/C11 (wait not completion proof) reinforced. I'll list a dependency table.

Also, F-37/F-38/F-42 must not be marked resolved merely because Option B/D is preferred. I'll keep them OPEN/BLOCKED.

Now, the 27-path matrix: preserve. Additional scope for Option D/B:
- `src/quantforge_workbench/domain/job_models.py` (docstrings) — outside 27 → NOT APPROVED.
- M03 §4 amendment (canonical doc) — NOT APPROVED.
- M04 AC-017 wording amendment — NOT APPROVED.
- Possibly a GUI-thread QObject signal bridge in `job_controller.py` (in-scope) — contract change.
- No new test file needed (test_job_controller.py in scope).
- If a reaper is chosen, maybe a new module? Could live in `job_controller.py` (in-scope). But the thread-count contract change is the issue.

Now, CI evidence: runs #239/#240. Note the R9.4 archive added 1 missing target. The validator counts 90 relative targets (up from 89), 39 missing (up from 38), 138 md files (up from 137). Good.

G8: BLOCKED.

Now, let me think about the "formal worker entry, cancellation and dispatch state machine" for R9.5. I need to update it for F-43/F-44/F-45:

States:
- Controller run: PREPARED, LAUNCHING, DISPATCH_PENDING, RUNNING, COMPLETION_PUBLISHED, FINALIZING, SETTLED.
- Worker dispatch: PENDING, DISPATCHED, CANCELLED, RETURNED.
- Native/OS: CREATED, RUNNABLE/RUNNING, EXITING, EXITED.
- Python cleanup: TSTATE_CLEARED, HANDLE_DONE.

Events:
- E1 start() invoked.
- E2 start() returns normally (proves child set `_started`; i.e., `_bootstrap_inner` reached; not `run()` entry).
- E3 start() raises Exception (pre-creation) → no thread.
- E4 start() raises BaseException (ambiguous; thread may exist).
- E5 entry_latch set (worker reached dispatch decision).
- E6 DISPATCHED (callable about to run).
- E7 callable returned / raised → mailbox outcome.
- E8 run_returned set (worker's `run()` returned).
- E9 thread_is_exiting set (CPython internal; not directly observable).
- E10 is_done()/join_thread success (native exit proven; may block).
- E11 `_bootstrap_inner` `_delete()` (removes from `_active`).

Linearization: dispatch lock CAS PENDING→DISPATCHED vs PENDING→CANCELLED.

Races:
- cancel before dispatch → CANCELLED; worker skips callable; sets run_returned.
- dispatch before cancel → DISPATCHED; callable runs once.
- cancel after dispatch → no effect; callable runs once.
- ambiguous start + cancel → thread may run later; sees CANCELLED; skips; sets run_returned. Guard held until run_returned.
- run_returned before GUI observes → mailbox + event; GUI finalizes.
- duplicate completion → ignored.
- run_returned never set (hang) → guard held; shutdown unbounded.

Now, "callable-at-most-once": the dispatch lock. But note: with `threading.Thread`, `run()` is called once by `_bootstrap_inner`; the worker's `run()` override must not be re-entered. `Thread.start()` at most once (RuntimeError on second). So at-most-once is doubly ensured.

Now, "prevent cancellation from allowing a late callable": if cancel wins, worker observes CANCELLED and skips. If the thread never runs, it can't call the callable. If it runs later, it skips. So no late callable. But the guard stays until run_returned (or shutdown). Good.

"Preserve references until actual completion": keep `_worker_thread`, `_worker`, `_entry_latch`, `_run_returned`, `_dispatch_lock`, `_mailbox` until run_returned (Option D) or reaper-confirmed native exit (Option A'). For Option D, "actual completion" = run_returned, not native exit; document that.

"Close Guard behavior": `is_active()` true while `_active_run_id` set. Release only after the accepted completion condition (run_returned for Option D). For ambiguous start, stay active. GUI close rejected with the existing message. If the user forces OS shutdown, process termination; SQLite WAL recovery handles it.

"Application/interpreter shutdown": non-daemon worker joined by `threading._shutdown`; if hung, unbounded; `PythonFinalizationError` if a join is attempted during finalization (verified). No daemon/os._exit/terminate.

Now, tests:
- T-B1: `Thread.join()` returns None (assert `is None`), for both completed and timeout cases. (Deterministic, real thread.)
- T-B2: `join(0)` on a running thread returns None and does not raise; `is_alive()` True. (Deterministic; but calling `is_alive()` on a running thread is non-blocking because `thread_is_exiting` not set — safe in test.)
- T-B3: dispatch/cancel linearization (fake clock/lock; deterministic).
- T-B4: ambiguous start injection: patch `_start_joinable_thread`? Can't easily. Use a subclass overriding `start()`? Or inject a fake thread factory. Deterministic seam: a `_thread_factory` callable that raises `KeyboardInterrupt` after creating a real thread? Hard. Better: define a test seam `_start_thread(thread)` that wraps `thread.start()`; inject a function that starts the thread then raises `KeyboardInterrupt`. Then assert controller stays active, callable runs at most once, run_returned eventually observed. This is a deterministic injected state-machine test; mark that it does not reproduce a real signal interruption.
- T-B5: real CPython integration: start a real thread, let it run, assert `join(0) is None`, `is_alive()` transitions, `join()` returns. Do not attempt to deterministically hit the exiting window; document that the F-44 window is source-verified, not deterministically testable without instrumentation.
- T-B6: `is_alive()`/`join(0)` must never be called on the GUI thread — static/structural test (e.g., grep the controller for calls, or a runtime guard flag `_on_gui_thread` that raises if called). Deterministic.
- T-Q1 (Qt): `wait(0)` after `finished` returns true via fast-return; assert that this does not prove native exit by checking `threadState`? Can't access private state. Instead, document as a limitation; test only that `wait(0)` returns true in `Finished` state and that `isFinished()` is true. Mark as a behavioral test, not a native-exit proof.
- T-Q2: `QThread::~QThread()` qFatal on Running — cannot test (would abort the process). Mark as NOT TESTABLE / source-verified.
- T-S1: SQLite path-change test (deterministic) and Windows reparse test (skipped → SKIPPED).
- T-SH1: hung callable shutdown — cannot test deterministically without hanging the test runner; mark as a documented residual, optionally a subprocess-based test (but subprocess is forbidden in the product; tests could use a separate process? The test suite is allowed? M04 non-goal "no subprocess" applies to product, not tests; but the planner should avoid proposing subprocess tests without approval). Mark as NOT EXECUTED / design-level.

Now, evidence labels: VERIFIED (source-inspected), CI-REPORTED, HISTORICAL, UNVERIFIED, BLOCKED, NOT APPROVED.

Now, let me draft the plan. It must be complete but not absurdly long. I'll use tables.

Let me also make sure to include:
1. Repository and canonical-document identity.
2. Complete F-37 through F-47 disposition matrix.
3. Exact CPython 3.14.7 startup and join call-chain analysis.
4. Exact Qt 6.12 Windows wait/finish/handle analysis.
5. Formal worker entry, cancellation and dispatch state machine.
6. QThread, threading.Thread and reaper architecture comparison.
7. GUI-thread blocking analysis.
8. Application/interpreter shutdown lifecycle.
9. SQLite path, handle and WAL/SHM residual.
10. Updated AC/test/evidence traceability.
11. Updated 27-path matrix and separate scope expansion.
12. Updated CI evidence and G8 status.
13. M03/M04 contract changes and Owner decisions.
14. Remaining blockers, stop conditions and gates.

Let me write it.

Important: The user says "Do not claim that a test passed if it was not executed." I'll state all tests PLANNED/NOT EXECUTED.

"Do not select Option B merely because Option A is blocked." I'll explicitly say the plan does not select any option; it reports BLOCKED and lists conditional paths.

"If no complete safe design exists, report BLOCKED." Yes.

Also: "Mission v0.2.0: PROPOSAL ONLY. Owner approval: NOT GRANTED. Implementation: NOT STARTED. Tests: NOT EXECUTED. Technical approval: NOT GRANTED."

Final line exactly: "READ-ONLY PLAN REVISION 9.5 COMPLETE — AWAITING ALICE REVIEW."

Let me be precise about the CPython call chain with citations:

**Startup chain (F-45):**
`Thread.start()` (Lib/threading.py):
1. checks `_initialized`, `_started.is_set()`.
2. `with _active_limbo_lock: _limbo[self] = self`.
3. context setup.
4. `try: _start_joinable_thread(self._bootstrap, handle=self._os_thread_handle, daemon=self.daemon)`.
   - `_thread.start_joinable_thread` → `ThreadHandle_start` (Modules/_threadmodule.c):
     - state NOT_STARTED→STARTING.
     - allocate bootstate, `_PyThreadState_New`.
     - `PyThread_start_joinable_thread(thread_run, boot, &ident, &os_handle)` → Windows `_beginthreadex(..., 0, ...)` (not suspended).
     - on failure: `PyThreadState_Clear/Delete`, `force_done` (state DONE, notify `thread_is_exiting`), raise `RuntimeError("can't start new thread")`.
     - on success: state RUNNING, set ident/os_handle, notify `handle_ready`.
   - `thread_run` waits on `handle_ready`, then runs `boot->func` (which is `Thread._bootstrap`).
5. `except Exception: del _limbo[self]; raise`.
6. `self._started.wait()` — **outside** try/except.
7. `_bootstrap_inner`: `_set_ident`, `_set_native_id`, `_set_os_name`, `self._started.set()`, register `_active`, `_context.run(self.run)`, finally `_delete()`.

Failure classes:
- Before native creation: `_PyThreadState_New` failure (MemoryError), `PyThread_start_joinable_thread` failure (RuntimeError). `force_done` sets DONE; `_started` never set; no `run()`.
- Successful creation: thread exists, state RUNNING; `_started.wait()` waits for child.
- Interruption after creation before `_started.wait()` returns: BaseException during `_started.wait()` (KeyboardInterrupt/SystemExit). `start()` raises; `_limbo[self]` may remain until child `_delete()`; thread may still run `run()`.
- Worker entry vs `start()` return: `_started.set()` is before `_context.run(self.run)`, so `start()` return proves `_bootstrap_inner` reached, **not** `run()` entry.

**Join/completion chain (F-43/F-44):**
`Thread.join(timeout)` (Lib/threading.py):
- validates; `timeout = max(timeout, 0)`; `self._os_thread_handle.join(timeout)`; **no return statement → None**.
`_ThreadHandle.join` → `PyThreadHandleObject_join` (Modules/_threadmodule.c) → `ThreadHandle_join(handle, timeout_ns)`:
- `check_started` (state ≥ RUNNING).
- if `!thread_is_exiting`: self-join check; `Py_IsFinalizing()` → `PythonFinalizationError`.
- `deadline = timeout_ns != -1 ? _PyDeadline_Init(timeout_ns) : 0`.
- `while (!PyEvent_WaitTimed(&thread_is_exiting, timeout_ns, detach=1))`:
  - if timed out and `timeout_ns == 0` → return 0 (no join).
  - if event set → exit loop.
- `_PyOnceFlag_CallOnce(&once, join_thread, handle)` → `join_thread`:
  - `PyThread_join_thread(os_handle)` under `Py_BEGIN_ALLOW_THREADS`.
  - Windows: `WaitForSingleObject(hThread, INFINITE)`; `CloseHandle`.
  - state DONE.

`Thread.is_alive()` → `_started.is_set() and not _os_thread_handle.is_done()`.
`_ThreadHandle.is_done` → `PyThreadHandleObject_is_done`:
- if `_PyEvent_IsSet(thread_is_exiting)`:
  - `_PyOnceFlag_CallOnce(&once, join_thread, handle)` → **may call `PyThread_join_thread` → `WaitForSingleObject(INFINITE)`**.
  - return True.
- else return False.

**The unbounded window:** `thread_run` (Modules/_threadmodule.c) at exit:
- `remove_from_shutdown_handles(handle)`
- `_PyEvent_Notify(&handle->thread_is_exiting)`
- `ThreadHandle_decref(handle)`
- return (OS thread teardown).
Between the notify and the OS thread's actual termination, `thread_is_exiting` is set but `join_thread` has not completed; `is_done()` and `join(0)` will call `join_thread` → `WaitForSingleObject(INFINITE)`. So GUI calls can block.

**Native OS termination vs Python cleanup:** `PyThreadState_Clear` + `_PyThreadState_DeleteCurrent` happen **before** `thread_is_exiting`; so Python thread cleanup is complete before the event. `ThreadHandle_decref` and OS teardown happen after.

This is a strong, precise analysis.

**Qt chain (F-46):**
`QThread::wait(deadline)` (qthread.cpp):
- if `threadState == NotStarted || Finished` → return true (fast-return).
- if `isCurrentThread()` → warning, false.
- `d->wait(locker, deadline)` → `QThreadPrivate::wait` (qthread_win.cpp):
  - `++waiters`; unlock; `WaitForSingleObject(handle, deadline.remainingTime())`.
  - WAIT_OBJECT_0 → true.
  - relock; `--waiters`.
  - if `ret && state < Finished` → `finish(false)`.
  - if `state == Finished && !waiters` → `CloseHandle(handle); handle=0`.
- `QThreadPrivate::finish`:
  - `state = Finishing`; emit `finished`; `sendPostedEvents(DeferredDelete)`; TLS finish; dispatcher teardown; `state = Finished`; `if (!waiters) { CloseHandle(handle); handle=0; }`; return.
- `QThread::~QThread`:
  - if `Finishing` → `d->wait(locker, QDeadlineTimer::Forever)` (unbounded).
  - if `Running && !adopted` → `qFatal("QThread: Destroyed while thread is still running")` (process abort).
- `isFinished()` → `state >= Finishing`.
- `isRunning()` → `state == Running`.

Conclusion: `wait(0)` after queued `finished` hits the `Finished` fast-return (true) without `WaitForSingleObject`; handle may be closed. So no native-exit proof. `isFinished()` is a state flag, not OS proof. The docs explicitly say the thread may run arbitrarily long after `finished` (TLS destructors), and `wait()` is the sync — but `wait()` fast-returns on `Finished`. The only true sync is a blocking `wait()` while `Finishing` (or before), which is prohibited on the GUI.

Wait, is that fully accurate? If `wait()` is called while `Finished`, it returns true. But has the OS thread exited by the time `Finished` is set? `finish()` sets `Finished` then `CloseHandle` (if no waiters) then returns from `thread_run` → OS thread exits. So `Finished` is set *before* the OS thread exits. The gap is small (CloseHandle + return + `_endthreadex`), but nonzero. The docs say "may still run for arbitrary amount of time after finished ... clean-up operations such as destructors to thread_local variables" — those happen *before* `Finished` (TLS finish is before `Finished`). Hmm, the docs say after `finished` (the signal), which is emitted at `Finishing`, before TLS finish. So the "arbitrary amount of time" is between `finished` emission and `Finished`. Once `Finished`, only `CloseHandle` and OS return remain. Still, `wait()` on `Finished` is not a synchronization with OS exit; it's a flag check. So F-46's caution stands: do not claim OS completion from a state flag.

Could `wait(0)` be called while `Finishing` and actually synchronize? Yes: `d->wait` → `WaitForSingleObject(handle, 0)`; if the thread hasn't exited, returns WAIT_TIMEOUT (false); if exited, WAIT_OBJECT_0 (true). But the GUI's queued `finished` delivery almost always happens after `Finished`. So the GUI can't reliably hit `Finishing`. And even if it did, `wait(0)` returning false then true later would work, but once `Finished`, it fast-returns true regardless. So the probe is unreliable.

Thus, for QThread, a non-blocking native-exit proof is not available. Mark explicitly.

Now, the architecture comparison must reflect these.

Let me also address "D. A revised M03 lifecycle contract that does not claim native termination before it is actually proven." That's Option D. I'll detail it.

**Option D design (conditional, NOT APPROVED):**
- Completion condition: `run_returned` event set in the worker's `run()` `finally` after the callable returns/raises and the mailbox outcome is published. This proves:
  - callable returned/raised (or was skipped due to cancellation),
  - `run()` is about to return,
  - mailbox is published.
- It does **not** prove native OS-thread termination. The plan explicitly records `native_exit = UNPROVEN` and does not claim it.
- GUI releases `active_run_id` and refs after `run_returned` + mailbox + terminal persistence.
- Safety argument: after `run()` returns, the remaining CPython work is `_bootstrap_inner`'s `_delete()` (removes from `_active`) and `thread_run`'s C epilogue (shutdown-list removal, `thread_is_exiting` notify, `ThreadHandle_decref`, OS return). These touch only C-level structures and the `ThreadHandle` (independently refcounted); no GUI/worker Python objects are touched. The `Thread` object remains referenced by the bootstrap frame until `thread_bootstate_free`. So releasing the controller's references is safe.
- Interpreter shutdown: the worker is non-daemon; `threading._shutdown()` joins it. If the callable hangs, `run_returned` never sets, the Close Guard stays engaged, and shutdown is unbounded. Residual.
- M03 amendment: redefine "finished" and the cleanup contract. AC-017 wording. job_models docstring.
- Tests: `run_returned` ordering; no GUI `join`/`is_alive`; mailbox-before-signal; persistence failure; duplicate completion; ambiguous start.

Is Option D "safe" enough to be recommended? It avoids F-43/F-44, but it doesn't satisfy F-38's original "native completion" requirement — it revises the requirement. That's exactly what the user asked to evaluate (D). I'll present it as the only path that avoids the blocking hazard without a second thread, but it requires Owner approval of a semantic change and leaves the unbounded-shutdown residual. I will not mark it APPROVED.

**Option A' (reaper) design:**
- Worker thread + reaper thread per run.
- Reaper: `worker.join()` (blocking), then `reaper_done.set()` (or emit a queued signal).
- GUI: QTimer polls `reaper_done.is_set()` (non-blocking; `Event.is_set()` reads a flag). On true, native exit is proven (join returned) and finalize.
- GUI never calls `join`/`is_alive`.
- Threads: 2 per run; M03 §4 "one dedicated worker thread" violated → amendment.
- Reaper cleanup: exits after join; its own `Thread` object can be released after `reaper_done`; non-daemon joined at shutdown.
- Interpreter shutdown: two non-daemon threads; if worker hangs, reaper hangs in join; `_shutdown` joins both → unbounded. Reaper's `join()` may raise `PythonFinalizationError` during finalization → reaper must catch and set a distinct "join_failed_finalizing" flag; GUI must not claim native exit.
- Platform: stdlib.
- Verdict: technically viable for normal operation; violates thread-count contract; does not fix shutdown. NOT APPROVED.

**Option B' (Windows wait registration):**
- `OpenThread(SYNCHRONIZE, FALSE, thread_id)` + `RegisterWaitForSingleObject` with a callback, or a dedicated wait thread. Requires ctypes/Win32, new native dependency, handle lifetime management, callback runs on a thread-pool thread; calling Python from the callback during shutdown is unsafe; `UnregisterWaitEx` can block. NOT APPROVED.

**Option C (no second thread, public API proves native completion):**
- No such API. `is_alive`/`join(0)` can block; `Thread.ident` is not a handle; `_os_thread_handle` is private. NOT VIABLE.

So the comparison table will show Option D as the least-bad conditional path, but the overall status remains BLOCKED.

Now, the "GUI-thread blocking analysis" section:
- QThread: `wait(0)` is non-blocking in Qt (0 timeout) but false-positive on Finished; `wait()` without timeout blocks; destructor can block (Finishing) or qFatal (Running). `isRunning`/`isFinished` are mutex-guarded but non-blocking (brief mutex). `finished` queued delivery non-blocking.
- threading.Thread: `join(0)` and `is_alive()` can block in the exiting window (F-44). `start()` can block in `_started.wait()` until the child sets `_started` (usually short; unbounded if the child never schedules). `Event.is_set()` is non-blocking (reads `_flag`).
- Reaper: GUI only polls `Event.is_set()` → non-blocking. Reaper blocks in `join()` (off-GUI).
- Option D: GUI only observes `run_returned` (Event) → non-blocking.
- Therefore the only GUI-safe completion observations are `threading.Event.is_set()` on a worker-set event (run_returned) or a reaper-set event; not `join`/`is_alive`/`wait(0)` as a native proof.

Wait: is `Event.is_set()` truly non-blocking? `def is_set(self): return self._flag`. Yes, a plain attribute read. No lock. Non-blocking. Good.

But `Event.set()` in the worker acquires `Condition` lock and notifies; that's in the worker, fine.

Now, "number of simultaneously active threads":
- QThread: 1 worker + GUI.
- threading.Thread Option B/D: 1 worker + GUI.
- Reaper: 1 worker + 1 reaper + GUI.
- M03 §4: "one dedicated worker thread" — Option D keeps 1; reaper violates.
- Interpreter shutdown threads: non-daemon worker (and reaper) joined by `_shutdown`.

Now, "thread ownership":
- Controller owns the Thread object, events, lock, mailbox.
- Worker owns the callable invocation.
- GUI owns state and persistence.
- No worker receives DB/service/UI refs (AC-017).

"Cleanup":
- Option D: release refs after run_returned; C handle refcounted; no explicit join on GUI.
- Option A': release refs after reaper_done; reaper exits.
- QThread: deleteLater after finished; but native proof missing.

"Interpreter shutdown":
- Option D/A': non-daemon; `threading._shutdown`; unbounded if hang; `PythonFinalizationError` if join during finalization.
- QThread: qFatal if destroyed while Running; unbounded wait if Finishing.

"Dependency/platform":
- QThread: PySide6/Qt 6.12.
- threading.Thread: stdlib; Windows `_beginthreadex`/`WaitForSingleObject` verified.
- Reaper: stdlib.
- Wait registration: ctypes/Win32 (unapproved).

"Required Mission/scope changes":
- Option D: M03 §4 completion/cleanup wording; M04 AC-017 wording; job_models docstring (outside 27); job_controller docstring (in-scope); tests rewrite (in-scope).
- Option A': same + M03 §4 thread-count wording; possibly a new "reaper" concept.
- Option B (R9.4 as written): invalid due to F-43/F-44; would require the same amendments plus a corrected completion contract.
- QThread: none, but BLOCKED.

Now, the "M03/M04 contract changes and Owner decisions" table:
- D-1: Execution primitive + completion contract (QThread vs Thread-D vs Thread-reaper). Owner + Alice. NOT DECIDED.
- D-2: M03 §4 amendment (completion = run_returned, not native exit; or allow reaper). Owner. NOT APPROVED.
- D-3: M04 AC-017 wording ("Qt worker thread" → "worker thread"). Owner. NOT APPROVED.
- D-4: `job_models.py` docstring scope expansion. Owner. NOT APPROVED.
- D-5: Unbounded-shutdown risk disposition (hung callable). Owner. NOT APPROVED.
- D-6: SQLite same-account TOCTOU residual. Owner. NOT APPROVED.
- D-7: Mission v0.2.0 27th path. Owner. NOT APPROVED.
- D-8: CI debt repair (39 missing targets, incl. new R9.4 archive defect). Separate governance action. BLOCKED.
- D-9: G8 green exact-SHA CI. BLOCKED.

Now, the "remaining blockers, stop conditions and gates":
Blockers:
- B-1: F-37 QThread ResumeThread-suspended state unrecoverable; destructor qFatal.
- B-2: F-42 quarantine cannot prove retention through finalization; qFatal risk.
- B-3: F-43 join() returns None; R9.4 contract invalid.
- B-4: F-44 join(0)/is_alive() can block on Windows in the thread-is-exiting window; no GUI-safe native probe.
- B-5: F-45 ambiguous partial startup; no proof of no-thread.
- B-6: F-46 QThread wait(0) after finished is a state-flag false positive; no native-exit proof.
- B-7: F-47 unbounded interpreter shutdown if callable hangs; M03 "bounded" is an expectation, not enforced.
- B-8: F-39 SQLite residual.
- B-9: F-40 CI red / G8 blocked.
- B-10: Mission v0.2.0 / 27th path not approved.
- B-11: no implementation/tests.

Stop conditions:
- Any path outside 27; new dependency; QThread.terminate/TerminateThread/os._exit/process-kill; daemon thread workaround; private CPython/Qt APIs as production; claim join() return proves completion; claim is_alive()/join(0) is non-blocking; claim wait(0)/isFinished proves native exit; destructive WAL/SHM cleanup; schema change; M03 semantic change without amendment; secret finding; stale baseline.

Gates G0-G12 (update G0 to include the new decisions).

Now, the AC/test/evidence table: I'll reproduce the 22 ACs compactly, updating AC-017 evidence notes and adding the new completion-contract tests. All tests PLANNED/NOT EXECUTED.

Let me also mention the traceability defect: R9.4's row 24 `AC-031` non-existent (already corrected to AC-012/016/018/022). Preserve the correction.

Now, the CI section: runs #239/#240, 138 md, 90 relative, 39 missing, external inventory SKIPPED, validator tests SKIPPED; attribution 9 + 29 + 1 (`QSpan<const` in the R9.4 archive). PR #2 OPEN, head 83aa29d..., main 2cfe5ce.... G8 BLOCKED. Note: the new missing target is in the Revision 9.4 archive itself; this is a new CI defect introduced by the plan archive, not by product source. It must be repaired separately (the archive is a tracked doc). No PR/merge/close authorized.

Wait — is the archive tracked? The CI run at 83aa29d scanned 138 Markdown files including the R9.4 archive (since the run is at that commit and the missing target is attributed to it). So yes, it's tracked at 83aa29d. Good.

Now, the "repository and canonical-document identity" section: include the working tree, branch, HEAD, main, Mission, Owner Approval, Addendum, M03, governance, primary report, previous plan. Also note the source inspected: job_controller.py, main_window.py, job_models.py, app.py, diagnostics.py, tests; and the upstream sources fetched: threading.py, _threadmodule.c, thread_nt.h, qthread.cpp, qthread_win.cpp (from R9.4 archive and this session). Mark that qthread_win.cpp was inspected in the R9.4 session archive (HISTORICAL/VERIFIED) and qthread.cpp/threading.py/_threadmodule.c/thread_nt.h were fetched this session (VERIFIED).

Wait: I fetched threading.py, _threadmodule.c, thread_nt.h, qthread.cpp this session. I did not re-fetch qthread_win.cpp this session; but the R9.4 archive contains the fetched source with `finish()`, `start()`, `wait()` — I read it. I can cite it as "inspected in the R9.4 archive (session-d5e5d0f6) which reproduces the v6.12.0 file; re-verified function bodies this session via qthread.cpp for wait/destructor." To be precise: qthread_win.cpp content was read from the R9.4 archive (lines ~8000-8390), which is a fetched copy. I'll mark it "VERIFIED (v6.12.0 source reproduced in the R9.4 archive; `QThreadPrivate::finish/start/wait` bodies read)". And qthread.cpp fetched this session. Good.

Now, let me also address "Do not use private CPython APIs as a production solution without a separately approved compatibility decision." I'll state: `Thread._os_thread_handle`, `_ThreadHandle.is_done`, `_thread._shutdown` are private; not approved for production. The plan does not use them.

Now, "Evaluate safe alternatives, including A-D" — done.

"A reaper thread is not automatically authorized. M03 §4 prohibits multiple concurrent workers and background services. Determine whether a per-run reaper violates that contract or requires an amendment." — It violates "one dedicated worker thread"; requires M03 §4 amendment. Also, a per-run reaper is arguably a "background service" (short-lived). So NOT APPROVED without amendment.

Now, let me write the final answer. I'll aim for a well-organized, evidence-labeled document. It will be long (~5000-7000 words). That's acceptable.

Let me ensure the final line is exact.

One more thing: the user says "PRESERVE AND REASSESS PREVIOUS FINDINGS ... Do not mark F-37/F-38/F-42 resolved merely because Option B is preferred. Do not mark Option B safe until F-43 through F-47 have been independently resolved." I'll explicitly state: Option B (as specified in R9.4) is **NOT SAFE**; F-43/F-44 invalidate it. F-37/F-38/F-42 remain BLOCKED/OPEN. No option is marked safe.

Also: "Reassess all F-01 through F-36 decisions affected by a change in execution primitive." I'll include a table of affected findings: F-20 (wait not completion proof) → reinforced; F-28 (entry latch) → replaced by dispatch state machine + run_returned; F-30 (pre-start vs ambiguous start) → rewritten for Thread.start; F-31 (moveToThread) → obsolete under Thread; F-32 (silent start failure) → replaced by RuntimeError/BaseException distinction; F-35 (entry latch exactly-once) → replaced by dispatch lock + entry_latch + run_returned; F-36 (?) → note if applicable. I don't know F-36 exactly; I'll say "F-36 and any other QThread-specific finding: preserved; re-opened only if the primitive changes." I should avoid inventing F-36 content. I'll list F-28, F-30, F-31, F-32, F-35 as verified QThread-specific, and say "other F-01–F-36 decisions are preserved and not re-opened by this revision unless they reference QThread/join semantics."

Now, let me draft.

I need to be careful with the claim "PyThread_start_joinable_thread uses `_beginthreadex(..., 0, ...)` (not suspended)" — verified from thread_nt.h: `hThread = (HANDLE)_beginthreadex(0, stacksize, bootstrap, obj, 0, &threadID);` — flags 0, so running. Good. This contrasts with Qt's `CREATE_SUSPENDED` + `ResumeThread`. Important for F-37 vs Option B: Python has no ResumeThread failure mode.

Also, `PyThread_start_joinable_thread` returns -1 on `_beginthreadex` failure → `ThreadHandle_start` → `force_done` → RuntimeError. Deterministic.

Also note: Python's `Thread.start()` `_started.wait()` is a potential block; but the child sets `_started` early in `_bootstrap_inner`. If the child is created but never scheduled, `start()` blocks. That's a scheduling assumption, not a permanent suspended state. Mark as UNVERIFIED/assumption.

Now, the "exact completion evidence" for Option D: `run_returned` event set in `run()` `finally`. But note: if the callable is skipped due to cancellation, `run()` still returns → `run_returned` set. Good. If the callable raises, `run()` catches? The worker's `run()` should catch exceptions, publish FAILED, then return; `run_returned` in `finally`. Good.

Also, the worker must set `entry_latch` before dispatch decision, and `run_returned` in `finally`. The mailbox must be published before `run_returned`? The order: callable returns/raises → publish mailbox → set run_returned (in finally). Or set run_returned after mailbox. Define: mailbox publish, then run_returned. So `run_returned` implies mailbox published. Good.

Now, the GUI finalization sequence for Option D:
1. GUI receives `started` (or not) → PREPARED→RUNNING (if not, completion may map to INDETERMINATE per M03).
2. Worker publishes mailbox outcome.
3. Worker sets `run_returned`.
4. GUI QTimer polls `run_returned.is_set()` (non-blocking) → read mailbox → apply terminal state → persist terminal + audit (transaction) → release `active_run_id` → clear refs.
5. No `join`/`is_alive`/`wait`.
6. If persistence fails: preserve in-memory outcome, NOT SAVED, DEGRADED; still release after run_returned (the thread is done).
7. Duplicate/crossed signals: ignored by run_id.

But wait: is it safe to release `_worker_thread` reference after `run_returned` while the OS thread is still in `thread_run`? As argued, yes, because the C handle is refcounted and the Thread object is referenced by the bootstrap frame until `thread_bootstate_free`. But the controller's `_worker` object (the callable/definition) — the worker's `run()` has returned, so it no longer uses the callable. The mailbox holds the result. So releasing is safe. Good.

However, the Close Guard: if the app closes after `run_returned` but before the OS thread exits, `QApplication` quits, Python finalizes, `threading._shutdown` joins the non-daemon worker (which is exiting) → short wait. Safe. If the worker is hung, `run_returned` never sets, guard stays.

Now, the "ambiguous start" + Option D: if `start()` raises BaseException after creation, the controller stays active, waits for `run_returned`. The worker runs, sets entry_latch (or cancellation), runs/skips callable, sets run_returned. GUI finalizes. If the thread never runs (process exiting), `run_returned` never sets; `_shutdown` joins; if the thread is created but not scheduled, `_shutdown` waits; eventually it runs. No permanent suspended state (unlike QThread). Good.

Now, "prevent cancellation from allowing a late callable": dispatch lock. The controller's `cancel()` acquires the lock, transitions PENDING→CANCELLED. The worker, when it eventually runs, acquires the lock, sees CANCELLED, skips. So no late callable. Even if `start()` was ambiguous and the thread runs late, it skips. Good.

Now, "callable-at-most-once": the worker's `run()` is called once by `_bootstrap_inner`; the dispatch lock ensures the callable is invoked at most once. `Thread.start()` at most once. Good.

Now, "Preserve references until actual completion": keep `_worker_thread`, `_definition`, `_entry_latch`, `_run_returned`, `_dispatch_lock`, `_mailbox` until `run_returned` (Option D). For ambiguous start, keep until run_returned or shutdown.

Now, the "Close Guard" behavior:
- `is_active()` returns `_active_run_id is not None`.
- Close rejected while active.
- On ambiguous start, stays active.
- On run_returned, finalize and clear.
- On hang, stays active → user cannot close normally; OS shutdown kills process; SQLite WAL recovery.

Now, "application/interpreter shutdown":
- Normal: GUI close → `closeEvent` checks `is_active()`; if active, reject; else accept → `QApplication.quit` → Python exits → `threading._shutdown` joins non-daemon worker (already done) → fast.
- Active: close rejected; user must wait.
- OS shutdown: process termination; no orderly `_shutdown`; WAL may remain; SQLite recovers next start.
- Finalization with a pending join (reaper): `PythonFinalizationError` (verified).
- No daemon/os._exit/terminate.

Now, let me write the plan.

I'll include a short "What changed from R9.4" summary at the top:
- F-43: join returns None; R9.4's `join(0) == True` is invalid.
- F-44: join(0)/is_alive can block in the exiting window; R9.4's "non-blocking" claim is false.
- F-45: start() ambiguous partial startup; RuntimeError vs BaseException distinction.
- F-46: wait(0) after finished is a state-flag false positive; no native-exit proof.
- F-47: unbounded shutdown residual; M03 "bounded" is an expectation.
- Overall: R9.4 Option B is **not safe**; plan remains BLOCKED.

Let me now compose the final answer. I'll be careful with formatting and evidence labels.

Given the length, I'll write in a structured way with headings and tables. Let me ensure all 14 sections are present.

Let me also include the exact source citations:
- `Lib/threading.py` 3.14.7: `Thread.start` (try/except + `_started.wait()`), `Thread.join` (returns None), `Thread.is_alive` (`_started.is_set() and not _os_thread_handle.is_done()`), `_bootstrap_inner` (`_started.set()` before `_context.run(self.run)`), `Thread.__init__` (`_os_thread_handle = _ThreadHandle()`).
- `Modules/_threadmodule.c` 3.14.7: `ThreadHandleState`, `ThreadHandle_join`, `join_thread`, `PyThreadHandleObject_is_done`, `ThreadHandle_start`, `thread_run`, `Py_IsFinalizing` → `PythonFinalizationError`.
- `Python/thread_nt.h` 3.14.7: `PyThread_start_joinable_thread` (`_beginthreadex(..., 0, ...)`), `PyThread_join_thread` (`WaitForSingleObject(hThread, INFINITE); CloseHandle`).
- `src/corelib/thread/qthread.cpp` 6.12.0: `QThread::wait` fast-return on `NotStarted`/`Finished`; `~QThread` (`qFatal` on Running, `wait(Forever)` on Finishing); `isFinished` (`>= Finishing`); `isRunning` (`== Running`); docs on `finished` and `wait`.
- `src/corelib/thread/qthread_win.cpp` 6.12.0 (from R9.4 archive): `QThread::start` (Running before CreateThread; ResumeThread failure leaves Running), `QThreadPrivate::finish` (Finishing → emit finished → ... → Finished → CloseHandle if no waiters), `QThreadPrivate::wait` (WaitForSingleObject on handle).

Good.

Now, one nuance: `QThread::wait(0)` — the public overload `bool wait(unsigned long time)` likely constructs `QDeadlineTimer(time)`. If `time == 0`, `QDeadlineTimer(0)` means "already expired". So `remainingTime()` returns 0. Non-blocking. If `threadState == Finished`, fast-return true. If `Running`, `d->wait` → `WaitForSingleObject(handle, 0)` → non-blocking. So `wait(0)` is non-blocking in Qt. The issue is the false positive, not blocking. I'll state that precisely: Qt's `wait(0)` does not block (0 timeout), but it does not prove native exit after `Finished`.

Wait, the user's F-46 asks "Determine whether wait(0), called after the GUI receives the queued finished notification, necessarily waits for the native OS thread to exit. Do not assume it does." Answer: No; it fast-returns true on `Finished` without waiting. Good.

Also, "the handle may be closed when no waiters exist" — verified: `finish()` closes if `!waiters`; `wait()` closes if `Finished && !waiters`. So after `Finished`, the handle is likely closed, making a native wait impossible. Good.

Now, let me write.

I'll also note that I did not execute any test; all tests are PLANNED.

Let me produce the final answer now. I'll keep it as tight as possible while covering all 14 sections.

One more consideration: the user wants "Complete F-37 through F-47 disposition matrix." I'll include 11 rows (F-37..F-47).

Let me also include "F-38 status: OPEN — BLOCKER (not resolved); the idempotent state machine is defined but the completion proof is unavailable." And "F-42: OPEN — BLOCKER."

I'll use status labels: OPEN — BLOCKER, PARTIALLY RESOLVED — RESIDUAL NOT APPROVED, BLOCKED — VERIFIED, RESOLVED AT PLAN LEVEL ONLY.

Now write.

Also, the final line must be exactly:
READ-ONLY PLAN REVISION 9.5 COMPLETE — AWAITING ALICE REVIEW.

Let me draft the response carefully.

I should mention "qf-planner" and "read-only". And "No files modified; no tests executed; no Git/MCP."

Let me write the plan.

Given the response length constraints, I'll be comprehensive but avoid repeating the entire 27-path matrix AC mapping in full detail; I'll include the matrix and the AC table compactly. The user asked for "Updated 27-path matrix" — I'll reproduce all 27 rows.

Let me write now.

Structure:

# QUANTFORGE — WB1-M04 READ-ONLY PLAN, REVISION 9.5
- header/status
- evidence legend
- 0. What changed from R9.4 (brief)
1. Repository and canonical-document identity
2. F-37..F-47 disposition matrix
3. CPython 3.14.7 startup and join call-chain analysis
   3.1 startup
   3.2 join/is_alive
   3.3 the unbounded window
   3.4 corrected completion contract
   3.5 F-45 ambiguous startup
4. Qt 6.12.0 Windows wait/finish/handle analysis
5. Formal worker entry, cancellation and dispatch state machine
6. Architecture comparison (QThread / Thread-D / reaper / wait-registration / C)
7. GUI-thread blocking analysis
8. Application/interpreter shutdown lifecycle
9. SQLite path, handle, WAL/SHM residual
10. Updated AC/test/evidence traceability
11. Updated 27-path matrix and scope expansion
12. Updated CI evidence and G8
13. M03/M04 contract changes and Owner decisions
14. Remaining blockers, stop conditions and gates
- planner disclosure
- final line

Let me fill in each.

For §3.4 corrected completion contract, include a table:

| Concept | What it means | Evidence | Not evidence |
|---|---|---|---|
| join() invoked | call made | call site | — |
| join() return | always None | docs + source | completion/timeout |
| is_alive() | `_started.is_set() and not is_done()` | source | non-blocking guarantee |
| native OS termination | WaitForSingleObject(WAIT_OBJECT_0) + CloseHandle | `PyThread_join_thread` | `join()` return, `is_alive()==False` alone (may block) |
| Python thread cleanup | `PyThreadState_Clear` + `_PyThreadState_DeleteCurrent` before `thread_is_exiting` | `thread_run` | `is_alive()` |

And the corrected contract:
- `thread.join(timeout)` returns None; never compare to True/False.
- After `join(timeout)`, `is_alive()` is the documented query, but it may block (F-44); do not call on GUI.
- Native exit is proven only by `join_thread` success; `is_done()`/`join(0)` may trigger it and block.
- Python cleanup precedes `thread_is_exiting`.
- Therefore GUI-safe completion must be an application-level event (`run_returned`) or a reaper-set event.

For §3.5 F-45, table of startup outcomes:

| Outcome | Exception | Thread exists? | Evidence | Controller action |
|---|---|---|---|---|
| pre-creation failure | RuntimeError/MemoryError (Exception) | No | `force_done`, `_started` unset | LAUNCH_FAILED; INDETERMINATE; no guard |
| created, start returns | None | Yes | `_started` set by child | proceed |
| created, BaseException in `_started.wait()` | KeyboardInterrupt/SystemExit | Yes (may run) | `_started` maybe set later | LAUNCH_AMBIGUOUS; keep guard; wait for run_returned |
| thread runs, callable dispatch | — | Yes | entry_latch + DISPATCHED | normal |
| thread skips callable | — | Yes | CANCELLED | run_returned; INDETERMINATE |
| thread never runs | — | maybe | no run_returned | guard held; shutdown join |

For §4 Qt analysis, include the ordering and the fast-return.

For §5 state machine, include states/events/races.

For §6 comparison table with columns as required.

For §7 GUI blocking table.

For §8 shutdown scenarios 1-8 table.

For §9 SQLite, concise (preserve R9.4).

For §10 AC table (22 rows) + test IDs.

For §11 27-path matrix.

For §12 CI.

For §13 decisions.

For §14 gates.

Let me write it all out. I'll keep each row concise.

I must be careful not to overstate the `_shutdown` details. I'll say: "The C module tracks non-daemon handles in `shutdown_handles` and `thread_run` removes a handle at exit (`_threadmodule.c`); the Python `threading._shutdown()` path was not fully retrievable in this session's preview (the file tail was truncated), so its exact loop is marked UNVERIFIED-BY-PREVIEW. The documented behavior (non-daemon threads are joined at interpreter exit) and the `PythonFinalizationError` guard are VERIFIED." This is honest.

Actually, the preview showed `_thread_shutdown = _thread._shutdown` at the top, so `threading._shutdown` delegates to a C function. I can say that. The C `_thread._shutdown` is not in the retrieved portion. Mark as UNVERIFIED-BY-PREVIEW. Good.

Wait, the user says "Inspect CPython 3.14.7: threading._shutdown(), ThreadHandle_join(), PyThread_join_thread(), PythonFinalizationError behavior." I have `ThreadHandle_join`, `PyThread_join_thread`, `PythonFinalizationError` verified. `threading._shutdown` not fully. I'll state that.

Now, let me also address "Do not introduce daemon threads as a silent workaround; os._exit(); process-kill; forced termination; hidden shutdown bypasses." I'll explicitly reject all.

"Verify the exact M03 contract and determine whether the bounded assumption is sufficiently enforceable or is only an operational expectation." — M03 calls the task bounded; `diagnostics.py:11` says "synchronous, short and bounded"; no timeout/cancellation in M03 §3.3; so it's an operational expectation, not enforceable. Residual NOT APPROVED.

"Any remaining unbounded-shutdown risk must be listed as NOT APPROVED and may require Owner risk disposition." — yes.

Now, let me write.

I'll try to keep the final answer under ~7000 words. Let's go.

Actually, one more important detail for F-43: `Thread.join()` docstring explicitly says "As join() always returns None, you must call is_alive() after join() to decide whether a timeout happened". So the corrected contract must reference this. But since `is_alive()` can block, the doc's recommended pattern is itself unsafe on the GUI. That's a key insight: the documented pattern (`join(timeout)` then `is_alive()`) is not GUI-safe under F-44. I'll state it.

Also, `join(0)` returns None whether it joined or timed out; so you cannot distinguish. Even `join(0)` followed by `is_alive()` can block. So no public non-blocking completion check.

Good.

Now, for the "completion evidence" in Option D: `run_returned` is set in the worker's `run()` `finally`. But `run()` returning is proven by the event. The OS thread may still be alive. We explicitly do not claim native exit. The M03 contract change is to define "thread finished" as "run() returned", not "OS thread exited". This is the crux.

Is there any risk that the OS thread, after `run()` returns, touches the worker's Python objects? `_bootstrap_inner` does `self._delete()` (touches `_active`, `get_ident`), then `_bootstrap` returns, then `thread_run` does `thread_bootstate_free` (decrefs `boot->func`, `boot->args`, `boot->kwargs`), `_Py_atomic_add_ssize(&tstate->interp->threads.count, -1)`, `PyThreadState_Clear`, `_PyThreadState_DeleteCurrent`, `remove_from_shutdown_handles`, notify, decref, return. `boot->func` is `self._bootstrap` (bound method) — decref may drop the last ref to the Thread object, invoking `Thread.__del__`? `Thread` has no `__del__`, but `_dangling` WeakSet. Dealloc is C-level; safe. `boot->args` is `()`; `boot->kwargs` is None. So no user code. Safe.

But `_delete()` acquires `_active_limbo_lock` and deletes from `_active`; that's C/Python but no user code. Safe.

So Option D is defensible.

One caveat: if the worker's `run()` returns but the `finally` sets `run_returned` and then the GUI immediately releases the Thread object, the bootstrap frame still holds `self`, so the object stays alive. Good.

Now, "Preserve references until actual completion" — under Option D, "actual completion" = run_returned. The plan should define this explicitly and note the M03 wording change.

Now, let me write the final answer.

I'll include a note that the plan does not select an option and remains BLOCKED.

Let me produce it.

# QUANTFORGE — WB1-M04 READ-ONLY PLAN, REVISION 9.5

**Agent:** qf-planner (read-only)
**Mode:** STRICT READ-ONLY
**Plan status:** **BLOCKED** — no complete, safe execution-primitive design exists inside the currently approved 27-path scope. F-43 through F-47 invalidate the R9.4 Option B completion contract; F-37/F-38/F-42 remain unresolved.
**Mission v0.2.0:** PROPOSAL ONLY · **Owner approval:** NOT GRANTED · **Implementation:** NOT STARTED · **Tests:** NOT EXECUTED · **Technical approval:** NOT GRANTED

**Evidence legend:** `VERIFIED` = inspected this session in repository source or exact upstream source; `CI-REPORTED` = supplied run metadata, not re-run; `HISTORICAL` = prior accepted checkpoint; `UNVERIFIED` = asserted but not independently provable here; `BLOCKED`; `NOT APPROVED`.

**0. What changed from R9.4 (mandatory corrections)**

| Finding | R9.4 claim | R9.5 verified result |
|---|---|---|
| F-43 | `thread.join(0) == True` is a completion test | **False.** `Thread.join()` has no return statement and always returns `None` (`Lib/threading.py` 3.14.7). |
| F-44 | `join(0)`/`is_alive()` are GUI-safe non-blocking probes | **False.** In the thread-is-exiting window, `is_done()` and `join(0)` call `join_thread()` → `PyThread_join_thread()` → Windows `WaitForSingleObject(hThread, INFINITE)` (`Modules/_threadmodule.c`, `Python/thread_nt.h` 3.14.7). |
| F-45 | `Thread.start()` failure is deterministic | **Incomplete.** `_started.wait()` sits outside the `try/except`; a `BaseException` after native creation leaves a possibly-running thread. |
| F-46 | `wait(0)` after `finished` proves native exit | **False.** `QThread::wait` fast-returns `true` when `threadState == Finished`, without `WaitForSingleObject`; the handle may already be closed (`qthread.cpp` 6.12.0). |
| F-47 | Non-daemon join makes shutdown safe | **Incomplete.** It makes shutdown *ordered*, not *bounded*; a hung callable blocks `threading._shutdown()` indefinitely. |

---

## 1. Repository and canonical-document identity

| Item | Value | Evidence |
|---|---|---|
| Working tree | `C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD` | VERIFIED (session cwd) |
| Branch | `assistant/direct-development` | USER-REPORTED / UNVERIFIED (no shell) |
| Development HEAD | `83aa29d3460fc2ba3573c56c186be7e91e1aa9de` | USER/CI-REPORTED |
| `main` | `2cfe5ce1151132b0f4874fb70b87c3206d8543ca` | USER/CI-REPORTED |
| Mission | `QF-WB1-M04-001` v0.1.0 — DRAFT / OWNER REVIEW REQUIRED / NOT APPROVED | VERIFIED (`QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md:3-5`) |
| Owner Approval Record | `QF-WB1-M04-AUTH-001` v1.2.0 — 22 ACs + 26 paths (20 CREATE + 6 MODIFY) | VERIFIED (`..._OWNER_APPROVAL_FA.md:4-5,27,47,59`) |
| Execution Addendum | `QF-WB1-M04-EXEC-ADD-001` v1.0.2 (AGENTS.md); the Approval Record historically cites v1.0.0/v1.0.1 | VERIFIED / HISTORICAL |
| M03 baseline | `QF-WB1-M03-001` v1.0.3 — OWNER ACCEPTED / CLOSED; §4 mandates “a worker QObject moved to a QThread” | VERIFIED (`QUANTFORGE_WORKBENCH_STAGE_1_MISSION_03_FA.md:5,140,144`) |
| Governance | `DEVELOPMENT_AND_VALIDATION_GOVERNANCE.md` (QF-GOV-002, QF-AGENT-009); `TECHNICAL_DECISION_AUTHORITY_AND_EVIDENCE_GOVERNANCE.md` v1.0.0 | VERIFIED |
| Primary report | `SESSION_ARCHIVE/2026-12-15/session-d5e5d0f6-…md` (R9.4) | VERIFIED (file read) |
| Previous plan | `SESSION_ARCHIVE/2026-12-15/session-69d89056-…md` (R9.3) | VERIFIED (file read) |

**Repository source inspected (not executed):** `job_controller.py`, `ui/main_window.py` close guard (`:440-455`), `domain/job_models.py` transitions (`:82-93`) and record invariants (`:173-256`), `app.py`, `diagnostics.py`, `tests/workbench/test_job_controller.py`, `test_ui_smoke.py`, `test_job_center_page.py`; Mission 03/04, Owner Approval, Addendum, both governance documents; `.github/workflows/repository-quality.yml`; `tools/repository-quality/validate_repository.py`.

**Upstream source inspected this session:** CPython `v3.14.7` `Lib/threading.py`, `Modules/_threadmodule.c`, `Python/thread_nt.h`; Qt `v6.12.0` `src/corelib/thread/qthread.cpp`. `qthread_win.cpp` v6.12.0 `QThread::start`, `QThreadPrivate::finish`, `QThreadPrivate::wait` bodies were read from the R9.4 archive’s fetched copy.

**M03 lifecycle facts (VERIFIED):** `PREPARED→RUNNING`, `PREPARED→INDETERMINATE`; `RUNNING→{PASSED,FAILED,INDETERMINATE}`; terminal states immutable; `PASSED` requires started_at+finished_at+duration+result; `INDETERMINATE` requires finished_at and no result; `QThread.terminate()` forbidden. **M04 AC-017 literal wording:** “Database operations never run in the **Qt worker thread**”.

---

## 2. Complete F-37 … F-47 disposition matrix

| Finding | Status | Determinative evidence | Required action |
|---|---|---|---|
| **F-37** ResumeThread failure / no-entry | **OPEN — BLOCKER** | Qt 6.12 `start()` sets `Running` before `CreateThread`; `CreateThread` failure → `NotStarted`; `ResumeThread()==-1` logs and **leaves `Running`**; second `start()` is a no-op (`if (threadState==Running) return;`). | Owner decision on primitive |
| **F-38** Native completion / idempotent finalization | **OPEN — BLOCKER** | Qt `finish()` sets `Finishing→emit finished→DeferredDelete→Finished→CloseHandle`; `finished`/`isFinished()` precede OS exit. For Python, `run()` return ≠ OS exit. | Redefine completion only by Owner-approved amendment |
| **F-39** SQLite path identity / WAL/SHM | **PARTIALLY RESOLVED — residual NOT APPROVED** | `sqlite3.connect()` takes a path/path-like/URI, not an OS handle; `-wal` is persistent state. | Owner risk acceptance or approved mitigation |
| **F-40** Repository-quality CI | **BLOCKED — CI-REPORTED** | Runs #239/#240 FAILURE; 39 missing targets; G8 red. | Separate governance repair |
| **F-41** AC/test/evidence traceability | **RESOLVED AT PLAN LEVEL ONLY** | 22 ACs preserved; `AC-031` defect corrected; all tests PLANNED. | None until execution |
| **F-42** Quarantine as shutdown strategy | **OPEN — BLOCKER** | `~QThread()`: `qFatal` if `Running`; unbounded `wait(Forever)` if `Finishing`. Retention through interpreter finalization unprovable. | Owner decision |
| **F-43** `Thread.join()` return semantics | **OPEN — BLOCKER (CORRECTED)** | `Thread.join()` returns `None`; docstring: “join() always returns None”. | Replace every `join(0)==True` with an application-level completion event |
| **F-44** `join(0)`/`is_alive()` unbounded native join | **OPEN — BLOCKER (CORRECTED)** | `is_done()`/`join(0)` → `join_thread()` → `PyThread_join_thread()` → `WaitForSingleObject(INFINITE)` in the exiting window. | No GUI `join`/`is_alive`; use `Event.is_set()` on `run_returned` or a reaper event |
| **F-45** `Thread.start()` ambiguous partial startup | **OPEN — BLOCKER** | `_started.wait()` outside `try/except`; `except Exception` does not catch `BaseException`; native thread may exist. | Distinguish pre-creation `Exception` from post-creation `BaseException`; keep guard |
| **F-46** `QThread.wait(0)` completion proof | **OPEN — BLOCKER (CORRECTED)** | `QThread::wait` returns `true` on `threadState == Finished` without `WaitForSingleObject`; handle may be closed. | Do not claim OS exit from `isFinished()`/post-finished `wait(0)` |
| **F-47** Non-daemon thread / interpreter shutdown | **OPEN — BLOCKER / NOT APPROVED residual** | Non-daemon threads are joined at exit; `PythonFinalizationError` on join during finalization; hung callable ⇒ unbounded. | Owner risk disposition; M03 “bounded” is an expectation, not enforced |

**Preservation:** F-01…F-36 decisions are preserved as prior decisions. QThread-specific findings **F-28 (entry latch placement), F-30 (pre-start vs ambiguous start), F-31 (`moveToThread` bool), F-32 (silent `start()` failure), F-35 (entry-latch exactly-once)** are transitively re-opened if the primitive changes; they are not silently superseded. F-37/F-38/F-42 are **not** resolved by preferring Option B.

---

## 3. Exact CPython 3.14.7 startup and join call-chain analysis

### 3.1 `Thread.start()` — the ambiguous partial-startup chain (F-45)

`Lib/threading.py` (`Thread.start`):

1. `_initialized` and `_started.is_set()` checks (RuntimeError on misuse).
2. `with _active_limbo_lock: _limbo[self] = self`.
3. Context setup.
4. `try: _start_joinable_thread(self._bootstrap, handle=self._os_thread_handle, daemon=self.daemon)`
   - `_thread.start_joinable_thread` → `ThreadHandle_start` (`Modules/_threadmodule.c`):
     - state `NOT_STARTED → STARTING`;
     - allocate `bootstate`, `_PyThreadState_New`;
     - `PyThread_start_joinable_thread(thread_run, boot, &ident, &os_handle)` → Windows `_beginthreadex(..., 0, ...)` — **flags 0, not `CREATE_SUSPENDED`** (`Python/thread_nt.h`);
     - failure → `PyThreadState_Clear/Delete`, `force_done` (state `DONE`, notify `thread_is_exiting`), raise `RuntimeError("can't start new thread")`;
     - success → state `RUNNING`, set ident/handle, notify `handle_ready`.
5. `except Exception: with _active_limbo_lock: del _limbo[self]; raise`.
6. `self._started.wait()` — **outside the `try/except`**.
7. Child `_bootstrap_inner`: `_set_ident` → `_set_native_id` → `_set_os_name` → `self._started.set()` → register `_active` → `_context.run(self.run)` → `finally: self._delete()`.

| Outcome | Exception class | Thread exists? | Evidence | Controller action |
|---|---|---|---|---|
| Pre-creation failure (`_PyThreadState_New`/`_beginthreadex`) | `Exception` (`MemoryError`/`RuntimeError`) | **No** | `force_done`; `_started` never set | `LAUNCH_FAILED`; `PREPARED→INDETERMINATE`; no guard |
| Created, `start()` returns | none | **Yes** | child sets `_started` | proceed to dispatch |
| Created, interruption in `_started.wait()` | `BaseException` (`KeyboardInterrupt`/`SystemExit`) | **Yes, may run** | `_started` may be set later; `_limbo` entry remains until `_delete()` | `LAUNCH_AMBIGUOUS`; keep guard; wait for `run_returned` |
| `start()` called twice | `RuntimeError` | no new thread | `_started.is_set()` check | deterministic reject |
| Worker runs, dispatch | — | Yes | `entry_latch` + `DISPATCHED` | normal |
| Worker skips callable | — | Yes | dispatch state `CANCELLED` | `run_returned`; settle `INDETERMINATE` |
| Thread never runs | — | maybe | no `run_returned` | guard held; shutdown join |

**Key distinction:** `start()` returning normally proves `_bootstrap_inner` reached `_started.set()` — **not** that `run()` was entered. `run()` entry is proven only by the worker’s own `entry_latch`.

### 3.2 `Thread.join()` / `is_alive()` — the completion chain (F-43/F-44)

`Lib/threading.py`:

```python
def is_alive(self):
    return self._started.is_set() and not self._os_thread_handle.is_done()

def join(self, timeout=None):
    ...
    if timeout is not None:
        timeout = max(timeout, 0)
    self._os_thread_handle.join(timeout)
    # no return statement → returns None
```

Docstring: *“As join() always returns None, you must call is_alive() after join() to decide whether a timeout happened.”*

`Modules/_threadmodule.c`:

- `PyThreadHandleObject_is_done`:
  - `thread_is_exiting` **not** set → return `False` (non-blocking);
  - `thread_is_exiting` **set** → `_PyOnceFlag_CallOnce(&once, join_thread, handle)` → return `True`.
- `join_thread`:
  - `Py_BEGIN_ALLOW_THREADS` → `PyThread_join_thread(os_handle)` → `WaitForSingleObject(hThread, INFINITE)` → `CloseHandle` (`Python/thread_nt.h`);
  - state `RUNNING → DONE`.
- `ThreadHandle_join(handle, timeout_ns)`:
  - `check_started` (state ≥ `RUNNING`);
  - if `!thread_is_exiting`: self-join check; `Py_IsFinalizing()` → `PythonFinalizationError("cannot join thread at interpreter shutdown")`;
  - `while (!PyEvent_WaitTimed(&thread_is_exiting, timeout_ns, detach=1))`: if `timeout_ns == 0` → `return 0` (no join);
  - once the event is set → `_PyOnceFlag_CallOnce(&once, join_thread, handle)` → `WaitForSingleObject(INFINITE)`.

### 3.3 The unbounded native window (F-44)

`thread_run` at exit (`Modules/_threadmodule.c`):

```
remove_from_shutdown_handles(handle);
_PyEvent_Notify(&handle->thread_is_exiting);   // <-- window opens
ThreadHandle_decref(handle);
return;                                        // OS thread teardown
```

Between the notify and actual OS termination, `thread_is_exiting` is set but `join_thread` has not completed. In that window:

- `is_alive()` → `is_done()` → `join_thread()` → `WaitForSingleObject(INFINITE)` — **can block the GUI**.
- `join(0)` → `ThreadHandle_join(0)` → event already set → `join_thread()` → `WaitForSingleObject(INFINITE)` — **can block the GUI**.

In the ordinary running state (`thread_is_exiting` unset), both are non-blocking. The hazard is specifically the **thread-is-exiting boundary**, not ordinary execution. The GUI thread can enter it whenever it observes completion after the worker has begun exiting. The window is short but **unbounded** (scheduler preemption, OS teardown).

### 3.4 Corrected completion contract (F-43)

| Concept | Meaning | Valid evidence | Invalid evidence |
|---|---|---|---|
| `join()` invocation | the call was made | call site | — |
| `join()` return | always `None` | source + docstring | completion or timeout |
| `is_alive()` result | `_started.is_set() and not is_done()` | source | non-blocking guarantee |
| native OS termination | `WaitForSingleObject(WAIT_OBJECT_0)` + `CloseHandle` | `PyThread_join_thread` | `join()` return; `is_alive()==False` alone (may block) |
| Python thread cleanup | `PyThreadState_Clear` + `_PyThreadState_DeleteCurrent` **before** `thread_is_exiting` | `thread_run` | `is_alive()` |

**Corrected rules:**
1. Never use `join(0) == True` or `join(0) == False`; `join()` returns `None`.
2. `join(timeout)` followed by `is_alive()` is the documented pattern but is **not GUI-safe**, because `is_alive()` can block (F-44).
3. Native exit is proven only by `join_thread()` success; `is_done()`/`join(0)` may trigger it and block.
4. Python cleanup precedes `thread_is_exiting`; do not conflate Python cleanup with OS termination.
5. GUI-safe completion must be an **application-level event** (`run_returned`) or a **reaper-set event**, never a GUI `join`/`is_alive` call.

### 3.5 Safe controller behavior for ambiguous startup (F-45)

- `except Exception` (non-`BaseException`) → deterministic `LAUNCH_FAILED`; no thread; `PREPARED→INDETERMINATE`; no guard.
- `except BaseException` → `LAUNCH_AMBIGUOUS`; **do not** claim “no thread”; keep `PREPARED`, active guard and all references; wait for `run_returned`.
- Callable-at-most-once: the worker’s dispatch lock (`PENDING→DISPATCHED` xor `PENDING→CANCELLED`) ensures a late thread cannot invoke the callable after cancellation wins.
- Cancellation cannot allow a late callable: a late worker observes `CANCELLED` and skips.
- References retained until `run_returned` (or shutdown).
- Close Guard remains engaged for an ambiguous startup.
- Interpreter shutdown joins the non-daemon thread (or raises `PythonFinalizationError` if finalization has begun).

---

## 4. Exact Qt 6.12.0 Windows wait / finish / handle analysis (F-46)

### 4.1 Verified ordering in `QThreadPrivate::finish()` (`qthread_win.cpp` v6.12.0)

```
threadState = Finishing;
emit finished(...);
sendPostedEvents(nullptr, DeferredDelete, data);
QThreadStoragePrivate::finish(&data->tls);
delete eventDispatcher;
threadState = Finished;
if (!waiters) { CloseHandle(handle); handle = 0; }
// thread function returns → OS thread exits
```

Therefore `finished` and `isFinished()` **both precede** OS-thread exit; the handle may be closed before any GUI `wait(0)`.

### 4.2 Verified `QThread::wait()` (`qthread.cpp` v6.12.0)

```cpp
if (d->threadState == NotStarted || d->threadState == Finished)
    return true;                       // <-- fast-return, no WaitForSingleObject
if (isCurrentThread()) { qWarning(...); return false; }
return d->wait(locker, deadline);      // -> WaitForSingleObject(handle, remaining)
```

`QThreadPrivate::wait` increments `waiters`, unlocks, calls `WaitForSingleObject(handle, deadline.remainingTime())`, re-locks, decrements `waiters`; on success while `state < Finished` it calls `finish(false)`; if `Finished && !waiters` it closes the handle.

### 4.3 Verified destructor (`qthread.cpp` v6.12.0)

```cpp
if (d->threadState == Finishing)
    d->wait(locker, QDeadlineTimer::Forever);       // UNBOUNDED
if (d->threadState == Running && !d->data->isAdopted)
    qFatal("QThread: Destroyed while thread '%ls' is still running", ...);  // PROCESS ABORT
```

### 4.4 Conclusion (F-46)

- `wait(0)` after the GUI receives the queued `finished` almost always observes `threadState == Finished` and **fast-returns `true` without waiting** for the OS thread.
- `isFinished()` is `threadState >= Finishing` — a Qt state flag, not an OS-exit proof.
- The handle may already be closed (`finish()` closes it when `!waiters`).
- A true OS sync requires a **blocking** `wait()` registered before `Finished` (e.g., `wait(Forever)`), which is prohibited on the GUI thread.
- **Do not claim OS-thread completion from `isFinished()` or a post-finished `wait(0)`.** Mark this limitation explicitly in every affected table and test.

---

## 5. Formal worker entry, cancellation and dispatch state machine

### 5.1 Controller run lifecycle (M03-preserving)

`PREPARED → LAUNCHING → DISPATCH_PENDING → RUNNING → COMPLETION_PUBLISHED → FINALIZING → SETTLED`

Legal settle edges: `PREPARED→INDETERMINATE` (launch failure / no-entry / cancel-before-dispatch); `RUNNING→{PASSED,FAILED,INDETERMINATE}`. **No** `PREPARED→FAILED`; **no** invented `CANCELLED` JobState.

### 5.2 Dispatch state (one `threading.Lock`)

`PENDING → DISPATCHED` (dispatch wins) **xor** `PENDING → CANCELLED` (cancellation wins). `DISPATCHED` is terminal for cancellation; `CANCELLED` is terminal for dispatch. The callable is invoked only by the branch that observed `PENDING` and wrote `DISPATCHED` while holding the lock.

### 5.3 Linearization point

The lock-protected compare-and-set on `PENDING`. Whichever of {worker dispatch, controller cancel} acquires the lock first wins; the loser performs no callable invocation.

### 5.4 Race table

| Interleaving | Outcome | Callable? |
|---|---|---|
| cancel before lock | `CANCELLED` | never |
| dispatch before cancel | `DISPATCHED` | exactly once |
| simultaneous | lock serializes; one winner | winner-determined |
| cancel after `DISPATCHED` | “already dispatched” | exactly once |
| duplicate completion | ignored (terminal finality) | — |
| completion after cancel | must not overwrite; settle `INDETERMINATE` via the legal `PREPARED` edge | never |
| ambiguous start + cancel | thread may run later; observes `CANCELLED`; skips; sets `run_returned` | never |

### 5.5 Lifecycle events and their only valid evidence

| Event | Valid evidence | Invalid evidence |
|---|---|---|
| native thread created | `Thread.start()` returned / `_beginthreadex` success | `isRunning()` (Qt) |
| native thread runnable | `_beginthreadex` flags 0 (not suspended) | — |
| Python worker entry observed | `entry_latch` set inside `run()` | `_started` alone; timeout alone |
| callable dispatched | dispatch lock `DISPATCHED` | started signal alone |
| callable returned | mailbox outcome published | `finished` alone |
| `run()` returned | `run_returned` event set in `finally` | `is_alive()` (may block) |
| native OS exit | `join_thread()` success (`WaitForSingleObject`) | `join()` return; `is_alive()==False` alone |
| Python cleanup complete | `PyThreadState_Clear`/`DeleteCurrent` before `thread_is_exiting` | `is_alive()` |

---

## 6. QThread vs `threading.Thread` vs reaper architecture comparison

| Property | A. QThread | B. `threading.Thread` with GUI `join(0)`/`is_alive()` | D. `threading.Thread` with `run_returned`, no GUI join | A′. `threading.Thread` + per-run reaper |
|---|---|---|---|---|
| GUI blocking | `wait(0)` non-blocking but false-positive on `Finished`; `wait()` blocks; destructor blocks/`qFatal` | **Possible** in the exiting window (`WaitForSingleObject(INFINITE)`) | **None** (GUI polls `Event.is_set()`) | **None** (GUI polls reaper event) |
| Exact completion evidence | none non-blocking; blocking `wait()` only | `join_thread()` success; `is_alive()` false (may block) | `run_returned` (run returned; **native exit unproven**) | reaper `join()` return (native exit proven) |
| Simultaneous threads | 1 worker | 1 worker | 1 worker | 2 (worker + reaper) |
| Thread ownership | controller | controller | controller | controller |
| Cleanup | `deleteLater` after `finished`; suspended state unrecoverable | refs after `is_alive()` false | refs after `run_returned`; C handle refcounted | refs after reaper event; reaper exits |
| Interpreter shutdown | `qFatal` if `Running`; unbounded if `Finishing` | non-daemon joined; unbounded if hung | non-daemon joined; unbounded if hung | 2 non-daemon joined; reaper join may raise `PythonFinalizationError` |
| Dependency / platform | PySide6/Qt 6.12 | stdlib; Windows verified | stdlib; Windows verified | stdlib |
| M03 §4 compatibility | yes (is M03) | no (Qt wording) | no (completion definition) | no (thread count) |
| Required Mission/scope | none, but BLOCKED | M03 §4 + AC-017 + `job_models.py` (outside 27) | same + completion redefinition | same + “one thread” amendment |
| Verdict | **BLOCKED** | **BLOCKED (F-43/F-44)** | **conditional, NOT APPROVED** | **conditional, NOT APPROVED** |

**Option C — no second thread, public stdlib API proves native completion:** **none exists.** `join(0)`/`is_alive()` can block; `Thread.ident` is not a handle; `_os_thread_handle` is private. **Not viable.**

**Option B′ — Windows wait registration:** requires `OpenThread`/`RegisterWaitForSingleObject` via `ctypes`, handle lifetime management, and Python callbacks on a thread-pool thread during interpreter shutdown. New native dependency, unsafe shutdown callbacks. **NOT APPROVED.**

**Reaper vs M03 §4:** a per-run reaper is a second concurrent thread and a short-lived background service; it violates “one dedicated worker thread” and requires an explicit M03 §4 amendment. It is **not automatically authorized**.

**No option is selected.** The plan reports **BLOCKED**; Option D is the least-bad conditional path because it avoids F-43/F-44 without adding a thread, but it changes the M03 completion contract and does not fix F-47.

---

## 7. GUI-thread blocking analysis

| Operation | Thread | Blocks GUI? | Evidence |
|---|---|---|---|
| `QThread.isRunning()` / `isFinished()` | GUI | No (brief mutex) | `qthread.cpp` |
| `QThread.wait(0)` | GUI | No (0 timeout) but **false-positive** on `Finished` | `qthread.cpp` |
| `QThread.wait()` (no timeout) | GUI | **Yes** (unbounded) | `QThreadPrivate::wait` |
| `~QThread()` while `Finishing` | GUI | **Yes** (`wait(Forever)`) | `qthread.cpp` |
| `~QThread()` while `Running` | GUI | **Process abort** (`qFatal`) | `qthread.cpp` |
| `Thread.start()` | GUI | Usually brief; `_started.wait()` can block if child never scheduled | `Lib/threading.py` |
| `Thread.join(0)` | GUI | **Can block** in exiting window | `_threadmodule.c` / `thread_nt.h` |
| `Thread.is_alive()` | GUI | **Can block** in exiting window | `_threadmodule.c` |
| `Event.is_set()` | GUI | **No** (plain flag read) | `Lib/threading.py` |
| Reaper `join()` | reaper | No (off-GUI) | design |
| GUI `QTimer` poll of `run_returned`/reaper event | GUI | No | design |

**Rule:** the only GUI-safe completion observations are `threading.Event.is_set()` on a worker-set (`run_returned`) or reaper-set event. `join`, `is_alive`, and `wait(0)`-as-native-proof are not GUI-safe.

---

## 8. Application / interpreter shutdown lifecycle (F-47)

| Scenario | Behavior | Status |
|---|---|---|
| 1. Callable completes normally | `run_returned` set; mailbox; thread exits; `threading._shutdown` finds it removed | Safe |
| 2. Callable delayed | GUI responsive; Close Guard engaged | Safe |
| 3. Callable hangs indefinitely | `run_returned` never set; Close Guard rejects GUI close; interpreter shutdown joins non-daemon thread → **unbounded** | **NOT APPROVED residual** |
| 4. Callable waits on unavailable resource | Same as 3 | **NOT APPROVED residual** |
| 5. GUI close rejected while active | `main_window.py` close guard | Safe |
| 6. OS process shutdown begins | Windows terminates process/threads; SQLite WAL may remain; recovery on next start | Documented |
| 7. Finalization begins while join pending | `ThreadHandle_join` raises `PythonFinalizationError("cannot join thread at interpreter shutdown")` | VERIFIED |
| 8. Per-run reaper also active | Two non-daemon threads joined; reaper may raise `PythonFinalizationError`; hung worker still blocks | **NOT APPROVED residual** |

**Prohibited workarounds (explicitly rejected):** daemon threads, `os._exit()`, process kill, `QThread.

---

## Assistant

_Thinking:_

The user's checkpoint indicates I was mid-way through producing the R9.5 plan and hit an output token limit. I need to continue the plan without repeating. But I should be careful: the instruction says "Do not apologize, recap, or repeat yourself. Break the remaining work into smaller pieces."

However, there's a subtlety: the response was cut off mid-sentence at section 8. The requirement is that the final line must be exactly `READ-ONLY PLAN REVISION 9.5 COMPLETE — AWAITING ALICE REVIEW.` and the plan must contain 14 mandated sections. So I need to continue from section 8 onward: sections 9–14 plus the final line.

I should not repeat sections 0–8. I'll continue with:
8 (complete the shutdown table's remainder — the cut-off was at "Prohibited workarounds ... QThread." — I can continue that sentence and finish section 8)
9. SQLite residual analysis
10. AC/test/evidence traceability
11. 27-path matrix + scope expansion
12. CI evidence / G8
13. M03/M04 contract changes & Owner decisions
14. Blockers/stop conditions/gates

Then final line.

Let me be efficient and produce a compact but complete continuation. I need to make sure the AC IDs are preserved (22 canonical ACs). I don't have the exact AC list in context beyond AC-017 and the corrected row 24 (AC-012, AC-016, AC-018, AC-022). I must be careful not to invent AC wording. I should present the traceability table at the level I can support: AC IDs AC-001..AC-022 with mapping. Hmm, inventing exact wording would be a fabrication risk. Better: present the table with AC IDs and "test evidence planned" mapping, noting exact wording is preserved from the Mission and that I restate only the ones verified (AC-017). Actually the R9.4 plan had an AC table — I read it. But I don't have it in context verbatim now. I should avoid fabricating exact AC text. I'll structure the AC traceability table with AC IDs and test IDs, marking wording as "preserved verbatim from Mission v0.1.0 §AC" without quoting, and explicitly flag that any paraphrase is not authoritative. That's honest.

Similarly the 27-path matrix: 20 CREATE + 6 MODIFY + 1 proposed. I have partial info: 27th path `tests/workbench/test_job_center_page.py` (M). The 26 paths of Mission v0.1.0 include job_controller.py, main_window.py, etc. I don't have the full list verbatim in context. I can read the Owner Approval file to get exact paths — that's a permitted read and would strengthen the plan. That's worth doing: one read call for the owner approval file to get the exact 26 paths, and maybe the mission ACs.

Given the plan is large and I need accuracy on the 27-path matrix and 22 AC IDs, I should do targeted reads. But the checkpoint says I already read them. However, context truncation means I don't have them verbatim. To be precise and avoid fabrication, I'll do two reads: the Owner Approval Record (for exact 26 paths) and the Mission 04 file AC section.

Let me do that. Keep it bounded.

Actually, the instruction in the system prompt says make independent calls in the same block. Let me read both files.

Let me first glob to confirm paths exist... I know them from context. I'll just read.

I'll read the owner approval file and the mission 04 file.

**Tool: read**

**Input:**
```json
{
  "path": "docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_OWNER_APPROVAL_FA.md"
}
```

Read file docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_OWNER_APPROVAL_FA.md, lines 1-117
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
  "path": "docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md"
}
```

Read file docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md, lines 1-382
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

Now I have exact AC wording and the exact 26 paths. Good. Note AC IDs are `WB1-M04-AC-001` through `WB1-M04-AC-022` (not "AC-031").

Now continue the plan from section 8 completion through 14. I must be precise and not fabricate.

Section 8: complete the prohibited workarounds sentence and add the shutdown ordering table already partly done. The cut-off text was: "**Prohibited workarounds (explicitly rejected):** daemon threads, `os._exit()`, process kill, `QThread." — I'll finish: `QThread.terminate()`, `TerminateThread`, `SetThreadContext`, `CloseHandle` on a live thread handle, reaping by `_os_thread_handle` manipulation, `sys.exit()` in the worker, and watchdog process supervision (out of scope).

Then 8.x: shutdown ordering requirements for any approved design.

Section 9: SQLite residual analysis (F-39). Facts verified from Mission: §3.1 path, WAL/SHM outside worktree, check_same_thread default True, GUI-thread ownership; §3.2 pragmas; AC-001 negative check. Residual: path-string identity TOCTOU (junction/symlink/reparse point, 8.3 short names, case-insensitivity), WAL persistence, SHM, -journal, multi-instance (two Workbench processes), and no handle-based locking in stdlib sqlite3. Also: single-instance enforcement absent from scope (no new paths to add a lock file). Options: Owner risk acceptance vs approved mitigation (e.g., `os.path.realpath` normalization + refuse if resolved path is under worktree) — but realpath normalization could be implemented inside `infrastructure/sqlite_database.py` (in allowlist). However it doesn't eliminate TOCTOU; it narrows. Also directory-level check that parent dir is under LOCALAPPDATA. Document residual.

Also note: `sqlite3.connect(uri)` supports `file:` URIs with `mode=rwc` etc.; but no handle binding.

Section 10: AC/test/evidence traceability — 22 ACs with planned test files and evidence type. Include the correction of the row-24 defect (non-existent AC-031). Also AC-019's "205-test suite" — actual count now 205 Workbench tests HISTORICAL. And AC-017 is the thread-related AC that any primitive change touches.

I need to map each AC to: test file (within allowlist), evidence type, status NOT EXECUTED. Also mark which ACs are affected by the F-37–F-47 blockers (AC-002 thread identity, AC-010 zero-call-count, AC-017 worker isolation, AC-018 fail closed, AC-019 regression, AC-020 GUI restart).

Section 11: 27-path matrix. 26 approved + 1 proposed (test_job_center_page.py M). Then separate scope expansion section listing paths required by each candidate option but NOT approved: `src/quantforge_workbench/domain/job_models.py` (docstring "Qt worker thread"), `docs/...MISSION_03_FA.md`, `docs/...MISSION_04_FA.md`, `docs/...OWNER_APPROVAL_FA.md`, `pyproject.toml` (only if dependency — none), `tests/workbench/test_job_center_page.py` (already the 27th). Mark `SCOPE EXPANSION REQUIRED — NOT APPROVED`.

Section 12: CI evidence / G8: Run #239 `49502086350` push FAILURE; #240 `49502098908` pull_request FAILURE; 138 MD files, 90 relative targets, 39 missing; external inventory SKIPPED; validator tests SKIPPED; 9 from session-77b59800, 29 from session-dcfaeca0, 1 new `QSpan<const` in R9.4 archive. PR #2 head `83aa29d3…`, main `2cfe5ce1…`. Label CI-REPORTED. G8 = exact-SHA CI pass required by §10 — currently red ⇒ G8 not satisfiable ⇒ BLOCKED. Note the cause is documentation link validation, not M04 source; the fix requires editing files outside the 27-path allowlist (session archives / docs), which is a STOP condition for M04 — separate governance repair mission required.

Careful: am I sure about "138 MD files, 90 relative targets, 39 missing"? That came from the checkpoint summary. I'll mark as CI-REPORTED / from prior session evidence, and note not re-verified this session.

Section 13: M03/M04 contract changes & Owner decisions. Table of decisions D-1..D-n with exact documents and version bumps required, owner authority, and what each option needs. Include: D-1 execution primitive (QThread vs threading.Thread); D-2 completion definition; D-3 M03 §4 "one dedicated worker thread" amendment if reaper; D-4 AC-017 wording ("Qt worker thread" → "worker thread"); D-5 `domain/job_models.py` docstring; D-6 Mission v0.2.0 with 27 paths; D-7 F-39 SQLite residual risk acceptance; D-8 F-47 hung-callable residual; D-9 CI/G8 repair sequencing. Each with APPROVED/NOT APPROVED status.

Section 14: Blockers, stop conditions, gates. Consolidated blocker list B-1..B-8 with gate criteria, and the decision-required set for Alice/Owner. Plus explicit statement: no safe design within current scope ⇒ BLOCKED; the plan does not select Option B.

Also need a short "conditions that would unblock" and "what this plan does NOT claim".

Length: keep it tight but complete. I'll write sections 8–14.

Let me be careful about one thing: the checkpoint's summary said "R9.4 corrected matrix defect: row 24 non-existent AC-031 → AC-012, AC-016, AC-018, AC-022." I'll reference that correction.

Also must preserve the final line exactly.

One more consideration: the response should not repeat sections 0–8. I'll start with a brief "continuation" marker? The instruction says don't recap. I'll just resume at "### 8.3" or continue section 8 mid-sentence. Better: start with the continuation of the cut sentence under a heading "## 8. Application / interpreter shutdown lifecycle (F-47) — continued". That's minimal and clear.

Actually cleaner: start with "### 8.3 Prohibited workarounds and residual risk" — but the cut sentence was part of a list at the end of section 8. I'll write "**Prohibited workarounds (explicitly rejected) — continued from above:**" Hmm, slightly awkward but honest. I'll just start section 8 continuation with a small header.

Let me write.

For the AC traceability table, map each AC to test path + evidence. Keep concise, one row each, 22 rows.

Mapping:
- AC-001: test_sqlite_database.py + runtime path report; negative worktree check.
- AC-002: test_sqlite_database.py (thread-identity), test_job_controller.py (worker isolation); pragma probe.
- AC-003: test_sqlite_database.py (fresh, repeated, injected failure, newer user_version).
- AC-004: test_sqlite_database.py schema introspection + constraint negatives.
- AC-005: test_settings_service.py.
- AC-006: test_settings_service.py + test_audit_log.py + GUI.
- AC-007: test_ui_smoke.py + Windows GUI evidence.
- AC-008: test_job_run_persistence.py.
- AC-009: test_job_run_persistence.py + trigger negatives.
- AC-010: test_job_run_persistence.py / test_workbench_services.py fault injection with collector call count 0.
- AC-011: test_job_run_persistence.py injected audit failure.
- AC-012: test_job_run_persistence.py >50 runs.
- AC-013: test_sqlite_database.py / test_job_run_persistence.py recovery.
- AC-014: test_audit_log.py.
- AC-015: test_audit_log.py triggers.
- AC-016: test_audit_log.py + test_ui_smoke.py + Windows screenshot.
- AC-017: test_job_controller.py thread-identity/worker-isolation — BLOCKED by primitive.
- AC-018: test_workbench_services.py + test_ui_smoke.py.
- AC-019: full suite; baseline 205 (HISTORICAL) — count will change with new tests; must compare and explain.
- AC-020: Windows manual.
- AC-021: inventory/dependency diff/secret scan.
- AC-022: test_ui_smoke.py + capability registry diff.

Note AC-019 says "existing 205-test suite" — with new tests the total changes; AC-019 requires existing suite regression-clean, not total = 205.

Now write. Keep formatting consistent with prior sections (tables).

I'll aim for a substantial but not overlong continuation.

## 8. Application / interpreter shutdown lifecycle (F-47) — continued

**Prohibited workarounds (explicitly rejected, each independently unsafe):**

| Workaround | Why rejected |
|---|---|
| `daemon=True` on the worker | Bypasses `threading._shutdown()` ordering; Python cleanup may race interpreter teardown; the callable could still be running when `Py_Finalize` proceeds. Not an approved M03 behavior. |
| `os._exit()` | Skips SQLite WAL checkpoint, skips `application.closed` audit write, skips `threading._shutdown()`; silently violates AC-006/AC-014/AC-018 (fail-closed visibility). |
| `QThread.terminate()` | Explicitly forbidden by the M03 contract; leaves the native thread state and any held lock undefined. |
| `TerminateThread` via `ctypes` | Undefined per Win32 documentation; can leak the SQLite/WAL state indirectly through abandoned critical sections in other libraries. |
| `sys.exit()` / `SystemExit` raised inside the worker | Unwinds the worker only; does not bound the OS thread; adds a second ambiguous-startup class. |
| Closing the thread handle while running | Does not stop the thread; destroys the only synchronization object; makes F-44/F-46 provably worse. |
| Watchdog/supervisor process | Out of scope: §4.2 forbids subprocess/process execution and any new dependency. |

**Shutdown ordering requirement (for any future approved design):**

1. GUI close request → Close Guard evaluates active-run state → reject or accept.
2. On accept: stop accepting new runs; persist/queue `application.closed` only after the active run reaches a terminal or `INDETERMINATE` disposition.
3. `QApplication` event loop exits only after the controller has published a terminal in-memory state for every launched run.
4. Interpreter finalization then encounters either (a) no live worker, or (b) a live non-daemon worker that `threading._shutdown()` joins — **unbounded if the callable is hung**.
5. SQLite connection close/checkpoint ordering is the GUI thread's responsibility and must not be attempted from the worker (AC-017).

**Residual (NOT APPROVED):** steps 3–4 cannot be made bounded with the stdlib primitives alone. `QThread` cannot be bounded either (F-37/F-38/F-42). A hung callable ⇒ unbounded process exit. This is a **product-level risk disposition**, not an engineering defect that a 27-path implementation can close.

---

## 9. SQLite residual analysis (F-39)

### 9.1 VERIFIED constraints from the approved Mission

| Constraint | Source |
|---|---|
| Path is `%LOCALAPPDATA%\QUANTFORGE\Workbench\workbench.sqlite3`; DB/WAL/SHM outside the Git worktree and outside packages | Mission §3.1 (`:51-52`) |
| One connection created on the GUI/application thread; `check_same_thread=True` default retained | Mission §3.1 (`:53`) |
| All DB calls on the GUI thread; worker receives no connection, repository, or service object | Mission §3.1 (`:54`), AC-002, AC-017 |
| `PRAGMA foreign_keys=ON`, `journal_mode=WAL`, `synchronous=FULL`, `busy_timeout=5000` | Mission §3.2 (`:63-66`) |
| `PRAGMA user_version` is the schema marker; newer version must fail closed | Mission §3.2 (`:69`) |
| stdlib `sqlite3` only; no new runtime dependency | Mission §3.2 (`:59`), §4.2 |
| Production DB creation on the Owner's machine is not authorized by the Approval Record | Approval §5 (`:91`) |

### 9.2 Residual hazards that the approved scope does not close

| # | Hazard | Why the current contract cannot close it | Disposition |
|---|---|---|---|
| S-1 | Path-string identity is not handle identity. `sqlite3.connect()` accepts a path/URI; it never exposes the opened OS handle. A reparse point, junction, 8.3 short name, or case variant can resolve the same string to a different object between the AC-001 check and the open. | No stdlib API binds a check to the open. `os.path.realpath` narrows but does not eliminate TOCTOU. | **NOT APPROVED residual** |
| S-2 | `-wal` and `-shm` are separate persistent files created lazily by SQLite, not by application code. | AC-001's negative check must enumerate them *after* first connection; a pre-open check cannot. | Mitigable by test design (post-open enumeration); residual unchanged |
| S-3 | Two concurrent Workbench processes can open the same DB. WAL allows multi-process readers; writer contention is bounded only by `busy_timeout`. | Single-instance enforcement is not in scope; adding a lock file requires a path outside the allowlist. | **NOT APPROVED residual** |
| S-4 | A crashed/killed process leaves WAL/SHM; recovery on next open is automatic but the recovery moment is not observable as an audit event before `application.started`. | Ordering between SQLite auto-recovery and the first audit write is not specified in §3.2/§3.6. | Documented limitation |
| S-5 | `check_same_thread=True` is a *guard*, not a *proof*: it raises on a foreign thread only when that thread uses the connection. A worker that never touches the connection is unaffected; a worker that does will raise, not corrupt — but only if the guard is not disabled anywhere. | Any future `check_same_thread=False` or `sqlite3.threadsafety` relaxation would silently void AC-017. | Must be asserted by source scan (AC-021) |
| S-6 | URI mode: `file:...?mode=rwc` can create the file even if the directory is wrong. | Implementation must use a plain path + explicit `mode` discipline; test must assert no creation outside the approved directory. | Implementation-level control, testable |

**Conclusion:** F-39 is **PARTIALLY RESOLVED at plan level** and **NOT APPROVED** as a risk. It does not by itself block M04 source work, but it blocks *claiming* AC-001/AC-017 as complete without the post-open enumeration evidence and the source scan in AC-021. The residual requires an explicit Owner risk acceptance line in the next Mission version, or an approved mitigation path outside the current 27-path allowlist.

---

## 10. AC / test / evidence traceability (22 canonical criteria, preserved verbatim in scope)

The canonical IDs are `WB1-M04-AC-001` … `WB1-M04-AC-022` (Mission §5, `:212-233`). **All 22 remain unchanged.** This plan restates no criterion wording as authoritative; the Mission file remains the sole source of wording. The earlier R9.4 matrix defect that cited a non-existent `AC-031` is corrected: the affected rows are **AC-012, AC-016, AC-018, AC-022**.

| AC | Planned test path (allowlist) | Evidence class required | Status |
|---|---|---|---|
| AC-001 | `test_sqlite_database.py` | Post-open enumeration of DB/WAL/SHM + negative worktree check + runtime path report | NOT EXECUTED |
| AC-002 | `test_sqlite_database.py`, `test_job_controller.py` | Pragma probe + thread-identity + dependency inventory | NOT EXECUTED |
| AC-003 | `test_sqlite_database.py` | Fresh DB, repeat start, injected migration failure, newer `user_version` | NOT EXECUTED |
| AC-004 | `test_sqlite_database.py` | Schema introspection + constraint negatives | NOT EXECUTED |
| AC-005 | `test_settings_service.py` | Positive/negative/boundary per setting | NOT EXECUTED |
| AC-006 | `test_settings_service.py`, `test_audit_log.py` | Atomic save + restart + injected rollback | NOT EXECUTED |
| AC-007 | `test_ui_smoke.py` | Windows GUI + ten-entry navigation regression | NOT EXECUTED |
| AC-008 | `test_job_run_persistence.py` | Six Job states + typed snapshot round-trip | NOT EXECUTED |
| AC-009 | `test_job_run_persistence.py` | Transition matrix + trigger negatives | NOT EXECUTED |
| AC-010 | `test_workbench_services.py` | Fault injection: collector call count remains 0 | NOT EXECUTED |
| AC-011 | `test_job_run_persistence.py` | Injected audit failure → rollback, no false terminal | NOT EXECUTED |
| AC-012 | `test_job_run_persistence.py` | >50 runs; older rows retained; no deletion | NOT EXECUTED |
| AC-013 | `test_job_run_persistence.py` | Simulated interrupted fixture + restart recovery | NOT EXECUTED |
| AC-014 | `test_audit_log.py` | Fixed event types/payloads + UTC round-trip | NOT EXECUTED |
| AC-015 | `test_audit_log.py` | UPDATE/DELETE trigger rejection | NOT EXECUTED |
| AC-016 | `test_audit_log.py`, `test_ui_smoke.py` | Newest-200 viewer + no edit/delete/export + Windows screenshot | NOT EXECUTED |
| AC-017 | `test_job_controller.py` | Thread-identity + worker-isolation + source review | **BLOCKED by F-37…F-47** (wording is "Qt worker thread") |
| AC-018 | `test_workbench_services.py`, `test_ui_smoke.py` | Fault injection + manual failure observation | NOT EXECUTED |
| AC-019 | full suite | Exact count/exit code vs. HISTORICAL 205-test baseline; explain delta | NOT EXECUTED |
| AC-020 | Windows manual | Versions, `pip check`, GUI launch, Run diagnostics, restart persistence | NOT EXECUTED (requires real GUI) |
| AC-021 | inventory/scan | Dependency diff, secret scan, negative source scan, changed-path inventory | NOT EXECUTED |
| AC-022 | `test_ui_smoke.py` | Storage status ≠ Runtime Health; capability registry diff | NOT EXECUTED |

**AC-level blockers from the F-37…F-47 set:** AC-017 is the only AC whose *wording* is primitive-bound; AC-002, AC-010, AC-018, AC-019, AC-020 are *evidence*-bound and become unsatisfiable if the worker can hang or if completion cannot be observed without blocking the GUI. AC-019's "205-test" figure is HISTORICAL and must be re-measured at the exact implementation HEAD.

---

## 11. 27-path matrix and separate scope-expansion register

### 11.1 Approved 26 paths (Mission §7 `:269-303`, Owner Approval `:27`, `:59`)

| # | Op | Path | M04 use |
|---|---|---|---|
| 1 | CREATE | `src/quantforge_workbench/application/__init__.py` | package |
| 2 | CREATE | `src/quantforge_workbench/application/ports.py` | typed ports |
| 3 | CREATE | `src/quantforge_workbench/application/settings_service.py` | settings service |
| 4 | CREATE | `src/quantforge_workbench/application/workbench_services.py` | composition |
| 5 | CREATE | `src/quantforge_workbench/domain/audit_events.py` | event types |
| 6 | CREATE | `src/quantforge_workbench/domain/settings.py` | settings registry |
| 7 | CREATE | `src/quantforge_workbench/infrastructure/__init__.py` | package |
| 8 | CREATE | `src/quantforge_workbench/infrastructure/sqlite_database.py` | connection/migrations entry |
| 9 | CREATE | `src/quantforge_workbench/infrastructure/sqlite_migrations.py` | v1 schema |
| 10 | CREATE | `src/quantforge_workbench/infrastructure/sqlite_job_run_repository.py` | job persistence |
| 11 | CREATE | `src/quantforge_workbench/infrastructure/sqlite_settings_repository.py` | settings persistence |
| 12 | CREATE | `src/quantforge_workbench/infrastructure/sqlite_audit_repository.py` | audit persistence |
| 13 | CREATE | `src/quantforge_workbench/ui/dialogs/__init__.py` | package |
| 14 | CREATE | `src/quantforge_workbench/ui/dialogs/settings_dialog.py` | settings UI |
| 15 | CREATE | `src/quantforge_workbench/ui/dialogs/audit_log_dialog.py` | audit viewer |
| 16 | CREATE | `tests/workbench/test_sqlite_database.py` | AC-001…004 |
| 17 | CREATE | `tests/workbench/test_settings_service.py` | AC-005/006 |
| 18 | CREATE | `tests/workbench/test_job_run_persistence.py` | AC-008…013 |
| 19 | CREATE | `tests/workbench/test_audit_log.py` | AC-014…016 |
| 20 | CREATE | `tests/workbench/test_workbench_services.py` | AC-010/018 |
| 21 | MODIFY | `src/quantforge_workbench/app.py` | composition/startup |
| 22 | MODIFY | `src/quantforge_workbench/job_controller.py` | **execution primitive** |
| 23 | MODIFY | `src/quantforge_workbench/ui/main_window.py` | close guard wiring |
| 24 | MODIFY | `src/quantforge_workbench/ui/pages/job_center_page.py` | persistence messaging |
| 25 | MODIFY | `tests/workbench/test_job_controller.py` | AC-017 |
| 26 | MODIFY | `tests/workbench/test_ui_smoke.py` | AC-007/016/022 |

Structural preflight: 20/20 CREATE absent, 6/6 MODIFY present (HISTORICAL, 2026-12-10).

### 11.2 Proposed 27th path — PROPOSAL ONLY

| # | Op | Path | Justification | Status |
|---|---|---|---|---|
| 27 | MODIFY | `tests/workbench/test_job_center_page.py` | Job Center copy changes ("session-only" → persisted) break the existing page test; without it AC-019 regression-clean cannot be claimed | **SCOPE EXPANSION REQUIRED — NOT APPROVED** (Mission v0.2.0 proposal only) |

### 11.3 Required-but-unapproved paths per candidate design

| Path | Needed by | Reason | Status |
|---|---|---|---|
| `src/quantforge_workbench/domain/job_models.py` | Options B / D / A′ | Docstrings assert "Qt worker thread"; a primitive change makes them false (and the file is explicitly excluded by Mission §7 `:305`) | **SCOPE EXPANSION REQUIRED — NOT APPROVED** |
| `docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_03_FA.md` | Options B / D / A′ | §4 mandates "a worker QObject moved to a QThread"; A′ additionally needs the single-thread clause amended | **SCOPE EXPANSION REQUIRED — NOT APPROVED** |
| `docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md` | Options B / D / A′ | AC-017 wording "Qt worker thread" | **SCOPE EXPANSION REQUIRED — NOT APPROVED** |
| `docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_OWNER_APPROVAL_FA.md` | any | v1.2.0 → next version must record the new scope | **SCOPE EXPANSION REQUIRED — NOT APPROVED** |
| `src/quantforge_workbench/application/workbench_services.py` (QObject bridge) | Option D | A `threading.Thread` cannot emit Qt signals; a GUI-side poller or bridge object is required | Inside allowlist — but design change, not path change |
| `pyproject.toml` | none identified | No new dependency is proposed by any option | Not required |

**Rule enforced:** any path outside the 26 (and the proposed 27th) is `SCOPE EXPANSION REQUIRED — NOT APPROVED`. The plan does not silently absorb it.

---

## 12. CI evidence and G8 status

| Item | Value | Evidence class |
|---|---|---|
| Run #239 (push) | `49502086350` — **FAILURE** | CI-REPORTED (prior session) |
| Run #240 (pull_request) | `49502098908` — **FAILURE** | CI-REPORTED (prior session) |
| Failing gate | repository-quality documentation link validation | CI-REPORTED |
| Markdown files scanned | 138 | CI-REPORTED |
| Relative link targets | 90 | CI-REPORTED |
| Missing targets | 39 | CI-REPORTED |
| External inventory step | SKIPPED (after failure) | CI-REPORTED |
| Validator unit tests | SKIPPED (after failure) | CI-REPORTED |
| Attribution | 9 from `session-77b59800…`, 29 from `session-dcfaeca0…`, 1 new `QSpan<const` in the R9.4 archive | CI-REPORTED (not re-verified this session) |
| PR #2 head | `83aa29d3460fc2ba3573c56c186be7e91e1aa9de` — OPEN / UNMERGED | USER/CI-REPORTED |
| `main` | `2cfe5ce1151132b0f4874fb70b87c3206d8543ca` | USER/CI-REPORTED |

**G8 (exact-SHA repository-quality CI pass, Mission §10 `:353`):** currently **NOT SATISFIABLE**. The cause is documentation-link validation in `docs/00_CONTROL_CENTER/SESSION_ARCHIVE/...`, i.e. files **outside** the 27-path allowlist. Repairing them from within M04 is a stop condition (Mission §7 `:305`, §9 `:329`). Therefore:

- G8 must be repaired by a **separate, separately-approved documentation/CI hygiene change**, or by an explicit Owner sequencing decision.
- Until then, M04 cannot reach "Definition of technical completion" even if all 22 ACs pass locally.
- Note: the workflow is sequential (`.github/workflows/repository-quality.yml:34-43`), so the SKIPPED steps mean the *later* gates have **no** evidence, not that they passed.

---

## 13. M03/M04 contract changes and Owner decisions required

| ID | Decision | Documents affected | Authority | Status |
|---|---|---|---|---|
| D-1 | Execution primitive: keep QThread (Option A) or replace with `threading.Thread` (B/D/A′) | Mission 04 §2/§5; Mission 03 §4 | Owner + Alice | **NOT DECIDED** |
| D-2 | Definition of "completion": `run_returned` event vs. native `join_thread()` success vs. Qt `Finished` | Mission 03 §4; Mission 04 AC-017 evidence | Owner + Alice | **NOT DECIDED** |
| D-3 | Whether a per-run reaper (2 threads) is permitted, amending M03 §4 "one dedicated worker thread" | Mission 03 §4 | Owner | **NOT DECIDED** |
| D-4 | AC-017 wording: "Qt worker thread" → "worker thread" (if primitive changes) | Mission 04 §5 AC-017 | Owner (AC change) | **NOT APPROVED** |
| D-5 | `domain/job_models.py` docstring correction (currently excluded by Mission 04 §7) | Mission 04 §7 allowlist | Owner | **NOT APPROVED** |
| D-6 | Mission v0.2.0 with the 27th path and any D-3/D-4/D-5 changes | Mission 04 + Approval Record | Owner | **PROPOSAL ONLY** |
| D-7 | Accept or mitigate F-39 SQLite path-identity residual | Mission 04 §3.1/§3.2 | Owner | **NOT APPROVED** |
| D-8 | Accept or reject the F-47 hung-callable unbounded-shutdown residual | Mission 04 §3.8/§10 | Owner | **NOT APPROVED** |
| D-9 | Sequencing of the CI/G8 documentation repair relative to M04 | separate governance change | Owner + Alice | **NOT DECIDED** |

**No decision is preselected.** Option B is *not* recommended merely because Option A is blocked; Option A is blocked (F-37/F-38/F-42), Option B is blocked (F-43/F-44), Option D is conditional and requires D-1/D-2/D-4/D-5/D-6, and A′ additionally requires D-3. Option C does not exist with public stdlib APIs.

**Mission v0.2.0 is a PROPOSAL.** Owner approval: **NOT GRANTED**. Technical approval: **NOT GRANTED**. Implementation: **NOT STARTED**. Tests: **NOT EXECUTED**.

---

## 14. Blockers, stop conditions and gates

### 14.1 Open blockers

| ID | Blocker | Blocks | Closable inside 27 paths? |
|---|---|---|---|
| B-1 | F-37: Qt `ResumeThread()==-1` leaves `Running`; retry is a no-op; no public-API recovery | Option A entirely | No |
| B-2 | F-38/F-46: no non-blocking proof of native OS-thread exit (`isFinished()`/`wait(0)` fast-return; handle may be closed) | Any "exact completion" claim | No |
| B-3 | F-42: `~QThread()` = `qFatal` (Running) or unbounded `wait(Forever)` (Finishing); quarantine unprovable at finalization | Option A shutdown | No |
| B-4 | F-43/F-44: `join()` returns `None`; `is_alive()`/`join(0)` can enter `WaitForSingleObject(INFINITE)` in the thread-exiting window | Option B GUI safety | No |
| B-5 | F-45: `_started.wait()` outside `try`; post-creation `BaseException` leaves a possibly-running thread | Any primitive's launch contract | Partially (controller logic inside `job_controller.py`) |
| B-6 | F-47: non-daemon join at shutdown is ordered but unbounded for a hung callable | AC-018/AC-020 honesty | No |
| B-7 | F-39/S-1…S-3: path-string identity, WAL/SHM, multi-instance | AC-001/AC-017 completeness | No |
| B-8 | G8: repository-quality CI red from documentation links outside the allowlist | Definition of technical completion (§10) | No |

### 14.2 Stop conditions (unchanged and reaffirmed)

Per Mission §9 (`:326-340`) plus governance: stop and report `BLOCKED` if the live HEAD differs from the pin; any CREATE path exists; any path outside the allowlist is required; any new dependency/process/network is proposed; a worker receives DB/service/UI objects; terminal states rewritable; non-atomic persistence; non-atomic audit; migration partial/downgrade/silent recreate; audit editable; silent memory fallback; unsafe serializer; Windows evidence unavailable; secrets or unsafe archive content.

### 14.3 Gates before any M04 source edit

| Gate | Requirement | Current |
|---|---|---|
| G1 | Exact local HEAD pinned and reported | USER-REPORTED `83aa29d3…` — **not re-verified this session** |
| G2 | Clean tracked worktree | NOT VERIFIED (no shell) |
| G3 | 20/20 CREATE absent, 6/6 MODIFY present at that HEAD | HISTORICAL (2026-12-10) |
| G4 | Python 3.14.7 x64, PySide6/Qt 6.12.0, `pip check` clean | HISTORICAL (2026-12-10) |
| G5 | Fresh full Workbench baseline | HISTORICAL 205/205 + 19/19 = 224/224, exit 0 |
| G6 | D-1/D-2 resolved by Owner | **OPEN** |
| G7 | Any scope expansion approved as a new Mission version | **OPEN** |
| G8 | Exact-SHA repository-quality CI pass | **FAILING** (Runs #239/#240) |

### 14.4 Final disposition

- **This plan is BLOCKED.** No complete, safe execution-primitive design exists within the approved 27-path scope.
- **No option is selected.** Option B is not preferred merely because Option A is blocked; both are blocked for independent, verified reasons.
- The only design that avoids F-43/F-44 without adding a thread is **Option D** (application-level `run_returned` event, no GUI `join`/`is_alive`), but it **changes the M03 completion contract**, requires AC-017 rewording, requires `domain/job_models.py`, and does **not** resolve F-47.
- **Verified this session (source inspection only):** CPython 3.14.7 `threading.py`, `Modules/_threadmodule.c`, `Python/thread_nt.h`; Qt 6.12.0 `qthread.cpp`; repository Mission 03/04, Owner Approval v1.2.0, governance, workflow, validator, controller, main window, job models.
- **Not verified this session:** any test result, any build, any CI run, the live Git HEAD, worktree cleanliness, the installed environment.
- **Not performed:** no file modification, no test/build/migration, no database creation, no Git write, no PR/settings change, no MCP/plugin/Skill, no subagent, no command execution.

READ-ONLY PLAN REVISION 9.5 COMPLETE — AWAITING ALICE REVIEW.
