"""WB1-M03 AC-001: job domain model unit tests (standard library only).

Covers the typed, immutable JobDefinition/JobRun contracts: valid and
malformed definitions/records, the immutable update behavior of
``transition_run``, the full lifecycle transition matrix (including
"terminal states cannot be rewritten") and the safe-evidence rules
(class-name-only error detail). No Qt, no I/O, no QApplication.
"""

from __future__ import annotations

import dataclasses
import unittest
import uuid
from datetime import datetime, timedelta, timezone

from quantforge_workbench.domain.job_models import (
    ACTIVE_JOB_STATES,
    ALLOWED_TRANSITIONS,
    TERMINAL_JOB_STATES,
    JobDefinition,
    JobExecutorKind,
    JobRun,
    JobState,
    JobStateError,
    transition_run,
)

#: A fixed timezone-aware local timestamp for deterministic records.
AWARE: datetime = datetime(2026, 12, 4, 12, 0, 0, tzinfo=timezone.utc)
AWARE_2: datetime = AWARE + timedelta(seconds=1)
AWARE_3: datetime = AWARE + timedelta(seconds=2)

#: The six lifecycle states, in canonical order.
ALL_STATES = (
    JobState.PREPARED,
    JobState.RUNNING,
    JobState.PASSED,
    JobState.FAILED,
    JobState.BLOCKED,
    JobState.INDETERMINATE,
)


def make_definition(**overrides: object) -> JobDefinition:
    fields: dict = {
        "job_id": "workbench.runtime_diagnostics",
        "version": "1.0.0",
        "title": "Local Runtime Diagnostics",
        "executor_kind": JobExecutorKind.IN_PROCESS_DIAGNOSTICS,
        "callable": lambda: None,
        "output_type_name": "DiagnosticsSnapshot",
    }
    fields.update(overrides)
    return JobDefinition(**fields)


def make_run(state: JobState = JobState.PREPARED, **overrides: object) -> JobRun:
    """A valid JobRun for ``state`` (fields filled per state invariants)."""
    fields: dict = {
        "run_id": uuid.uuid4(),
        "job_id": "workbench.runtime_diagnostics",
        "job_version": "1.0.0",
        "state": state,
        "created_at": AWARE,
        "started_at": None,
        "finished_at": None,
        "duration_seconds": None,
        "result": None,
        "summary": "run summary",
        "error_detail": "",
    }
    if state is JobState.RUNNING:
        fields["started_at"] = AWARE_2
    elif state is JobState.PASSED:
        fields.update(
            started_at=AWARE_2,
            finished_at=AWARE_3,
            duration_seconds=1.25,
            result=object(),
        )
    elif state is JobState.FAILED:
        fields.update(
            started_at=AWARE_2,
            finished_at=AWARE_3,
            duration_seconds=0.5,
            error_detail="RuntimeError",
        )
    elif state is JobState.BLOCKED:
        fields["finished_at"] = AWARE
    elif state is JobState.INDETERMINATE:
        fields.update(started_at=AWARE_2, finished_at=AWARE_3, duration_seconds=0.25)
    fields.update(overrides)
    return JobRun(**fields)


class EnumContractTests(unittest.TestCase):
    def test_job_state_values_are_exactly_the_production_v1_lifecycle(self) -> None:
        self.assertEqual(
            tuple(state.value for state in JobState),
            ("PREPARED", "RUNNING", "PASSED", "FAILED", "BLOCKED", "INDETERMINATE"),
        )

    def test_no_cancelled_or_timed_out_state_is_claimed(self) -> None:
        # Section 3.3: CANCELLED and TIMED_OUT are not claimed in this
        # Mission; their absence is part of the contract.
        names = {state.name for state in JobState}
        self.assertNotIn("CANCELLED", names)
        self.assertNotIn("TIMED_OUT", names)

    def test_executor_kind_is_the_fixed_single_member(self) -> None:
        self.assertEqual(
            tuple(kind.value for kind in JobExecutorKind),
            ("IN_PROCESS_DIAGNOSTICS",),
        )

    def test_active_and_terminal_states_partition_the_lifecycle(self) -> None:
        self.assertEqual(ACTIVE_JOB_STATES, (JobState.PREPARED, JobState.RUNNING))
        self.assertEqual(
            set(TERMINAL_JOB_STATES),
            {JobState.PASSED, JobState.FAILED, JobState.BLOCKED, JobState.INDETERMINATE},
        )
        self.assertFalse(set(ACTIVE_JOB_STATES) & set(TERMINAL_JOB_STATES))
        self.assertEqual(
            set(ACTIVE_JOB_STATES) | set(TERMINAL_JOB_STATES), set(ALL_STATES)
        )

    def test_transition_table_covers_every_state_and_freezes_terminals(self) -> None:
        self.assertEqual(set(ALLOWED_TRANSITIONS), set(ALL_STATES))
        for state in TERMINAL_JOB_STATES:
            self.assertEqual(ALLOWED_TRANSITIONS[state], (), state)
        self.assertEqual(
            ALLOWED_TRANSITIONS[JobState.PREPARED],
            (JobState.RUNNING, JobState.INDETERMINATE),
        )
        self.assertEqual(
            ALLOWED_TRANSITIONS[JobState.RUNNING],
            (JobState.PASSED, JobState.FAILED, JobState.INDETERMINATE),
        )


