# QF-WB1-M03-EXEC-001 — Direct GUI-Thread Diagnostics Execution

- Document ID: QF-WB1-M03-EXEC-001
- Version: 0.1.0
- Status: **OWNER-APPROVED DIRECTION / CANONICAL M03-M04 AMENDMENT REQUIRED / NOT IMPLEMENTED**
- Decision date: 2026-12-15
- Project Owner: Taha
- Technical authority: Alice
- Affected Mission: QF-WB1-M03-001 v1.0.3 and QF-WB1-M04-001 v0.1.0

> This is the Project Owner's approved architectural direction. It is not a retroactive edit to the accepted M03 v1.0.3 or approved M04 v0.1.0 contract. Those canonical versions remain unchanged and authoritative until versioned amendments are prepared, reviewed and explicitly accepted.

## 1. Owner-approved direction

Taha approved the following direction on 2026-12-15:

- Execute the existing, fixed M02 diagnostics collector directly and synchronously in the Workbench GUI/application thread.
- Accept that the GUI event loop is temporarily blocked for the duration of that call.
- Remove the QThread and per-run Reaper requirement for this one bounded diagnostics Job.
- Do not introduce a replacement background worker, thread pool, scheduler, queue, cancellation feature or timeout feature for this Job.

The decision is deliberately narrow. It concerns only the already-registered local diagnostics collector and does not authorize changing any other Job, introducing new product capabilities or altering the seven Workbench capability-domain statuses.

## 2. Rationale and accepted trade-off

The existing M02 diagnostics collector is specified as five deterministic, local, read-only checks. It performs no network, subprocess, shell, database, filesystem-write, registry-write or broker-side effect. The Owner accepts a temporary UI pause as a simpler trade-off for this bounded operation.

This direction removes the need to solve QThread suspended-start recovery, native-thread join observation, worker-thread finalization and Reaper lifecycle for this specific Job.

The pause is a real product behavior, not a claim that the GUI remains responsive during collection. Actual duration on the target Windows environment has not yet been measured under this decision.

## 3. Scope and non-goals

Included direction:

- The fixed registered diagnostics callable only.
- Explicit operator initiation from the Job Center.
- Synchronous invocation on the GUI/application thread.
- Existing typed result validation and honest Job outcome reporting, subject to the revised M03 contract.

Not authorized:

- A generic synchronous Job framework for arbitrary operations.
- A new queue, scheduler, concurrency model or parallel execution.
- Worker threads, QThread, Reaper or subprocesses for this diagnostics operation.
- New cancellation, timeout or automatic retry controls.
- Changes to diagnostics check semantics, health aggregation, MT5 access, trading behavior, SQLite schema or unrelated Workbench features.

## 4. Required canonical amendments before implementation

The existing M03 v1.0.3 is owner-accepted and requires a Qt worker QObject moved to QThread. The implementation must not violate that accepted contract until its replacement is formally approved.

Alice must prepare, review and submit for renewed Owner approval:

1. A versioned M03 amendment replacing the QThread execution clause with direct GUI/application-thread execution for the fixed diagnostics Job.
2. Revised M03 lifecycle and cleanup requirements, including the effect of synchronous execution on window close and event-loop responsiveness.
3. A revised M03 AC-012 and related test/evidence mapping. The current AC-012 requires active-worker lifetime and thread-cleanup evidence and cannot be silently reported as satisfied by a design with no worker.
4. A versioned M04 amendment updating the execution and database/worker-isolation contract. Current M04 AC-017 refers to a “Qt worker thread”; exact replacement wording must be proposed and approved rather than inferred.
5. A renewed Owner Approval Record for any changed Mission scope, acceptance criterion, file allowlist or execution contract.
6. A revised implementation allowlist. In particular, any required edits to files excluded by the current M04 allowlist (including domain model documentation) are scope expansion and require explicit approval.

The current M04 v0.1.0 approval of 22 ACs and 26 paths remains the historical/active approval baseline until this renewed approval is granted. This decision does not grant access to a 27th path or any other additional path.

## 5. Required validation before technical acceptance

The revised Missions must define and require:

- A test proving the production collector is invoked exactly once per explicit operator request.
- A thread-identity test proving the collector runs on the GUI/application thread.
- Positive and negative result-validation tests, including incomplete and malformed output.
- Correct PREPARED/RUNNING/terminal state handling without inventing a worker-start event.
- Exception behavior and fail-closed persistence behavior after M04 is amended.
- A genuine Windows GUI observation showing the expected temporary pause and correct recovery of the interface after collection returns.
- A real timing measurement using the pinned target Python/PySide6/Qt environment and exact source SHA.

No acceptable maximum pause duration has been specified in this decision. The implementation plan must measure and report real duration; any proposed hard threshold or behavior change must be reviewed with the Owner.

## 6. Current status

| Item | Status |
|---|---|
| Owner direction | **APPROVED** |
| M03 v1.0.3 canonical text updated | **NO — amendment required** |
| M04 v0.1.0 canonical text updated | **NO — amendment required** |
| Renewed M03/M04 Owner approval | **NOT GRANTED** |
| Source implementation | **NOT STARTED** |
| Tests and Windows GUI timing | **NOT EXECUTED** |
| Technical acceptance | **NOT GRANTED** |

The existing accepted M03 implementation and QThread code must not be described as already converted. This decision records the target change only.

## 7. Version history

| Version | Date | Change |
|---|---|---|
| 0.1.0 | 2026-12-15 | Record Taha's approval to run the fixed M02 diagnostics collector synchronously in the GUI/application thread and accept a temporary UI pause; require versioned M03/M04 amendments and renewed acceptance before implementation. |
