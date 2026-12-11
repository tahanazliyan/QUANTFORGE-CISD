"""Typed, immutable job domain models for the Workbench Job Center.

Mission WB1-M03 sections 3.1-3.4: one fixed, immutable job-definition
contract and one typed, immutable run-record contract with a small,
truthful production lifecycle. Standard library only — no Qt, no I/O,
no dynamic module loading, no user-defined callable acceptance at this
layer (the fixed production registry in ``job_registry`` supplies the
single approved definition).

Design rules enforced here:

* records are frozen dataclasses; a lifecycle change produces a NEW
  record and never mutates a prior one;
* timestamps are timezone-aware local datetimes; durations come from a
  monotonic clock;
* the lifecycle is intentionally tiny (PREPARED, RUNNING, PASSED,
  FAILED, BLOCKED, INDETERMINATE); terminal states are final and can
  never be rewritten;
* visible records carry no exception messages, stack traces, hostnames,
  usernames, personal paths, environment values or secrets — a safe
  error identifies the exception class only.
"""

from __future__ import annotations

import enum
import uuid
from dataclasses import dataclass, replace
from datetime import datetime
from typing import Any, Callable, Final


class JobStateError(ValueError):
    """Raised for invalid job records or illegal lifecycle transitions."""


class JobExecutorKind(enum.Enum):
    """The fixed set of executor kinds the production registry accepts.

    ``IN_PROCESS_DIAGNOSTICS`` is the only kind in Mission WB1-M03: the
    registered callable runs in-process inside one dedicated Qt worker
    thread. No subprocess, shell, network, script or scheduler kind
    exists or may be added without a revised contract.
    """

    IN_PROCESS_DIAGNOSTICS = "IN_PROCESS_DIAGNOSTICS"


class JobState(enum.Enum):
    """The production v1 lifecycle (Mission WB1-M03 section 3.3).

    ``CANCELLED`` and ``TIMED_OUT`` are deliberately NOT claimed: the
    only production task is short, local and bounded, with no user
    cancellation action and no timeout control in this Mission.
    """

    PREPARED = "PREPARED"
    RUNNING = "RUNNING"
    PASSED = "PASSED"
    FAILED = "FAILED"
    BLOCKED = "BLOCKED"
    INDETERMINATE = "INDETERMINATE"


#: States in which a run may still be active (never evicted from history).
ACTIVE_JOB_STATES: Final[tuple[JobState, ...]] = (
    JobState.PREPARED,
    JobState.RUNNING,
)

#: Terminal states: final, never rewritten, eligible for eviction.
TERMINAL_JOB_STATES: Final[tuple[JobState, ...]] = (
    JobState.PASSED,
    JobState.FAILED,
    JobState.BLOCKED,
    JobState.INDETERMINATE,
)

#: The one-way transition table (Mission WB1-M03 section 3.3). Any
#: transition not listed here — including any rewrite of a terminal
#: state — is rejected with :class:`JobStateError`.
ALLOWED_TRANSITIONS: Final[dict[JobState, tuple[JobState, ...]]] = {
    JobState.PREPARED: (JobState.RUNNING, JobState.INDETERMINATE),
    JobState.RUNNING: (
        JobState.PASSED,
        JobState.FAILED,
        JobState.INDETERMINATE,
    ),
    JobState.PASSED: (),
    JobState.FAILED: (),
    JobState.BLOCKED: (),
    JobState.INDETERMINATE: (),
}


def _require_nonempty_text(value: object, field_name: str) -> None:
    if not isinstance(value, str) or not value:
        raise JobStateError(f"{field_name} must be a nonempty string")


def _require_aware_datetime(value: object, field_name: str) -> None:
    if (
        not isinstance(value, datetime)
        or value.tzinfo is None
        or value.utcoffset() is None
    ):
        raise JobStateError(f"{field_name} must be a timezone-aware datetime")


@dataclass(frozen=True)
class JobDefinition:
    """One immutable, fixed production job definition (section 3.1).

    ``callable`` is the already-imported, fixed registered callable —
    never a module path, script text, shell command or dynamically
    loaded symbol. The four capability flags document (and tests
    enforce) that the production job has no network, broker,
    filesystem-write or subprocess/shell capability.
    """

    job_id: str
    version: str
    title: str
    executor_kind: JobExecutorKind
    callable: Callable[[], Any]
    output_type_name: str
    network_capability: bool = False
    mt5_broker_capability: bool = False
    filesystem_write_capability: bool = False
    subprocess_shell_capability: bool = False

    def __post_init__(self) -> None:
        _require_nonempty_text(self.job_id, "job_id")
        _require_nonempty_text(self.version, "version")
        _require_nonempty_text(self.title, "title")
        if not isinstance(self.executor_kind, JobExecutorKind):
            raise JobStateError("executor_kind must be a JobExecutorKind")
        if not callable(self.callable):
            raise JobStateError("callable must be callable")
        _require_nonempty_text(self.output_type_name, "output_type_name")
        for flag in (
            "network_capability",
            "mt5_broker_capability",
            "filesystem_write_capability",
            "subprocess_shell_capability",
        ):
            if not isinstance(getattr(self, flag), bool):
                raise JobStateError(f"{flag} must be a bool")


