"""JobController — GUI-thread-owned lifecycle for the Job Center.

Mission WB1-M03 section 4 (execution and thread ownership):

* the GUI thread owns the controller, the in-memory run history and all
  presentation state;
* the registered callable executes in ONE dedicated Qt worker thread —
  a worker ``QObject`` moved to a ``QThread``. The worker receives only
  the fixed registered definition (callable + identity); it never sees
  a UI object, a widget, the history or the controller state;
* the worker emits typed signals (started / succeeded / failed, each
  carrying the run identity); the controller consumes them on the GUI
  thread and produces NEW immutable run records — every UI update
  happens on the GUI thread;
* at most one worker thread is active. A second explicit start while a
  run is active is rejected as BLOCKED: no second worker, no queue;
* strong references to the QThread and the worker are kept until the
  thread has ACTUALLY finished; cleanup is connected to the real
  ``QThread.finished`` signal. The worker QObject is deleted through
  the Qt-recommended ``thread.finished -> worker.deleteLater`` pattern
  (review finding R1), so the deferred deletion is processed inside the
  worker thread's own lifecycle. ``QThread.terminate()`` is never used;
* an unexpected worker termination or a malformed/missing result is
  INDETERMINATE — never a success, never a crash;
* no job starts at import or startup: only an explicit operator start
  (the Job Center button) launches a worker;
* history is memory-only, capped at 50 records, evicting the oldest
  TERMINAL record only (never an active one), and lost on close. No
  SQLite, filesystem, settings, event/audit log or export exists.
"""

from __future__ import annotations

import time
import uuid
from datetime import datetime
from typing import Any, Iterable

from PySide6.QtCore import QObject, QThread, Signal, Slot

from .diagnostics import (
    CHECK_IDS,
    CheckResult,
    CheckStatus,
    DiagnosticsSnapshot,
    count_by_status,
    current_local_timestamp,
    overall_health,
)
from .domain.job_models import (
    TERMINAL_JOB_STATES,
    JobDefinition,
    JobRun,
    JobState,
    JobStateError,
    transition_run,
)
from .domain.job_registry import PRODUCTION_JOBS

#: Session-only in-memory history bound (Mission WB1-M03 section 5).
MAX_HISTORY_RECORDS: int = 50

# Fixed, honest lifecycle texts. These describe real lifecycle
# situations; they are never fabricated run data.
PREPARED_SUMMARY = "Run prepared; waiting for the worker thread."
RUNNING_SUMMARY = "Diagnostics task is running in its worker thread."
FAILED_SUMMARY = "Task raised an execution exception."
BLOCKED_ACTIVE_SUMMARY = "Start rejected: another run is still active."
BLOCKED_PRECONDITION_SUMMARY = (
    "Start rejected: a required run precondition failed."
)
INDETERMINATE_SUMMARY = (
    "Worker or result evidence is incomplete or inconsistent."
)


def validate_diagnostics_snapshot(payload: object) -> bool:
    """Structural/type validation of a worker result (section 2.3).

    PASSED requires a genuine :class:`DiagnosticsSnapshot` whose five
    checks carry the canonical identifiers in order, valid statuses and
    nonempty label/detail text, and a timezone-aware ``checked_at``.
    Anything else is incomplete or inconsistent evidence — it is
    reported as INDETERMINATE and can never become PASSED.
    """
    if not isinstance(payload, DiagnosticsSnapshot):
        return False
    checks = payload.checks
    if not isinstance(checks, tuple) or len(checks) != len(CHECK_IDS):
        return False
    if tuple(
        check.check_id if isinstance(check, CheckResult) else None
        for check in checks
    ) != CHECK_IDS:
        return False
    for check in checks:
        if not isinstance(check, CheckResult):
            return False
        if not isinstance(check.status, CheckStatus):
            return False
        if not isinstance(check.label, str) or not check.label:
            return False
        if not isinstance(check.detail, str) or not check.detail:
            return False
    checked_at = payload.checked_at
    return (
        isinstance(checked_at, datetime)
        and checked_at.tzinfo is not None
        and checked_at.utcoffset() is not None
    )


def passed_result_summary(snapshot: DiagnosticsSnapshot) -> str:
    """The task-result line: Runtime Health + derived counts.

    This is the diagnostics RESULT of a successful job — deliberately
    kept distinct from the Job lifecycle state (a NOT READY runtime can
    still be a PASSED job).
    """
    health = overall_health(snapshot)
    counts = count_by_status(snapshot.checks)
    return (
        f"Runtime Health: {health.display} — "
        f"PASS: {counts[CheckStatus.PASS]}, "
        f"UNKNOWN: {counts[CheckStatus.UNKNOWN]}, "
        f"FAIL: {counts[CheckStatus.FAIL]}"
    )