class JobDefinitionTests(unittest.TestCase):
    def test_valid_definition_with_all_capability_flags_false(self) -> None:
        definition = make_definition()
        self.assertEqual(definition.job_id, "workbench.runtime_diagnostics")
        self.assertEqual(definition.version, "1.0.0")
        self.assertFalse(definition.network_capability)
        self.assertFalse(definition.mt5_broker_capability)
        self.assertFalse(definition.filesystem_write_capability)
        self.assertFalse(definition.subprocess_shell_capability)

    def test_malformed_definitions_are_rejected(self) -> None:
        malformed = {
            "empty job_id": {"job_id": ""},
            "non-string job_id": {"job_id": 7},
            "empty version": {"version": ""},
            "empty title": {"title": ""},
            "executor kind not an enum": {"executor_kind": "IN_PROCESS"},
            "executor kind None": {"executor_kind": None},
            "callable not callable": {"callable": "collect_diagnostics"},
            "callable None": {"callable": None},
            "empty output type": {"output_type_name": ""},
            "network flag not bool": {"network_capability": 1},
            "broker flag not bool": {"mt5_broker_capability": "no"},
            "filesystem flag not bool": {"filesystem_write_capability": None},
            "subprocess flag not bool": {"subprocess_shell_capability": []},
        }
        for label, overrides in malformed.items():
            with self.subTest(case=label):
                with self.assertRaises(JobStateError):
                    make_definition(**overrides)

    def test_definition_is_immutable(self) -> None:
        definition = make_definition()
        with self.assertRaises(dataclasses.FrozenInstanceError):
            definition.job_id = "other"  # type: ignore[misc]


class JobRunValidationTests(unittest.TestCase):
    def test_every_state_builds_a_valid_record(self) -> None:
        for state in ALL_STATES:
            with self.subTest(state=state.value):
                run = make_run(state)
                self.assertIs(run.state, state)
                self.assertIsInstance(run.run_id, uuid.UUID)

    def test_malformed_identity_fields_are_rejected(self) -> None:
        malformed = {
            "run_id not a UUID": {"run_id": "abc"},
            "run_id None": {"run_id": None},
            "empty job_id": {"job_id": ""},
            "empty job_version": {"job_version": ""},
            "summary not a string": {"summary": 5},
            "empty summary": {"summary": ""},
            "error_detail not a string": {"error_detail": ["RuntimeError"]},
        }
        for label, overrides in malformed.items():
            with self.subTest(case=label):
                with self.assertRaises(JobStateError):
                    make_run(JobState.BLOCKED, **overrides)
        with self.subTest(case="state not an enum"):
            with self.assertRaises(JobStateError):
                make_run(state="PASSED")

    def test_timestamps_must_be_timezone_aware(self) -> None:
        naive = datetime(2026, 12, 4, 12, 0, 0)
        with self.assertRaises(JobStateError):
            make_run(JobState.BLOCKED, created_at=naive)
        with self.assertRaises(JobStateError):
            make_run(JobState.BLOCKED, finished_at=naive)
        with self.assertRaises(JobStateError):
            make_run(JobState.RUNNING, started_at=naive)

    def test_duration_must_be_nonnegative_number_or_none(self) -> None:
        with self.assertRaises(JobStateError):
            make_run(JobState.PASSED, duration_seconds=-0.1)
        with self.assertRaises(JobStateError):
            make_run(JobState.PASSED, duration_seconds="1.0")
        with self.assertRaises(JobStateError):
            make_run(JobState.PASSED, duration_seconds=True)

    def test_state_invariant_violations_are_rejected(self) -> None:
        malformed = {
            "PREPARED with started_at": (
                JobState.PREPARED,
                {"started_at": AWARE_2},
            ),
            "PREPARED with finished_at": (
                JobState.PREPARED,
                {"finished_at": AWARE_3},
            ),
            "RUNNING without started_at": (JobState.RUNNING, {"started_at": None}),
            "RUNNING with finished_at": (
                JobState.RUNNING,
                {"finished_at": AWARE_3},
            ),
            "PASSED without result": (JobState.PASSED, {"result": None}),
            "PASSED without started_at": (JobState.PASSED, {"started_at": None}),
            "PASSED without finished_at": (JobState.PASSED, {"finished_at": None}),
            "PASSED without duration": (JobState.PASSED, {"duration_seconds": None}),
            "PASSED with error detail": (
                JobState.PASSED,
                {"error_detail": "RuntimeError"},
            ),
            "FAILED without error detail": (
                JobState.FAILED,
                {"error_detail": ""},
            ),
            "FAILED with result": (JobState.FAILED, {"result": object()}),
            "FAILED without duration": (JobState.FAILED, {"duration_seconds": None}),
            "BLOCKED with started_at": (JobState.BLOCKED, {"started_at": AWARE_2}),
            "BLOCKED without finished_at": (JobState.BLOCKED, {"finished_at": None}),
            "BLOCKED with duration": (
                JobState.BLOCKED,
                {"duration_seconds": 0.1},
            ),
            "BLOCKED with result": (JobState.BLOCKED, {"result": object()}),
            "INDETERMINATE without finished_at": (
                JobState.INDETERMINATE,
                {"finished_at": None},
            ),
            "INDETERMINATE with result": (
                JobState.INDETERMINATE,
                {"result": object()},
            ),
        }
        for label, (state, overrides) in malformed.items():
            with self.subTest(case=label):
                with self.assertRaises(JobStateError):
                    make_run(state, **overrides)

    def test_records_are_immutable(self) -> None:
        run = make_run(JobState.PASSED)
        with self.assertRaises(dataclasses.FrozenInstanceError):
            run.state = JobState.FAILED  # type: ignore[misc]