@dataclass(frozen=True)
class JobRun:
    """One immutable record of one explicit run (section 3.2).

    ``result`` carries the typed diagnostics output only for a PASSED
    run (a structurally valid snapshot); ``error_detail`` carries the
    exception CLASS NAME only — never a message, traceback, hostname,
    username, personal path, environment value or secret.
    """

    run_id: uuid.UUID
    job_id: str
    job_version: str
    state: JobState
    created_at: datetime
    started_at: datetime | None
    finished_at: datetime | None
    duration_seconds: float | None
    result: Any | None
    summary: str
    error_detail: str

    def __post_init__(self) -> None:
        if not isinstance(self.run_id, uuid.UUID):
            raise JobStateError("run_id must be a uuid.UUID")
        _require_nonempty_text(self.job_id, "job_id")
        _require_nonempty_text(self.job_version, "job_version")
        if not isinstance(self.state, JobState):
            raise JobStateError("state must be a JobState")
        _require_aware_datetime(self.created_at, "created_at")
        for field in ("started_at", "finished_at"):
            value = getattr(self, field)
            if value is not None:
                _require_aware_datetime(value, field)
        if self.duration_seconds is not None:
            if isinstance(self.duration_seconds, bool) or not isinstance(
                self.duration_seconds, (int, float)
            ):
                raise JobStateError("duration_seconds must be a number or None")
            if self.duration_seconds < 0:
                raise JobStateError("duration_seconds must not be negative")
        if not isinstance(self.summary, str) or not self.summary:
            raise JobStateError("summary must be a nonempty string")
        if not isinstance(self.error_detail, str):
            raise JobStateError("error_detail must be a string")

        state = self.state
        if state is JobState.PREPARED:
            self._require_incomplete("PREPARED")
        elif state is JobState.RUNNING:
            if self.started_at is None or self.finished_at is not None:
                raise JobStateError(
                    "RUNNING requires started_at and no finished_at"
                )
        elif state is JobState.PASSED:
            if (
                self.started_at is None
                or self.finished_at is None
                or self.duration_seconds is None
                or self.result is None
            ):
                raise JobStateError(
                    "PASSED requires started_at, finished_at, duration and result"
                )
            if self.error_detail:
                raise JobStateError("PASSED records carry no error detail")
        elif state is JobState.FAILED:
            if (
                self.started_at is None
                or self.finished_at is None
                or self.duration_seconds is None
            ):
                raise JobStateError(
                    "FAILED requires started_at, finished_at and duration"
                )
            if not self.error_detail:
                raise JobStateError("FAILED requires safe error detail")
            if self.result is not None:
                raise JobStateError("FAILED records carry no result")
        elif state is JobState.BLOCKED:
            if (
                self.started_at is not None
                or self.finished_at is None
                or self.duration_seconds is not None
                or self.result is not None
            ):
                raise JobStateError(
                    "BLOCKED means the execution never started: no started_at, "
                    "a finished_at, no duration and no result"
                )
        elif state is JobState.INDETERMINATE:
            if self.finished_at is None or self.result is not None:
                raise JobStateError(
                    "INDETERMINATE requires finished_at and carries no result"
                )

    def _require_incomplete(self, label: str) -> None:
        if (
            self.started_at is not None
            or self.finished_at is not None
            or self.duration_seconds is not None
            or self.result is not None
        ):
            raise JobStateError(
                f"{label} records carry no start, finish, duration or result"
            )


def transition_run(run: JobRun, state: JobState, **changes: Any) -> JobRun:
    """Return a NEW immutable record after one allowed transition.

    The prior record is never mutated (section 3.2/3.4). Illegal
    transitions — including any rewrite of a terminal state and any
    skipped state — raise :class:`JobStateError`, as do field changes
    that would violate the record invariants.
    """
    if not isinstance(state, JobState):
        raise JobStateError("target state must be a JobState")
    if state not in ALLOWED_TRANSITIONS[run.state]:
        raise JobStateError(
            f"illegal transition {run.state.value} -> {state.value}"
        )
    try:
        return replace(run, state=state, **changes)
    except JobStateError:
        raise
    except TypeError as exc:
        raise JobStateError(f"invalid transition fields: {exc}") from exc