class _DiagnosticsWorker(QObject):
    """Runs the fixed registered callable exactly once (section 4).

    The worker receives only the fixed definition and the run identity —
    no UI object, no widget reference, no history access. It emits typed
    signals carrying the run id so the controller can safely ignore
    stale or duplicate completions on the GUI thread.
    """

    started = Signal(str)
    succeeded = Signal(str, object)
    failed = Signal(str, str)

    def __init__(
        self,
        definition: JobDefinition,
        run_id: uuid.UUID,
        parent: QObject | None = None,
    ) -> None:
        super().__init__(parent)
        self._definition = definition
        self._run_id = str(run_id)

    @Slot()
    def run(self) -> None:
        self.started.emit(self._run_id)
        try:
            result = self._definition.callable()
        except BaseException as exc:  # noqa: BLE001 — any execution
            # exception becomes a FAILED run with class-name-only
            # evidence; the thread itself must never die unobserved.
            self.failed.emit(self._run_id, type(exc).__name__)
        else:
            self.succeeded.emit(self._run_id, result)


class JobController(QObject):
    """Owns the run lifecycle and the session-only in-memory history.

    Construction never starts a job (section 4: "Do not start a job at
    application import or startup"). Only :meth:`start_run` — invoked by
    an explicit operator click — launches the single worker thread.

    ``jobs`` is an injection seam for standard-library unit tests (the
    Mission mandates injected collector call-count tests). Production
    always uses the fixed :data:`PRODUCTION_JOBS` tuple; there is no
    runtime registration API.
    """

    #: Emitted on the GUI thread whenever the history changed; pages
    #: rebuild their rows from the immutable records only.
    history_changed = Signal()

    def __init__(
        self,
        parent: QObject | None = None,
        *,
        jobs: Iterable[JobDefinition] | None = None,
    ) -> None:
        super().__init__(parent)
        self._jobs: tuple[JobDefinition, ...] = tuple(
            PRODUCTION_JOBS if jobs is None else jobs
        )
        self._history: list[JobRun] = []
        self._active_run_id: uuid.UUID | None = None
        self._thread: QThread | None = None
        self._worker: _DiagnosticsWorker | None = None
        self._monotonic_started: float | None = None

    # ------------------------------------------------------------------
    # Public API (GUI thread only)
    # ------------------------------------------------------------------

    def history(self) -> tuple[JobRun, ...]:
        """The session-only history, oldest first, as immutable records."""
        return tuple(self._history)

    def registered_jobs(self) -> tuple[JobDefinition, ...]:
        """The fixed definitions this controller may run (test seam)."""
        return self._jobs

    def is_active(self) -> bool:
        """True while a run is active OR its thread cleanup is pending.

        The main window uses this to reject/defer closing until the
        bounded task finished and thread cleanup is confirmed.
        """
        return self._active_run_id is not None

    def active_run_id(self) -> uuid.UUID | None:
        return self._active_run_id

    def start_run(self, job_id: str | None = None) -> JobRun:
        """Explicit operator start; returns the fresh run record.

        At most one run is active: while a run is active (or its thread
        cleanup is pending) the request is rejected as BLOCKED — a
        record is created, but no worker starts and nothing is queued.
        After a terminal result the operator may start a new run
        explicitly; it receives a new run id and never mutates a prior
        record (section 3.4: no automatic retry).
        """
        definition = self._definition_for(job_id)
        if self._active_run_id is not None:
            return self._record_blocked(BLOCKED_ACTIVE_SUMMARY, definition)
        if definition is None:
            return self._record_blocked(BLOCKED_PRECONDITION_SUMMARY, None)
        run = self._create_record(definition, JobState.PREPARED, PREPARED_SUMMARY)
        # Mark the run active BEFORE launching: any further start — even
        # in the same event-loop turn — is rejected as BLOCKED, and the
        # window-close guard sees the active run immediately.
        self._active_run_id = run.run_id
        self._launch_worker(definition, run.run_id)
        return self._find_run(run.run_id) or run

    # ------------------------------------------------------------------
    # Record management (GUI thread)
    # ------------------------------------------------------------------

    def _definition_for(
        self, job_id: str | None
    ) -> JobDefinition | None:
        if job_id is None:
            # The production surface has exactly one registered job.
            if len(self._jobs) == 1:
                return self._jobs[0]
            return None
        for definition in self._jobs:
            if definition.job_id == job_id:
                return definition
        return None

    def _create_record(
        self, definition: JobDefinition, state: JobState, summary: str
    ) -> JobRun:
        now = current_local_timestamp()
        run = JobRun(
            run_id=uuid.uuid4(),
            job_id=definition.job_id if definition else "unknown",
            job_version=definition.version if definition else "unknown",
            state=state,
            created_at=now,
            started_at=None,
            finished_at=None,
            duration_seconds=None,
            result=None,
            summary=summary,
            error_detail="",
        )
        self._append(run)
        return run

    def _record_blocked(
        self, summary: str, definition: JobDefinition | None
    ) -> JobRun:
        now = current_local_timestamp()
        run = JobRun(
            run_id=uuid.uuid4(),
            job_id=definition.job_id if definition else "unknown",
            job_version=definition.version if definition else "unknown",
            state=JobState.BLOCKED,
            created_at=now,
            started_at=None,
            finished_at=now,
            duration_seconds=None,
            result=None,
            summary=summary,
            error_detail="",
        )
        self._append(run)
        return run

    def _append(self, run: JobRun) -> None:
        self._history.append(run)
        self._evict_if_over_cap()
        self.history_changed.emit()

    def _evict_if_over_cap(self) -> None:
        """Cap the history at 50 records, evicting the oldest TERMINAL
        record only — an active record is never evicted (section 5)."""
        while len(self._history) > MAX_HISTORY_RECORDS:
            for index, run in enumerate(self._history):
                if (
                    run.state in TERMINAL_JOB_STATES
                    and run.run_id != self._active_run_id
                ):
                    del self._history[index]
                    break
            else:
                # Nothing terminal and not active is evictable; this can
                # only happen with >50 simultaneously active runs, which
                # the single-active-run rule makes impossible.
                break

    def _replace(self, run_id: uuid.UUID, updated: JobRun) -> None:
        for index, run in enumerate(self._history):
            if run.run_id == run_id:
                self._history[index] = updated
                return

    def _find_run(self, run_id: uuid.UUID) -> JobRun | None:
        for run in self._history:
            if run.run_id == run_id:
                return run
        return None

    def _elapsed(self) -> float | None:
        if self._monotonic_started is None:
            return None
        return max(0.0, time.monotonic() - self._monotonic_started)

    # ------------------------------------------------------------------
    # Worker launch and signal consumption (GUI thread)
    # ------------------------------------------------------------------

    def _launch_worker(
        self, definition: JobDefinition, run_id: uuid.UUID
    ) -> None:
        worker = _DiagnosticsWorker(definition, run_id)
        thread = QThread()
        worker.moveToThread(thread)
        thread.started.connect(worker.run)
        worker.started.connect(self._on_worker_started)
        worker.succeeded.connect(self._on_worker_succeeded)
        worker.failed.connect(self._on_worker_failed)
        # Review finding R1: the Qt-recommended worker cleanup pattern —
        # ``thread.finished`` fires INSIDE the worker thread, so this
        # direct connection schedules the worker's deferred deletion in
        # the worker thread's own lifecycle (processed by QThread's
        # finish cleanup before the thread ends). No cross-thread forced
        # deletion and no terminate() are involved.
        thread.finished.connect(worker.deleteLater)
        # Cleanup is connected to the REAL thread-finished signal; the
        # strong references below are kept until then (section 4).
        thread.finished.connect(self._on_thread_finished)
        self._worker = worker
        self._thread = thread
        thread.start()

    def _quit_worker_thread(self) -> None:
        """Ask the single worker thread's event loop to finish.

        A plain ``QThread`` runs an event loop; once the terminal
        outcome is known on the GUI thread, ``quit()`` makes
        ``QThread.finished`` fire deterministically — the real cleanup
        trigger of section 4. ``quit()`` is thread-safe and never
        terminates a running thread abruptly (``terminate()`` is not
        used anywhere in this codebase).
        """
        thread = self._thread
        if thread is not None:
            thread.quit()

    @Slot(str)
    def _on_worker_started(self, run_id_text: str) -> None:
        run = self._safe_find(run_id_text)
        if run is None or run.state is not JobState.PREPARED:
            return  # stale or duplicate lifecycle signal: ignore
        self._monotonic_started = time.monotonic()
        updated = transition_run(
            run,
            JobState.RUNNING,
            started_at=current_local_timestamp(),
            summary=RUNNING_SUMMARY,
        )
        self._replace(run.run_id, updated)
        self.history_changed.emit()

    @Slot(str, object)
    def _on_worker_succeeded(self, run_id_text: str, payload: object) -> None:
        run = self._safe_find(run_id_text)
        if run is None or run.state not in (JobState.PREPARED, JobState.RUNNING):
            # Duplicate or stale completion: terminal states are never
            # rewritten and a record can never flip back (section 3.3).
            # The first terminal outcome already asked the worker loop
            # to finish, so no quit is needed here.
            return
        now = current_local_timestamp()
        duration = self._elapsed()
        if run.state is JobState.RUNNING and validate_diagnostics_snapshot(payload):
            updated = transition_run(
                run,
                JobState.PASSED,
                finished_at=now,
                duration_seconds=duration,
                result=payload,
                summary=passed_result_summary(payload),  # type: ignore[arg-type]
            )
        else:
            # Lifecycle evidence incomplete (e.g. completion without a
            # confirmed start) or the output is malformed/missing:
            # INDETERMINATE, never PASSED (sections 2.3 and 4).
            updated = transition_run(
                run,
                JobState.INDETERMINATE,
                started_at=run.started_at or now,
                finished_at=now,
                duration_seconds=duration,
                summary=INDETERMINATE_SUMMARY,
            )
        self._replace(run.run_id, updated)
        self._quit_worker_thread()
        self.history_changed.emit()

    @Slot(str, str)
    def _on_worker_failed(self, run_id_text: str, error_class: str) -> None:
        run = self._safe_find(run_id_text)
        if run is None:
            return
        now = current_local_timestamp()
        if run.state is JobState.RUNNING:
            updated = transition_run(
                run,
                JobState.FAILED,
                finished_at=now,
                duration_seconds=self._elapsed(),
                summary=FAILED_SUMMARY,
                error_detail=error_class,
            )
        elif run.state is JobState.PREPARED:
            # Failure evidence without a confirmed start: the lifecycle
            # evidence is incomplete — INDETERMINATE, never FAILED
            # (section 3.3 allows FAILED only from RUNNING).
            updated = transition_run(
                run,
                JobState.INDETERMINATE,
                finished_at=now,
                duration_seconds=None,
                summary=INDETERMINATE_SUMMARY,
            )
        else:
            # Stale or duplicate: terminal states are never rewritten.
            return
        self._replace(run.run_id, updated)
        self._quit_worker_thread()
        self.history_changed.emit()

    @Slot()
    def _on_thread_finished(self) -> None:
        """Real thread-finished cleanup (section 4).

        Releases the strong references, schedules the QThread for
        deletion on the GUI thread, converts a still-nonterminal run
        into INDETERMINATE (unexpected termination is never a success)
        and only then clears the active identity so the window may
        close.

        Review finding R1: the worker QObject is deliberately NOT
        deleted here. ``thread.finished`` is directly connected to
        ``worker.deleteLater`` in ``_launch_worker``, so the deferred
        deletion is processed inside the worker thread's own lifecycle
        (QThread's finish cleanup) — by the time this queued GUI-thread
        handler runs, the worker's C++ object may already be destroyed
        and touching it here would be unsafe. ``QThread.terminate()``
        and any forced or cross-thread deletion are never used; the
        safe QThread reference cleanup below is retained.
        """
        run_id = self._active_run_id
        elapsed = self._elapsed()
        thread = self._thread
        self._thread = None
        self._worker = None
        self._monotonic_started = None
        if thread is not None:
            thread.deleteLater()
        if run_id is not None:
            run = self._find_run(run_id)
            if run is not None and run.state not in TERMINAL_JOB_STATES:
                updated = transition_run(
                    run,
                    JobState.INDETERMINATE,
                    started_at=run.started_at,
                    finished_at=current_local_timestamp(),
                    duration_seconds=elapsed if run.started_at is not None else None,
                    summary=INDETERMINATE_SUMMARY,
                )
                self._replace(run_id, updated)
            self._active_run_id = None
        self.history_changed.emit()

    def _safe_find(self, run_id_text: str) -> JobRun | None:
        try:
            run_id = uuid.UUID(run_id_text)
        except (ValueError, TypeError, AttributeError):
            return None
        return self._find_run(run_id)
