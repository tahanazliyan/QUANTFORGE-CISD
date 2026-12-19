"""The fixed production job registry (Mission WB1-M03 section 3.1).

The registry is a fixed, immutable tuple containing exactly ONE
approved definition:

===================  =====================================
job_id               ``workbench.runtime_diagnostics``
version              ``1.0.0``
title                Local Runtime Diagnostics
executor_kind        ``IN_PROCESS_DIAGNOSTICS``
callable             the accepted WB1-M02
                     ``quantforge_workbench.diagnostics``
                     ``collect_diagnostics`` — exactly once
                     per run, unchanged semantics
parameter schema     empty (no user-supplied parameters)
output type          one valid immutable ``DiagnosticsSnapshot``
network capability   false
MT5/broker cap.      false
filesystem-write     false
subprocess/shell     false
===================  =====================================

There is deliberately NO registration API, no dynamic module loading,
no user-defined callable, script path, shell text, executable path,
command string or arbitrary parameter dictionary anywhere in this
module. Adding a job requires a revised contract and code change.
"""

from __future__ import annotations

from typing import Final

from ..diagnostics import DiagnosticsSnapshot, collect_diagnostics
from .job_models import JobDefinition, JobExecutorKind, JobStateError

#: The single approved production job id (Mission WB1-M03 section 1).
RUNTIME_DIAGNOSTICS_JOB_ID: Final[str] = "workbench.runtime_diagnostics"

#: The single approved production job version.
RUNTIME_DIAGNOSTICS_JOB_VERSION: Final[str] = "1.0.0"

#: The one immutable production definition. The callable is the existing,
#: accepted M02 collector function object itself — imported once, never
#: looked up dynamically, never replaced at runtime.
RUNTIME_DIAGNOSTICS_JOB: Final[JobDefinition] = JobDefinition(
    job_id=RUNTIME_DIAGNOSTICS_JOB_ID,
    version=RUNTIME_DIAGNOSTICS_JOB_VERSION,
    title="Local Runtime Diagnostics",
    executor_kind=JobExecutorKind.IN_PROCESS_DIAGNOSTICS,
    callable=collect_diagnostics,
    output_type_name=DiagnosticsSnapshot.__name__,
    network_capability=False,
    mt5_broker_capability=False,
    filesystem_write_capability=False,
    subprocess_shell_capability=False,
)

#: The complete, immutable production registry. Exactly one entry.
PRODUCTION_JOBS: Final[tuple[JobDefinition, ...]] = (RUNTIME_DIAGNOSTICS_JOB,)


def get_production_job() -> JobDefinition:
    """The single registered production job definition."""
    return RUNTIME_DIAGNOSTICS_JOB


def get_job(job_id: str) -> JobDefinition | None:
    """Look up a fixed registered definition, or ``None``.

    Pure lookup over the immutable tuple; unknown ids return ``None``
    (the controller turns that into a BLOCKED record — never a dynamic
    load or an error string executed as code).
    """
    if not isinstance(job_id, str):
        raise JobStateError("job_id must be a string")
    for definition in PRODUCTION_JOBS:
        if definition.job_id == job_id:
            return definition
    return None