class TransitionMatrixTests(unittest.TestCase):
    def test_legal_prepared_running_terminal_chain(self) -> None:
        run = make_run(JobState.PREPARED)
        running = transition_run(
            run, JobState.RUNNING, started_at=AWARE_2, summary="running"
        )
        self.assertIs(running.state, JobState.RUNNING)
        passed = transition_run(
            running,
            JobState.PASSED,
            finished_at=AWARE_3,
            duration_seconds=1.0,
            result=object(),
            summary="passed",
        )
        self.assertIs(passed.state, JobState.PASSED)

    def test_every_legal_edge_of_the_table_is_allowed(self) -> None:
        for source, targets in ALLOWED_TRANSITIONS.items():
            for target in targets:
                with self.subTest(edge=f"{source.value}->{target.value}"):
                    run = make_run(source)
                    # Supply exactly the fields the target state requires.
                    extra: dict = {}
                    if target is JobState.RUNNING:
                        extra["started_at"] = AWARE_2
                    elif target is JobState.BLOCKED:
                        extra["finished_at"] = AWARE_3
                    elif target is JobState.PASSED:
                        extra.update(
                            started_at=AWARE_2,
                            finished_at=AWARE_3,
                            duration_seconds=1.0,
                            result=object(),
                        )
                    elif target is JobState.FAILED:
                        extra.update(
                            started_at=AWARE_2,
                            finished_at=AWARE_3,
                            duration_seconds=0.5,
                            error_detail="RuntimeError",
                        )
                    elif target is JobState.INDETERMINATE:
                        extra.update(
                            started_at=AWARE_2, finished_at=AWARE_3
                        )
                    transition_run(run, target, **extra)

    def test_terminal_states_cannot_be_rewritten(self) -> None:
        for terminal in TERMINAL_JOB_STATES:
            for target in ALL_STATES:
                if target in ALLOWED_TRANSITIONS[terminal]:
                    continue
                with self.subTest(f"{terminal.value}->{target.value}"):
                    run = make_run(terminal)
                    with self.assertRaises(JobStateError):
                        transition_run(run, target)

    def test_skipped_and_backward_transitions_are_rejected(self) -> None:
        rejected = [
            (JobState.PREPARED, JobState.PASSED),
            (JobState.PREPARED, JobState.FAILED),
            (JobState.PREPARED, JobState.BLOCKED),
            (JobState.RUNNING, JobState.PREPARED),
            (JobState.PASSED, JobState.RUNNING),
        ]
        for source, target in rejected:
            with self.subTest(f"{source.value}->{target.value}"):
                with self.assertRaises(JobStateError):
                    transition_run(make_run(source), target)

    def test_invalid_target_state_is_rejected(self) -> None:
        with self.assertRaises(JobStateError):
            transition_run(make_run(JobState.PREPARED), "PASSED")  # type: ignore[arg-type]

    def test_transition_fields_must_satisfy_target_invariants(self) -> None:
        # PASSED without a result would violate the record invariants.
        with self.assertRaises(JobStateError):
            transition_run(
                make_run(JobState.RUNNING),
                JobState.PASSED,
                finished_at=AWARE_3,
                duration_seconds=1.0,
            )

    def test_unknown_transition_fields_are_rejected(self) -> None:
        with self.assertRaises(JobStateError):
            transition_run(
                make_run(JobState.PREPARED),
                JobState.RUNNING,
                started_at=AWARE_2,
                nonexistent_field=1,
            )

    def test_transition_never_mutates_the_prior_record(self) -> None:
        run = make_run(JobState.PREPARED)
        before = dataclasses.replace(run)  # structural copy
        running = transition_run(
            run, JobState.RUNNING, started_at=AWARE_2, summary="running"
        )
        self.assertIsNot(running, run)
        self.assertIs(run.state, JobState.PREPARED)
        self.assertIsNone(run.started_at)
        self.assertEqual(run, before)
        self.assertIs(running.run_id, run.run_id)


if __name__ == "__main__":
    unittest.main()
