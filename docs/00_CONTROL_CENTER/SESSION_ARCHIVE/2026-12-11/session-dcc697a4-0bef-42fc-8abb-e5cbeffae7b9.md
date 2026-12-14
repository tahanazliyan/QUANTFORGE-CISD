# Quantforge WB1-M04 plan revision 5

**Session ID:** ses_d99d4cea3ffepbEGN1L2tDGLWo
**Created:** 12/11/2026, 9:03:56 PM
**Updated:** 12/14/2026, 4:26:17 PM

---

## User

QUANTFORGE WB1-M04 — PLAN REVISION 5
ALICE FINAL TECHNICAL CORRECTION PASS

ROLE:
qf-planner — STRICT READ-ONLY.

OBJECTIVE:
Correct Revision 4 and produce a complete internally consistent Plan Revision 5.

This is not implementation authorization.

==================================================
1. STRICT READ-ONLY BOUNDARY
==================================================

No file modifications, shell, Git operations, tests, builds, migrations, application launch, subagents, MCP, plugins, Skills, network operations, or OpenCode configuration changes.

Do not enable qf-implementer.

Do not modify Mission, Owner Approval, Addendum, Handoff, source, tests, or any archive.

==================================================
2. CURRENT REPOSITORY CHECKPOINT
==================================================

Repository:
tahanazliyan/QUANTFORGE-CISD

Branch:
assistant/direct-development

Current live remote HEAD:
44fe9488b1417ec5d464ebf7aa493ba9a1a61ea5

This commit contains only the published Revision-4 Markdown archive.

Source-design parent:
575e9c406301bd8357a4ef198d1536ecf01f39b0

Main remains:
2cfe5ce1151132b0f4874fb70b87c3206d8543ca

Treat the remote anchor above as ALICE-VERIFIED.
Do not claim a fresh local Git preflight.
Local checkout identity and synchronization remain UNVERIFIED unless actual read-only evidence exists.

==================================================
3. CORRECT THE SQL error_detail CHECK — BLOCKER
==================================================

Revision 4 uses:

error_detail GLOB '[A-Za-z_][A-Za-z0-9_]*'

This is incorrect in SQLite.

GLOB '*' matches any sequence of arbitrary characters.
The pattern therefore permits arbitrary trailing content after the first two characters and also rejects a one-character identifier.

Replace it with a genuinely full-string constraint equivalent to:

error_detail = ''
OR (
  length(error_detail) BETWEEN 1 AND 256
  AND error_detail GLOB '[A-Za-z_]*'
  AND error_detail NOT GLOB '*[^A-Za-z0-9_]*'
)

Also define Python validation with:

re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]{0,255}', value)

Apply the same safe class-name validation to the audit event error_class field.

Add tests proving:
- Valid identifiers of length 1, 2 and 256 are accepted.
- Empty is accepted only where the state permits it.
- A 257-character identifier is rejected.
- A slash, space, colon, dot, newline, message, path or traceback is rejected.
- No value is silently truncated.

Never store raw exception messages.

==================================================
4. CORRECT THE EXISTING M03 DOMAIN IMPORT BOUNDARY
==================================================

Verified existing source:

src/quantforge_workbench/domain/job_registry.py

imports:

from ..diagnostics import DiagnosticsSnapshot, collect_diagnostics

Existing diagnostics.py imports PySide6.QtCore at module scope.

Therefore the claim that every existing domain module is Qt-free is false.

Do not modify job_registry.py, diagnostics.py, or any unallowlisted path.

Revise the architecture statement:

- Explicitly document domain.job_registry as a pre-existing M03 legacy exception.
- Do not claim that all domain/** files are Qt-free.
- Keep the new persistence domain contracts, including settings.py and audit_events.py, Qt-free.
- Keep every infrastructure module Qt-free and independent of diagnostics.py, UI and job_controller.
- Restrict AST boundary tests to the new persistence modules and the applicable allowed modules.
- Explicitly exclude the pre-existing unallowlisted M03 registry from the blanket no-Qt assertion, with a documented reason.

The application-level DiagnosticsSnapshot codec remains in workbench_services.py.
Infrastructure receives only primitive or Qt-free DTO/Protocol data.

==================================================
5. REMOVE APPLICATION → UI NAVIGATION DEPENDENCY
==================================================

Revision 4 permits workbench_services.py to import ui.navigation.NAV_ITEMS.

This reverses the declared dependency direction.

Do not import UI navigation from workbench_services.py or domain/settings.py.

Preferred design:

- Seven capability IDs derive from domain.capability_registry.CAPABILITIES.
- Three structural IDs are fixed literals in domain/settings.py.
- The combined fixed set is exactly ten IDs.
- A regression test compares that set to ui.navigation.NAV_ITEMS.
- The UI parity test may import both layers; production Domain/Application code must not import UI navigation.

Keep the exact ten-entry navigation unchanged.

==================================================
6. CORRECT STORAGE GATE VALIDATION SEMANTICS
==================================================

Revision 4 conflicts:

§4.4 says VALIDATION_FAILED degrades Storage.

§4.1 and the failure matrix say invalid user input is rejected before SQL and Storage remains unchanged.

Separate these cases explicitly:

A. Invalid operator input:
- Reject before opening a transaction.
- No DB write.
- No audit event.
- No storage-gate transition.
- Show a fixed field-level validation message.

B. Internal persistence invariant violation:
- Reject before SQL.
- Do not truncate or coerce.
- Treat as an internal storage/payload failure.
- Gate becomes DEGRADED.
- Subsequent writes are disabled.

C. Corrupt existing persisted data:
- Never overwrite, repair or silently substitute.
- Preserve the appropriate fail-closed startup or runtime-viewer behaviour.

Provide a complete transition table for all three cases.

Keep storage-only vocabulary:
AVAILABLE / DEGRADED / UNAVAILABLE.

Never reuse M02 HealthStatus.

==================================================
7. TIGHTEN THE INDETERMINATE STATE SHAPE
==================================================

Actual M03 paths produce:

- PREPARED failure: started NULL, duration NULL.
- PREPARED unexpected success/failure: started non-NULL, duration NULL.
- RUNNING interrupted recovery: started non-NULL, duration NULL.
- RUNNING unexpected thread termination: started non-NULL, duration may be a real non-negative duration.

They do not produce:
started NULL with duration non-NULL.

The INDETERMINATE SQL CHECK must therefore additionally enforce:

started_at_utc IS NOT NULL OR duration_seconds IS NULL

Keep all valid M03 states.

Add positive and negative DB tests for every actual INDETERMINATE shape, including the rejected impossible combination.

Do not introduce wall-clock ordering constraints.

==================================================
8. ADD STRICT VERSION AND ID CONSTRAINTS
==================================================

Settings value_version must be stored as an actual SQLite integer, not merely a value comparable with 1.

Use a constraint equivalent to:

CHECK (
  typeof(value_version) = 'integer'
  AND value_version >= 1
)

The Python decoder must also reject non-integer version values strictly.

For audit_events.entity_id:
- When entity_type='job_run', require canonical UUID format, not length 36 alone.
- Keep application entity_id exactly 'workbench'.
- Keep settings entity_id limited to the five approved keys.
- Add corresponding DB and Python tests.

Do not introduce foreign tables, new dependencies or schema versions.

==================================================
9. FIX A1 ERROR CODE COUNT
==================================================

Revision 4 states "seven fixed codes" but lists eight codes.

Enumerate the exact code set once.
Ensure all startup failure mappings use the same exact set.
Ensure the number and names agree across:
- A1 matrix,
- application error mapping,
- test plan,
- failure matrix.

No raw OS, filesystem or SQLite error details may reach the operator.

==================================================
10. COMPLETE UI MESSAGE CONTRACT
==================================================

Revision 4 says message constants are proposed but omits the literal value of START_REJECTED_MESSAGE.

Provide exact literal strings for:
- PERSISTENT_NOTICE_TEXT
- Storage unavailable/degraded warning
- START_REJECTED_MESSAGE
- Settings save failure
- Audit viewer failure
- CLOSE_STORAGE_WARNING
- Generic startup stderr message

Use fixed safe text only.

Ensure no message falsely claims a failed write was saved.

==================================================
11. DEFINE CORRUPT AUDIT PAYLOAD READ BEHAVIOUR
==================================================

Revision 4 tests malformed Audit JSON but does not fully specify the operator behaviour.

Define:
- Detection and strict parsing.
- No silent omission or repair.
- No untrusted payload rendering.
- Safe viewer failure/warning.
- Whether Storage becomes DEGRADED or UNAVAILABLE.
- Whether the application remains open.
- No write retry.
- Tests for one corrupt event among otherwise valid events.

Preserve audit immutability and the newest-200 viewer requirement.

==================================================
12. CLARIFY PRODUCTION SERVICES COMPOSITION
==================================================

The production Workbench must never start in memory-only mode because services were accidentally omitted.

Define unambiguously:

- Production app.run() always constructs persistent WorkbenchServices before QApplication/window creation.
- Any test injection seam must be explicit and separate from the production default.
- Direct memory-only construction of MainWindow/JobController remains permissible only for existing isolated tests.
- A failed production database startup returns nonzero before showing any window.
- No persistent failure can silently fall back to memory-only mode.

Preserve the exact active-run close guard and A6 behaviour.

==================================================
13. EXACT PATH AND TRACEABILITY MATRIX
==================================================

Reprint the full repository-relative paths for all 26 paths.

Do not use ambiguous package-relative paths.

Exactly:
20 CREATE
6 MODIFY

For each path retain:
operation, responsibilities, public API, dependencies, ACs, tests and invariants.

Reproduce all 22 AC rows with unchanged identifiers, scope and acceptance meaning.

No 27th path.

No edits to:
diagnostics.py,
domain/job_models.py,
domain/job_registry.py,
domain/capability_registry.py,
ui/navigation.py,
test_job_center_page.py,
pyproject.toml,
or any other unallowlisted file.

==================================================
14. CI DEBT — SEPARATE
==================================================

Latest archive commit:
44fe9488b1417ec5d464ebf7aa493ba9a1a61ea5

Latest Repository Quality run:
48830473555
Run number 209
COMPLETED / FAILURE

The 9 missing relative links all originate from:
session-77b59800-e549-4bc9-bd67-2f1313acdd69.md

The new Revision-4 archive was not listed as a source of broken links.

Do not edit the earlier public archive.
Do not expand M04.
Do not claim CI PASS.

Record this as separate Owner-authorized repository-quality debt.
It remains a post-integration completion blocker until separately resolved.

==================================================
15. FINAL CONSISTENCY REVIEW
==================================================

Reconcile all of the following before final output:

- Six M03 states and exact legal transitions.
- Four job.finished transition pairs.
- All eight event payload schemas.
- All atomic transaction sequences.
- Settings versioned JSON and A2.
- PREPARED commit-before-worker ordering.
- Global write gate and every failure class.
- Startup recovery and corrupt-data behaviour.
- Domain/Application/Infrastructure/UI dependency direction.
- Exact schema v1 and object inventory.
- All 22 ACs.
- Exact 26 paths.
- All stop conditions.
- Exact operator messages.

Explicitly distinguish:
VERIFIED / HISTORICAL / UNVERIFIED / BLOCKED / PLANNED / NOT EXECUTED / NOT APPROVED.

No tests, migration, GUI run or implementation is to be executed.

==================================================
16. REQUIRED FINAL OUTPUT
==================================================

Produce the complete revised plan, not merely a changelog.

Include all 22 ACs, all 26 paths, schema, transaction matrix, tests, failures, stop conditions and evidence labels.

Final statement must be exactly:

READ-ONLY PLAN REVISION 5 COMPLETE — AWAITING ALICE REVIEW.

Implementation authorization must remain NOT APPROVED.
qf-implementer must remain NOT ENABLED.

END OF INSTRUCTIONS. 

---

## Assistant

_Thinking:_

The user wants me to produce Plan Revision 5. This is a read-only planning task. I should inspect the repository to ground the plan in actual evidence — at minimum the referenced files: domain/job_registry.py, diagnostics.py, ui/navigation.py, capability_registry.py, workbench_services.py, and prior Revision 4 archive to correct it.

Let me start by exploring the repository structure and reading the relevant files.

Let me look at the control center docs and the prior plan revision 4 archive.

I must not claim local git preflight. But I can read files.

Let's start with globs to find the relevant paths.

I'll inspect the repository to ground Revision 5 in actual source evidence before producing the revised plan.

**Tool: glob**

**Input:**
```json
{
  "pattern": "**/*M04*"
}
```

C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QF-WB1-M04-EXECUTION-ADDENDUM-001.md

**Tool: glob**

**Input:**
```json
{
  "pattern": "src/quantforge_workbench/**/*.py"
}
```

C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\__main__.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\__init__.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\ui\__init__.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\ui\pages\__init__.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\ui\pages\system_status_page.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\ui\pages\module_placeholder_page.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\ui\pages\job_center_page.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\ui\pages\dashboard_page.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\ui\navigation.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\ui\main_window.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\job_controller.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\app.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\diagnostics.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\domain\capability_registry.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\domain\job_registry.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\domain\job_models.py
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\domain\__init__.py

---

## Assistant

_Thinking:_

Let me read the key source files: job_registry.py, diagnostics.py, ui/navigation.py, capability_registry.py, job_models.py, and the M04 execution addendum.

Also I need to find Revision 4 archive. Let's find it.

**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\src\\quantforge_workbench\\domain\\job_registry.py"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\domain\job_registry.py, lines 1-79
1: """The fixed production job registry (Mission WB1-M03 section 3.1).
2: 
3: The registry is a fixed, immutable tuple containing exactly ONE
4: approved definition:
5: 
6: ===================  =====================================
7: job_id               ``workbench.runtime_diagnostics``
8: version              ``1.0.0``
9: title                Local Runtime Diagnostics
10: executor_kind        ``IN_PROCESS_DIAGNOSTICS``
11: callable             the accepted WB1-M02
12:                      ``quantforge_workbench.diagnostics``
13:                      ``collect_diagnostics`` — exactly once
14:                      per run, unchanged semantics
15: parameter schema     empty (no user-supplied parameters)
16: output type          one valid immutable ``DiagnosticsSnapshot``
17: network capability   false
18: MT5/broker cap.      false
19: filesystem-write     false
20: subprocess/shell     false
21: ===================  =====================================
22: 
23: There is deliberately NO registration API, no dynamic module loading,
24: no user-defined callable, script path, shell text, executable path,
25: command string or arbitrary parameter dictionary anywhere in this
26: module. Adding a job requires a revised contract and code change.
27: """
28: 
29: from __future__ import annotations
30: 
31: from typing import Final
32: 
33: from ..diagnostics import DiagnosticsSnapshot, collect_diagnostics
34: from .job_models import JobDefinition, JobExecutorKind, JobStateError
35: 
36: #: The single approved production job id (Mission WB1-M03 section 1).
37: RUNTIME_DIAGNOSTICS_JOB_ID: Final[str] = "workbench.runtime_diagnostics"
38: 
39: #: The single approved production job version.
40: RUNTIME_DIAGNOSTICS_JOB_VERSION: Final[str] = "1.0.0"
41: 
42: #: The one immutable production definition. The callable is the existing,
43: #: accepted M02 collector function object itself — imported once, never
44: #: looked up dynamically, never replaced at runtime.
45: RUNTIME_DIAGNOSTICS_JOB: Final[JobDefinition] = JobDefinition(
46:     job_id=RUNTIME_DIAGNOSTICS_JOB_ID,
47:     version=RUNTIME_DIAGNOSTICS_JOB_VERSION,
48:     title="Local Runtime Diagnostics",
49:     executor_kind=JobExecutorKind.IN_PROCESS_DIAGNOSTICS,
50:     callable=collect_diagnostics,
51:     output_type_name=DiagnosticsSnapshot.__name__,
52:     network_capability=False,
53:     mt5_broker_capability=False,
54:     filesystem_write_capability=False,
55:     subprocess_shell_capability=False,
56: )
57: 
58: #: The complete, immutable production registry. Exactly one entry.
59: PRODUCTION_JOBS: Final[tuple[JobDefinition, ...]] = (RUNTIME_DIAGNOSTICS_JOB,)
60: 
61: 
62: def get_production_job() -> JobDefinition:
63:     """The single registered production job definition."""
64:     return RUNTIME_DIAGNOSTICS_JOB
65: 
66: 
67: def get_job(job_id: str) -> JobDefinition | None:
68:     """Look up a fixed registered definition, or ``None``.
69: 
70:     Pure lookup over the immutable tuple; unknown ids return ``None``
71:     (the controller turns that into a BLOCKED record — never a dynamic
72:     load or an error string executed as code).
73:     """
74:     if not isinstance(job_id, str):
75:         raise JobStateError("job_id must be a string")
76:     for definition in PRODUCTION_JOBS:
77:         if definition.job_id == job_id:
78:             return definition
79:     return None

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

Now read capability_registry.py, diagnostics.py (top imports), job_models.py, app.py, job_controller.py, workbench_services? There is no workbench_services.py in the glob list. Let me check. The glob listed: __main__.py, __init__.py, ui/*, job_controller.py, app.py, diagnostics.py, domain/*. No workbench_services.py. Hmm — the plan mentions "The application-level DiagnosticsSnapshot codec remains in workbench_services.py". Maybe it's a planned CREATE file. Let me check tests and docs.

Let me look at the M04 addendum which likely contains the 26-path allowlist and the plan reference.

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

**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\src\\quantforge_workbench\\domain\\capability_registry.py"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\domain\capability_registry.py, lines 1-181
1: """Typed, immutable capability registry — the single source of truth.
2: 
3: This module defines the seven QUANTFORGE Workbench capability domains
4: (Mission WB1-M01 section 2.2) and their initial implementation statuses
5: exactly once, as a tuple of frozen dataclasses. The navigation sidebar, the
6: Dashboard status cards and the capability placeholder pages all derive their
7: labels and statuses from ``CAPABILITIES``; no other module may declare a
8: competing definition.
9: 
10: The registry is intentionally minimal for this mission: every capability
11: starts at :attr:`CapabilityStatus.NOT_IMPLEMENTED`. Later missions flip a
12: status only together with implementation evidence; nothing here implies a
13: connected service, a running job or live data.
14: """
15: 
16: from __future__ import annotations
17: 
18: from dataclasses import dataclass
19: from enum import Enum
20: from typing import Final
21: 
22: _NOT_IMPLEMENTED_REASON: Final[str] = (
23:     "This capability domain is not implemented in the WB1-M01 foundation "
24:     "shell. It will be delivered by a later mission together with its own "
25:     "acceptance evidence. No operation of this domain is available in the "
26:     "running application."
27: )
28: 
29: 
30: class CapabilityStatus(Enum):
31:     """Implementation status of a capability domain.
32: 
33:     Only ``NOT_IMPLEMENTED`` exists in this mission. Statuses are extended
34:     by later missions; they are never changed silently.
35:     """
36: 
37:     NOT_IMPLEMENTED = "NOT_IMPLEMENTED"
38: 
39:     @property
40:     def display(self) -> str:
41:         """Operator-visible status text (Mission WB1-M01 section 2.2)."""
42:         return self.value.replace("_", " ")
43: 
44: 
45: @dataclass(frozen=True)
46: class Capability:
47:     """One Workbench capability domain.
48: 
49:     Instances are immutable; the registry tuple is fixed at import time.
50:     """
51: 
52:     capability_id: str
53:     title: str
54:     status: CapabilityStatus
55:     summary: str
56:     not_implemented_reason: str
57: 
58: 
59: CAPABILITIES: Final[tuple[Capability, ...]] = (
60:     Capability(
61:         capability_id="engineering_repository_management",
62:         title="Engineering & Repository Management",
63:         status=CapabilityStatus.NOT_IMPLEMENTED,
64:         summary=(
65:             "Approved local working copies, repository profiles, canonical "
66:             "source identity and controlled integration of reviewed changes."
67:         ),
68:         not_implemented_reason=(
69:             _NOT_IMPLEMENTED_REASON
70:             + " No Git or repository operation exists in this build."
71:         ),
72:     ),
73:     Capability(
74:         capability_id="product_intake_warehouse",
75:         title="Product Intake & Warehouse",
76:         status=CapabilityStatus.NOT_IMPLEMENTED,
77:         summary=(
78:             "Registration and qualification of incoming product files, "
79:             "datasets and tools, with immutable originals and provenance "
80:             "records."
81:         ),
82:         not_implemented_reason=(
83:             _NOT_IMPLEMENTED_REASON
84:             + " No product intake, file qualification or warehouse storage "
85:             "exists in this build."
86:         ),
87:     ),
88:     Capability(
89:         capability_id="quantitative_research",
90:         title="Quantitative Research",
91:         status=CapabilityStatus.NOT_IMPLEMENTED,
92:         summary=(
93:             "Qualified market-data inputs, instrument registry, "
94:             "deterministic experiments and reproducible research runs."
95:         ),
96:         not_implemented_reason=(
97:             _NOT_IMPLEMENTED_REASON
98:             + " No market-data connection, experiment runner or backtest "
99:             "engine is present in this build."
100:         ),
101:     ),
102:     Capability(
103:         capability_id="strategy_development_validation",
104:         title="Strategy Development & Validation",
105:         status=CapabilityStatus.NOT_IMPLEMENTED,
106:         summary=(
107:             "Versioned strategy requirements, specifications, invariants "
108:             "and independent validation evidence."
109:         ),
110:         not_implemented_reason=(
111:             _NOT_IMPLEMENTED_REASON
112:             + " No strategy engine, reference fixtures or validation "
113:             "pipeline is present in this build."
114:         ),
115:     ),
116:     Capability(
117:         capability_id="mt5_operations",
118:         title="MT5 Operations",
119:         status=CapabilityStatus.NOT_IMPLEMENTED,
120:         summary=(
121:             "Bounded, replaceable MetaTrader 5 adapter access under "
122:             "explicit owner-gated operating modes."
123:         ),
124:         not_implemented_reason=(
125:             _NOT_IMPLEMENTED_REASON
126:             + " No MetaTrader 5 terminal connection, broker adapter, "
127:             "signal, order or account access exists in this build."
128:         ),
129:     ),
130:     Capability(
131:         capability_id="evidence_audit_journal",
132:         title="Evidence, Audit & Journal",
133:         status=CapabilityStatus.NOT_IMPLEMENTED,
134:         summary=(
135:             "Reproducible run manifests, logs, data lineage and the "
136:             "trade and decision journal."
137:         ),
138:         not_implemented_reason=(
139:             _NOT_IMPLEMENTED_REASON
140:             + " No evidence store, audit log or journal persistence exists "
141:             "in this build."
142:         ),
143:     ),
144:     Capability(
145:         capability_id="arena_workspace_artifact_exchange",
146:         title="Arena Workspace & Artifact Exchange",
147:         status=CapabilityStatus.NOT_IMPLEMENTED,
148:         summary=(
149:             "Bounded mission dispatch and validated, quarantined exchange "
150:             "of Arena work packages."
151:         ),
152:         not_implemented_reason=(
153:             _NOT_IMPLEMENTED_REASON
154:             + " No package importer, quarantine or artifact-exchange "
155:             "pipeline exists in this build; packages such as the one "
156:             "containing this code are delivered outside the application."
157:         ),
158:     ),
159: )
160: 
161: 
162: def capabilities() -> tuple[Capability, ...]:
163:     """Return the full capability registry as an immutable tuple."""
164:     return CAPABILITIES
165: 
166: 
167: def capability_ids() -> tuple[str, ...]:
168:     """Return the capability identifiers in registry order."""
169:     return tuple(capability.capability_id for capability in CAPABILITIES)
170: 
171: 
172: def get_capability(capability_id: str) -> Capability:
173:     """Return the capability carrying ``capability_id``.
174: 
175:     Raises:
176:         KeyError: if no capability carries the given identifier.
177:     """
178:     for capability in CAPABILITIES:
179:         if capability.capability_id == capability_id:
180:             return capability
181:     raise KeyError(f"Unknown capability id: {capability_id!r}")

---

## Assistant

_Thinking:_

Now let me find the Revision 4 plan archive. Search docs for "Revision 4" or plan.

**Tool: glob**

**Input:**
```json
{
  "pattern": "**/*PLAN*"
}
```

C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\09_LOCAL_CONTROL_CENTER\LOC-1_IMPLEMENTATION_PLAN.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_SIX_STAGE_BUILD_PLAN_FA.md

**Tool: glob**

**Input:**
```json
{
  "pattern": "**/session-*.md"
}
```

C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-77b59800-e549-4bc9-bd67-2f1313acdd69.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-5858aa06-0169-49d5-9103-44b83cc28a00.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-29788f6a-2f8b-4b26-a6de-5e34e6fc4986.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-1627df88-35d1-40b7-88ae-8db7b5aa6880.md

---

## Assistant

_Thinking:_

The Revision 4 archive may be elsewhere. Let's search for "Revision 5" or "qf-planner" docs. Let me list docs/00_CONTROL_CENTER.

**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER"
}
```

Read directory C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER, entries 1-36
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

---

## Assistant

_Thinking:_

The Revision 4 archive is likely in SESSION_ARCHIVE. Let's list it.

**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER\\SESSION_ARCHIVE"
}
```

Read directory C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE, entries 1-1
2026-12-11\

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

Good. Now I have the Mission with the 26-path allowlist and 22 ACs. I need to inspect supporting sources: app.py, job_controller.py, job_models.py, diagnostics.py, main_window.py, job_center_page.py, tests dir, and the session archive (Revision 4 plan). Let me look at the session archive files to see if Revision 4 plan is there. The CI debt mentions session-77b59800. Let's list the archive directory and read the largest relevant.

Also need to check owner approval record and handoff.

Let me read app.py, job_models.py, diagnostics.py header, job_controller.py.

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

Now job_controller.py (to understand transitions, history, error_detail, signals).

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

Now I need Revision 4 plan content. It may be in the session archive. Let's check the archive files for the plan, or maybe the plan is published as a new file not yet locally present (current local HEAD may be older). The user says current live remote HEAD 44fe948... contains the Revision-4 Markdown archive. Local checkout may not include it. Let me check for any file that looks like planner revision. Search docs for "REVISION 4".

**Tool: glob**

**Input:**
```json
{
  "pattern": "**/*{REVISION,Revision,revision}*"
}
```

No files found

**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER\\SESSION_ARCHIVE\\2026-12-11"
}
```

Read directory C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11, entries 1-4
session-1627df88-35d1-40b7-88ae-8db7b5aa6880.md
session-29788f6a-2f8b-4b26-a6de-5e34e6fc4986.md
session-5858aa06-0169-49d5-9103-44b83cc28a00.md
session-77b59800-e549-4bc9-bd67-2f1313acdd69.md

---

## Assistant

_Thinking:_

The Revision 4 plan likely is one of these session archives. Let me read the largest one—session-77b59800 is mentioned as the source of broken links (an earlier archive). Let me check sizes by reading heads. I'll read the first ~40 lines of each to identify.

**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER\\SESSION_ARCHIVE\\2026-12-11\\session-1627df88-35d1-40b7-88ae-8db7b5aa6880.md",
  "limit": 40
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-1627df88-35d1-40b7-88ae-8db7b5aa6880.md, lines 1-40
1: # QF-WB1-M04 plan revision 3
2: 
3: **Session ID:** ses_d9ba22458ffe30HxwHjhGq97po
4: **Created:** 12/11/2026, 12:40:02 PM
5: **Updated:** 12/11/2026, 12:49:08 PM
6: 
7: ---
8: 
9: ## User
10: 
11: QF-WB1-M04 — PLAN REVISION 3
12: STRICT READ-ONLY — CANONICAL EVIDENCE RECONCILIATION
13: 
14: Role: qf-planner
15: Mode: STRICT READ-ONLY
16: 
17: CURRENT CANONICAL BASELINE:
18: Development branch expected HEAD:
19: 0db53c864ef445d3ec8fdc4beefd7ff71e13cf18
20: 
21: Read the CURRENT local canonical files and verify their
22: document versions before planning.
23: 
24: Mandatory sources:
25: 1. Mission QF-WB1-M04-001 v0.1.0
26: 2. Owner Approval Record QF-WB1-M04-AUTH-001 v1.2.0
27: 3. Execution Addendum QF-WB1-M04-EXEC-ADD-001 v1.0.2
28: 4. Current Session Handoff v1.91.0, especially §96.3 and §96.4
29: 5. First Planner session archive
30: 6. Second Planner revision archive
31: 7. Existing M03 domain models, controller, worker,
32:    diagnostics, app, main window, navigation and tests.
33: 
34: IMPORTANT:
35: The previous Planner revision incorrectly read stale local
36: documents: Handoff v1.90.0 and Addendum v1.0.1.
37: 
38: Do NOT repeat that error.
39: 
40: If any mandatory current document is missing, has a different
[Output truncated. Continue reading with offset: 41]

**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER\\SESSION_ARCHIVE\\2026-12-11\\session-29788f6a-2f8b-4b26-a6de-5e34e6fc4986.md",
  "limit": 40
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-29788f6a-2f8b-4b26-a6de-5e34e6fc4986.md, lines 1-40
1: # WB1-M04 plan revision 4
2: 
3: **Session ID:** ses_d9a13bdb7ffexnQARFc7JpKp2b
4: **Created:** 12/11/2026, 7:55:12 PM
5: **Updated:** 12/11/2026, 8:09:00 PM
6: 
7: ---
8: 
9: ## User
10: 
11: QUANTFORGE WB1-M04 — PLAN REVISION 4
12: ALICE-DIRECTED TECHNICAL CORRECTION PASS
13: 
14: ROLE:
15: You are qf-planner, operating STRICT READ-ONLY.
16: 
17: OBJECTIVE:
18: Produce the complete WB1-M04 implementation plan Revision 4, correcting Revision 3 based on the canonical Mission, Owner Approval Record, Execution Addendum, Alice's review findings, and the current M03 source.
19: 
20: This is planning only. It is NOT implementation authorization.
21: 
22: ==================================================
23: 0. ABSOLUTE EXECUTION BOUNDARIES
24: ==================================================
25: 
26: You MUST remain strictly read-only.
27: 
28: PROHIBITED:
29: - Any file create, edit, rename, delete, or move.
30: - Any source or test modification.
31: - Shell or terminal commands.
32: - Git operations, including status, fetch, checkout, commit, push, or ref changes.
33: - Database creation, migration, or modification.
34: - Test execution, builds, or application launch.
35: - Agent delegation or subagent invocation.
36: - MCP, plugins, Skills, network operations, or external integrations.
37: - Changes to opencode.jsonc or any .opencode agent configuration.
38: - Any change to Mission, Owner Approval, Addendum, Handoff, or archived transcripts.
39: 
40: Do not enable qf-implementer.
[Output truncated. Continue reading with offset: 41]

**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER\\SESSION_ARCHIVE\\2026-12-11\\session-5858aa06-0169-49d5-9103-44b83cc28a00.md",
  "limit": 40
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-5858aa06-0169-49d5-9103-44b83cc28a00.md, lines 1-40
1: # QF-WB1-M04 implementation plan
2: 
3: **Session ID:** ses_d9c2ec46effeDAzaYqq5QLYRxK
4: **Created:** 12/11/2026, 10:06:26 AM
5: **Updated:** 12/11/2026, 10:23:55 AM
6: 
7: ---
8: 
9: ## User
10: 
11: QF-WB1-M04 — READ-ONLY PLANNING TASK
12: 
13: Role: qf-planner
14: Mode: STRICT READ-ONLY
15: 
16: Prepare a complete, bounded implementation plan for the
17: Owner-approved WB1-M04 Mission v0.1.0.
18: 
19: Read and follow:
20: 1. Mission Brief QF-WB1-M04-001 v0.1.0.
21: 2. Execution Addendum QF-WB1-M04-EXEC-ADD-001 v1.0.1.
22: 3. Owner Approval Record QF-WB1-M04-AUTH-001 v1.2.0.
23: 4. Current System Architecture and Workbench Charter.
24: 5. Existing M01/M02/M03 source, tests and interfaces.
25: 6. Current pyproject.toml and approved dependency constraints.
26: 
27: Requirements:
28: - Map all 22 acceptance criteria to implementation files and tests.
29: - Respect the exact 26-path allowlist: 20 CREATE and 6 MODIFY.
30: - Preserve all M03 Job lifecycle and terminal-state semantics.
31: - Keep SQLite ownership on the GUI/application thread.
32: - Keep workers free of database, repository, service and UI references.
33: - Use only Python standard-library sqlite3; introduce no dependency.
34: - Follow the approved migration, settings, audit, recovery and fail-closed contracts.
35: - Identify test coverage, execution order, dependencies between steps,
36:   risks, unresolved questions and explicit STOP conditions.
37: - Do not propose changes to files outside the 26-path allowlist.
38: - Do not silently expand schema, interfaces, product capabilities or scope.
39: 
40: STRICT PROHIBITIONS:
[Output truncated. Continue reading with offset: 41]

**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER\\SESSION_ARCHIVE\\2026-12-11\\session-77b59800-e549-4bc9-bd67-2f1313acdd69.md",
  "limit": 40
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-77b59800-e549-4bc9-bd67-2f1313acdd69.md, lines 1-40
1: # QF-WB1-M04 plan revision
2: 
3: **Session ID:** ses_d9bdc9a84ffeVRa2pr4C1aVI2L
4: **Created:** 12/11/2026, 11:36:11 AM
5: **Updated:** 12/11/2026, 11:48:05 AM
6: 
7: ---
8: 
9: ## User
10: 
11: QF-WB1-M04 — PLAN REVISION ONLY
12: Role: qf-planner
13: Mode: STRICT READ-ONLY
14: 
15: Read:
16: - Mission QF-WB1-M04-001 v0.1.0
17: - Execution Addendum v1.0.2
18: - Owner Approval Record v1.2.0
19: - Current Session Handoff §96
20: - Published previous Planner session archive
21: - Existing M03 source and tests
22: 
23: Revise the existing implementation plan based on Alice's
24: independent technical review.
25: 
26: Mandatory corrections:
27: 
28: 1. Fix the SQL constant validator:
29:    - Support uppercase JobState values.
30:    - Reject quotes, whitespace, semicolons and unsafe characters.
31:    - Add positive and negative test specifications for every fixed list.
32: 
33: 2. Reconcile every schema CHECK against the exact M03 JobRun
34:    model and all current transition call-sites.
35:    - Verify all six states.
36:    - Verify safe error class bounds.
37:    - Never silently truncate error data.
38:    - Treat schema v1 as frozen before the first migration.
39: 
40: 3. Correct the initial PREPARED persistence failure:
[Output truncated. Continue reading with offset: 41]

---

## Assistant

_Thinking:_

Revision 4 archive is session-29788f6a. I should read the assistant's output (the full plan Revision 4) from that file to correct it. It might be long. Let me check length.

**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER\\SESSION_ARCHIVE\\2026-12-11\\session-29788f6a-2f8b-4b26-a6de-5e34e6fc4986.md",
  "offset": 40,
  "limit": 260
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-29788f6a-2f8b-4b26-a6de-5e34e6fc4986.md, lines 40-299
40: Do not enable qf-implementer.
41: Do not request additional tools or permissions.
42: 
43: If any source, specification, or workspace evidence is unavailable, state that precisely. Never reconstruct missing source facts from assumptions.
44: 
45: Final output must be a complete read-only plan and an explicit evidence/disposition table.
46: 
47: ==================================================
48: 1. CANONICAL SOURCE MATRIX — READ FIRST
49: ==================================================
50: 
51: Read these files from the current workspace:
52: 
53: A. Mission:
54: docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md
55: 
56: B. Owner Approval Record:
57: docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_OWNER_APPROVAL_FA.md
58: 
59: C. Execution Addendum:
60: docs/00_CONTROL_CENTER/QF-WB1-M04-EXECUTION-ADDENDUM-001.md
61: 
62: D. Current Session Handoff:
63: docs/00_CONTROL_CENTER/QUANTFORGE_CISD_CURRENT_SESSION_HANDOFF_FA.md
64: 
65: Read Handoff §§96.3, 96.4, and 96.5 in full.
66: 
67: Important:
68: Handoff §96.5 contains an older historical HEAD checkpoint. Do not reuse its old HEAD as the current branch pin.
69: 
70: E. All previous planning records:
71: 
72: 1. docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-11/session-5858aa06-0169-49d5-9103-44b83cc28a00.md
73: 
74: 2. docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-11/session-77b59800-e549-4bc9-bd67-2f1313acdd69.md
75: 
76: 3. docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-11/session-1627df88-35d1-40b7-88ae-8db7b5aa6880.md
77: 
78: Read the complete final plan in Revision 3, not just its evidence summary.
79: 
80: F. Current M03 implementation:
81: 
82: - src/quantforge_workbench/job_controller.py
83: - src/quantforge_workbench/domain/job_models.py
84: - src/quantforge_workbench/diagnostics.py
85: - src/quantforge_workbench/ui/navigation.py
86: - src/quantforge_workbench/ui/pages/job_center_page.py
87: - src/quantforge_workbench/app.py
88: - src/quantforge_workbench/ui/main_window.py
89: 
90: Also inspect the existing relevant tests, especially:
91: 
92: - tests/workbench/test_job_controller.py
93: - tests/workbench/test_job_center_page.py
94: - tests/workbench/test_ui_smoke.py
95: 
96: The existing test_job_center_page.py is outside the allowlist. It must remain unchanged.
97: 
98: Verify exact source paths before relying on any path cited in Revision 3. Do not assume a source file exists because Revision 3 mentions it.
99: 
100: ==================================================
101: 2. CURRENT BRANCH CHECKPOINT — CORRECT REVISION 3
102: ==================================================
103: 
104: Alice has independently verified the live public GitHub branch:
105: 
106: Repository:
107: tahanazliyan/QUANTFORGE-CISD
108: 
109: Branch:
110: assistant/direct-development
111: 
112: Current live remote HEAD:
113: 575e9c406301bd8357a4ef198d1536ecf01f39b0
114: 
115: Current main:
116: 2cfe5ce1151132b0f4874fb70b87c3206d8543ca
117: 
118: This is the current remote planning anchor.
119: 
120: Revision 3 incorrectly used:
121: 0db53c864ef445d3ec8fdc4beefd7ff71e13cf18
122: 
123: That older value MUST NOT be reused as the current remote HEAD.
124: 
125: Do not claim that you independently verified Git HEAD or local synchronization unless your read-only access actually provides that evidence.
126: 
127: If local workspace identity or synchronization cannot be established without prohibited Git/Shell operations:
128: - Record remote HEAD as ALICE-VERIFIED.
129: - Record local HEAD as UNVERIFIED.
130: - Do not invent a local HEAD.
131: - Do not stop preparation of the technical plan solely because the planner lacks Git authority.
132: 
133: The current development branch was observed as protected=false through the GitHub branch API. Do not claim that server-side branch protection is enforced.
134: 
135: ==================================================
136: 3. SEPARATE CI DEBT — DO NOT EXPAND M04
137: ==================================================
138: 
139: The push workflow for the Revision 3 archive commit:
140: 
141: Commit:
142: 575e9c406301bd8357a4ef198d1536ecf01f39b0
143: 
144: Workflow Run ID:
145: 48808147140
146: 
147: Run number:
148: 207
149: 
150: Result:
151: COMPLETED / FAILURE
152: 
153: The known reported failure concerns nine broken relative links in the earlier Revision 2 public session archive:
154: 
155: session-77b59800-e549-4bc9-bd67-2f1313acdd69.md
156: 
157: Do not rewrite, delete, normalize, or otherwise alter the historical archive as part of this Mission plan.
158: 
159: Do not expand the M04 allowlist to fix this unrelated documentation/CI issue.
160: 
161: Record this as a separate repository-quality debt and explain its possible impact on future exact-SHA CI acceptance.
162: 
163: Do not claim the current CI is PASS.
164: 
165: ==================================================
166: 4. MANDATORY CORRECTIONS TO REVISION 3
167: ==================================================
168: 
169: 4.1 SETTINGS STORAGE CONTRACT — CRITICAL
170: 
171: Mission v0.1.0 §3.2 describes the settings table as storing versioned JSON values.
172: 
173: Revision 3 instead proposes typed storage columns:
174: value_kind, value_bool, value_int, value_text.
175: 
176: This is a material specification reconciliation issue.
177: 
178: You MUST:
179: 
180: 1. Quote and reconcile the exact Mission requirement.
181: 2. Determine whether Revision 3's typed-column representation preserves or changes the approved versioned-JSON value contract.
182: 3. Do not silently substitute a new persistence representation.
183: 4. Design the settings storage and codec so the approved versioned JSON contract is preserved.
184: 5. If you believe typed columns are necessary and incompatible with the Mission, STOP and describe the exact contract deviation and the required Owner-approved Mission revision. Do not authorize yourself to make that change.
185: 
186: The plan should explicitly define a safe JSON value representation and version field, while retaining fixed keys and strongly typed validation.
187: 
188: Use Python standard-library JSON only.
189: Do not introduce a third-party dependency.
190: Do not depend on SQLite json_valid() or another optional SQLite JSON function.
191: 
192: A2 semantics must be exact:
193: 
194: - A genuinely missing setting key may use its code-defined default.
195: - A malformed JSON value must fail closed.
196: - An unsupported value/schema version must fail closed.
197: - A wrong JSON type must fail closed.
198: - Invalid ranges or enum values must fail closed.
199: - Invalid existing records must NEVER be silently replaced with defaults.
200: - Never overwrite corrupted data automatically.
201: 
202: Test strict parsing and type behavior, including the Python bool-versus-int distinction.
203: 
204: Explain how defaults, fresh database migration/seeding, missing rows, and invalid existing rows interact without ambiguity.
205: 
206: 4.2 EXACT job.finished TRANSITION PAIRS — CRITICAL
207: 
208: Revision 3 lists permitted source and destination values independently:
209: 
210: from ∈ {PREPARED, RUNNING}
211: to ∈ {PASSED, FAILED, INDETERMINATE}
212: 
213: That is insufficient validation.
214: 
215: Use the actual M03 transition matrix.
216: 
217: The only allowed job.finished transition pairs are:
218: 
219: - PREPARED → INDETERMINATE
220: - RUNNING → PASSED
221: - RUNNING → FAILED
222: - RUNNING → INDETERMINATE
223: 
224: Explicitly reject:
225: 
226: - PREPARED → PASSED
227: - PREPARED → FAILED
228: - Any other invalid source/destination combination.
229: 
230: The event builder must validate the exact pair, not merely membership in two independent sets.
231: 
232: Add positive and negative tests for every combination.
233: 
234: Keep job.started restricted to PREPARED → RUNNING.
235: 
236: Keep job.recovered_indeterminate distinct from job.finished.
237: 
238: 4.3 PREPARED FAILURE — PRESERVE THE CORRECTION
239: 
240: The initial PREPARED row and job.prepared event must commit atomically BEFORE worker launch.
241: 
242: On PREPARED persistence failure:
243: 
244: - No database run row.
245: - No in-memory history row falsely representing a persisted run.
246: - No worker launch.
247: - No collector invocation.
248: - No INDETERMINATE label.
249: - No memory-only execution fallback.
250: - A safe start-rejection result and truthful inline operator message.
251: - Storage becomes DEGRADED and subsequent state-changing writes are gated.
252: 
253: Define the exact sequence relative to:
254: - history append,
255: - persistence state,
256: - _active_run_id,
257: - _launch_worker.
258: 
259: Do not retain Revision 3 ambiguity here.
260: 
261: 4.4 STORAGE FAILURE GATE — MAKE GLOBAL AND EXPLICIT
262: 
263: Define one storage-write gate with storage-only vocabulary:
264: 
265: AVAILABLE / DEGRADED / UNAVAILABLE
266: 
267: Do not reuse or alter M02 HealthStatus.
268: 
269: Specify the state transition after failures in:
270: - PREPARED persistence,
271: - job.started persistence,
272: - job.finished persistence,
273: - BLOCKED persistence,
274: - settings plus audit persistence,
275: - application.started,
276: - application.closed,
277: - other audit writes.
278: 
279: After an operational write failure:
280: - Storage must become DEGRADED.
281: - Subsequent state-changing storage operations must be disabled.
282: - No automatic retry or same-session upgrade to SAVED.
283: - No false success indication.
284: - Actual in-memory job outcome must remain truthful.
285: - Reads may be retained only where explicitly safe and defined.
286: 
287: Explain the close-time exception:
288: - A6 requires normal close to proceed after a safe warning.
289: - application.closed is written only while the storage gate still permits it.
290: - A failed close-time settings write must not be followed by a misleading successful audit event.
291: 
292: 4.5 M03 STATE SHAPE AND TIMESTAMP RECONCILIATION
293: 
294: Re-verify all six actual JobState shapes against the source, not against Revision 3 alone:
295: 
296: PREPARED
297: RUNNING
298: PASSED
299: FAILED
[Output truncated. Continue reading with offset: 300]

---

## Assistant

_Thinking:_

The file contains the user prompt for Rev 4 and then presumably assistant output (Revision 4 plan). I need to see the assistant's output to correct specific errors (like A1 error codes list, message constants). Let me continue reading; the assistant's plan is later. Let's find where "## Assistant" begins. Search via reading chunks. The file might be long. Let me read 300-700.

**Tool: read**

**Input:**
```json
{
  "limit": 400,
  "offset": 300,
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER\\SESSION_ARCHIVE\\2026-12-11\\session-29788f6a-2f8b-4b26-a6de-5e34e6fc4986.md"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-29788f6a-2f8b-4b26-a6de-5e34e6fc4986.md, lines 300-699
300: BLOCKED
301: INDETERMINATE
302: 
303: Preserve:
304: - Exact legal transition matrix.
305: - Terminal finality.
306: - BLOCKED as INSERT-only.
307: - RUNNING duration remains NULL until terminal handling.
308: - INDETERMINATE permits the real M03 variants.
309: - No fabricated results.
310: - No invalid duration constraints.
311: - No wall-clock ordering CHECK that rejects a valid real M03 record.
312: - Safe exception class only; never raw exception text.
313: - Never truncate error_detail or other persisted values.
314: 
315: Every DDL CHECK must be demonstrably compatible with real M03 constructors and transitions.
316: 
317: 4.6 RECOVERY
318: 
319: Verify PREPARED and RUNNING recovery against actual M03 models and Mission §3.4.
320: 
321: A previously COMMITTED PREPARED/RUNNING row left by process termination is eligible for recovery.
322: 
323: A PREPARED transaction that never committed is not a persisted run and must never be labelled INDETERMINATE.
324: 
325: Define:
326: - candidate selection,
327: - guarded updates,
328: - recovery event construction,
329: - transaction boundary,
330: - full rollback behavior,
331: - startup abort behavior on failure,
332: - no auto-retry/resume/run.
333: 
334: A recovery failure must abort startup before the main window is displayed.
335: 
336: 4.7 A3 BLOCKED EVENTS
337: 
338: Persist existing M03 BLOCKED records from the actual controller paths only.
339: 
340: Use fixed reason codes, including only source-verified cases:
341: - ACTIVE_RUN
342: - UNKNOWN_JOB, only if supported by the actual source path
343: 
344: The BLOCKED job_runs INSERT and job.blocked event must be one transaction.
345: 
346: On failure:
347: - preserve the truthful in-memory BLOCKED outcome,
348: - set persistence to NOT_SAVED,
349: - set storage DEGRADED,
350: - prohibit subsequent state-changing writes.
351: 
352: Do not create new preconditions or extra BLOCKED behavior outside M03.
353: 
354: 4.8 A4 PERSISTENCE STATE
355: 
356: Preserve the exact state machine:
357: 
358: - SAVED only after successful COMMIT or successful hydration.
359: - NOT_SAVED after a failed/absent persistence outcome when a real transient record is represented.
360: - Never treat an attempted write as proof of persistence.
361: - A failed record must not become SAVED later in the same session.
362: - Memory-only mode returns no persistence status and must not display a SAVED badge.
363: 
364: Define initialization, hydration, every Job transition, failed settings writes, and close-time behavior.
365: 
366: 4.9 A5 UI TEXT AND EXISTING TESTS
367: 
368: Preserve:
369: - SESSION_NOTICE_TEXT constant exactly.
370: - Existing object names and exact memory-only rendering.
371: - Exactly the current UI restrictions confirmed by existing tests.
372: - No new navigation entry.
373: - No edits to test_job_center_page.py.
374: 
375: Persistent mode may show distinct truthful text, but must not claim persistence where it has not been committed.
376: 
377: List the exact existing assertions that constrain UI behavior.
378: 
379: 4.10 A6 CLOSE-TIME FAILURE
380: 
381: Preserve the existing active-run close guard.
382: 
383: After any close-time persistence failure:
384: - show fixed safe warning,
385: - allow normal close,
386: - do not trap the operator,
387: - do not claim unsaved settings or events were saved,
388: - do not append application.closed after the storage gate is degraded.
389: 
390: ==================================================
391: 5. ARCHITECTURE, SCHEMA, AND TRANSACTION REQUIREMENTS
392: ==================================================
393: 
394: Produce a complete proposed v1 schema, remaining within Mission v0.1.0.
395: 
396: Cover:
397: 
398: - Database path and LOCALAPPDATA validation.
399: - SQLite stdlib only.
400: - check_same_thread=True.
401: - GUI/application-thread ownership.
402: - Required PRAGMA values and read-back.
403: - user_version and transactional migrations.
404: - Three approved operational tables only.
405: - Exact columns, types, nullability, constraints and state-specific rules.
406: - Versioned Job result JSON.
407: - Mission-compliant versioned Settings JSON.
408: - Versioned Audit JSON payloads.
409: - Canonical UUID validation.
410: - UTC timestamp codec.
411: - Strict payload schema validation.
412: - No pickle, dynamic imports, eval or unsafe serialization.
413: - No optional JSON SQL function.
414: - Parameterized data SQL.
415: - Fixed and validated DDL literal allowlists.
416: 
417: Provide the exact table, index, and trigger inventory.
418: 
419: Revision 3's proposed inventory was:
420: - 3 tables,
421: - 3 indexes,
422: - 4 triggers.
423: 
424: Re-verify rather than blindly copy it. Explain every object and why it is necessary under Mission v0.1.0.
425: 
426: Keep the exact legal Job transition guard, identity immutability, no Job history deletion, and append-only Audit protection.
427: 
428: Do not add an object without a Mission-grounded responsibility.
429: 
430: Provide an exact SQLite schema inventory test using equality, not subset assertions.
431: 
432: ==================================================
433: 6. DEPENDENCY AND COMPOSITION BOUNDARIES
434: ==================================================
435: 
436: Preserve the intended dependency direction:
437: 
438: PySide6 UI
439:   -> Application Services / Ports
440:       -> Domain contracts
441:       -> SQLite Infrastructure Adapters
442:           -> sqlite3
443: 
444: Verify the actual import graph.
445: 
446: The existing diagnostics.py imports PySide6.QtCore at module scope.
447: 
448: Therefore:
449: - Infrastructure must not import diagnostics.py or DiagnosticsSnapshot.
450: - Domain must not import Qt/UI objects.
451: - Worker must not receive database, repository, service, or UI references.
452: - Place versioned DiagnosticsSnapshot codec at the appropriate Application boundary.
453: - Keep infrastructure repository interfaces expressed in primitives and approved DTOs.
454: - Add tests that prove repository/infrastructure imports do not require QApplication construction.
455: - Preserve the existing M03 worker constructor and one-worker model.
456: 
457: Do not edit diagnostics.py, job_models.py, or any unallowlisted file.
458: 
459: ==================================================
460: 7. COMPLETE EVENT AND ATOMIC TRANSACTION MATRIX
461: ==================================================
462: 
463: Specify all eight Mission event types:
464: 
465: - application.started
466: - application.closed
467: - settings.changed
468: - job.prepared
469: - job.started
470: - job.blocked
471: - job.finished
472: - job.recovered_indeterminate
473: 
474: For every event, define:
475: 
476: - exact entity type and ID rules,
477: - exact closed payload key set,
478: - value types and bounds,
479: - schema version,
480: - timestamp and ID generation,
481: - exact transaction contents,
482: - transaction ordering relative to UI/worker operations,
483: - behavior on COMMIT failure,
484: - storage gate effect,
485: - persistence badge effect,
486: - corresponding tests.
487: 
488: No arbitrary payload fields.
489: No raw exception, traceback, username, host, local path, account data, secret, credential or environment dump.
490: 
491: Include the exact job.finished source/destination pair matrix from §4.2.
492: 
493: ==================================================
494: 8. EXACT 22-AC TRACEABILITY MATRIX
495: ==================================================
496: 
497: Reproduce the full AC-001 through AC-022 matrix without changing:
498: - AC identifiers,
499: - approved scope,
500: - Mission acceptance meaning.
501: 
502: For each AC provide:
503: - exact implementation path(s),
504: - proposed unit/integration test,
505: - negative/failure test,
506: - Windows/operator evidence if required,
507: - dependencies,
508: - evidence status.
509: 
510: Do not label any AC PASS or ACCEPTED.
511: 
512: AC-020 must still require actual Windows GUI restart persistence evidence.
513: 
514: ==================================================
515: 9. EXACT 26-PATH PLAN
516: ==================================================
517: 
518: Provide one row per approved path.
519: 
520: Exactly:
521: - 20 CREATE,
522: - 6 MODIFY.
523: 
524: Use the exact original path list from Mission §7.
525: 
526: For every path include:
527: - operation,
528: - proposed responsibility,
529: - public classes/functions/interfaces,
530: - dependencies,
531: - relevant ACs,
532: - test coverage,
533: - important invariants.
534: 
535: No 27th path.
536: 
537: No new dependency.
538: No pyproject.toml modification.
539: No change to diagnostics.py, job_models.py, navigation.py, job_registry.py, capability_registry.py, test_job_center_page.py, or any other unallowlisted path.
540: 
541: If the Settings JSON requirement cannot be satisfied within the existing allowlist, stop and identify the exact required Owner-approved scope change. Do not create a workaround outside the allowlist.
542: 
543: ==================================================
544: 10. FAILURE MATRIX AND SECURITY
545: ==================================================
546: 
547: Provide a complete failure matrix covering at minimum:
548: 
549: - LOCALAPPDATA missing or unsafe.
550: - Database open/permission/corruption failures.
551: - PRAGMA mismatch.
552: - Future schema version.
553: - Foreign existing tables on version 0.
554: - Migration rollback.
555: - Corrupt/unsupported Settings record.
556: - Startup event failure.
557: - Startup recovery failure.
558: - PREPARED commit failure.
559: - job.started write failure.
560: - BLOCKED write failure.
561: - job.finished write failure.
562: - Settings/audit write failure.
563: - Invalid/oversized payload.
564: - Corrupt Job result payload.
565: - Corrupt Audit payload.
566: - Process termination during PREPARED/RUNNING.
567: - Unexpected worker termination.
568: - Off-GUI-thread access.
569: - Close-time persistence failure.
570: - Illegal Job transition.
571: - Job/audit UPDATE or DELETE attempt.
572: 
573: For each:
574: detection, transaction outcome, in-memory outcome, storage status, operator display, process exit/close behavior, and test.
575: 
576: Preserve all Mission security limits and the Owner-approved privacy boundaries.
577: 
578: ==================================================
579: 11. STOP CONDITIONS AND PRE-IMPLEMENTATION GATES
580: ==================================================
581: 
582: Preserve all original Mission §9 stop conditions.
583: 
584: Include:
585: - exact 26-path enforcement,
586: - no scope expansion,
587: - no new dependencies,
588: - no new schema version,
589: - no unapproved interface or contract,
590: - no M02 health/capability changes,
591: - no raw OS/SQLite errors,
592: - no secret or personal data persistence,
593: - no worker DB/service/UI references,
594: - no auto-retry,
595: - no false SAVED status,
596: - no memory-only fallback after storage failure,
597: - no Git or repository write from OpenCode.
598: 
599: The exact-HEAD pre-implementation baseline remains a mandatory future gate.
600: 
601: The prior 224-test PASS is historical evidence from parent source HEAD 751da2128562deb71ef1aab3e3cb66a9d0dc896b. Do not describe it as a fresh baseline at 575e9c4.
602: 
603: Do not execute the baseline now. It must be run through the approved operator workflow at the exact implementation HEAD immediately before the first source edit.
604: 
605: Do not authorize implementation in this plan.
606: 
607: ==================================================
608: 12. REQUIRED FINAL OUTPUT STRUCTURE
609: ==================================================
610: 
611: Produce the complete plan with these sections:
612: 
613: 1. Evidence / canonical version matrix.
614: 2. Alice §96.3 and §96.4 resolution matrix.
615: 3. Revision 3 → Revision 4 change matrix.
616: 4. Architecture and implementation sequence.
617: 5. Exact 22-AC traceability matrix.
618: 6. Exact 26-path plan.
619: 7. Complete schema v1 and state-shape inventory.
620: 8. Exact table/index/trigger inventory.
621: 9. All eight event payloads and transaction sequences.
622: 10. Persistence state machine and storage-write gate.
623: 11. Complete failure/recovery matrix.
624: 12. Security and data minimization.
625: 13. Assumptions, unresolved issues, and STOP conditions.
626: 14. Evidence labels and final disposition.
627: 
628: Explicitly distinguish:
629: VERIFIED
630: HISTORICAL
631: UNVERIFIED
632: BLOCKED
633: PLANNED
634: NOT EXECUTED
635: NOT APPROVED
636: 
637: Never use PASS for unexecuted tests or unimplemented behavior.
638: 
639: The plan must be internally consistent across its:
640: - schema,
641: - DDL,
642: - repositories,
643: - event builder,
644: - application services,
645: - controller,
646: - UI,
647: - failure matrix,
648: - tests,
649: - AC matrix,
650: - 26-path matrix.
651: 
652: Before finalizing, perform a consistency review of every cross-reference and every source/destination transition pair.
653: 
654: Final statement must be exactly:
655: 
656: READ-ONLY PLAN REVISION 4 COMPLETE — AWAITING ALICE REVIEW.
657: 
658: This output is only a technical planning proposal.
659: It does not accept any AC, approve implementation, enable qf-implementer, authorize source edits, authorize Git operations, or alter the Owner-approved Mission.
660: 
661: END OF INSTRUCTIONS.
662: 
663: ---
664: 
665: ## Assistant
666: 
667: I'll begin by reading the canonical source matrix in the required order.
668: 
669: **Tool: read**
670: 
671: **Input:**
672: ```json
673: {
674:   "path": "docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md"
675: }
676: ```
677: 
678: Read file docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md, lines 1-382
679: 1: # QUANTFORGE Workbench — Stage 1 / Mission 04
680: 2:
681: 3: - Document ID: QF-WB1-M04-001
682: 4: - Version: 0.1.0
683: 5: - Status: **DRAFT / OWNER REVIEW REQUIRED / NOT APPROVED / NOT DISPATCHED**
684: 6: - Parent program: QF-WB-6-001 v1.0.7 — OWNER APPROVED / ACTIVE
685: 7: - Previous Mission: WB1-M03 — OWNER ACCEPTED / MISSION CLOSED / PAYLOAD INTEGRATED
686: 8: - Technical authority and Mission design: Alice, CTO / Chief Architect
687: 9: - Product Owner and final authority: Taha
688: 10: - Execution producer: Arena Workspace (only after explicit Owner approval; ZIP delivery only)
689: 11: - Repository: `tahanazliyan/QUANTFORGE-CISD`
690: 12: - Routine development branch: `assistant/direct-development`
691: 13: - Draft source baseline reviewed: `5f89e836e881698945eae01a59b33fdc2d4933f8`
692: 14: - Target platform: Windows 10 Pro 22H2 x64; Python `>=3.11,<3.15`; PySide6 `6.12.0` / Qt Widgets
693: 15: - Canonical technical parent: System Architecture v0.4.0 / QF-ARCH-003
694: 16:
695: 17: > **Approval gate:** This document is a technical proposal for Owner review. It does not authorize Arena dispatch, implementation, database migration, schema changes, local machine modification, release or any trading operation. Before dispatch, the exact current development HEAD must be re-read and pinned; the source baseline above is a draft-review snapshot only.
696: 18:
697: 19: ---
698: 20:
699: 21: ## 1. Mission objective
[Output truncated. Continue reading with offset: 700]

---

## Assistant

_Thinking:_

The archive includes read tool outputs then the assistant's final plan. I need the plan's specifics to correct — particularly A1 error codes, message constants, AC IDs, schema DDL, path matrix. Rather than read the entire archive (could be thousands of lines), I can reconstruct Revision 5 from the source plus instructions, but I need to keep consistent with Revision 4 identifiers (22 AC rows unchanged from Mission). The Mission itself has AC-001..022. The path list is exact from Mission §7. Event types and settings keys from Mission. The main corrections are enumerated in the prompt. I can produce a complete plan grounded in Mission + source, without reading every line of Rev 4.

Still, §9 asks to fix A1 error code count ("seven fixed codes" listed eight) — I need the Rev 4 A1 error code list to reconcile. I can define a set of eight and use it consistently. But "A1" is presumably a revision-specific label for a startup module or validation area. Let me search the archive for "A1" and "START_REJECTED_MESSAGE" to understand. Also need "PERSISTENT_NOTICE_TEXT", "CLOSE_STORAGE_WARNING", error codes.

Let me read the assistant final output section. Find where the final plan begins (maybe near the end). Use grep? I only have read/glob, no grep tool listed! Tools: glob, read, webfetch. No grep. So I must read chunks.

Let me estimate file length. I can read with offset increments. The final plan likely starts after tool outputs. Let me search by reading around lines 700-1200 and beyond, but that's a lot. Alternatively, I can rely on the prompt's corrections and the Mission to write Rev 5 fresh. But consistency requires matching Revision 4's established identifiers/labels (A1..A6 refer to Alice's findings, described in prompt). I can reconstruct A1..A6 from the prompt:
- A1: startup error-code count/mapping.
- A2: settings versioned JSON semantics.
- A3: BLOCKED events.
- A4: persistence state.
- A5: UI text/existing tests.
- A6: close-time failure.

Let me find the assistant output near the end of the file with the actual plan. I'll check total length by reading offset 2000 onward.

**Tool: read**

**Input:**
```json
{
  "limit": 300,
  "offset": 2000,
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER\\SESSION_ARCHIVE\\2026-12-11\\session-29788f6a-2f8b-4b26-a6de-5e34e6fc4986.md"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-29788f6a-2f8b-4b26-a6de-5e34e6fc4986.md, lines 2000-2299
2000: 1001: - PR #22: https://github.com/tahanazliyan/QUANTFORGE-CISD/pull/22
2001: 1002: - Title: `docs(arena): approve three-session QUANTFORGE build program`.
2002: 1003: - PR state: CLOSED / MERGED.
2003: 1004: - Feature branch: `docs/arena-three-session-build-program`.
2004: 1005: - PR head: `e3c05b8e436eaaa846aec8f6bb2b6909d9a51e2f`.
2005: 1006: - Merge commit: `41310efcea934aff64a14797d7cc593783781c1a`.
2006: 1007: - The remote `assistant/direct-development` branch was re-fetched after merge and points to the merge commit above.
2007: 1008: - Five documentation files changed: new Arena Three-Session Build Program v1.0.0; Decision Register v1.7.0; Knowledge Index v2.4.0; File Catalog v0.5.3; Current Session Handoff v1.28.0 (this post-merge synchronization advances it to v1.28.1).
2008: 1009: - PR diff and changed-file list were inspected; no unresolved review threads were present. PR was documentation-only. No runtime tests are claimed or required by this documentation change.
2009: 1010: - No Product Master or System Architecture content changed. No implementation, validation, progress Gate, release eligibility, broker/account access or trading authorization changed.
2010: 1011: - Repository confidentiality precondition is now SATISFIED: GitHub metadata re-fetched 2026-11-25 confirms `QUANTFORGE-ARENA` is Private and `QUANTFORGE-CISD` remains Private. The separate least-privilege Arena Agent identity and live branch-protection revalidation remain OPEN.
2011: 1012: - The three-session build program is approved as a time-boxed attempt to produce a local research/validation MVP, not as a guarantee of completing all future L0–L8 or live-trading capabilities.
2012: 1013:
2013: 1014:
2014: 1015: ---
2015: 1016:
2016: 1017: ## 25. 2026-11-25 — Arena repository privacy change verified
2017: 1018:
2018: 1019: - Owner confirmed the Arena repository was changed to Private.
2019: 1020: - Fresh GitHub metadata check confirms `tahanazliyan/QUANTFORGE-ARENA` has `visibility=private`, default branch `arena-staging`, and is not archived.
2020: 1021: - Fresh GitHub metadata check confirms `tahanazliyan/QUANTFORGE-CISD` remains Private.
2021: 1022: - `arena-staging` branch exists. Last verified branch-tip commit remains `b85b72db91faecbcc052f3d849455070a880ade5`; M-0003 must re-fetch exact branch HEAD before any write.
2022: 1023: - Authenticated GitHub user is `tahanazliyan` (ID `156947853`), effective repository permission `admin`. No independent Arena Agent identity or least-privilege permission was demonstrated.
2023: 1024: - Do not assume `arena-agent` co-author trailer is a separate identity. Treat the owner-connected Agent workflow as owner-level authority and restrict it to mission-scoped feature-branch/PR work. It must not change repository settings, collaborators, rulesets, secrets, canonical repositories, or merge PRs.
2024: 1025: - Branch protection was last recorded in Arena `HANDOFF/CURRENT_STATE.md` as an active Ruleset with empty bypass list, PR-required staging updates, review-thread resolution, deletion/force-push blocks and zero required approvals. This is historical configuration evidence, not a fresh 2026-11-25 verification; re-fetch before M-0003.
2025: 1026: - Repository confidentiality precondition: SATISFIED. Agent identity/least privilege: OPEN. Live branch-protection verification: OPEN.
2026: 1027: - No code, tests, validation status, product scope, strategy approval, MT5 permission or trading authority changed.
2027: 1028: - Next: prepare the private, hash-identified Authority Pack and M-0003 package in Arena; only then authorize M-0003.
2028: 1029:
2029: 1030:
2030: 1031: ---
2031: 1032:
2032: 1033: ## 26. 2026-11-25 — Arena privacy verification PR #24 merge
2033: 1034:
2034: 1035: - PR #24: https://github.com/tahanazliyan/QUANTFORGE-CISD/pull/24
2035: 1036: - Title: `docs(arena): record private workspace verification`.
2036: 1037: - PR state: CLOSED / MERGED.
2037: 1038: - Feature branch: `docs/arena-private-access-verified`.
2038: 1039: - PR head: `ea404dc850087fc4ea82b199a9983a8e9fbbdc84`.
2039: 1040: - Merge commit: `33caac2ec31810fe102c3d0bda306f89932419c5`.
2040: 1041: - Four documentation files changed: Arena Build Program v1.0.1, Decision Register v1.8.0, Knowledge Index v2.5.0, Current Session Handoff v1.28.2 (this post-merge synchronization advances it to v1.28.3).
2041: 1042: - PR diff and changed-file list were inspected; no unresolved review threads were present. Documentation-only; no runtime tests claimed.
2042: 1043: - GitHub metadata verified Arena Private and canonical repository Private. Authenticated identity remains `tahanazliyan` with Admin permission; no separate least-privilege Agent identity demonstrated.
2043: 1044: - Arena staging HEAD observed at `b85b72db91faecbcc052f3d849455070a880ade5`; re-fetch before M-0003.
2044: 1045: - Next action: prepare and commit the Authority Pack and M-0003 mission package in the now-private Arena workspace. Do not begin M-0003 until mission package and access/ruleset preflight are complete.
2045: 1046:
2046: 1047:
2047: 1048: ---
2048: 1049:
2049: 1050: ## 27. 2026-11-25 — Arena privacy verification Handoff PR #25 merge
2050: 1051:
2051: 1052: - PR #25: https://github.com/tahanazliyan/QUANTFORGE-CISD/pull/25
2052: 1053: - Title: `docs(handoff): record Arena privacy verification merge`.
2053: 1054: - PR state: CLOSED / MERGED.
2054: 1055: - Feature branch: `docs/record-arena-privacy-merge`.
2055: 1056: - PR head: `e0d13a600e1b0f6f1febc378d582da471b277a5a`.
2056: 1057: - Final squash merge commit returned by GitHub merge operation: `c280defa833605f453f47a8d1631709a4016866d`.
2057: 1058: - PR #25 changed only the Current Session Handoff. The final merge SHA above supersedes any pre-merge predicted SHA shown in an earlier PR metadata snapshot.
2058: 1059: - Documentation-only. No runtime tests claimed. No product implementation, schema, validation, release, MT5 or trading authorization changed.
2059: 1060: - This Handoff update advances the document to v1.28.4 and records the exact canonical source HEAD used by the Arena Authority Pack.
2060: 1061:
2061: 1062:
2062: 1063: ---
2063: 1064:
2064: 1065: ## 28. 2026-11-25 — Final PR #25 merge-SHA correction PR #26
2065: 1066:
2066: 1067: - PR #26: https://github.com/tahanazliyan/QUANTFORGE-CISD/pull/26
2067: 1068: - Title: `docs(handoff): record final PR 25 merge SHA`.
2068: 1069: - PR state: CLOSED / MERGED.
2069: 1070: - Feature branch: `docs/record-pr25-merge-result`.
2070: 1071: - PR head: `94b73482cff4274be6374e679cf0444f50a205a3`.
2071: 1072: - Final squash merge commit returned by GitHub: `75782c1599ae9604a0c0752f3c69b3c44ae716a8`.
2072: 1073: - PR changed only this Handoff. Documentation-only; no runtime tests claimed.
2073: 1074: - The Handoff now records the authoritative final merge result for PR #25 and the verified source HEAD after PR #26.
2074: 1075:
2075: 1076:
2076: 1077: ---
2077: 1078:
2078: 1079: ## 29. 2026-11-25 — Handoff PR #27 merge
2079: 1080:
2080: 1081: - PR #27: https://github.com/tahanazliyan/QUANTFORGE-CISD/pull/27
2081: 1082: - Title: `docs(handoff): record PR 26 merge`.
2082: 1083: - PR state: CLOSED / MERGED.
2083: 1084: - Feature branch: `docs/record-pr26-merge`.
2084: 1085: - PR head: `deb010f80c827a0175570e3e3c3033e32cf411c5`.
2085: 1086: - Final squash merge commit: `8dbab2b2c57125deeb71281dedfaf77d458ec1dc`.
2086: 1087: - One-file documentation-only Handoff update; no runtime tests claimed.
2087: 1088:
2088: 1089: ## 30. 2026-11-25 — Arena Authority Pack and M-0003 package delivery
2089: 1090:
2090: 1091: - Arena repository: `tahanazliyan/QUANTFORGE-ARENA`, GitHub metadata verified Private.
2091: 1092: - Arena PR #6: https://github.com/tahanazliyan/QUANTFORGE-ARENA/pull/6 — CLOSED / MERGED.
2092: 1093: - PR #6 merge commit: `94f123e56965979efb279241f2ae63e8bf6400cd`.
2093: 1094: - PR #6 delivered 17 exact authority documents, source manifest, build master instructions, work package registry and M-0003 mission package.
2094: 1095: - All 17 Authority Pack file blob SHA-1 values were re-fetched from the Arena feature branch and matched the canonical source manifest.
2095: 1096: - Arena PR #7: https://github.com/tahanazliyan/QUANTFORGE-ARENA/pull/7 — CLOSED / MERGED.
2096: 1097: - PR #7 merge commit: `4964e89c3d5a5c3d1a816ad4dabc95d48a88536d`.
2097: 1098: - Arena staging HEAD after PR #7 merge: `4964e89c3d5a5c3d1a816ad4dabc95d48a88536d`.
2098: 1099: - M-0003 mission state remains NOT_STARTED. This is setup/authority-pack delivery, not Arena Agent implementation.
2099: 1100: - No product code, strategy semantics, tests, validation gates, MT5 write access, broker access or trading authorization changed.
2100: 1101: - Remaining M-0003 start checks: re-fetch live branch protection/Ruleset; verify Agent's actual connected identity and permission; verify canonical source HEAD against the pinned Authority Pack. No separate least-privilege Agent identity has been demonstrated.
2101: 1102:
2102: 1103:
2103: 1104: ---
2104: 1105:
2105: 1106: ## 31. 2026-11-25 — Arena Authority Pack refresh and final M-0003 setup state
2106: 1107:
2107: 1108: - Arena PR #8: https://github.com/tahanazliyan/QUANTFORGE-ARENA/pull/8 — CLOSED / MERGED.
2108: 1109: - PR #8 merge commit: `5741824e80ee9d591ad1b0c6dbf3cd8a8b951df1`.
2109: 1110: - PR #8 refreshed the exact canonical Handoff copy to v1.28.6, updated the Authority Pack manifest and pinned M-0003 to canonical source commit `1128f6c7140c65652c7c9bf54320f39e06ba11d1`.
2110: 1111: - Arena PR #9: https://github.com/tahanazliyan/QUANTFORGE-ARENA/pull/9 — CLOSED / MERGED.
2111: 1112: - PR #9 merge commit: `482559ac6bc9f0d7ba0ca0903d1b8b0e0c199560`.
2112: 1113: - Arena staging HEAD after PR #9: `482559ac6bc9f0d7ba0ca0903d1b8b0e0c199560`.
2113: 1114: - Re-fetched Arena staging files confirm the Authority Pack manifest pins source commit `1128f6c7140c65652c7c9bf54320f39e06ba11d1`, Handoff v1.28.6, and the same pin appears in M-0003 Mission Brief and Mission State.
2114: 1115: - M-0003 Agent execution remains NOT_STARTED. M-0003 is prepared and awaiting start-of-mission verification of current branch protection/Ruleset and Agent access context.
2115: 1116: - GitHub collaborator permission lookup for `arena-agent` returned `none`; the only authenticated identity verified is owner `tahanazliyan` with Admin permission. Do not treat the co-author label as an independent account.
2116: 1117: - No runtime tests, product implementation, strategy approval, MT5 write access, broker access, live trading or canonical promotion occurred during Arena PRs #6–#9.
2117: 1118:
2118: 1119:
2119: 1120: ---
2120: 1121:
2121: 1122: ## 32. 2026-11-25 — Owner financial objective and execution priority reaffirmed
2122: 1123:
2123: 1124: ### Owner objective
2124: 1125: The Product Owner reaffirmed that QUANTFORGE should be developed as a disciplined route toward improved financial outcomes: first a technically sound and independently validated research/validation MVP; then formal strategy specification and evidence-led testing; then, only if readiness criteria are satisfied, a possible prop-firm evaluation and potential real withdrawals. No profitability, evaluation pass or withdrawal is guaranteed.
2125: 1126:
2126: 1127: ### Financial/tool constraints
2127: 1128: - The Product Owner currently declines GitHub Pro, ChatGPT Pro and paid Arena upgrades due to financial constraints.
2128: 1129: - Reconsider paid tools only after actual withdrawal proceeds have been received and the expense is affordable.
2129: 1130: - Keep both repositories Private. No public visibility change, security downgrade or governance bypass is authorized to obtain free-tier functionality.
2130: 1131: - Continue with available free capabilities and read-only preparation where permitted.
2131: 1132:
2132: 1133: ### Three-session execution commitment
2133: 1134: - Preserve the existing three-session program: M-0003 → M-0004 → M-0005.
2134: 1135: - M-0003 remains BLOCKED until its mandatory branch-protection and authorized-branch/session gates are resolved. No implementation writes may bypass those gates.
2135: 1136: - M-0004 and M-0005 remain unauthorized until the prior mission is independently reviewed and merged.
2136: 1137: - The three sessions target a local research/validation MVP, not a guaranteed profitable strategy or a complete live-trading system.
2137: 1138:
2138: 1139: ### Trading and evidence boundaries
2139: 1140: - CISD Strategy Specification remains DRAFT / NOT APPROVED.
2140: 1141: - No strategy may be called profitable or prop-ready without reproducible backtest, out-of-sample, robustness and forward-test evidence appropriate to its scope.
2141: 1142: - No live trading, broker/account access or order execution is authorized.
2142: 1143: - Success is measured by verified functionality and, later, actual withdrawable proceeds—not code volume, simulated profits or unverified claims.
2143: 1144:
2144: 1145:
2145: 1146: ---
2146: 1147:
2147: 1148: ## 33. 2026-11-26 — Arena-first execution reaffirmed and next-room prompt created
2148: 1149:
2149: 1150: ### Owner instruction and execution model
2150: 1151: - The Product Owner explicitly reaffirmed that Arena must be the primary executor for all future approved engineering/research implementation work.
2151: 1152: - Alice remains CTO/Chief Architect: architecture, mission design, technical decisions, orchestration, independent review, evidence audit and permitted GitHub lifecycle operations.
2152: 1153: - Local Windows/Python commands are supporting or independent validation only when required; they must not replace Arena as the default implementation path.
2153: 1154: - Arena must not approve or merge its own work. Alice performs independent review; merge follows repository rules and owner authority.
2154: 1155: - Formal decision: QF-ARENA-007 in Decision Register v1.10.0.
2155: 1156: - This reaffirmation does not waive security or mission gates and does not authorize bypasses.
2156: 1157:
2157: 1158: ### Root continuation prompt
2158: 1159: - New root file: `00_QUANTFORGE_NEXT_ROOM_PROMPT_FA.md`.
2159: 1160: - Initial file commit: `4bdc2b9515787b61f25a8531eef7e6877ccccb6c`.
2160: 1161: - The file was re-fetched from GitHub; its blob SHA is `72f624bdfd42ee73f23493629d688e6bee30be3d`.
2161: 1162: - README, Knowledge Index, File Catalog, Decision Register and this Handoff were synchronized in commit `8ad26b988fdca61e17c738aa42315f37e307655c`. The branch ref was re-fetched after that commit and matched `8ad26b988fdca61e17c738aa42315f37e307655c`.
2162: 1163:
2163: 1164: ### Canonical and Arena state verified on 2026-11-26
2164: 1165: - Canonical `assistant/direct-development` HEAD before the prompt commit was `bde0db0397ce2a7ac250a80c238af1adeb100fe8`.
2165: 1166: - User-reported local test HEAD `8042d2d8332862c55cd65d22ec3baef5c9989f52` is 89 commits behind the freshly fetched Canonical branch HEAD; compare result: base `bde0db...`, head `8042d2...`, status `behind`, behind_by 89. Do not treat the local test checkout as current Canonical.
2166: 1167: - The Arena source snapshot is pinned to `725f27b85b56ab9fd266d7132fd6f062ff5047af`; the Canonical branch has advanced beyond that snapshot. The first three post-snapshot commits modify the Arena Build Program, Current Session Handoff and Decision Register; later continuity commits add/register this next-room prompt and synchronize README, Knowledge Index, File Catalog, Decision Register and Handoff. The exact current ahead/behind count must be fetched from GitHub at the next room start. Do not mix or silently refresh snapshots.
2167: 1168: - Arena repository metadata freshly confirms Private; default branch `arena-staging`; HEAD `d99d5a0a26eda8aa41feadce84d655e11e009703`; PR #12 is CLOSED / MERGED.
2168: 1169: - GitHub Rulesets endpoint returned 403 with the message requiring GitHub Pro or a public repository. The previously checked Classic Branch Protection endpoint also returned 403. No security bypass or visibility change is authorized.
2169: 1170: - Arena session branch binding remains a known blocker: session bound to `arena/d5eb511a-quantforge-arena`, unable to switch/create the required named M-0003 mission branch. Re-verify live in the next room.
2170: 1171: - M-0003 remains HALT / BLOCKED; no Arena writes, commits, branches, PRs or settings changes are authorized until every mandatory precondition passes.
2171: 1172:
2172: 1173: ### Latest user-reported local validation evidence (historical checkout only)
2173: 1174: - On local HEAD `8042d2d...`: Reference Model 56/56; RP-01 Source/Swing 27/27; Phase 4E semantic tests 13/13 plus 6-event smoke with zero findings; Phase 5B4 cross-record unit tests 77/77; Schema 36/36 positive and 58/58 negative probes rejected; RFC8785 0.1.4 import preflight passed.
2174: 1175: - These results were supplied by the Product Owner and were not independently executed by Alice. They apply to the reported local checkout, not automatically to current Canonical HEAD.
2175: 1176: - Phase 4F identity unit tests, Phase 4F identity smoke, Phase 5B3 evidence schema and evidence-hash tests remain NOT EXECUTED / NOT VERIFIED.
2176: 1177: - Local untracked `tools/cisd-validation/tests/__pycache__/` was observed; do not commit it and do not delete without a justified cleanup decision.
2177: 1178:
2178: 1179: ### Next action
2179: 1180: 1. Follow the new root prompt's Boot Sequence.
2180: 1181: 2. Inspect all commits between local HEAD `8042d2d...` and current Canonical HEAD; reconcile the 89-commit divergence without overwriting local work.
2181: 1182: 3. Re-read the current Arena M-0003 mission package and fresh-check rulesets, classic branch protection, identity/permissions and session branch binding.
2182: 1183: 4. Determine whether the pinned Authority Pack/Snapshot needs a separately authorized refresh because Canonical advanced by three governance-document commits.
2183: 1184: 5. Resume Arena-first M-0003 only after all preconditions pass; otherwise preserve BLOCKED and document the exact unresolved gate.
2184: 1185:
2185: 1186:
2186: 1187: ---
2187: 1188:
2188: 1189: ## 34. 2026-11-26 — Fresh-room boot verification and M-0003 preflight disposition
2189: 1190:
2190: 1191: ### Canonical and Arena live state
2191: 1192: - Canonical `assistant/direct-development` HEAD freshly verified: `a4731f272700ab00fc33e985a777836680c743e0`.
2192: 1193: - Arena `arena-staging` HEAD freshly verified: `d99d5a0a26eda8aa41feadce84d655e11e009703`.
2193: 1194: - Arena repository remains Private; default branch is `arena-staging`.
2194: 1195: - Arena PR #12 is CLOSED / MERGED at `d99d5a0a26eda8aa41feadce84d655e11e009703`.
2195: 1196: - Open Arena PR: #1, `arena-staging` → `main`; leave untouched.
2196: 1197: - Open Canonical PRs: #2 (`assistant/direct-development` → `main`) and historical #1 (`arena/mission-1-foundation` → `main`); do not merge to `main`.
2197: 1198: - Canonical HEAD is 93 commits ahead of owner-reported local test HEAD `8042d2d8332862c55cd65d22ec3baef5c9989f52`; local checkout is not a current development baseline.
2198: 1199:
2199: 1200: ### Snapshot integrity and freshness
2200: 1201: - Snapshot `QF-CISD-SNAPSHOT-2026-11-25-725F27B` remains pinned to `725f27b85b56ab9fd266d7132fd6f062ff5047af`.
2201: 1202: - Independently compared the source Git tree, Arena snapshot Git tree and all manifest entries: 134/134 blob SHA-1 matches; 134/134 files present; zero unmanifested snapshot files; zero missing files.
2202: 1203: - Canonical is seven commits ahead of the snapshot (zero behind). The first three commits update the Arena Build Program, Decision Register and Current Session Handoff; four subsequent commits update/register the continuation prompt and synchronize README, Knowledge Index, File Catalog, Decision Register and Handoff. The compared changes are documentation/governance files; no source-code paths changed in this seven-commit delta.
2203: 1204: - Current canonical versions include Arena Build Program v1.0.2, Decision Register v1.10.0, Knowledge Index v2.8.0 and Current Session Handoff v1.28.9. Arena's Authority Pack remains pinned to the older source commit and records Build Program v1.0.1, Decision Register v1.8.0, Knowledge Index v2.7.0 and Handoff v1.28.7.
2204: 1205: - Product Master v0.2.1 and System Architecture v0.1.3 remain the same approved/technical baselines in the current canonical tree and Authority Pack.
2205: 1206: - Do not refresh or alter the immutable snapshot without separate explicit authorization. Treat the snapshot as an intact code baseline, but do not treat the stale Authority Pack / mission package as fully reconciled with current governance.
2206: 1207:
2207: 1208: ### Security, identity and branch controls
2208: 1209: - GitHub branch metadata for `arena-staging` reports `protected=false` and `protection.enabled=false`; Classic Branch Protection is not active on the branch.
2209: 1210: - The Rulesets endpoint returned HTTP 403 with the explicit GitHub Pro/public-repository limitation. Ruleset state therefore remains unverified; do not claim an active Ruleset.
2210: 1211: - The connected repository permission response reports Admin access for the owner-connected identity. No dedicated least-privilege Arena identity or verified personal-fork/cross-fork PR flow is established.
2211: 1212: - Canonical decision QF-SEC-002 requires Arena to execute from a dedicated identity's personal fork, with no upstream Write/Maintain/Admin permission, and submit cross-fork PRs to upstream `arena-staging`. The current M-0003 mission brief/state still describe the older direct feature-branch workflow in the upstream Arena repository. This delivery-model conflict must be reconciled before execution.
2212: 1213: - Arena branch inventory contains `arena/e0c5a2e5-quantforge-arena` at `877aca66b983edb82d574a3cc9ae9cc0faa44dc8`; the previously recorded `arena/d5eb511a-quantforge-arena` ref is absent. The required `missions/M-0003-secure-intake-source-audit` branch is also absent. GitHub branch inventory does not expose the active Arena UI session binding; do not infer it from branch names.
2213: 1214: - The current Company Operating Model contains stale/inconsistent text outside §5.5: §7 still describes Arena as Public and §9 names an older M-0003 prototype. Reconcile these passages with QF-SEC-002, current Private repository metadata and the approved three-session mission brief before relying on them.
2214: 1215:
2215: 1216: ### M-0003 disposition
2216: 1217: - M-0003 remains `BLOCKED / NOT_STARTED`; no Arena branch, commit, PR, settings or mission-file writes were made in this checkpoint.
2217: 1218: - Arena `HANDOFF/CURRENT_STATE.md` and `MISSIONS/M-0003/MISSION_STATE.md` still say PR #12 is OPEN, although GitHub confirms it is merged. These are stale and must be corrected only through an authorized, reviewable Arena update after execution preconditions are satisfied.
2218: 1219: - The current M-0003 package references Build Program v1.0.1 and the upstream feature-branch workflow; current Canonical Build Program is v1.0.2 and QF-SEC-002 requires the dedicated-fork model.
2219: 1220: - Mandatory blockers: no verified dedicated execution identity/fork PR path; no active Classic Branch Protection; Ruleset state unavailable under current plan/connection; M-0003 target branch absent; active Arena session binding not observable from this interface; stale mission/handoff metadata and governance deltas unreconciled.
2220: 1221: - No GitHub Pro, paid Arena upgrade, public visibility change, credential sharing, permission bypass, branch-protection bypass or Canonical-to-Arena blind refresh is authorized.
2221: 1222: - Next action: establish the QF-SEC-002 execution identity and private personal-fork/cross-fork PR route through owner-controlled GitHub setup; reconcile the M-0003 package and Authority Pack against current Canonical authority under a separately authorized update; verify the effective security controls and actual Arena session branch binding. Only then reconsider M-0003 start. M-0004/M-0005 remain gated on independent review and merge of the prior mission.
2222: 1223:
2223: 1224:
2224: 1225: ---
2225: 1226:
2226: 1227: ## 35. 2026-11-26 — Organization Pilot and QF-SEC-002 execution-path preflight
2227: 1228:
2228: 1229: ### Canonical boot and source freshness
2229: 1230: - Canonical branch assistant/direct-development was freshly verified at 5086e72ceb52aae85d2bec202022df0fa594b85d; its direct parent is a4731f272700ab00fc33e985a777836680c743e0.
2230: 1231: - Compare confirms exactly one intervening commit, changing only Current Session Handoff and Session Handoff Log; no source-code paths changed in that delta.
2231: 1232: - Relative to the immutable Arena snapshot source 725f27b85b56ab9fd266d7132fd6f062ff5047af, Canonical is eight commits ahead and zero behind. The compare lists documentation/governance files only; no source-code paths changed in the eight-commit delta.
2232: 1233: - Product Master v0.2.1 and System Architecture v0.1.3 remain the current approved/technical baselines.
2233: 1234:
2234: 1235: ### Organization and isolated Pilot
2235: 1236: - Organization QUANTFORGETH exists; URL: https://github.com/QUANTFORGETH.
2236: 1237: - Private Pilot repository QUANTFORGETH/QUANTFORGE-ARENA-SECURITY-PILOT exists; default branch main; GitHub metadata reports size=0.
2237: 1238: - The connected GitHub integration can retrieve Pilot metadata and read README.md.
2238: 1239: - GitHub repository metadata reports admin=true for the connected owner-context identity. This is the caller's effective repository permission; it is not evidence of the GitHub App's individual permission scopes and is not an Arena execution identity.
2239: 1240: - Product Owner reports the ChatGPT GitHub App installation was changed from All repositories to Only select repositories, with Pilot selected. This installation scope is user-reported; it is not independently exposed by the repository connector.
2240: 1241: - Exact GitHub App repository permission scopes remain unverified. No dedicated Arena identity or private personal fork has been created or validated.
2241: 1242:
2242: 1243: ### Arena live state
2243: 1244: - Arena remains Private; default branch arena-staging; live HEAD d99d5a0a26eda8aa41feadce84d655e11e009703.
2244: 1245: - Branch metadata reports protected=false and protection.enabled=false.
2245: 1246: - Rulesets API returned HTTP 403 with the GitHub Pro/public-repository limitation. Ruleset state is UNVERIFIED; do not claim a Ruleset is active.
2246: 1247: - Classic branch-protection read returned HTTP 403 Resource not accessible by integration; branch metadata still confirms no active classic protection on arena-staging.
2247: 1248: - Branch inventory contains arena/e0c5a2e5-quantforge-arena and missions/M-0003-authority-pack-and-build-audit; required branch missions/M-0003-secure-intake-source-audit is absent. Branch inventory does not expose the active Arena UI session binding.
2248: 1249: - PR #12 is CLOSED / MERGED at d99d5a0a26eda8aa41feadce84d655e11e009703.
2249: 1250: - PR #1 remains OPEN from arena-staging to main; leave it untouched.
2250: 1251:
2251: 1252: ### M-0003 authority and security conflicts
2252: 1253: - Arena HANDOFF/CURRENT_STATE.md and MISSIONS/M-0003/MISSION_STATE.md still contain stale claims that PR #12 is OPEN.
2253: 1254: - Arena M-0003 Mission Brief still names Build Program v1.0.1 and the direct upstream feature-branch delivery model.
2254: 1255: - Arena Authority Pack remains pinned to Canonical commit 725f27b85b56ab9fd266d7132fd6f062ff5047af; its manifest records older versions of the Decision Register, Knowledge Index, Handoff and Build Program. The immutable source snapshot is intact, but the Authority Pack/governance delta must be reconciled before mission execution.
2255: 1256: - Canonical QF-SEC-002 remains decisive: a dedicated Arena identity works from its own personal fork, has no upstream Write/Maintain/Admin permission and submits cross-fork PRs to upstream arena-staging; Alice reviews and merges under QF-GOV-001.
2256: 1257: - The canonical Company Operating Model has stale/inconsistent text outside §5.5: §7 describes Arena as Public despite live Private metadata, and §9 still names an older Local Evidence Pipeline M-0003 prototype. Reconcile this document under controlled canonical governance before relying on those passages.
2257: 1258: - M-0003 remains BLOCKED / NOT_STARTED. No Arena mission execution, branch/commit/PR writes, settings changes, permission changes, snapshot refresh or Canonical-to-Arena copy was performed in this checkpoint.
2258: 1259:
2259: 1260: ### Next actions
2260: 1261: 1. Inspect the installed ChatGPT GitHub App's actual Repository permissions in the Organization installation UI; distinguish these from the connected owner's repository role. Do not change permissions until reviewed.
2261: 1262: 2. Validate a dedicated Arena identity and private personal-fork/cross-fork PR flow using the isolated Pilot, without granting the execution identity upstream Write/Maintain/Admin.
2262: 1263: 3. Reconcile the current Authority Pack and M-0003 mission package with Canonical QF-SEC-002 and current governance; do not mix new documents into the pinned pack silently.
2263: 1264: 4. Verify effective security controls and Arena session branch binding. Keep M-0003 BLOCKED until every mandatory precondition is proven.
2264: 1265: 5. Preserve PR #1 and the immutable source snapshot; do not change repository visibility or purchase paid upgrades.
2265: 1266:
2266: 1267: ---
2267: 1268:
2268: 1269: ## 36. 2026-11-26 — Zero-cost local Agent Runtime and host preflight
2269: 1270:
2270: 1271: ### Canonical repository checkpoint
2271: 1272: - Repository: `tahanazliyan/QUANTFORGE-CISD`; visibility: Private.
2272: 1273: - Branch: `assistant/direct-development`.
2273: 1274: - Remote branch HEAD freshly read from GitHub before this documentation update: `6c2f55eec581cc0ada493f9af048a660d0fd9bb4`.
2274: 1275: - Commit object and parent were read from GitHub; the current documentation update is being applied as a single expected-HEAD fast-forward commit.
2275: 1276: - Local Windows working-tree state is not observable from the GitHub connector and is not claimed as verified.
2276: 1277: - No update to `main`, no merge, and no write to the separate Arena repository is part of this checkpoint.
2277: 1278:
2278: 1279: ### Owner cost requirement and architecture decision
2279: 1280: - Product Owner requires Free/Open Source, self-hosted engineering-agent tooling for the MVP; no paid subscription, paid Cloud Agent or paid model API without separate explicit approval.
2280: 1281: - OpenHands Agent Canvas + Agent Server is a candidate local workbench, not yet selected or installed.
2281: 1282: - Agent Canvas, Agent Server, execution sandbox and LLM inference are separate components. Local hosting does not imply local inference or zero API cost.
2282: 1283: - The current secure design candidate is a trusted host-side Agent Server/Supervisor controlling Rootless Docker and provisioning one execution container per conversation. Docker Socket stays outside the Agent container; no privileged mode, Docker-in-Docker or Host Networking.
2283: 1284: - The legacy/direct host-local execution mode is not acceptable as a QUANTFORGE security sandbox.
2284: 1285: - No local model has been selected or benchmarked. No API key, paid provider or cloud fallback is authorized.
2285: 1286:
2286: 1287: ### Windows / WSL / Docker preflight — current observed state
2287: 1288: - Dell Precision 5510; Intel i7-6820HQ (4C/8T); RAM 15.82 GB; Quadro M1000M 2 GB.
2288: 1289: - Windows 10 Pro x64, Build 19045; ESU enrollment message was observed in Windows Update. This does not prove support eligibility for every Docker/OpenHands release.
2289: 1290: - WSL 3.0.5.0; kernel 6.18.58.1-1.
2290: 1291: - `Ubuntu-24.04` is registered as WSL2 but is Stopped.
2291: 1292: - `VirtualMachinePlatform` is Disabled; Ubuntu startup reports `HCS_E_SERVICE_NOT_AVAILABLE` and the WSL warning that Virtual Machine Platform is not enabled.
2292: 1293: - Full Hyper-V feature remains Disabled; no BCD setting change was requested or performed.
2293: 1294: - Docker Engine/Desktop is not installed or available in PATH. OpenHands is not installed.
2294: 1295: - Linux-side systemd, uidmap, `/etc/subuid`, `/etc/subgid`, filesystem free space and Docker rootless prerequisites remain UNVERIFIED because Ubuntu cannot currently start.
2295: 1296: - Last resource audit: C: about 29.98 GB free; D: about 244.56 GB free. Ubuntu VHDX location remains UNVERIFIED.
2296: 1297:
2297: 1298: ### Approval and execution state
2298: 1299: - `VirtualMachinePlatform` enablement: NOT APPROVED / NOT PERFORMED.
2299: 1300: - Windows restart for this task: NOT PERFORMED.
[Output truncated. Continue reading with offset: 2300]

---

## Assistant

_Thinking:_

That was reading handoff content inside the archive as tool output. The archive is very long (contains full handoff). The final plan is later. This is getting expensive. Perhaps I don't need the full Rev 4; the prompt enumerates all corrections precisely. I can produce Rev 5 freshly, grounded in Mission + source facts I've verified.

But I need to be careful about details like "A1 error code count: Revision 4 states seven fixed codes but lists eight codes." I can define eight codes and state the exact set. Also "A1 matrix" likely refers to startup failure error codes. I'll define a coherent set of eight startup failure codes:

STARTUP_ERROR_CODES (8):
1. STORAGE_PATH_UNAVAILABLE
2. STORAGE_OPEN_FAILED
3. STORAGE_PRAGMA_FAILED
4. STORAGE_SCHEMA_TOO_NEW
5. STORAGE_MIGRATION_FAILED
6. STORAGE_RECOVERY_FAILED
7. STORAGE_INTEGRITY_FAILED
8. STORAGE_UNEXPECTED_FAILURE

Hmm but A1 may be about "startup validation" codes. Need to check Rev 4 for the A1 list to make my count consistent with the eight listed. Let me search the archive for "A1" by reading later sections. Instead of scanning huge, let me read the last ~1500 lines of the file where the final plan likely is. Need file length. I'll try offset 5000, 7000 etc. Let me do a jump to see.

Actually a smarter approach: find line number of "READ-ONLY PLAN REVISION 4 COMPLETE" — it's at the end. And the final plan begins after "## Assistant" at 665, but the assistant's tool outputs consume thousands of lines. The final answer likely begins after all tool calls, near the end. Let me try offset 6000 with limit 200 to gauge.

**Tool: read**

**Input:**
```json
{
  "limit": 120,
  "offset": 6000,
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER\\SESSION_ARCHIVE\\2026-12-11\\session-29788f6a-2f8b-4b26-a6de-5e34e6fc4986.md"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-29788f6a-2f8b-4b26-a6de-5e34e6fc4986.md, lines 6000-6119
6000: 170:     worst_lines = max(
6001: 171:         wrapped_navigation_line_count(item.label, font, text_width)
6002: 172:         for item in NAV_ITEMS
6003: 173:     )
6004: 174:     needed = worst_lines * line_height + 2 * NAV_ROW_V_PAD_PX
6005: 175:     return max(NAV_ROW_HEIGHT_MIN, needed)
6006: 176:
6007: 177:
6008: 178: class NavigationLabelDelegate(QStyledItemDelegate):
6009: 179:     """Renders navigation labels with genuine word wrapping (CR02).
6010: 180:
6011: 181:     The default ``QListWidget`` painting draws each label as a single line
6012: 182:     and clips it when it exceeds the available width — the CR02 defect on
6013: 183:     Windows font metrics ("Engineering & Repository Management" needed
6014: 184:     420 px against ~280 px available). This delegate instead paints the
6015: 185:     complete label word-wrapped inside the item rectangle and paints the
6016: 186:     row explicitly (selection fill, accent bar, hover and text colours as
6017: 187:     module constants), so that:
6018: 188:
6019: 189:     * the full, unmodified, unabbreviated label always renders — never
6020: 190:       elided, never clipped (the row height is computed to fit the worst
6021: 191:       wrapped case for the live font metrics);
6022: 192:     * the painted selection/background rect equals the item's visual rect
6023: 193:       exactly (CR01 guarantee — rows cannot overlap or bleed);
6024: 194:     * rendering is style-engine independent: identical behaviour on every
6025: 195:       platform style, driven only by font metrics and explicit colours.
6026: 196:     """
6027: 197:
6028: 198:     def __init__(self, row_height: int, parent: QWidget | None = None) -> None:
6029: 199:         super().__init__(parent)
6030: 200:         self._row_height = row_height
6031: 201:
6032: 202:     def sizeHint(
6033: 203:         self, option: QStyleOptionViewItem, index: QModelIndex
6034: 204:     ) -> QSize:
6035: 205:         """Uniform row height; the 0 width lets the item fill the viewport.
6036: 206:
6037: 207:         An explicit pixel width could exceed the item viewport (item rects
6038: 208:         are inset within the sidebar and the focus state can narrow the
6039: 209:         viewport) and trigger a horizontal scrollbar — the CR01 lesson,
6040: 210:         preserved here.
6041: 211:         """
6042: 212:         return QSize(0, self._row_height)
6043: 213:
6044: 214:     def paint(
6045: 215:         self, painter: QPainter, option: QStyleOptionViewItem, index: QModelIndex
6046: 216:     ) -> None:
6047: 217:         rect = option.rect
6048: 218:         selected = bool(option.state & QStyle.StateFlag.State_Selected)
6049: 219:         painter.save()
6050: 220:         if selected:
6051: 221:             painter.fillRect(rect, NAV_ROW_SELECTED_BG)
6052: 222:             painter.fillRect(
6053: 223:                 QRect(rect.left(), rect.top(), NAV_ROW_ACCENT_BAR_PX, rect.height()),
6054: 224:                 NAV_ROW_ACCENT,
6055: 225:             )
6056: 226:         elif option.state & QStyle.StateFlag.State_MouseOver:
6057: 227:             painter.fillRect(rect, NAV_ROW_HOVER_BG)
6058: 228:         text_rect = QRect(
6059: 229:             rect.left() + NAV_LABEL_INDENT_PX,
6060: 230:             rect.top(),
6061: 231:             rect.width() - NAV_LABEL_INDENT_PX - NAV_RIGHT_MARGIN_PX,
6062: 232:             rect.height(),
6063: 233:         )
6064: 234:         painter.setPen(NAV_ROW_SELECTED_TEXT if selected else NAV_ROW_TEXT)
6065: 235:         text = index.data(Qt.ItemDataRole.DisplayRole)
6066: 236:         if text:
6067: 237:             flags = (
6068: 238:                 Qt.AlignmentFlag.AlignLeft.value
6069: 239:                 | Qt.AlignmentFlag.AlignVCenter.value
6070: 240:                 | Qt.TextFlag.TextWordWrap.value
6071: 241:             )
6072: 242:             painter.drawText(text_rect, flags, str(text))
6073: 243:         painter.restore()
6074: 244:
6075: 245:
6076: 246: #: Restrained dark-neutral palette with a muted blue accent; native system
6077: 247: #: fonts, no external assets (Mission WB1-M01 section 2.1). CR02: the
6078: 248: #: stylesheet keeps NO ``::item`` rules — row backgrounds, the selection
6079: 249: #: accent bar and the wrapped label text are painted by
6080: 250: #: :class:`NavigationLabelDelegate` from explicit constants (CR01 forbids
6081: 251: #: QSS vertical item padding; CR02 requires delegate-driven word wrap).
6082: 252: _APP_STYLE_SHEET = """
6083: 253: QMainWindow, QWidget#central_area {
6084: 254:     background-color: #23262b;
6085: 255: }
6086: 256: QLabel {
6087: 257:     color: #e8eaed;
6088: 258:     background: transparent;
6089: 259: }
6090: 260: QLabel#page_heading {
6091: 261:     font-size: 20px;
6092: 262:     font-weight: 600;
6093: 263:     color: #f2f4f7;
6094: 264: }
6095: 265: QLabel#dashboard_identity {
6096: 266:     color: #aab2bd;
6097: 267: }
6098: 268: QLabel#section_label {
6099: 269:     color: #8f98a3;
6100: 270:     font-size: 11px;
6101: 271:     font-weight: 600;
6102: 272: }
6103: 273: QLabel[role="status"] {
6104: 274:     color: #c3cad3;
6105: 275:     font-weight: 600;
6106: 276: }
6107: 277: QLabel#dev_build_notice,
6108: 278: QLabel#status_note {
6109: 279:     color: #98a0aa;
6110: 280: }
6111: 281: QFrame[card="true"] {
6112: 282:     background-color: #2a2e34;
6113: 283:     border: 1px solid #3a3f47;
6114: 284:     border-radius: 6px;
6115: 285: }
6116: 286: QFrame#stage_card {
6117: 287:     border-left: 3px solid #c9973f;
6118: 288: }
6119: 289: QWidget#navigation_sidebar {
[Output truncated. Continue reading with offset: 6120]

---

## Assistant

_Thinking:_

The archive embeds large file contents. Finding the final plan would require many jumps. Let me instead determine the file's total line count by reading at a high offset. Try offset 12000.

**Tool: read**

**Input:**
```json
{
  "limit": 80,
  "offset": 14000,
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER\\SESSION_ARCHIVE\\2026-12-11\\session-29788f6a-2f8b-4b26-a6de-5e34e6fc4986.md"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-29788f6a-2f8b-4b26-a6de-5e34e6fc4986.md, lines 14000-14079
14000: 1527: 391: GAP-01 تا GAP-12 همچنان OPEN هستند. هیچ Provider، Feed یا Broker انتخاب نشده و EA/MT5/Strategy Tester/AutoTrading/Live execution مجاز نیست.
14001: 1528: 392:
14002: 1529: 393: ## 4. وضعیت پایدار پروژه
14003: 1530: 394:
14004: 1531: 395: - Active branch: `assistant/direct-development`
14005: 1532: 396: - Audit baseline before the current documentation checkpoint: `a080504fa369ff054ae8111703d0a919c470d2b5`.
14006: 1533: 397: - Main: protected؛ بدون مجوز صریح مالک تغییر نکند.
14007: 1534: 398: - Local Windows RP-01 Evidence Integrity baseline: 43/43 passed on commit `68dde4aa7bd074a6bb9fa1e9a835bf8c59034004`.
14008: 1535: 399: - Local Windows RP-07 Phase 5B4 implementation validation: 77/77 cross-record tests plus all required fixtures/smokes passed on commit `7f3e1f117c1ed88cd5107e74cff768551508c1c9`.
14009: 1536: 400: - RP-01 review-fix implementation: committed and locally validated 43/43 on its historical tested commit.
14010: 1537: 401: - RP-01 SourceCorrection specialist: committed and locally validated 63/63 on `a9ddd3835c72bdeb883ba65b453e9a3f6af5456b`.
14011: 1538: 402: - RP-07 Phase 5B4 corrected-manifest/correction-set resolver implementation and test-discovery fix: committed and locally validated 77/77 plus deterministic smoke gates.
14012: 1539: 403: - Review-fix post-change official aggregate validation: PASSED, 43/43 on commit `68dde4aa7bd074a6bb9fa1e9a835bf8c59034004`.
14013: 1540: 404: - Hermes: discontinued؛ خارج از معماری و گردش‌کار فعال.
14014: 1541: 405: - No provider/feed or broker selected.
14015: 1542: 406: - GAP-01 through GAP-12 remain OPEN unless separately closed with evidence.
14016: 1543: 407: - No approved provider-specific finality grammar or capability profile.
14017: 1544: 408: - No MT5 acquisition adapter, EA, Strategy Tester, AutoTrading or live-trading authorization.
14018: 1545: 409:
14019: 1546: 410: ## 5. Historical ChatGPT export — PAUSED BY OWNER (2026-11-24)
14020: 1547: 411:
14021: 1548: 412: - Status: `PAUSED`; do not resume, investigate, download, parse, modify, summarize, reclassify or schedule this work unless the owner explicitly reactivates it.
14022: 1549: 413: - The historical recovery document and its existing contents remain untouched by the 2026-11-24 company/local-operations decision package.
14023: 1550: 414: - Preserve prior recorded export-request and 18-conversation recovery context as historical state; do not infer whether the ZIP was downloaded or received.
14024: 1551: 415: - Raw export remains local/private; never upload the archive or raw conversations to either GitHub repository.
14025: 1552: 416: - This pause changes execution priority only; it does not delete or rewrite the historical record.
14026: 1553: 417:
14027: 1554: 418: ## 6. Required start sequence for successor room
14028: 1555: 419:
14029: 1556: 420: 1. Read `AI_START_HERE_AND_OPERATING_PROTOCOL_FA.md`.
14030: 1557: 421: 2. Read `QUANTFORGE_CISD_PROJECT_KNOWLEDGE_INDEX_FA.md`.
14031: 1558: 422: 3. Read this Current Session Handoff.
14032: 1559: 423: 4. Verify live GitHub HEAD on `assistant/direct-development`.
14033: 1560: 424: 5. Read `RP07_TYPED_REFERENCE_INVENTORY_AND_SEMANTIC_GAP_AUDIT.md` and the Phase 4B / 5A-2b / 5B4 contracts.
14034: 1561: 425: 7. Continue formalization of the shared Provenance consumers, SourceCapabilityProfile approval semantics, timezone-database provenance and CalendarClosure local-time/effective-interval grammar; do not implement a resolver until identity, authority, hash, scope, temporal applicability and cutoff semantics are frozen. Update the canonical progress model only when new Gate evidence is reviewed, then regenerate README.
14035: 1562: 426:
14036: 1563: 427: ## 7. Mandatory per-response continuity
14037: 1564: 428:
14038: 1565: 429: Every project-related assistant response must execute the PER-RESPONSE CHECKPOINT in the AI Operating Protocol:
14039: 1566: 430: - detect durable changes;
14040: 1567: 431: - update canonical documents where required;
14041: 1568: 432: - update this handoff whenever project state changes;
14042: 1569: 433: - aggregate related changes and verify the resulting Commit/HEAD;
14043: 1570: 434: - append Session Handoff Log only on an actual room transition;
14044: 1571: 435: - end the response with `HANDOFF_UPDATED`, `NO_PERSISTENT_CHANGE`, or `UPDATE_BLOCKED`.
14045: 1572: 436:
14046: 1573: 437: Do not claim a handoff update unless the GitHub write and resulting branch HEAD have been verified.
14047: 1574: 438:
14048: 1575: 439:
14049: 1576: 440: ## 8. Progress-model Windows validation and current audit checkpoint — 2026-11-23
14050: 1577: 441:
14051: 1578: 442: Owner-provided report confirms the progress-model validation on exact commit `91ffbcd3e20615b806889f89b56a4fdee8334fd7`:
14052: 1579: 443: - Branch: `assistant/direct-development`; HEAD matched the expected commit; working tree CLEAN.
14053: 1580: 444: - Renderer unit tests: 6/6 passed.
14054: 1581: 445: - README/model consistency: `PROJECT_PROGRESS_README_IN_SYNC`.
14055: 1582: 446: - Final marker: `PROJECT_PROGRESS_MODEL_VALIDATION_PASSED`.
14056: 1583: 447:
14057: 1584: 448: The Safe Sync transcript appeared as PowerShell formatting objects rather than readable text. This did not invalidate the independent Git state checks or subsequent test results; normalize the Sync output capture in a future runner/reporting refinement.
14058: 1585: 449:
14059: 1586: 450: The engineering completion index remains 19.5% at the current evidence snapshot. No progress percentage was increased by renderer validation: it validates the progress calculation/reporting tool, not a strategy or RP-07 completion Gate.
14060: 1587: 451:
14061: 1588: 452: GitHub comparison from the audit's historical baseline `a080504fa369ff054ae8111703d0a919c470d2b5` to `91ffbcd3e20615b806889f89b56a4fdee8334fd7` found 16 commits ahead, 0 behind. The intervening commits did not modify the normative RP-07 evidence schema or Phase 4B / Phase 5A-2a..2d contracts; the existing authority/provenance and Calendar Closure gaps therefore remain current.
14062: 1589: 453:
14063: 1590: 454: External standards scan (W3C VC Data Model v2.0, RFC 7515 JWS, RFC 3161 TSP) is recorded in the typed-reference audit as candidate building blocks only. None is adopted as a project contract. Issuer trust/authorization, scope, delegation, revocation and point-in-time validity remain separate from signature integrity and timestamp proof.
14064: 1591: 455:
14065: 1592: 456: ### Immediate next work package
14066: 1593: 457:
14067: 1594: 458: Prepare a source-neutral, role-aware Authority Evidence and Provenance contract proposal, including:
14068: 1595: 459: 1. independent proof of evidence integrity/authenticity;
14069: 1596: 460: 2. issuer/approver authorization and delegation under a governed trust basis;
14070: 1597: 461: 3. role-specific subject, feed/venue/instrument/time and effective-time scope;
14071: 1598: 462: 4. publication, acquisition/receipt, availability and cutoff semantics;
14072: 1599: 463: 5. distinct treatment for RegistryArtifactBase, SourceCapabilityProfile.approval_provenance, DatasetManifest.provenance, and timezone-database publisher provenance.
14073: 1600: 464:
14074: 1601: 465: In parallel, prepare (but do not implement) the Calendar Closure relationship and local-time grammar proposal. Keep resolver changes blocked until both contracts are frozen and exact target identity/hash recipes are approved.
14075: 1602: 466:
14076: 1603: 467: No Provider, Broker or Feed is selected. GAP-01 through GAP-12 remain OPEN. No EA, MT5, Strategy Tester, AutoTrading or live-execution authorization is implied.
14077: 1604: 468:
14078: 1605: 469:
14079: 1606: 470: ## 9. بسته فعال Authority Evidence & Calendar Closure — 2026-11-23
[Output truncated. Continue reading with offset: 14080]

---

## Assistant

_Thinking:_

The archive is huge (likely 20k+ lines). Searching for the final plan manually is impractical. I'll base Revision 5 on:
- Mission v0.1.0 (authoritative technical spec; 22 ACs; 26 paths).
- Verified source: job_registry imports diagnostics/Qt; navigation; capability registry; job_models transitions; controller behaviors (including exact INDETERMINATE shapes).
- The 16 correction directives in the user prompt, which are precise and self-contained.
- Addendum status/CI debt facts given.

I need to also verify owner approval record version and current handoff version, to cite evidence. Let me read the Owner Approval doc (headers) and the current handoff §96. Maybe also diagnostics.py header for Qt import verification.

Let me read diagnostics.py first 40 lines, owner approval, and handoff sections.

**Tool: read**

**Input:**
```json
{
  "limit": 45,
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\src\\quantforge_workbench\\diagnostics.py"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\diagnostics.py, lines 1-45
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
[Output truncated. Continue reading with offset: 46]

**Tool: read**

**Input:**
```json
{
  "limit": 60,
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER\\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_OWNER_APPROVAL_FA.md"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_OWNER_APPROVAL_FA.md, lines 1-60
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
[Output truncated. Continue reading with offset: 61]

---

## Assistant

_Thinking:_

Good. I have enough canonical facts. Let me also inspect main_window.py and job_center_page.py relevant behavior (close guard, SESSION_NOTICE_TEXT, object names) and tests for UI constraints, because A5/A6 and message contract matter. Also I need to know exact existing text constants for SESSION_NOTICE_TEXT.

Let me read main_window.py (maybe long) and job_center_page.py.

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

---

## Assistant

_Thinking:_

Now job_center_page.py — to see SESSION_NOTICE_TEXT and object names, and persistence badge requirements.

**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\src\\quantforge_workbench\\ui\\pages\\job_center_page.py",
  "limit": 120
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\ui\pages\job_center_page.py, lines 1-120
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
[Output truncated. Continue reading with offset: 121]

---

## Assistant

_Thinking:_

Good. I have enough for messages and A5.

Now I should confirm the tests directory inventory (to know what tests exist and whether new test files count). Also pyproject for dependency claim. Quick check of tests/workbench listing.

**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\tests\\workbench"
}
```

Read directory C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\tests\workbench, entries 1-8
__pycache__\
__init__.py
test_capability_registry.py
test_diagnostics.py
test_job_center_page.py
test_job_controller.py
test_job_models.py
test_ui_smoke.py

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

Now I have verified key facts. I should check the current handoff header/version and §96 to cite status accurately. Reading the whole handoff may be huge; read first 40 lines and maybe locate §96. But I can cite without claiming local sync. Let me read the first ~30 lines for version, and check §96 existence via later offsets? Not essential. I'll cite Addendum v1.0.2 and Owner Approval v1.2.0 which I verified locally.

I also should verify job_models INDETERMINATE behaviors to ground §7:
- PREPARED failure: controller `_on_worker_failed` from PREPARED → INDETERMINATE with finished_at=now, duration_seconds=None, started_at not passed (remains None). ✔
- PREPARED unexpected success (`_on_worker_succeeded` with state PREPARED): INDETERMINATE with started_at=run.started_at or now, duration=duration (could be None since _elapsed None) → started non-NULL, duration NULL. ✔
- RUNNING interrupted recovery: started non-NULL, duration NULL (recovery sets duration NULL).
- RUNNING unexpected thread termination (`_on_thread_finished`): started non-NULL, duration elapsed real non-negative. ✔
Impossible: started NULL + duration non-NULL. Good.

Also note JobRun INDETERMINATE model only requires finished_at and no result; doesn't forbid duration without started. So DB CHECK adds started_at_utc IS NOT NULL OR duration_seconds IS NULL.

Now, the plan. I must produce a complete revised plan with:
- Evidence/canonical version matrix, evidence labels.
- Corrections matrix (Rev4 → Rev5).
- Architecture & dependency direction with job_registry exception.
- Exact schema v1 with corrected SQL constraints (GLOB fix, version typeof, entity_id UUID check, INDETERMINATE check).
- All 8 event payload schemas and exact transition pairs.
- Settings (5 keys), versioned JSON and A2.
- Transaction matrix (atomic sequences).
- Storage gate semantics with three cases A/B/C transition table.
- Failure matrix.
- Audit corrupt payload behavior.
- Composition rules (production services before QApplication/window).
- Startup error code exact set of eight.
- UI message contract with literal strings.
- 22 AC traceability table (unchanged ids/scope/meaning).
- 26 path matrix with full repo-relative paths, responsibilities, API, deps, ACs, tests, invariants.
- Tests plan including class name validation, length 1/2/256, 257 reject, etc.
- Stop conditions.
- CI debt separate.
- Evidence labels.
- Final exact statement.

Important constraint: no false claims. I have not run anything. Local HEAD UNVERIFIED. Remote anchor ALICE-VERIFIED. 26 paths from Mission are verified present in doc (HISTORICAL/APPROVED scope). I verified job_registry imports (VERIFIED at local checkout, though local HEAD identity UNVERIFIED — I should say "VERIFIED by source inspection at the local checkout; commit identity UNVERIFIED"). Be careful: I read files; the content is evidence of the local working tree, but I don't know the commit. I'll label as "VERIFIED (source inspection of local checkout; commit identity UNVERIFIED)".

Now let me think through the technical design carefully so the plan is internally consistent.

## Schema v1 design

DB path: %LOCALAPPDATA%\QUANTFORGE\Workbench\workbench.sqlite3. Validate LOCALAPPDATA exists, absolute, not under repo. Use os.environ read only at composition.

Tables: job_runs, settings, audit_events.

### job_runs
Columns:
- run_id TEXT PRIMARY KEY, canonical UUID (36 lowercase hyphenated) — CHECK length 36 and GLOB pattern? Better: store canonical lowercase UUID and check with GLOB '[0-9a-f]...' pattern. But SQL GLOB is the only pattern primitive. We can enforce `length(run_id)=36 AND run_id GLOB '[0-9a-f][0-9a-f]...'` — that's 32 chars plus 4 hyphens; verbose but doable. Alternative: CHECK length=36 and 4 hyphens at positions... SQLite lacks substr-based? Actually can use `substr(run_id,9,1)='-'` etc. Simplest: CHECK (
 length(run_id)=36
 AND substr(run_id,9,1)='-' AND substr(run_id,14,1)='-' AND substr(run_id,19,1)='-' AND substr(run_id,24,1)='-'
 AND run_id NOT GLOB '*[^0-9a-f-]*'
 AND length(replace(run_id,'-',''))=32
)
But `NOT GLOB '*[^0-9a-f-]*'` permits extra hyphens; length 36 + 4 fixed positions + 32 hex-ish chars where remaining 32 must satisfy NOT GLOB of [^0-9a-f-] → could still be '-' at other positions. Then length(replace(...))=32 and total 36 with 4 hyphens fixed means exactly 4 hyphens, so remaining 32 are hex. Good. Python validates with uuid.UUID and str(value)==canonical.

- job_id TEXT NOT NULL CHECK (job_id = 'workbench.runtime_diagnostics') — but maybe future jobs? Mission M03 fixed one job. Schema v1 can allow nonempty identifier but the registry has one. To avoid over-constraining (and future schema changes), use validated identifier check: `length BETWEEN 1 AND 128 AND NOT GLOB '*[^A-Za-z0-9_.]*' AND GLOB '[A-Za-z_]*'`. But simpler: job_id = 'workbench.runtime_diagnostics'. Hmm, the plan should support actual M03. Fixed identity is part of AC-008 "fixed job/version identity". I'll constrain job_id to the single approved id in v1? That's tight but truthful; any new job requires schema revision. Mission says "fixed job/version identity". I'll define job_id as identifier-safe ≤128 and note v1 production writes only the one id; maybe enforce NOT empty and safe chars. Better to avoid future schema bump requirement? Mission says no schema changes beyond v1. A check allowing identifier-safe strings is safe.

Let me use:
CHECK (length(job_id) BETWEEN 1 AND 128 AND job_id NOT GLOB '*[^A-Za-z0-9_.]*' AND job_id GLOB '[A-Za-z_]*')
Wait `job_id GLOB '[A-Za-z_]*'` means first char letter/underscore and '*' arbitrary remainder — combined with NOT GLOB invalid charset, the whole string is constrained to charset. That's the fix pattern. Good — but this still allows first char check. For one-char identifier, `[A-Za-z_]*` matches first char then zero chars → accepted. Good (this is exactly the corrected pattern; Rev4's `[A-Za-z_][A-Za-z0-9_]*` was wrong because second bracket requires a second char).

- job_version TEXT similar, length 1..32, safe charset [0-9A-Za-z._-]? Keep identifier-ish plus dots: `NOT GLOB '*[^A-Za-z0-9._-]*'` and `GLOB '[A-Za-z0-9_]*'`? Version starts with digit ("1.0.0"), so first-char class must allow digits. Just require length 1..32 and charset `[0-9A-Za-z._-]` via NOT GLOB, plus nonempty. That's full-string constrained by NOT GLOB and length ≥1.
- state TEXT NOT NULL CHECK (state IN ('PREPARED','RUNNING','PASSED','FAILED','BLOCKED','INDETERMINATE')).
- created_at_utc TEXT NOT NULL canonical UTC ISO-8601 `YYYY-MM-DDTHH:MM:SS.ffffffZ` (27 chars) — CHECK length=27 AND substr(...,20,1)='Z' AND NOT GLOB invalid chars? We can define canonical codec and DB check length + 'Z' + positions of '-' 'T' ':' '.'; plus no wall-clock ordering constraints.
- started_at_utc TEXT NULL — same canonical UTC format when not null.
- finished_at_utc TEXT NULL.
- duration_seconds REAL NULL CHECK (duration_seconds IS NULL OR duration_seconds >= 0.0).
- result_json TEXT NULL — closed typed JSON, versioned.
- summary TEXT NOT NULL CHECK (length BETWEEN 1 AND 256? Actual M03 summaries are longer (~60-90). Let's compute longest: "Runtime Health: NOT READY — PASS: 5, UNKNOWN: 0, FAIL: 0" ~ 57. BLOCKED ~ 50. INDETERMINATE ~ 60. 256 is safe. Also summary is fixed code text, not user input. Constraint 1..512 to be safe. But strictness: summary generated by fixed constants only; DB check length 1..512.
- error_detail TEXT NOT NULL DEFAULT '' CHECK (
   error_detail = '' OR (
     length(error_detail) BETWEEN 1 AND 256
     AND error_detail GLOB '[A-Za-z_]*'
     AND error_detail NOT GLOB '*[^A-Za-z0-9_]*'
   )
)
This is the corrected constraint. Note: empty allowed for PASSED/BLOCKED/PREPARED/RUNNING/INDETERMINATE; nonempty required for FAILED. Add state-specific CHECKs:
- PREPARED: started IS NULL AND finished IS NULL AND duration IS NULL AND result_json IS NULL AND error_detail=''
- RUNNING: started NOT NULL AND finished IS NULL AND duration IS NULL AND result_json IS NULL AND error_detail='' (M03 RUNNING has no error detail)
- PASSED: started NOT NULL AND finished NOT NULL AND duration NOT NULL AND result_json NOT NULL AND error_detail=''
- FAILED: started NOT NULL AND finished NOT NULL AND duration NOT NULL AND result_json IS NULL AND error_detail<>'' (and identifier-safe via column check)
- BLOCKED: started IS NULL AND finished NOT NULL AND duration IS NULL AND result_json IS NULL AND error_detail=''
- INDETERMINATE: finished NOT NULL AND result_json IS NULL AND (started_at_utc IS NOT NULL OR duration_seconds IS NULL)

Wait: does M03 INDETERMINATE ever carry nonempty error_detail? `_on_worker_failed` PREPARED branch sets no error_detail (defaults stays ""), `_on_thread_finished` no error. So error_detail='' for INDETERMINATE. Could add. But be careful: transition_run from PREPARED keeps error_detail="" since PREPARED had "". Yes. So INDETERMINATE error_detail=''. I'll include it? It adds compatibility risk only if some path sets it. All INDETERMINATE paths don't. Include `error_detail=''` maybe. But avoid overconstraining; the plan can state exact and tests. I'll include for consistency with "never store raw exception messages" and actual behavior. Hmm, the Rev 5 instruction only requires additional check started-or-duration-null. Adding error_detail='' is safe given verified paths. I'll include it and note source evidence.

- Job identity immutability trigger: BEFORE UPDATE OF run_id, job_id, job_version, created_at ON job_runs RAISE(ABORT). Also terminal finality + legal transitions trigger. Could combine into one trigger for UPDATE: 
  - RAISE if OLD.state in terminal
  - RAISE if (OLD.state,NEW.state) not in legal pairs
  - identity fields unchanged.
SQLite can express with WHEN clauses. Use 2 triggers? Inventory:
  1. job_runs_identity_immutable (BEFORE UPDATE OF run_id, job_id, job_version, created_at)
  2. job_runs_legal_transition (BEFORE UPDATE OF state WHEN invalid pair or OLD terminal)
  3. job_runs_no_delete (BEFORE DELETE)
  4. audit_events_no_update (BEFORE UPDATE)
  5. audit_events_no_delete (BEFORE DELETE)
Maybe combine 1&2; but exact inventory better as separate with distinct responsibility. That's 5 triggers (Rev3 had 4). Explain why 5th added (identity immutability separate) or combine identity into transition trigger to keep 4. Mission requires "identity immutability" and "no Job history deletion" and "terminal-state rewrites/illegal edges". Could do:
  - BEFORE UPDATE ON job_runs (single trigger covering identity immutability, terminal finality, legal transition)
  - BEFORE DELETE ON job_runs
  - BEFORE UPDATE ON audit_events
  - BEFORE DELETE ON audit_events
= 4 triggers. That matches Rev3's 4 but we must "re-verify rather than blindly copy." I'll define 4 triggers with exact responsibilities, with the job_runs UPDATE trigger containing three OR'd WHEN conditions. Actually SQLite trigger WHEN can be complex boolean. Fine. Or use a SELECT CASE RAISE inside trigger body. Simpler: 
CREATE TRIGGER trg_job_runs_update_guard
BEFORE UPDATE ON job_runs
FOR EACH ROW
WHEN NEW.run_id <> OLD.run_id
  OR NEW.job_id <> OLD.job_id
  OR NEW.job_version <> OLD.job_version
  OR NEW.created_at_utc <> OLD.created_at_utc
  OR OLD.state IN ('PASSED','FAILED','BLOCKED','INDETERMINATE')
  OR NOT (
    (OLD.state='PREPARED' AND NEW.state IN ('RUNNING','INDETERMINATE'))
    OR (OLD.state='RUNNING' AND NEW.state IN ('PASSED','FAILED','INDETERMINATE'))
  )
BEGIN SELECT RAISE(ABORT,'illegal job run update'); END;
Good.

No DELETE anywhere (history retained); trigger rejects.

Indexes:
- idx_job_runs_created_at on (created_at_utc DESC) or just created_at_utc for newest-50 hydration. Also run_id PK auto index.
- idx_job_runs_state on (state) for recovery candidate selection (PREPARED/RUNNING).
- idx_audit_events_occurred_at on (occurred_at_utc DESC, event_id DESC) for newest-200 viewer ordering.
- Unique index on audit event_id (or PK).
- settings PK key.
That's 3 indexes? idx_job_runs_created_at_at, idx_job_runs_state, idx_audit_events_occurred_at. Plus settings PK implicit. Good = 3 indexes.

### settings
Columns:
- key TEXT PRIMARY KEY CHECK (key IN (5 keys))
- value_json TEXT NOT NULL (canonical JSON text)
- value_version INTEGER NOT NULL CHECK (typeof(value_version)='integer' AND value_version >= 1)
- updated_at_utc TEXT NOT NULL canonical.
Maybe no value_schema_version extra. The JSON itself is `{"schema":1,"value":...}`? The instruction says "Settings value_version must be stored as an actual SQLite integer" → column value_version. JSON representation: versioned JSON value. Mission §3.2 "Versioned JSON values". Design: value_json stores JSON object `{"schema":1,"value":<typed>}`; value_version column is 1. Hmm duplication. Could define value_json as just the JSON-encoded typed value, and value_version column as the version of the encoding. That's simpler and satisfies "versioned JSON values" via an explicit version column. But Rev4 likely defined `{"schema_version":1,"value":...}`. The instruction says "Settings versioned JSON and A2" and "Settings value_version must be stored as an actual SQLite integer, not merely a value comparable with 1." So there is a value_version column, and JSON encoding may be `{"schema":1,"value":...}`. To be safe and explicit, I'll define:
  - value_json = canonical JSON object with exactly keys {"schema_version", "value"}? Then value_version duplicates. Alternatively value_json = canonical JSON of the typed value only, with value_version column carrying the schema version. This avoids duplication and ambiguity. I'll choose: value_json is strict canonical JSON text of the typed value (no wrapper), value_version is the integer encoding version (=1). Decoder rejects if value_version != 1 or typeof not integer; parses JSON strictly with json.loads, rejects non-finite, rejects bool where int expected, etc.

But "versioned JSON values" — the row is a versioned value (version column + JSON payload). Fine. I'll clearly reconcile this with Mission language.

A2 semantics:
- Missing row → code default for read; but does it seed? Mission says fresh DB migration/seeding. Design: migration seeds all five keys with defaults atomically at schema v1 creation, each with value_version=1 and updated_at. Then "missing row" after v1 creation is an invariant violation (corrupt/incomplete) and fails closed—not default? The instruction earlier: "A genuinely missing setting key may use its code-defined default." Hmm, Revision 4 directive said missing key may use default. Rev 5 doesn't contradict. But seeded DB means missing key only if tampering. To keep A2: if the settings table has no row for a key, use code-defined default? That risks masking corruption. The prior directive explicitly allows genuinely missing key → default. I'll define: on a database that has completed v1 migration, all five rows are seeded; a missing row is treated as absent and the code default is used for reads, and the missing row is not written silently during read. Hmm but "invalid existing records must NEVER be silently replaced with defaults". A missing row is not an invalid record. I'll allow default read but log no audit. Actually safer: default read only for a key that was never persisted, and the service does not auto-insert. On next explicit settings save, the row is inserted/updated with audit. That's coherent.

- Malformed JSON → fail closed: raise typed SettingsDecodeError, never substitute default, never overwrite, mark runtime settings read failure (see corrupt persisted data case C: DEGRADED, no writes; viewer still shows defaults? No—must not display fabricated values as saved). Define the settings dialog disables editing and shows a fixed warning; storage DEGRADED.
- Unsupported value/schema version → fail closed.
- Wrong JSON type → fail closed (bool vs int distinction: `isinstance(True,int)` is True in Python, so explicit `type(value) is bool`).
- Range/enum invalid → fail closed.
- Enum last_selected_nav_id validated against the fixed ten-ID set (built in domain/settings.py, not imported from UI).
- Window dims 1024..3840, 640..2160.

### audit_events
Columns:
- event_id TEXT PRIMARY KEY canonical UUID.
- occurred_at_utc TEXT NOT NULL canonical.
- event_type TEXT NOT NULL CHECK IN (8 types).
- entity_type TEXT NOT NULL CHECK IN ('application','job_run','settings').
- entity_id TEXT NOT NULL with cross-field CHECK:
  - entity_type='application' AND entity_id='workbench'
  - entity_type='job_run' AND canonical UUID (length 36 + hyphens + hex + replace length 32)
  - entity_type='settings' AND entity_id IN (five keys)
- payload_schema_version INTEGER NOT NULL CHECK (typeof(...)='integer' AND >=1) — likely =1.
- payload_json TEXT NOT NULL canonical JSON object.

Event type ↔ entity_type mapping:
- application.started/closed → ('application','workbench')
- settings.changed → ('settings', key)
- job.prepared/started/blocked/finished/recovered_indeterminate → ('job_run', run_id)
Add CHECK for mapping:
(event_type IN ('application.started','application.closed') AND entity_type='application')
OR (event_type='settings.changed' AND entity_type='settings')
OR (event_type IN ('job.prepared','job.started','job.blocked','job.finished','job.recovered_indeterminate') AND entity_type='job_run')

Triggers: no UPDATE, no DELETE.

Viewer: newest 200 ordered by occurred_at_utc DESC, event_id DESC (stable tiebreak). Requires index.

### JSON payload schemas (8)

1. application.started: {"app_version": str, "started_at_utc": str}? occurred_at already. Keep minimal closed set: {"schema":1,"app_version":<str ≤32>}. Maybe also "storage_status":"AVAILABLE"? No, don't claim. Use {"app_version": str}. Payload schema version column=1.
2. application.closed: {"app_version": str, "storage_status": "AVAILABLE"|"DEGRADED"}? At close, only write if gate allows, so AVAILABLE. Keep {"app_version": str}.
3. settings.changed: {"key": <one of five>, "value_version": int>=1, "new_value": <typed safe value>}. Never old secret; values are non-sensitive. Could include old_value? Not needed.
4. job.prepared: {"job_id": str, "job_version": str, "summary": str?} Keep {"job_id","job_version"}.
5. job.started: {"job_id","job_version","from_state":"PREPARED","to_state":"RUNNING"}.
6. job.blocked: {"reason_code": "ACTIVE_RUN"|"UNKNOWN_JOB", "job_id": str} — verify actual source paths. M03 controller: `_definition_for(job_id)` returns None if not found or if multiple and None. Production has one job and calls start_run() with no arg → definition exists. BLOCKED_ACTIVE for active. BLOCKED_PRECONDITION when definition None (unknown id or ambiguous). Mission directive: use only source-verified codes ACTIVE_RUN and UNKNOWN_JOB if supported. Source supports unknown job id path (`get_job`/`_definition_for`). We can map: active → ACTIVE_RUN; definition None → UNKNOWN_JOB (covers unknown job id and non-single registry under test injection). No new preconditions.
7. job.finished: {"job_id","job_version","from_state","to_state","duration_seconds": number|null,"error_class": str?}. exact pairs only. error_class present only for FAILED? Closed schema could have "error_class" omitted for non-failed. To keep closed key set per pair, define:
   - PREPARED→INDETERMINATE: keys {job_id,job_version,from_state,to_state}
   - RUNNING→PASSED: + {"duration_seconds": float≥0}
   - RUNNING→FAILED: + {"duration_seconds":float≥0,"error_class":identifier}
   - RUNNING→INDETERMINATE: + {"duration_seconds":float≥0} (thread termination) 
   Wait RUNNING→INDETERMINATE can occur in two shapes: `_on_worker_succeeded` malformed result while RUNNING (started non-null, duration real), `_on_worker_failed`? from RUNNING goes FAILED. `_on_thread_finished` (duration real). So duration real for RUNNING→INDETERMINATE. Include duration number.
   But the DB INDETERMINATE from PREPARED → duration NULL, started NULL. Good.
8. job.recovered_indeterminate: {"job_id","job_version","prior_state":"PREPARED"|"RUNNING","recovered_at_utc":...}. Since occurred_at exists, skip recovered_at. Keys {job_id,job_version,prior_state}. Note: no fabricated duration/result.

All payloads validated strictly: exact key set, exact types, string length bounds, canonical UUID, no extra keys. `json.dumps(..., sort_keys=True, separators=(",",":"), ensure_ascii=True, allow_nan=False)`.

`error_class` uses same re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]{0,255}') as error_detail. Note Python exception class names can be like `_MyError`? Underscore start allowed. Names with Unicode? Python identifiers may be Unicode, but our regex restricts to ASCII letters/digits/underscore; actual production exceptions are ASCII class names. If a class name fails, do not truncate; treat as internal invariant violation → FAILED record can't be persisted → payload failure case B → storage DEGRADED, in-memory outcome preserved as NOT_SAVED. Good.

### A1 startup error codes (exactly 8)

Define one canonical constant tuple STARTUP_ERROR_CODES used by app mapping, tests, matrix:
1. `STARTUP_STORAGE_PATH_INVALID` — LOCALAPPDATA missing/unsafe/not absolute/inside repo.
2. `STARTUP_DATABASE_OPEN_FAILED` — sqlite3 open/permission failure.
3. `STARTUP_PRAGMA_VERIFICATION_FAILED` — required pragma read-back mismatch.
4. `STARTUP_SCHEMA_VERSION_UNSUPPORTED` — user_version > 1.
5. `STARTUP_SCHEMA_MIGRATION_FAILED` — migration/bootstrap failure (includes rollback).
6. `STARTUP_RECOVERY_FAILED` — interrupted-run recovery transaction failure.
7. `STARTUP_INTEGRITY_CHECK_FAILED` — PRAGMA integrity_check / foreign schema conflict / unexpected objects.
8. `STARTUP_STORAGE_UNEXPECTED_FAILURE` — any other storage exception at startup, no raw detail.

Exactly eight. Each maps to one fixed stderr line:
`QUANTFORGE Workbench startup failed [CODE]: <fixed safe text>` and exit code 1 (nonzero). No OS/path/SQLite text. A1 matrix uses exactly these eight; tests assert set equality and length 8; tests assert no eighth/fifth? Keep count statement "exactly eight" everywhere.

Wait: "Foreign existing tables on version 0" → should be STARTUP_INTEGRITY_CHECK_FAILED. "Corrupt DB" → open or integrity check. Map:
- sqlite3.DatabaseError "file is not a database" → STARTUP_INTEGRITY_CHECK_FAILED (or OPEN_FAILED). Define detection order: open → pragma → integrity → version; map accordingly. I'll specify.

Exit codes: nonzero = 1 for all startup failures; no window shown. Maybe distinct codes? Keep single nonzero 1 to avoid leaking; but A1 might have distinct exit codes. Simplicity: exit code 1.

### Storage gate

StorageStatus enum: AVAILABLE / DEGRADED / UNAVAILABLE.
- AVAILABLE: reads/writes allowed.
- DEGRADED: writes disabled; safe reads allowed (existing persisted history display + audit viewer reads if they succeed), UI warning shown; no upgrade back to AVAILABLE in the same session; next startup fresh process may try again.
- UNAVAILABLE: startup failure path only (app exits nonzero) or a runtime read path that cannot function? Need clarity: At runtime, after a write failure we use DEGRADED, not UNAVAILABLE. UNAVAILABLE is used during startup composition before success, and if the connection is lost/closed. Since startup failures exit, UNAVAILABLE is mostly a pre-start state and a terminal runtime state if the DB connection becomes unusable (e.g., sqlite error on read). Define:
  - AVAILABLE → DEGRADED: any classified internal persistence/payload failure (write/commit, invariant violation, decode of corrupt persisted data).
  - AVAILABLE → UNAVAILABLE: only startup composition failure (app exits) or an unrecoverable connection-level error; no UI window in startup case.
  - DEGRADED never returns to AVAILABLE in-session.
  - UNAVAILABLE never transitions to anything.
All runtime UI cases: DEGRADED.

Three cases:
A. Invalid operator input (settings value/type/range, nav id, window size, unknown key): validate in Python before opening transaction; no DB write, no audit, no gate change; show fixed field-level message. Storage stays AVAILABLE.
B. Internal persistence invariant violation (e.g., error_class regex fails, JSON serialization failure, CHECK would fail, UUID invalid generated—shouldn't happen): reject before executing SQL (validate first); never truncate/coerce; treat as internal payload failure; gate → DEGRADED; subsequent writes disabled; operator sees safe storage warning; in-memory job outcome preserved as NOT_SAVED.
C. Corrupt existing persisted data (settings JSON, job result JSON, audit payload): never overwrite/repair/substitute; fail closed; gate → DEGRADED (or startup fail-closed for startup recovery corruption). Preserve startup fail-closed behavior: corrupt persisted data discovered during startup hydration/recovery → startup aborts nonzero (STARTUP_INTEGRITY_CHECK_FAILED or STARTUP_RECOVERY_FAILED) before window. Runtime viewer read of corrupt audit payload → keep app open, show viewer failure, gate DEGRADED, no writes, no retry. Corrupt job result at runtime viewer/hydration? At runtime hydration on startup is startup path → abort. If hydration happens post-start? Define hydration at startup only.

Transition table columns: case, detection point, DB/SQL, audit, gate before→after, writes after, UI, process.

### Audit corrupt payload read

- Strict parse every selected event row (newest 200 query); do not skip/omit silently.
- If any payload is malformed/unsupported/type-invalid: viewer does not render untrusted payload; show fixed warning "Audit log could not be read safely. No events are displayed." Hmm preserve newest-200 requirement: if one corrupt among valid, do we show valid ones? Instruction: "No silent omission or repair" and "tests for one corrupt event among otherwise valid events." Options: fail the entire viewer read (all-or-nothing) — safest, no silent omission. Display warning; no events shown. Gate → DEGRADED; app remains open; no write retry; no audit write.
- Alternatively show valid events plus a banner that one is unreadable, which is not silent omission. But "no untrusted payload rendering" and "safe viewer failure/warning". All-or-nothing is stricter and simpler. I'll specify all-or-nothing: atomic read + validate all 200; on any invalid, fail the view closed, show fixed warning, no partial list, DEGRADED, app stays open, no retry. Document that valid events remain stored and unmodified; immutability preserved.
- Storage becomes DEGRADED (not UNAVAILABLE) because app remains open and no further writes.
- Newest-200 selection unchanged.

### Composition

app.run():
1. Resolve LOCALAPPDATA + db path (validation).
2. Construct persistent WorkbenchServices (opens DB, migrates, recovers, seeds settings) BEFORE QApplication.
3. On any failure: print fixed stderr line with code, return 1; no QApplication/window.
4. Create QApplication, then MainWindow with services (explicit production wiring).
5. Show, exec; on close, best-effort application.closed only if gate AVAILABLE; failure → warn but close.
Test seam: `run(argv, *, services_factory=None)`? Any injection seam must be explicit and separate from production default. Better: `create_main_window(*, job_controller=None, workbench_services=None)` already has job_controller seam; add explicit keyword-only `services` seam in app.create_main_window / WorkbenchMainWindow, default None → production constructs? But production must never accidentally omit services. Design:
- `app.run(argv, *, services_factory: Callable[[], WorkbenchServices] = build_production_workbench_services)` — default is production; omission can't be accidental.
- `build_production_workbench_services()` is the only production factory.
- `create_main_window(parent=None, *, services: WorkbenchServices)` — required keyword, no default, so omission is a TypeError. But existing tests call `create_main_window()`? Check test_ui_smoke maybe. The allowlist includes modifying test_ui_smoke and app.py. But other existing tests may construct `WorkbenchMainWindow()` directly; that's the permissible memory-only isolated test path. If `WorkbenchMainWindow.__init__` keeps `job_controller=None` default and adds `workbench_services: WorkbenchServices | None = None`, then direct construction remains memory-only for isolated tests. Production path always passes services and a controller wired to services. And to prevent accidental omission in production: `app.create_main_window` requires `services`. app.run uses the production factory. Good.
- Direct memory-only MainWindow/JobController construction remains for existing isolated tests (documented), and must not show persistence badges.

### Controller persistence integration

JobController gets optional `persistence: JobPersistencePort | None`. Production passes persistent adapter. Memory-only default remains for isolated tests? The Mission says no silent memory-only fallback in production; injection default in the class is a test seam, composition guarantees production passes it. That's acceptable if app.run always constructs services and passes. But "No persistent failure can silently fall back to memory-only mode": if services construction fails, app exits; if a write fails, gate DEGRADED, controller keeps truthful in-memory outcome and marks NOT_SAVED — no fallback.

PREPARED commit-before-worker ordering:
- Validate/prepare run record.
- Persist PREPARED row + job.prepared event in one transaction; on success set SAVED.
- Only then append to in-memory history? Instruction §4.3 says define exact sequence relative to history append, persistence state, _active_run_id, _launch_worker; no in-memory history row falsely representing persisted run on failure.
Proposed:
1. Create record (PREPARED).
2. `persistence.commit_prepared(run)` (atomic row+event). 
3. On failure: do not append history, do not set active id, do not launch. Return a "start rejected" result? But `start_run` returns JobRun. We need a truthful in-memory record? The directive says no in-memory history row falsely representing a persisted run. Could append a transient BLOCKED? No—BLOCKED means start not active. Hmm A1/A4: On PREPARED failure, "No database run row. No in-memory history row falsely representing a persisted run. No worker launch..." It doesn't forbid an in-memory record with NOT_SAVED, but revision 4 ambiguity. I'll define: no JobRun is appended to history; the page shows a fixed inline start-rejection message and no new row. Return None? Changing public API from JobRun to JobRun|None affects tests. Alternative: return a transient record not appended? The controller API `start_run` returns JobRun. Existing tests expect a record appended for BLOCKED active. For PREPARED persistence failure, a return of `None` is clearer but modifies API. The allowlist permits modifying job_controller and its tests. Mission doesn't mandate start_run's return type. I'll define `start_run(...) -> JobRun | None`: None only when the initial PREPARED persistence transaction fails (no run started). Page shows START_REJECTED_MESSAGE. This is a bounded, explicit contract change; note it must be reflected in modified tests.
But is returning None too disruptive? Existing tests likely assert returned record for normal/blocked. Only failure path new. Fine.
- On success: append history (SAVED), set `_active_run_id`, then `_launch_worker`.
- `_active_run_id` only set after commit, so a failed PREPARED leaves no active run and window can close.

Subsequent transitions:
- `_on_worker_started`: compute RUNNING record; persist row UPDATE + job.started event atomically; if success SAVED and replace history; if failure: still replace in-memory with truthful RUNNING (NOT_SAVED), gate DEGRADED, warning; continue worker? The task is already running; do not kill it. Keep truthful in-memory outcome. If gate degraded before worker started? Writes disabled means later terminal event can't persist; still update in-memory truthfully as NOT_SAVED.
- `_on_worker_succeeded/_failed/_on_thread_finished`: same pattern: build terminal record; if gate AVAILABLE attempt atomic write; on success SAVED; on failure NOT_SAVED + DEGRADED; always replace in-memory.
- Hydration at startup: load newest 50 rows; validate; set SAVED. Older remain.
- BLOCKED records: `_record_blocked` currently appends in-memory. Persistence: INSERT BLOCKED + job.blocked atomic; failure → in-memory BLOCKED with NOT_SAVED, DEGRADED. BLOCKED is INSERT-only (no transition into BLOCKED from a persisted run).
- Persistence badge per record: SAVED / NOT_SAVED / None (memory-only). Never SAVED unless commit succeeded.

### Recovery

At startup after migration, before window:
- Select rows state IN ('PREPARED','RUNNING') ordered by created_at_utc, run_id.
- For each, in ONE transaction (guard with `WHERE state IN (...)` and check rowcount == expected): UPDATE to INDETERMINATE with finished_at_utc=now, duration_seconds=NULL, started_at_utc unchanged (NULL for PREPARED; non-null for RUNNING), result_json NULL, error_detail='', summary=INDETERMINATE_SUMMARY; INSERT job.recovered_indeterminate event with prior_state.
- If any update affects 0 rows (concurrent/unknown) → rollback all, startup abort STARTUP_RECOVERY_FAILED.
- Full rollback on error; no auto-run/resume/retry.
- A PREPARED transaction that never committed has no row → nothing to recover.
- Recovery writes use gate AVAILABLE and are part of startup; any failure exits before window.

### Settings save

- Validate input (case A) → no transaction on invalid.
- Begin immediate transaction; upsert settings row + insert settings.changed event; commit.
- On commit failure: rollback, gate DEGRADED, keep previous persisted value active in UI, show SETTINGS_SAVE_FAILED_MESSAGE, no success.
- On success: UI shows new value; audit event.
- last_selected_nav_id validated against fixed ten-ID set in domain/settings.py (7 capability IDs derived from CAPABILITIES + 3 literals 'dashboard','job_center','system_status'). Domain imports capability_registry (domain→domain, Qt-free). Good: capability_registry has no Qt. Yes.
- UI parity test in tests imports both `domain.settings` and `ui.navigation` and asserts equality/order. Production domain/app must not import ui.

Wait: navigation order is Dashboard, Job Center, 7 capabilities, System Status. The combined fixed set is exactly ten IDs; the test compares set (and perhaps order list). Domain can define the canonical order as a tuple: ('dashboard','job_center', *capability_ids(), 'system_status'). That's a fixed ten-entry order used for validation; regression test compares to [item.nav_id for item in NAV_ITEMS]. This makes domain mirror order without importing UI. Good.

### UI messages (literal)

Provide constants (in ui/dialogs/settings_dialog.py, audit_log_dialog.py, main_window.py, job_center_page.py as appropriate; maybe a shared module? Can't create extra path beyond 26. Put message constants in each allowed file; or in workbench_services? Better per-feature constants in respective allowlisted files. Cross-file import is allowed within allowlist.)

- PERSISTENT_NOTICE_TEXT = "History is stored locally on this computer and is kept across application restarts." Must not claim beyond commit? It's generic. Maybe "Completed job history is saved locally and restored on restart." Fine.
- STORAGE_DEGRADED_WARNING = "Storage is degraded. New changes cannot be saved in this session. Existing data is unchanged."
- STORAGE_UNAVAILABLE_WARNING = "Storage is unavailable. No data can be read or saved." (startup path shows stderr instead; maybe dialog never shown because no window). Include for contract completeness.
- START_REJECTED_MESSAGE = "Start rejected: the run could not be saved. The diagnostics task was not started."
- SETTINGS_SAVE_FAILED_MESSAGE = "Settings were not saved. The previous saved value is still active."
- AUDIT_VIEWER_FAILED_MESSAGE = "The audit log could not be read safely. No events are displayed."
- CLOSE_STORAGE_WARNING = "Some data could not be saved before closing. The application will now close."
- STARTUP_STDERR templates per code, e.g. `"QUANTFORGE Workbench startup failed [STARTUP_STORAGE_PATH_INVALID]: The local storage location is not available."` Generic fallback: `"QUANTFORGE Workbench startup failed [STARTUP_STORAGE_UNEXPECTED_FAILURE]: Local storage could not be initialized."`

Ensure no message claims a failed write was saved.

Existing SESSION_NOTICE_TEXT must remain exactly. In persistent mode, page shows PERSISTENT_NOTICE_TEXT instead of SESSION_NOTICE_TEXT; memory-only keeps SESSION_NOTICE_TEXT. test_job_center_page.py (unmodified) asserts SESSION_NOTICE_TEXT for default memory-only page — so default page construction (no services/controller persistence) must still show session notice. Good.

### Dependency boundary

- domain/** new modules (settings.py, audit_events.py) Qt-free, stdlib only; no import of ui, job_controller, diagnostics, infrastructure.
- infrastructure/** Qt-free, no diagnostics, no ui, no job_controller; imports domain contracts (Qt-free) and stdlib sqlite3/json/uuid/datetime/re.
- application/** may import domain + infrastructure ports; workbench_services imports diagnostics (Qt) — allowed because application layer; must not import ui.
- ui/** imports application/domain; dialogs import services.
- job_registry.py legacy exception: domain/job_registry imports ..diagnostics → PySide6. Documented pre-existing M03 legacy exception; not modified. AST no-Qt test scoped to: domain/settings.py, domain/audit_events.py, infrastructure/*.py, application/ports.py, application/settings_service.py, application/workbench_services.py? workbench_services imports diagnostics (Qt) so exclude it from Qt-free assertion, but assert no UI import. Better split tests:
  1. `test_domain_contracts_qt_free`: AST scan of domain/settings.py, domain/audit_events.py (new only).
  2. `test_infrastructure_qt_and_diagnostics_free`: all infrastructure modules + application/ports.py.
  3. `test_application_no_ui_imports`: application/** does not import ui.*; domain new modules do not import ui.*; specifically workbench_services.py/settings_service.py.
  4. `test_worker_isolation`: existing.
  5. Expand `blanket no-Qt` exclusion list to include job_registry with reason (pre-existing M03 legacy) — but if test scans only new modules, no blanket. Explicitly document: no assertion that all domain/** is Qt-free.

Note AST tests must not import the modules (to avoid Qt). Use ast.parse of source files. Also importing infrastructure shouldn't require QApplication — a subprocess test? Cannot run subprocess in implementation? Tests can. Use `python -c "import ..."`? The test suite runs under unittest; a subprocess test is allowed (Mission non-goal is no subprocess in product; tests may). Simpler: import modules and assert no QApplication instance needed; but PySide6 import may still happen indirectly if diagnostics imported. AST is stronger. Use AST + import test for infrastructure modules (they must import without PySide6 installed? Can't uninstall). Use `sys.modules` check: import infrastructure module, assert 'PySide6' not newly added? PySide6 may already be loaded by test runner. AST is enough, plus a source scan asserting banned import roots.

### SQL identifier safety

Fixed lists: states, event types, entity types, entity IDs, setting keys, pragmas. Python builder uses frozensets/tuples and parameter binding. DDL uses literals only. Tests positive/negative for each list (quotes, whitespace, semicolons, lowercase where uppercase required).

### Schema inventory test

Use SQLite `sqlite_master` queries; assert exact set equality: tables {job_runs, settings, audit_events, sqlite_sequence? only if AUTOINCREMENT used—avoid AUTOINCREMENT}, indexes exactly 3 named + autoindexes for PK/UNIQUE. To make equality deterministic, query user objects excluding sqlite_% and autoindexes; assert names equal. Document autoindexes as expected (TEXT PRIMARY KEY doesn't create autoindex? In SQLite, a non-INTEGER PRIMARY KEY on a rowid table creates an automatic index `sqlite_autoindex_<table>_1`). So the equality test should assert: user tables = 3; user indexes = 3; triggers = 4; and EXPECTED_AUTOINDEXES set (settings_1, audit? event_id PK → autoindex). We can avoid ambiguity by declaring `run_id TEXT PRIMARY KEY` creates autoindex; settings key PK creates autoindex; audit event_id PK creates autoindex. Document exact autogenerated names and assert them too, or filter `name NOT LIKE 'sqlite_autoindex_%'`. State clearly: inventory test filters SQLite-internal autoindexes and separately asserts the three tables' PK uniqueness via behavior tests. Better: use `PRIMARY KEY` on TEXT → autoindex. To have deterministic inventory, explicitly create named UNIQUE indexes and use `PRIMARY KEY` still auto. I'll specify equality on: tables (3), named indexes (3), triggers (4), plus a documented filter for `sqlite_autoindex_%` and `sqlite_%` internal objects. Also assert `PRAGMA user_version = 1`.

### Migration

- `sqlite_migrations.py`: `SCHEMA_VERSION = 1`; ordered tuple of migration functions `_migrate_to_v1(conn)`.
- Bootstrap: open connection with isolation_level=None? Use explicit `BEGIN IMMEDIATE`. Read user_version. If 0: verify no conflicting user tables (allow empty or only known? On fresh DB none). Then BEGIN IMMEDIATE; run DDL; set `PRAGMA user_version=1`; seed settings; COMMIT. On error ROLLBACK; re-raise typed error. If 1: verify expected inventory; if mismatch → STARTUP_INTEGRITY_CHECK_FAILED. If >1: reject STARTUP_SCHEMA_VERSION_UNSUPPORTED, no write.
- `PRAGMA user_version` cannot be parameterized; value is a code literal.
- Foreign keys ON, WAL, synchronous FULL, busy_timeout 5000 set and read back.
- WAL on an existing DB is persistent; on fresh DB set before migration.

### DDL constants approach

Infrastructure builds SQL from fixed literal strings; no identifier interpolation from user. All data values bound.

### Job result JSON codec

In application/workbench_services.py (because DiagnosticsSnapshot is Qt-adjacent? diagnostics imports QtCore, but snapshot dataclasses are Qt-free in content; importing diagnostics requires PySide6). Codec:
- `encode_diagnostics(snapshot) -> str`: JSON object exactly {"schema":1,"checked_at":ISO-Z,"checks":[{"check_id":...,"status":...,"label":...,"detail":...} ×5 in order]}. Validate first; no messages beyond known fixed detail (diagnostics details are fixed safe text? They may include versions but no personal data). Validate strings ≤256/512. If serialization/validation fails → internal payload invariant → case B.
- `decode_diagnostics(text) -> DiagnosticsSnapshot`: strict keys/types; reconstruct dataclasses; on failure raise typed PayloadDecodeError (corrupt persisted data → startup fail-closed if during hydration; runtime? hydration only at startup).
- Infrastructure repository stores the opaque TEXT and never imports diagnostics.

### Persistence port API (application/ports.py)

Protocols with primitive/DTO types:
- `JobRunRecord` dataclass? But domain/settings.py and audit_events.py are new domain; job_models has JobRun (Qt-free). Infrastructure can import domain.job_models (Qt-free) — verify job_models imports only stdlib. Yes. So ports can use JobRun. But result is Any (DiagnosticsSnapshot). Infrastructure must receive `result_json: str | None` primitives, not the snapshot. Define port methods:
  - `persist_prepared(run: JobRun, *, result_json: None) -> None`
  - `update_transition(run: JobRun, previous_state: JobState, result_json: str | None, error_detail: str, event: AuditEvent) -> None`
Better: application service orchestrates and calls repository methods with primitive row DTO:
  - `JobRunRow` frozen dataclass (infrastructure-facing DTO in ports.py) with str/UUID/float fields; `to_row(run, result_json)`.
  - `JobRunRepositoryPort`: `insert(row) -> None`, `update(row, from_state: str) -> None`, `load_newest(limit:int)->list[JobRunRow]`, `load_active()->list[JobRunRow]`, `apply_recovery(rows, now_iso, event...)`.
  - `SettingsRepositoryPort`: `load_all()->list[SettingsRow]`, `read(key)->SettingsRow|None`, `upsert(row)->None`.
  - `AuditRepositoryPort`: `append(event)->None`, `newest(limit:int)->list[AuditEventRow]`.
  - `UnitOfWorkPort`: `transaction()` context manager ensuring one BEGIN IMMEDIATE/COMMIT/ROLLBACK on the single connection.
Atomicity: `WorkbenchPersistence` facade exposes high-level methods that execute row + event within one transaction:
  - `commit_prepared(run_row, event_row)`
  - `commit_transition(run_row, from_state, event_row)`
  - `commit_blocked(run_row, event_row)`
  - `commit_settings_change(key, row, event_row)`
  - `commit_recovery(updates, event_rows)`
  - `commit_app_event(event_row)`
  - `load_newest_job_runs(50)`, `load_settings()`, `load_audit_newest(200)`.
This keeps atomicity in one place and controller calls one method per transition.

Where does the snapshot codec live? workbench_services.py encodes before calling `commit_transition`.

### AC traceability

Map 22 ACs to paths/tests. Reproduce exact AC text? "Reproduce all 22 AC rows with unchanged identifiers, scope and acceptance meaning." I'll include a table with ID + acceptance criterion (abbreviated but faithful; better exact text from Mission). That's long but required. I'll reproduce the exact criterion column text (maybe shortened? Must be unchanged meaning). I'll copy the Mission AC text verbatim into the table, plus implementation paths/tests/status. 22 rows. This is long but necessary.

### 26 path matrix

Copy exact paths. Provide per-path responsibilities, public API, deps, ACs, tests, invariants. 20 create + 6 modify. This is the bulk. Keep concise per row but complete.

Paths:
CREATE:
1 application/__init__.py
2 application/ports.py
3 application/settings_service.py
4 application/workbench_services.py
5 domain/audit_events.py
6 domain/settings.py
7 infrastructure/__init__.py
8 infrastructure/sqlite_database.py
9 infrastructure/sqlite_migrations.py
10 infrastructure/sqlite_job_run_repository.py
11 infrastructure/sqlite_settings_repository.py
12 infrastructure/sqlite_audit_repository.py
13 ui/dialogs/__init__.py
14 ui/dialogs/settings_dialog.py
15 ui/dialogs/audit_log_dialog.py
16 tests/workbench/test_sqlite_database.py
17 tests/workbench/test_settings_service.py
18 tests/workbench/test_job_run_persistence.py
19 tests/workbench/test_audit_log.py
20 tests/workbench/test_workbench_services.py

MODIFY:
21 app.py
22 job_controller.py
23 ui/main_window.py
24 ui/pages/job_center_page.py
25 tests/workbench/test_job_controller.py
26 tests/workbench/test_ui_smoke.py

All repo-relative with `src/quantforge_workbench/...` and `tests/workbench/...`.

Test placement: class-name/error validation tests could live in test_audit_log.py and test_job_run_persistence.py. AST boundary tests in test_workbench_services.py. Schema tests in test_sqlite_database.py. Settings in test_settings_service.py. Controller in modified test_job_controller.py.

### Tests list (detailed)

SQL validation tests:
- valid 1-char ("E"), 2-char ("E1"), 256-char identifiers accepted by Python and by DB.
- empty accepted only where state permits (PASSED/BLOCKED/INDETERMINATE/PREPARED/RUNNING; rejected for FAILED).
- 257 rejected (Python raises; DB CHECK abort, no truncation).
- reject '/', ' ', ':', '.', '\n', 'Error: msg', 'C:\\path', 'Traceback...' — both Python and DB.
- no truncation: persisted value equals input or operation fails; assert no stored prefix.
- Python `re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]{0,255}', v)`.
- error_class same regex; reject 257.

Version integer tests:
- value_version stored as integer; insert '1' text → CHECK fails (typeof(text)='text'); 0, -1, 1.0 real? typeof(1.0)='real' → fails; 1 accepted.
- decoder rejects "1", 1.0, True, None.

entity_id tests:
- job_run canonical UUID accepted; uppercase rejected (canonical lowercase), 36-char non-UUID rejected, 35/37 rejected.
- application requires 'workbench'; other rejected.
- settings requires five keys; other rejected.

INDETERMINATE tests:
- (started NULL, duration NULL) accepted (PREPARED→INDETERMINATE).
- (started non-NULL, duration NULL) accepted (PREPARED unexpected success/failure, RUNNING recovery).
- (started non-NULL, duration 0.0 and 12.5) accepted (RUNNING thread termination).
- (started NULL, duration 0.0) rejected.
- with finished NULL rejected; result non-null rejected.
- no wall-clock ordering constraint: started later than finished accepted? Add test proving no such CHECK (insert with started>finished succeeds) — but does that conflict truthfulness? Instruction says do not introduce wall-clock ordering constraints. Test documents absence.

Storage gate tests:
- invalid input: no transaction, no audit, gate AVAILABLE, fixed message.
- internal invariant: SQL not executed, gate DEGRADED, writes disabled, no truncation.
- corrupt data: no overwrite, fail-closed behavior.

Audit corrupt payload:
- 200 rows, row #100 corrupt JSON; viewer raises typed error; no rows displayed; no update/delete; gate DEGRADED; app still open (simulate).
- malformed top-level not object, wrong key set, wrong type, unsupported version, raw message-like string in error_class.

Composition tests:
- app.run with failing services factory returns nonzero, no QApplication/window created (monkeypatch create_application to raise if called).
- production default factory is persistent (assert run signature default is build_production...).
- create_main_window requires services (TypeError when omitted).
- direct MainWindow() memory-only works and shows SESSION_NOTICE_TEXT.

UI parity:
- fixed ten-ID tuple equals NAV_ITEMS ids/order; production domain/app AST has no ui import.

### Stop conditions

All Mission §9 plus new:
- 27th path, schema v2, new dependency, UI import from domain/application, any use of `[A-Za-z_][A-Za-z0-9_]*` GLOB pattern (the defective one), any truncation, any default substitution for invalid persisted value, any memory-only fallback in production, any raw exception message persistence, any message claiming saved, any modification of job_registry/diagnostics to "fix" the legacy Qt import, any attempt to make all domain Qt-free by editing unallowlisted files, any CI debt fix inside M04.

### CI debt

Record run 48830473555, #209, COMPLETED/FAILURE, 9 broken links all from session-77b59800 archive; Revision-4 archive not implicated; Owner-authorized separate debt; post-integration completion blocker; do not edit archive; do not claim CI PASS. Exact-SHA CI for M04 will remain red until separately resolved → technical completion cannot claim exact-SHA CI pass. This is a real blocker to "Definition of technical completion" which requires exact-SHA CI pass. Note it.

### Evidence labels

At the top: table of claims and labels:
- Remote HEAD 44fe948...: ALICE-VERIFIED (user-provided), local HEAD UNVERIFIED.
- Source-design parent 575e9c4...: ALICE-VERIFIED (user-provided).
- main 2cfe5ce...: ALICE-VERIFIED (user-provided).
- Mission v0.1.0 approved: VERIFIED (Owner Approval v1.2.0 in repo; Mission status line still DRAFT/NOT APPROVED because it wasn't edited — note this is historical drafting status; Owner acceptance recorded in AUTH-001; do not claim Mission doc status changed).
- Addendum v1.0.2: VERIFIED.
- job_registry imports diagnostics: VERIFIED (source inspection).
- diagnostics imports PySide6.QtCore at module scope: VERIFIED.
- navigation 10 entries & order: VERIFIED.
- capability registry 7 ids: VERIFIED.
- job_models transitions: VERIFIED.
- controller INDETERMINATE shapes: VERIFIED by source reading.
- 205/205 baseline: HISTORICAL.
- 224/224: HISTORICAL.
- CI #209 failure: ALICE-REPORTED / VERIFIED? User says treat remote anchor as verified; CI run given as fact. Label "ALICE-REPORTED" or "VERIFIED (provided run record)". The prompt says "Latest Repository Quality run: ... COMPLETED / FAILURE" as canonical. I'll label ALICE-VERIFIED (reported run metadata) but not independently fetched.
- No tests executed: NOT EXECUTED.
- Implementation: NOT STARTED / NOT APPROVED.

### Mission doc status nuance

The Mission file header says DRAFT/NOT APPROVED/NOT DISPATCHED, but Owner Approval Record v1.2.0 records acceptance. I should note this apparent inconsistency and explain: Mission doc retained as immutable proposal; AUTH-001 is the disposition record. Do not claim Mission is approved by its own status line. This is good evidence discipline.

### Current session handoff

I haven't read it. I should not claim its version. I can say "not re-read in this session" or read the header quickly. Let me read first 25 lines to cite version, since AGENTS.md requires reading it. Also §96 maybe. Let me read the header.

**Tool: read**

**Input:**
```json
{
  "limit": 30,
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER\\QUANTFORGE_CISD_CURRENT_SESSION_HANDOFF_FA.md"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_CISD_CURRENT_SESSION_HANDOFF_FA.md, lines 1-30
1: # QUANTFORGE-CISD — Current Session Handoff
2: 
3: - Document ID: QF-CISD-HANDOFF-CURRENT-001
4: - Version: 1.91.0
5: - Status: ACTIVE HANDOFF
6: - Updated: 2026-12-11
7: 
8: > Historical-state rule: Sections 1–95 are dated checkpoints. Section 96 records the 2026-12-11 OpenCode Session publication, qf-planner read-only plan and Alice's conditional review. All SHAs are checkpoints, not substitutes for a fresh live-ref read. Older SHA/PR states remain historical; always refresh GitHub before any subsequent write.
9: - Current ChatGPT room: QUANTFORGE continuation (2026-11-30; exact UI room title is not recorded).
10: - Expected successor: next QUANTFORGE continuation room; use root prompt `00_QUANTFORGE_NEXT_ROOM_PROMPT_FA.md` v1.21.5, then follow the mandatory Boot Sequence.
11: - Repository: `tahanazliyan/QUANTFORGE-CISD`
12: - Active branch: `assistant/direct-development`
13: - Historical remote HEAD after Handoff PR #27 merge: `8dbab2b2c57125deeb71281dedfaf77d458ec1dc` (2026-11-25).
14: - Canonical branch HEAD freshly verified on 2026-11-26 before this handoff synchronization: `bde0db0397ce2a7ac250a80c238af1adeb100fe8`.
15: - Root next-room prompt was committed on `assistant/direct-development` at `4bdc2b9515787b61f25a8531eef7e6877ccccb6c`; file read-back and branch HEAD were verified.
16: - Historical initial HEAD for the previous continuation: `d7bd7d3f7cc1e8246ad8f40ebd3cd576df71fdc4`.
17: - Fresh remote branch HEAD at the start of the current LOC-1 planning continuation: `2d9da56eebb303cbd650a0e504cb50de94917b7d` (verified from GitHub branch ref).
18: - Canonical branch HEAD after LOC-1 planning PR #11 merged: `d84f51f9cc6304024a0d433a44f270909cdb24f7` (verified from GitHub branch ref).
19: - Latest owner-reported and Safe-Sync-verified branch HEAD for RP-01 SourceCorrection validation: `a9ddd3835c72bdeb883ba65b453e9a3f6af5456b`.
20: - Remote branch HEAD freshly verified before current documentation increment: `b58f76dbacf75bf97580d6b0f79c487924c66bfc` (commit message: `docs(rp07): advance authority identity design checkpoint`).
21: - Latest verified `assistant/direct-development` HEAD after PR #13 merge: `65b1325fabf99686c63444dca2c943956d6dfaa9` (merge commit; PR #13 is CLOSED / MERGED).
22: - Latest verified `assistant/direct-development` HEAD after Catalog completion PR #14 merge: `f53a014d5316778c6daa3a19584bba4ea1f1a947` (squash merge; PR #14 is CLOSED / MERGED).
23: - Latest verified `assistant/direct-development` HEAD after Product Master PR #16 merge: `c151244942421ef14c0db507ca1ab129ee928956` (squash merge; PR #16 is CLOSED / MERGED).
24: - Latest implementation checkpoint: RP-01 SourceCorrection specialist and aggregate runner are committed; Windows local validation PASSED 63/63 on `a9ddd3835c72bdeb883ba65b453e9a3f6af5456b`. Project progress-model renderer was separately Windows-validated 6/6 and README/model check passed on `91ffbcd3e20615b806889f89b56a4fdee8334fd7`.
25: - Latest owner-reported local validation: `2026-11-23T08:05:31.4258511Z`; tested commit `a9ddd3835c72bdeb883ba65b453e9a3f6af5456b`; Safe Sync `SYNCED`; working tree `CLEAN`; RP-01 aggregate 63/63.
26: - Local branch: `assistant/direct-development`; upstream: `origin/assistant/direct-development`
27: - Prior local diagnostic HEAD `b52d4a6f7986ca901b253f4b517b57df22be5dd9` was superseded by the owner-reported safe fast-forward to `8042d2d8332862c55cd65d22ec3baef5c9989f52`; the latest sync report recorded a CLEAN working tree.
28: - The earlier one-commit-behind diagnostic is historical and superseded by the subsequent successful fast-forward.
29: - Local runner source inspected by owner reports ExpectedTests=27 for Swing and ExpectedTests=16 for Evidence Integrity; this matches the remote runner contract (43 aggregate).
30: - The diagnostic report records the in-memory runner configuration used by that invocation: ExpectedTests=14, ObservedTests=16. The inspected on-disk runner source after the invocation shows ExpectedTests=16. The most consistent explanation is that the invocation loaded the older runner script, then its internal Safe Sync updated the script on disk while the already-running PowerShell process continued with its previously loaded `$TestSuites` values. The catch block writes the failed-run report, so the 14/16 report is not stale; it accurately records the older in-memory configuration. This execution-order explanation is strongly supported by the source/report contrast, though a fresh run is still required to confirm the fix.
[Output truncated. Continue reading with offset: 31]

---

## Assistant

_Thinking:_

Good: Handoff v1.91.0 VERIFIED locally.

I now have enough. Time to compose the final answer. It must be comprehensive but manageable. The user asks for the complete plan, not changelog. I'll write a long structured Markdown document.

I must be careful with length — desired oververbosity 5 but requirement is completeness. I'll be dense.

Let me define the final plan outline:

0. Evidence ledger & document control
1. Correction resolution matrix (Rev4 → Rev5), 16 items
2. Canonical facts verified/historical/unverified
3. Architecture & dependency direction (with legacy exception)
4. Composition and startup (A1 error codes, messages)
5. Storage status & three-case validation semantics + transition table
6. Schema v1 (full DDL spec, constraints, inventory)
7. Job state shapes & INDETERMINATE constraint
8. Settings contract (A2) and identifiers
9. Audit contract: 8 events, payload schemas, transition pairs, corrupt payload behavior
10. Atomic transaction matrix
11. Persistence state machine & storage gate
12. Recovery & corrupt data
13. UI message contract (literals)
14. Test plan (unit/integration/GUI)
15. 22-AC traceability matrix
16. 26-path plan matrix
17. Failure matrix
18. Stop conditions & pre-implementation gates
19. CI debt separate
20. Evidence labels & final disposition
21. Final statement

I need to include all 22 ACs. I'll reproduce exact AC text (from Mission) plus paths/tests/status. That table will be wide; use one row per AC with criterion text verbatim and compact mapping.

For the 26-path matrix, I'll use subsections with a compact table or per-path bullets. Requirement: for each path retain operation, responsibilities, public API, dependencies, ACs, tests, invariants. I'll make a table with columns: Path | Op | Responsibility | Public API | Deps | ACs | Tests | Invariants. Wide tables are hard but acceptable in Markdown. Maybe do per-path bullet blocks for readability. 26 blocks is long. I'll use a table with concise cells split into 2 tables (CREATE 20, MODIFY 6).

Schema DDL: provide exact SQL fragments. I should write valid SQLite.

Let me draft key DDL.

```sql
CREATE TABLE job_runs (
  run_id TEXT PRIMARY KEY
    CHECK (
      length(run_id) = 36
      AND substr(run_id,9,1) = '-'
      AND substr(run_id,14,1) = '-'
      AND substr(run_id,19,1) = '-'
      AND substr(run_id,24,1) = '-'
      AND run_id NOT GLOB '*[^0-9a-f-]*'
      AND length(replace(run_id,'-','')) = 32
    ),
  job_id TEXT NOT NULL
    CHECK (length(job_id) BETWEEN 1 AND 128
           AND job_id GLOB '[A-Za-z_]*'
           AND job_id NOT GLOB '*[^A-Za-z0-9_.]*'),
  job_version TEXT NOT NULL
    CHECK (length(job_version) BETWEEN 1 AND 32
           AND job_version NOT GLOB '*[^0-9A-Za-z._-]*'),
  state TEXT NOT NULL
    CHECK (state IN ('PREPARED','RUNNING','PASSED','FAILED','BLOCKED','INDETERMINATE')),
  created_at_utc TEXT NOT NULL CHECK (length(created_at_utc)=27 AND substr(created_at_utc,20,1)='Z'),  -- plus shape
  started_at_utc TEXT NULL CHECK (started_at_utc IS NULL OR (length(started_at_utc)=27 AND substr(started_at_utc,20,1)='Z')),
  finished_at_utc TEXT NULL CHECK (...),
  duration_seconds REAL NULL CHECK (duration_seconds IS NULL OR duration_seconds >= 0.0),
  result_json TEXT NULL,
  summary TEXT NOT NULL CHECK (length(summary) BETWEEN 1 AND 512),
  error_detail TEXT NOT NULL DEFAULT ''
    CHECK (
      error_detail = '' OR (
        length(error_detail) BETWEEN 1 AND 256
        AND error_detail GLOB '[A-Za-z_]*'
        AND error_detail NOT GLOB '*[^A-Za-z0-9_]*'
      )
    ),
  CHECK (
    (state='PREPARED' AND started_at_utc IS NULL AND finished_at_utc IS NULL AND duration_seconds IS NULL AND result_json IS NULL AND error_detail='')
    OR (state='RUNNING' AND started_at_utc IS NOT NULL AND finished_at_utc IS NULL AND duration_seconds IS NULL AND result_json IS NULL AND error_detail='')
    OR (state='PASSED' AND started_at_utc IS NOT NULL AND finished_at_utc IS NOT NULL AND duration_seconds IS NOT NULL AND result_json IS NOT NULL AND error_detail='')
    OR (state='FAILED' AND started_at_utc IS NOT NULL AND finished_at_utc IS NOT NULL AND duration_seconds IS NOT NULL AND result_json IS NULL AND error_detail <> '')
    OR (state='BLOCKED' AND started_at_utc IS NULL AND finished_at_utc IS NOT NULL AND duration_seconds IS NULL AND result_json IS NULL AND error_detail='')
    OR (state='INDETERMINATE' AND finished_at_utc IS NOT NULL AND result_json IS NULL AND error_detail=''
        AND (started_at_utc IS NOT NULL OR duration_seconds IS NULL))
  )
);
```

Canonical UTC format check: length 27 assumes microseconds. Python codec generates `%Y-%m-%dT%H:%M:%S.%fZ` (27). Add position checks:
`substr(created_at_utc,5,1)='-' AND substr(...,8,1)='-' AND substr(...,11,1)='T' AND substr(...,14,1)=':' AND substr(...,17,1)=':' AND substr(...,20,1)='.' AND substr(...,27,1)='Z' AND created_at_utc NOT GLOB '*[^0-9T:.-]*'`. Wait Z is excluded by charset; include Z: `[^0-9T:.Z-]`. Full pattern check is complex; simpler: length=27, positions, NOT GLOB '*[^0-9T:.Z-]*'. That permits 'Z' anywhere but fixed position 27 is Z; remaining 26 chars can include Z erroneously. Could add `substr(created_at_utc,1,26) NOT GLOB '*[^0-9T:.-]*'`. Good:
`substr(created_at_utc,1,26) NOT GLOB '*[^0-9T:.-]*' AND substr(created_at_utc,27,1)='Z'`.
This permits digits/hyphen/T/colon/dot in first 26; fixed separators at 5,8,11,14,17,20. Fine (not a full calendar validation, but canonical codec is authoritative; DB guards shape).

For UUID check, `run_id NOT GLOB '*[^0-9a-f-]*'` + fixed hyphens + replace length 32 ensures exactly 4 hyphens (36-32=4) at fixed positions. Good.

Settings:

```sql
CREATE TABLE settings (
  key TEXT PRIMARY KEY
    CHECK (key IN ('ui.remember_last_page','ui.last_selected_nav_id','ui.restore_window_size','ui.window_width','ui.window_height')),
  value_json TEXT NOT NULL CHECK (length(value_json) BETWEEN 1 AND 4096),
  value_version INTEGER NOT NULL
    CHECK (typeof(value_version) = 'integer' AND value_version >= 1),
  updated_at_utc TEXT NOT NULL CHECK (shape)
);
```

Audit:

```sql
CREATE TABLE audit_events (
  event_id TEXT PRIMARY KEY CHECK (uuid shape),
  occurred_at_utc TEXT NOT NULL CHECK (shape),
  event_type TEXT NOT NULL CHECK (event_type IN (...8...)),
  entity_type TEXT NOT NULL CHECK (entity_type IN ('application','job_run','settings')),
  entity_id TEXT NOT NULL,
  payload_schema_version INTEGER NOT NULL CHECK (typeof(...)='integer' AND >=1),
  payload_json TEXT NOT NULL CHECK (length BETWEEN 1 AND 8192),
  CHECK (
    (event_type IN ('application.started','application.closed') AND entity_type='application' AND entity_id='workbench')
    OR (event_type='settings.changed' AND entity_type='settings' AND entity_id IN (5 keys))
    OR (event_type IN ('job.prepared','job.started','job.blocked','job.finished','job.recovered_indeterminate') AND entity_type='job_run' AND <uuid shape>)
  )
);
```

UUID shape repeated for entity_id when job_run:
`length(entity_id)=36 AND substr(entity_id,9,1)='-' ... AND entity_id NOT GLOB '*[^0-9a-f-]*' AND length(replace(entity_id,'-',''))=32`.

Triggers as above plus audit no update/delete.

Indexes:
```sql
CREATE INDEX idx_job_runs_created_at ON job_runs(created_at_utc DESC, run_id);
CREATE INDEX idx_job_runs_state ON job_runs(state);
CREATE INDEX idx_audit_events_occurred_at ON audit_events(occurred_at_utc DESC, event_id DESC);
```
Note SQLite supports DESC in index. Good.

Seed settings in migration:
- `ui.remember_last_page` -> `false`, version 1
- `ui.last_selected_nav_id` -> `"dashboard"`, 1
- `ui.restore_window_size` -> `false`, 1
- `ui.window_width` -> `1280`, 1
- `ui.window_height` -> `800`, 1

JSON canonical: json.dumps(value, sort_keys=True, separators=(",",":"), ensure_ascii=True, allow_nan=False). Booleans lowercase true/false; strings quoted; integers no decimal.

A2 decision table:
| Situation | Read behavior | Write behavior | Gate |
- row absent after v1 (unexpected): use code default for read? Hmm seeded. I'll define missing row → code default on read, no auto-insert, no failure; but note this is only possible for a row deleted externally (which audit trigger doesn't protect settings). Is that "invalid existing record"? No. It's missing. Acceptable per directive.
- malformed JSON → SettingsDecodeError, no default, no overwrite, dialog disabled, gate DEGRADED.
- schema/version != 1 or non-integer → fail closed.
- wrong type (bool vs int) → fail closed.
- out of range/enum → fail closed.
- invalid input on save → case A reject pre-SQL, gate unchanged.

Corrupt data discovered when? On startup: WorkbenchServices loads settings + hydration; if corrupt → fail closed startup? Mission says startup fail-closed for corrupt DB. But settings corruption could be runtime-viewer? Settings are loaded at startup, so startup abort with STARTUP_INTEGRITY_CHECK_FAILED (case C) rather than show window. Hmm earlier I said runtime corrupt settings → DEGRADED and dialog disabled. Which is consistent with "Preserve the appropriate fail-closed startup or runtime-viewer behaviour." Define:
- Corrupt settings/job result discovered at STARTUP hydration → abort startup nonzero (no window), gate UNAVAILABLE, no overwrite.
- Corrupt audit payload discovered when opening viewer at RUNTIME → keep app open, viewer warning, gate DEGRADED, no writes.
- Corrupt data discovered during a runtime read of job history? Hydration only startup. If a repository read fails at runtime, DEGRADED and safe error; no overwrite.
This is coherent.

But if settings corrupt → startup abort means user can never open app until manual intervention (no repair utility). Mission says fail closed, no silent repair. Acceptable: operator must inspect. Document limitation. Alternatively, allow app open with settings defaults disabled? That would substitute defaults—violates. So abort is correct.

### UUID canonical validation Python

`uuid.UUID(value)` then `str(parsed) == value` and `parsed.version in (1..5?)`. M03 uses uuid4. Require `parsed.version == 4`? Mission says canonical UUID, not version 4 specifically. Recovery of rows created by app → uuid4. Require UUID version 4? Could be over-constraint. Keep canonical string equality and variant RFC 4122? `uuid.UUID` accepts many. I'll require `parsed.version in (1,2,3,4,5)` and canonical lowercase. Simpler: canonical equality + hex 32. Note run_id generated uuid4.

### Event timestamp ordering

Viewer order by occurred_at DESC, event_id DESC. No claim of monotonicity.

### Transaction sequences

List:
T1 startup migration: BEGIN IMMEDIATE; DDL; user_version=1; seed 5 settings; COMMIT.
T2 startup recovery: BEGIN IMMEDIATE; for each active row guarded UPDATE; INSERT recovery event per row; COMMIT (single transaction for all).
T3 application.started: BEGIN IMMEDIATE; INSERT audit; COMMIT. (No app state row.)
T4 job.prepared: BEGIN IMMEDIATE; INSERT job_runs; INSERT audit; COMMIT.
T5 job.started: BEGIN IMMEDIATE; UPDATE job_runs (PREPARED→RUNNING) WHERE run_id AND state='PREPARED'; require rowcount=1; INSERT audit; COMMIT.
T6 job.finished: BEGIN IMMEDIATE; UPDATE ... WHERE run_id AND state=from_state; rowcount=1; INSERT audit; COMMIT.
T7 job.blocked: BEGIN IMMEDIATE; INSERT job_runs(BLOCKED); INSERT audit; COMMIT.
T8 settings.changed: BEGIN IMMEDIATE; UPSERT settings; INSERT audit; COMMIT.
T9 application.closed: BEGIN IMMEDIATE; INSERT audit; COMMIT (only if gate AVAILABLE).
Failure: ROLLBACK; no partial rows; map to gate.

### Event payload table

Columns: event, entity_type/id, payload keys (exact), version, transaction, notes.

job.finished pairs table: 4 rows.

### Failure matrix

I'll cover the required bullets in a table with detection/transaction/in-memory/gate/UI/exit/test. ~24 rows. Keep concise.

### AC table

Let me prepare exact AC text (from Mission lines 212-233). I'll copy.

AC-001 ... AC-022. Add columns: implementation paths, tests, evidence status (all PLANNED / NOT EXECUTED).

Use shortened paths (e.g., `infrastructure/sqlite_database.py`) but requirement says full repo-relative paths in §13 for the 26-path matrix; AC table can abbreviate? Better use full paths there too, but tables get huge. I'll use full paths in the 26 matrix and module basenames with package context in AC table, with a note that all paths are under `src/quantforge_workbench/` unless prefixed `tests/`. Hmm "Do not use ambiguous package-relative paths" applies to the 26-path matrix. I'll use repo-relative full paths in both, but it's verbose. I can use full paths in AC table sparingly.

### 26-path matrix details

Let me define each.

1. `src/quantforge_workbench/application/__init__.py` — package marker; exports nothing; no side effects; AC-021; test import; invariant no I/O at import.
2. `application/ports.py` — frozen DTOs (JobRunRow, SettingsRow, AuditEventRow), Protocol ports (JobRunRepositoryPort, SettingsRepositoryPort, AuditRepositoryPort, UnitOfWorkPort, WorkbenchPersistencePort), typed errors (PersistenceError, PayloadValidationError, DecodeError). Deps: domain.job_models (Qt-free), domain.settings, domain.audit_events, stdlib typing/dataclasses. AC-002/005/008/011/014/017/022. Tests: test_workbench_services, test_job_run_persistence. Invariants: no sqlite3 import, no Qt, no UI, primitives/DTO only.
3. `application/settings_service.py` — SettingsService: defaults, strict decode/encode, validate operator input, get/save orchestration, fixed ten-ID validation via domain.settings, typed result (SaveOutcome SAVED/REJECTED/FAILED). Deps: domain.settings, ports, stdlib json/re. AC-005/006/007/018/022. Tests: test_settings_service. Invariants: validate before transaction; no UI import; no default substitution on invalid persisted record.
4. `application/workbench_services.py` — production composition: resolve path, open DB, migrate, recover, hydrate, construct repositories, SettingsService, AuditService; DiagnosticsSnapshot codec (encode/decode); storage status owner; startup error classification; production factory `build_production_workbench_services()`. Deps: infrastructure.*, application.*, diagnostics (Qt allowed here only), domain.*. AC-001/002/003/008/013/014/018/020/021. Tests: test_workbench_services. Invariants: one GUI-thread connection; no ui import; no memory fallback; startup failure raises typed StartupFailure with one of 8 codes.
5. `domain/audit_events.py` — AuditEventType enum (8), EntityType enum (3), AuditEvent frozen dataclass, payload builders with exact key sets and pair validation, canonical JSON encode/validate; error_class/error_detail validator constant? Domain audit imports domain.job_models for states? Allowed (Qt-free). Deps: stdlib + domain.job_models/domain.settings. AC-009/014. Tests: test_audit_log. Invariants: closed payload schemas; exact transition pairs; no free text; no Qt/UI; no I/O.
6. `domain/settings.py` — SETTING_KEYS (5), SettingKind, SettingSpec, defaults, validators (bool strict, enum, int range), fixed ten-ID tuple: DERIVED_CAPABILITY_IDS from CAPABILITIES + STRUCTURAL_NAV_IDS literals ('dashboard','job_center','system_status'), NAVIGATION_IDS tuple in order. Deps: domain.capability_registry (Qt-free), stdlib. AC-005/007/022. Tests: test_settings_service + parity test. Invariants: no UI import; exact 10 IDs; Qt-free.
7. `infrastructure/__init__.py` — marker, no side effects. AC-021.
8. `infrastructure/sqlite_database.py` — DatabaseConfig(path), connect() with check_same_thread=True, pragmas + read-back verification, path validation, connection context, integrity check, close. Deps: stdlib sqlite3/os/pathlib. AC-001/002/003/021. Tests: test_sqlite_database. Invariants: Qt-free; no diagnostics; no UI; no import-time open; single connection.
9. `infrastructure/sqlite_migrations.py` — SCHEMA_VERSION=1, DDL constants, ordered migrations, bootstrap, inventory verification, seed settings, user_version handling, typed migration errors. Deps: sqlite_database, stdlib. AC-003/004. Tests: test_sqlite_database. Invariants: transactional; no downgrade/recreate; exact object inventory; fixed literal DDL.
10. `infrastructure/sqlite_job_run_repository.py` — JobRunSqliteRepository implementing port: insert, guarded update, newest(limit), active(), recovery updates; row mapping; no JSON interpretation (opaque result_json). Deps: ports, sqlite_database, stdlib. AC-008/009/010/011/012/013/017. Tests: test_job_run_persistence. Invariants: parameterized SQL; rowcount checks; no DELETE; no result decode.
11. `infrastructure/sqlite_settings_repository.py` — SettingsSqliteRepository: read/read_all/upsert; strict value_version typeof check; no JSON decode (service does). Deps: ports, sqlite_database. AC-005/006. Tests: test_settings_service. Invariants: key parameterized; no default substitution; no overwrite on read.
12. `infrastructure/sqlite_audit_repository.py` — AuditSqliteRepository: append, newest(200) ordered; strict canonical ordering; entity_id constraints enforced by schema. Deps: ports, sqlite_database. AC-014/015/016. Tests: test_audit_log. Invariants: append-only; no update/delete methods; no payload rendering.
13. `ui/dialogs/__init__.py` — marker/exports. AC-007/016.
14. `ui/dialogs/settings_dialog.py` — SettingsDialog: two operator prefs, save/cancel, field-level validation messages, fixed save failure message, shows current saved values; no internal keys editable. Deps: application.settings_service, domain.settings, PySide6. AC-005/006/007/018. Tests: test_settings_service + UI smoke. Invariants: no false saved claim; no nav changes; safe text.
15. `ui/dialogs/audit_log_dialog.py` — read-only QTable/QList of newest 200, no edit/delete/export, fixed failure warning on corrupt payload, no payload rendering on failure. Deps: application services, PySide6. AC-014/016. Tests: test_audit_log + UI smoke. Invariants: read-only; all-or-nothing display; no untrusted text.
16. `tests/workbench/test_sqlite_database.py` — path, pragmas, migration, inventory equality, future version, foreign tables, rollback, integrity, constraint tests (SQL GLOB validator, version typeof, UUID, INDETERMINATE shapes). AC-001..004, 008/009/014. Invariants: temp dirs only; no production DB.
17. `test_settings_service.py` — settings positive/negative, A2, version strict, atomicity, corrupt records, ten-ID parity? Parity maybe here or workbench_services. Put parity in test_workbench_services to import NAV_ITEMS. AC-005/006/007/018.
18. `test_job_run_persistence.py` — six states, round-trip, transitions, PREPARED ordering (collector call count zero), atomic rollback, latest-50, recovery, INDETERMINATE shapes, error validator lengths. AC-008..013, 017.
19. `test_audit_log.py` — 8 event payloads, pair matrix, entity IDs, append-only triggers, newest 200, corrupt payload behavior, error_class validator. AC-014/015/016.
20. `test_workbench_services.py` — composition, startup code set exactly 8, production factory, no memory fallback, AST boundaries, ten-ID parity, corrupt settings startup abort, storage gate. AC-002/018/021/022.
21. `app.py` (MODIFY) — production services factory, startup before QApplication, nonzero exit, explicit create_main_window(services required), no silent memory path; preserve factories. AC-001/018/020.
22. `job_controller.py` (MODIFY) — optional persistence port; PREPARED commit-before-worker; transition persistence; SAVED/NOT_SAVED; gate; recovery? recovery is services. Preserve worker/thread model. AC-008..013, 017/018.
23. `ui/main_window.py` (MODIFY) — menus (Workbench→Settings, Tools→Event/Audit Log), services injection, storage warning banner/status, close-time warning; preserve close guard. AC-007/016/018/022.
24. `ui/pages/job_center_page.py` (MODIFY) — persistent vs session notice, persistence badge, START_REJECTED message, unchanged defaults/memory-only text. AC-008/018/022.
25. `test_job_controller.py` (MODIFY) — persistence tests/fakes, ordering, failure paths, preserve existing.
26. `test_ui_smoke.py` (MODIFY) — menus/dialogs, close guard with services, memory-only default, ten nav entries.

Public APIs: name classes/functions.

### A1 matrix

Table: code | detection | exit | stderr literal | test. Exactly 8 rows. State count = 8 once.

### Storage transition table

Cases A/B/C rows + gate transitions. Also failure-specific gate table.

### UI messages

Exact literals; note ASCII-only, fixed.

START_REJECTED_MESSAGE maybe should mention no run started and not saved. "Start rejected: the run could not be saved, so the diagnostics task was not started." Good.

PERSISTENT_NOTICE_TEXT = "History for completed jobs is stored locally on this computer and is restored when the application restarts."

Storage degraded warning: "Storage is degraded: new changes cannot be saved in this session. Existing saved data is unchanged."

Settings save failure: "Settings were not saved. The previously saved value is still active."

Audit viewer failure: "The audit log could not be read safely. No events are displayed."

CLOSE_STORAGE_WARNING: "Some changes could not be saved. The application will close now."

Generic startup stderr: "QUANTFORGE Workbench startup failed [STARTUP_STORAGE_UNEXPECTED_FAILURE]: Local storage could not be initialized."

Also startup per-code templates.

No message says "saved" after failure. Check PERSISTENT_NOTICE (says stored locally—true generally). Good.

### Consistency review section

List the 15 reconciliations with statements.

### Final statement exactly

"READ-ONLY PLAN REVISION 5 COMPLETE — AWAITING ALICE REVIEW."

Implementation authorization NOT APPROVED. qf-implementer NOT ENABLED.

I must not include anything after the exact final line? The requirement: "Final statement must be exactly: ...". I can put the disposition lines before it, then the exact statement as the last line. Yes.

Let me be careful: "Final statement must be exactly" — so the last line should be that sentence. I'll ensure.

Now, regarding "Do not claim a fresh local Git preflight." I'll include an explicit evidence note.

Also "Never infer that a command/test/build passed" — all statuses PLANNED/NOT EXECUTED.

Let me now write. It will be long. Use headings and tables. Avoid over-explaining.

One more nuance: "Settings entity_id limited to the five approved keys" — yes.

"Keep application entity_id exactly 'workbench'." — yes.

"error_detail GLOB '[A-Za-z_]*'" — corrected. Ensure no occurrence of the defective pattern anywhere. Also for job_id etc. I use the same corrected pattern. Good. Note: `[A-Za-z_]*` alone would accept "A/"? No, `*` matches any chars, so `GLOB '[A-Za-z_]*'` with `NOT GLOB '*[^A-Za-z0-9_]*'` is the full-string constraint. Correct. For one-char "A": pattern `[A-Za-z_]*` matches "A" (first class then zero arbitrary). Yes.

A subtlety: SQLite GLOB `*` matches any sequence including empty; `[A-Za-z_]*` on "" fails (needs one char). length BETWEEN 1 protects. Good.

For 256-char: length 256 passes; regex `{0,255}` allows total 1..256. Good.

Python regex: `re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]{0,255}', value)`. For empty, returns None. For 256, first char + 255 = 256 → match. For 257 → no match. Good.

Now "Apply the same safe class-name validation to the audit event error_class field." Yes.

Do not introduce wall-clock ordering constraints — explicitly state none.

"Four job.finished transition pairs" — table.

"All eight event payload schemas" — table.

"All atomic transaction sequences" — T1-T9.

"Six M03 states and exact legal transitions" — table.

"PREPARED commit-before-worker ordering" — sequence.

"Global write gate and every failure class" — tables.

"Startup recovery and corrupt-data behaviour" — section.

"Domain/Application/Infrastructure/UI dependency direction" — section with allowed edges and banned edges.

"Exact schema v1 and object inventory" — 3 tables, 3 indexes, 4 triggers, 1 user_version.

"All 22 ACs" — yes.

"Exact 26 paths" — yes.

"All stop conditions" — yes.

"Exact operator messages" — yes.

Evidence labels — throughout.

Let me also mention "Reproduce all 22 AC rows with unchanged identifiers, scope and acceptance meaning." I'll copy the criterion text exactly.

Potential issue: The Mission says "Status: DRAFT / OWNER REVIEW REQUIRED / NOT APPROVED". The Owner Approval record says APPROVED. I'll note both labels: Mission document status HISTORICAL DRAFT; Owner acceptance VERIFIED via AUTH-001; do not claim the Mission file itself was edited. Good.

Also "CISD Strategy Specification remains DRAFT / NOT APPROVED" — mention in safety baseline; not central but include in disposition.

Now, about "The 9 missing relative links all originate from session-77b59800..." — record exactly. Note Revision-4 archive not listed. CI run 209. Good.

Let me write the final answer.

I need to keep the plan internally consistent: if I say "exactly 8 startup codes", all tables use 8. If I say "4 triggers", list 4. If "3 indexes", list 3. If "3 tables", list 3.

Let me double check trigger for audit append-only: SQLite triggers on UPDATE/DELETE. Also job_runs DELETE trigger. Total 4:
1. trg_job_runs_update_guard
2. trg_job_runs_no_delete
3. trg_audit_events_no_update
4. trg_audit_events_no_delete

Yes.

Autoindexes: run_id PK, settings key PK, audit event_id PK → 3 sqlite_autoindex objects. Inventory test filters `name LIKE 'sqlite_autoindex_%'` and asserts exactly 3 internals? We can state: "expected internal autoindexes: sqlite_autoindex_job_runs_1, sqlite_autoindex_settings_1, sqlite_autoindex_audit_events_1" and assert them. That's deterministic. Include in inventory. Then total objects: 3 tables + 3 named indexes + 3 autoindexes + 4 triggers = 13, plus sqlite_schema internal. State exact.

Wait: Does a TEXT PRIMARY KEY on a rowid table create sqlite_autoindex? Yes, unless WITHOUT ROWID. To avoid ambiguity, we could declare `PRIMARY KEY` and assert autoindex names. I'll list them as expected SQLite-generated. If implementation differs (e.g., INTEGER PK), test fails—good. But we can't be 100% certain of autoindex naming across SQLite versions; names are stable: `sqlite_autoindex_<table>_<n>`. Fine. Alternatively define tables `WITHOUT ROWID` for settings/audit? Then PK is the table itself, no autoindex. But job_runs needs rowid? Not really. WITHOUT ROWID complicates. Keep standard.

Actually, for a `TEXT PRIMARY KEY` column declared as `run_id TEXT PRIMARY KEY`, SQLite creates `sqlite_autoindex_job_runs_1`. Yes.

Inventory equality test can assert:
- `SELECT type,name FROM sqlite_master WHERE name NOT LIKE 'sqlite_%'` → exact 10 rows (3 tables + 3 indexes + 4 triggers).
- `SELECT name FROM sqlite_master WHERE type='index' AND name LIKE 'sqlite_autoindex_%'` → exact 3 expected names.
Good.

Now, one more consistency: `payload_schema_version` vs `value_version`. Both integer checks. Good.

JSON canonical string length bounds: settings 4096; audit 8192; result_json maybe 65536 (diagnostics snapshot small). Use 65536.

Event payload exact keys:

1. application.started: {"app_version": str}
2. application.closed: {"app_version": str}
3. settings.changed: {"key": key, "value_version": int, "new_value": typed}
4. job.prepared: {"job_id": str, "job_version": str}
5. job.started: {"job_id","job_version","from_state":"PREPARED","to_state":"RUNNING"}
6. job.blocked: {"job_id","job_version","reason_code":"ACTIVE_RUN"|"UNKNOWN_JOB"}
7. job.finished: base {"job_id","job_version","from_state","to_state"}; FAILED adds "error_class"; PASSED/RUNNING→INDETERMINATE add "duration_seconds". PREPARED→INDETERMINATE has no duration. Define exact per-pair key sets.
8. job.recovered_indeterminate: {"job_id","job_version","prior_state":"PREPARED"|"RUNNING"}

Note application.started/closed could include "storage_status", but keep minimal.

For job.blocked, actual M03 `_record_blocked` uses summary constants and error_detail=""; job definition may be None → job_id "unknown", job_version "unknown". Schema job_id allows "unknown" (identifier-safe). reason code UNKNOWN_JOB. Good.

For job.finished RUNNING→INDETERMINATE, duration real (from `_elapsed`) — always non-None when RUNNING started (monotonic_started set on start). Yes.

For job.finished PREPARED→INDETERMINATE, no duration key at all; DB duration NULL. Good.

For RUNNING→PASSED, result exists; event payload doesn't carry result (privacy/size). Good.

For RUNNING→FAILED, error_class from worker signal; may be invalid identifier (custom exception with weird name). If invalid → case B, don't truncate.

Now "settings.changed new_value" typed. Strict JSON types. The event payload must include the new value; non-sensitive by allowlist.

Atomic transaction for settings: upsert + event. Good.

Event payload `new_value` for bool/int/string; decoded strictly.

### Settings decode version

`value_version` column must be `type(v) is int` in Python (sqlite3 returns int). Reject bool (sqlite3 returns int for bool stored? We store int). Fine.

### Operator input validation vs internal invariant

Field-level messages for settings dialog:
- invalid width: "Window width must be a whole number between 1024 and 3840."
- height: "Window height must be a whole number between 640 and 2160."
- nav id internal only, never operator-edited.
- save failure: fixed.

I can include these as field-level constants; requirement asks for fixed field-level validation message. Provide at least examples, and the main literals. I'll include a small table of field messages.

### "No value is silently truncated"

State policy: all length validators reject; no `[:256]` anywhere; DB CHECK + Python pre-validation; test asserts stored value equals input for 256 and no row for 257.

### AST boundary tests

- Scan new domain modules + infrastructure + application/ports.py + application/settings_service.py for imports of `PySide6`, `quantforge_workbench.ui`, `quantforge_workbench.diagnostics`, `quantforge_workbench.job_controller`.
- `workbench_services.py`: allow `quantforge_workbench.diagnostics` (and thus PySide6 transitively) but forbid `quantforge_workbench.ui` and `job_controller`? WorkbenchServices may not need job_controller; forbid.
- Blanket assertion excludes `domain/job_registry.py` with reason; no assertion covers all domain/**.
- Test for production `app.py` retaining UI wiring is allowed.
- Also assert `ui/navigation.py` is imported only by UI/test modules: scan non-UI source for `ui.navigation` import; allowed only `app.py`? app imports main_window, not navigation. UI modules allowed. Test files allowed.

### Composition detail

`WorkbenchServices` owns connection, repositories, settings service, audit service, storage status, snapshot codec. Constructed only on GUI thread. Passed to MainWindow and JobController. `MainWindow` constructs `JobController(self, persistence=services.job_persistence)`? If MainWindow receives services, it can construct controller. To avoid circular imports: domain/app don't import ui; ui imports app/application. Fine.

`app.run`:
```python
def run(argv=None, *, services_factory=build_production_workbench_services):
    try:
        services = services_factory()
    except StartupFailure as failure:
        sys.stderr.write(failure.operator_line + "\n")
        return 1
    application = create_application(argv)
    window = create_main_window(services=services)
    ...
```
No QApplication before services. If `create_application` fails, that's not storage; propagate? Keep.

`create_main_window(*, services: WorkbenchServices)` — required. But existing tests may call `create_main_window()`; test_ui_smoke is modifiable. Other tests? Only allowlisted test files may change; tests outside allowlist might call app.create_main_window. Let me check tests for create_main_window usage. I can't grep, but I could read test_ui_smoke.py. Let me do that to be safe, since changing the signature could break unallowlisted tests (test files other than the two? only test_ui_smoke is allowlisted). Let me read test_ui_smoke.py quickly.

**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\tests\\workbench\\test_ui_smoke.py",
  "limit": 80
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\tests\workbench\test_ui_smoke.py, lines 1-80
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
[Output truncated. Continue reading with offset: 81]

---

## Assistant

_Thinking:_

test_ui_smoke constructs WorkbenchMainWindow directly likely with job_controller. So keeping WorkbenchMainWindow's services optional default (None → memory-only) preserves it, and test_ui_smoke is modifiable anyway. app.create_main_window signature: tests may call it. Let me check quickly whether test_ui_smoke uses app.create_main_window. Reading further is optional; I can design create_main_window(services: WorkbenchServices | None = None) with a hard guard? Requirement: "Production app.run() always constructs persistent WorkbenchServices before QApplication/window creation" and "Any test injection seam must be explicit and separate from the production default." It doesn't require create_main_window to reject None. But "production Workbench must never start in memory-only mode because services were accidentally omitted." So create_main_window(parent=None, *, services=None) could still allow accidental omission if run uses default. To guarantee, make `run` require construction explicitly (it does, via factory) and make `create_main_window` take `services` as keyword with **no default**? That could break existing tests calling `create_main_window()`. But only test_ui_smoke (allowlisted) likely does. Let me check by reading the rest around factory tests.

**Tool: read**

**Input:**
```json
{
  "limit": 120,
  "offset": 80,
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\tests\\workbench\\test_ui_smoke.py"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\tests\workbench\test_ui_smoke.py, lines 80-199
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
[Output truncated. Continue reading with offset: 200]

---

## Assistant

_Thinking:_

WorkbenchMainWindow() with no services must remain valid for existing tests (memory-only). Good — keep that default.

app.create_main_window — check if used. Search would need grep; let me just design it with `services: WorkbenchServices | None = None` and add a separate production-only guard: `run()` asserts services is not None (it always constructs). And `create_main_window()` without services returns memory-only window (test/legacy). But requirement: "Any test injection seam must be explicit and separate from the production default." So:
- `create_main_window(parent=None, *, services: WorkbenchServices | None = None)` — explicit seam; no services → memory-only (documented non-production).
- `run(argv, *, services_factory=build_production_workbench_services)` — production default; constructs services first.
- A test asserts `run`'s default factory is the production one and that `run` calls it before `create_application` (monkeypatch order).
- No code path in `run` can pass None.

That satisfies "must never start in memory-only mode because services were accidentally omitted" because run cannot omit (factory default). If someone calls create_main_window directly, that's not `run` and is an explicit test/embedding seam. Document.

Alternatively make `create_main_window` require services and update test_ui_smoke; but WorkbenchMainWindow() still default. Existing test may call app.create_main_window. Let me check quickly by reading test_ui_smoke for "create_main_window". Could read whole file (maybe 1000 lines). I can use read with offset chunks, but not grep. Search visually: I'll read lines 900-1100 maybe. The file might be ~1500 lines. Hmm.

Not critical: keeping `services=None` default preserves compatibility. I'll do that.

Now, app.run must construct services before QApplication. But `build_production_workbench_services` imports infrastructure only; no Qt. Good. `create_application` after services success.

If QApplication creation fails after services open, close connection? Define best-effort `services.close()` in except; not critical.

Close-time: `MainWindow.closeEvent` after active-run guard passes: call `services.shutdown()` which attempts application.closed if gate AVAILABLE; on failure show status warning but allow close. It must not block close.

A6: preserve active-run guard exactly; after that, storage warning allowed, close proceeds.

Now about `application.closed` audit event: should it be written on every close? Mission says audit includes application.closed. If gate AVAILABLE, write atomically. If fails, gate DEGRADED and show CLOSE_STORAGE_WARNING, still close. If gate already DEGRADED, do not attempt (no write retry) and maybe show warning? The instruction: "application.closed is written only while the storage gate still permits it. A failed close-time settings write must not be followed by a misleading successful audit event." So if any close-time settings write fails, gate DEGRADED, skip application.closed, show warning, close.

Do we write close-time settings at all? Window size / last page preferences are saved at close. Yes: on close (after guard), if remember_last_page/restore_window_size enabled, write internal values (last_selected_nav_id, window_width/height) + settings.changed event in one transaction. If fail → DEGRADED, warning, no application.closed, close. If success → then application.closed in a separate transaction. If application.closed fails → DEGRADED, warning, close. This is A6.

Note: settings.changed for internal values is an application-code update (no operator dialog). Validate before SQL (case A if somehow invalid → skip write, no gate change? Internal invalid is case B → DEGRADED). Window size could be out of range if user resizes below min? Min is 1024x640 so within range; max may exceed 3840 on large monitors → case B? Better clamp? "Do not truncate or coerce." If window width >3840, writing would violate range; that's an internal invariant violation → case B → DEGRADED and warning at close. That seems harsh but truthful; alternatively skip saving size if out of range with a fixed field message. But "do not coerce" refers to invalid persisted/input values. Window size is application-generated; clamping is coercion. Could simply not save out-of-range size and leave previous saved value, with a safe notice; that's case A-like (reject before SQL, no gate change) because the generated value is invalid input to the settings contract. Hmm but it's not operator input. I'll classify out-of-range generated size as case B? The instruction case B is "internal persistence invariant violation" — a generated value violating the contract is exactly that. So DEGRADED at close, warning, no false save. Document. But this could degrade storage merely because the user maximized on a 4K+ monitor (3840 max equals 4K width; border may make 3840 exactly; >3840 possible on 5K). Mission's proposed range is 1024–3840, so a 5K window can't be saved. That's a product limitation in the Mission, not ours to change. Define behavior: if out of range, do not save the size setting; keep previous persisted width/height; show a fixed non-blocking notice; do not mark DEGRADED (no persistence attempted, no invariant violation of stored data). This is more sensible: validate generated candidate against the settings contract before building the write; if invalid, skip that setting (no write, no audit, no gate change) and show "Window size was not saved because it is outside the supported range." That's a fourth sub-case but not invalid operator input. To keep three cases, fold into case A: "invalid candidate input (operator or application-generated) rejected before SQL; no write/audit/gate change." But case A is defined as invalid operator input. I can extend A to "invalid value input, before SQL" with sub-bullets. The prompt specifically separates invalid operator input. I'll define A as "invalid value input (operator-facing or application-generated), rejected before SQL" — but that slightly deviates. Better: keep A strictly operator input; add "A′ internal value candidate outside contract" as a documented sub-case of A with no gate change and no write. Hmm, risk of inconsistency.

Simplify: Save window size only if both dimensions are within range; otherwise skip size persistence and keep prior value, with a fixed notice. Classify as "pre-SQL validation rejection (case A semantics: no DB write, no audit, no gate change)" while noting it is application-generated, not operator input. The distinction matters less than correctness. But the prompt wants a complete transition table for A/B/C. I can add a row "A2 (generated candidate)"? They asked "all three cases". Adding a clearly labeled sub-row under A is fine, not contradictory.

Alternatively, don't save window size at close at all? Mission requires restore window size preference working. It must save. Use min/max clamp? Prohibited "coerce" for invalid values. Skipping is truthful.

I'll define: candidate validation failure before SQL → no write/audit/gate; fixed notice. This is case A behavior applied to any value candidate; operator dialog and close-time path share it. State that case A is not limited to operator input but includes application-generated candidates; the defining property is pre-SQL rejection. The prompt's case A definition is "invalid operator input"; I'll keep the operator case as A and add "A-generated" as a subcase with identical effects. Good.

### Job history hydration

Load newest 50 rows ordered by created_at DESC, run_id DESC, reverse to oldest-first for display? M03 history oldest first. Hydrate list oldest-first of the newest 50. Validate each row's state shape and result JSON; corrupt → startup abort (case C startup). Set persistence SAVED for hydrated rows. Active rows recovered before hydration (so none active). If >50, keep only 50 in memory; DB retains all.

Do hydrated runs show in history? Mission AC-020 expects restored record across restart. Yes. Page shows persisted history plus new runs. In-memory cap 50.

### JobCenterPage persistence badge

For each record, show "Saved" or "Not saved" only if persistence status present; memory-only shows nothing. Never "Saved" unless commit. Persisted notice text switches. Existing test_job_center_page.py (unmodified) tests memory-only default; since default controller has no persistence, it shows SESSION_NOTICE_TEXT. Good.

### A5 exact existing assertions

I read some. I can state: test_job_center_page.py asserts exact memory-only notice and object names; it remains unchanged. I should not overclaim specific assertions I haven't read fully. I can cite SESSION_NOTICE_TEXT and EMPTY_STATE_TEXT verified in source, and say existing tests constrain them (historical/verified? I haven't read the test). Better: "test_job_center_page.py is outside the allowlist and must remain unchanged; it is the regression constraint for the memory-only rendering. Its exact assertions are not restated here beyond the verified constants." That's honest.

### Startup error codes and failure mapping

Map exceptions:
- Path invalid → STARTUP_STORAGE_PATH_INVALID
- sqlite3.OperationalError on connect/permission → STARTUP_DATABASE_OPEN_FAILED
- PRAGMA read-back mismatch → STARTUP_PRAGMA_VERIFICATION_FAILED
- integrity_check != 'ok' / foreign objects → STARTUP_INTEGRITY_CHECK_FAILED
- user_version > SCHEMA_VERSION → STARTUP_SCHEMA_VERSION_UNSUPPORTED
- migration exception → STARTUP_SCHEMA_MIGRATION_FAILED
- recovery exception → STARTUP_RECOVERY_FAILED
- anything else → STARTUP_STORAGE_UNEXPECTED_FAILURE

Order of checks: path → open → pragmas → integrity → user_version → migrate → inventory verify (maps to INTEGRITY) → recovery → hydration/decode (maps to INTEGRITY) → application.started (failure? If audit write fails at startup, is that startup failure? Mission says startup event failure should be visible/fail closed. Map to STARTUP_STORAGE_UNEXPECTED_FAILURE? Better add a code? We have exactly 8; application.started failure is a storage write failure at startup. Could map to `STARTUP_STORAGE_UNEXPECTED_FAILURE`, but that's vague. Alternatively `STARTUP_INTEGRITY_CHECK_FAILED` no. Hmm. A1 set of 8 must cover startup failures including application.started. Maybe define code 6 as `STARTUP_STARTUP_EVENT_FAILED`? Then recovery needs a code too. Let's redesign 8 codes to cover all startup phases cleanly:

1. STARTUP_STORAGE_PATH_INVALID
2. STARTUP_DATABASE_OPEN_FAILED
3. STARTUP_PRAGMA_VERIFICATION_FAILED
4. STARTUP_SCHEMA_INTEGRITY_FAILED (inventory/foreign objects/corrupt persisted data)
5. STARTUP_SCHEMA_VERSION_UNSUPPORTED
6. STARTUP_SCHEMA_MIGRATION_FAILED
7. STARTUP_RECOVERY_FAILED
8. STARTUP_APPLICATION_EVENT_FAILED (application.started write/commit)

Then "unexpected" maps to one of these by phase; phase 0 path, phase 1 open, phase 2 pragma, phase 3 integrity, phase 4 version, phase 5 migration, phase 6 recovery, phase 7 app event. Every startup exception is classified by phase. No generic code needed. That's cleaner and exactly 8. But what about unexpected exceptions (e.g., MemoryError) in phase? Map to the phase code (fail closed, fixed text). Good. Rev4 had "eight codes" per prompt; likely similar. I'll use these 8.

A1 matrix: phase → code → detection → stderr → exit 1 → test.

Startup stderr line format: `QUANTFORGE Workbench startup failed [<CODE>].` plus fixed sentence per code. Keep no raw detail.

### Startup application.started event

After services ready (migration/recovery/hydration), write application.started in one transaction before returning services. If it fails → STARTUP_APPLICATION_EVENT_FAILED, close connection, exit 1. This guarantees no window if audit can't write.

### "Storage status remains separate from M02 HealthStatus"

Define `StorageStatus` enum in application/ports.py (or workbench_services). No reuse of CheckStatus/HealthStatus. UI shows separately. Tests assert no import of diagnostics health into storage status? Source scan.

### "Infrastructure receives only primitive or Qt-free DTO/Protocol data"

Yes: JobRunRow etc.

### Domain/Application/Infrastructure/UI direction

Allowed:
- domain/* → stdlib, domain.capability_registry (Qt-free)
- infrastructure/* → domain (Qt-free), ports, stdlib
- application/* → domain, ports, infrastructure implementations (composition root only in workbench_services), diagnostics (only workbench_services)
- ui/* → application, domain, PySide6
- app.py → application composition, ui
Banned:
- domain new → ui, infrastructure, application, diagnostics, job_controller, PySide6
- infrastructure → ui, application services (except ports), diagnostics, job_controller, PySide6
- application (except workbench_services) → ui, PySide6; workbench_services → no ui
- ui → infrastructure directly (must go through application services)
- job_controller → infrastructure/sqlite directly (uses port)
- worker → services/repo/connection/UI (unchanged)

`domain/job_registry.py` exception documented: imports diagnostics (Qt). Not modified. No blanket domain Qt-free claim.

### Settings internal keys and operator dialog

Operator preferences: remember_last_page, restore_window_size. Internal: last_selected_nav_id, window_width, window_height. Dialog exposes only two checkboxes; internal values written by app code. Fixed ten IDs validation for last_selected_nav_id.

### Save semantics

- Toggling remember_last_page off/on saves boolean + event.
- On close, if remember_last_page true, save last_selected_nav_id; if restore true, save width/height. Each setting+event atomic; multiple settings → separate transactions or one transaction? Mission: "A settings change and its event record must be atomic." For multiple close-time changes, group into one transaction with multiple settings.changed events? That is atomic for all. Define one transaction containing all candidate settings updates + one settings.changed event per changed key. If any validation fails, exclude that key (case A) without failing others? Simpler: validate all first; write the valid subset in one transaction with one event per changed key. If transaction fails → rollback all, DEGRADED, warning, close. Good.
- Dialog save (two prefs) → one transaction with up to two upserts + events.

### Audit viewer query

`SELECT ... ORDER BY occurred_at_utc DESC, event_id DESC LIMIT 200`. Strict parse all. Read-only. No export.

### "newest-200 viewer requirement"

Yes.

### Event immutability

DB triggers reject UPDATE/DELETE for any row, including repair. Corrupt payload cannot be fixed through the app (by design). Document limitation.

### "No write retry"

After DEGRADED, all write methods raise `StorageDegradedError` without touching SQL. Reads may continue where safe (job history hydration already done; audit viewer read is allowed but if it fails → stays DEGRADED). No automatic retry.

### "Whether the application remains open" for corrupt audit payload

Yes, remains open; only the dialog fails. Startup corrupt settings/job result → app does not open.

### Failure matrix rows

Let me enumerate:
1. LOCALAPPDATA missing/unsafe
2. DB open/permission failure
3. DB corruption
4. PRAGMA mismatch
5. Future schema version
6. Foreign tables/user_version 0
7. Migration rollback
8. Schema inventory mismatch
9. Corrupt settings JSON
10. Unsupported settings version
11. Wrong settings JSON type/range
12. application.started failure
13. Recovery failure
14. PREPARED commit failure
15. job.started failure
16. BLOCKED write failure
17. job.finished failure
18. Settings/audit write failure
19. Invalid/oversized error_detail/error_class payload (case B)
20. Corrupt job result payload (startup)
21. Corrupt audit payload (runtime viewer)
22. Process termination PREPARED/RUNNING (recovery)
23. Unexpected worker termination (INDETERMINATE)
24. Off-GUI-thread access
25. Close-time settings failure
26. Illegal transition (trigger)
27. UPDATE/DELETE attempt (trigger)
28. 257-char identifier (case A/B?)
29. Invalid operator settings input

That's a lot; table with concise cells.

### Stop conditions

Mission §9 plus Rev5 additions.

### Pre-implementation gates

From Addendum §5, restate as NOT EXECUTED for this plan. Exact HEAD etc.

### Evidence labels

Use a legend: VERIFIED, HISTORICAL, UNVERIFIED, BLOCKED, PLANNED, NOT EXECUTED, NOT APPROVED, ALICE-VERIFIED.

Careful: The prompt says "Explicitly distinguish: VERIFIED / HISTORICAL / UNVERIFIED / BLOCKED / PLANNED / NOT EXECUTED / NOT APPROVED." Use exactly these plus ALICE-VERIFIED (they used it). Fine.

### Local checkout identity

Say: "Local checkout identity and synchronization: UNVERIFIED. No Git command was executed. Source files were read from the local working tree; their content is VERIFIED as working-tree content, not as commit 44fe948."

### 26-path presence/absence

I verified via globs that all 20 CREATE paths are absent? I only know they're not in the src glob list. For example, application/ doesn't exist (glob showed no application files). infrastructure/ absent. ui/dialogs/ absent. tests: the 5 new test files absent. I can state "absent in the local working tree at inspection time (VERIFIED by directory/glob inspection)" but the Addendum gate requires 20/20 absence at exact HEAD; that's a different claim. I'll label: "Working-tree absence: VERIFIED (glob). Exact-HEAD 20/20 gate: NOT EXECUTED (no Git authority)." Similarly 6 MODIFY paths exist (VERIFIED).

Good.

### AC-019 baseline

205/205 HISTORICAL; 224/224 HISTORICAL at 751da21; fresh baseline NOT EXECUTED.

### AC-020 GUI evidence

NOT EXECUTED; requires Windows GUI.

### CI debt impact

AC-019 doesn't require CI; §10 definition requires exact-SHA CI pass. So completion BLOCKED by separate debt until resolved. State.

Now write. I'll aim for a thorough but readable document. It will be maybe 6000-9000 words. That's acceptable given requirements.

Let me carefully compose the 22 AC table. I'll use the exact criterion text but perhaps trim the "Required evidence" column and integrate our test mapping. The requirement: "Reproduce all 22 AC rows with unchanged identifiers, scope and acceptance meaning." So criterion text should be verbatim. I'll copy from Mission lines 212-233 exactly.

AC rows mapping:

AC-001: paths database/config; tests path/negative; Windows runtime report NOT EXECUTED.
AC-002: sqlite_database, ports, controller; tests thread identity/pragmas/source inventory.
AC-003: migrations/database; tests fresh/repeat/failure/newer.
AC-004: migrations; inventory equality + constraint tests.
AC-005: domain/settings, settings_service, settings repo/dialog; tests all keys/boundaries.
AC-006: settings_service/workbench_services; atomic rollback + GUI reload.
AC-007: settings_dialog/main_window/job_center?; tests ten nav parity + GUI.
AC-008: job repo/controller/codec; six states + round-trip.
AC-009: job_models unchanged + DB trigger; transition tests.
AC-010: controller; fault injection collector calls 0.
AC-011: ports/workbench_services/job repo/audit repo; injected audit failure rollback.
AC-012: controller hydration/repo; >50 test.
AC-013: migration? recovery service; fixture/restart.
AC-014: domain/audit_events, audit repo; payload tests.
AC-015: migrations triggers; tests.
AC-016: audit dialog; UI test + screenshot.
AC-017: controller/ports; thread identity.
AC-018: workbench_services/app/dialogs; fault injection/manual.
AC-019: all; full suite.
AC-020: app/composition; Windows GUI.
AC-021: all; dependency diff/secret scan.
AC-022: main_window/system status untouched; assertions.

Status all PLANNED (tests) / NOT EXECUTED (runtime) / NOT APPROVED acceptance.

### 26-path matrix

I'll produce two tables. To keep cells readable, use `<br>`? Markdown supports. Better per-path bullet blocks with labeled fields. 26 blocks is long but clearer. I'll do compact bullet lines:

**1. `src/.../application/__init__.py` — CREATE**
- Responsibility: ...
- Public API: ...
- Depends on: ...
- ACs: ...
- Tests: ...
- Invariants: ...

That's 26 × 6 lines = 156 lines. Okay.

Maybe use a table with 4 columns to save space, grouping. I'll do a table for CREATE and MODIFY with columns: Path | Responsibility / API | Deps | ACs / Tests / Invariants. 20 rows. It's dense but fine.

Given the requirement "For each path retain: operation, responsibilities, public API, dependencies, ACs, tests and invariants", a table with explicit columns is best. I'll make columns: Path | Op | Responsibilities & public API | Dependencies | ACs | Tests | Invariants. Wide but complete.

I'll write.

One more consistency issue: `application/settings_service.py` vs `domain/settings.py` defaults. Domain defines specs/defaults; service orchestrates. Good.

`application/ports.py` defines `StorageStatus`? Better in ports or domain? Storage status is application-level. Put in ports.py. UI imports it via application. Fine.

`domain/audit_events.py` event builders need `JobState` and pair validation. It can import `domain.job_models` (Qt-free). Good. No cycle: job_models doesn't import audit.

`domain/settings.py` imports capability_registry (domain). No cycle.

`application/workbench_services.py` imports `diagnostics` (Qt). Codec uses DiagnosticsSnapshot. This is the only place with Qt in application. AST test excludes it from Qt-free but forbids ui.

`application/settings_service.py` must not import diagnostics/Qt.

### Settings JSON wrapper decision

I'll explicitly state: `value_json` stores only the canonical JSON encoding of the typed value; `value_version` is the separate integer encoding-version column (1). This preserves "versioned JSON values" because each row carries an explicit version and JSON payload. The decoder rejects rows whose `value_version` is not the exact integer 1. No wrapper object, no duplication. This is a reconciliation of Mission §3.2; not a deviation because the contract requires versioned JSON values, and this is one.

But could Alice view "versioned JSON" as requiring the version inside JSON? The instruction §8 says "Settings value_version must be stored as an actual SQLite integer, not merely a value comparable with 1." That strongly implies a column. So JSON payload + integer column is expected. Good.

### Audit payload schema version

Column `payload_schema_version` integer = 1, strict. JSON payload has no inner version. Consistent.

### Job result JSON

`result_json` includes `{"schema":1,...}` or relies on no version column? job_runs has no result_schema_version column. Mission says "typed, versioned JSON serializer". Include `"schema":1` inside the result JSON object. Yes.

### Timestamps

All stored as canonical UTC TEXT (`...Z`). M03 records use timezone-aware local datetimes; codec converts to UTC with `astimezone(timezone.utc)`. Display converts to local? Existing UI uses `format_checked_at` on local datetime. Hydrated runs need datetime objects; decode to aware UTC datetime; page formats. `format_checked_at` probably displays tz. Fine. Note: do not fabricate local ordering; store UTC.

### "Do not introduce wall-clock ordering constraints"

No CHECK comparing started/finished/created.

### Duration

REAL >= 0. Python rejects bool/non-number/negative. Store float; None stays NULL. No duration on PREPARED/RUNNING/BLOCKED; required PASSED/FAILED; optional INDETERMINATE per check.

### Summary

Fixed code text only; not user input. Length 1..512. No message from exceptions.

### Error detail state rules

FAILED requires nonempty. Others empty. Is INDETERMINATE error_detail always empty? Yes verified. Include.

Wait: `_on_worker_failed` from PREPARED calls `transition_run(..., duration_seconds=None, summary=...)` without error_detail, so remains "". Good.

### Job id/job version for BLOCKED unknown

job_id "unknown", job_version "unknown" — both match safe identifier. Good. Event payload job.blocked includes job_id/version "unknown".

### AC-010 fault injection

If PREPARED insert fails: `start_run` returns None, collector calls 0, no worker thread, no history row. Test.

But existing `start_run` return type change could affect callers (page). Page calls `controller.start_run()` and ignores return? Let me check job_center_page's run handler. It probably uses history_changed signal. Let me read lines 120-220 to confirm.

**Tool: read**

**Input:**
```json
{
  "limit": 120,
  "offset": 120,
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\src\\quantforge_workbench\\ui\\pages\\job_center_page.py"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\ui\pages\job_center_page.py, lines 120-239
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
[Output truncated. Continue reading with offset: 240]

---

## Assistant

_Thinking:_

Let me see the click handler to know how start rejection can be surfaced.

**Tool: read**

**Input:**
```json
{
  "limit": 80,
  "offset": 240,
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\src\\quantforge_workbench\\ui\\pages\\job_center_page.py"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\ui\pages\job_center_page.py, lines 240-319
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
[Output truncated. Continue reading with offset: 320]

---

## Assistant

_Thinking:_

The page ignores return; start rejection can be surfaced via a controller signal (e.g., `start_rejected = Signal(str)`) that the page connects to show an inline message. Adding a signal is within job_controller allowlist. Good: define `start_rejected = Signal(str)` emitted with fixed message on PREPARED persistence failure; page shows a label. Or page can check `start_run() is None` and show message. Since the handler can capture return, simpler: `result = self._controller.start_run(...)`; if None → set inline message. But page needs to know the fixed message constant; import from controller (`START_REJECTED_MESSAGE`). Put constant in job_controller (application-ish) or job_center_page? The message is UI text; but controller emits. Put `START_REJECTED_MESSAGE` in job_controller and page displays it. Or signal. I'll define a signal `persistence_start_rejected = Signal()` and page shows `START_REJECTED_MESSAGE` defined in page. Cleaner separation: controller signals, page text. But the instruction §10 lists START_REJECTED_MESSAGE among UI message contract. Define it in job_center_page.py. Controller emits `start_rejected` signal; page displays its own constant. Good.

However, `start_run` returning None plus signal is redundant. Choose signal for Qt idiom. Keep return type JobRun (avoid API change) and return the transient PREPARED record? But no history row. Hmm. If no history row, returning the record is harmless but callers might display it. Existing page ignores. To avoid API change and ambiguity, return `JobRun | None`; page checks. That's explicit. I'll choose `JobRun | None` and document. Tests updated (allowlisted). No signal needed. Simpler and non-Qt.

But `start_run` is called from non-Qt tests; None is fine.

### Persistence status per record

JobRun is frozen domain model; adding a persistence field would require modifying job_models.py (NOT allowed). So persistence status must live outside JobRun: controller maintains `dict[run_id, PersistenceState]` and page queries `controller.persistence_status(run_id)`. Good—no changes to job_models. For hydrated records, mark SAVED. For newly committed, SAVED. Failure, NOT_SAVED. Memory-only, None. Page shows badge accordingly. Excellent constraint compliance.

### Controller injection

`JobController(parent=None, *, jobs=None, persistence: JobPersistencePort | None = None)`. Production passes persistence; tests default None. No infrastructure import (port only).

### WorkbenchServices construction order

1. validate path
2. connect
3. pragmas
4. integrity
5. version
6. migrate/seed
7. inventory verify
8. recovery
9. hydrate newest 50
10. load/validate settings (5 rows; defaults for missing)
11. application.started
12. expose services

If any step 1-11 fails: close connection, raise StartupFailure(code).

### Settings missing row

If a key row missing at step 10: use code default for read, no insert. But migration seeded all; missing means external deletion. Is that corruption? To avoid ambiguity, define: missing row → default (allowed), and no write until an explicit save. Document. This satisfies A2 "genuinely missing setting key may use default."

### Corrupt settings at startup

Step 10 strict decode failure → StartupFailure(STARTUP_SCHEMA_INTEGRITY_FAILED), no window, no repair. Gate UNAVAILABLE (process exits).

### Corrupt job result at hydration

Step 9 decode failure → same.

### Corrupt audit at startup?

application.started writes; no audit read at startup. Viewer read at runtime. Recovery doesn't read payload. So corrupt audit doesn't block startup. Good.

### Audit immutability and corrupt payload

No repair possible via app. Document: operator must use external tooling under a separate approved procedure; M04 provides no repair path (non-goal).

### Viewer read failure gate

Runtime corrupt audit → gate DEGRADED. Does that disable settings/job writes for the rest of session? Yes, per "subsequent writes are disabled." Is that intended? The instruction §11 asks "Whether Storage becomes DEGRADED or UNAVAILABLE." I choose DEGRADED and no further writes. It's conservative. Document.

Could argue a read-only payload corruption shouldn't disable writes to other tables. But the global gate semantics say after an operational persistence/payload failure, writes disabled. Consistency wins.

### Distinguish case B vs C for corrupt audit

C: existing persisted data corrupt → no overwrite; DEGRADED; viewer fails; app open.

### "No value is silently truncated."

Add global invariant: no slicing of error_detail/error_class/summary/payloads; validators reject; SQL CHECKs reject; tests assert.

### Summary of Rev4→Rev5 corrections

16 rows corresponding to prompt sections 3-14.

### Final consistency review

Reconcile list with statements.

Now write the answer. I'll keep tables syntactically valid. Avoid extremely wide tables by splitting.

Let me begin.

Also note: I should not say "Alice final technical correction pass" as if I'm Alice. I'm qf-planner producing Rev5 for Alice review.

One more: The prompt says "Reprint the full repository-relative paths for all 26 paths. Do not use ambiguous package-relative paths." So use `src/quantforge_workbench/...` and `tests/workbench/...` everywhere in the 26 matrix. In AC table, I can use short names with a note; but to be safe, use full paths in the path matrix only, and in AC table use module names like `infrastructure/sqlite_database.py` — that's package-relative and could be called ambiguous. Better write full path there too, or define `P = src/quantforge_workbench` abbreviation? Ambiguity risk. I'll write full paths in AC table but group.

Given length, I'll use shorthand in prose only after defining: "In this document, `src/` means `src/quantforge_workbench/`"? That itself is ambiguous. The instruction targets the 26-path matrix. I'll use full paths in the matrix, and in AC table use full paths where space permits; otherwise reference path numbers (P1–P26) from the matrix. That's unambiguous! Great idea: assign IDs P01–P26 to the matrix, then AC table uses P-IDs. Perfect traceability.

Define:
P01 application/__init__.py
P02 application/ports.py
P03 application/settings_service.py
P04 application/workbench_services.py
P05 domain/audit_events.py
P06 domain/settings.py
P07 infrastructure/__init__.py
P08 infrastructure/sqlite_database.py
P09 infrastructure/sqlite_migrations.py
P10 infrastructure/sqlite_job_run_repository.py
P11 infrastructure/sqlite_settings_repository.py
P12 infrastructure/sqlite_audit_repository.py
P13 ui/dialogs/__init__.py
P14 ui/dialogs/settings_dialog.py
P15 ui/dialogs/audit_log_dialog.py
P16 tests/workbench/test_sqlite_database.py
P17 tests/workbench/test_settings_service.py
P18 tests/workbench/test_job_run_persistence.py
P19 tests/workbench/test_audit_log.py
P20 tests/workbench/test_workbench_services.py
P21 app.py
P22 job_controller.py
P23 ui/main_window.py
P24 ui/pages/job_center_page.py
P25 tests/workbench/test_job_controller.py
P26 tests/workbench/test_ui_smoke.py

All full paths in matrix with P-ID.

Now write.

I need to be careful not to accidentally claim the 8 startup codes were "verified" — they're PLANNED.

Let me also include a note: "This plan does not authorize edits; qf-implementer remains NOT ENABLED."

Okay, drafting now. I'll keep the prose tight.

For the 22 AC table, columns: ID | Acceptance criterion (verbatim) | Implementation (P-IDs) | Tests/evidence (planned) | Status. The criterion text is long; table will be wide. Maybe use a numbered list instead, each AC as a block with fields. That's more readable. I'll do a table but with criterion text as a compact paraphrase? Requirement says unchanged scope/meaning, not necessarily verbatim. To be safe, use verbatim but shorten the "Required evidence" column, not the criterion. I'll use one row per AC, 5 columns. It will be wide but okay.

Actually, verbatim AC text in a table with 5 columns on mobile is rough, but this is a technical document. Fine.

Let me write the final answer now. I'll use headings numbered 0–20.

Ensure the final line is exactly the required sentence with a period. The requirement says exactly:
"READ-ONLY PLAN REVISION 5 COMPLETE — AWAITING ALICE REVIEW."
Include the period. Last line.

Before it, state:
- Implementation authorization: NOT APPROVED.
- qf-implementer: NOT ENABLED.

Let me produce.

# QUANTFORGE WB1-M04 — PLAN REVISION 5
## Alice Final Technical Correction Pass — Read-Only Planner Output

**Role:** qf-planner — STRICT READ-ONLY
**Document status:** PLANNED / NOT EXECUTED / NOT APPROVED
**Implementation authorization:** NOT APPROVED
**qf-implementer:** NOT ENABLED
**Date of planning pass:** 2026-12-11

> This is a technical planning proposal. It does not edit any file, execute any command, run any test, open any database, launch any GUI, authorize implementation, or alter the Owner-approved Mission.

---

## 0. Evidence ledger and canonical checkpoint

| Claim | Label | Basis |
|---|---|---|
| Repository `tahanazliyan/QUANTFORGE-CISD`; branch `assistant/direct-development` | VERIFIED | Mission, Addendum, Owner Approval Record |
| Live remote HEAD `44fe9488b1417ec5d464ebf7aa493ba9a1a61ea5` | ALICE-VERIFIED | Supplied out-of-band by Alice; not fetched by this planner |
| Source-design parent `575e9c406301bd8357a4ef198d1536ecf01f39b0` | ALICE-VERIFIED | Supplied out-of-band |
| `main` = `2cfe5ce1151132b0f4874fb70b87c3206d8543ca` | ALICE-VERIFIED | Supplied out-of-band |
| Local checkout identity / synchronization to remote HEAD | UNVERIFIED | No Git operation performed or permitted |
| Mission `QF-WB1-M04-001` v0.1.0 technical scope, 22 ACs, 26 paths | VERIFIED | `docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md` |
| Owner acceptance `APPROVED — ACCEPT WB1-M04 MISSION v0.1.0` | VERIFIED | `docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_OWNER_APPROVAL_FA.md` v1.2.0 |
| Addendum `QF-WB1-M04-EXEC-ADD-001` v1.0.2 | VERIFIED | `docs/00_CONTROL_CENTER/QF-WB1-M04-EXECUTION-ADDENDUM-001.md` |
| Handoff v1.91.0 | VERIFIED | `docs/00_CONTROL_CENTER/QUANTFORGE_CISD_CURRENT_SESSION_HANDOFF_FA.md` |
| `domain/job_registry.py` imports `..diagnostics` → PySide6.QtCore at module scope | VERIFIED | `src/quantforge_workbench/domain/job_registry.py` lines 32–34; `diagnostics.py` line 44 |
| Ten navigation entries and order | VERIFIED | `src/quantforge_workbench/ui/navigation.py` lines 51–75 |
| Seven capability IDs | VERIFIED | `src/quantforge_workbench/domain/capability_registry.py` lines 59–159 |
| Six M03 states and transition table | VERIFIED | `src/quantforge_workbench/domain/job_models.py` lines 49–93 |
| Four `job.finished` transition pairs | VERIFIED | `job_models.py` lines 82–93; `job_controller.py` lines 398–465, 495–507 |
| PREPARED/RUNNING actual INDETERMINATE shapes | VERIFIED | `job_controller.py` lines 418–429, 449–459, 495–507 |
| Existing 205/205 and 224/224 baselines | HISTORICAL | Addendum §5.1; not re-executed |
| Latest Repository Quality run `48830473555` (#209), COMPLETED / FAILURE | ALICE-VERIFIED | Supplied run record; not fetched independently |
| Any M04 source implementation | NOT STARTED | No allowlisted M04 file exists in the inspected working tree |
| Any M04 test execution, migration, GUI run | NOT EXECUTED | Planner has no execution authority |
| M04 acceptance | NOT APPROVED | Owner retains acceptance authority |

**Note on Mission document status:** the Mission file’s own header still reads `DRAFT / OWNER REVIEW REQUIRED / NOT APPROVED / NOT DISPATCHED`. That header is HISTORICAL drafting state. Owner acceptance is recorded separately in `QF-WB1-M04-AUTH-001` v1.2.0. This plan does not claim the Mission file was edited.

---

## 1. Revision 4 → Revision 5 correction matrix

| # | Revision 4 defect | Revision 5 correction |
|---|---|---|
| 1 | SQL `error_detail GLOB '[A-Za-z_][A-Za-z0-9_]*'` allows arbitrary trailing content and rejects one-character identifiers | Replace with full-string constraint: `error_detail = '' OR (length(error_detail) BETWEEN 1 AND 256 AND error_detail GLOB '[A-Za-z_]*' AND error_detail NOT GLOB '*[^A-Za-z0-9_]*')`; Python `re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]{0,255}', value)`; same validator for `error_class` |
| 2 | Claimed every `domain/**` module is Qt-free | Document `domain/job_registry.py` as a pre-existing M03 legacy exception; restrict Qt-free AST tests to the new persistence domain modules and applicable allowed modules |
| 3 | Permitted `workbench_services.py` to import `ui.navigation` | Remove application → UI dependency; domain builds the fixed ten-ID set from `CAPABILITIES` + three literals; a test compares it to `NAV_ITEMS` |
| 4 | Conflated invalid operator input with persistence failure under `VALIDATION_FAILED` | Split into case A (invalid input, pre-SQL, no gate change), case B (internal invariant, gate DEGRADED), case C (corrupt persisted data, no repair) |
| 5 | INDETERMINATE CHECK omitted the impossible `started NULL / duration non-NULL` combination | Add `started_at_utc IS NOT NULL OR duration_seconds IS NULL`; keep all valid M03 shapes |
| 6 | `value_version >= 1` did not enforce SQLite integer storage type | Add `typeof(value_version) = 'integer'`; Python decoder rejects non-integer versions strictly |
| 7 | `entity_id` for `job_run` checked length 36 only | Add canonical lowercase UUID shape; keep `application` = `workbench`; keep `settings` = five approved keys |
| 8 | A1 stated “seven fixed codes” but listed eight | Enumerate exactly eight startup codes once; use the same eight in A1 matrix, application mapping, tests and failure matrix |
| 9 | Omitted literal `START_REJECTED_MESSAGE` | Provide all required literals in §13 |
| 10 | Corrupt audit payload behaviour underspecified | Define all-or-nothing strict read, no omission/repair/render, DEGRADED, app open, no retry |
| 11 | Production composition could conceivably omit services | `app.run()` always constructs persistent services before `QApplication`; failure exits nonzero before any window; explicit test seam only |
| 12 | Ambiguous package-relative path references | Full repository-relative paths for all 26 paths, with stable P01–P26 identifiers |
| 13 | CI debt risked being folded into M04 | Recorded separately; M04 allowlist unchanged |
| 14 | Storage failure semantics not separated from validation | Storage-only vocabulary `AVAILABLE / DEGRADED / UNAVAILABLE`; complete three-case transition table |
| 15 | UI messages not fully enumerated | Exact fixed literals in §13 |
| 16 | Consistency review not demonstrated | §19 reconciles every required cross-reference |

---

## 2. Canonical architecture and dependency direction

### 2.1 Declared direction

```text
PySide6 UI
  -> Application Services / Ports
      -> Domain contracts
      -> SQLite Infrastructure Adapters
          -> Python stdlib sqlite3
```

### 2.2 Allowed import edges

| Layer | May import | Must not import |
|---|---|---|
| New domain contracts (`domain/settings.py`, `domain/audit_events.py`) | stdlib; `domain/capability_registry.py`; `domain/job_models.py` | Qt/PySide6, UI, infrastructure, application services, `diagnostics.py`, `job_controller.py` |
| Infrastructure (`infrastructure/**`) | stdlib; `application/ports.py`; Qt-free domain contracts | Qt/PySide6, UI, `diagnostics.py`, `job_controller.py`, application service implementations |
| Application ports (`application/ports.py`) | stdlib; Qt-free domain contracts | Qt/PySide6, UI, infrastructure implementations |
| Application settings service (`application/settings_service.py`) | stdlib; domain contracts; ports | Qt/PySide6, UI, `diagnostics.py`, `job_controller.py` |
| Application composition (`application/workbench_services.py`) | domain, ports, infrastructure adapters, `diagnostics.py` | any `ui.*` module, `job_controller.py` |
| `job_controller.py` | domain, application ports, PySide6 | infrastructure/sqlite directly, `ui.*` |
| UI | application services, domain, PySide6 | infrastructure/sqlite directly |
| `app.py` | application composition, UI | direct SQLite calls |

### 2.3 Mandatory legacy exception

`src/quantforge_workbench/domain/job_registry.py` imports `..diagnostics`, and `diagnostics.py` imports `PySide6.QtCore` at module scope. This is a **pre-existing M03 legacy exception**.

- Do **not** modify `job_registry.py` or `diagnostics.py`.
- Do **not** claim that all `domain/**` files are Qt-free.
- The new persistence domain contracts (`domain/settings.py`, `domain/audit_events.py`) remain Qt-free.
- AST boundary tests are scoped to the new persistence modules and applicable allowed modules only.
- The pre-existing M03 registry is explicitly excluded from any blanket no-Qt assertion, with the documented reason above.

### 2.4 Navigation ID ownership

- Seven capability IDs derive from `domain.capability_registry.CAPABILITIES`.
- Three structural IDs are fixed literals in `domain/settings.py`: `dashboard`, `job_center`, `system_status`.
- Combined fixed tuple, in mandated order:
  `("dashboard", "job_center", <7 capability IDs in registry order>, "system_status")` — exactly ten.
- A regression test imports both layers and asserts this tuple equals `tuple(item.nav_id for item in NAV_ITEMS)`.
- Production Domain/Application modules never import `ui.navigation`.

### 2.5 Snapshot codec placement

- The application-level `DiagnosticsSnapshot` codec lives in `application/workbench_services.py`.
- Infrastructure receives only primitive or Qt-free DTO/Protocol data (`result_json: str | None`), never a `DiagnosticsSnapshot`, repository object, service object or UI object.

---

## 3. Production composition and startup

### 3.1 Production sequence

1. `app.run()` invokes `build_production_workbench_services()` **before** `QApplication` creation.
2. `WorkbenchServices` validates the database path, opens the single connection on the GUI/application thread, applies pragmas, verifies integrity, checks `user_version`, migrates/seeds, verifies the schema inventory, recovers interrupted runs, hydrates the newest 50 Job rows, strictly loads Settings, and writes `application.started`.
3. On any failure, `run()` writes one fixed stderr line carrying one of the eight startup codes and returns `1`. **No `QApplication` and no window are created.**
4. On success, `create_application()` constructs the `QApplication`, then `create_main_window(services=services)` builds the window and controller.
5. No production path may fall back to memory-only mode.
6. `create_main_window(parent=None, *, services=None)` is an explicit seam: `services=None` yields memory-only construction only for isolated tests/embedding. `app.run()` always passes a real `WorkbenchServices`; its default `services_factory` is the production factory.
7. Direct `WorkbenchMainWindow()` / `JobController()` construction remains permissible for existing isolated tests and must not show any persistence badge.

### 3.2 Exactly eight startup error codes (A1)

| Code | Detection phase | Fixed stderr suffix | Exit |
|---|---|---|---|
| `STARTUP_STORAGE_PATH_INVALID` | LOCALAPPDATA missing, non-absolute, unsafe, or resolves inside the repository | `The local storage location is not available.` | 1 |
| `STARTUP_DATABASE_OPEN_FAILED` | `sqlite3` open/permission failure | `The local database could not be opened.` | 1 |
| `STARTUP_PRAGMA_VERIFICATION_FAILED` | required PRAGMA read-back mismatch | `The local database configuration could not be verified.` | 1 |
| `STARTUP_SCHEMA_INTEGRITY_FAILED` | integrity check failure, foreign/unexpected objects, corrupt persisted payload | `The local database integrity check failed.` | 1 |
| `STARTUP_SCHEMA_VERSION_UNSUPPORTED` | `user_version > 1` | `The local database schema is newer than this application supports.` | 1 |
| `STARTUP_SCHEMA_MIGRATION_FAILED` | migration/seed failure or rollback | `The local database migration failed.` | 1 |
| `STARTUP_RECOVERY_FAILED` | interrupted-run recovery transaction failure | `Interrupted run recovery failed.` | 1 |
| `STARTUP_APPLICATION_EVENT_FAILED` | `application.started` write/commit failure | `The startup audit event could not be saved.` | 1 |

- Exactly eight; the set is defined once as an immutable tuple and referenced everywhere.
- No raw OS, filesystem, path, SQLite message or exception text reaches the operator.
- A1 matrix, application mapping, tests and failure matrix use this exact set and names.

### 3.3 Storage status vocabulary

`StorageStatus` enum: `AVAILABLE`, `DEGRADED`, `UNAVAILABLE`. This is storage-only. M02 `HealthStatus` is never reused, imported or altered.

---

## 4. Three-case validation semantics and storage transitions

### 4.1 Case definitions

**A — Invalid value input (operator-facing or generated candidate)**
- Detected before any transaction is opened.
- No DB row write, no audit event, no storage-gate transition.
- Fixed field-level or inline message.
- Storage remains `AVAILABLE`.
- Examples: wrong Settings type/range/enum; window size outside 1024–3840 / 640–2160; unknown key.

**B — Internal persistence invariant violation**
- Detected before SQL execution by the application/payload validator.
- Never truncated, coerced, defaulted or partially written.
- Treated as internal storage/payload failure.
- Storage becomes `DEGRADED`; subsequent writes are disabled.
- In-memory job outcome remains truthful and is marked `NOT_SAVED`.
- Examples: exception class name failing the safe-identifier regex; JSON serialization failure; attempt to write a state shape the schema rejects.

**C — Corrupt existing persisted data**
- Never overwritten, repaired, deleted or silently substituted.
- Startup discovery → fail closed with `STARTUP_SCHEMA_INTEGRITY_FAILED`; process exits before any window.
- Runtime viewer discovery → viewer fails safely; storage `DEGRADED`; application remains open; no retry.
- Examples: malformed Settings JSON; wrong Settings type/version; corrupt Job result JSON at hydration; corrupt Audit payload at viewer time.

### 4.2 Complete transition table

| Case | Detection point | DB/SQL effect | Audit effect | Gate before → after | Writes afterwards | Operator display | Process |
|---|---|---|---|---|---|---|---|
| A | Pre-SQL validator | None | None | AVAILABLE → AVAILABLE | Allowed | Fixed field/inline message | Continues |
| B | Pre-SQL payload validator or classified write failure | None | None | AVAILABLE → DEGRADED | Disabled | Fixed storage warning | Continues |
| C (startup) | Migration/integrity/hydration validation | None | None | AVAILABLE → UNAVAILABLE | Disabled | Fixed startup stderr | Exit 1, no window |
| C (runtime viewer) | Strict payload validation on read | None | None | AVAILABLE → DEGRADED | Disabled | Fixed viewer failure | Continues |
| Any write failure | Commit/exception classification | Transaction rolled back | None committed | AVAILABLE → DEGRADED | Disabled | Fixed storage warning | Continues |
| Close-time write failure | Close sequence | Transaction rolled back | No `application.closed` | AVAILABLE → DEGRADED | Disabled | `CLOSE_STORAGE_WARNING`; close proceeds | Normal exit |

`DEGRADED` never returns to `AVAILABLE` in the same session. `UNAVAILABLE` never transitions.

---

## 5. Schema version 1 — exact contract

### 5.1 Database path and connection

- Path: `%LOCALAPPDATA%\QUANTFORGE\Workbench\workbench.sqlite3`.
- Must be absolute, outside the Git worktree, and not inside any package/repository directory.
- `sqlite3` standard library only; `check_same_thread=True`; one connection owned by the GUI/application thread.
- Pragmas: `foreign_keys=ON`, `journal_mode=WAL`, `synchronous=FULL`, `busy_timeout=5000`; each read back and verified.
- `PRAGMA user_version` is the schema-version marker.
- No new dependency, no new schema version, no optional SQLite JSON function.

### 5.2 `job_runs`

| Column | Type | Null | Core constraint |
|---|---|---|---|
| `run_id` | TEXT | PK | canonical lowercase hyphenated UUID |
| `job_id` | TEXT | NOT NULL | 1–128 chars; first char `[A-Za-z_]`; rest `[A-Za-z0-9_.]` |
| `job_version` | TEXT | NOT NULL | 1–32 chars; `[0-9A-Za-z._-]` |
| `state` | TEXT | NOT NULL | in the six M03 states |
| `created_at_utc` | TEXT | NOT NULL | canonical `YYYY-MM-DDTHH:MM:SS.ffffffZ` |
| `started_at_utc` | TEXT | NULL | canonical UTC when present |
| `finished_at_utc` | TEXT | NULL | canonical UTC when present |
| `duration_seconds` | REAL | NULL | `>= 0.0` when present |
| `result_json` | TEXT | NULL | versioned typed JSON |
| `summary` | TEXT | NOT NULL | 1–512 chars |
| `error_detail` | TEXT | NOT NULL default `''` | empty or safe identifier 1–256 |

**Corrected `error_detail` CHECK (the Revision-4 blocker):**

```sql
CHECK (
  error_detail = ''
  OR (
    length(error_detail) BETWEEN 1 AND 256
    AND error_detail GLOB '[A-Za-z_]*'
    AND error_detail NOT GLOB '*[^A-Za-z0-9_]*'
  )
)
```

**State-shape CHECK:**

```sql
CHECK (
  (state = 'PREPARED'
     AND started_at_utc IS NULL AND finished_at_utc IS NULL
     AND duration_seconds IS NULL AND result_json IS NULL
     AND error_detail = '')
  OR (state = 'RUNNING'
     AND started_at_utc IS NOT NULL AND finished_at_utc IS NULL
     AND duration_seconds IS NULL AND result_json IS NULL
     AND error_detail = '')
  OR (state = 'PASSED'
     AND started_at_utc IS NOT NULL AND finished_at_utc IS NOT NULL
     AND duration_seconds IS NOT NULL AND result_json IS NOT NULL
     AND error_detail = '')
  OR (state = 'FAILED'
     AND started_at_utc IS NOT NULL AND finished_at_utc IS NOT NULL
     AND duration_seconds IS NOT NULL AND result_json IS NULL
     AND error_detail <> '')
  OR (state = 'BLOCKED'
     AND started_at_utc IS NULL AND finished_at_utc IS NOT NULL
     AND duration_seconds IS NULL AND result_json IS NULL
     AND error_detail = '')
  OR (state = 'INDETERMINATE'
     AND finished_at_utc IS NOT NULL AND result_json IS NULL
     AND error_detail = ''
     AND (started_at_utc IS NOT NULL OR duration_seconds IS NULL))
)
```

No wall-clock ordering constraint exists between `created_at_utc`, `started_at_utc` and `finished_at_utc`.

### 5.3 `settings`

| Column | Type | Null | Constraint |
|---|---|---|---|
| `key` | TEXT | PK | exactly one of the five approved keys |
| `value_json` | TEXT | NOT NULL | canonical JSON of the typed value; 1–4096 chars |
| `value_version` | INTEGER | NOT NULL | `typeof(value_version) = 'integer' AND value_version >= 1` |
| `updated_at_utc` | TEXT | NOT NULL | canonical UTC |

Approved keys and defaults:

| Key | Type | Default | Operator-editable |
|---|---|---|---|
| `ui.remember_last_page` | boolean | `false` | yes |
| `ui.last_selected_nav_id` | enum of the fixed ten IDs | `dashboard` | no |
| `ui.restore_window_size` | boolean | `false` | yes |
| `ui.window_width` | integer 1024–3840 | `1280` | no |
| `ui.window_height` | integer 640–2160 | `800` | no |

`value_json` stores only the typed value; `value_version` is the explicit row-level encoding version. This preserves Mission §3.2’s versioned-JSON contract without a duplicate wrapper object and without typed storage columns for the value itself.

### 5.4 `audit_events`

| Column | Type | Null | Constraint |
|---|---|---|---|
| `event_id` | TEXT | PK | canonical lowercase UUID |
| `occurred_at_utc` | TEXT | NOT NULL | canonical UTC |
| `event_type` | TEXT | NOT NULL | exactly one of the eight fixed types |
| `entity_type` | TEXT | NOT NULL | `application`, `job_run`, `settings` |
| `entity_id` | TEXT | NOT NULL | cross-field constraint below |
| `payload_schema_version` | INTEGER | NOT NULL | `typeof(...) = 'integer' AND >= 1` |
| `payload_json` | TEXT | NOT NULL | canonical JSON object; 1–8192 chars |

Cross-field `entity_id` CHECK:
- `event_type IN ('application.started','application.closed')` → `entity_type='application' AND entity_id='workbench'`.
- `event_type='settings.changed'` → `entity_type='settings' AND entity_id IN (five keys)`.
- `event_type IN ('job.prepared','job.started','job.blocked','job.finished','job.recovered_indeterminate')` → `entity_type='job_run'` and canonical UUID shape, not length-36 alone.

### 5.5 Object inventory — exact

**Tables (3):** `job_runs`, `settings`, `audit_events`.

**Named indexes (3):**
1. `idx_job_runs_created_at` on `job_runs(created_at_utc DESC, run_id)`
2. `idx_job_runs_state` on `job_runs(state)`
3. `idx_audit_events_occurred_at` on `audit_events(occurred_at_utc DESC, event_id DESC)`

**SQLite-generated primary-key autoindexes (3):**
`sqlite_autoindex_job_runs_1`, `sqlite_autoindex_settings_1`, `sqlite_autoindex_audit_events_1`.

**Triggers (4):**
1. `trg_job_runs_update_guard` — rejects identity changes, terminal rewrites and illegal edges.
2. `trg_job_runs_no_delete` — rejects every DELETE.
3. `trg_audit_events_no_update` — rejects every UPDATE.
4. `trg_audit_events_no_delete` — rejects every DELETE.

**Schema marker:** `PRAGMA user_version = 1`.

The inventory test uses exact equality, not subset assertions, filtering only `sqlite_%` internals and asserting the three expected autoindexes separately.

---

## 6. Six M03 states and exact legal transitions

| From | Allowed to | Persistence operation |
|---|---|---|
| `PREPARED` | `RUNNING`, `INDETERMINATE` | INSERT on entry; UPDATE thereafter |
| `RUNNING` | `PASSED`, `FAILED`, `INDETERMINATE` | UPDATE |
| `PASSED` | — | terminal, final |
| `FAILED` | — | terminal, final |
| `BLOCKED` | — | INSERT-only; never a transition target |
| `INDETERMINATE` | — | terminal, final |

### 6.1 Four `job.finished` transition pairs

| Pair | Allowed | Event duration key | Event error key |
|---|---|---|---|
| `PREPARED → INDETERMINATE` | yes | absent | absent |
| `RUNNING → PASSED` | yes | present, real `>= 0` | absent |
| `RUNNING → FAILED` | yes | present, real `>= 0` | present, safe identifier |
| `RUNNING → INDETERMINATE` | yes | present, real `>= 0` | absent |

Explicitly rejected: `PREPARED → PASSED`, `PREPARED → FAILED`, any other source/destination combination, and any rewrite of a terminal state. `job.started` is restricted to `PREPARED → RUNNING`. `job.recovered_indeterminate` remains distinct from `job.finished`.

### 6.2 Actual INDETERMINATE shapes

| Actual M03 path | `started_at_utc` | `duration_seconds` | Accepted |
|---|---|---|---|
| PREPARED failure | NULL | NULL | yes |
| PREPARED unexpected success/failure | non-NULL | NULL | yes |
| RUNNING interrupted recovery | non-NULL | NULL | yes |
| RUNNING unexpected thread termination | non-NULL | real `>= 0` | yes |
| Any impossible `started NULL / duration non-NULL` | NULL | non-NULL | rejected |

Required additional CHECK: `started_at_utc IS NOT NULL OR duration_seconds IS NULL`.

---

## 7. Settings contract (A2)

### 7.1 Validation

- Fixed keys only; unknown key is case A.
- Strict JSON parse: no trailing data, no non-finite numbers, object/array/scalar types checked exactly.
- Python bool-versus-int distinction: `type(value) is bool` for booleans; `type(value) is int` for integers.
- Enum validated against the fixed ten-ID tuple in `domain/settings.py`.
- Ranges enforced exactly.
- `value_version` must be `type(value_version) is int`, equal to the supported version `1`.
- No default substitution for an invalid existing record.
- No overwrite of corrupt data.

### 7.2 A2 decision table

| Situation | Read behaviour | Write behaviour | Gate |
|---|---|---|---|
| Key row genuinely absent | Code default returned; no auto-insert | Next explicit save may insert | AVAILABLE |
| Malformed JSON | Typed decode error; no default substitution | No write; no overwrite | DEGRADED |
| Unsupported/non-integer version | Typed decode error | No write; no overwrite | DEGRADED |
| Wrong JSON type | Typed decode error | No write; no overwrite | DEGRADED |
| Out-of-range / invalid enum | Typed decode error | No write; no overwrite | DEGRADED |
| Invalid operator input | n/a | Pre-SQL rejection, no transaction, no audit | AVAILABLE |

### 7.3 Save atomicity

A Settings change and its `settings.changed` event commit in one transaction. On failure: rollback, previous persisted value remains active, `DEGRADED`, fixed failure message. The UI never shows an unapplied value as saved.

---

## 8. Eight audit events — exact payloads

All payloads are canonical JSON objects with exact key sets; no extra keys; no free-form text; no raw exception message, traceback, path, username, hostname, account identifier or secret.

| Event | Entity type / ID | Exact payload keys | Version | Transaction |
|---|---|---|---|---|
| `application.started` | `application` / `workbench` | `app_version: string` | 1 | INSERT audit |
| `application.closed` | `application` / `workbench` | `app_version: string` | 1 | INSERT audit (only if gate AVAILABLE) |
| `settings.changed` | `settings` / one of five keys | `key: string`, `value_version: integer`, `new_value: typed` | 1 | UPSERT settings + INSERT audit |
| `job.prepared` | `job_run` / run UUID | `job_id: string`, `job_version: string` | 1 | INSERT job_runs + INSERT audit |
| `job.started` | `job_run` / run UUID | `job_id`, `job_version`, `from_state: "PREPARED"`, `to_state: "RUNNING"` | 1 | UPDATE job_runs + INSERT audit |
| `job.blocked` | `job_run` / run UUID | `job_id`, `job_version`, `reason_code: "ACTIVE_RUN" \| "UNKNOWN_JOB"` | 1 | INSERT job_runs(BLOCKED) + INSERT audit |
| `job.finished` | `job_run` / run UUID | base `job_id`, `job_version`, `from_state`, `to_state`; plus the pair-specific keys in §6.1 | 1 | UPDATE job_runs + INSERT audit |
| `job.recovered_indeterminate` | `job_run` / run UUID | `job_id`, `job_version`, `prior_state: "PREPARED" \| "RUNNING"` | 1 | UPDATE job_runs + INSERT audit (startup) |

### 8.1 Corrupt Audit payload read behaviour

- Query newest 200: `ORDER BY occurred_at_utc DESC, event_id DESC LIMIT 200`.
- Strictly parse and validate **every** selected row.
- Any malformed JSON, wrong key set, wrong type, unsupported version or invalid identifier fails the whole read.
- No silent omission, no partial display, no repair, no rewrite, no delete.
- No untrusted payload is rendered.
- Fixed viewer failure message is shown; no event list is displayed.
- Storage becomes `DEGRADED`; application remains open; all subsequent writes are disabled; no retry.
- Valid stored events remain untouched and unmodified; audit immutability is preserved.
- The newest-200 requirement remains unchanged.

---

## 9. Atomic transaction sequences

| ID | Sequence | Failure outcome |
|---|---|---|
| T1 | `BEGIN IMMEDIATE`; schema v1 DDL; `PRAGMA user_version=1`; seed five Settings rows; `COMMIT` | Rollback; `STARTUP_SCHEMA_MIGRATION_FAILED`; exit 1 |
| T2 | `BEGIN IMMEDIATE`; guarded UPDATE of each PREPARED/RUNNING row to INDETERMINATE; INSERT one recovery event per row; `COMMIT` | Rollback; `STARTUP_RECOVERY_FAILED`; exit 1 |
| T3 | `BEGIN IMMEDIATE`; INSERT `application.started`; `COMMIT` | Rollback; `STARTUP_APPLICATION_EVENT_FAILED`; exit 1 |
| T4 | `BEGIN IMMEDIATE`; INSERT PREPARED `job_runs`; INSERT `job.prepared`; `COMMIT` | Rollback; no history row, no active id, no worker; return `None`; `DEGRADED` |
| T5 | `BEGIN IMMEDIATE`; UPDATE `job_runs` PREPARED→RUNNING with `WHERE run_id=? AND state='PREPARED'`; require rowcount 1; INSERT `job.started`; `COMMIT` | Rollback; truthful in-memory RUNNING `NOT_SAVED`; `DEGRADED` |
| T6 | `BEGIN IMMEDIATE`; UPDATE `job_runs` from exact prior state; require rowcount 1; INSERT `job.finished`; `COMMIT` | Rollback; truthful in-memory terminal `NOT_SAVED`; `DEGRADED` |
| T7 | `BEGIN IMMEDIATE`; INSERT BLOCKED `job_runs`; INSERT `job.blocked`; `COMMIT` | Rollback; truthful in-memory BLOCKED `NOT_SAVED`; `DEGRADED` |
| T8 | `BEGIN IMMEDIATE`; UPSERT Settings row(s); INSERT `settings.changed` event(s); `COMMIT` | Rollback; previous value remains; `DEGRADED` |
| T9 | `BEGIN IMMEDIATE`; INSERT `application.closed`; `COMMIT` | Rollback; no retry; warning; normal close |

Rules common to T4–T9: parameterized data SQL; fixed literal DDL; one `BEGIN IMMEDIATE`; rowcount checks; no retry after `DEGRADED`; no false success.

### 9.1 PREPARED commit-before-worker ordering

1. Build the PREPARED record.
2. Execute T4.
3. On success: append to in-memory history, mark `SAVED`, set `_active_run_id`, then launch the single worker.
4. On failure: append nothing, set no active id, launch no worker, invoke no collector, emit no INDETERMINATE label, return `None`, set `DEGRADED`, show `START_REJECTED_MESSAGE`.

This guarantees the collector call count remains zero when the initial insert fails (AC-010).

---

## 10. Persistence state machine and storage gate

| State | Meaning |
|---|---|
| `SAVED` | A COMMIT succeeded, or a row was successfully hydrated at startup |
| `NOT_SAVED` | A real transient in-memory record exists whose persistence attempt failed or was impossible |
| `None` | Memory-only mode; no persistence status and no badge |

Rules:
- An attempted write is never proof of persistence.
- A failed record never becomes `SAVED` later in the same session.
- A memory-only record never shows a `SAVED` badge.
- Hydrated rows are `SAVED`.
- Terminal in-memory truth is preserved even when persistence fails.
- After `DEGRADED`, every write port raises a typed `StorageDegradedError` before any SQL.

---

## 11. Startup recovery and corrupt-data behaviour

### 11.1 Recovery

- Candidates: rows with `state IN ('PREPARED','RUNNING')` left by a prior process.
- One transaction for all candidates.
- For each candidate: guarded UPDATE to `INDETERMINATE`, set `finished_at_utc`, keep `started_at_utc` unchanged, set `duration_seconds=NULL`, `result_json=NULL`, `error_detail=''`, `summary` = fixed INDETERMINATE text; INSERT `job.recovered_indeterminate` with `prior_state`.
- Require the expected rowcount; any mismatch rolls back the whole transaction.
- Never auto-run, resume or retry.
- A PREPARED transaction that never committed has no row and is never labelled INDETERMINATE.
- Any recovery failure aborts startup before the window.

### 11.2 Corrupt data

| Data | Discovery | Behaviour |
|---|---|---|
| Settings JSON | Startup load | Fail closed, exit 1, no window, no repair, no default substitution |
| Job result JSON | Startup hydration | Fail closed, exit 1, no window, no overwrite |
| Audit payload | Runtime viewer | Viewer fails safely, app remains open, `DEGRADED`, no writes, no retry |

No repair utility, backup/restore, purge or rewrite exists in M04.

---

## 12. Exact operator message contract

All messages are fixed ASCII-safe text. No message claims a failed write was saved.

| Constant | Exact literal |
|---|---|
| `PERSISTENT_NOTICE_TEXT` | `History for completed jobs is stored locally on this computer and is restored when the application restarts.` |
| `STORAGE_DEGRADED_WARNING` | `Storage is degraded: new changes cannot be saved in this session. Existing saved data is unchanged.` |
| `STORAGE_UNAVAILABLE_WARNING` | `Storage is unavailable: no data can be read or saved.` |
| `START_REJECTED_MESSAGE` | `Start rejected: the run could not be saved, so the diagnostics task was not started.` |
| `SETTINGS_SAVE_FAILED_MESSAGE` | `Settings were not saved. The previously saved value is still active.` |
| `AUDIT_VIEWER_FAILED_MESSAGE` | `The audit log could not be read safely. No events are displayed.` |
| `CLOSE_STORAGE_WARNING` | `Some changes could not be saved. The application will close now.` |
| Generic startup stderr | `QUANTFORGE Workbench startup failed [STARTUP_STORAGE_UNEXPECTED_FAILURE]: Local storage could not be initialized.` |

Field-level validation examples:
- `Window width must be a whole number between 1024 and 3840.`
- `Window height must be a whole number between 640 and 2160.`
- `This setting accepts only the fixed approved value.`

Startup stderr format: `QUANTFORGE Workbench startup failed [<CODE>]: <fixed suffix>.` The generic literal above is used only where no phase-specific code applies; the A1 mapping prefers the exact phase code.

Existing `SESSION_NOTICE_TEXT` remains byte-for-byte unchanged for memory-only construction. Existing empty-state text and object names remain unchanged.

---

## 13. Test plan

### 13.1 SQL/Python identifier validation

- Accept 1-, 2- and 256-character identifiers in Python and DB.
- Accept empty only where the state permits (not FAILED).
- Reject 257 characters in Python and DB.
- Reject `/`, space, `:`, `.`, newline, full message, path and traceback text.
- Assert no stored prefix/truncation; the row either equals the input or does not exist.
- Apply the same `re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]{0,255}', value)` to `error_class`.

### 13.2 Schema and constraints

- Exact table/index/trigger/autoindex inventory equality.
- `value_version` rejects text `'1'`, real `1.0`, zero, negative and `NULL`; accepts integer `1`.
- Canonical UUID accepted for `job_run`; uppercase, 35/36/37-character non-UUID and non-hex forms rejected.
- `application` entity ID must be exactly `workbench`.
- Settings entity IDs limited to the five keys.
- INDETERMINATE positive/negative shapes per §6.2, including rejection of `started NULL / duration non-NULL`.
- No wall-clock ordering CHECK: a valid insert with `started_at_utc` later than `finished_at_utc` succeeds, documenting the absence of that constraint.

### 13.3 Jobs, transactions and recovery

- All six states round-trip.
- DiagnosticsSnapshot encode/decode round-trip.
- Four `job.finished` pairs accepted; all other pairs rejected.
- PREPARED failure: collector calls 0, no worker, no history row, `DEGRADED`.
- Injected audit failure: rollback, no false terminal persisted state.
- More than 50 runs: DB retains all; UI/controller holds newest 50.
- Recovery fixture: PREPARED and RUNNING rows become INDETERMINATE with no fabricated duration/result and recovery events.
- Unexpected worker termination: INDETERMINATE, never PASSED.

### 13.4 Settings and audit

- Every key: positive, negative, boundary.
- A2: malformed JSON, wrong type, bool-vs-int, unsupported/non-integer version, out-of-range, invalid enum, missing row.
- Settings save atomicity and restart persistence.
- All eight payload schemas; exact key sets; negative extra/missing keys.
- Append-only UPDATE/DELETE rejection.
- Newest-200 ordering and limit.
- One corrupt event among otherwise valid events: whole read fails, no partial display, no rewrite, `DEGRADED`.

### 13.5 Composition, boundaries and UI

- `app.run()` constructs services before `QApplication`; failing factory returns nonzero with no window.
- Production default factory is persistent; no production memory-only fallback.
- AST boundary tests scoped to new persistence modules; `job_registry.py` documented exclusion.
- No Domain/Application import of `ui.navigation`.
- Fixed ten-ID tuple equals `NAV_ITEMS` order.
- Memory-only default still shows `SESSION_NOTICE_TEXT`.
- Close guard unchanged; close-time failure warns and closes.
- Menus: `Workbench → Settings`, `Tools → Event/Audit Log`; no new navigation entry.

### 13.6 Windows GUI

AC-020 requires real Windows 10 x64 execution: launch, settings save, explicit Run diagnostics, normal close, relaunch, restored record, DB path check, ten nav entries, seven capability statuses, M02 health unchanged. **NOT EXECUTED.**

---

## 14. Exact 22-AC traceability matrix

All statuses are PLANNED / NOT EXECUTED. No AC is PASS or ACCEPTED.

| ID | Acceptance criterion (unchanged) | Implementation (P-IDs) | Planned tests / evidence | Status |
|---|---|---|---|---|
| AC-001 | The production database is created only at the approved local application-data path, outside the repository. | P04, P08, P21 | Path validation and negative worktree check; Windows runtime path report | PLANNED / NOT EXECUTED |
| AC-002 | SQLite uses the pinned stdlib implementation and required connection pragmas; all DB calls remain on the GUI/application thread. | P02, P08, P10–P12, P22 | Pragma read-back, thread-identity tests, dependency inventory | PLANNED / NOT EXECUTED |
| AC-003 | Schema version 1 is applied transactionally and future/unknown schema versions fail closed. | P08, P09, P04 | Fresh DB, repeated startup, injected migration failure, newer `user_version` | PLANNED / NOT EXECUTED |
| AC-004 | The three tables, indexes, constraints and migration marker match the approved schema contract. | P09, P16 | Exact inventory equality; negative constraint tests | PLANNED / NOT EXECUTED |
| AC-005 | Settings accept only the fixed keys and typed/ranged values; invalid keys, types and values are rejected. | P06, P03, P11, P14, P17 | Per-key positive/negative/boundary tests; bool-vs-int | PLANNED / NOT EXECUTED |
| AC-006 | Settings changes and corresponding audit events commit atomically and survive restart. | P03, P04, P11, P19 | Save/reload flow; injected rollback | PLANNED / NOT EXECUTED |
| AC-007 | The Settings dialog provides working last-page and window-size preferences without expanding navigation. | P06, P14, P23, P26 | Ten-entry parity test; Windows GUI evidence | PLANNED / NOT EXECUTED |
| AC-008 | Every actual Job run is persisted with a unique ID, fixed job/version identity, state, aware timestamps, duration where valid and safe result/error data. | P02, P05, P06, P10, P18, P22 | Six-state round-trip; snapshot codec round-trip | PLANNED / NOT EXECUTED |
| AC-009 | Job state changes preserve the exact M03 transition matrix and terminal-state finality. | P09, P10, P18, P22 | Transition matrix tests; trigger negative tests | PLANNED / NOT EXECUTED |
| AC-010 | The PREPARED record is committed before a worker starts; an initial persistence failure prevents execution. | P10, P18, P22 | Fault injection; collector call count zero | PLANNED / NOT EXECUTED |
| AC-011 | A Job state transition and its audit event are one atomic transaction. | P02, P04, P10, P12, P18 | Injected audit failure; rollback; no false persisted state | PLANNED / NOT EXECUTED |
| AC-012 | All Job rows remain stored while the UI/controller displays no more than the latest 50 rows. | P10, P18, P22 | >50-run test; older rows remain; no delete | PLANNED / NOT EXECUTED |
| AC-013 | On startup, stale PREPARED/RUNNING rows become INDETERMINATE with no fabricated result/duration and a recovery event. | P04, P09, P10, P18 | Interrupted-process fixture; restart recovery tests | PLANNED / NOT EXECUTED |
| AC-014 | The Event/Audit Log records only fixed, allowlisted event types/payloads and uses UTC-aware timestamps. | P05, P06, P12, P19 | Eight payload schemas; negative extra/missing keys; timestamp round-trip | PLANNED / NOT EXECUTED |
| AC-015 | Audit rows reject UPDATE/DELETE through the application database contract. | P09, P19 | Trigger tests; documented local-admin limitation | PLANNED / NOT EXECUTED |
| AC-016 | The read-only Event/Audit viewer shows the newest 200 events and cannot edit, delete or export them. | P12, P15, P19, P23, P26 | UI test; Windows screenshot/manual inspection | PLANNED / NOT EXECUTED |
| AC-017 | Database operations never run in the Qt worker thread; workers receive no database/service/UI references. | P02, P10, P22, P25 | Thread-identity and worker-isolation tests; source review | PLANNED / NOT EXECUTED |
| AC-018 | Startup, Job persistence and settings-write failures are visible and fail closed; there is no silent memory-only fallback. | P04, P14, P15, P21–P24 | Fault-injection tests; manual failure-state observation | PLANNED / NOT EXECUTED |
| AC-019 | M01/M02/M03 behavior and the existing 205-test suite remain regression-clean; no diagnostic semantics or capability status is silently changed. | All P-IDs | Full unittest report with exact count/exit; baseline comparison | PLANNED / NOT EXECUTED |
| AC-020 | The application remains runnable on the declared Windows/Python/PySide6 baseline and persists a Job across application restart. | P04, P21, P23, P24 | Windows 10 x64 GUI launch, run, close, restart, restored record | PLANNED / NOT EXECUTED |
| AC-021 | No new runtime dependency, network/process execution, secret collection, repository write or trading capability is introduced. | All P-IDs | Dependency diff; secret scan; negative source scan; changed-path inventory | PLANNED / NOT EXECUTED |
| AC-022 | Storage status remains separate from M02 Runtime Health and no full Capability Domain is marked implemented. | P04, P06, P23, P24 | UI assertions; capability-registry diff review | PLANNED / NOT EXECUTED |

---

## 15. Exact 26-path plan

All paths are repository-relative. **20 CREATE + 6 MODIFY. No 27th path.**

### 15.1 CREATE — 20 paths

| ID | Exact path | Responsibilities and public API | Dependencies | ACs | Tests | Invariants |
|---|---|---|---|---|---|---|
| P01 | `src/quantforge_workbench/application/__init__.py` | Package marker; no I/O; no exports beyond safe names | stdlib | AC-021 | Import test | No import-time database, file or GUI effect |
| P02 | `src/quantforge_workbench/application/ports.py` | `JobRunRow`, `SettingsRow`, `AuditEventRow` frozen DTOs; `StorageStatus`; `JobRunRepositoryPort`, `SettingsRepositoryPort`, `AuditRepositoryPort`, `UnitOfWorkPort`, `WorkbenchPersistencePort`; typed `PersistenceError`, `PayloadValidationError`, `DecodeError`, `StorageDegradedError` | stdlib; Qt-free domain | AC-002, 005, 008, 011, 014, 017, 022 | P20, P18 | No sqlite3, Qt, UI or infrastructure imports; primitives/DTOs only |
| P03 | `src/quantforge_workbench/application/settings_service.py` | `SettingsService`: defaults, strict encode/decode, pre-SQL validation, get/save orchestration, typed `SaveOutcome` (`SAVED`/`REJECTED`/`FAILED`) | P02, P06, stdlib `json`/`re` | AC-005, 006, 007, 018, 022 | P17 | Validate before transaction; no default substitution on invalid persisted data; no UI import |
| P04 | `src/quantforge_workbench/application/workbench_services.py` | `WorkbenchServices`; `build_production_workbench_services()`; path resolution; open/migrate/recover/hydrate; settings load; `application.started`; storage status; `DiagnosticsSnapshot` codec (`encode_diagnostics`, `decode_diagnostics`); startup error classification (eight codes) | P02, P03, P05, P06, P08–P12, `diagnostics.py` | AC-001, 002, 003, 008, 013, 014, 018, 020, 021 | P20 | One GUI-thread connection; no `ui.*` import; no memory-only fallback; one of eight startup codes on failure |
| P05 | `src/quantforge_workbench/domain/audit_events.py` | `AuditEventType` (8), `EntityType` (3), `AuditEvent`; exact payload builders/validators; exact `job.finished` pair validation; canonical JSON encode/decode; safe `error_class` validator | stdlib; `domain/job_models.py`; `domain/settings.py` | AC-009, 014 | P19 | Closed payload key sets; no free text; no Qt/UI/I/O |
| P06 | `src/quantforge_workbench/domain/settings.py` | `SETTING_KEYS` (5), `SettingSpec`, defaults, validators; `STRUCTURAL_NAV_IDS` (3 literals); `DERIVED_CAPABILITY_IDS` from `CAPABILITIES`; fixed ten-ID `NAVIGATION_IDS` tuple | stdlib; `domain/capability_registry.py` | AC-005, 007, 022 | P17, P20 | No UI import; exact ten IDs; Qt-free |
| P07 | `src/quantforge_workbench/infrastructure/__init__.py` | Package marker; no side effects | stdlib | AC-021 | Import test | No import-time open or file creation |
| P08 | `src/quantforge_workbench/infrastructure/sqlite_database.py` | `DatabaseConfig`; path validation; `connect()` with `check_same_thread=True`; pragma set/read-back; integrity check; close | stdlib `sqlite3`/`os`/`pathlib` | AC-001, 002, 003, 021 | P16 | Qt-free; no diagnostics; one connection; no import-time open |
| P09 | `src/quantforge_workbench/infrastructure/sqlite_migrations.py` | `SCHEMA_VERSION=1`; exact DDL; ordered migration; transactional bootstrap; settings seed; `user_version`; inventory verification; typed migration errors | P08; stdlib | AC-003, 004 | P16 | Transactional; no downgrade/recreate; exact 3/3/4 inventory; fixed literal DDL |
| P10 | `src/quantforge_workbench/infrastructure/sqlite_job_run_repository.py` | `SqliteJobRunRepository`: insert, guarded update, newest(limit), active candidates, recovery updates; row mapping | P02, P08; stdlib | AC-008–013, 017 | P18 | Parameterized SQL; rowcount checks; no DELETE; `result_json` opaque |
| P11 | `src/quantforge_workbench/infrastructure/sqlite_settings_repository.py` | `SqliteSettingsRepository`: strict read/read_all/upsert; integer-version enforcement | P02, P08 | AC-005, 006 | P17 | No JSON decode; no default substitution; no overwrite on read |
| P12 | `src/quantforge_workbench/infrastructure/sqlite_audit_repository.py` | `SqliteAuditRepository`: append; newest(200) ordered; no update/delete methods | P02, P08 | AC-014, 015, 016 | P19 | Append-only; deterministic newest-200 ordering; no payload rendering |
| P13 | `src/quantforge_workbench/ui/dialogs/__init__.py` | Dialog package marker/safe exports | PySide6; UI | AC-007, 016 | P26 | No side effects |
| P14 | `src/quantforge_workbench/ui/dialogs/settings_dialog.py` | `SettingsDialog`: two operator preferences; field-level validation; fixed failure message; no internal-key editing | P03, P06, P23 | AC-005, 006, 007, 018 | P17, P26 | Never claims failed save; no navigation change |
| P15 | `src/quantforge_workbench/ui/dialogs/audit_log_dialog.py` | `AuditLogDialog`: read-only newest-200 table; all-or-nothing strict read; fixed failure warning; no edit/delete/export | P04, P12, P23 | AC-014, 016 | P19, P26 | Read-only; no untrusted payload rendering |
| P16 | `tests/workbench/test_sqlite_database.py` | Path, pragmas, migration, inventory equality, future version, foreign objects, rollback, SQL constraint tests | unittest; temp dirs | AC-001–004, 008, 009, 014 | itself | Temp-only; never touches production DB |
| P17 | `tests/workbench/test_settings_service.py` | Settings positive/negative/boundary; A2; integer version; atomicity; corrupt records | unittest | AC-005, 006, 007, 018 | itself | No production DB; fixed fixtures |
| P18 | `tests/workbench/test_job_run_persistence.py` | Six states; round-trip; four finish pairs; PREPARED ordering; rollback; latest-50; recovery; INDETERMINATE shapes; identifier lengths | unittest | AC-008–013, 017 | itself | Collector-call-count proof; no fabricated rows |
| P19 | `tests/workbench/test_audit_log.py` | Eight payloads; pair matrix; entity ID rules; append-only triggers; newest 200; corrupt payload; `error_class` validation | unittest | AC-014, 015, 016 | itself | One corrupt event blocks the whole read |
| P20 | `tests/workbench/test_workbench_services.py` | Startup codes exactly eight; production factory; no memory fallback; AST boundaries; ten-ID parity; corrupt startup data; gate | unittest | AC-002, 018, 021, 022 | itself | No UI import from Domain/Application; no blanket domain no-Qt claim |

### 15.2 MODIFY — 6 paths

| ID | Exact path | Responsibilities and public API | Dependencies | ACs | Tests | Invariants |
|---|---|---|---|---|---|---|
| P21 | `src/quantforge_workbench/app.py` | Production services factory; startup before `QApplication`; nonzero failure return; explicit `services` seam in `create_main_window`; retain `create_application`, `create_main_window`, `run`, `main` | P04, UI | AC-001, 018, 020 | P20, P26 | No window on startup failure; no silent memory-only production path |
| P22 | `src/quantforge_workbench/job_controller.py` | Optional `persistence` port; PREPARED commit-before-worker; transition persistence; `SAVED`/`NOT_SAVED`; start rejection returns `None`; preserve worker/thread model | P02, P05, P06; PySide6; domain | AC-008–013, 017, 018 | P25 | No infrastructure import; worker receives no DB/service/UI; no auto-retry |
| P23 | `src/quantforge_workbench/ui/main_window.py` | `services` injection; `Workbench → Settings`; `Tools → Event/Audit Log`; storage warning surface; close-time warning; preserve close guard | P14, P15, P04, P22 | AC-007, 016, 018, 022 | P26 | Ten nav entries unchanged; close guard exact; no false saved claim |
| P24 | `src/quantforge_workbench/ui/pages/job_center_page.py` | Persistent vs session notice; persistence badge from controller status map; `START_REJECTED_MESSAGE`; preserve memory-only text and object names | P22, P02 | AC-008, 018, 022 | P25, P26 | No badge without commit; `SESSION_NOTICE_TEXT` unchanged in memory-only mode |
| P25 | `tests/workbench/test_job_controller.py` | Persistence fakes; PREPARED ordering; transition writes; failure paths; preserve existing lifecycle tests | unittest | AC-008–013, 017, 018 | itself | Existing M03 assertions remain valid |
| P26 | `tests/workbench/test_ui_smoke.py` | Menus/dialogs; close guard with services; memory-only default; ten nav entries; storage warning | unittest; offscreen Qt | AC-007, 016, 018, 022 | itself | No new navigation entry; no unallowlisted test edit |

**Explicitly not modified:** `diagnostics.py`, `domain/job_models.py`, `domain/job_registry.py`, `domain/capability_registry.py`, `ui/navigation.py`, `tests/workbench/test_job_center_page.py`, `pyproject.toml`, or any other unallowlisted file.

---

## 16. Failure matrix

| Failure | Detection | Transaction | In-memory outcome | Storage | Operator | Process | Test |
|---|---|---|---|---|---|---|---|
| LOCALAPPDATA missing/unsafe | Path validation | None | None | UNAVAILABLE | Fixed stderr | Exit 1 | P16/P20 |
| DB open/permission failure | `sqlite3` exception | None | None | UNAVAILABLE | Fixed stderr | Exit 1 | P16 |
| DB corruption | Integrity/open classification | None | None | UNAVAILABLE | Fixed stderr | Exit 1 | P16 |
| PRAGMA mismatch | Read-back | None | None | UNAVAILABLE | Fixed stderr | Exit 1 | P16 |
| Future schema version | `user_version > 1` | None | None | UNAVAILABLE | Fixed stderr | Exit 1 | P16 |
| Foreign tables at version 0 | Inventory check | Rollback/none | None | UNAVAILABLE | Fixed stderr | Exit 1 | P16 |
| Migration failure | Exception | Rollback | None | UNAVAILABLE | Fixed stderr | Exit 1 | P16 |
| Inventory mismatch | Exact object check | Rollback/none | None | UNAVAILABLE | Fixed stderr | Exit 1 | P16 |
| Corrupt Settings JSON | Strict decode | None | None | UNAVAILABLE (startup) | Fixed stderr | Exit 1 | P17/P20 |
| Unsupported Settings version | Strict version check | None | None | UNAVAILABLE | Fixed stderr | Exit 1 | P17 |
| Wrong Settings type/range | Strict decode | None | None | UNAVAILABLE | Fixed stderr | Exit 1 | P17 |
| `application.started` failure | Commit exception | Rollback | None | UNAVAILABLE | Fixed stderr | Exit 1 | P20 |
| Recovery failure | Guarded update/commit | Rollback | None | UNAVAILABLE | Fixed stderr | Exit 1 | P18 |
| PREPARED commit failure | Commit exception | Rollback | No history row | DEGRADED | `START_REJECTED_MESSAGE` | Continues | P18/P25 |
| `job.started` failure | Commit exception | Rollback | Truthful RUNNING `NOT_SAVED` | DEGRADED | Warning | Continues | P18/P25 |
| BLOCKED write failure | Commit exception | Rollback | Truthful BLOCKED `NOT_SAVED` | DEGRADED | Warning | Continues | P18 |
| `job.finished` failure | Commit exception | Rollback | Truthful terminal `NOT_SAVED` | DEGRADED | Warning | Continues | P18 |
| Settings/audit write failure | Commit exception | Rollback | Previous value retained | DEGRADED | `SETTINGS_SAVE_FAILED_MESSAGE` | Continues | P17 |
| Invalid/oversized `error_detail`/`error_class` | Pre-SQL regex/length | None | Truthful outcome `NOT_SAVED` | DEGRADED | Warning | Continues | P18/P19 |
| Corrupt Job result | Startup decode | None | None | UNAVAILABLE | Fixed stderr | Exit 1 | P18/P20 |
| Corrupt Audit payload | Runtime strict read | None | Valid rows untouched | DEGRADED | `AUDIT_VIEWER_FAILED_MESSAGE` | Continues | P19 |
| Process termination during PREPARED/RUNNING | Next startup query | T2 | Recovered INDETERMINATE | AVAILABLE | Normal | Continues | P18 |
| Unexpected worker termination | `QThread.finished` path | T6 or in-memory only | INDETERMINATE | DEGRADED only on write failure | Normal/warning | Continues | P25 |
| Off-GUI-thread access | Thread assertion | None | None | Unchanged | Fixed error | Continues | P18/P20 |
| Close-time settings failure | Commit exception | Rollback | Previous value retained | DEGRADED | `CLOSE_STORAGE_WARNING` | Closes | P25/P26 |
| Illegal Job transition | DB trigger + domain guard | Rollback | Unchanged | DEGRADED if runtime write | Warning | Continues | P18 |
| UPDATE/DELETE attempt | DB trigger | Rollback | Unchanged | Degraded if runtime | Warning | Continues | P19 |
| Invalid operator Settings input | Pre-SQL validator | None | Unchanged | AVAILABLE | Field message | Continues | P17 |
| 257-character identifier | Python + DB CHECK | None/rollback | Unchanged | AVAILABLE or DEGRADED per source | Fixed message | Continues | P18/P19 |

---

## 17. Security and data minimization

- No network, subprocess, shell, scheduler, retry engine, cancellation or timeout added.
- No MT5/broker/account/order/signal/Demo/LIVE behaviour.
- No pickle, `eval`, dynamic import or arbitrary object serialization.
- No raw exception message, traceback, username, hostname, path, environment dump, credential or account identifier persisted.
- No secret or personal data in Settings or Audit.
- Parameterized data SQL only; fixed literal DDL only.
- Audit append-only is an application-level control, not a claim of protection against a local OS administrator.
- The database, WAL and SHM remain outside the Git worktree and outside Arena packages.

---

## 18. Stop conditions and pre-implementation gates

### 18.1 Stop conditions

Stop and report BLOCKED if:

1. The live Source SHA differs from the dispatch pin.
2. Any CREATE path already exists or any path outside the 26-path allowlist is required.
3. A 27th path, new dependency, new schema version, new table, new trigger or new index is proposed.
4. A worker thread receives a database connection, repository, service or UI object.
5. Terminal Job states can be rewritten, a stale task can auto-resume, or a task can auto-run at startup.
6. Arbitrary Settings keys, secrets, credentials, custom paths or executable controls are introduced.
7. Job persistence and audit writes are not atomic.
8. A migration can partially apply, downgrade a newer database or silently recreate a corrupt database.
9. Audit data can be edited or deleted through the application contract.
10. A persistence failure silently falls back to memory-only mode or reports data as saved.
11. A result serializer uses pickle/dynamic loading or stores unsafe content.
12. Any value is silently truncated or coerced.
13. The defective SQL pattern `[A-Za-z_][A-Za-z0-9_]*` is used for full-string validation.
14. `job_registry.py`, `diagnostics.py`, `job_models.py`, `capability_registry.py`, `ui/navigation.py`, `test_job_center_page.py`, `pyproject.toml` or another unallowlisted file is modified.
15. Domain or Application production code imports `ui.navigation`.
16. A blanket claim that all `domain/**` files are Qt-free is made.
17. Any UI message claims a failed write was saved.
18. The separate CI debt is folded into M04 or the earlier archive is edited.
19. OpenCode attempts Git writes, shell, MCP, plugins, Skills or external-path access.
20. Windows execution evidence is unavailable for AC-020.

### 18.2 Mandatory future gates (NOT EXECUTED)

1. Exact local branch/HEAD identity equals the freshly pinned remote HEAD.
2. Tracked worktree and index clean; known untracked OpenCode files preserved.
3. 20/20 CREATE absent and 6/6 MODIFY present at the exact HEAD.
4. Python 3.14.7 x64, PySide6 6.12.0, Qt 6.12.0, `pip check` clean.
5. Fresh full Workbench baseline from the exact pinned source, with count, exit code and log.
6. Effective OpenCode permissions re-checked; qf-implementer remains disabled until separately authorized.

The historical 205/205 and 224/224 results are reference evidence only. They are not a fresh baseline at `44fe948` or any later implementation HEAD.

---

## 19. Final consistency review

| Required reconciliation | Resolution in this plan |
|---|---|
| Six M03 states and legal transitions | §6 table matches `job_models.py` exactly; DB trigger mirrors it |
| Four `job.finished` pairs | §6.1 lists all four and rejects all others |
| Eight event payload schemas | §8 lists all eight with exact key sets |
| Atomic transaction sequences | §9 T1–T9; every row write paired with its event |
| Settings versioned JSON and A2 | §7; `value_json` + integer `value_version`; strict fail-closed semantics |
| PREPARED commit-before-worker | §9.1; no history row, no active id, no worker on failure |
| Global write gate and failure classes | §4; A/B/C separated; `AVAILABLE/DEGRADED/UNAVAILABLE` only |
| Startup recovery and corrupt data | §11; one transaction; startup abort or runtime viewer failure |
| Dependency direction | §2; domain/application do not import UI; legacy registry documented |
| Exact schema v1 and inventory | §5; 3 tables, 3 indexes, 3 autoindexes, 4 triggers, `user_version=1` |
| All 22 ACs | §14; identifiers and acceptance meaning unchanged |
| Exact 26 paths | §15; 20 CREATE + 6 MODIFY; no 27th path |
| All stop conditions | §18 |
| Exact operator messages | §12; fixed literals; no false saved claim |
| Error code count | §3.2; exactly eight, used consistently |
| Navigation ownership | §2.4; domain-owned ten-ID tuple; UI parity test only |
| Identifier validation | §5.2, §13.1; corrected GLOB and `re.fullmatch` |
| INDETERMINATE shapes | §6.2; impossible combination rejected |
| Version/ID constraints | §5.3–5.4; `typeof` integer and canonical UUID |
| Production composition | §3; services before `QApplication`; no memory-only fallback |
| Corrupt audit viewer | §8.1; all-or-nothing, DEGRADED, app open, no retry |

**Evidence discipline:** no test, migration, GUI launch, build, CI run or implementation is claimed. All future work is PLANNED or NOT EXECUTED. Runtime and acceptance evidence remain NOT APPROVED.

---

## 20. Separate repository-quality debt (not M04)

| Item | Value |
|---|---|
| Latest archive commit | `44fe9488b1417ec5d464ebf7aa493ba9a1a61ea5` |
| Latest Repository Quality run | `48830473555`, run number 209 |
| Result | COMPLETED / FAILURE |
| Reported cause | 9 missing relative links |
| Origin | All 9 from `session-77b59800-e549-4bc9-bd67-2f1313acdd69.md` |
| Revision-4 archive | Not listed as a source of broken links |
| M04 action | None; do not edit the earlier public archive; do not expand M04 |
| Status | Separate Owner-authorized repository-quality debt; post-integration completion blocker until separately resolved |
| CI claim | **CI is not PASS** |

This debt does not change the M04 technical scope, allowlist or acceptance criteria. It does mean the Mission’s “exact-SHA repository-quality CI passes after integration” completion condition cannot be truthfully claimed while the debt remains open.

---

## 21. Final disposition

- M04 technical plan: PLANNED.
- M04 source implementation: NOT STARTED.
- M04 tests, migration, GUI run: NOT EXECUTED.
- M04 AC acceptance: NOT APPROVED.
- Implementation authorization: NOT APPROVED.
- qf-implementer: NOT ENABLED.
- CISD Strategy Specification: DRAFT / NOT APPROVED.
- MT5: READ_ONLY.
- Demo: NOT AUTHORIZED.
- Live trading: DISABLED / LOCKED / NOT AUTHORIZED.

READ-ONLY PLAN REVISION 5 COMPLETE — AWAITING ALICE REVIEW.

---

## User

# QUANTFORGE WB1-M04 — PLAN REVISION 6
## Final Technical Reconciliation Pass — Strict Read-Only

**ROLE:** `qf-planner`  
**MODE:** STRICT READ-ONLY  
**SOURCE PLAN:** WB1-M04 Plan Revision 5  
**OBJECTIVE:** Correct all remaining technical inconsistencies and produce a complete Plan Revision 6 for Alice's independent review.

This is a planning task only. It is NOT implementation authorization.

---

## 1. STRICT READ-ONLY BOUNDARY

You MUST NOT:

- Modify, create, delete, rename or stage any file.
- Execute shell commands, PowerShell, Git commands, tests, builds or migrations.
- Launch the Workbench application or open/create a database.
- Start subagents.
- Use MCP, plugins, Skills, network operations or external tools.
- Modify OpenCode configuration or agent permissions.
- Enable `qf-implementer`.
- Modify Mission, Owner Approval, Execution Addendum, Handoff, source, tests or any existing archive.

You may inspect existing source and documentation through the planner's permitted read-only file access.

Do not claim that any test, SQL experiment, application launch, Git operation or local synchronization was performed unless actual permitted evidence exists.

Your output must be a complete revised plan, not implementation code or a patch.

---

## 2. CURRENT CANONICAL CHECKPOINT

Repository:

`tahanazliyan/QUANTFORGE-CISD`

Development branch:

`assistant/direct-development`

Latest Alice-verified remote HEAD:

`0118049cbce305b568291c062054ca9accc38129`

This is the Revision 5 publication commit.

Parent:

`44fe9488b1417ec5d464ebf7aa493ba9a1a61ea5`

Main:

`2cfe5ce1151132b0f4874fb70b87c3206d8543ca`

Revision 5 archive:

`docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-11/session-d67bdc39-913a-4c6f-8169-7b209321d236.md`

Commit:

`0118049cbce305b568291c062054ca9accc38129`

The Revision 5 remote publication and one-file commit were independently verified by Alice.

**Important evidence distinction:**

- The remote HEAD above is ALICE-VERIFIED.
- Local checkout identity and synchronization are UNVERIFIED unless actual read-only evidence is available.
- Do not claim a fresh Git preflight.
- Do not reuse `44fe948...` as the current HEAD.
- Do not claim Revision 5 implementation or test execution.

Canonical technical documents remain:

1. `docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md` — Mission v0.1.0.
2. `docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_OWNER_APPROVAL_FA.md` — Owner Approval v1.2.0.
3. `docs/00_CONTROL_CENTER/QF-WB1-M04-EXECUTION-ADDENDUM-001.md` — Addendum v1.0.2.
4. `docs/00_CONTROL_CENTER/QUANTFORGE_CISD_CURRENT_SESSION_HANDOFF_FA.md` — Handoff v1.91.0.

The Owner-approved scope remains immutable:

- 22 acceptance criteria.
- Exactly 26 allowed paths.
- 20 CREATE + 6 MODIFY.
- No new dependency, schema version, table, index, trigger, file or product capability.

Any required change outside the approved 26 paths is a STOP condition requiring a newly versioned Mission proposal and renewed Owner approval.

---

## 3. CORRECTION A — SQLITE TEXT IDENTIFIER VALIDATION

Revision 5 corrected the original GLOB pattern, but it does not explicitly reject embedded NUL bytes.

SQLite TEXT functions can treat NUL specially. A value containing an embedded NUL may appear valid to a text-length or pattern check even when hidden trailing bytes exist.

The revised SQL contract must reject such values.

Use a full-string validation strategy equivalent to:

```sql
CHECK (
  error_detail = ''
  OR (
    length(error_detail) BETWEEN 1 AND 256
    AND length(CAST(error_detail AS BLOB)) = length(error_detail)
    AND error_detail GLOB '[A-Za-z_]*'
    AND error_detail NOT GLOB '*[^A-Za-z0-9_]*'
  )
)
```

The byte-length equality is valid here because the permitted identifier alphabet is ASCII-only.

Python validation remains:

```python
re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]{0,255}', value)
```

Apply the same validation contract to `error_class`.

Required tests:

- One-character identifier accepted.
- Two-character identifier accepted.
- 256-character identifier accepted.
- 257-character identifier rejected.
- Slash, space, colon, dot and newline rejected.
- Unicode characters rejected.
- Embedded NUL rejected, including:
  - `"A\x00/B"`
  - `"A\x00"`
  - `"\x00A"`
- Full messages, paths and tracebacks rejected.
- Empty string accepted only for states where the schema permits it.
- No silent truncation, prefix acceptance or coercion.

The SQL CHECK and Python validator must agree for all allowed values.

Do not claim that the earlier Revision 5 DDL already handles embedded NUL.

---

## 4. CORRECTION B — SQLITE INTEGER AFFINITY AND SETTINGS VERSION

Revision 5 currently requires SQL tests to reject:

- REAL `1.0`
- TEXT `"1"`

However, the column uses SQLite `INTEGER` affinity.

SQLite may convert losslessly convertible values before evaluating `typeof(value_version)`. Therefore, a value supplied as `1.0` or `"1"` can be stored as SQLite INTEGER `1`.

Do not claim that the following DDL alone rejects every non-integer input representation:

```sql
value_version INTEGER NOT NULL
CHECK (typeof(value_version) = 'integer' AND value_version >= 1)
```

Preserve this database constraint as a persisted-storage invariant, but make the layer responsibilities explicit.

### Required application-level rule

Before SQL or transaction creation:

```python
type(value_version) is int
```

Reject:

- `True`
- `False`
- `1.0`
- `"1"`
- `None`
- Zero and negative values
- Unsupported versions

Do not rely on SQLite affinity to validate the original Python input type.

### Required test correction

Split the tests into two layers:

**Application/Repository boundary tests**

Prove invalid Python input representations are rejected before SQL execution and without opening a transaction.

Use an injected repository/connection seam or equivalent deterministic test.

**SQLite storage constraint tests**

Prove that persisted values have:

```sql
typeof(value_version) = 'integer'
```

and are positive.

Document that SQLite affinity may normalize losslessly convertible SQL inputs. Do not write a SQL test that claims the INTEGER-affinity column must reject every textual or REAL representation before conversion.

Do not weaken the Python type check.

Apply equivalent strict integer handling to `payload_schema_version`.

---

## 5. CORRECTION C — STARTUP ERROR-CODE CONSISTENCY

Revision 5 declares exactly eight A1 storage-startup error codes, but §12 also introduces:

`STARTUP_STORAGE_UNEXPECTED_FAILURE`

This creates a ninth code and contradicts the stated count.

Resolve the inconsistency without ambiguous fallback behavior.

Required policy:

1. Preserve exactly eight A1 **storage-bootstrap error codes**.
2. Define their immutable set once.
3. Use exactly the same eight names in:
   - A1 table;
   - startup failure mapping;
   - WorkbenchServices tests;
   - failure matrix;
   - fixed stderr formatting.
4. Remove `STARTUP_STORAGE_UNEXPECTED_FAILURE` from the storage-code set.
5. Every failure inside WorkbenchServices startup must be classified at its actual phase boundary and mapped to the corresponding existing A1 code.
6. Never expose raw exception messages or paths.
7. Do not misclassify unrelated UI initialization failures as database corruption.

If a separate fixed error code is required for QApplication or MainWindow initialization after persistence services have successfully initialized, explicitly identify it as a **non-storage application-initialization error**, outside the eight A1 storage-bootstrap codes. Keep its ownership and tests separate.

Do not count this separate UI error as one of the eight storage codes.

The final plan must contain no unaccounted generic startup code and no contradictory count.

---

## 6. CORRECTION D — SETTINGS SEEDING POLICY

Revision 5 contains a contradiction:

- Transaction T1 says migration seeds five Settings rows.
- §7.2 says a missing Settings row returns the code-defined default without automatic insertion.
- The Mission requires code-defined defaults and versioned JSON Settings, but does not require the migration to seed all five rows.

Use one internally consistent policy.

**Preferred policy: no automatic Settings row seeding during migration.**

Specify:

1. Fresh schema migration creates the Settings table but does not insert the five default rows.
2. Defaults remain defined in the application/domain code.
3. A genuinely absent key returns its approved code-defined default.
4. Reading a missing key does not open a write transaction and does not insert a row.
5. An explicit Settings save inserts or updates the requested key and its `settings.changed` Audit event atomically.
6. A malformed, unsupported or invalid existing row is corrupt persisted data; it must never be silently replaced by a default.
7. The migration transaction does not generate false `settings.changed` events.
8. Update T1, startup composition, schema tests, Settings tests, failure matrix and AC traceability consistently.

If you believe seeding is required by another canonical requirement, explain that requirement and provide an equally consistent alternative. Do not retain both contradictory behaviours.

Do not introduce a new schema version or path.

---

## 7. CORRECTION E — WORKER LAUNCH FAILURE

Revision 5 defines PREPARED commit-before-worker ordering, but it does not completely specify failure while constructing or starting the Qt worker/thread.

Inspect the existing M03 implementation, especially:

`src/quantforge_workbench/job_controller.py`

Relevant existing behaviour includes:

- Worker creation and movement to QThread.
- Signal connections.
- `thread.start()`.
- `_active_run_id`.
- Existing QThread and worker strong references.
- `QThread.finished` cleanup.
- The existing close guard in MainWindow.

Do not modify M03 source or any unallowlisted file.

Define a complete failure policy for these cases:

1. Worker object construction fails.
2. QThread construction fails.
3. `moveToThread()` fails.
4. Signal wiring fails.
5. `thread.start()` raises or fails.
6. The outcome of thread startup is uncertain.
7. The persistence transaction that records the launch failure also fails.

### Required invariants

- PREPARED must already be durably committed before any worker launch attempt.
- No collector execution may occur when the worker definitely did not start.
- A run that cannot start must not remain indefinitely represented as an active run.
- A known pre-launch failure must use the legal M03 transition `PREPARED → INDETERMINATE`.
- The matching Audit event and state update must be atomic.
- Never fabricate RUNNING, PASSED or FAILED.
- Never automatically retry or relaunch.
- Never clear the active-run guard while a worker may still be running.
- If thread-start outcome is uncertain, do not claim that execution definitely did not occur. Define a safe thread-state/callback strategy and preserve the one-worker invariant.
- If the INDETERMINATE persistence transaction fails, preserve truthful in-memory state, mark `NOT_SAVED`, transition Storage to `DEGRADED`, and ensure cleanup is safe.
- Do not modify the existing MainWindow active-run close guard.

### Required tests

Add failure-injection tests only within the existing allowed test paths:

- Worker factory failure.
- QThread factory failure.
- `moveToThread` failure.
- Signal-connection failure.
- Thread-start failure before execution.
- Uncertain/running thread handling.
- Failure to persist the launch-failure INDETERMINATE transition.
- Collector call count must remain zero in all cases where the worker definitely did not start.
- No leaked active identity, worker or thread reference.
- No concurrent second worker.
- No false SAVED state.

### UI handling

Inspect the existing allowed Job Center handler.

The current handler calls `start_run()` without consuming its return value.

If PREPARED persistence or Worker startup is rejected, the operator must receive the appropriate fixed inline message.

Specify exactly how this is surfaced through the existing allowed UI path. Do not add a new navigation entry or a new action button.

Preserve the memory-only UI contract and all existing unallowlisted tests unchanged.

---

## 8. STORAGE STATUS CONSISTENCY

Reconcile all of the following:

- Corrupt Settings discovered during startup.
- Corrupt Job result discovered during startup hydration.
- Corrupt Audit payload discovered during runtime viewer access.
- Invalid operator input.
- Internal application serialization/validation failure.
- SQLite commit failure.
- Worker-start failure.

Use only:

- `AVAILABLE`
- `DEGRADED`
- `UNAVAILABLE`

Expected distinction:

- Invalid operator input before SQL does not degrade storage.
- Corrupt persisted Settings or Job data discovered during startup causes fail-closed startup, no window, and `UNAVAILABLE`.
- Corrupt Audit data discovered at runtime causes an all-or-nothing viewer failure, `DEGRADED`, no writes and no retry; the application remains open.
- Internal persistence invariant violations and failed writes transition to `DEGRADED`.
- `DEGRADED` never silently returns to `AVAILABLE` during the same session.
- No silent memory-only fallback.

The final plan must contain one consistent transition table and matching failure matrix.

---

## 9. REVISION 5 ITEMS THAT MUST REMAIN CORRECT

Do not regress the following already-corrected items:

1. `domain/job_registry.py` remains a documented pre-existing M03 legacy exception because it imports diagnostics and the diagnostics module imports Qt.
2. Do not claim all `domain/**` modules are Qt-free.
3. New persistence domain contracts remain Qt-free.
4. Infrastructure modules remain Qt-free and independent of diagnostics, UI and JobController.
5. No Application or Domain import of `ui.navigation`.
6. The fixed ten navigation IDs derive from the approved capability registry plus the three structural IDs.
7. The application-level DiagnosticsSnapshot codec remains in WorkbenchServices.
8. Exactly four legal `job.finished` transition pairs.
9. All six existing M03 Job states and legal transitions remain unchanged.
10. The impossible INDETERMINATE shape `started_at_utc IS NULL` with non-NULL duration is rejected.
11. `job_run` Audit entity IDs require canonical lowercase UUIDs.
12. `application` Audit entity ID is exactly `workbench`.
13. Settings Audit entity IDs use only the five approved keys.
14. Audit reads are all-or-nothing; no corrupt row may be silently omitted or rendered.
15. Production `app.run()` always constructs persistent services before QApplication and never silently falls back to memory-only mode.
16. `SAVED` is shown only after a successful commit or successful hydration.
17. Existing `SESSION_NOTICE_TEXT` remains byte-for-byte unchanged in memory-only mode.
18. MainWindow close guard remains unchanged.
19. No worker receives DB, service, repository or UI references.
20. No raw exception messages, tracebacks, secrets or paths are persisted.
21. Exact Mission schema/AC/path constraints remain unchanged.
22. CI debt from the older Session 77 archive remains separate from M04.

---

## 10. CI DEBT — SEPARATE SCOPE

Latest Revision 5 archive CI:

- Run ID: `48848341068`
- Run number: `211`
- Result: `COMPLETED / FAILURE`
- Failure: nine missing relative links.
- All nine originate from the earlier public archive:
  `session-77b59800-e549-4bc9-bd67-2f1313acdd69.md`

Revision 5 was not listed as a broken-link source.

This is independent repository-quality debt.

Do not edit the earlier archive.
Do not add a CI repair task to WB1-M04.
Do not alter workflows, validators, repository settings or other files.

Record the CI limitation accurately and keep the Mission's exact-SHA Repository Quality CI completion gate visible.

---

## 11. EXACT SCOPE PRESERVATION

The final plan must preserve:

- All 22 original acceptance criteria, identifiers and meanings.
- Exactly 26 repository-relative paths.
- Exactly 20 CREATE and 6 MODIFY.
- No 27th path.
- No new runtime dependency.
- No new table, index, trigger or schema version.
- No changes to M03 files outside the allowlist.
- No changes to `tests/workbench/test_job_center_page.py`.
- No new trading, broker, MT5, Demo or LIVE capability.

Reprint every one of the 26 paths in full in the final path matrix.

Use stable identifiers P01–P26 for traceability.

Do not abbreviate paths in the exact path matrix.

Every test proposal must map to an existing allowed test path.

---

## 12. REQUIRED REVISION 6 OUTPUT

Produce a complete document titled:

`QUANTFORGE WB1-M04 — PLAN REVISION 6`

It must include:

1. Evidence ledger and canonical checkpoint.
2. Revision 5 → Revision 6 correction matrix.
3. Architecture and dependency direction.
4. Explicit M03 legacy exception.
5. Production composition and startup.
6. Exactly eight A1 storage-bootstrap codes, with any separate non-storage UI initialization failure clearly distinguished.
7. SQLite schema v1 and corrected error identifier CHECK.
8. SQLite INTEGER-affinity limitation and application-level strict validation.
9. Settings defaults and no-seeding policy, or a fully justified consistent alternative.
10. All six Job states and legal transitions.
11. Exact four `job.finished` pairs.
12. Complete Worker launch and failure state machine.
13. Complete transaction sequences.
14. Storage gate transition table.
15. Corrupt Settings, Job result and Audit behaviour.
16. Exact operator message literals, including Worker-start rejection.
17. Full test plan with deterministic fault injection.
18. Exact 22-AC traceability matrix.
19. Exact 26-path matrix, 20 CREATE + 6 MODIFY.
20. Updated failure matrix.
21. Security and data minimization.
22. Stop conditions and future pre-implementation gates.
23. Final consistency review.
24. Separate CI debt record.
25. Final disposition.

All statuses must remain truthful:

- PLANNED
- NOT EXECUTED
- NOT APPROVED
- NOT STARTED
- NOT ENABLED

Do not label any test PASS unless it was actually executed and evidence is available.

---

## 13. FINAL DISPOSITION

Revision 6 is still a proposal awaiting Alice's review.

The final document must explicitly state:

- M04 implementation: NOT STARTED.
- M04 tests: NOT EXECUTED.
- M04 migration: NOT EXECUTED.
- Windows GUI evidence: NOT EXECUTED.
- M04 AC acceptance: NOT APPROVED.
- Implementation authorization: NOT APPROVED.
- `qf-implementer`: NOT ENABLED.
- No source files modified.
- No Mission scope changed.
- No owner approval implied.

End with:

`READ-ONLY PLAN REVISION 6 COMPLETE — AWAITING ALICE REVIEW.`

Do not start implementation after producing the plan. 

---

## Assistant

_Thinking:_

The user wants Plan Revision 6. I need to produce a complete revised plan addressing corrections A-E, etc. I should inspect the existing source to ground worker launch failure analysis, particularly job_controller.py which I already read. I have enough detail. Maybe re-read relevant portions? Already have lines 345-367 (launch), 467-508 (thread finished). Good.

I might also verify whether the Revision 5 archive exists locally — likely not present (remote-only). I don't need it. I should not claim to have read it. I'll note that the Revision 5 plan content is taken as given by the prompt; the local archive presence is UNVERIFIED. Actually I could glob for it. Let me check quickly if the Revision 5 archive file exists locally. That is a read-only check and helps evidence ledger. Also maybe check the current handoff version still 1.91.0 (already verified). Let me glob the session archive for the new file.

Also I need to reason carefully about Correction B: SQLite INTEGER affinity. The user says Revision 5 claimed SQL tests reject REAL 1.0 and TEXT "1", but SQLite affinity converts them. Actually with `INTEGER` affinity, inserting 1.0 stores integer 1; inserting '1' stores integer 1. So typeof is integer. So the CHECK passes. The user asks not to write SQL tests claiming the column rejects every textual/REAL representation. Application-level `type(value_version) is int` before SQL. SQL constraint remains as persisted invariant. Same for payload_schema_version.

Correction C: remove STARTUP_STORAGE_UNEXPECTED_FAILURE. Eight codes exactly. Any non-storage UI init failure separate (e.g., `APP_UI_INIT_FAILED`), outside the eight. Need to ensure the failure matrix doesn't include the ninth code as storage code. I'll define a separate code `APP_UI_INITIALIZATION_FAILED` (non-storage), used only after services succeeded and QApplication/MainWindow construction fails; exit 1; fixed stderr. But careful: "If a separate fixed error code is required ... explicitly identify it as a non-storage application-initialization error, outside the eight A1 storage-bootstrap codes. Keep its ownership and tests separate. Do not count this separate UI error as one of the eight storage codes." So define `APP_UI_INITIALIZATION_FAILED` as a non-storage code, tested separately.

But note: QApplication is created after services. If it fails, we should close services and exit. Raw details suppressed.

Correction D: no seeding. T1 creates table but no rows. Defaults in code. Missing key read returns default, no write. Explicit save upserts + event. Malformed row corrupt. Migration no settings.changed events. Update all sections.

Correction A: NUL rejection. SQL CHECK adds `length(CAST(error_detail AS BLOB)) = length(error_detail)`. Note: For TEXT with embedded NUL, `length()` stops at first NUL? Actually SQLite `length(X)` for a string returns number of characters prior to the first NUL? Let me recall: SQLite docs: "For a string value X, the length(X) function returns the number of characters (not bytes) in X prior to the first NUL character." Yes. `length(CAST(X AS BLOB))` returns bytes of entire blob including NUL. So equality detects embedded NUL. Good. Apply to error_detail and error_class. Also apply to job_id, job_version, summary? The correction specifically says identifier validation and error_class. But NUL could hide in job_id etc. The user only asks error_detail/error_class. However internal consistency: the same "safe identifier" validator should perhaps apply to all identifier fields. But adding NUL guard to job_id/job_version/summary is prudent. The prompt says "The revised SQL contract must reject such values" in context of error_detail. "Apply the same validation contract to error_class." I can extend byte-length equality to all text identifier/payload fields as defense-in-depth, but must be careful not to overreach. I'll apply to error_detail, error_class, job_id, job_version, summary, and JSON payload columns? For JSON text, embedded NUL would make json.loads fail or be invalid; canonical encoder rejects. DB could also check byte equality for payload_json/summary. I'll include byte-length equality for all TEXT columns that are code-generated/validated, and note it. For timestamps, a NUL would break length/position checks anyway? A NUL could make `length()` shorter and fail length=27. So fine. For UUID fields, length check with NUL: length stops at NUL, so likely fails unless NUL after full 36 chars, then length=36 and trailing NUL hidden — byte equality check would catch. Add byte equality to run_id/entity_id checks too. Good defense.

Python `re.fullmatch` rejects NUL (not in class). Good.

Correction E: worker launch failure. Need a complete state machine. Existing code:
- `start_run` creates PREPARED record, appends history, sets `_active_run_id`, then `_launch_worker`.
- `_launch_worker` constructs `_DiagnosticsWorker`, `QThread`, moveToThread, connect signals, start.

New design with persistence:

`start_run`:
1. definition resolution and active check as before (BLOCKED paths).
2. Build PREPARED record.
3. Commit PREPARED + job.prepared atomically (T4). If fail → return None, no history, no active.
4. Append history, mark SAVED.
5. Set `_active_run_id = run.run_id` before launch? Requirement: "A run that cannot start must not remain indefinitely represented as an active run." Existing sets active before launch so a second start is blocked and close guard sees active. But if launch fails synchronously, we need to transition to INDETERMINATE and clear active. Define:
   - Set `_active_run_id` before launch (preserves guard against reentrancy).
   - Call `_launch_worker` inside try.
   - On known pre-launch failure (worker/QThread construction, moveToThread, signal wiring, start() raising before the thread actually starts): transition PREPARED→INDETERMINATE with finished_at, duration NULL, result None, summary INDETERMINATE, error_detail '' ; persist atomically (T6 variant) + event job.finished PREPARED→INDETERMINATE; then clean up references/thread; clear active id; emit history_changed. If persistence of that transition fails: in-memory INDETERMINATE NOT_SAVED, DEGRADED, cleanup safe, clear active only if no thread may run.
   - If `thread.start()` raises: uncertain? Qt `QThread.start()` is void and does not return status; it can raise? In PySide6, start() might raise RuntimeError if thread already running? For a fresh thread, failure is hard to detect. If it raises, we don't know whether the thread started. Define uncertain state: do not clear active; rely on `thread.finished`/`isRunning()`; schedule a bounded check? The requirement says "If thread-start outcome is uncertain, do not claim that execution definitely did not occur. Define a safe thread-state/callback strategy and preserve the one-worker invariant." So:
     - If `start()` raises, check `thread.isRunning()`. If True → treat as running; keep active; rely on signals/`finished`.
     - If False → treat as definitely not started; transition to INDETERMINATE; cleanup.
     - If `isRunning()` itself fails/uncertain → keep active guard, connect `finished`, do not launch a second worker, show a fixed "start outcome uncertain" message; the active guard remains until `finished` or the app closes (close guard prevents close while active). Hmm "A run that cannot start must not remain indefinitely represented as an active run." For genuinely uncertain, we can't clear safely. Define a one-shot `QTimer.singleShot(0/…`? But that adds complexity and relies on event loop. Alternatively use `thread.isFinished()` after `start()`; Qt sets running state synchronously in `start()`? Typically `QThread::start()` sets `d->running = true` before returning (via `QThreadPrivate::start`). If it returns without exception, it's considered started; `finished` will fire eventually. If it raises, likely not started. We can define:
       - `start()` returning normally → started; no immediate INDETERMINATE; rely on signals and `finished`.
       - `start()` raising → query `isRunning()`/`isFinished()`; if `isFinished()` is False and `isRunning()` is True → treat as running.
       - If both false → known not started → INDETERMINATE.
       - If the query raises or state is ambiguous → conservative: keep the active guard, do not launch another worker, connect `finished` (already connected), and wait for the existing cleanup path; if no `finished` ever arrives, the close guard prevents silent loss and the operator must resolve via normal close after active guard? That could trap. Need a safe strategy: use a bounded `QTimer.singleShot` to re-check thread state after the event loop turns; if `isFinished()` true and no outcome recorded, transition to INDETERMINATE from PREPARED. This is deterministic and within existing Qt. But adding QTimer is allowed in job_controller. The one-worker invariant is preserved. The user asks to "Define a safe thread-state/callback strategy." I can define:
         1. Always connect `thread.finished` to cleanup before `start()`.
         2. After `start()` returns (or raises), record `_launch_uncertain = True`.
         3. `QTimer.singleShot(0, self._resolve_uncertain_launch)`; in the handler, if run still PREPARED and thread.isFinished() → transition to INDETERMINATE and clear active; if thread.isRunning() → leave active (worker signals will drive it; `finished` will clean up); if neither and not finished → keep active and schedule one more check? Avoid infinite loop. Could schedule a finite number (e.g., 3 checks) then leave active with a fixed warning. But "must not remain indefinitely represented as active" pushes toward eventual INDETERMINATE.
       - Actually if the thread never started and `isFinished()` returns True (a never-started QThread is "finished"? QThread::isFinished returns true if the thread is not running? Docs: isFinished() returns true if the thread has finished; a thread that was never started has `running=false`, `finished=true`? I believe `isFinished()` returns true if the thread is not running, including never started? QThreadPrivate::running false and finished true initially? In Qt, a newly created QThread has `finished` false? Let me recall: QThread::isFinished() "Returns true if the thread is finished; otherwise returns false." A never-started thread is not running, but is it "finished"? Qt source sets `d->finished = false` in constructor? `QThreadPrivate::QThreadPrivate` sets `running=false, finished=false, ...`? I think `finished` is initialized false. After `start()`, `finished` becomes true when run() returns. If never started, `isFinished()` may return false. Hmm uncertain.
       - Better: use a dedicated `_launch_failed` flag set in the exception path only; if `start()` raises, assume not started (Qt's start() raising means it failed before launching) → known pre-launch failure → INDETERMINATE. But the requirement explicitly wants uncertain handling. Define: if `start()` raises, check `thread.isRunning()`; if True → uncertain/running → keep active; if False → known not started → INDETERMINATE. If `isRunning()` raises → treat as uncertain → keep active and connect/keep `finished`; additionally schedule a bounded `QTimer.singleShot(250, ...)` re-check; if after that the thread is neither running nor has emitted `started`/`finished`, force the safe INDETERMINATE transition and cleanup. This is a defined strategy.
   - "The persistence transaction that records the launch failure also fails": in-memory INDETERMINATE NOT_SAVED, DEGRADED, no active id only if no worker may run; if thread state uncertain, keep active until resolved; cleanup.
   - "Never clear the active-run guard while a worker may still be running." So clear active only when: known not started and thread not running; or `thread.finished` cleanup ran; or thread is finished.
   - "No collector execution may occur when the worker definitely did not start." The worker's `run()` emits `started` then calls collector. If thread never starts, no call.
   - "A known pre-launch failure must use PREPARED→INDETERMINATE." Yes.
   - "matching Audit event and state update atomic." T6 variant with `job.finished` pair PREPARED→INDETERMINATE, duration absent, error absent.
   - Note: `_on_thread_finished` currently transitions nonterminal run to INDETERMINATE; if launch failed and we already set INDETERMINATE, it will be terminal and skipped. Good.
   - Cleanup: `thread.deleteLater()`, clear references, `_monotonic_started = None`.
   - If worker construction fails before `_worker`/`_thread` set, cleanup locally.
   - If `moveToThread` fails after worker created, delete worker; if thread created, delete thread.
   - If signal wiring fails, disconnect/delete both safely.
   - `start()` failure handling as above.

Need to define precise modeling of failure stages:

Stage 0: PREPARED committed (durable).
Stage 1: worker creation. Failure → known not started.
Stage 2: QThread creation. Failure → known not started.
Stage 3: moveToThread. Failure → known not started (worker not running).
Stage 4: signal wiring. Failure → known not started.
Stage 5: thread.start(). If raises → query; known not started or uncertain/running.
Stage 6: started normally → RUNNING will arrive via signal; if neither outcome nor finished arrives, existing `finished` cleanup converts to INDETERMINATE.

Each known-not-started failure → T10: UPDATE PREPARED→INDETERMINATE + INSERT job.finished (PREPARED→INDETERMINATE) atomically. In-memory update; clear active; cleanup.

If T10 fails → in-memory INDETERMINATE NOT_SAVED; DEGRADED; clear active only if no worker may run; warning.

For Stage 5 uncertain:
- Keep `_active_run_id`.
- Keep strong refs.
- `thread.finished` connected to cleanup; `_on_thread_finished` handles INDETERMINATE if still nonterminal.
- Register a one-shot `QTimer.singleShot(0/250ms)` `_on_launch_uncertain` that checks `isRunning()`; if running, do nothing (signals/finished will resolve); if not running and run still PREPARED, transition to INDETERMINATE (T10) and cleanup. If still uncertain after bounded re-checks, leave active with warning; close guard remains; no second worker.
- "must not remain indefinitely represented as active" — the bounded re-check plus `finished` ensures resolution in practice. If the thread object is in a truly broken state and never emits finished, the active guard remains by design to avoid unsafe clear. Document as a conservative exception: the guard is never cleared while a worker may be running; operator sees the fixed uncertainty warning. Hmm, that is "indefinitely". To satisfy both, define: after N bounded checks (e.g., 3 at 250 ms), if `isRunning()` is false and `isFinished()` is true, transition to INDETERMINATE; if both checks are unavailable/ambiguous, treat as unsafe and keep guard. The requirement acknowledges uncertainty. I'll state the exact policy: never clear while running may be true; the app may require normal close after resolution; the guard is a safety invariant that takes precedence.

I think that's acceptable.

UI handling: `start_run` returns `JobRun | None`. On None (PREPARED failure), page shows `START_REJECTED_MESSAGE`. For worker-start failure, the run is appended as INDETERMINATE, so history_changed updates the list; additionally show `WORKER_START_FAILED_MESSAGE` inline. Need the page handler to consume return and/or controller signal. Define controller signal `start_failed = Signal(str)` emitted with a fixed reason code? Simpler: `start_run` returns an enum/outcome. Existing page ignores return. Modify P24 handler:
```python
result = self._controller.start_run(job_id=job_id)
if result is None:
    self._show_inline_notice(START_REJECTED_MESSAGE)
```
For worker-start failure, the controller could emit `run_start_failed = Signal(str)` (run id text) and the page shows `WORKER_START_FAILED_MESSAGE`. Or the page can inspect the latest history record state and a controller `last_start_failure` code. Define a controller signal `start_failed = Signal(str)` with a fixed code (`PREPARED_NOT_SAVED`, `WORKER_NOT_STARTED`, `WORKER_START_UNCERTAIN`) and the page maps to fixed messages. That's clean and Qt-idiomatic. Signals don't require DB/UI refs in worker.

Define:
- `start_rejected = Signal(str)` — emitted with one of `START_REJECTED_PERSISTENCE`, `START_REJECTED_WORKER`, `START_REJECTED_UNCERTAIN`.
- Page connects and shows the corresponding fixed literal.
Or keep simpler: emit with the message constant? Controller shouldn't own UI text. Emit code; page maps.

Worker start failure message literals:
- `WORKER_START_FAILED_MESSAGE` = "The diagnostics task could not be started. The run is marked indeterminate and was not executed."
- `WORKER_START_UNCERTAIN_MESSAGE` = "The diagnostics task start outcome is uncertain. The run will be resolved when the worker reports; no second run may start."

Need to ensure no false claim. For known-not-started: "was not executed" is true. For uncertain: don't claim not executed.

Correction D: no seeding. T1 creates table only. Settings load: for each key, if row absent → default, no insert. Schema tests assert settings table empty after fresh migration. Settings save inserts. `settings.changed` only on explicit save. No false events.

Correction B: Python strict integer. Where? `SettingsService`/repository boundary. The repository receives a `SettingsRow` with `value_version: int`; before SQL, `type(value_version) is int` and `>0`. For `payload_schema_version` in `AuditEvent` builder. Tests:
- App boundary: passing True/False/1.0/"1"/None/0/-1 raises `PayloadValidationError` before any transaction; use a fake connection/repository that records `execute` calls; assert zero SQL.
- SQL storage: insert integer 1 → typeof integer; insert 1.0 → SQLite stores integer 1 (documented affinity normalization), assert stored typeof integer and value 1; insert "1" → stored integer 1; document. Do not assert rejection at SQL layer. Also test a non-convertible text `"x"` → CHECK fails (typeof text). And `1.5` → stored real 1.5 → CHECK fails. `0` → CHECK fails. `-1` fails. This is consistent.

Wait: if `value_version` column is `INTEGER NOT NULL CHECK(typeof='integer' AND >=1)`, inserting 1.5 stores REAL 1.5 → typeof real → fails. Inserting "x" → TEXT → fails. Inserting 1.0/ "1" → integer 1 → passes. Good. Tests reflect that. The Python layer rejects 1.0/"1" before SQL, so they never reach storage through the app. Direct SQL tests document affinity normalization.

Correction C: eight codes. Enumerate exactly:
1. STARTUP_STORAGE_PATH_INVALID
2. STARTUP_DATABASE_OPEN_FAILED
3. STARTUP_PRAGMA_VERIFICATION_FAILED
4. STARTUP_SCHEMA_INTEGRITY_FAILED
5. STARTUP_SCHEMA_VERSION_UNSUPPORTED
6. STARTUP_SCHEMA_MIGRATION_FAILED
7. STARTUP_RECOVERY_FAILED
8. STARTUP_APPLICATION_EVENT_FAILED

Remove STARTUP_STORAGE_UNEXPECTED_FAILURE. Phase classification:
- Any exception in path resolution → code 1.
- open → 2.
- pragma → 3.
- integrity/inventory/hydration decode/settings decode → 4.
- version → 5.
- migration → 6.
- recovery → 7.
- application.started → 8.
- "other" inside a phase maps to that phase's code; no generic ninth.
- UI init after services success → separate `APP_UI_INITIALIZATION_FAILED` (non-storage), not counted in eight; test separately in P20/P26; stderr fixed; close services; exit 1.

Need to ensure the failure matrix doesn't list "generic startup" in the eight. Add a row for UI init under non-storage.

Correction A: NUL. Add byte-length equality to CHECKs. Python regex rejects NUL. Tests include `"A\x00/B"`, `"A\x00"`, `"\x00A"`, Unicode `"Ä"`, `"A/β"`. Note `re.fullmatch` with ASCII class rejects Unicode. Python strings can contain NUL; DB binding stores TEXT with NUL; `length(CAST(... AS BLOB)) != length(...)` → reject. Also Python pre-validation rejects before SQL. Tests at both layers.

Potential subtlety: SQLite `length()` on TEXT with embedded NUL returns chars before NUL. For "A\x00/B": length=1, blob length=4 → mismatch → CHECK fails. For "A\x00": length=1, blob=2 → fails. For "\x00A": length=0 (before NUL), between 1 and 256 fails anyway; blob=2 → fails. Good.

Also `error_detail GLOB '[A-Za-z_]*'` with NUL: GLOB may stop at NUL; byte equality catches.

Apply byte equality to:
- error_detail, error_class (audit payload validated in Python; DB payload is JSON text; add byte equality to payload_json? JSON with NUL is invalid JSON per RFC; Python json.dumps escapes NUL as `\u0000`, so stored JSON text has no literal NUL. Still add `length(CAST(payload_json AS BLOB))=length(payload_json)` as defense.)
- job_id, job_version, summary, result_json, payload_json, timestamps, UUIDs, settings value_json.
I'll state a general rule: every TEXT column that stores code-generated or validated text carries the byte-length equality guard; timestamps/UUIDs additionally have position checks. This is consistent and stronger.

But be careful: `length()` vs `length(CAST(... AS BLOB))` for pure ASCII strings are equal. Good. For JSON with non-ASCII escaped (`ensure_ascii=True`), all ASCII. Good.

Correction E tests: within P25/P18. Worker factory failure: inject a `worker_factory` seam into JobController (keyword-only, default `_DiagnosticsWorker`) and `thread_factory` (default `QThread`). Is adding these seams allowed? job_controller is allowlisted. Tests use them. Production default unchanged. Define:
`JobController(..., persistence=None, worker_factory=_DiagnosticsWorker, thread_factory=QThread)`.
For signal-connection failure, inject a factory returning an object whose signal `.connect` raises. For `moveToThread` failure, a fake thread whose `moveToThread` scenario? `moveToThread` is on the worker (QObject), not thread. A fake worker with `moveToThread` raising. For `thread.start()` raising, fake thread with `start` raising and `isRunning` returning False. For uncertain, `isRunning` True or raises.
- These fakes are test-only; production uses real Qt classes.
- "No leaked active identity, worker or thread reference": after known failure, assert `controller.active_run_id() is None`, `_thread is None`, `_worker is None` (tests may access private or expose a debug method; keep private).
- "No concurrent second worker": after failure, a second `start_run` proceeds (creates a new run) or is blocked? If first run is INDETERMINATE terminal and active cleared, second start allowed. Test that at most one worker exists at any time.
- "Collector call count zero" where definitely not started: use fake worker that would increment on `run()`; never starts.
- "Failure to persist the launch-failure INDETERMINATE": fake persistence raises on update; assert in-memory INDETERMINATE, NOT_SAVED, DEGRADED, active cleared (known not started), warning.

Transaction T10: "launch-failure transition": BEGIN; UPDATE PREPARED→INDETERMINATE WHERE state='PREPARED'; rowcount 1; INSERT job.finished (PREPARED→INDETERMINATE); COMMIT.

Note: `job.finished` pair PREPARED→INDETERMINATE has no duration key. DB duration NULL, started NULL. Good.

If a launch failure happens after `started` signal? Then state would be RUNNING; a later failure is handled by `_on_thread_finished` (RUNNING→INDETERMINATE) with duration real. But pre-launch failures occur before start. If `start()` succeeds but worker never emits `started` and `finished` fires, `_on_thread_finished` sees PREPARED and transitions to INDETERMINATE (started NULL, duration NULL). Good—that's the existing path. No collector call if run() never executed; if run() executed, `started` emitted first. Good.

Uncertainty handling specifics:
- `_launch_uncertain: bool`.
- On `start()` exception: set flag; call `_classify_thread_state(thread)`:
  - `thread.isRunning()` True → running; leave active; clear flag; rely on signals.
  - False → known not started → `_handle_launch_failure(run_id, reason="WORKER_NOT_STARTED")`.
  - exception during query → schedule `QTimer.singleShot(250, ...)` re-check, max 3; if unresolved, keep active and emit uncertain; no second worker. `_on_thread_finished` will eventually clean.
- If `start()` returns normally: no pre-launch failure; the thread is considered started; existing signal/`finished` path handles everything. If it never emits `started` and finishes, `_on_thread_finished` transitions PREPARED→INDETERMINATE. Collector call count: if run() never executed, zero.

"Never clear the active-run guard while a worker may still be running": in known-not-started path, ensure `thread.isRunning()` false and `thread.isFinished()` true before clearing; if not, treat as uncertain. In `_on_thread_finished`, existing behavior clears after cleanup; fine.

"Never automatically retry or relaunch": no retry.

UI: page handler consumes `None`; controller signal for worker failure. Define `start_failed = Signal(str)` with codes:
- `"PREPARED_NOT_SAVED"` → `START_REJECTED_MESSAGE`
- `"WORKER_NOT_STARTED"` → `WORKER_START_FAILED_MESSAGE`
- `"WORKER_START_UNCERTAIN"` → `WORKER_START_UNCERTAIN_MESSAGE`
The page connects and sets an inline label (objectName `job_start_notice`). No new button/nav.

Also for PREPARED failure, `start_run` returns None and emits `start_failed("PREPARED_NOT_SAVED")`. Page handles either return or signal; choose signal only to avoid duplicate. But the handler ignores return currently; modify to connect signal. Simpler: page connects to signal; controller emits. Return `None` remains for API truth. Ensure no duplicate display.

Now settings seeding: T1 creates table; no rows. Startup load: read all; for each of 5 keys, absent → default. If a row is malformed/unsupported → startup abort (corrupt persisted data). If a row exists but version !=1 → abort. No writes during load.

Schema tests: after migration, `SELECT COUNT(*) FROM settings` = 0. After explicit save, 1 row + 1 event. No `settings.changed` at migration/startup. Good.

AC-006 "settings changes ... survive restart" — explicit save.

Correction C also says "Do not misclassify unrelated UI initialization failures as database corruption." So UI init failure code separate.

Now, update all sections consistently:
- Evidence ledger: remote HEAD 0118049..., parent 44fe948..., Revision 5 archive path; local unverified; Revision 5 content not independently inspected (archive may not be local). I should check if the local archive exists. Let me glob.
- Correction matrix V5→V6: A-E plus consistency updates.
- A1 table: eight codes.
- Schema: NUL guard; INTEGER affinity note; no seeding.
- Worker state machine.
- Transactions: T1 no seed; T10 launch failure; T11? UI init isn't a DB transaction.
- Storage gate table: add worker-start failure (known not started → DEGRADED only if T10 persist fails; if T10 succeeds, storage remains AVAILABLE because the failure was not a storage failure). Important: Worker launch failure itself (non-persistence) should it degrade storage? The requirement says "If the INDETERMINATE persistence transaction fails ... transition Storage to DEGRADED." If T10 succeeds, storage remains AVAILABLE. Yes. So worker-start failure with successful persistence does not degrade storage. Good. The prompt §8 lists "Worker-start failure" among items to reconcile; expected distinction: internal persistence failures → DEGRADED; worker-start failure alone isn't storage. If its INDETERMINATE write fails → DEGRADED. I'll state that.
- Corrupt Settings/Job startup → UNAVAILABLE, exit. Corrupt Audit runtime → DEGRADED.
- Invalid operator input → AVAILABLE.
- Internal serialization/validation → DEGRADED.
- Commit failure → DEGRADED.
- DEGRADED never returns.

- Operator messages: add worker messages; remove generic startup code; add UI init non-storage message.
- Test plan: two-layer version tests; NUL tests; worker fault injection; no-seeding tests.
- AC matrix: unchanged 22; update test mapping for settings seeding (AC-006), worker failure (AC-010/018), version tests (AC-005).
- 26 paths unchanged.
- Failure matrix: update rows; remove generic code; add UI init; add worker stages.
- Stop conditions: add NUL, seeding contradiction, ninth code, worker guard, etc.
- Consistency review.
- CI debt run 48848341068 #211.
- Final disposition + exact ending.

Let me check local presence of Revision 5 archive. Also maybe check that the source still matches (no changes since). Not necessary, but glob is cheap.

**Tool: glob**

**Input:**
```json
{
  "pattern": "docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-11/*.md"
}
```

C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-77b59800-e549-4bc9-bd67-2f1313acdd69.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-5858aa06-0169-49d5-9103-44b83cc28a00.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-29788f6a-2f8b-4b26-a6de-5e34e6fc4986.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-1627df88-35d1-40b7-88ae-8db7b5aa6880.md

**Tool: glob**

**Input:**
```json
{
  "pattern": "src/quantforge_workbench/{application,infrastructure}/**/*.py"
}
```

No files found

---

## Assistant

_Thinking:_

The Revision 5 archive isn't local; the working tree doesn't include it. So local checkout is behind remote HEAD (at least missing the Rev 5 archive). I can state: local working tree does not contain the Revision 5 archive path, so local synchronization to 0118049... is UNVERIFIED, and the local tree appears to predate that commit. This is evidence from glob only, not Git. Good: "Revision 5 archive absent from local working tree → local sync UNVERIFIED / likely behind". Do not claim Git status.

Also application/infrastructure dirs absent → 20 CREATE working-tree absence verified. Good.

Now compose Plan Revision 6. It will be long. I need to integrate everything from Rev 5 plus corrections.

Let me carefully structure:

0. Document control & evidence ledger
1. Correction matrix
2. Architecture/dependency
3. Legacy exception
4. Composition/startup + eight codes + separate UI code
5. Schema v1 with corrected CHECK + NUL + affinity limitations
6. Settings policy (no seeding)
7. Six states + four pairs
8. Worker launch state machine
9. Transactions
10. Storage gate table
11. Corrupt data behavior
12. Messages
13. Test plan
14. 22 ACs
15. 26 paths
16. Failure matrix
17. Security
18. Stop conditions/gates
19. Consistency review
20. CI debt
21. Final disposition
Ending.

I need to be precise about SQLite affinity in the plan:
- `value_version INTEGER` has INTEGER affinity. Inserting 1.0 or '1' stores integer 1; `typeof` then returns 'integer'. Therefore the DB CHECK is a persisted-storage invariant, not an input-representation validator.
- Application/repository boundary: `type(value_version) is int` and `value_version >= 1` and `value_version == SUPPORTED_VALUE_VERSION` (1) before transaction. Reject bool, float, str, None, 0, negative, unsupported.
- Same for `payload_schema_version`.
- SQL tests: assert stored `typeof` = integer and >=1; assert 1.5/'x'/0/-1 rejected; assert 1.0/'1' normalize to integer 1 (documented, not a failure). Do not claim SQL rejects them.
- Application tests: fake repository/connection seam records zero SQL for invalid inputs.

For NUL:
- SQL: `length(CAST(col AS BLOB)) = length(col)`.
- Note: SQLite `length(TEXT)` counts characters up to first NUL; blob length counts all bytes; equality holds only for NUL-free ASCII.
- Python regex.
- Apply to error_detail, error_class, job_id, job_version, summary, result_json, settings.value_json, audit payload_json, UUIDs, timestamps. For JSON, canonical encoder uses `ensure_ascii=True`, so no literal NUL; guard is defense-in-depth.
- Tests both layers.

Worker state machine details:

Define a table:

| Stage | Failure | Classification | State action | Persistence | Active guard | Cleanup |
|---|---|---|---|---|---|---|
| 0 PREPARED committed | — | — | PREPARED durable | T4 | set before launch | n/a |
| 1 worker construction | exception | known not started | PREPARED→INDETERMINATE | T10 | clear after T10 attempt | delete partial refs |
| 2 thread construction | exception | known not started | same | T10 | clear | delete worker |
| 3 moveToThread | exception | known not started (worker not running) | same | T10 | clear | delete worker/thread |
| 4 signal wiring | exception | known not started | same | T10 | clear | disconnect/delete |
| 5 start() raises, isRunning False | exception | known not started | same | T10 | clear | delete thread |
| 5 start() raises, isRunning True | exception | uncertain/running | keep PREPARED until evidence | none yet | keep | keep refs; finished/signals resolve |
| 5 start() raises, state query fails | exception | uncertain | keep active; bounded re-check | none yet | keep | keep refs; QTimer re-check |
| 5 start() returns | — | started | wait for `started`/`finished` | T5 on started; T6 on terminal | keep | existing cleanup |
| 6 T10 persistence fails | exception | storage failure | in-memory INDETERMINATE NOT_SAVED | none | clear only if not running | safe cleanup; DEGRADED |

Rules:
- PREPARED already durable before any launch attempt.
- No collector call when definitely not started.
- Known pre-launch failure uses PREPARED→INDETERMINATE.
- Atomic state+event.
- No RUNNING/PASSED/FAILED fabrication.
- No retry/relaunch.
- Never clear guard while running possible.
- Uncertain → keep guard; `finished`/signals resolve; bounded `QTimer.singleShot` re-check (max 3 × 250 ms) then conservative retain if unresolved; fixed uncertain message; no second worker.
- `_on_thread_finished` remains the authority for cleanup; if still nonterminal → INDETERMINATE (existing).
- No changes to MainWindow close guard.

UI:
- Controller signal `start_failed = Signal(str)`; codes.
- Page connects, shows inline `QLabel` `job_start_notice` with fixed message. No new nav/button.
- `start_run` returns `JobRun | None`; None only for PREPARED persistence failure. (Both signal and return are okay; define signal as the display path, return remains for tests/API.)
- Memory-only default unaffected; `SESSION_NOTICE_TEXT` unchanged.

Settings no-seeding:
- T1 creates table only.
- Startup load: read all rows; absent → defaults; existing invalid → abort.
- No write on read; no auto-insert.
- Explicit save upsert + event.
- No settings.changed at migration/startup.
- Tests: fresh migration count 0; defaults returned; save creates row+event; restart persists.
- AC-005/006 mapping updated.

Startup composition order:
1 path
2 open
3 pragmas
4 integrity
5 version
6 migrate (no seed)
7 inventory verify
8 recovery
9 hydrate job rows (newest 50) + decode results
10 load settings (defaults for absent, fail on invalid)
11 application.started (T3)
12 return services
Then QApplication; if QApplication/MainWindow fails → `APP_UI_INITIALIZATION_FAILED` (non-storage), close services, exit 1. No window. Is it possible a window is partially constructed? close/delete. Fixed stderr.

Eight A1 codes + one non-storage UI code. Ensure tables don't accidentally list 9 in the "eight" set. State "A1 storage-bootstrap codes (8)" and "Non-storage application-initialization code (1, excluded from A1 count)". A test asserts `len(A1_STORAGE_BOOTSTRAP_CODES) == 8` and `APP_UI_INITIALIZATION_FAILED not in A1...`.

Failure matrix rows: separate "A1" vs "Non-storage UI".

Schema object inventory unchanged: 3 tables, 3 indexes, 3 autoindexes, 4 triggers, user_version 1. No new table/index/trigger. The NUL guard is a CHECK, not a new object. No seeding is data behavior, not schema.

Transactions:
T1 migration (DDL+user_version; no seed)
T2 recovery
T3 application.started
T4 job.prepared
T5 job.started
T6 job.finished (RUNNING terminal)
T7 job.blocked
T8 settings.changed
T9 application.closed
T10 launch-failure PREPARED→INDETERMINATE (job.finished pair)
Maybe T11 close-time settings+events? T8 covers settings changes, can include multiple keys. Define T8 as one transaction for one or more settings upserts + one event per key. Close-time uses T8 then T9.
No T11.

For T10 atomicity: UPDATE + event.

AC matrix updates:
- AC-005: version strict at app boundary; SQL affinity documented.
- AC-006: no seeding; save creates row+event.
- AC-010: launch failure tests.
- AC-018: worker failure visible.
- AC-019: no seeding changes baseline? Tests unaffected.

Test plan detail:
- Version two-layer tests.
- NUL tests.
- Settings no-seed tests.
- Worker fault injection.
- Startup code set equality (8).
- UI init code separate.
- Corrupt data.
- Gate.

Stop conditions add:
- Any claim SQL affinity rejects '1'/1.0.
- Any auto-seed at migration.
- Any ninth storage code.
- Any NUL acceptance.
- Clearing active guard while worker may run.
- Retry/relaunch.
- Misclassifying UI init as storage corruption.

Consistency review table.

CI debt: run 48848341068 #211, nine links from session-77b59800, Rev 5 not listed; separate; no CI PASS.

Final disposition with exact ending.

Now, the 26-path matrix: reuse Rev 5 but update responsibilities:
- P03/P11: strict integer at boundary; no seeding.
- P04: startup order, eight codes, no seed, UI init separate.
- P09: DDL no seed.
- P22: worker factories, T10, start_failed signal.
- P24: worker messages.
- P25/P18/P20: new tests.
- P16: NUL/affinity/no-seed schema tests.
- P17: version boundary/no-seed.
- P19: payload_schema_version strict.

I need to reprint full paths. Use P01–P26.

Potential issue: "Every test proposal must map to an existing allowed test path." I'll ensure all tests are in P16–P20 or P25/P26. Good.

"Exactly 20 CREATE + 6 MODIFY" — yes.

"No new table, index, trigger or schema version" — yes.

Now, do I need to inspect job_controller's `_launch_worker` again? Already have. I'll cite lines 345–367 and 467–508. Good.

One nuance: `thread.start()` in Qt does not raise on failure typically; it may print a warning. Our policy handles exceptions and normal return. If normal return but thread never starts and never finishes, the existing `finished` never fires; the run remains PREPARED active indefinitely. The user asks "A run that cannot start must not remain indefinitely represented as an active run." How to detect a normal-return-but-never-running thread? We can schedule a bounded re-check after `start()` returns:
- `QTimer.singleShot(0, self._verify_started)`; if run still PREPARED and `thread.isRunning()` is False after the event loop turns, treat as not started → T10. But a very fast worker could have already emitted `started` and even finished; then state is RUNNING/terminal and we do nothing.
- If `isRunning()` True, leave.
- If `isRunning()` False and still PREPARED, transition to INDETERMINATE. This catches silent failure.
- Run a second check at 250ms? A thread that starts and immediately blocks? `isRunning()` true. Fine.
- Use `QTimer.singleShot(0)` plus `QTimer.singleShot(250)` as bounded re-checks.
This makes the state machine complete for normal-return silent failure. Define `_verify_thread_started` handler:
  - If run not PREPARED → return.
  - If `thread is None` or `thread is not self._thread` → return (stale).
  - If `thread.isRunning()` → return (running; signals handle).
  - If `thread.isFinished()` or not running → T10.
  - On query exception → keep active, emit uncertain, no second worker.
- Schedule exactly two checks (0 ms and 250 ms), no infinite loop. If after 250 ms still ambiguous, conservative retain + warning.
This satisfies "no indefinite active" in the normal case and conservatively retains when safety demands.

Also, worker `run()` emits `started` before collector. If the thread starts but the `started` signal delivery is queued to GUI, state remains PREPARED briefly; the 0ms check might see `isRunning()` True → leave. Good.

For known pre-launch failure, `thread.isRunning()` false, `isFinished()` may be false for never-started; but we know from exception stage. Clear active after ensuring not running (`isRunning()` False). Good.

If T10 persistence fails and we clear active, is there any worker? Known not started → no. Safe. If uncertain → don't clear.

Now the storage gate interaction: Worker launch failure with T10 success → storage AVAILABLE. Is that consistent with "state-changing storage operations"? The write succeeded. Yes.
If T10 fails → DEGRADED.

Should a worker launch failure itself be an audit event? T10's `job.finished` event captures PREPARED→INDETERMINATE. There's no separate `job.launch_failed` event (fixed 8 types; adding one would violate). Good. The event's payload has no error code; summary in job_runs indicates INDETERMINATE. Could include a `reason_code` in job.finished payload? That would expand payload schema; not necessary. Keep base keys. The UI message conveys failure. Audit records the INDETERMINATE outcome. Fine.

Now, `job.finished` PREPARED→INDETERMINATE is also used by worker failure before start (existing `_on_worker_failed` from PREPARED). Our launch failure uses the same event. Consistent.

Now, version tests:
Application boundary: `SettingsRow(value_version=True)`? The DTO could validate in `__post_init__`. Define `SettingsRow.__post_init__` rejects non-int version with `PayloadValidationError`. Repository `upsert` re-checks before SQL. Test with fake connection spy: zero `execute` calls.
Audit `AuditEvent` `__post_init__` validates `payload_schema_version` strictly.
SQL tests as described.

Need to note: sqlite3 Python binding of `True` → stores 1 (bool is int subclass); Python check `type(x) is int` rejects bool before binding. Good.

Now, do we need to change `value_version` column type to `INTEGER`? Keep. Explain affinity.

NUL tests:
- Python validator rejects `"A\x00/B"`, `"A\x00"`, `"\x00A"`, Unicode.
- SQL CHECK rejects direct inserts.
- No truncation: stored value equals input for valid cases; invalid rows absent.
- `error_class` same.

Potential SQL nuance: `length(CAST(error_detail AS BLOB)) = length(error_detail)` — for UTF-8 Unicode "Ä", length=1, blob=2 → mismatch → rejects. Good, even before GLOB. For ASCII valid, equal.

Also `summary` generated text may contain em dash "—" (non-ASCII!) in `passed_result_summary`: "Runtime Health: ... — PASS..." Yes! `passed_result_summary` includes an em dash (U+2014). If I add `length(CAST(summary AS BLOB)) = length(summary)` to summary, an em dash makes byte length 3 vs char length 1 → CHECK fails! That would break a valid M03 record. Important catch. So do NOT apply byte-length equality to `summary`, because it may contain non-ASCII em dash. The permitted identifier alphabet is ASCII-only, but summary is not an identifier. The correction says "The byte-length equality is valid here because the permitted identifier alphabet is ASCII-only." So apply only to identifier fields (error_detail, error_class, job_id, job_version, UUIDs, timestamps) that are ASCII-only, not to summary or JSON (JSON may contain escaped ASCII; but result_json from ensure_ascii=True is ASCII, yet label/detail text in DiagnosticsSnapshot may contain non-ASCII? diagnostics details likely ASCII; but don't risk). Apply byte equality only to:
- error_detail
- error_class (inside payload_json? payload_json is JSON; the error_class value is validated in Python; DB payload_json is canonical JSON with ensure_ascii=True, so ASCII. Could add byte equality to payload_json safely if ensure_ascii=True. But if new_value is a string with Unicode, ensure_ascii escapes it → ASCII. So payload_json is ASCII. Still, keep guard on payload_json? It's safe because canonical encoder uses ensure_ascii=True. But no need. I'll add byte equality to payload_json as defense, since JSON is ASCII by construction. However, a Settings value could be a nav id (ASCII) or bool/int; all ASCII. Fine.
- run_id, entity_id, timestamps, job_id, job_version, settings key, event_type, entity_type, state. Most have fixed alphabets.
- Do NOT add to summary (em dash).
- result_json: contains `checked_at` and diagnostics labels/details; if details contain non-ASCII (e.g., version strings, "OK"), likely ASCII, but not guaranteed. Don't add byte equality to result_json; Python codec with ensure_ascii=True would escape non-ASCII, so stored text is ASCII. Actually `json.dumps(... ensure_ascii=True)` escapes all non-ASCII, so result_json is ASCII. Could add, but not necessary. Keep guard only where the contract's alphabet is ASCII and the value is semantically an identifier/code. State explicitly: summary is exempt because fixed display text may contain the em dash; JSON payloads are ASCII by canonical encoding but rely on Python validation plus JSON validity.
- For error_class inside payload_json, Python regex enforces ASCII; the JSON text is ASCII.

This is an important consistency point. I'll explicitly note the exemption to avoid a hidden contradiction. The user's correction only requires error_detail/error_class; I'll apply byte guard to those and the other ASCII identifier columns, with a documented exemption for `summary` and explain why. That demonstrates rigor.

Also `run_id` etc. are ASCII. Good.

Timestamps contain only ASCII.

Settings `key` uses dots/underscores ASCII.

`event_type`/`entity_type` ASCII.

`value_json` may encode a string nav id (ASCII) or bool/int; all ASCII. But if a future setting string had Unicode, not in v1. Keep no byte guard there or add? The five values are ASCII. Could add; but avoid overconstraining. Leave to Python canonical encoder.

Now, SQL CHECK for `error_detail` with byte equality: For empty `''`, length 0, blob 0; the OR branch `error_detail=''` handles it. For valid ASCII, equal. Good.

For `job_id` "unknown" ASCII. Good.

Now, `summary` em dash: I should mention verified `passed_result_summary` uses "—" (job_controller.py line 123). Good evidence. This prevents a plan defect.

Now, another subtlety: `error_detail` for FAILED is `type(exc).__name__`. Python class names can be Unicode identifiers (e.g., `Errör`). The regex rejects them; case B. This is acceptable (class name must be ASCII-safe). Document: a non-ASCII exception class name cannot be persisted; run becomes INDETERMINATE? Wait: we already have a FAILED in-memory outcome. On transition RUNNING→FAILED, if error_detail fails validation, we cannot persist FAILED. Case B says reject before SQL, gate DEGRADED, in-memory outcome remains truthful. But the in-memory state is FAILED with an unsafe error_detail; the UI may display it. Should we sanitize? "Never truncate or coerce." We can keep the in-memory FAILED record with the original class name (truthful), mark NOT_SAVED, and show a safe warning. The UI's error label would display the class name; if it contains weird characters, it's still a class name, not a raw message. But the requirement says "No raw exception messages" — a class name is allowed. Unicode class name is safe-ish but not persisted. Alternatively, the in-memory error_detail could be the class name; display is fine. Do not substitute "Exception". Document: do not fabricate a safe class name; mark NOT_SAVED and degrade. This is consistent.

For `job.finished` FAILED event, `error_class` would fail validation; the event isn't written because validation happens before SQL. Gate DEGRADED. The in-memory FAILED remains. Good.

Now, AC-014 payload tests include `payload_schema_version` strict.

Now, the "no seeding" policy and AC-006: "Settings changes and corresponding audit events commit atomically and survive restart." A fresh DB has no rows; defaults are code-defined. When the operator saves, row+event. Restart reads row. Good.

"Settings accept only fixed keys..." AC-005 unaffected.

Now, the startup load of settings: if table empty, all defaults. If a key row missing, default. If malformed, abort. Good.

Now, `application.started` event at startup: payload app_version. No settings events.

Now, UI init failure code:
- `APP_UI_INITIALIZATION_FAILED` (non-storage). Fixed stderr: `QUANTFORGE Workbench startup failed [APP_UI_INITIALIZATION_FAILED]: The application window could not be initialized.` Exit 1. Services closed best-effort. No window.
- Test: services succeed; monkeypatch `create_application` or `create_main_window` to raise; assert exit 1, stderr contains code, no window; assert this code is not in the eight.
- Do not classify as STARTUP_SCHEMA_INTEGRITY_FAILED.

Now, "Every failure inside WorkbenchServices startup must be classified at its actual phase boundary." Define a phase enum and a mapping table. Any unexpected exception in a phase maps to that phase's code, not a generic. E.g., an unexpected error during hydration maps to STARTUP_SCHEMA_INTEGRITY_FAILED (phase 4/9). During open → OPEN_FAILED. Good.

Now, "Do not expose raw exception messages or paths." The typed `StartupFailure` holds code only; stderr uses fixed suffix; logs? No logs with raw details.

Now, failure matrix: ensure no `STARTUP_STORAGE_UNEXPECTED_FAILURE` anywhere. Use the eight.

Now, Revision 5 items to remain correct: include a compliance checklist (22 items) with "preserved" statements.

Now, let me write the document. It will be long; I'll keep sections tight.

I should also mention local archive absence:
- "Revision 5 archive path is absent from the local working tree (glob: only four archives present). Therefore local checkout synchronization to 0118049 is UNVERIFIED, and the local tree appears to predate that publication. Revision 5 content is taken from the supplied prompt, not from a local archive read." This is honest and useful.

Also the 20 CREATE dirs absent: `src/quantforge_workbench/application/**` and `infrastructure/**` absent (glob no files). UI dialogs absent? glob earlier didn't show ui/dialogs. Tests absent. I can state working-tree absence VERIFIED for application/infrastructure; full 20/20 gate NOT EXECUTED.

Now, write.

For the AC table, I can reuse Rev 5's but adjust mapping:
- AC-005 add P03/P11/P17 strict version boundary.
- AC-006 no seeding: P09/P11/P17.
- AC-010 worker launch failure: P18/P22/P25.
- AC-018 includes worker start failure: P22/P24.
- AC-019 baseline.
All others similar.

For the 26-path matrix, update responsibilities:
- P03: strict int at boundary, no seeding.
- P04: eight codes; no seed; UI code separate.
- P09: DDL only, no seed.
- P11: boundary strict int; no seed.
- P16: NUL/affinity/no-seed tests.
- P17: two-layer version tests, no-seed.
- P18: worker fault injection (or P25).
- P20: code set = 8, UI code excluded.
- P22: worker factories, T10, start_failed.
- P24: worker messages.
- P25: worker fault injection.
- P26: UI messages.

Test placement: worker fault injection in P25 (controller tests), job persistence in P18. Good.

Now, "Every test proposal must map to an existing allowed test path." In the test plan, label each with P16–P20/P25/P26.

Let me produce the final answer.

One more check: `JobController` worker factory seam types. Define `worker_factory: Callable[[JobDefinition, uuid.UUID], _DiagnosticsWorker] = _DiagnosticsWorker` and `thread_factory: Callable[[], QThread] = QThread`. Tests inject. Production defaults. This is within P22. No new dependency.

For signal-connection failure injection: fake worker signals whose `.connect` raises. Since `_DiagnosticsWorker` is a QObject with Signals, a fake must mimic. Tests can inject a fake worker object with signal-like attributes. Fine; test design detail.

For `moveToThread` failure: fake worker with `moveToThread` raising. Fine.

For QThread creation failure: `thread_factory` raising.

For `thread.start()` raising: fake thread with `start` raising and `isRunning` false.

For uncertain: fake thread `start` raising, `isRunning` true; then `finished` emitted → cleanup.

No leaks: after known failure, `_worker`/`_thread` None, `_active_run_id` None.

Now, the `_on_thread_finished` path with a fake thread? Tests can call the slot directly.

No collector execution: fake worker's `run` increments; never called.

Failure to persist T10: fake persistence raises; assert gate DEGRADED, in-memory INDETERMINATE, NOT_SAVED, active cleared.

Second worker: after failure, second start allowed; assert one at a time.

Now, UI messages:
- `WORKER_START_FAILED_MESSAGE` = "The diagnostics task did not start. The run is marked indeterminate and was not executed."
- `WORKER_START_UNCERTAIN_MESSAGE` = "The diagnostics task start outcome is uncertain. No second run may start until the worker reports."
- `START_REJECTED_MESSAGE` (PREPARED not saved) as before.
- `START_UNCERTAIN` maybe.

Ensure "must not falsely claim execution" — for known not started, "was not executed" is safe. For uncertain, no claim.

Now, the controller signal codes:
- `"prepared_not_saved"` → START_REJECTED_MESSAGE
- `"worker_not_started"` → WORKER_START_FAILED_MESSAGE
- `"worker_start_uncertain"` → WORKER_START_UNCERTAIN_MESSAGE
Page maps. No UI text in controller.

Now, settings save failure message unchanged.

Now, final consistency review table includes:
- eight codes vs UI code
- no seed vs defaults
- affinity vs app strictness
- NUL guard vs summary exemption
- worker failure vs active guard
- worker failure vs storage gate
- start_run None vs UI message
- settings missing vs corrupt
- all other Rev 5 invariants.

Important: explain summary exemption in the schema section. `passed_result_summary` includes "—"; byte-equality on summary would reject valid M03. So byte-equality is applied only to ASCII identifier columns. This is a critical detail that shows the plan is internally consistent.

Similarly, `error_detail` is ASCII-only by contract. `job_id`/`job_version` ASCII. `run_id` ASCII. `entity_id` ASCII. Timestamps/event types/keys ASCII. Good.

What about `summary` containing "—" and `length(summary)` only (no byte equality). Fine.

What about `result_json` containing JSON with escaped em dash? `ensure_ascii=True` yields `\u2014`, ASCII. But the DB check only length 1..65536. Fine.

Now, the `payload_json` may contain `new_value` strings that are nav IDs (ASCII) or booleans/ints. ASCII. But no byte guard needed.

Now, SQL for error_detail:
```sql
CHECK (
  error_detail = ''
  OR (
    length(error_detail) BETWEEN 1 AND 256
    AND length(CAST(error_detail AS BLOB)) = length(error_detail)
    AND error_detail GLOB '[A-Za-z_]*'
    AND error_detail NOT GLOB '*[^A-Za-z0-9_]*'
  )
)
```
Python: re.fullmatch.

Also apply byte equality to `job_id`, `job_version`, `run_id`, `event_id`, `entity_id`, timestamps. For `job_id` etc., add in their CHECKs.

For `run_id` UUID check:
```sql
length(run_id)=36
AND length(CAST(run_id AS BLOB))=length(run_id)
AND substr... 
AND run_id NOT GLOB '*[^0-9a-f-]*'
AND length(replace(run_id,'-',''))=32
```
Good.

For `entity_id` when job_run, same.

For timestamps:
```sql
length(...) = 27
AND length(CAST(... AS BLOB)) = length(...)
AND substr(...)=...
```
Good.

For `state`, `event_type`, `entity_type`, `key`: fixed IN lists; NUL would fail IN. No byte guard needed.

For `error_class`: it lives inside `payload_json`; Python validates; the DB doesn't have a separate column. State that.

Now, Correction A says "The SQL CHECK and Python validator must agree for all allowed values." With byte-equality, both accept ASCII identifiers 1..256 and reject NUL/Unicode/etc. Python regex rejects Unicode; SQL GLOB byte equality rejects Unicode. Agree. For empty: SQL state-specific; Python validator returns None for empty; service only allows empty where state permits. Agree.

Now, `re.fullmatch` on `"A\x00"` returns None because `\x00` not in class; good.

Now, the `error_detail` "empty only where state permits": FAILED requires nonempty; all others empty. Python state validation enforces.

Now, Correction B test details:
- App boundary test with a spy repository: `SettingsRow(key=..., value_json=..., value_version=1.0)` construction raises before `upsert`; assert spy.calls == 0. Or `SettingsService.save` rejects.
- Direct SQL: insert 1 → stored 1 typeof integer; insert 1.0 → stored 1 integer (affinity); insert '1' → stored 1 integer; insert 1.5 → CHECK fail; insert 'x' → CHECK fail; insert 0/-1 → fail. Document.
- Do not claim SQL rejects 1.0/'1'. Good.
- Same for `payload_schema_version` in audit_events.

Now, Correction C: A1 table exactly 8. Remove generic. UI code separate.

Now, Correction D: no seeding. T1 no INSERT. Schema test count 0. Settings defaults served from code. No `settings.changed` at startup. Explicit save inserts.

Now, Correction E: worker state machine, T10, tests, UI.

Now, storage status consistency table:
| Trigger | Gate | Window | Writes |
- Invalid input → AVAILABLE, open, allowed.
- Corrupt settings/job at startup → UNAVAILABLE, no window, exit.
- Corrupt audit runtime → DEGRADED, open, disabled.
- Internal serialization/validation → DEGRADED, open, disabled.
- Commit failure → DEGRADED, open, disabled.
- Worker-start failure, T10 succeeds → AVAILABLE, open, allowed.
- Worker-start failure, T10 fails → DEGRADED, open, disabled.
- DEGRADED never → AVAILABLE.

Good.

Now, write the answer. I'll aim for completeness and precision. Use tables and bullet lists.

Let me draft the final output now.

I need to keep the final statement exactly:
`READ-ONLY PLAN REVISION 6 COMPLETE — AWAITING ALICE REVIEW.`
As the last line.

Let me write.

# QUANTFORGE WB1-M04 — PLAN REVISION 6
## Final Technical Reconciliation Pass — Strict Read-Only

**Role:** `qf-planner` — STRICT READ-ONLY
**Source plan:** WB1-M04 Plan Revision 5
**Document status:** PLANNED / NOT EXECUTED / NOT APPROVED
**Implementation authorization:** NOT APPROVED
**qf-implementer:** NOT ENABLED
**Date:** 2026-12-11

> This document is a planning proposal. It does not modify any file, execute any command, run any test, open any database, launch any GUI, authorize implementation, or alter the Owner-approved Mission.

---

## 1. Evidence ledger and canonical checkpoint

| Claim | Label | Basis |
|---|---|---|
| Repository `tahanazliyan/QUANTFORGE-CISD`; branch `assistant/direct-development` | VERIFIED | Mission, Addendum, Owner Approval Record |
| Latest remote HEAD `0118049cbce305b568291c062054ca9accc38129` | ALICE-VERIFIED | Supplied out-of-band; not fetched by this planner |
| Parent `44fe9488b1417ec5d464ebf7aa493ba9a1a61ea5` | ALICE-VERIFIED | Supplied out-of-band |
| `main` = `2cfe5ce1151132b0f4874fb70b87c3206d8543ca` | ALICE-VERIFIED | Supplied out-of-band |
| Revision 5 archive `docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-11/session-d67bdc39-913a-4c6f-8169-7b209321d236.md` | ALICE-VERIFIED at remote | Supplied commit; **absent from the inspected local working tree** |
| Local checkout identity / synchronization to `0118049...` | UNVERIFIED | No Git operation performed; local archive listing contains only four earlier archives |
| Mission `QF-WB1-M04-001` v0.1.0: 22 ACs, 26 paths | VERIFIED | `docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md` |
| Owner acceptance of Mission v0.1.0 | VERIFIED | `docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_OWNER_APPROVAL_FA.md` v1.2.0 |
| Addendum v1.0.2 | VERIFIED | `docs/00_CONTROL_CENTER/QF-WB1-M04-EXECUTION-ADDENDUM-001.md` |
| Handoff v1.91.0 | VERIFIED | `docs/00_CONTROL_CENTER/QUANTFORGE_CISD_CURRENT_SESSION_HANDOFF_FA.md` |
| `domain/job_registry.py` imports `..diagnostics`; `diagnostics.py` imports PySide6.QtCore at module scope | VERIFIED | `src/quantforge_workbench/domain/job_registry.py` lines 32–34; `diagnostics.py` line 44 |
| Ten navigation entries and order | VERIFIED | `src/quantforge_workbench/ui/navigation.py` lines 51–75 |
| Seven capability IDs | VERIFIED | `src/quantforge_workbench/domain/capability_registry.py` lines 59–159 |
| Six M03 states and transition table | VERIFIED | `src/quantforge_workbench/domain/job_models.py` lines 49–93 |
| Four legal `job.finished` pairs | VERIFIED | `job_models.py` lines 82–93; `job_controller.py` lines 398–465, 495–507 |
| Actual INDETERMINATE shapes | VERIFIED | `job_controller.py` lines 418–429, 449–459, 495–507 |
| `passed_result_summary` contains an em dash (`—`) | VERIFIED | `job_controller.py` line 123 |
| Worker launch sequence and cleanup | VERIFIED | `job_controller.py` lines 345–367, 467–508 |
| M03 close guard unchanged | VERIFIED | `ui/main_window.py` lines 440–455 |
| `SESSION_NOTICE_TEXT` exact literal | VERIFIED | `ui/pages/job_center_page.py` lines 88–91 |
| Existing 205/205 and 224/224 baselines | HISTORICAL | Addendum §5.1; not re-executed |
| Latest Revision 5 archive CI run `48848341068` (#211), COMPLETED / FAILURE | ALICE-VERIFIED | Supplied run record; not fetched independently |
| Any M04 source implementation | NOT STARTED | No allowlisted M04 source path exists in the inspected working tree |
| Any M04 test, migration, GUI run | NOT EXECUTED | Planner has no execution authority |
| M04 acceptance | NOT APPROVED | Owner retains acceptance authority |

**Local-tree evidence note:** the Revision 5 archive path is not present locally, and `src/quantforge_workbench/application/**` and `src/quantforge_workbench/infrastructure/**` are absent. This supports working-tree CREATE-path absence but is not a Git preflight. Exact-HEAD 20/20 absence and 6/6 presence remain NOT EXECUTED.

**Mission-status note:** the Mission file header still reads `DRAFT / OWNER REVIEW REQUIRED / NOT APPROVED / NOT DISPATCHED`. That is HISTORICAL drafting state; Owner acceptance is recorded separately in `QF-WB1-M04-AUTH-001` v1.2.0. This plan does not claim the Mission file was edited.

---

## 2. Revision 5 → Revision 6 correction matrix

| # | Revision 5 issue | Revision 6 correction |
|---|---|---|
| 1 | Embedded NUL bytes could survive text-length and GLOB checks | Add `length(CAST(value AS BLOB)) = length(value)` to ASCII identifier CHECKs; Python `re.fullmatch` remains the authoritative developer-facing validator |
| 2 | Claimed SQL tests reject REAL `1.0` and TEXT `"1"` for an INTEGER-affinity column | Separate application-boundary strict `type(x) is int` validation from the persisted-storage `typeof(x) = 'integer'` invariant; document SQLite affinity normalization; do not claim SQL rejects losslessly convertible inputs |
| 3 | Introduced a ninth startup code, `STARTUP_STORAGE_UNEXPECTED_FAILURE` | Remove it; preserve exactly eight A1 storage-bootstrap codes; classify every WorkbenchServices failure at its phase boundary; define a separate non-storage `APP_UI_INITIALIZATION_FAILED` code |
| 4 | T1 seeded five Settings rows while §7.2 allowed missing rows to fall back to defaults | Adopt no-seeding policy: migration creates the table only; defaults are code-defined; absent key returns default without a write; explicit save inserts/updates plus `settings.changed` atomically |
| 5 | Worker launch failure was not fully specified | Add a complete worker launch/failure state machine, `PREPARED → INDETERMINATE` persistence, uncertainty handling, active-guard safety, cleanup, and UI surfacing |
| 6 | Storage gate and worker failure interaction was implicit | State explicitly: worker-start failure alone does not degrade storage; only a failed launch-failure persistence transaction does |
| 7 | UI handler ignored `start_run()` return value | Modify the allowed handler to consume the explicit rejection path and connect a controller failure signal; no new navigation or button |
| 8 | Version tests conflated two layers | Split application-boundary tests (zero SQL) from SQLite storage-constraint tests (persisted `typeof`) |
| 9 | No-seeding and default behavior were contradictory | Align T1, startup composition, schema tests, Settings tests, failure matrix and AC mapping |
| 10 | Operator message set lacked worker-start messages | Add `WORKER_START_FAILED_MESSAGE` and `WORKER_START_UNCERTAIN_MESSAGE`; remove the generic startup-code literal |
| 11 | Summary text could fail an over-broad NUL/byte guard | Apply byte-equality only to ASCII identifier columns; explicitly exempt `summary` because verified M03 result text contains an em dash |
| 12 | CI debt still separate | Record run `48848341068` / #211; do not fold into M04 |

---

## 3. Architecture and dependency direction

### 3.1 Declared direction

```text
PySide6 UI
  -> Application Services / Ports
      -> Domain contracts
      -> SQLite Infrastructure Adapters
          -> Python stdlib sqlite3
```

### 3.2 Allowed and banned imports

| Layer | May import | Must not import |
|---|---|---|
| New domain contracts (`domain/settings.py`, `domain/audit_events.py`) | stdlib; `domain/capability_registry.py`; `domain/job_models.py` | Qt/PySide6, UI, infrastructure, application services, `diagnostics.py`, `job_controller.py` |
| Infrastructure (`infrastructure/**`) | stdlib; `application/ports.py`; Qt-free domain contracts | Qt/PySide6, UI, `diagnostics.py`, `job_controller.py`, application service implementations |
| `application/ports.py` | stdlib; Qt-free domain contracts | Qt/PySide6, UI, infrastructure implementations |
| `application/settings_service.py` | stdlib; domain contracts; ports | Qt/PySide6, UI, `diagnostics.py`, `job_controller.py` |
| `application/workbench_services.py` | domain, ports, infrastructure adapters, `diagnostics.py` | any `ui.*` module, `job_controller.py` |
| `job_controller.py` | domain, application ports, PySide6 | infrastructure/sqlite directly, `ui.*` |
| UI | application services, domain, PySide6 | infrastructure/sqlite directly |
| `app.py` | application composition, UI | direct SQLite calls |

### 3.3 Explicit M03 legacy exception

`src/quantforge_workbench/domain/job_registry.py` imports `..diagnostics`, and `diagnostics.py` imports `PySide6.QtCore` at module scope.

- This is a pre-existing M03 legacy exception.
- `job_registry.py` and `diagnostics.py` are **not modified**.
- Do **not** claim all `domain/**` modules are Qt-free.
- New persistence domain contracts remain Qt-free.
- Infrastructure modules remain Qt-free and independent of `diagnostics.py`, UI and `job_controller.py`.
- AST boundary tests are scoped to the new persistence modules and applicable allowed modules; the M03 registry is explicitly excluded with the documented reason.

### 3.4 Navigation ID ownership

- Seven capability IDs derive from `domain.capability_registry.CAPABILITIES`.
- Three structural IDs are fixed literals in `domain/settings.py`: `dashboard`, `job_center`, `system_status`.
- Fixed order: `dashboard`, `job_center`, seven capability IDs in registry order, `system_status` — exactly ten.
- A regression test imports both layers and compares the tuple with `tuple(item.nav_id for item in NAV_ITEMS)`.
- No Application or Domain production module imports `ui.navigation`.

### 3.5 Snapshot codec placement

The application-level `DiagnosticsSnapshot` codec remains in `application/workbench_services.py`. Infrastructure receives only primitive or Qt-free DTO/Protocol data (`result_json: str | None`), never a snapshot, repository, service or UI object.

---

## 4. Production composition and startup

### 4.1 Production sequence

1. `app.run()` invokes `build_production_workbench_services()` **before** `QApplication` creation.
2. `WorkbenchServices` validates the path, opens the single GUI-thread connection, applies pragmas, checks integrity, checks `user_version`, migrates, verifies inventory, recovers interrupted runs, hydrates newest 50 Job rows, loads Settings strictly, and writes `application.started`.
3. Any storage-bootstrap failure maps to one of exactly eight A1 codes; `run()` writes one fixed stderr line and returns `1`. No `QApplication` and no window are created.
4. On success, `create_application()` constructs the `QApplication`; `create_main_window(services=services)` builds the window and controller.
5. If `QApplication` or MainWindow construction fails **after** storage services succeeded, the failure is classified separately as `APP_UI_INITIALIZATION_FAILED` (non-storage), services are closed best-effort, and `run()` returns `1` without showing a window.
6. No production path falls back to memory-only mode.
7. `create_main_window(parent=None, *, services=None)` remains an explicit seam: `services=None` yields memory-only construction only for isolated tests/embedding.
8. `app.run()` always passes a real `WorkbenchServices`; its default `services_factory` is the production factory.
9. Direct `WorkbenchMainWindow()` / `JobController()` construction remains permissible for existing isolated tests and must not show a persistence badge.

### 4.2 Exactly eight A1 storage-bootstrap codes

| Code | Phase | Fixed stderr suffix |
|---|---|---|
| `STARTUP_STORAGE_PATH_INVALID` | Path resolution | `The local storage location is not available.` |
| `STARTUP_DATABASE_OPEN_FAILED` | Connection open | `The local database could not be opened.` |
| `STARTUP_PRAGMA_VERIFICATION_FAILED` | Pragmas | `The local database configuration could not be verified.` |
| `STARTUP_SCHEMA_INTEGRITY_FAILED` | Integrity, inventory, hydration decode, Settings decode | `The local database integrity check failed.` |
| `STARTUP_SCHEMA_VERSION_UNSUPPORTED` | `user_version > 1` | `The local database schema is newer than this application supports.` |
| `STARTUP_SCHEMA_MIGRATION_FAILED` | Migration | `The local database migration failed.` |
| `STARTUP_RECOVERY_FAILED` | Recovery | `Interrupted run recovery failed.` |
| `STARTUP_APPLICATION_EVENT_FAILED` | `application.started` | `The startup audit event could not be saved.` |

Rules:

1. The set is defined once as an immutable tuple; `len(...) == 8` is asserted.
2. The same eight names appear in the A1 table, startup mapping, WorkbenchServices tests, failure matrix and stderr formatting.
3. `STARTUP_STORAGE_UNEXPECTED_FAILURE` is removed and must not appear anywhere.
4. Every failure inside WorkbenchServices startup is classified at its actual phase boundary and mapped to the corresponding existing A1 code.
5. Raw exception messages, paths and SQLite text are never exposed.
6. UI initialization failures are never misclassified as database corruption.

### 4.3 Separate non-storage application-initialization code

| Code | Ownership | When used | Counted in A1 eight? |
|---|---|---|---|
| `APP_UI_INITIALIZATION_FAILED` | Application/UI composition, after successful WorkbenchServices startup | `QApplication`/MainWindow construction failure | **No** |

Fixed stderr: `QUANTFORGE Workbench startup failed [APP_UI_INITIALIZATION_FAILED]: The application window could not be initialized.` Exit `1`; no window. A test asserts this code is not a member of the A1 storage-bootstrap tuple.

### 4.4 Storage status vocabulary

`StorageStatus`: `AVAILABLE`, `DEGRADED`, `UNAVAILABLE`. Storage-only; M02 `HealthStatus` is never reused, imported or altered.

---

## 5. SQLite schema v1

### 5.1 Database path and connection

- `%LOCALAPPDATA%\QUANTFORGE\Workbench\workbench.sqlite3`.
- Absolute, outside the Git worktree, not inside any package/repository directory.
- Standard-library `sqlite3` only; `check_same_thread=True`; one GUI/application-thread connection.
- `foreign_keys=ON`, `journal_mode=WAL`, `synchronous=FULL`, `busy_timeout=5000`; each read back and verified.
- `PRAGMA user_version` is the schema marker.
- No new dependency, schema version, table, index, trigger or optional JSON SQL function.

### 5.2 `job_runs`

| Column | Type | Null | Constraint |
|---|---|---|---|
| `run_id` | TEXT | PK | canonical lowercase UUID; ASCII byte-length guard |
| `job_id` | TEXT | NOT NULL | 1–128 chars, `[A-Za-z_][A-Za-z0-9_.]*`; ASCII byte-length guard |
| `job_version` | TEXT | NOT NULL | 1–32 chars, `[0-9A-Za-z._-]`; ASCII byte-length guard |
| `state` | TEXT | NOT NULL | six M03 states |
| `created_at_utc` | TEXT | NOT NULL | canonical UTC; ASCII byte-length guard |
| `started_at_utc` | TEXT | NULL | canonical UTC; ASCII byte-length guard |
| `finished_at_utc` | TEXT | NULL | canonical UTC; ASCII byte-length guard |
| `duration_seconds` | REAL | NULL | `>= 0.0` when present |
| `result_json` | TEXT | NULL | versioned typed JSON |
| `summary` | TEXT | NOT NULL | 1–512 chars; no byte-equality guard (see §5.6) |
| `error_detail` | TEXT | NOT NULL default `''` | empty or safe ASCII identifier 1–256 |

**Corrected `error_detail` CHECK (Correction A):**

```sql
CHECK (
  error_detail = ''
  OR (
    length(error_detail) BETWEEN 1 AND 256
    AND length(CAST(error_detail AS BLOB)) = length(error_detail)
    AND error_detail GLOB '[A-Za-z_]*'
    AND error_detail NOT GLOB '*[^A-Za-z0-9_]*'
  )
)
```

**State-shape CHECK:**

```sql
CHECK (
  (state = 'PREPARED'
     AND started_at_utc IS NULL AND finished_at_utc IS NULL
     AND duration_seconds IS NULL AND result_json IS NULL
     AND error_detail = '')
  OR (state = 'RUNNING'
     AND started_at_utc IS NOT NULL AND finished_at_utc IS NULL
     AND duration_seconds IS NULL AND result_json IS NULL
     AND error_detail = '')
  OR (state = 'PASSED'
     AND started_at_utc IS NOT NULL AND finished_at_utc IS NOT NULL
     AND duration_seconds IS NOT NULL AND result_json IS NOT NULL
     AND error_detail = '')
  OR (state = 'FAILED'
     AND started_at_utc IS NOT NULL AND finished_at_utc IS NOT NULL
     AND duration_seconds IS NOT NULL AND result_json IS NULL
     AND error_detail <> '')
  OR (state = 'BLOCKED'
     AND started_at_utc IS NULL AND finished_at_utc IS NOT NULL
     AND duration_seconds IS NULL AND result_json IS NULL
     AND error_detail = '')
  OR (state = 'INDETERMINATE'
     AND finished_at_utc IS NOT NULL AND result_json IS NULL
     AND error_detail = ''
     AND (started_at_utc IS NOT NULL OR duration_seconds IS NULL))
)
```

No wall-clock ordering constraint exists between `created_at_utc`, `started_at_utc` and `finished_at_utc`.

### 5.3 `settings`

| Column | Type | Null | Constraint |
|---|---|---|---|
| `key` | TEXT | PK | exactly one of five approved keys |
| `value_json` | TEXT | NOT NULL | canonical JSON of the typed value; 1–4096 chars |
| `value_version` | INTEGER | NOT NULL | `typeof(value_version) = 'integer' AND value_version >= 1` |
| `updated_at_utc` | TEXT | NOT NULL | canonical UTC; ASCII byte-length guard |

No rows are inserted by migration. Defaults live in code. See §6.

### 5.4 `audit_events`

| Column | Type | Null | Constraint |
|---|---|---|---|
| `event_id` | TEXT | PK | canonical lowercase UUID; ASCII byte-length guard |
| `occurred_at_utc` | TEXT | NOT NULL | canonical UTC; ASCII byte-length guard |
| `event_type` | TEXT | NOT NULL | exactly eight fixed types |
| `entity_type` | TEXT | NOT NULL | `application`, `job_run`, `settings` |
| `entity_id` | TEXT | NOT NULL | cross-field rule below |
| `payload_schema_version` | INTEGER | NOT NULL | strict application check; storage `typeof(...) = 'integer' AND >= 1` |
| `payload_json` | TEXT | NOT NULL | canonical ASCII JSON object; 1–8192 chars |

Cross-field `entity_id`:
- `application.started` / `application.closed` → `entity_type='application' AND entity_id='workbench'`.
- `settings.changed` → `entity_type='settings' AND entity_id IN (five keys)`.
- Five `job_*` types → `entity_type='job_run'` and canonical lowercase UUID shape, not length 36 alone.

### 5.5 Object inventory — exact

**Tables (3):** `job_runs`, `settings`, `audit_events`.

**Named indexes (3):**
1. `idx_job_runs_created_at` on `job_runs(created_at_utc DESC, run_id)`
2. `idx_job_runs_state` on `job_runs(state)`
3. `idx_audit_events_occurred_at` on `audit_events(occurred_at_utc DESC, event_id DESC)`

**SQLite-generated PK autoindexes (3):** `sqlite_autoindex_job_runs_1`, `sqlite_autoindex_settings_1`, `sqlite_autoindex_audit_events_1`.

**Triggers (4):**
1. `trg_job_runs_update_guard` — identity immutability, terminal finality, legal edges.
2. `trg_job_runs_no_delete` — no Job deletion.
3. `trg_audit_events_no_update` — append-only.
4. `trg_audit_events_no_delete` — append-only.

**Schema marker:** `PRAGMA user_version = 1`.

Inventory tests use exact equality, filtering only `sqlite_%` internals and asserting the three expected autoindexes separately.

### 5.6 ASCII byte-length guard scope

`length(CAST(value AS BLOB)) = length(value)` is applied only to columns whose approved alphabet is ASCII-only:
`run_id`, `job_id`, `job_version`, `created_at_utc`, `started_at_utc`, `finished_at_utc`, `error_detail`, `event_id`, `occurred_at_utc`, `entity_id`, `updated_at_utc`.

**`summary` is deliberately exempt.** Verified M03 `passed_result_summary` includes an em dash (`—`), which is multi-byte in UTF-8. A byte-length equality on `summary` would reject a valid M03 record. `summary` remains constrained by length only. JSON columns rely on canonical ASCII JSON encoding plus Python validation.

---

## 6. SQLite INTEGER affinity and strict version validation

### 6.1 The affinity limitation

The `value_version` column has INTEGER affinity. SQLite may losslessly convert inputs such as `1.0` or `'1'` to integer `1` **before** evaluating `typeof(value_version)`. Therefore:

```sql
value_version INTEGER NOT NULL
CHECK (typeof(value_version) = 'integer' AND value_version >= 1)
```

is a **persisted-storage invariant**, not an input-representation validator. It does not reject every textual or REAL input representation.

### 6.2 Application/repository boundary rule

Before any SQL or transaction:

```python
type(value_version) is int
```

Reject: `True`, `False`, `1.0`, `"1"`, `None`, `0`, negative values and any unsupported version. Do not rely on SQLite affinity to validate the original Python input type.

The same rule applies to `payload_schema_version`.

### 6.3 Layer responsibility summary

| Layer | Responsibility | Failure behaviour |
|---|---|---|
| Domain/Application DTO `__post_init__` and service validation | `type(x) is int`, `x >= 1`, `x == supported_version` | Raise typed validation error before repository call |
| Repository `upsert`/`append` | Re-check strict integer before executing SQL | Raise `PayloadValidationError`; zero SQL executed |
| SQLite CHECK | Persisted values have `typeof='integer'` and are positive | Abort transaction |
| Tests | Application layer proves zero SQL for invalid Python types; SQL layer proves persisted `typeof` and positivity, and documents affinity normalization | Two separate test groups |

Do not write a SQL test claiming the INTEGER-affinity column rejects `1.0` or `'1'`; it normalizes them.

---

## 7. Settings defaults and no-seeding policy

### 7.1 Policy

1. Fresh schema migration creates the `settings` table and **inserts no rows**.
2. Defaults remain defined in application/domain code.
3. A genuinely absent key returns its approved code-defined default.
4. Reading a missing key opens no write transaction and inserts no row.
5. An explicit Settings save inserts or updates the requested key and its `settings.changed` Audit event atomically.
6. A malformed, unsupported or invalid existing row is corrupt persisted data; it is never silently replaced by a default.
7. Migration generates no `settings.changed` events.
8. T1, startup composition, schema tests, Settings tests, failure matrix and AC traceability all reflect this policy.

### 7.2 Approved keys and defaults

| Key | Type | Default | Operator-editable |
|---|---|---|---|
| `ui.remember_last_page` | boolean | `false` | yes |
| `ui.last_selected_nav_id` | enum of fixed ten IDs | `dashboard` | no |
| `ui.restore_window_size` | boolean | `false` | yes |
| `ui.window_width` | integer 1024–3840 | `1280` | no |
| `ui.window_height` | integer 640–2160 | `800` | no |

### 7.3 A2 decision table

| Situation | Read behaviour | Write behaviour | Gate |
|---|---|---|---|
| Key row absent | Code default; no auto-insert | Next explicit save may insert | AVAILABLE |
| Malformed JSON | Typed decode error; no default substitution | No write; no overwrite | Startup: UNAVAILABLE; runtime: DEGRADED |
| Unsupported/non-integer version | Typed decode error | No write; no overwrite | Same |
| Wrong JSON type | Typed decode error | No write; no overwrite | Same |
| Out-of-range / invalid enum | Typed decode error | No write; no overwrite | Same |
| Invalid operator input | n/a | Pre-SQL rejection; no transaction; no audit | AVAILABLE |

`value_json` stores only the typed value; `value_version` is the explicit integer row-level encoding version. This preserves the Mission’s versioned-JSON contract without a duplicate wrapper object.

---

## 8. Six M03 states and legal transitions

| From | Allowed to | Persistence operation |
|---|---|---|
| `PREPARED` | `RUNNING`, `INDETERMINATE` | INSERT on entry; UPDATE thereafter |
| `RUNNING` | `PASSED`, `FAILED`, `INDETERMINATE` | UPDATE |
| `PASSED` | — | terminal, final |
| `FAILED` | — | terminal, final |
| `BLOCKED` | — | INSERT-only; never a transition target |
| `INDETERMINATE` | — | terminal, final |

### 8.1 Exactly four `job.finished` pairs

| Pair | Allowed | Duration key | Error key |
|---|---|---|---|
| `PREPARED → INDETERMINATE` | yes | absent | absent |
| `RUNNING → PASSED` | yes | present, real `>= 0` | absent |
| `RUNNING → FAILED` | yes | present, real `>= 0` | present, safe identifier |
| `RUNNING → INDETERMINATE` | yes | present, real `>= 0` | absent |

Explicitly rejected: `PREPARED → PASSED`, `PREPARED → FAILED`, any other combination, and any terminal rewrite. `job.started` is restricted to `PREPARED → RUNNING`. `job.recovered_indeterminate` remains distinct from `job.finished`.

### 8.2 Actual INDETERMINATE shapes

| Actual M03 path | `started_at_utc` | `duration_seconds` | Accepted |
|---|---|---|---|
| PREPARED failure | NULL | NULL | yes |
| PREPARED unexpected success/failure | non-NULL | NULL | yes |
| RUNNING interrupted recovery | non-NULL | NULL | yes |
| RUNNING unexpected thread termination | non-NULL | real `>= 0` | yes |
| Impossible `started NULL / duration non-NULL` | NULL | non-NULL | rejected |

Required CHECK clause: `started_at_utc IS NOT NULL OR duration_seconds IS NULL`.

---

## 9. Complete worker launch and failure state machine

### 9.1 Existing M03 facts preserved

- `JobController` owns the single active identity and strong references.
- One worker `QObject` moved to one `QThread`.
- Typed signals carry the run identity.
- `thread.finished` drives real cleanup.
- `QThread.terminate()` is never used.
- The MainWindow active-run close guard is unchanged.
- Workers receive no DB, service, repository or UI reference.

### 9.2 Launch ordering

1. Resolve definition and active-run guard.
2. Build PREPARED record.
3. Commit T4 (`job_runs` INSERT + `job.prepared`) atomically.
4. On T4 failure: return `None`; no history row, no active id, no worker, no collector; storage `DEGRADED`; emit fixed rejection.
5. On T4 success: append history (`SAVED`), set `_active_run_id`, then attempt launch.
6. `_active_run_id` is set before launch to preserve the one-worker guard and close guard against reentrancy.

### 9.3 Failure stages

| Stage | Failure | Classification | State action | Persistence | Active guard | Cleanup |
|---|---|---|---|---|---|---|
| 1 | Worker construction raises | Known not started | `PREPARED → INDETERMINATE` | T10 | Clear after T10 attempt | Delete partial refs |
| 2 | QThread construction raises | Known not started | `PREPARED → INDETERMINATE` | T10 | Clear after T10 attempt | Delete worker |
| 3 | `moveToThread()` raises | Known not started (worker not running) | `PREPARED → INDETERMINATE` | T10 | Clear after T10 attempt | Delete worker/thread |
| 4 | Signal wiring raises | Known not started | `PREPARED → INDETERMINATE` | T10 | Clear after T10 attempt | Disconnect/delete |
| 5a | `thread.start()` raises; `isRunning()` is `False` | Known not started | `PREPARED → INDETERMINATE` | T10 | Clear after T10 attempt | Delete thread |
| 5b | `thread.start()` raises; `isRunning()` is `True` | Uncertain / may be running | Keep `PREPARED` until evidence | None yet | **Keep** | Keep refs; signals/`finished` resolve |
| 5c | `thread.start()` raises; state query itself fails | Uncertain | Keep active; bounded re-check | None yet | **Keep** | Keep refs; `QTimer` re-check |
| 5d | `thread.start()` returns normally | Started | Wait for `started`/`finished` | T5 on `started`; T6 on terminal | Keep | Existing cleanup |
| 6 | Bounded post-start check sees not running and still `PREPARED` | Known not started | `PREPARED → INDETERMINATE` | T10 | Clear after T10 attempt | Delete thread |
| 7 | T10 persistence fails | Storage failure | In-memory INDETERMINATE `NOT_SAVED` | None | Clear only if not running | Safe cleanup; `DEGRADED` |

### 9.4 Post-start verification

After `thread.start()` returns, schedule bounded checks (`QTimer.singleShot(0, ...)` and one re-check at 250 ms):

- If the run is no longer `PREPARED`, do nothing.
- If the same thread is running, do nothing; signals and `finished` handle it.
- If the thread is not running and the run is still `PREPARED`, treat as known not started and execute T10.
- If the state query raises, keep the active guard, emit the uncertain message, and never launch a second worker.

No infinite polling. The conservative retained guard is intentional: safety takes precedence over clearing an active identity while a worker may still run.

### 9.5 Invariants

- PREPARED is durably committed before any launch attempt.
- No collector execution when the worker definitely did not start.
- A known pre-launch failure uses the legal `PREPARED → INDETERMINATE` transition.
- State update and matching Audit event are atomic (T10).
- Never fabricate RUNNING, PASSED or FAILED.
- Never automatically retry or relaunch.
- Never clear the active guard while a worker may still be running.
- If thread-start outcome is uncertain, do not claim execution definitely did not occur.
- If T10 fails: truthful in-memory INDETERMINATE, `NOT_SAVED`, `DEGRADED`, safe cleanup.
- No leaked active identity, worker or thread reference after a known failure.
- No concurrent second worker.

### 9.6 UI surfacing

`JobController` gains a Qt signal `start_failed = Signal(str)` carrying one of:

| Code | Page message |
|---|---|
| `prepared_not_saved` | `START_REJECTED_MESSAGE` |
| `worker_not_started` | `WORKER_START_FAILED_MESSAGE` |
| `worker_start_uncertain` | `WORKER_START_UNCERTAIN_MESSAGE` |

The allowed Job Center handler connects to this signal and shows the message in an inline label (`job_start_notice`). It also consumes the `start_run()` return value; `None` means PREPARED persistence failure. No new navigation entry, no new action button, and no change to memory-only rendering.

---

## 10. Atomic transaction sequences

| ID | Sequence | Failure outcome |
|---|---|---|
| T1 | `BEGIN IMMEDIATE`; schema v1 DDL; `PRAGMA user_version=1`; **no Settings inserts**; `COMMIT` | Rollback; `STARTUP_SCHEMA_MIGRATION_FAILED`; exit 1 |
| T2 | `BEGIN IMMEDIATE`; guarded UPDATE of each PREPARED/RUNNING row to INDETERMINATE; INSERT one recovery event per row; `COMMIT` | Rollback; `STARTUP_RECOVERY_FAILED`; exit 1 |
| T3 | `BEGIN IMMEDIATE`; INSERT `application.started`; `COMMIT` | Rollback; `STARTUP_APPLICATION_EVENT_FAILED`; exit 1 |
| T4 | `BEGIN IMMEDIATE`; INSERT PREPARED `job_runs`; INSERT `job.prepared`; `COMMIT` | Rollback; return `None`; no history/active/worker; `DEGRADED` |
| T5 | `BEGIN IMMEDIATE`; UPDATE PREPARED→RUNNING with `WHERE run_id=? AND state='PREPARED'`; require rowcount 1; INSERT `job.started`; `COMMIT` | Rollback; truthful RUNNING `NOT_SAVED`; `DEGRADED` |
| T6 | `BEGIN IMMEDIATE`; UPDATE from exact prior state; require rowcount 1; INSERT `job.finished`; `COMMIT` | Rollback; truthful terminal `NOT_SAVED`; `DEGRADED` |
| T7 | `BEGIN IMMEDIATE`; INSERT BLOCKED `job_runs`; INSERT `job.blocked`; `COMMIT` | Rollback; truthful BLOCKED `NOT_SAVED`; `DEGRADED` |
| T8 | `BEGIN IMMEDIATE`; UPSERT one or more Settings rows; INSERT one `settings.changed` per changed key; `COMMIT` | Rollback; previous values retained; `DEGRADED` |
| T9 | `BEGIN IMMEDIATE`; INSERT `application.closed`; `COMMIT` | Rollback; no retry; warning; normal close |
| T10 | `BEGIN IMMEDIATE`; UPDATE `job_runs` `PREPARED → INDETERMINATE` with `WHERE run_id=? AND state='PREPARED'`; require rowcount 1; INSERT `job.finished` (`PREPARED → INDETERMINATE`); `COMMIT` | Rollback; in-memory INDETERMINATE `NOT_SAVED`; `DEGRADED`; safe cleanup |

Common rules: parameterized data SQL; fixed literal DDL; one `BEGIN IMMEDIATE`; rowcount checks; no retry after `DEGRADED`; no false success.

### 10.1 PREPARED ordering

T4 commits before `_active_run_id` is set and before any worker/thread construction. A T4 failure produces no history row, no active identity and no collector call.

---

## 11. Storage gate transition table

| Trigger | Gate before → after | Application window | Subsequent writes | Notes |
|---|---|---|---|---|
| Invalid operator input before SQL | AVAILABLE → AVAILABLE | Open | Allowed | Fixed field message |
| Invalid generated value before SQL (e.g., size outside range) | AVAILABLE → AVAILABLE | Open | Allowed | No write, no audit |
| Internal serialization/validation failure | AVAILABLE → DEGRADED | Open | Disabled | Case B |
| SQLite commit failure | AVAILABLE → DEGRADED | Open | Disabled | Rollback |
| Corrupt Settings at startup | AVAILABLE → UNAVAILABLE | **No window** | Disabled | Exit 1 |
| Corrupt Job result at startup hydration | AVAILABLE → UNAVAILABLE | **No window** | Disabled | Exit 1 |
| Corrupt Audit payload at runtime viewer | AVAILABLE → DEGRADED | Open | Disabled | All-or-nothing read |
| Worker-start failure, T10 succeeds | AVAILABLE → AVAILABLE | Open | Allowed | Failure is not a storage failure |
| Worker-start failure, T10 fails | AVAILABLE → DEGRADED | Open | Disabled | Truthful INDETERMINATE `NOT_SAVED` |
| Close-time settings failure | AVAILABLE → DEGRADED | Closing | Disabled | No `application.closed`; close proceeds |
| `DEGRADED` later in same session | DEGRADED → DEGRADED | Open | Disabled | No silent upgrade |
| `UNAVAILABLE` | Terminal | No window | Disabled | Process exits |

No silent memory-only fallback exists.

---

## 12. Corrupt Settings, Job result and Audit behaviour

| Data | Discovery | Behaviour | Gate |
|---|---|---|---|
| Settings JSON | Startup load | Fail closed; fixed stderr; exit 1; no window; no repair; no default substitution | UNAVAILABLE |
| Settings version/type/range | Startup load | Same | UNAVAILABLE |
| Job result JSON | Startup hydration | Fail closed; fixed stderr; exit 1; no window; no overwrite | UNAVAILABLE |
| Audit payload | Runtime viewer | All-or-nothing strict read; no omission; no partial list; no repair; no rewrite; app remains open; no retry | DEGRADED |

Audit read rules:
- Query `ORDER BY occurred_at_utc DESC, event_id DESC LIMIT 200`.
- Validate every selected row.
- Any malformed JSON, wrong key set, wrong type, unsupported version or invalid identifier fails the whole read.
- No untrusted payload is rendered.
- Valid stored events remain untouched; audit immutability is preserved.
- The newest-200 requirement remains unchanged.

No repair utility, backup/restore, purge or rewrite exists in M04.

---

## 13. Exact operator message literals

All messages are fixed ASCII-safe text. No message claims a failed write was saved.

| Constant | Exact literal |
|---|---|
| `PERSISTENT_NOTICE_TEXT` | `History for completed jobs is stored locally on this computer and is restored when the application restarts.` |
| `STORAGE_DEGRADED_WARNING` | `Storage is degraded: new changes cannot be saved in this session. Existing saved data is unchanged.` |
| `STORAGE_UNAVAILABLE_WARNING` | `Storage is unavailable: no data can be read or saved.` |
| `START_REJECTED_MESSAGE` | `Start rejected: the run could not be saved, so the diagnostics task was not started.` |
| `WORKER_START_FAILED_MESSAGE` | `The diagnostics task did not start. The run is marked indeterminate and was not executed.` |
| `WORKER_START_UNCERTAIN_MESSAGE` | `The diagnostics task start outcome is uncertain. No second run may start until the worker reports.` |
| `SETTINGS_SAVE_FAILED_MESSAGE` | `Settings were not saved. The previously saved value is still active.` |
| `AUDIT_VIEWER_FAILED_MESSAGE` | `The audit log could not be read safely. No events are displayed.` |
| `CLOSE_STORAGE_WARNING` | `Some changes could not be saved. The application will close now.` |
| A1 storage stderr | `QUANTFORGE Workbench startup failed [<A1_CODE>]: <fixed suffix from §4.2>.` |
| Non-storage UI stderr | `QUANTFORGE Workbench startup failed [APP_UI_INITIALIZATION_FAILED]: The application window could not be initialized.` |

Field-level examples:
- `Window width must be a whole number between 1024 and 3840.`
- `Window height must be a whole number between 640 and 2160.`
- `This setting accepts only the fixed approved value.`

`SESSION_NOTICE_TEXT` remains byte-for-byte unchanged in memory-only mode.

---

## 14. Full test plan with deterministic fault injection

All tests map to allowed paths P16–P20, P25 or P26.

### 14.1 Identifier and NUL validation

| Test | Path |
|---|---|
| 1-, 2-, 256-character identifiers accepted | P16/P18/P19 |
| 257-character identifier rejected | P16/P18/P19 |
| Slash, space, colon, dot, newline rejected | P16/P18/P19 |
| Unicode characters rejected (`Ä`, `Aβ`) | P16/P18/P19 |
| Embedded NUL rejected: `A\x00/B`, `A\x00`, `\x00A` | P16/P18/P19 |
| Full message, path, traceback rejected | P16/P18/P19 |
| Empty accepted only for permitted states | P18 |
| No truncation/prefix/coercion | P18/P19 |
| SQL CHECK and Python validator agree for allowed values | P16/P18/P19 |
| Same contract for `error_class` | P19 |

### 14.2 Version validation — two layers

**Application/repository boundary (P17, P19):**
- `True`, `False`, `1.0`, `"1"`, `None`, `0`, negative and unsupported versions raise before SQL.
- Injected repository/connection spy records zero `execute` calls.

**SQLite storage constraint (P16):**
- Insert integer `1` → stored `typeof='integer'`, value `1`.
- Insert `1.0` and `'1'` → documented affinity normalization to integer `1`; assert persisted `typeof='integer'`; do not claim rejection.
- Insert `1.5`, `'x'`, `0`, `-1` → CHECK aborts.
- Same tests for `payload_schema_version`.

### 14.3 Schema, settings and no-seeding

- Exact table/index/trigger/autoindex inventory equality.
- Fresh migration: `SELECT COUNT(*) FROM settings` equals `0`.
- No `settings.changed` event at migration/startup.
- All five keys return code defaults when absent.
- Missing key read opens no write transaction.
- Explicit save inserts/updates one key + one event atomically.
- Save/reload across restart persists.
- Malformed/unsupported/invalid existing row fails closed; no default substitution.
- Version boundary tests per §14.2.

### 14.4 Jobs, transitions and recovery

- All six states round-trip; DiagnosticsSnapshot codec round-trip.
- Four `job.finished` pairs accepted; all others rejected.
- PREPARED failure: collector calls 0, no history, no active id, `DEGRADED`.
- Injected audit failure: rollback; no false terminal persistence.
- More than 50 runs: DB retains all; controller/UI holds newest 50.
- Recovery fixture: PREPARED/RUNNING → INDETERMINATE; no fabricated duration/result; recovery events.
- Unexpected worker termination: INDETERMINATE, never PASSED.
- INDETERMINATE positive/negative shapes per §8.2.
- No wall-clock ordering CHECK.

### 14.5 Worker launch fault injection (P25)

Deterministic seams on `JobController`:
`worker_factory`, `thread_factory`; production defaults are the real classes.

| Test | Expected |
|---|---|
| Worker factory raises | T10; collector calls 0; no active id; refs cleared |
| QThread factory raises | Same |
| `moveToThread` raises | Same |
| Signal wiring raises | Same |
| `thread.start()` raises, `isRunning()` false | Same |
| `thread.start()` raises, `isRunning()` true | Active retained; no second worker; `finished`/signals resolve |
| `thread.start()` raises, state query raises | Active retained; uncertain message; bounded re-check; no second worker |
| `thread.start()` returns, post-start check sees not running | T10 |
| T10 persistence raises | In-memory INDETERMINATE `NOT_SAVED`; `DEGRADED`; safe cleanup |
| Second start after known failure | Exactly one active worker at a time |
| Ref leak check | `_active_run_id`, `_thread`, `_worker` cleared after known failure |
| Collector count | Zero whenever definitely not started |

### 14.6 Composition, boundaries and UI

- `app.run()` constructs services before `QApplication`; failing factory returns nonzero with no window.
- Production default factory is persistent; no memory-only fallback.
- UI init failure after services success returns `APP_UI_INITIALIZATION_FAILED`; asserts it is not in the A1 eight.
- A1 tuple length equals 8 and contains exactly the eight names.
- AST boundaries scoped to new persistence modules; `job_registry.py` documented exclusion.
- No Domain/Application import of `ui.navigation`.
- Fixed ten-ID tuple equals `NAV_ITEMS` order.
- Memory-only default shows `SESSION_NOTICE_TEXT`.
- Controller failure signal drives inline messages; no new nav/button.
- Close guard unchanged; close-time failure warns and closes.
- Menus: `Workbench → Settings`, `Tools → Event/Audit Log`.

### 14.7 Windows GUI

AC-020 requires real Windows 10 x64 execution: launch, Settings save, explicit Run diagnostics, normal close, relaunch, restored record, DB path check, ten nav entries, seven capability statuses, M02 health unchanged. **NOT EXECUTED.**

---

## 15. Exact 22-AC traceability matrix

All statuses are PLANNED / NOT EXECUTED. No AC is PASS or ACCEPTED.

| ID | Acceptance criterion (unchanged) | Implementation (P-IDs) | Planned tests / evidence | Status |
|---|---|---|---|---|
| AC-001 | The production database is created only at the approved local application-data path, outside the repository. | P04, P08, P21 | Path validation; negative worktree check; Windows path report | PLANNED / NOT EXECUTED |
| AC-002 | SQLite uses the pinned stdlib implementation and required connection pragmas; all DB calls remain on the GUI/application thread. | P02, P08, P10–P12, P22 | Pragma read-back; thread identity; dependency inventory | PLANNED / NOT EXECUTED |
| AC-003 | Schema version 1 is applied transactionally and future/unknown schema versions fail closed. | P08, P09, P04 | Fresh DB; repeated startup; injected migration failure; newer `user_version` | PLANNED / NOT EXECUTED |
| AC-004 | The three tables, indexes, constraints and migration marker match the approved schema contract. | P09, P16 | Exact inventory equality; negative constraint tests; NUL tests | PLANNED / NOT EXECUTED |
| AC-005 | Settings accept only the fixed keys and typed/ranged values; invalid keys, types and values are rejected. | P06, P03, P11, P14, P17 | Per-key tests; strict integer boundary; bool-vs-int; SQL affinity documentation | PLANNED / NOT EXECUTED |
| AC-006 | Settings changes and corresponding audit events commit atomically and survive restart. | P03, P04, P09, P11, P17 | No-seed test; explicit save creates row + event; reload; injected rollback | PLANNED / NOT EXECUTED |
| AC-007 | The Settings dialog provides working last-page and window-size preferences without expanding navigation. | P06, P14, P23, P26 | Ten-entry parity; Windows GUI evidence | PLANNED / NOT EXECUTED |
| AC-008 | Every actual Job run is persisted with a unique ID, fixed job/version identity, state, aware timestamps, duration where valid and safe result/error data. | P02, P05, P06, P10, P18, P22 | Six-state round-trip; snapshot codec | PLANNED / NOT EXECUTED |
| AC-009 | Job state changes preserve the exact M03 transition matrix and terminal-state finality. | P09, P10, P18, P22 | Transition matrix; trigger negatives | PLANNED / NOT EXECUTED |
| AC-010 | The PREPARED record is committed before a worker starts; an initial persistence failure prevents execution. | P10, P18, P22, P25 | Fault injection; collector count 0; worker launch failures | PLANNED / NOT EXECUTED |
| AC-011 | A Job state transition and its audit event are one atomic transaction. | P02, P04, P10, P12, P18 | Injected audit failure; rollback; T10 atomicity | PLANNED / NOT EXECUTED |
| AC-012 | All Job rows remain stored while the UI/controller displays no more than the latest 50 rows. | P10, P18, P22 | >50-run test; older rows remain; no delete | PLANNED / NOT EXECUTED |
| AC-013 | On startup, stale PREPARED/RUNNING rows become INDETERMINATE with no fabricated result/duration and a recovery event. | P04, P09, P10, P18 | Interrupted-process fixture; restart recovery | PLANNED / NOT EXECUTED |
| AC-014 | The Event/Audit Log records only fixed, allowlisted event types/payloads and uses UTC-aware timestamps. | P05, P06, P12, P19 | Eight payload schemas; negative key tests; strict `payload_schema_version` | PLANNED / NOT EXECUTED |
| AC-015 | Audit rows reject UPDATE/DELETE through the application database contract. | P09, P19 | Trigger tests; documented local-admin limitation | PLANNED / NOT EXECUTED |
| AC-016 | The read-only Event/Audit viewer shows the newest 200 events and cannot edit, delete or export them. | P12, P15, P19, P23, P26 | UI test; Windows screenshot/manual inspection | PLANNED / NOT EXECUTED |
| AC-017 | Database operations never run in the Qt worker thread; workers receive no database/service/UI references. | P02, P10, P22, P25 | Thread identity; worker isolation; source review | PLANNED / NOT EXECUTED |
| AC-018 | Startup, Job persistence and settings-write failures are visible and fail closed; there is no silent memory-only fallback. | P04, P14, P15, P21–P25 | Fault injection; worker failure visibility; manual failure observation | PLANNED / NOT EXECUTED |
| AC-019 | M01/M02/M03 behavior and the existing 205-test suite remain regression-clean; no diagnostic semantics or capability status is silently changed. | All P-IDs | Full unittest report with exact count/exit; baseline comparison | PLANNED / NOT EXECUTED |
| AC-020 | The application remains runnable on the declared Windows/Python/PySide6 baseline and persists a Job across application restart. | P04, P21, P23, P24 | Windows 10 x64 GUI launch, run, close, restart, restored record | PLANNED / NOT EXECUTED |
| AC-021 | No new runtime dependency, network/process execution, secret collection, repository write or trading capability is introduced. | All P-IDs | Dependency diff; secret scan; negative source scan; path inventory | PLANNED / NOT EXECUTED |
| AC-022 | Storage status remains separate from M02 Runtime Health and no full Capability Domain is marked implemented. | P04, P06, P23, P24 | UI assertions; capability-registry diff review | PLANNED / NOT EXECUTED |

---

## 16. Exact 26-path matrix — 20 CREATE + 6 MODIFY

### 16.1 CREATE — 20 paths

| ID | Exact repository-relative path | Responsibilities and public API | Dependencies | ACs | Tests | Invariants |
|---|---|---|---|---|---|---|
| P01 | `src/quantforge_workbench/application/__init__.py` | Package marker; no I/O; safe exports only | stdlib | AC-021 | P20 | No import-time DB/file/GUI effect |
| P02 | `src/quantforge_workbench/application/ports.py` | `JobRunRow`, `SettingsRow`, `AuditEventRow`; `StorageStatus`; repository/unit-of-work protocols; typed errors; strict integer validation in DTOs | stdlib; Qt-free domain | AC-002, 005, 008, 011, 014, 017, 022 | P20, P18 | No sqlite3/Qt/UI/infrastructure imports |
| P03 | `src/quantforge_workbench/application/settings_service.py` | Defaults, strict encode/decode, pre-SQL validation, `type(value_version) is int`, save orchestration, `SaveOutcome` | P02, P06, stdlib `json`/`re` | AC-005, 006, 007, 018, 022 | P17 | Validate before transaction; no default substitution on invalid persisted data; no UI import |
| P04 | `src/quantforge_workbench/application/workbench_services.py` | `WorkbenchServices`; production factory; path/open/pragma/integrity/version/migrate/inventory/recover/hydrate/settings/start-event sequence; eight A1 codes; snapshot codec | P02, P03, P05, P06, P08–P12, `diagnostics.py` | AC-001, 002, 003, 008, 013, 014, 018, 020, 021 | P20 | One GUI-thread connection; no `ui.*`; no memory fallback; exactly eight A1 codes |
| P05 | `src/quantforge_workbench/domain/audit_events.py` | Eight event types, three entity types, exact payload builders, four-pair validation, canonical JSON, safe `error_class` validator, strict `payload_schema_version` | stdlib; `domain/job_models.py`; `domain/settings.py` | AC-009, 014 | P19 | Closed payloads; no free text; no Qt/UI/I/O |
| P06 | `src/quantforge_workbench/domain/settings.py` | Five keys/specs/defaults/validators; three structural nav IDs; seven derived capability IDs; fixed ten-ID tuple | stdlib; `domain/capability_registry.py` | AC-005, 007, 022 | P17, P20 | No UI import; exact ten IDs; Qt-free |
| P07 | `src/quantforge_workbench/infrastructure/__init__.py` | Package marker; no side effects | stdlib | AC-021 | P16 | No import-time open/file creation |
| P08 | `src/quantforge_workbench/infrastructure/sqlite_database.py` | `DatabaseConfig`; path validation; `check_same_thread=True`; pragma set/read-back; integrity; close | stdlib `sqlite3`/`os`/`pathlib` | AC-001, 002, 003, 021 | P16 | Qt-free; one connection; no import-time open |
| P09 | `src/quantforge_workbench/infrastructure/sqlite_migrations.py` | `SCHEMA_VERSION=1`; exact DDL; transactional bootstrap; `user_version`; inventory verification; **no Settings seed** | P08; stdlib | AC-003, 004 | P16 | Transactional; no downgrade/recreate; exact 3/3/4 inventory; no seeded rows |
| P10 | `src/quantforge_workbench/infrastructure/sqlite_job_run_repository.py` | Insert, guarded update, newest(limit), active candidates, recovery updates, T10 update; row mapping | P02, P08 | AC-008–013, 017 | P18 | Parameterized SQL; rowcount checks; no DELETE; `result_json` opaque |
| P11 | `src/quantforge_workbench/infrastructure/sqlite_settings_repository.py` | Strict read/read_all/upsert; strict integer version before SQL; no seeding | P02, P08 | AC-005, 006 | P17 | No JSON decode; no default substitution; no overwrite on read |
| P12 | `src/quantforge_workbench/infrastructure/sqlite_audit_repository.py` | Append; newest(200) ordered; strict `payload_schema_version`; no update/delete methods | P02, P08 | AC-014, 015, 016 | P19 | Append-only; deterministic ordering; no payload rendering |
| P13 | `src/quantforge_workbench/ui/dialogs/__init__.py` | Dialog package marker/safe exports | PySide6; UI | AC-007, 016 | P26 | No side effects |
| P14 | `src/quantforge_workbench/ui/dialogs/settings_dialog.py` | Two operator preferences; field-level validation; fixed failure message; no internal-key editing | P03, P06, P23 | AC-005, 006, 007, 018 | P17, P26 | Never claims failed save; no nav change |
| P15 | `src/quantforge_workbench/ui/dialogs/audit_log_dialog.py` | Read-only newest-200 table; all-or-nothing strict read; fixed failure warning; no edit/delete/export | P04, P12, P23 | AC-014, 016 | P19, P26 | Read-only; no untrusted payload rendering |
| P16 | `tests/workbench/test_sqlite_database.py` | Path/pragmas/migration/inventory/future version/foreign objects/rollback; NUL CHECK; affinity normalization documentation; no-seed assertion | unittest; temp dirs | AC-001–004, 008, 009, 014 | itself | Temp-only; never production DB |
| P17 | `tests/workbench/test_settings_service.py` | Settings positive/negative/boundary; A2; two-layer version tests; no-seed; atomicity; corrupt records | unittest | AC-005, 006, 007, 018 | itself | No production DB; zero-SQL spy for invalid versions |
| P18 | `tests/workbench/test_job_run_persistence.py` | Six states; round-trip; four pairs; PREPARED ordering; rollback; latest-50; recovery; INDETERMINATE shapes; NUL/identifier lengths | unittest | AC-008–013, 017 | itself | Collector count 0; no fabricated rows |
| P19 | `tests/workbench/test_audit_log.py` | Eight payloads; pair matrix; entity IDs; append-only triggers; newest 200; corrupt payload; `error_class` NUL/Unicode/length; strict `payload_schema_version` | unittest | AC-014, 015, 016 | itself | One corrupt event blocks whole read |
| P20 | `tests/workbench/test_workbench_services.py` | A1 set exactly eight; UI code excluded; production factory; no memory fallback; AST boundaries; ten-ID parity; corrupt startup; gate | unittest | AC-002, 018, 021, 022 | itself | No UI import from Domain/Application; no blanket domain no-Qt claim |

### 16.2 MODIFY — 6 paths

| ID | Exact repository-relative path | Responsibilities and public API | Dependencies | ACs | Tests | Invariants |
|---|---|---|---|---|---|---|
| P21 | `src/quantforge_workbench/app.py` | Production services factory; services before `QApplication`; eight-code failure return; separate UI init code; explicit `services` seam; retain factory API | P04, UI | AC-001, 018, 020 | P20, P26 | No window on startup failure; no silent memory-only production path |
| P22 | `src/quantforge_workbench/job_controller.py` | Optional persistence port; `worker_factory`/`thread_factory` seams; T4 before launch; T10 launch failure; `start_failed` signal; `SAVED`/`NOT_SAVED`; preserve worker/thread model | P02, P05, P06; PySide6; domain | AC-008–013, 017, 018 | P25 | No infrastructure import; worker receives no DB/service/UI; no auto-retry; active guard safety |
| P23 | `src/quantforge_workbench/ui/main_window.py` | `services` injection; Settings and Audit menus; storage warning; close-time warning; preserve close guard | P14, P15, P04, P22 | AC-007, 016, 018, 022 | P26 | Ten nav entries unchanged; close guard exact; no false saved claim |
| P24 | `src/quantforge_workbench/ui/pages/job_center_page.py` | Persistent vs session notice; persistence badge; `START_REJECTED_MESSAGE`; worker failure messages; `job_start_notice`; preserve memory-only text/objects | P22, P02 | AC-008, 018, 022 | P25, P26 | No badge without commit; `SESSION_NOTICE_TEXT` unchanged in memory-only mode |
| P25 | `tests/workbench/test_job_controller.py` | Persistence fakes; T4 ordering; T10 launch failures; worker/thread fault injection; active guard; cleanup; preserve M03 lifecycle tests | unittest | AC-008–013, 017, 018 | itself | Existing M03 assertions remain valid; no leaked refs |
| P26 | `tests/workbench/test_ui_smoke.py` | Menus/dialogs; close guard with services; memory-only default; ten nav entries; worker failure messages; storage warning | unittest; offscreen Qt | AC-007, 016, 018, 022 | itself | No new navigation entry; no unallowlisted test edit |

**Explicitly not modified:** `diagnostics.py`, `domain/job_models.py`, `domain/job_registry.py`, `domain/capability_registry.py`, `ui/navigation.py`, `tests/workbench/test_job_center_page.py`, `pyproject.toml`, or any other unallowlisted file.

---

## 17. Updated failure matrix

| Failure | Detection | Transaction | In-memory outcome | Storage | Operator | Process | Test |
|---|---|---|---|---|---|---|---|
| LOCALAPPDATA missing/unsafe | Path resolution | None | None | UNAVAILABLE | A1 path stderr | Exit 1 | P16/P20 |
| DB open/permission failure | `sqlite3` open | None | None | UNAVAILABLE | A1 open stderr | Exit 1 | P16 |
| DB corruption | Integrity/open classification | None | None | UNAVAILABLE | A1 integrity stderr | Exit 1 | P16 |
| PRAGMA mismatch | Read-back | None | None | UNAVAILABLE | A1 pragma stderr | Exit 1 | P16 |
| Future schema version | `user_version > 1` | None | None | UNAVAILABLE | A1 version stderr | Exit 1 | P16 |
| Foreign tables at version 0 | Inventory | Rollback/none | None | UNAVAILABLE | A1 integrity stderr | Exit 1 | P16 |
| Migration failure | Exception | Rollback | None | UNAVAILABLE | A1 migration stderr | Exit 1 | P16 |
| Inventory mismatch | Exact object check | Rollback/none | None | UNAVAILABLE | A1 integrity stderr | Exit 1 | P16 |
| Corrupt Settings JSON/type/version | Startup strict decode | None | None | UNAVAILABLE | A1 integrity stderr | Exit 1 | P17/P20 |
| `application.started` failure | Commit | Rollback | None | UNAVAILABLE | A1 app-event stderr | Exit 1 | P20 |
| Recovery failure | Guarded update/commit | Rollback | None | UNAVAILABLE | A1 recovery stderr | Exit 1 | P18 |
| UI init failure after services success | `QApplication`/window construction | None | None | Services closed | `APP_UI_INITIALIZATION_FAILED` | Exit 1 | P20/P26 |
| PREPARED commit failure | Commit | T4 rollback | No history row | DEGRADED | `START_REJECTED_MESSAGE` | Continues | P18/P25 |
| `job.started` failure | Commit | T5 rollback | RUNNING `NOT_SAVED` | DEGRADED | Warning | Continues | P18/P25 |
| BLOCKED write failure | Commit | T7 rollback | BLOCKED `NOT_SAVED` | DEGRADED | Warning | Continues | P18 |
| `job.finished` failure | Commit | T6 rollback | Terminal `NOT_SAVED` | DEGRADED | Warning | Continues | P18 |
| Settings/audit write failure | Commit | T8 rollback | Previous value retained | DEGRADED | `SETTINGS_SAVE_FAILED_MESSAGE` | Continues | P17 |
| Invalid/oversized `error_detail`/`error_class` | Pre-SQL regex/length | None | Truthful `NOT_SAVED` | DEGRADED | Warning | Continues | P18/P19 |
| Embedded NUL / Unicode identifier | Python regex; SQL byte guard | None/rollback | Unchanged | AVAILABLE or DEGRADED per source | Fixed message | Continues | P16/P18/P19 |
| Corrupt Job result | Startup hydration decode | None | None | UNAVAILABLE | A1 integrity stderr | Exit 1 | P18/P20 |
| Corrupt Audit payload | Runtime strict read | None | Valid rows untouched | DEGRADED | `AUDIT_VIEWER_FAILED_MESSAGE` | Continues | P19 |
| Process termination during PREPARED/RUNNING | Next startup query | T2 | Recovered INDETERMINATE | AVAILABLE | Normal | Continues | P18 |
| Worker construction failure | Factory exception | T10 | INDETERMINATE | AVAILABLE if T10 commits; DEGRADED if not | `WORKER_START_FAILED_MESSAGE` | Continues | P25 |
| QThread construction failure | Factory exception | T10 | INDETERMINATE | Same | Same | Continues | P25 |
| `moveToThread` failure | Exception | T10 | INDETERMINATE | Same | Same | Continues | P25 |
| Signal wiring failure | Exception | T10 | INDETERMINATE | Same | Same | Continues | P25 |
| `thread.start()` failure, not running | Exception + query | T10 | INDETERMINATE | Same | Same | Continues | P25 |
| `thread.start()` uncertain/running | Exception + query | None yet | PREPARED retained | Unchanged | `WORKER_START_UNCERTAIN_MESSAGE` | Continues | P25 |
| Post-start check sees not running | Bounded check | T10 | INDETERMINATE | Same | `WORKER_START_FAILED_MESSAGE` | Continues | P25 |
| T10 persistence failure | Commit | Rollback | INDETERMINATE `NOT_SAVED` | DEGRADED | Warning | Continues | P25 |
| Unexpected worker termination | `QThread.finished` | T6 or in-memory | INDETERMINATE | DEGRADED only on write failure | Normal/warning | Continues | P25 |
| Close-time settings failure | Commit | T8 rollback | Previous value retained | DEGRADED | `CLOSE_STORAGE_WARNING` | Closes | P25/P26 |
| Illegal Job transition | DB trigger/domain guard | Rollback | Unchanged | DEGRADED if runtime write | Warning | Continues | P18 |
| UPDATE/DELETE attempt | DB trigger | Rollback | Unchanged | DEGRADED if runtime | Warning | Continues | P19 |
| Invalid operator Settings input | Pre-SQL validator | None | Unchanged | AVAILABLE | Field message | Continues | P17 |

No generic ninth storage code appears.

---

## 18. Security and data minimization

- No network, subprocess, shell, scheduler, retry engine, cancellation or timeout added.
- No MT5/broker/account/order/signal/Demo/LIVE behaviour.
- No pickle, `eval`, dynamic import or arbitrary object serialization.
- No raw exception message, traceback, username, hostname, path, environment dump, credential or account identifier persisted.
- No secret or personal data in Settings or Audit.
- Parameterized data SQL only; fixed literal DDL only.
- Audit append-only is an application-level control, not a claim of protection against a local OS administrator.
- Database, WAL and SHM remain outside the Git worktree and Arena packages.
- Worker receives no database connection, repository, service or UI object.

---

## 19. Stop conditions and future pre-implementation gates

### 19.1 Stop conditions

Stop and report BLOCKED if:

1. The live Source SHA differs from the dispatch pin.
2. Any CREATE path already exists or any path outside the 26-path allowlist is required.
3. A 27th path, new dependency, schema version, table, index, trigger or product capability is proposed.
4. A worker receives a database connection, repository, service or UI object.
5. Terminal Job states can be rewritten, a stale task can auto-resume, or a task can auto-run at startup.
6. Arbitrary Settings keys, secrets, credentials, custom paths or executable controls are introduced.
7. Job persistence and audit writes are not atomic.
8. A migration partially applies, downgrades a newer database or silently recreates a corrupt database.
9. Audit data can be edited or deleted through the application contract.
10. A persistence failure silently falls back to memory-only mode or reports data as saved.
11. A serializer uses pickle/dynamic loading or stores unsafe content.
12. Any value is silently truncated or coerced.
13. Embedded NUL, Unicode or non-ASCII characters are accepted by an ASCII identifier validator.
14. A ninth A1 storage-bootstrap code is introduced or `STARTUP_STORAGE_UNEXPECTED_FAILURE` reappears.
15. UI initialization failure is classified as database corruption.
16. Migration seeds Settings rows or generates false `settings.changed` events.
17. A SQL test claims INTEGER-affinity storage rejects losslessly convertible `1.0` or `'1'`.
18. A known pre-launch worker failure is not persisted as `PREPARED → INDETERMINATE`.
19. The active guard is cleared while a worker may still be running.
20. A worker launch failure is retried or relaunched automatically.
21. `job_registry.py`, `diagnostics.py`, `job_models.py`, `capability_registry.py`, `ui/navigation.py`, `test_job_center_page.py`, `pyproject.toml` or another unallowlisted file is modified.
22. Domain or Application production code imports `ui.navigation`.
23. A blanket claim that all `domain/**` files are Qt-free is made.
24. Any UI message claims a failed write was saved.
25. The separate CI debt is folded into M04 or the earlier archive is edited.
26. OpenCode attempts Git writes, shell, MCP, plugins, Skills or external-path access.
27. Windows execution evidence is unavailable for AC-020.

### 19.2 Future gates — NOT EXECUTED

1. Exact local branch/HEAD identity equals the freshly pinned remote HEAD.
2. Tracked worktree and index clean; known untracked OpenCode files preserved.
3. 20/20 CREATE absent and 6/6 MODIFY present at the exact HEAD.
4. Python 3.14.7 x64, PySide6 6.12.0, Qt 6.12.0, `pip check` clean.
5. Fresh full Workbench baseline from the exact pinned source, with count, exit code and log.
6. Effective OpenCode permissions re-checked; `qf-implementer` remains disabled until separately authorized.

Historical 205/205 and 224/224 results are reference evidence only, not a fresh baseline at `0118049...` or any implementation HEAD.

---

## 20. Revision 5 invariants preserved

| # | Invariant | Revision 6 status |
|---|---|---|
| 1 | `domain/job_registry.py` documented as pre-existing M03 legacy exception | Preserved |
| 2 | No claim that all `domain/**` is Qt-free | Preserved |
| 3 | New persistence domain contracts Qt-free | Preserved |
| 4 | Infrastructure Qt-free and independent of diagnostics/UI/controller | Preserved |
| 5 | No Application/Domain import of `ui.navigation` | Preserved |
| 6 | Ten navigation IDs derive from capability registry plus three structural IDs | Preserved |
| 7 | DiagnosticsSnapshot codec in WorkbenchServices | Preserved |
| 8 | Exactly four legal `job.finished` pairs | Preserved |
| 9 | Six M03 states and legal transitions unchanged | Preserved |
| 10 | Impossible INDETERMINATE shape rejected | Preserved |
| 11 | `job_run` Audit entity IDs require canonical lowercase UUIDs | Preserved |
| 12 | `application` Audit entity ID is exactly `workbench` | Preserved |
| 13 | Settings Audit entity IDs use only five keys | Preserved |
| 14 | Audit reads all-or-nothing | Preserved |
| 15 | Production `app.run()` constructs services before QApplication; no memory fallback | Preserved |
| 16 | `SAVED` only after commit/hydration | Preserved |
| 17 | `SESSION_NOTICE_TEXT` byte-for-byte unchanged in memory-only mode | Preserved |
| 18 | MainWindow close guard unchanged | Preserved |
| 19 | Workers receive no DB/service/repository/UI references | Preserved |
| 20 | No raw exception messages, tracebacks, secrets or paths persisted | Preserved |
| 21 | Exact Mission schema/AC/path constraints unchanged | Preserved |
| 22 | CI debt separate from M04 | Preserved |

---

## 21. Final consistency review

| Required reconciliation | Resolution |
|---|---|
| Eight A1 codes vs separate UI code | §4.2 exactly eight; §4.3 separate non-storage code; test asserts exclusion |
| No Settings seeding vs default behavior | §7 no rows at migration; defaults in code; absent key returns default without write; explicit save inserts |
| INTEGER affinity vs strict input validation | §6 application boundary `type(x) is int`; SQL CHECK is persisted invariant; tests split by layer |
| NUL guard vs valid M03 summary | §5.6 byte guard only on ASCII identifier columns; `summary` exempt because verified M03 result text contains an em dash |
| Worker launch failure vs active guard | §9 known failure uses T10 and clears only when not running; uncertain keeps guard |
| Worker launch failure vs storage gate | §11 failure alone does not degrade; only T10 failure degrades |
| `start_run()` return vs UI message | §9.6 handler consumes `None` and connects `start_failed`; no new nav/button |
| Settings missing vs corrupt | §7.3 absent → default; malformed/invalid → fail closed, no substitution |
| Corrupt Settings/Job vs corrupt Audit | §12 startup UNAVAILABLE/exit; runtime viewer DEGRADED/open |
| Four `job.finished` pairs | §8.1 |
| Six states and terminal finality | §8 |
| Eight event payloads | §8 and P05/P19 |
| All atomic transactions | §10 T1–T10 |
| Exact schema inventory | §5.5: 3 tables, 3 named indexes, 3 autoindexes, 4 triggers, `user_version=1` |
| All 22 ACs | §15 |
| Exact 26 paths | §16: 20 CREATE + 6 MODIFY, no 27th |
| Stop conditions | §19 |
| CI debt separate | §22 |
| Operator messages | §13 |

**Evidence discipline:** no test, migration, GUI launch, build, CI run or implementation is claimed. All future work is PLANNED or NOT EXECUTED. Runtime and acceptance evidence remain NOT APPROVED.

---

## 22. Separate CI debt record

| Item | Value |
|---|---|
| Latest Revision 5 archive CI run | `48848341068`, run number `211` |
| Result | COMPLETED / FAILURE |
| Failure | Nine missing relative links |
| Origin | All nine from `session-77b59800-e549-4bc9-bd67-2f1313acdd69.md` |
| Revision 5 archive | Not listed as a broken-link source |
| M04 action | None; do not edit the earlier archive; do not add a CI repair task to M04 |
| Status | Independent repository-quality debt; post-integration completion blocker until separately resolved |
| CI claim | **CI is not PASS** |

This debt does not change M04 scope, allowlist or acceptance criteria. It does mean the Mission’s exact-SHA Repository Quality CI completion gate cannot be truthfully claimed while the debt remains open.

---

## 23. Final disposition

- Revision 6 status: PLANNED.
- M04 implementation: NOT STARTED.
- M04 tests: NOT EXECUTED.
- M04 migration: NOT EXECUTED.
- Windows GUI evidence: NOT EXECUTED.
- M04 AC acceptance: NOT APPROVED.
- Implementation authorization: NOT APPROVED.
- `qf-implementer`: NOT ENABLED.
- No source files modified.
- No Mission scope changed.
- No Owner approval implied.
- CISD Strategy Specification: DRAFT / NOT APPROVED.
- MT5: READ_ONLY.
- Demo: NOT AUTHORIZED.
- Live trading: DISABLED / LOCKED / NOT AUTHORIZED.

READ-ONLY PLAN REVISION 6 COMPLETE — AWAITING ALICE REVIEW.

---

## User

# QUANTFORGE WB1-M04 — PLAN REVISION 7
## Worker Execution-Race and Data-Integrity Correction — Strict Read-Only

ROLE: `qf-planner`
MODE: STRICT READ-ONLY

SOURCE PLAN: Revision 6

CURRENT VERIFIED REMOTE HEAD:
`55fb8c9b8937b1bfefb4ebfb97b861789ca8a6a4`

CURRENT BRANCH:
`assistant/direct-development`

OBJECTIVE:
Correct the remaining Worker execution race, clarify uncertain-thread liveness, and close the `summary` NUL validation gap.

This is NOT implementation authorization.

### 1. STRICT READ-ONLY

Do not modify, create, delete, rename or stage any file.

Do not run shell, Git, PowerShell, tests, builds, migrations or application launches.

Do not enable `qf-implementer`.

Do not modify Mission, Owner Approval, Addendum, Handoff, source, tests or existing archives.

Produce a complete Plan Revision 7 for Alice's independent review.

### 2. CRITICAL — WORKER EXECUTION-ENTRY RACE

Revision 6 §9.4 incorrectly allows:

`isRunning() == False AND state == PREPARED`

to be treated as proof that the Worker never executed.

This is not sufficient.

A short-running Worker may execute the collector and finish before the GUI thread processes queued `started` and `succeeded` signals. A QTimer callback may then observe a stopped thread while the controller still sees PREPARED.

T10 could incorrectly replace a real execution with PREPARED → INDETERMINATE and report that the task was not executed.

Correct this race.

Required design:

1. Introduce a thread-safe execution-entry latch, preferably `threading.Event`, owned by the controller and passed only to the Worker.
2. The Worker sets the latch immediately before invoking the registered diagnostics callable.
3. The latch must not expose any database, repository, service, controller or UI object to the Worker.
4. If the latch is set, the system must never classify the task as definitely not started, even if `isRunning()` is already False.
5. When the latch is set, queued Worker signals and actual terminal outcomes must be allowed to resolve the run.
6. T10 is permitted only when the system has reliable evidence that the callable was never entered and the thread cannot subsequently execute it.
7. Do not rely on `isRunning()` alone.
8. Do not auto-retry or relaunch.
9. Preserve one-worker and close-guard invariants.
10. Preserve the existing M03 terminal-state transition rules.

If a different synchronization design is technically stronger, explain it and its exact guarantees. Do not merely rename the state check.

### 3. REQUIRED WORKER RACE TESTS

Add planned deterministic tests within existing allowed paths only:

`tests/workbench/test_job_controller.py`

Required cases:

- Worker completes extremely quickly before the GUI processes queued signals.
- Execution-entry latch is set while the thread has already stopped.
- `thread.start()` raises after the Worker has entered its callable.
- `thread.start()` raises before the Worker enters its callable.
- QTimer runs before queued Worker signals are processed.
- Actual PASSED/FAILED/INDETERMINATE outcomes are not overwritten by T10.
- No false `WORKER_START_FAILED_MESSAGE` after actual execution.
- No false assertion that the task was not executed when the latch is set.
- Collector call count is zero for a genuinely never-entered Worker.
- No concurrent second Worker.
- No leaked active identity or thread/Worker references after a known failure.

Tests are PLANNED / NOT EXECUTED.

### 4. UNCERTAIN THREAD — EXACT LIVENESS POLICY

Revision 6 keeps the active guard when thread-state queries fail, but does not define the complete outcome after bounded re-checks.

Define:

- Exact number and spacing of state re-checks.
- What evidence clears the uncertain state.
- What happens when no Worker signal arrives.
- Whether the active guard remains for the rest of the process.
- How the existing MainWindow close guard behaves.
- What fixed message remains visible.
- How stale PREPARED is recovered on the next successful application startup after process termination.

Never clear the active guard while the Worker may still execute.

Do not add cancellation, `QThread.terminate()`, forced thread deletion, automatic retry or a second Worker.

If safe normal close is impossible while execution remains uncertain, state this limitation explicitly and define the fail-closed recovery policy.

### 5. SUMMARY NUL VALIDATION

Revision 6 correctly exempted `summary` from the ASCII byte-length equality guard because valid M03 summary text includes an em dash.

However, `length(summary)` alone does not reject embedded NUL.

Define a constraint that:

- Rejects `char(0)` inside `summary`.
- Preserves valid Unicode.
- Preserves the existing M03 em dash text.
- Keeps the approved 1–512 character limit.
- Does not truncate or coerce.

A suitable SQLite design may use:

`instr(summary, char(0)) = 0`

alongside the existing length constraint.

Add tests:

- `A` accepted.
- Existing M03 em dash summary accepted.
- Valid Unicode summary accepted.
- `A\x00/B` rejected.
- `A\x00` rejected.
- `\x00A` rejected.
- Values outside the approved length rejected.

Do not modify `domain/job_models.py` or any unallowlisted path.

### 6. UI SIGNAL AND RETURN-VALUE CONSISTENCY

Revision 6 uses both a `start_failed` signal and the `start_run()` return value to communicate failures.

Specify one notification owner so the page does not display duplicate error messages.

Preserve:

- `start_failed` signal or an equally explicit mechanism.
- Clear distinction between PREPARED persistence failure and Worker-start failure.
- Unchanged memory-only `SESSION_NOTICE_TEXT`.
- No new navigation entry or action button.
- Existing one-button requirement.
- No modification to `tests/workbench/test_job_center_page.py`.

### 7. ALL REVISION 6 INVARIANTS MUST REMAIN

Keep unchanged:

- Exactly eight A1 storage-bootstrap codes.
- Separate non-storage `APP_UI_INITIALIZATION_FAILED`.
- No Settings seeding.
- Strict Python integer validation before SQL.
- SQLite INTEGER-affinity limitation documented accurately.
- NUL protection on ASCII-only identifiers.
- Six M03 states and exact legal transitions.
- Exactly four `job.finished` pairs.
- Correct `INDETERMINATE` shapes.
- Canonical UUID validation.
- M03 `domain/job_registry.py` legacy exception.
- No Application/Domain import of `ui.navigation`.
- Application-level DiagnosticsSnapshot codec.
- All-or-nothing Audit reads.
- Production persistent-service composition before QApplication.
- `SAVED` only after successful commit or hydration.
- PREPARED commit before worker launch.
- No worker DB/service/repository/UI references.
- MainWindow close guard unchanged.
- No silent memory fallback.
- No raw exceptions, tracebacks, secrets or paths persisted.

### 8. IMMUTABLE MISSION SCOPE

Preserve exactly:

- 22 original acceptance criteria.
- 26 allowed paths.
- 20 CREATE + 6 MODIFY.
- No 27th path.
- No dependency, schema version, table, index, trigger or product capability expansion.
- No unallowlisted source or test modifications.
- No edits to earlier public archives or CI workflow.

Reprint the complete 26-path matrix with full repository-relative paths.

### 9. REQUIRED OUTPUT

Produce a complete document:

`QUANTFORGE WB1-M04 — PLAN REVISION 7`

Include:

1. Evidence ledger and current checkpoint.
2. Revision 6 → Revision 7 correction matrix.
3. Exact execution-entry latch design and thread ownership.
4. Complete Worker launch and failure state machine.
5. Exact uncertain-thread liveness and recovery policy.
6. Corrected `summary` SQL/Python validation.
7. UI failure-notification contract.
8. Complete transaction sequences.
9. Storage gate transition table.
10. Full fault-injection test plan.
11. Exact 22-AC matrix.
12. Exact 26-path matrix.
13. Updated failure matrix.
14. Stop conditions and future gates.
15. Final consistency review.
16. Separate CI debt record.

All evidence labels must remain truthful.

### 10. FINAL DISPOSITION

- Implementation: NOT STARTED.
- Tests: NOT EXECUTED.
- Migration: NOT EXECUTED.
- Windows GUI: NOT EXECUTED.
- Acceptance: NOT APPROVED.
- Implementation authorization: NOT APPROVED.
- `qf-implementer`: NOT ENABLED.
- No source files modified.
- No Mission scope changed.
- No Owner approval implied.

End exactly:

`READ-ONLY PLAN REVISION 7 COMPLETE — AWAITING ALICE REVIEW.` 

---

## Assistant

_Thinking:_

The user wants Plan Revision 7. Read-only. Need to inspect current source? The critical correction is about the worker execution-entry race and uncertainty policy, summary NUL, UI signal/return consistency, plus reprint everything.

I should ground in job_controller.py which I've already read (lines 130-164 worker, 345-367 launch, 467-508 cleanup). I may want to re-read those sections and job_center_page handler to be precise. Also check whether local tree has new archives (Revision 6 archive) — current remote HEAD 55fb8c9...; local may be stale. Let me glob session archive and check current head file presence. Also re-read job_controller portions for exact behavior and job_center_page handler.

Let me do a few reads:
1. glob session archive 2026-12-14? Maybe new date.
2. read job_controller.py lines 130-170, 340-380, 460-515 (already have, but re-read to be safe).
3. read job_center_page.py lines 240-265 (handler) and maybe render row for notices.

Then produce the plan.

Key design work: execution-entry latch.

Design:
- `threading.Event` created by controller per run: `_execution_entered = threading.Event()`.
- Passed to worker constructor, but worker is the only consumer. Worker `run()`:
  ```python
  def run(self):
      self.started.emit(run_id)
      self._execution_entered.set()
      try: result = callable()
      ...
  ```
  Important ordering: set latch immediately before invoking callable, after emitting started. "immediately before invoking." Set after `started.emit` (emit is async queued to GUI; immediate set then call). If callable returns instantly, latch remains set.
- Controller owns Event and a flag `_launch_expected`? The latch tells if callable was entered.
- T10 permitted only if latch is not set AND we have reliable evidence it can never be set (thread definitely not started). If latch set, never T10; let queued signals resolve. If thread has stopped and latch set but no signals processed yet, queued `started`/`succeeded` events will be delivered to controller's slots (cross-thread queued connections). Need to ensure they are not disconnected/deleted before processing. Existing strong refs and `finished` cleanup: `thread.finished` may be queued as well. Ordering: Qt queued signal delivery order from same sender thread is FIFO per receiver? `started`/`succeeded` are emitted from worker thread to controller (GUI) and `finished` from QThread (emitted from thread? QThread.finished is emitted from the thread itself). All queued to GUI event queue; ordering across senders not guaranteed. A QTimer callback could run before them. But if latch is set, controller must not T10; it should defer to signals. If `finished` arrives before `started`/`succeeded`, the existing `_on_thread_finished` sees run PREPARED and transitions to INDETERMINATE — could overwrite a real PASSED/FAILED that's still queued. This is the actual race! Need to handle: `_on_thread_finished` must not resolve a run while an execution-entry latch is set but no terminal signal has been processed. It should wait for queued signals. How?

Options:
- In `_on_thread_finished`, if run still nonterminal and `_execution_entered.is_set()`, defer the INDETERMINATE resolution to a later turn (e.g., schedule `QTimer.singleShot(0, self._check_pending_outcome)` after signals queued ahead). But the `finished` signal itself is queued; the worker's emitted signals should already be in the queue before `finished`? Both emitted before thread finishes. Qt queued events are appended to receiver's event queue in emission order globally? Cross-thread queued signals post events to the receiver's thread event queue. Emitted from the same worker thread: `started`, `succeeded` (or `failed`) are posted first, then `thread.finished` is emitted by QThread after run() returns. So they should be queued in order to the controller (same receiver thread queue). Qt's queued event ordering within the same receiving thread is FIFO. Thus if `thread.finished` is processed before the outcome signals, something is wrong. But the prompt explicitly says "A QTimer callback may run before queued Worker signals are processed." That's the T10 bounded-check race, not necessarily `finished`. Still, for safety, design a "pending execution" deferral:
  - If latch set and run nonterminal, don't T10. Let signals resolve.
  - `_on_thread_finished` cleanup if still nonterminal: if latch set, schedule a deferred terminal resolution instead of immediate INDETERMINATE, allowing queued signals to be processed first. Use `QTimer.singleShot(0, ...)` after `finished` processing; if still nonterminal then transition to INDETERMINATE. But is there risk the outcome signal never arrives (e.g., worker crashed after setting latch before emitting)? Then after one event-loop turn, INDETERMINATE is correct. This is a bounded deferral.
  - Better: track `_outcome_received` (terminal signal processed). If `finished` fires with no outcome and latch set, schedule one deferred check; if still no outcome, transition RUNNING/PREPARED→INDETERMINATE with truthful shapes. For PREPARED with latch set, what are the shapes? The worker emitted `started` first, so if latch set truthfully, the run should be RUNNING after queued started. If `started` was not processed and we resolve from PREPARED, INDETERMINATE with started NULL/duration NULL would claim no start — but latch set means callable entered, which implies started was emitted (started.emit precedes latch). If we transition PREPARED→INDETERMINATE, the record says started NULL although execution entered — inaccurate. Could it happen? Only if `started` signal was lost or slot ignored. The existing `_on_worker_started` sets RUNNING. To be truthful, if latch is set, we should not transition from PREPARED at all; instead wait for `started` queued signal. If `started` never arrives but latch is set, we can synthesize a truthful RUNNING? No—we don't know started_at/duration. Hmm.

Let's think: Worker.run emits `started` then sets latch then calls. Both events posted to GUI. If the queued `started` is never processed, that's a Qt failure; but the controller can use the latch as evidence execution began. For a terminal outcome, the worker emits `succeeded`/`failed` after call, posted after started. If those are lost, no outcome. `finished` is posted after run returns. On GUI processing, FIFO should deliver started, succeeded, finished in order. The race the prompt worries about is the *QTimer callback* running before queued worker signals, not `finished` necessarily. The bounded check sees thread not running and state PREPARED, and would T10; latch prevents that. Then the queued signals are processed normally: started → RUNNING, succeeded/failed → terminal. Good.

For `thread.start()` raises after worker entered callable (prompt case): Can start() raise while worker executed? If start() partially starts and then raises? Unusual, but latch handles: if latch set, don't T10; let signals resolve. If start() raises after executing? The thread ran and finished; signals queued; latch set. Controller must not classify not started. It also must not clear active. It should keep refs until finished. `finished` connected. Fine.

For `thread.start()` raises before worker enters: latch not set; if we can reliably say thread not running and finished (never started), T10. But "reliable evidence that the callable was never entered and the thread cannot subsequently execute it." How to establish? If start() raises, and `isRunning()` false, is it guaranteed it can never later execute? QThread.start() raising implies it did not queue the run; but to be safe, check `isFinished()` too. A never-started QThread's isFinished may be true/false depending on Qt. We can define:
  - `_launch_committed` flag set only after `start()` returns normally. If start() raises, no reliable guarantee? But prompt allows "thread.start() raises before the Worker enters its callable" as a test where T10 is permitted. They say T10 is permitted only when reliable evidence. For a raised start, after `thread.isRunning()` false and `thread.isFinished()` true, can we say it cannot execute? A QThread object not started can still be started later if someone calls start(), but we won't call start again and we delete it. Could a queued start still happen? start() raises synchronously; no queued start. We can establish `not thread.isRunning()` and `thread.isFinished()` after the exception. If isFinished returns true, Qt reports finished. Is a never-started thread isFinished true? Qt docs: QThread::isFinished() returns true if the thread is finished. A QThread that was never started likely has `finished` false. Hmm. If it returns false for never-started, then we can't use it to prove. Alternative: use `thread.isRunning()` false + start() raised + latch not set + no signals received. And introduce a "launch failure token": because start() raised, the controller knows it did not return success. But the prompt's own case says `thread.start()` raises after the Worker has entered its callable — which implies the raise doesn't necessarily mean not started. So a raised start is not proof by itself. The latch distinguishes: latch set → not T10; latch not set → still not definitive because the thread might enter later? If start() raised, could it have queued the thread to start asynchronously and then raised? The prompt lists both cases, implying yes (raise after entry). If raise can occur after entry, it could also occur before entry but with a start still pending? Possibly. To be reliable, need an "entry barrier" plus a "thread can no longer execute" condition.

Design stronger: use an execution-entry latch plus a "worker finished/never-started" handshake:
- `threading.Event entry_latch` set immediately before callable.
- `threading.Event worker_done`? Worker sets after run returns? But if it crashes, not set.
- The key: if the thread's `run()` returns, `QThread.finished` fires. If the thread never runs, `finished` never fires (or maybe fires?). A never-started QThread does not emit finished. So T10 based on a timer cannot prove it will never start—it might start later (though we never call start again). Actually if `start()` raised, could Qt still have a pending start? In practice, if start() raised, no. But safety-conservative.

Define a "non-entry proof" requiring all of:
1. `entry_latch` is not set, AND
2. A final gate: the controller has taken ownership of the thread and explicitly prevented future execution—by either (a) `start()` raised and `thread.isRunning()` is False and `thread.isFinished()` is True, or (b) the thread object is a never-started thread and `start()` was never invoked (not our case), or (c) `thread.finished` has been observed with latch unset.
For our launch path, if `start()` raises and `isFinished()` is false, don't T10; keep guard and bounded checks until either latch set, signals arrive, or `finished` observed. If `finished` observed with latch unset, then the thread ran `run()` but latch unset means the callable never entered? Wait, run() emits started then sets latch before callable. If run() began, latch is set before callable. If run() returned without setting latch, it must have emitted started and then set latch—so latch set. Unless the worker's run raised before setting latch (e.g., emit fails). Then finished with latch unset: callable not entered → T10 safe. Good.
So reliable non-entry evidence: `thread.finished` observed AND latch not set. Plus maybe start() raised and `isFinished()` true. If start() raises and thread never finishes, we can't prove; keep guard. But that could trap forever. The prompt asks exact liveness policy for uncertain: bounded re-checks, then fail-closed. If no evidence, keep guard for rest of process; close guard blocks normal close; user must kill process? They ask "If safe normal close is impossible ... state this limitation explicitly and define the fail-closed recovery policy." Yes: if uncertainty never resolves, the active guard remains; normal close is blocked by the unchanged close guard; no forced termination; the operator must terminate the process externally, and next startup recovers PREPARED to INDETERMINATE. That's the fail-closed policy. Hmm but the app cannot close normally; that's a limitation. Alternatively allow close after N checks? But "Never clear the active guard while the Worker may still execute." If truly unknown, cannot close safely (destroying QThread with running worker). So fail-closed: remain open; operator may kill process. Document.

But we also want T10 for known not started. Evidence:
- Latch not set AND
- `thread.finished` observed (thread lifecycle completed without entering callable) OR (start() raised AND `thread.isRunning()` False AND `thread.isFinished()` True AND a second bounded check confirms).
If start() raised and isFinished true but latch unset: finished means run() returned or never started? `finished` is emitted when the thread's event loop/run finishes. If never started, Qt does not emit finished. So if `finished` was emitted and latch unset, run() completed without entering callable? But run() sets latch before callable, so if run() executed at all it would set latch (unless it raised at emit). So finished + latch unset = callable not entered. Safe.
- If `isFinished()` is true on a never-started thread (uncertain semantics across Qt), that's not as strong as an observed `finished` signal. Use observed signal, not just `isFinished()`.
- For the "start() raises before entry" test, the fake thread can emit `finished` (or isFinished true) with latch unset → T10. In real Qt, if start() raises, likely no finished. Then we'd keep guard forever—bad. But the prompt expects T10 permitted for that case. Let's define: if `start()` raises, the controller records `launch_exception = True`. Then it performs state checks. If `not thread.isRunning()` and `thread.isFinished()` (as reported) and latch not set, treat as reliable not started. This uses `isFinished()` as the liveness proof, and we accept Qt's contract. Also require a second confirmation after one event-loop turn. If the thread could later run, `isRunning`/`isFinished` would change; we delete it only after this. Is it possible a never-started thread reports isFinished True? If yes, and start() raised before queueing, it's safe. If start() raised after queueing but before running, isFinished might be true while a queued start later runs? That would be a Qt bug; unlikely. To be extra safe, add a final `start_attempt_closed` flag: after the exception, we never call start again, and we disconnect/delete after T10; but a pending start could still run. Hmm.

Alternative stronger design: avoid relying on start() return at all by wrapping the worker's run entry with latch and treating T10 only when `finished` observed with latch unset. For start() raising, keep guard until `finished` or latch. If the thread never starts, finished never comes; the guard persists; not ideal but safe. But the test case "thread.start() raises before the Worker enters its callable" could be modeled with a fake that also emits finished, so T10 is exercised. In production, a start() raise without finished → uncertain → fail-closed guard. That satisfies "T10 is permitted only when the system has reliable evidence ... cannot subsequently execute it." A raised start is not such evidence alone; observed finished with latch unset is. I'll define that. But then the prompt case expects some behavior; we can say: if the platform also reports a completed thread lifecycle (finished) → T10; otherwise uncertain → keep guard. For the fake test we simulate both.

Hmm, but the prompt explicitly lists "thread.start() raises before the Worker enters its callable" among required tests, likely expecting T10. I'll define the implementation path: on start() exception, query `isFinished()`. If `isFinished()` is true and latch unset → T10 (PySide6 reports never-run/failed-start thread as finished). If false → uncertain. And require latch unset. This uses isFinished as the reliable completion signal. Then "thread.start() raises after the Worker has entered its callable" → latch set → never T10; even if isFinished true, latch wins.

For "QTimer runs before queued Worker signals" → latch set → no T10. Queued signals process. Good.

For "Worker completes extremely quickly before GUI processes signals" → latch set → no T10; queued signals resolve PASSED. But `_on_thread_finished` may run first. Modify `_on_thread_finished`:
- If run still nonterminal and latch set: defer resolution one event-loop turn (`QTimer.singleShot(0, ...)`), with a `_finished_pending_run_id`.
- On the deferred check, if outcome signals have since been processed (run terminal), do nothing. If still nonterminal, transition to INDETERMINATE with truthful shape:
  - If state RUNNING: started non-null, duration = elapsed monotonic if started known, or real non-negative; existing `_on_thread_finished` uses elapsed.
  - If state PREPARED but latch set: cannot claim not executed; transition PREPARED→INDETERMINATE with started_at = ... We don't know start time. Existing code for PREPARED unexpected completion sets started_at=run.started_at or now (line 425) and duration = `_elapsed()` (None if not started). That fabricates `started_at=now`? It sets started_at=run.started_at or now. But latch set means execution entered, and `started_at` unknown only if started signal lost. To be truthful, we should not fabricate a start timestamp. Transition PREPARED→INDETERMINATE with started_at NULL, duration NULL, result None, summary INDETERMINATE would claim no start; but the latch proves callable entered. Is there a valid DB shape for "entered but no started_at"? INDETERMINATE with started NULL, duration NULL is the schema shape for PREPARED failure, but semantically it says start not confirmed. Could store `summary` fixed "Execution entry was confirmed but lifecycle evidence is incomplete." and error_detail empty. The state shape doesn't encode latch. Hmm.
  - Actually if latch is set, `started.emit` happened before latch, so a RUNNING transition signal exists. It should be processed before finished under FIFO. The deferred check gives one turn. If started still not processed, something is broken. Rather than fabricate, we can directly apply the RUNNING transition using the latch as evidence and a truthful `started_at`? We don't know when it started; using `current_local_timestamp()` at resolution is inaccurate. Could use the record's created_at? No.
  - Existing M03 already handles "succeeded without confirmed start": `_on_worker_succeeded` from PREPARED transitions to INDETERMINATE with started_at=run.started_at or now, duration=self._elapsed() (None) — that fabricates started. But it's existing behavior. Our new design should avoid worsening.
  - Simplify: when latch set, do not T10; leave the run nonterminal until queued signals arrive. `_on_thread_finished` must not immediately resolve; it defers and, if still nonterminal after one turn, treats it as INDETERMINATE using the *existing* `_on_thread_finished` behavior (which is the established M03 fallback): for PREPARED it transitions with started_at=run.started_at (None)?? Let me re-read existing `_on_thread_finished`: 
    ```
    if run is not None and run.state not in TERMINAL:
        transition_run(run, INDETERMINATE, started_at=run.started_at, finished_at=now, duration_seconds=elapsed if run.started_at is not None else None, summary=...)
    ```
    Ah it passes `started_at=run.started_at` (None for PREPARED), duration None if no started. So PREPARED→INDETERMINATE with started NULL, duration NULL. That's the existing M03 fallback and valid schema. It doesn't claim execution didn't happen; the summary says evidence incomplete. Good. Use this existing behavior after deferral. So if latch set but no signals arrived, resolve with this shape. But the prompt says "If the latch is set, the system must never classify the task as definitely not started" — the INDETERMINATE state/summary doesn't explicitly say "not started"; the UI message must not say not executed. So ensure no `WORKER_START_FAILED_MESSAGE` when latch set. The deferred INDETERMINATE uses `INDETERMINATE_SUMMARY` and maybe a distinct "execution entry confirmed but outcome not observed" message? The terminal state is INDETERMINATE; UI shouldn't claim not executed. Define a separate fixed `WORKER_OUTCOME_MISSING_MESSAGE`? The prompt requires no false WORKER_START_FAILED_MESSAGE after actual execution. We can use a controller notification `worker_outcome_unresolved` mapped to `WORKER_OUTCOME_MISSING_MESSAGE` = "The diagnostics task outcome could not be confirmed. The run is marked indeterminate." That's truthful.
  - But if the outcome signal is merely delayed one turn, deferral allows it. Good.
  - One event loop turn may not be enough under load? Could defer with a short timer (e.g., 50 ms) or two turns. Under FIFO, queued signals should be ahead of the deferred timer anyway since the deferred timer is posted after processing finished. Use `QTimer.singleShot(0, ...)`; queued signals posted before will process before the 0ms timer. If outcome not delivered by then, resolve INDETERMINATE. This is deterministic. Tests can pump events.
  
- `_on_thread_finished` currently clears active id and refs immediately. New design: if run nonterminal and latch set, cleanup refs but defer terminal resolution? We must keep the run active until resolution? The worker is done; active guard could be released after resolution. But if we defer only 0ms, keep active until then, then clear. Or keep refs until resolution. Define:
  - On `finished`, if run nonterminal and latch set and no outcome processed: retain strong refs? Thread finished, so refs safe to drop, but active id stays until deferred resolution. Schedule deferred `_resolve_finished_uncertain`; set `_thread=None`, `_worker=None` after deferred resolution? To avoid using deleted objects, defer cleanup too, or clear refs immediately but keep active id and run id. The existing close guard uses `is_active()` (active_run_id not None), so keeping active id until resolution blocks close. Resolution is 0ms later. Fine.
  - If latch not set: this is a worker that never entered callable but thread finished → PREPARED→INDETERMINATE T10? But T10 is for launch failure; here thread ran but callable not entered (run returned without setting latch, e.g., exception in `emit`). That's "execution never entered" and thread cannot execute further → T10 permitted. But T10's event `job.finished` PREPARED→INDETERMINATE. Good. Yet T10 naming "launch failure" is broader: "execution-not-entered failure." Define T10 as PREPARED→INDETERMINATE for confirmed non-entry.
  - If latch set and outcome processed → terminal, normal.
  - If latch set and still nonterminal after deferral → transition as existing fallback (INDETERMINATE), no T10 nomenclature, and notify `worker_outcome_unresolved`.

Hmm, T10 is both launch-failure and thread-finished-nonentry. Fine: T10 = PREPARED→INDETERMINATE persistence for confirmed execution non-entry. The deferred latch-set case is not T10; it's a terminal persistence of INDETERMINATE too (same SQL UPDATE PREPARED/RUNNING→INDETERMINATE + `job.finished`). Could reuse a generic transition transaction, but T10 defined for PREPARED. For RUNNING→INDETERMINATE use T6.

The prompt asks "No false WORKER_START_FAILED_MESSAGE after actual execution" — ensure notification choice based on latch.

Now the latch ownership:
- Controller creates `threading.Event` per launch (not module-level). Owned by controller; passed only to worker constructor. Worker stores it and sets it. Controller reads. No other objects passed.
- Event is safe cross-thread.
- The worker constructor signature gains `execution_entered: threading.Event`. This changes `_DiagnosticsWorker.__init__`; internal class in job_controller (allowed).
- Worker `run()`:
  ```
  self.started.emit(run_id)
  self._execution_entered.set()
  try: ...
  ```
  Setting before callable. If emit raises (unlikely), latch not set and the exception escapes run; finished handles non-entry.
- Or set before emitting started to ensure latch if emit fails? The requirement: "sets the latch immediately before invoking the registered diagnostics callable." So after emit, before callable. If emit fails, callable not entered; latch unset → non-entry, correct.
- Race: `started.emit` posts event, latch set, callable runs fast. Latch is set regardless of GUI processing. Good.
- The latch does not expose DB/UI.

Tests:
- Fake quick worker: executes callable that returns instantly, sets latch; emit signals; run returns. Controller with fake thread; simulate queued signals by calling slots after. QTimer check runs first (call controller method) → latch set → no T10; assert state remains PREPARED until signals; then call `_on_worker_started`, `_on_worker_succeeded` → PASSED; no failure message.
- Latch set while thread stopped: assert no T10, no "not executed" claim.
- start() raises after entry: latch set, `isFinished` true → no T10; queued signals resolve PASSED.
- start() raises before entry: latch unset, isFinished true → T10; collector 0.
- QTimer before signals: latch set → defer; no T10.
- Actual outcomes not overwritten: after latch + quick finish, process started/succeeded → PASSED stays; deferred check sees terminal.
- No false message: notification log.
- Collector count zero for never-entered.
- No concurrent second worker: after uncertain, second `start_run` returns BLOCKED (active retained).
- No leaked refs after known failure.

Uncertain liveness policy:
- Define checks: after start() exception with ambiguous state (query raises or `isRunning`/`isFinished` inconsistent), run exactly 3 re-checks at 100 ms, 400 ms, 1000 ms (spacing 100, 300, 600? Define explicit). Let's define: initial check at 0 ms, then 100 ms, 500 ms, 1500 ms (bounded 4 total including initial). The prompt asks exact number and spacing. Use 3 follow-up checks at 100 ms, 500 ms, 1500 ms after the initial synchronous check. Total 4 state observations.
- At each check:
  - If latch set → stop checks; never T10; wait for signals. If thread finished and no signals after one deferred turn → INDETERMINATE (outcome unresolved), notification truthful; active cleared only after terminal persistence attempt. Wait—"never clear guard while worker may still execute": if latch set, worker entered; could it still be running? `finished` observed or `isRunning` false? If latch set and thread `isFinished` true, cannot still execute; safe to resolve. If latch set and `isRunning` true, keep guard.
  - If latch unset and evidence of thread lifecycle ended (`finished` observed or `isFinished()` true and `isRunning()` false) → T10; clear guard after attempt.
  - If latch unset and `isRunning()` true → contradictory (running but never entered callable yet): a thread may be started but not yet run; keep guard and continue checks; wait.
  - If state queries fail and no evidence → continue.
- After the final check with no resolution:
  - Keep the active guard for the rest of the process. No second worker. No T10. Fixed message `WORKER_START_UNCERTAIN_MESSAGE` remains visible.
  - The existing MainWindow close guard blocks normal close (`is_active()` true). No forced termination, no `terminate()`, no forced deletion.
  - If the operator needs to exit, they must terminate the process externally. This is a stated fail-closed limitation. On next startup, the last committed PREPARED row (T4 committed) is recovered by T2 to INDETERMINATE with a `job.recovered_indeterminate` event. This is the fail-closed recovery policy.
  - If eventually a signal/latch/finished arrives after the checks, normal handlers still apply (signals remain connected, refs retained).
- The close guard behavior: active remains → close rejected with existing `JOB_CLOSE_GUARD_MESSAGE`; unchanged.
- Fixed message remains visible: page label persists.

What evidence clears uncertain state:
- Latch set + terminal outcome processed → normal terminal.
- Latch set + thread finished + no outcome → deferred INDETERMINATE, truthful message, active cleared after persistence attempt.
- Latch unset + finished/isFinished & not running → T10 INDETERMINATE, active cleared after attempt.
- No evidence after final check → retain.

Important: if latch set and thread finished but outcome signals are queued, defer one event-loop turn before unresolved INDETERMINATE. Good.

Also start() returns normally: no re-checks needed? The thread may start; if it never enters and never finishes, active persists; existing behavior. Could schedule the same bounded checks? The prompt focuses uncertain start. For completeness, after normal start, rely on signals; no T10. If thread silently fails to run and never finishes, active guard persists. Existing risk. Not required? "Worker completes extremely quickly" handled. I could add a normal-start liveness check too: after 1500 ms, if latch unset, not running, and finished → T10; if no evidence, retain. But this might misclassify a slow-starting thread. The prompt says define uncertainty only for query failures. Keep normal start as existing.

Summary NUL:
- SQL: `length(summary) BETWEEN 1 AND 512 AND instr(summary, char(0)) = 0`.
- `instr` works on TEXT; `char(0)` builds NUL. In SQLite, `char(0)` returns a string containing NUL. `instr(summary, char(0))` returns position or 0. Good.
- Preserves Unicode/em dash. No byte-length equality.
- Python: `summary` is fixed controller text; add a validator? The prompt says "Define a constraint"; SQL suffices, plus optional Python `'\x00' not in summary` test. Since domain/job_models can't be modified, validation in the repository/persistence layer before SQL: `if "\x00" in summary: raise PayloadValidationError` (case B). Add to `JobRunRow`/repository. Tests.
- Length 1–512 kept.
- Tests: "A", M03 em dash summary, Unicode "Résumé — 正常", "A\x00/B", "A\x00", "\x00A", length 0/513 rejected. Both Python and DB where applicable. DB direct inserts with NUL rejected; Python pre-SQL rejects.

Note: `char(0)` in SQLite: The char() function with 0 returns a NUL character; for arguments > 0x10FFFF? fine. `instr` counts characters? It handles NUL. Good.

UI notification consistency:
- One owner: the controller's `start_failed` signal is the single display mechanism for start/launch failures. `start_run()` return value remains for API/state (None on T4 failure), but the page does NOT use it for display. Or vice versa. Choose signal as sole notification owner; return value used only by tests/callers to know no run was created. The page connects to signal and never branches on return. Document: "Signal is the sole operator-notification owner; return value is an API result, not a display trigger." This prevents duplicates.
- Signal codes:
  - `prepared_not_saved`
  - `worker_not_started`
  - `worker_start_uncertain`
  - `worker_outcome_unresolved`
- Page maps to messages:
  - START_REJECTED_MESSAGE
  - WORKER_START_FAILED_MESSAGE
  - WORKER_START_UNCERTAIN_MESSAGE
  - WORKER_OUTCOME_MISSING_MESSAGE
- On `start_run` None, controller emits `prepared_not_saved`. Page's handler just calls start; no duplicate.
- Memory-only `SESSION_NOTICE_TEXT` unchanged; no new nav/button.
- Existing one-button requirement preserved.
- `tests/workbench/test_job_center_page.py` unmodified.

Messages:
- `WORKER_OUTCOME_MISSING_MESSAGE` = "The diagnostics task entered execution but its outcome could not be confirmed. The run is marked indeterminate."
- Ensure "did not start ... not executed" only for latch-unset known non-entry.

Evidence: eight codes, no seeding, etc. preserve.

Transactions:
- T10 redefined: "confirmed execution non-entry" (`PREPARED → INDETERMINATE`) + event.
- T11? For latch-set unresolved from PREPARED: same SQL as T10 but only after thread finished and deferred turn. Could reuse T10 with a reason category. Keep T10 for both confirmed non-entry and resolved-unresolved? Better define:
  - T10: PREPARED→INDETERMINATE persistence for confirmed non-entry (latch unset).
  - T11: RUNNING→INDETERMINATE (existing T6) for outcome unresolved after latch set & thread finished? If state RUNNING, use T6.
  - If state PREPARED but latch set and thread finished (started signal lost), use T10-like UPDATE PREPARED→INDETERMINATE but notification truthful. Call it T10b? Simplicity: keep T10 as the single `PREPARED → INDETERMINATE` transition transaction, used for confirmed non-entry and for latch-set unresolved from PREPARED; the difference is notification and evidence flag. That's one SQL path. Document.
- T4, T5 etc. unchanged.
- No new transaction count conflict.

Storage gate:
- Worker failures: if the INDETERMINATE persistence (T10 or T6) fails → DEGRADED. Otherwise AVAILABLE.
- Uncertain retained: no write attempted, gate unchanged.
- Summary NUL invalid generated value → case B? The summary is generated code text, never user input. If it contains NUL (impossible from code constants except a bug), pre-SQL rejection → case B → DEGRADED, in-memory truthful. Tests.
- All other rows unchanged.

Failure matrix:
- Add quick worker race, latch set/stop, start raise after/before entry, QTimer before signals, outcome unresolved, uncertain exhausted, summary NUL.
- Remove any claim isRunning alone proves non-entry.

Stop conditions:
- T10 based on isRunning alone.
- T10 when latch set.
- False "not executed" message when latch set.
- Worker receiving latch? The latch is allowed (threading.Event) — it's not a DB/service/UI object. Note explicitly: the latch is an approved synchronization primitive, not a data/service reference. The invariant "no worker DB/service/repository/UI references" remains; the Event is permitted.
- Clearing guard while latch set/running.
- Losing queued signals by deleting worker/thread too early.
- Using `terminate()`/forced deletion.
- Summary byte-equality or Unicode truncation.
- Duplicate notifications.

26 paths unchanged; update P22/P24/P25/P18/P16/P19 responsibilities.

AC matrix unchanged, update tests for AC-010/018.

CI debt: The user didn't provide a new CI run ID for Revision 7. Current verified HEAD 55fb8c9. The prompt's required output includes "Separate CI debt record" but no new run. I should record the last known run 48848341068 (#211) as HISTORICAL/ALICE-VERIFIED, and state no newer run was supplied; CI not PASS. Do not invent. Also remote HEAD 55fb8c9 is ALICE-VERIFIED but no CI run associated in this prompt. Good.

Evidence ledger: current remote HEAD 55fb8c9 ALICE-VERIFIED; local sync UNVERIFIED; Revision 6 archive not read (maybe check local glob). Let me check local archive dir for new files (likely still four). Also maybe check local HEAD? No Git. The glob earlier showed four files; new revision archives likely absent. Let me check again for any 2026-12/2026-12-14 dirs. Also maybe re-read job_controller relevant lines to ensure my design references are accurate. I already have them. Let me do a quick glob and read of the worker/launch sections to cite.

I'll do:
- glob docs session archive all.
- read job_controller 130-170 and 345-370 and 460-515 (maybe one read 130-515 is too much; I have content, but re-read 130-165 and 345-370 and 467-509).
- read job_center_page 250-265.

Let me run parallel reads.

**Tool: glob**

**Input:**
```json
{
  "pattern": "docs/00_CONTROL_CENTER/SESSION_ARCHIVE/**/*.md"
}
```

C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-d67bdc39-913a-4c6f-8169-7b209321d236.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-77b59800-e549-4bc9-bd67-2f1313acdd69.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-5858aa06-0169-49d5-9103-44b83cc28a00.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-29788f6a-2f8b-4b26-a6de-5e34e6fc4986.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-1c798639-6162-40ce-b5ca-2dca1e8fa38b.md
C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\SESSION_ARCHIVE\2026-12-11\session-1627df88-35d1-40b7-88ae-8db7b5aa6880.md

**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\src\\quantforge_workbench\\job_controller.py",
  "offset": 130,
  "limit": 45
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\job_controller.py, lines 130-174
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
[Output truncated. Continue reading with offset: 175]

**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\src\\quantforge_workbench\\job_controller.py",
  "offset": 345,
  "limit": 25
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\job_controller.py, lines 345-369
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
[Output truncated. Continue reading with offset: 370]

**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\src\\quantforge_workbench\\job_controller.py",
  "offset": 383,
  "limit": 130
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\job_controller.py, lines 383-512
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
[Output truncated. Continue reading with offset: 513]

---

## Assistant

_Thinking:_

The user wants Plan Revision 7 as a complete document. I should verify a few facts from the repository to be truthful, then produce the document. I've already inspected key sources. Let me re-read the essential sections to get exact line numbers and content for citations: job_controller.py lines 130-175 (worker run), 345-380 (launch), 383-512 (handlers), job_models.py states, job_center_page.py handler, migrations/persistence layer for summary validation paths.

Let me check the repo for the persistence layer paths (the 26 paths include CREATE files). I need to reprint the exact 26-path matrix. Let me look at the Mission doc to confirm the exact paths. I should read the Mission 04 doc.

Let me do parallel reads.

**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER\\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md",
  "limit": 120
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md, lines 1-120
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
[Output truncated. Continue reading with offset: 121]

**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\src\\quantforge_workbench\\job_controller.py",
  "offset": 150,
  "limit": 100
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\job_controller.py, lines 150-249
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
[Output truncated. Continue reading with offset: 250]

---

## Assistant

_Thinking:_

I need the 26-path list from the Mission. Let me search within the Mission doc for the allowlist table. The doc is long; read further offsets. Let me find where "paths" are listed. Use glob? No, better to read the doc in chunks around sections likely 6/7 (implementation boundaries). Let's read offset 121 onward maybe 200 lines.

**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\docs\\00_CONTROL_CENTER\\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md",
  "offset": 121,
  "limit": 200
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\docs\00_CONTROL_CENTER\QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md, lines 121-320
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
[Output truncated. Continue reading with offset: 321]

**Tool: read**

**Input:**
```json
{
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\src\\quantforge_workbench\\job_controller.py",
  "offset": 250,
  "limit": 100
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\job_controller.py, lines 250-349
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
[Output truncated. Continue reading with offset: 350]

---

## Assistant

_Thinking:_

I have the allowlist exactly. Now I need details of the launch code lines 350-382 and handlers 383-512, and job_center_page handler 240-280 and SESSION_NOTICE_TEXT. Also job_models states and INDETERMINATE shapes. Let me read those.

**Tool: read**

**Input:**
```json
{
  "limit": 40,
  "offset": 348,
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\src\\quantforge_workbench\\job_controller.py"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\job_controller.py, lines 348-387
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
[Output truncated. Continue reading with offset: 388]

**Tool: read**

**Input:**
```json
{
  "limit": 130,
  "offset": 383,
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\src\\quantforge_workbench\\job_controller.py"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\job_controller.py, lines 383-512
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
[Output truncated. Continue reading with offset: 513]

**Tool: read**

**Input:**
```json
{
  "limit": 70,
  "offset": 215,
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\src\\quantforge_workbench\\ui\\pages\\job_center_page.py"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\ui\pages\job_center_page.py, lines 215-284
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
[Output truncated. Continue reading with offset: 285]

---

## Assistant

_Thinking:_

I have sufficient source facts. I need job_models state transitions details and INDETERMINATE shapes, and job_center_page SESSION_NOTICE_TEXT. Let me read those two quickly.

**Tool: glob**

**Input:**
```json
{
  "pattern": "src/quantforge_workbench/domain/job_models.py"
}
```

C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\domain\job_models.py

**Tool: glob**

**Input:**
```json
{
  "pattern": "src/quantforge_workbench/ui/pages/job_center_page.py"
}
```

C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\ui\pages\job_center_page.py

---

## Assistant

**Tool: read**

**Input:**
```json
{
  "limit": 180,
  "offset": 1,
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\src\\quantforge_workbench\\domain\\job_models.py"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\domain\job_models.py, lines 1-180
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
[Output truncated. Continue reading with offset: 181]

**Tool: read**

**Input:**
```json
{
  "limit": 60,
  "offset": 1,
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\src\\quantforge_workbench\\ui\\pages\\job_center_page.py"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\ui\pages\job_center_page.py, lines 1-60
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
[Output truncated. Continue reading with offset: 61]

---

## Assistant

_Thinking:_

I have enough. I need SESSION_NOTICE_TEXT exact text and the page's "session-only" notice. Let me grep within job_center_page for SESSION_NOTICE_TEXT. No grep tool... only glob and read. I can read the file in chunks looking for it. Let me search by reading around lines 150-215 maybe. But it's not critical to quote exactly; I can refer to it. Still, better exact. Let me read 100-215.

**Tool: read**

**Input:**
```json
{
  "limit": 115,
  "offset": 100,
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\src\\quantforge_workbench\\ui\\pages\\job_center_page.py"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\ui\pages\job_center_page.py, lines 100-214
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
[Output truncated. Continue reading with offset: 215]

---

## Assistant

_Thinking:_

I need SESSION_NOTICE_TEXT definition, likely near line 80-100. Let me read 61-100.

**Tool: read**

**Input:**
```json
{
  "limit": 40,
  "offset": 61,
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\src\\quantforge_workbench\\ui\\pages\\job_center_page.py"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\ui\pages\job_center_page.py, lines 61-100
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
[Output truncated. Continue reading with offset: 101]

---

## Assistant

_Thinking:_

Now I have exact facts. Also need main_window guard lines 440-455 (close guard) — already known from summary. And the pyproject PySide6 pin. I could cite with confidence. Let me verify quickly pyproject and main_window guard lines to cite accurately, plus check whether application/ infrastructure dirs absent (I have prior evidence). Let me read main_window 430-460 and pyproject.

**Tool: read**

**Input:**
```json
{
  "limit": 35,
  "offset": 430,
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\src\\quantforge_workbench\\ui\\main_window.py"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\src\quantforge_workbench\ui\main_window.py, lines 430-455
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
  "limit": 60,
  "offset": 1,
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

Now I can produce the document. It must be thorough but coherent. I need to include all 16 sections, 22 ACs, 26 paths, tables, and correct technical design.

Let me carefully design Revision 7 content.

Key design points:

### Execution-entry latch

- A per-launch `threading.Event` instance, created on GUI thread by controller in `_launch_worker`, named `entry_latch`.
- Passed to worker constructor as a plain `threading.Event` — no DB/repo/service/controller/UI.
- Worker `run()` ordering:
  1. `self.started.emit(self._run_id)`
  2. `self._entry_latch.set()` — happens on worker thread immediately BEFORE callable invocation.
  3. try: result = callable()
  ...
- Note: The started signal is emitted before the latch set because M03 semantics require starting transition on GUI thread; the latch marks "callable entry imminent/entered". Actually order: "Worker sets latch immediately before invoking callable." If started is emitted first and queued, then latch set, then callable. Good.
- Because `threading.Event.set()` is atomic, and QThread's `run` executes in worker thread, the GUI thread may observe latch set at any time.
- Controller stores `_entry_latch: threading.Event | None`, plus `_worker_signals: set` or flags for terminal outcome observed. It must not treat isRunning false as proof.

Guarantees:
- If latch is set at any observation, the callable MAY have been entered; therefore never conclude "not started." Terminal signals or thread-finished with uncertainty resolution decide.
- If latch is not set, that alone does not prove non-entry either: the thread may not have been scheduled yet, or start() could raise before running. True non-execution requires: latch unset AND thread definitively not running/finished never started AND no started signal? Careful: started is emitted BEFORE the latch; so `started` received but latch unset means worker emitted started then... possibly has not yet set latch. So started received means the worker body began; callable may still be entered. So started signal must also forbid "definitely not started." Actually the user says "T10 permitted only when reliable evidence that the callable was never entered and the thread cannot subsequently execute it." Latch unset + thread finished + no started/terminal signals? But thread could have emitted started then been killed? No forced termination. If thread finished without any started signal and latch unset, then worker.run never ran (event loop may have exited before started). But with direct `thread.started.connect(worker.run)` and normal exec, run should execute. Cases of `thread.start()` raising: thread never starts; latch unset; that's reliable non-entry. If start() succeeds and thread finishes without started/latch, could be Qt event-loop quit timing? To be safe, require both started_seen == False and latch unset and thread not running after finished (or never started). Even then, ambiguity? There is a theoretical window between thread start and worker.run emitting started: if thread finished was observed, worker.run has ended or never ran. If it never emitted started, run was never entered (since started is first statement), so callable not entered. That's solid because emit is synchronous call into signal dispatch—well, `started.emit` on a queued connection returns after queueing; the emit call happened, so handler on GUI may be pending. Ah, but if emit happened, started_received may be false while queued signal pending. The GUI observes thread.finished (also queued) possibly before started queued signal? Queued ordering from same sender thread to same receiver thread is FIFO per connection, but signals from worker QObject vs thread QObject may be delivered in order? Both queued from worker thread; Qt queued events are appended to receiver thread's event queue; ordering between different senders on same thread generally preserves emission order. `thread.finished` is emitted after worker run returns, so started event queued earlier. But GUI can't strictly rely on cross-object ordering guarantees; Qt does deliver posted events in order they were posted for the same thread and receiver. Receiver for started is controller; receiver for thread.finished is also controller, posted from same worker thread. So started should precede finished. However, to be fail-safe we should not rely on it and use latch as primary. If thread finished and latch unset, then either run never entered, or run entered and... latch set happens before callable, so if run entered, latch is set (barring BaseException between emit and set? None; set can't fail). So latch unset + thread finished ⇒ run either never executed or executed only the emit line and then thread terminated before set? There is no reason for that; but if worker thread's event loop quit before invoking run, no emit. If run did begin, emit completes then set. Unless emit raised? emit is unlikely to raise. If emit raised, run aborts; latch unset; callable not entered. So latch unset + thread finished ⇒ callable not entered. That's the reliable non-entry evidence, provided latch is stored and observed on GUI thread after thread.finished. Good. But wait: memory visibility with threading.Event — Event uses a lock, so set()/is_set() are properly synchronized. Worker thread set, GUI reads; safe.

So T10 rule:
- Case A: `start()` raised before thread started → reliable non-entry (latch certainly unset since worker never ran). T10 allowed. Start-failed message WORKER_START_FAILED.
- Case B: thread ran, finished, latch unset, started_received false → T10 allowed (callable never entered). Start-failed message WORKER_START_FAILED? But if thread started and finished without running, that's worker start failed (never entered). Yes.
- Case C: latch set → T10 forbidden, ever. Wait for queued terminal signals; thread finished defers resolution.
- Case D: uncertain (latch unset but thread state queries fail / not finished and not running?) → bounded re-checks; never clear guard; if still uncertain after bounded checks, keep guard for process lifetime, fail-closed; block normal close; next startup recovery.

But user says T10 permitted only when "reliable evidence that the callable was never entered and the thread cannot subsequently execute it." Latch unset + thread finished satisfies both, since finished means cannot execute again (QThread can't restart). Good. Also start() raised → can't execute.

Need to be careful: In Case B, if `thread.finished` received and latch unset but the `started` signal handler is still pending? As argued, emit precedes set; if latch unset and finished, started emit may have happened? No—if started emit happened, set would have been called immediately after (unless BaseException in emit). Since emit returns normally, set follows. Could Qt's queued `started` event still be pending at the time finished is processed? Ordering suggests started delivered first, but if started event is pending and finished event is processed, that would violate FIFO. To be safe, don't make T10 depend on started_received. Define T10 allowed only when latch unset AND the thread is definitively finished (or never started) AND we have drained pending queued worker signals? Can't "drain" easily. Alternative: if latch unset and thread finished, classify as "never entered" and transition INDETERMINATE with a message that execution evidence is absent. But what if started was emitted and callable entered but latch set failed? Can't fail. So we are safe on callable non-entry. The message should not overclaim? The latch unset proves callable not entered, assuming code order. Yes, by construction latch set is the last statement before callable invocation. If run() executes past set, latch is set. So latch unset + thread finished ⇒ run never reached set ⇒ callable never invoked. Solid, barring catastrophic memory corruption. Fine.

But there is a subtlety: thread.finished is emitted when the thread's event loop finishes; but could the worker's queued `run` slot still be pending unexecuted and the event loop quit? If quit before run, run never entered → latch unset. If run executed, latch set. Good.

Also "thread has stopped but isRunning() false" — never use alone.

### State machine T1–T10

Existing: T1 PREPARED creation, T2 recovery PREPARED→INDETERMINATE, T3 PREPARED→RUNNING (started), T4 PREPARED→INDETERMINATE (completion without start), T5 RUNNING→PASSED, T6 RUNNING→FAILED, T7 RUNNING→INDETERMINATE (thread finished), T8 BLOCKED creation, T9? Maybe T9 = PREPARED/RUNNING→INDETERMINATE startup recovery of RUNNING, or T10 = PREPARED→INDETERMINATE no-entry classification. The prompt references T10 (PREPARED → INDETERMINATE). I'll define T1-T10 as:

- T1: insert PREPARED (new run, no from-state) — commit before launch.
- T2: startup recovery PREPARED→INDETERMINATE (stale, prior process).
- T3: PREPARED→RUNNING on worker `started` signal (only after commit).
- T4: PREPARED→INDETERMINATE on succeeded/failed signal without confirmed start (incomplete lifecycle evidence).
- T5: RUNNING→PASSED on succeeded with valid snapshot.
- T6: RUNNING→FAILED on failed.
- T7: RUNNING→INDETERMINATE on thread finished without terminal signal.
- T8: BLOCKED record creation (no worker).
- T9: startup recovery RUNNING→INDETERMINATE (stale).
- T10: PREPARED→INDETERMINATE for reliable non-entry (start() raised before thread start, or thread finished with entry latch unset and no worker lifecycle evidence).

Wait, T6: failed from RUNNING. Also T7 thread finished. Need T11 for deferred uncertainty resolution? User wants T1–T10 transactions only. We can fold deferred uncertain outcome into T10? But T10 is only for reliable non-entry when latch unset. For latch-set-no-outcome deferred resolution to INDETERMINATE, that's from PREPARED or RUNNING — the existing T4/T7 already cover transitions, but need explicit deferred rule. Maybe add "T4 (deferred variant)" and "T7 (deferred variant)" rather than a new transaction. However storage gate table must be consistent. Could define:
- T4b: PREPARED→INDETERMINATE when latch set, worker thread finished, no terminal signal after bounded deferred checks → outcome-unresolved (not "not started").
- T7: RUNNING→INDETERMINATE same but with started timestamp preserved.
But prompt says "T1–T10 transactions". We can keep exactly 10 and treat T4/T7 as encompassing both immediate and deferred. The correction matrix explains that the prior T10 was split: T10 is now strictly non-entry; latch-set uncertainty uses T4/T7 with deferred resolution.

Hmm. Better: define 10 transaction IDs and note T4 and T7 each have two trigger variants (worker lifecycle evidence incomplete; deferred outcome-unresolved after bounded checks). That's coherent.

Legal transitions remain unchanged (ALLOWED_TRANSITIONS). T2/T9 startup recovery.

### Uncertain-thread liveness policy — exact

- Re-check schedule: initial check on the turn the anomaly is detected; then QTimer.singleShot checkpoints at +100 ms, +500 ms, +1500 ms (cumulative absolute offsets 100, 500, 1500 after detection). Bounded, max 4 probes including initial.
- At each probe, gather evidence: `entry_latch.is_set()`, `thread.isRunning()`, `thread.isFinished()`, `worker.started_seen`, `terminal_outcome_seen`, and (via thread finished signal) state.
- Evidence that clears uncertainty:
  - terminal signal received (succeeded/failed) → resolve via existing T5/T6/T4; clear on thread finished.
  - `thread.finished` received with latch unset → reliable non-entry → T10; message start-failed.
  - `thread.finished` received with latch set and no terminal outcome → outcome-unresolved → T4/T7 deferred INDETERMINATE with outcome-unresolved message; guard stays until thread finished event (which has arrived) and cleanup completes.
- If worker signal arrives during the bounded window, process it normally, cancel remaining probes (guarded by a generation token / run_id check).
- If no worker signal arrives and probes show thread not finished → cannot determine liveness; retain guard for process lifetime; no normal close; page shows fixed uncertainty message; no retry; next process start T2/T9 recovery of committed PREPARED/RUNNING.
- If thread state query raises (RuntimeError from deleted C++ object) → treat as uncertainty, not as proof of non-execution; retain guard if no reliable evidence.
- Probes are read-only; never call terminate(), delete, quit the thread based on probes? `_quit_worker_thread()` only after terminal outcome. For truly stuck thread, no safe close.
- MainWindow close guard unchanged: `is_active()` returns true while `_active_run_id` is not None; event.ignore() and message. So close is deferred indefinitely → fail-closed.
- Fixed message: page/status bar shows e.g. "The diagnostics worker's execution outcome could not be determined. Normal close is blocked while the worker may still be running. Close the application externally only as a last resort; the next startup will mark the run INDETERMINATE." Label it as UI text constant in job_center_page (allowed path). Since direct abort is not safe, state limitation.

But note: the user says "If safe normal close is impossible while execution remains uncertain, state this limitation explicitly and define the fail-closed recovery policy." So we do.

### Summary validation

SQL (job_runs DDL CHECK):
```
CHECK (length(summary) BETWEEN 1 AND 512)
CHECK (instr(summary, char(0)) = 0)
```
Note `length()` counts characters for text, `instr()` finds NUL. Character semantics: SQLite length(text) returns number of characters (not bytes), so em dash counts 1. Keep 1–512.

Python validation before SQL: in sqlite_job_run_repository serialization/validation layer:
```
if not isinstance(summary, str): raise
if "\x00" in summary: raise ValueError
if not (1 <= len(summary) <= 512): raise
```
Note Python len counts code points; SQLite length counts Unicode characters; astral characters? SQLite length counts characters per code point? SQLite's length(X) for text returns number of characters, counting UTF-8 code points (actually number of characters prior to first NUL? SQLite `length` on text stops at NUL! Important!). SQLite docs: For text, length(X) returns the number of characters (not bytes) prior to the first NUL character. So `length(summary)` with embedded NUL would undercount and could pass length check. That's exactly why instr NUL check is needed. And because `length` stops at NUL, a value like `'A' || char(0) || <511 chars>` might pass length 1. Hence NUL CHECK is essential. Also note SQLite `length()` on text counts characters, so em dash 1, Unicode fine. But astral? SQLite counts "characters" as Unicode code points? It counts characters, which for UTF-8 is code points. Python len also code points. Fine.

Order of checks: NUL check first (or both guarded). `instr(summary, char(0)) = 0` alone with NULL? summary NOT NULL. If summary is NULL, CHECK evaluates NULL → passes in SQLite (CHECK passes unless false). So NOT NULL constraint required. Include `summary TEXT NOT NULL`.

Python pre-check must reject `\x00` via `"\x00" in summary`.

Also, do not add `length(CAST(summary AS BLOB)) = length(summary)`, because that rejects Unicode (em dash is 3 bytes) — that was R6's exemption. Record that.

Note: `char(0)` in SQLite produces a text value containing U+0000; `instr` searches it. Good.

Also note `instr()` is case-sensitive and works on text.

Tests as requested, in `tests/workbench/test_job_run_persistence.py` (CREATE path) — the prompt says add tests? The user listed summary tests but didn't specify path; allowed CREATE path `tests/workbench/test_job_run_persistence.py`. Worker race tests in `tests/workbench/test_job_controller.py` (MODIFY). Fine.

### UI notification contract

Current M03 has `start_run()` returning JobRun and the page calls it ignoring return. Revision 6 apparently added `start_failed = Signal(str)` and page also used return value.

Revision 7: single owner = `start_failed(str code)` signal emitted on GUI thread by controller. `start_run()` retains its public return contract (a JobRun record for every attempt) but its return value is never used by the page to display a message. The page connects `start_failed` to a slot that renders exactly one message into a dedicated label (e.g., `QStatusBar`? Better page-level label). Actually page currently has no message label. Allowed to modify job_center_page. Add a `QLabel` `job_run_notice` placed near the task card/history, hidden by default, showing one message at a time. It's not a new nav entry or button; one-button requirement unchanged.

Wait: "Preserve ... Unchanged memory-only SESSION_NOTICE_TEXT." So SESSION_NOTICE_TEXT remains exactly the same text and still displayed. The new error notice is separate, and not persisted.

Codes and messages:
- `blocked_active` / `blocked_precondition`: M03 start_run returns BLOCKED record; message `START_REJECTED_MESSAGE` ("A diagnostics run is already active...") or precondition message. Is this "start_failed"? Emitting start_failed for BLOCKED could be okay, but M03 page currently doesn't show blocked message. To avoid changing M03 behavior beyond M04 needs, define:
  - `start_failed` codes: `PREPARED_PERSISTence_failed`, `WORKER_START_FAILED`, `WORKER_START_UNCERTAIN`. Plus `blocked` maybe not part of start_failed. Keep M03 BLOCKED behavior unchanged (record visible in history, no popup).
- PREPARED persistence failure: no worker launched; controller creates no persisted record? Initial insert failure → run not persisted; fail closed. Message distinct: "The run was not started because its initial record could not be saved." Code `PREPARED_PERSIST_FAILED`. It should not be conflated with worker start failure.
- Worker start failure: `WORKER_START_FAILED` — thread.start() raised before entry, or thread finished without entry (latch unset) → run was not executed; message says the diagnostics task could not be started.
- Worker start uncertain: `WORKER_START_UNCERTAIN` — start attempted, latch unset but no reliable thread-finished evidence within bounded checks; message says execution state could not be confirmed and the run is retained as active/uncertain.
- Outcome unresolved: `WORKER_OUTCOME_UNRESOLVED` — latch set, thread finished, no terminal signal; message says the task may have run but its result could not be confirmed; run is INDETERMINATE.

Maybe codes map to four messages:
- `PREPARED_PERSIST_FAILED` → `PREPARED_PERSISTENCE_FAILED_MESSAGE`
- `WORKER_START_FAILED` → `WORKER_START_FAILED_MESSAGE`
- `WORKER_START_UNCERTAIN` → `WORKER_START_UNCERTAIN_MESSAGE`
- `WORKER_OUTCOME_UNRESOLVED` → `WORKER_OUTCOME_UNRESOLVED_MESSAGE`

The page's handler:
```
def handler(...):
    self._controller.start_run(job_id=job_id)  # return value intentionally unused
```
and in `__init__`: `self._controller.start_failed.connect(self._show_run_notice)`.
`start_run()` returns the latest JobRun for compatibility/tests but no UI display branch. Also JobCenterPage must not emit duplicate messages on `history_changed`.

Potential issue: the page is constructed with a controller injection; tests `test_job_center_page.py` are unmodified and expect certain behavior. Since we can't modify those tests, the page must keep the handler signature and not break existing expectations. Adding a signal connection is internal; if injected controller lacks `start_failed` (e.g., a stub), AttributeError. Existing tests may inject a stub controller with only `registered_jobs`, `history_changed`, `start_run`? Need to be careful: unmodified `test_job_center_page.py` might inject a fake controller. To preserve compatibility, connection should be guarded:
```
start_failed = getattr(self._controller, "start_failed", None)
if start_failed is not None:
    start_failed.connect(self._show_run_notice)
```
But production controller always has it. However, that guard is a code smell but harmless. Better: tests instantiate real JobController? Unknown. Since we cannot read the test now? We can read `tests/workbench/test_job_center_page.py` but per instructions it must remain unchanged; reading is allowed. Let me inspect to ensure design compatibility. It's not sensitive. Let me read it. This is important for the "no modification" constraint. I'll read.

Also `tests/workbench/test_ui_smoke.py` is MODIFY, so page changes may require updates there? It's allowed.

Let me read the page test to check controller stub usage.

**Tool: read**

**Input:**
```json
{
  "limit": 160,
  "offset": 1,
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\tests\\workbench\\test_job_center_page.py"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\tests\workbench\test_job_center_page.py, lines 1-160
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
[Output truncated. Continue reading with offset: 161]

---

## Assistant

_Thinking:_

Tests use the real JobController with injected jobs. So `start_failed` signal exists on the controller and connection is fine; no stub. Good—no need for getattr guard, but adding a signal to the controller is backward compatible. Existing page tests won't be affected because they don't assert absence of a notice label; but they may use findChild counts? Let's check for object names and page widget counts / all QLabel checks. Read more.

**Tool: read**

**Input:**
```json
{
  "limit": 200,
  "offset": 160,
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\tests\\workbench\\test_job_center_page.py"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\tests\workbench\test_job_center_page.py, lines 160-359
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
[Output truncated. Continue reading with offset: 360]

---

## Assistant

_Thinking:_

Important: test at line 226 asserts exactly one QPushButton on page and no QProgressBar/QCheckBox. Our added notice label is a QLabel, fine. But test at line 235 collects all QLabel text and asserts banned substrings absent. Our notice label empty by default is skipped (`if label.text()`), fine. New message text must avoid "%", "throughput", etc. Messages must not contain "%" or banned words. Keep messages plain and avoid "success rate" etc. Also test line 272 asserts no em dash in the timestamps field; unrelated. But the new notice label isn't part of `job_run_times_0`.

Adding a label is safe for exactly one button test. Good.

Also test line 341 asserts blocked second start yields 2 rows and no duplicate row; our single-owner notification shouldn't add rows. Fine.

But careful: if `start_failed` emits for BLOCKED, the message label would display something during `test_blocked_second_start_is_displayed`; it doesn't assert label absence. But to preserve M03 BLOCKED behavior, do not emit start_failed on BLOCKED. Good.

Also test `test_failed_run_shows_safe_class_name_only` scans all QLabel text for "Traceback"; our messages never include. Fine.

Now check whether any test asserts the page has only the existing labels or exact label count—no.

### Worker race tests in test_job_controller.py

Need to list deterministic tests. Existing file allowed MODIFY. Tests should be planned/not executed. Include:
- fast worker completes before GUI processes queued signals: callable returns immediately; block GUI thread? Deterministic approach: call `controller.start_run()` then do not process events; wait on a `threading.Event` set at the end of the callable; assert latch set; assert thread already not running; assert history state still PREPARED (queued signals unprocessed); then process events; assert final PASSED, not INDETERMINATE, and no "not executed" message.
- latch set while thread stopped: same but inspect controller internal? Avoid testing private? Could use a public introspection? Tests can use private. The design may expose `execution_entered(run_id)`? Better not add public API beyond allowlist; private attribute access is acceptable in unit tests but brittle. We can define a controller-internal helper `_entry_latch` and test via `controller._entry_latch.is_set()`. Or design a small `ExecutionEntryLatch` class? Not necessary. Could add a public read-only method `execution_entry_observed(run_id)`? That is a product API expansion, but within existing controller file and bounded. Maybe simplest: test behavior, not internals, except where required. The required test "execution-entry latch is set while the thread has already stopped" implies observing latch; tests may inspect private.

- `thread.start()` raises after Worker entered its callable: tricky: start() can only raise before thread runs. "after the Worker has entered its callable" is contradictory for a synchronous start() failure. Perhaps simulate: subclass/monkeypatch QThread.start to start the thread and then raise? That yields thread running while start_run sees exception—exactly the dangerous case. Plan: patch `_launch_worker`'s QThread factory? There's no injection seam. Could patch `quantforge_workbench.job_controller.QThread` with a fake whose `start()` calls the real start then raises, or a deterministic test double emulating thread lifecycle. But test must be in allowed path; changing production API to inject a thread factory would expand capability? A private test seam in controller may be acceptable but adds design surface. Alternatively test the state machine helper directly: invoke `_handle_launch_failure` with latch set and assert no "not started" transition. But the requirement says test start() raises after Worker entered callable. We can plan a test using a patched `QThread.start` that sets the latch manually? That's not real. Better design a small private state-decision function `_classify_no_outcome(...)` and unit-test it with latch true/false, start-raised flags. And an integration test with a QThread subclass? Since QThread is instantiated inside `_launch_worker`, tests can patch the module symbol `QThread` with a wrapper class that delegates to a real QThread but raises after starting, with `wait()` to ensure callable completion. Qt classes can be subclassed. Plan:

```
class StartThenRaiseThread(QThread):
    def start(self):
        super().start()
        # wait until worker entered callable via latch
        ...
        raise RuntimeError("simulated start failure")
```
But `_launch_worker` connects things and stores the thread, then calls `thread.start()`, which raises; controller's failure handler sees latch set and must not T10. The wrapper can wait on the latch (passed to worker) but the test doesn't have it until `_launch_worker` creates it. Could signal via callable: test callable waits on an event, wrapper waits for a "callable entered" event set by test callable, then raises. This is deterministic. It's a bit intricate but feasible within tests. However, patching module-level `QThread` also affects signal connections? Wrapper subclasses QThread, so fine.

But the catch: `_launch_worker` stores `self._thread = thread` before `thread.start()`. If start raises, code must handle. With latch set, defer to thread.finished/terminal signals. The wrapper's `start` raises on GUI thread after the worker has started; the worker continues. The controller's except path records `start_failed`? It must not emit false failure; it should wait. The test then pumps until terminal signal; assert PASSED, no T10, no start-failed message. Good.

- `thread.start()` raises before Worker enters callable: fake QThread whose start immediately raises, never running. Latch unset; T10 allowed; record PREPARED→INDETERMINATE? Wait, if start failed before entry and no persisted terminal? The run must be resolved to INDETERMINATE (T10) because PREPARED is nonterminal and no execution. Or it could be FAILED? M03 allows only RUNNING→FAILED, so INDETERMINATE is correct. Message WORKER_START_FAILED. Note: T10 means PREPARED→INDETERMINATE. The summary should say start failed, not "did not execute"? Actually it's truthful to say the task was not started. But summary text `INDETERMINATE_SUMMARY` maybe generic. UI message can say "could not be started". The user explicitly says avoid false "not executed" when latch set; when latch unset + never started, saying not executed is true.

- QTimer runs before queued worker signals: schedule a zero-timeout singleShot before/after start; pump in controlled order. Deterministic-ish. Plan: start run while blocking GUI in a nested loop? Hmm. We can test that the recovery probe does not transition while latch is set even if `thread.isRunning()` false and signals are queued. Use `QCoreApplication.processEvents` only for timer events? Hard to deterministically process timers before queued signals. Could directly invoke the probe slot before processing queued events; since signals are queued, calling the probe method directly simulates timer callback. That's deterministic. Plan a direct-call test of `_probe_uncertain_thread` with latch set, state PREPARED, thread finished → assert no T10, deferred resolution only after outcome drain.

- Actual PASSED/FAILED/INDETERMINATE outcomes not overwritten by T10: parametrized.
- No false WORKER_START_FAILED_MESSAGE after actual execution: connect to signal, capture codes; fast worker; assert no start-failed code.
- No false "not executed" when latch set: assert final summary != a "not started" summary; assert no T10 summary.
- Collector call count zero for genuinely never-entered Worker: fake start-raises thread; assert calls empty; assert INDETERMINATE record.
- No concurrent second Worker: while first active, second start returns BLOCKED and no new thread/latch; assert `_thread` identity unchanged and callable count 1.
- No leaked active identity/thread/worker refs after known failure: after start-raises-before-entry, pump, assert `is_active()` false, `_thread is None`, `_worker is None`, `_entry_latch is None`. For latch-set-but-no-outcome deferred case, after thread finished + deferred resolution, cleanup clears refs; if unresolved/stuck, assert refs retained and is_active true (fail-closed) — test should not leave a thread. Use a fake thread that reports finished but no signals? Then cleanup can happen safely.

Fault injection: use fake QThread and fake worker? Tests can monkeypatch module symbols. Need to be careful about not leaving real threads.

### Conventional transaction sequences

T1 initial PREPARED insert + `job.prepared` audit in one transaction; commit before launch.
T2 startup recovery for PREPARED + `job.recovered_indeterminate`; T9 for RUNNING similarly.
T3 `started`: update row PREPARED→RUNNING, set started_at, summary RUNNING_SUMMARY, audit `job.started`.
T4 completion without start: PREPARED→INDETERMINATE + `job.finished` audit; deferred variant on outcome unresolved.
T5 PASSED: RUNNING→PASSED + result JSON + duration + `job.finished`.
T6 FAILED: RUNNING→FAILED + safe error class + `job.finished`.
T7 thread finished: RUNNING→INDETERMINATE + `job.finished`; deferred variant.
T8 BLOCKED record: insert BLOCKED row + `job.blocked` audit, no worker. Note M03 in-memory BLOCKED record now persisted; transaction.
T10 reliable non-entry: PREPARED→INDETERMINATE + `job.finished` (or `job.finished` with outcome never-started) audit. Exactly four `job.finished` pairs must remain: T4, T5, T6, T7 — plus T10? Wait "exactly four `job.finished` pairs." Which four? Probably PASSED, FAILED, INDETERMINATE via T4/T7? Let's think: M04 event types include `job.finished` single type, emitted for terminal job outcomes. There are four terminal non-BLOCKED outcomes? PASSED, FAILED, INDETERMINATE (T4, T7, T10 all INDETERMINATE). "Exactly four `job.finished` pairs" likely refers to AC/matrix pairs: job.finished + audit row for PASSED, FAILED, INDETERMINATE (lifecycle), recovered? Hmm.

From the prior context: "Exactly four `job.finished` pairs" in R6 invariants. Possibly they define four terminal transitions that write `job.finished`: T4 (PREPARED→INDETERMINATE), T5 (RUNNING→PASSED), T6 (RUNNING→FAILED), T7 (RUNNING→INDETERMINATE). Recovery uses `job.recovered_indeterminate`, not `job.finished`. T10 (non-entry) would then add a fifth pair, violating the invariant. This is a critical consistency issue!

Let's infer from M03/M04: event types include `job.finished` and `job.recovered_indeterminate`. "Exactly four `job.finished` pairs" perhaps means four persisted event/audit pair cases. If T10 is PREPARED→INDETERMINATE for start failure, what audit event? Could use `job.finished` too, making five. To preserve exactly four, maybe T10 is not a separate terminal pair but reuses T4's `job.finished` pair (same transaction shape). "Pairs" might mean (state row update, audit event) are one atomic pair; all transitions are pairs. Hmm.

The prompt says: "Keep unchanged: ... Exactly four `job.finished` pairs." So Revision 7 must not increase the count. In R6, T10 existed already (PREPARED→INDETERMINATE non-entry). So the four `job.finished` pairs presumably already account for T10 or classify it under a different event. Let's design explicitly:

Four `job.finished` emission sites:
1. T4: PREPARED→INDETERMINATE (completion without start / start never entered?).
2. T5: RUNNING→PASSED.
3. T6: RUNNING→FAILED.
4. T7: RUNNING→INDETERMINATE (thread finished without outcome).

Then T10 must NOT emit `job.finished`; it emits `job.blocked`? That would be semantically wrong (blocked means not started due to guard). Or `job.prepared`? No. Maybe T10 is a sub-case of T4: both PREPARED→INDETERMINATE, same pair, so the count stays four. Define T4 as "PREPARED→INDETERMINATE with `job.finished`" covering (a) completion signal without confirmed start, (b) reliable non-entry T10 classification. T10 is the decision/trigger, T4 is the transaction. That preserves four `job.finished` pairs while keeping T10 as a named transition trigger. This is elegant: T10 is not a distinct persistence transaction; it resolves through T4.

Similarly deferred uncertainty from PREPARED uses T4, and from RUNNING uses T7.

So transaction table: T1, T2, T3, T4 (includes T10 trigger), T5, T6, T7, T8, T9, T10? If T10 isn't a transaction, we can't list it in "T1–T10 transactions." We can list T10 as "resolution trigger, persisted via T4; no separate transaction/pair." The prompt asks "Complete transaction sequences" and "Storage gate transition table"; not necessarily T1-T10 all distinct transactions. The checkpoint says "T1–T10 transactions" but I can define T10 as trigger mapped to T4. Better to be explicit.

Alternative: Four `job.finished` pairs could be T5, T6, T7, T10 and T4 uses... no, T4 is PREPARED→INDETERMINATE from succeeded without start. It must record something. Could be `job.finished` too. So five. Unless T4 is considered same site as T10 (both PREPARED→INDETERMINATE). Yes, fold.

So define:
- T4 (PREPARED→INDETERMINATE) is the single `job.finished` pair for all PREPARED-terminal resolutions, triggered by either incomplete completion evidence or T10 non-entry.
- T5, T6, T7 are the other three. Exactly four pair sites.

Recovery T2/T9 use `job.recovered_indeterminate`.

Good.

### Storage gate table

Columns: Gate, When, Required preconditions, Allowed next state, Write set, Failure behavior.

- G0 startup: DB open/migrate; fail closed exit nonzero.
- G1 PREPARED commit before launch.
- G2 worker launch only after T1 commit.
- G3 terminal transition commit (each signal) atomically with audit.
- G4 recovery at startup.
- etc.

Maybe a table of transitions with `From`, `Trigger`, `To`, `Audit event`, `Condition`, `On failure`.

### 22-AC matrix

Need all 22 ACs with R7 status "PLANNED / NOT EXECUTED" and design coverage references. Keep IDs and text abbreviated but exact enough. Evidence status: NOT EXECUTED for all. AC-019 baseline 205 tests: careful — the Mission text says 205-test suite; current repository may have more. We must not claim count. State "baseline count re-established at execution; Mission text references 205; not independently verified in this read-only plan." Actually, we can say the declared baseline is 205 per Mission §5 AC-019; current count unverified.

### 26-path matrix

Reprint exact list with operation, purpose for M04, R7 touch notes. 20 CREATE + 6 MODIFY.

Need to note which files carry the latch/summary/UI changes:
- MODIFY job_controller.py: latch, state machine, start_failed signal.
- MODIFY job_center_page.py: notice label, signal connection, no return-value branching.
- MODIFY job_run persistence create file: summary validation/schema.
- sqlite_migrations.py: CHECK constraint.
- sqlite_job_run_repository.py: Python pre-validation, transactions.
- app.py / workbench_services.py: composition, recovery before QApplication? Wait "Production persistent-service composition before QApplication." app.py composes DB/migrations before creating QApplication. Note.
- tests: test_job_controller.py race tests; test_job_run_persistence.py summary tests; test_sqlite_database.py schema/trigger tests; test_workbench_services.py composition fault injection; test_ui_smoke.py page notice.
- main_window.py modify: preserve close guard; perhaps no change needed? It's in allowlist but maybe not necessarily changed. The 26 paths are "may be changed"; not all must change. Mission says exactly 20 CREATE + 6 MODIFY paths allowed. CREATE all presumably new. MODIFY may or may not change everything, but likely all six need some change (app.py composition, controller, main_window maybe status message for uncertainty? job_center_page, test_job_controller, test_ui_smoke). main_window might need an uncertainty status message or no change. We can specify a minimal change: `JOB_CLOSE_GUARD_MESSAGE` stays unchanged; no main_window behavior change required by R7, but M04 composition may require injecting services. Actually main_window needs a storage status indicator? Mission 3.7 says expose storage status separately. Likely main_window changed to show storage status. Not central here.

### Failure matrix

Enumerate failure modes:
F1 DB open fail → exit nonzero.
F2 migration fail → rollback, exit nonzero.
F3 newer schema → reject, exit nonzero.
F4 T1 insert fail → no worker, no run persisted, message prep-persist failed, call count 0.
F5 audit write fail in T1 → rollback, no worker.
F6 worker start() raises before entry → latch unset, T10→INDETERMINATE via T4, message start failed.
F7 start() raises after entry (latch set) → never T10; await terminal; if outcome arrives, T5/T6/T4; else defer.
F8 fast completion before queued signals → latch set; process signals; T3 then T5; never T10.
F9 terminal persistence transaction fails after actual outcome → in-memory outcome retained, NOT SAVED, storage DEGRADED, disable further mutations, warning; no false persisted claim.
F10 thread finished with latch set, no outcome → deferred outcome-unresolved INDETERMINATE via T4/T7; message.
F11 thread state query fails / stuck → bounded probes, guard retained for process lifetime; close blocked; next startup recovery.
F12 collector raises → failed signal, RUNNING→FAILED, class name only.
F13 malformed snapshot → INDETERMINATE, no result.
F14 duplicate/stale signals → ignored, terminal never rewritten.
F15 second start while active → BLOCKED record persisted T8, no second worker.
F16 summary with NUL → rejected at Python and SQL; no truncation.
F17 summary 0 or >512 → rejected.
F18 settings invalid → rejected, previous value.
F19 audit update/delete → trigger rejects.
F20 restart with stale PREPARED/RUNNING → T2/T9 recovery.
F21 close during active/uncertain → blocked by unchanged guard.
F22 no silent memory fallback.

### Stop conditions and future gates

- Any 27th path, new dependency, schema version, table/index/trigger beyond approved, QThread.terminate/delete, auto-retry, cancellation, timeout, second worker, UI duplicate ownership, summary truncation/coercion, changing M03 transitions, DB access from worker, MCP integration, Demo/Live.
- Gates: G1 baseline verification (HEAD, clean tree, 20 CREATE absent, 6 MODIFY present, Python/PySide6/pip check, full baseline) before implementation; G2 implementation review; G3 tests; G4 Windows GUI AC-020; G5 Owner technical acceptance; G6 closeout; G7 separate Workbench MCP gate; no trading.

### Consistency review

Address internal consistency:
- T10 is trigger resolved via T4; preserves four `job.finished` pairs.
- Latch set forbids "not started" classification in all paths.
- Latch unset + finished is the only non-entry evidence besides start() raise; isRunning alone never.
- Deferred resolution doesn't overwrite terminal; generation/run_id guards.
- `_on_thread_finished` must not clear active identity before deferred resolution is complete? It currently clears. Revision 7: if latch set and no outcome, schedule bounded probes; do NOT resolve T7 immediately and clear; after probes/deferred timeout, resolve and clean. But thread.finished means thread is done and cannot execute further, so no "may still execute" concern once finished. Wait: latch set + thread finished means callable was entered and thread ended, but queued succeeded/failed signals may still be pending (emitted before thread end). Therefore we must not overwrite with T7 before processing pending terminal signals. Defer T7 until the queued events have been drained/processed. Once thread finished is handled, pending signals from that thread should already be queued ahead (same receiver ordering). But to be safe, defer by one event-loop turn (QTimer.singleShot(0)) or bounded window, then if no terminal signal, resolve T7. This is the "outcome unresolved" case. Since thread cannot execute after finished, retaining active guard until deferred resolution completes is enough; no indefinite uncertain liveness needed if isFinished true. The indefinite guard is only when thread state cannot be established / not finished. Good distinction:
  - thread.finished received: liveness known dead; only outcome may be pending. Defer one turn or bounded 100/500/1500? Simpler: defer via singleShot(0) + one 250 ms probe? Define: after `thread.finished` with latch set and no terminal outcome, schedule a single deferred resolution at +0 and a confirmation at +250 ms; if no terminal outcome by then, T7/T4 INDETERMINATE outcome-unresolved. Terminal signals cannot arrive later than thread finished, but queued delivery should occur by then.
  - no thread.finished and state queries fail/unknown: bounded probes at 100/500/1500; retain guard if unresolved.

- Cleanup: `_on_thread_finished` currently resolves nonterminal→INDETERMINATE and clears. R7 changes:
  - On thread finished:
    - capture run_id, elapsed, thread, latch.
    - if a terminal outcome was already applied, clear refs.
    - if latch unset → no entry → T10 via T4; clear.
    - if latch set and terminal pending → defer; do not transition yet; do not clear active identity until deferred resolution.
    - if latch set and no terminal → schedule deferred probes, then T4/T7 outcome-unresolved; clear after.
  - However, thread.finished handler is itself the signal that thread ended; if we defer cleanup and keep strong refs, fine.
  - `_worker = None` only after deferred resolution; note worker C++ object may be deleted via deleteLater before then; do not touch worker, only latch/thread Python refs.

- UI notification generation guard: messages only for the current run_id and only once per code; page resets notice on new run start? Define: controller emits start_failed exactly once per failed start; page replaces text. No duplicate due to return value. For a successful start, no start_failed; page leaves previous notice? Better clear notice on `history_changed` when a new PREPARED/RUNNING run appears? That could be a second UI behavior. Simpler: on each successful `start_run`, controller emits `run_started`? Not in scope. The page's run handler can clear the notice before calling start_run (only one line, no duplicate message). That's allowed and doesn't branch on return. Define handler: `self._clear_run_notice(); self._controller.start_run(job_id=job_id)`. But modifying handler is okay. Yet "one notification owner" refers to failures, not clearing. Fine.

- The `start_failed` codes must not be persisted; memory only. They contain no paths/secrets.

- Emitting `start_failed` while `start_run()` executes: signal direct connection same thread, page updates immediately. `start_run()` returns record. No duplicate.

- For T1 persistence failure: is `start_failed` enough? M04 adds DB; controller must have repository injected (optional `None` for M03 tests). Design: `JobController(..., repository: JobRunRepository | None = None, ...)`. If repository is None (unit tests/M03 fallback?), that's silent memory-only? Must not allow in production. Mission says no silent memory fallback. So production composition must always inject; `repository=None` only permitted in explicit test mode? Better: controller requires a persistence port; but existing M03 tests instantiate `JobController(jobs=...)` without repository, and test_job_controller.py is allowed to modify, test_job_center_page.py is NOT. Existing page tests instantiate `JobController(jobs=(...))` with no repository and expect in-memory operation. If we make repository mandatory, those unmodified tests break. Critical constraint!

We cannot modify `tests/workbench/test_job_center_page.py`. It uses `JobController(jobs=(...))` and expects runs to work. Therefore the controller must retain a default in-memory mode when no repository is injected. Is that a "silent memory fallback"? It's not a fallback from a failed DB; it's an explicit test seam/default construction. Production composition must inject the repository. Document: default `repository=None` preserves M03 unit-test seam; production `app.py` always injects the persistent repository; the application fails closed if composition cannot provide it; no runtime degradation to memory after a DB failure. Also add an explicit `persistence_required` flag? If true, controller refuses to run without repository. Production sets it. But that's API surface. Alternatively, `workbench_services` constructs controller with repository and app verifies. Enough.

Race tests in test_job_controller can use no repository (in-memory), focusing on thread/latch. Summary tests use repository directly.

But wait: with no repository, T1 commit doesn't exist; state transitions in memory. The latch logic same. Fine.

Need to design persistence interface with methods used by controller:
- `create_run(run)` transaction T1 (insert + audit).
- `transition(run, audit_event)` atomic T3-T7.
- `create_blocked(run)` T8.
- Recovery service at startup.
If persistence fails on T1: no run record in memory? M03 creates in-memory record then launches. M04: attempt persistence first; if fails, do not append an in-memory record? The operator should see error; no fabricated persisted/unsaved record. Could append an in-memory INDETERMINATE? That might imply a run that never happened. Better: no history record, `start_failed(PREPARED_PERSIST_FAILED)`, return a transient JobRun? `start_run()` contract returns JobRun. Could return a non-appended record marked NOT SAVED? That adds complexity. Define: on T1 failure, return the constructed PREPARED record but do not append to history and do not launch; emit start_failed. Hmm, returning a PREPARED record that was never persisted/active could confuse. Alternatively return the last state? Signature `-> JobRun`. Could raise? No, UI must show clear error. I'd define: return an immutable "not started" record with state INDETERMINATE? But INDETERMINATE implies execution unknown; it's actually known not started. M03 has no NOT_STARTED state and we can't add one. BLOCKED? That's for guard/precondition. T10 uses PREPARED→INDETERMINATE. But no row persisted. The return value is not displayed. To keep simple: on T1 failure, return the constructed PREPARED record (not appended, not active), and emit start_failed. Document that the page ignores the return. Tests can assert `is_active()` false and history empty. The Mission requires initial persistence failure prevents execution; it doesn't mandate a history row. This is fine and avoids adding state. Maybe better: return a BLOCKED-style record? No, persistence failure is not a job-state outcome. Keep PREPARED transient return with a docstring "return value is diagnostic only; not persisted and not appended."

But "Every real Job record... persist" — if persistence failed, there is no record. Fine, operator sees error. AC-018 fail closed.

What about T3–T7 transaction failures: keep in-memory actual outcome, mark NOT SAVED. JobRun has no persistence status field in M03; adding one modifies `domain/job_models.py` which is NOT allowlisted. Mission AC-011 says preserve actual in-memory task outcome, mark its persistence state as NOT SAVED. How without changing JobRun? Could keep a controller-side map `_unsaved_run_ids: set[uuid.UUID]` and expose `persistence_state(run_id)` to UI, plus storage health. JobRun remains unchanged. Page can show "NOT SAVED" via controller query. This is allowed (job_controller, page, services). Important: do not modify job_models.py. Document explicitly. Add to AC matrix mapping.

Also, `summary` DDL check is in migrations; `sqlite_job_run_repository` Python validation. Good.

### M03 transition invariants

T10 uses PREPARED→INDETERMINATE, legal. Never PREPARED→PASSED/FAILED. Succeeded from PREPARED → INDETERMINATE. Failed from PREPARED → INDETERMINATE. RUNNING terminal only as allowed. No rewrite of terminal. BLOCKED terminal. `INDETERMINATE` terminal.

### Job IDs and UUID

Canonical UUID validation stays (`uuid.UUID(run_id_text)`), no change.

### Application/Domain imports

No `ui.navigation` import from Application/Domain. Settings service validates nav IDs? Mission says internal value validated against existing navigation IDs; to avoid importing UI, define an allowlisted tuple in domain/settings.py matching NAV_ITEMS IDs, with a consistency test in test_ui_smoke or test_workbench_services asserting equality. But this is prior plan invariant; keep. Application must not import ui.navigation. Good.

### DiagnosticsSnapshot codec

Application-level codec (not infrastructure? "Application-level DiagnosticsSnapshot codec"). Keep.

### Audit all-or-nothing reads

Keep.

### Composition before QApplication

`app.py` opens DB/migrates/composes services before creating QApplication; on failure show native error / stderr and non-zero exit. No Qt UI before DB? "Show a safe startup error" — could use ctypes MessageBox? That's OS-specific. Prior plan likely defined. We just preserve.

### CI debt separate record

Latest supplied run `48848341068` / #211 COMPLETED / FAILURE, nine broken links from `session-77b59800-e549-4bc9-bd67-2f1313acdd69.md`. No newer run supplied for HEAD `55fb8c9...`; CI not PASS. Must be recorded separately as pre-existing debt, not caused by M04, no workflow edits allowed. Exact evidence label: HISTORICAL / UNVERIFIED (as supplied). I should be careful: the summary says "latest supplied run was 48848341068 / #211 COMPLETED / FAILURE, nine broken links..." Treat as historical user-supplied, not independently verified. Current date Dec 14, 2026. We cannot access CI. State "UNVERIFIED (Owner-supplied historical record); this read-only plan did not query GitHub."

### Evidence ledger

- Current remote HEAD `55fb8c9...` on `assistant/direct-development`: OWNER-REPORTED / not independently verified by Git (no Git execution).
- Mission v0.1.0: read directly, 22 ACs, 26 paths (VERIFIED by source inspection).
- Owner approval v1.2.0 / addendum v1.0.2: earlier read; current state not re-verified this turn. HISTORICAL.
- Source inspected: job_controller lines 130-163, 345-381, 383-508; job_models 49-93; page 84-91, 168-171, 255-260; main_window 440-455; pyproject line 10. VERIFIED by direct read.
- 20 CREATE paths absent: prior glob evidence (working tree) — VERIFIED for absence at last check; re-verify before implementation.
- Tests not run; migration not run; GUI not run.
- 205 test baseline: Mission text, not verified.

Need to mention local sync unverified.

### Revision 6→R7 correction matrix

Rows:
1. R6 §9.4 isRunning-only non-entry → R7 entry latch; T10 gating.
2. R6 worker constructor no latch → R7 latch param; no service objects.
3. R6 T10 unconditional on stopped thread → R7 T10 only latch unset + finished/never-started; latch set forbids.
4. R6 `_on_thread_finished` immediate INDETERMINATE → R7 defers if latch set to allow queued outcomes; outcome-unresolved if none.
5. R6 uncertain liveness undefined → R7 4 probes (0/100/500/1500), evidence rules, lifetime guard, close blocked, startup recovery.
6. R6 summary length exempt but no NUL check → R7 `instr(summary, char(0))=0` + Python `"\x00"` check; keep 1–512; no byte equality.
7. R6 dual failure notification (signal + return) → R7 `start_failed` sole owner; return ignored for display.
8. R6 maybe start-failure message for actual execution → R7 no false start-failed after latch set; outcome-unresolved message added.
9. R6 uncertain cleanup clears refs? → R7 retention.
10. R6 four job.finished pairs preserved by folding T10 into T4.

### Worker launch/failure state machine

Describe with a table or diagram:

```
start_run(job_id)
  -> reject if active: T8 BLOCKED, no signal
  -> T1 create+commit PREPARED (+job.prepared)
       fail -> no worker; start_failed(PREPARED_PERSIST_FAILED); return transient
  -> set active id; create latch; create worker(latch); create thread; wire
  -> thread.start()
       raise:
          if latch.is_set(): do not classify; wait for signals/finished
          else: T10 -> T4 INDETERMINATE (+job.finished); start_failed(WORKER_START_FAILED); cleanup
  -> return PREPARED record
```

Worker:
```
run():
  started.emit(run_id)   # queued
  latch.set()
  try: result = callable()
  except BaseException as exc: failed.emit(run_id, type(exc).__name__)
  else: succeeded.emit(run_id, result)
```

Signals:
- started → T3.
- succeeded/failed → T5/T6 or T4 if no confirmed start.
- thread.finished → cleanup logic.

Failure state machine table with events and latch/thread/outcome columns.

### Deferred resolution details

- Terminal outcome applied → mark `_terminal_outcome_applied = True`.
- `thread.finished`:
  - if terminal applied: clear.
  - elif not latch.is_set(): T10 → T4 (INDETERMINATE, start-failed message if start failure; but if no start failure and run was active? still non-entry). Set summary `WORKER_NOT_ENTERED_SUMMARY`? That would be a new summary constant. Is that okay? It's in job_controller, allowed. Message code correspond. But M03's `INDETERMINATE_SUMMARY` is generic; use it for state and a start-failed UI message for operator. To avoid overclaim, the UI says "could not be started" only when latch unset+finished or start() raised. Good.
  - elif latch.is_set(): schedule deferred resolution. Probe at 0, 250 ms? Use bounded 0/250/1000? The user's exact liveness policy is about uncertain thread (state queries fail). For finished-thread pending outcome, define one event-loop turn + 250 ms + 1000 ms, then T4/T7 INDETERMINATE outcome-unresolved. But must keep exact reasonable. Let's unify: `_OUTCOME_SETTLE_DELAYS_MS = (0, 250, 1000)` for post-finished queued-signal settling; `_LIVENESS_PROBE_DELAYS_MS = (0, 100, 500, 1500)` for unknown liveness. That's two schedules; user asked exact number/spacing of state re-checks. Provide both, clearly.
  - if no thread.finished and queries fail: liveness probes.
- Probes are `QTimer.singleShot(delay, ...)`, capturing run_id and a monotonically increasing probe generation; stale probes ignored.
- Each probe checks:
  - terminal applied → stop.
  - thread finished → outcome settle (if not already).
  - latch set + thread finished → settle.
  - isRunning true → continue until next probe; after last probe, retain guard.
  - isRunning false + isFinished true → settle/finished path.
  - query raise → uncertain; continue; after last, retain guard.
- After last liveness probe with unresolved: set `_uncertain_for_lifetime = True`, keep `_active_run_id`, `_thread`, `_worker`, `_entry_latch`; page shows `WORKER_START_UNCERTAIN_MESSAGE`; `is_active()` true; close guard blocks; no further starts (BLOCKED); no retry.
- No safe normal close: explicit limitation. Recovery next startup: T2/T9 committed rows → INDETERMINATE + recovery event.

Important: If thread truly still running and never finishes, holding `_thread` prevents destruction; but process exit via OS termination ends it. App close blocked. That's fail-closed. The user asks "Whether the active guard remains for the rest of the process" → yes.

Could we allow close after uncertain? No, because thread may still execute; QThread destroyed while running would abort. So block.

### Worker thread safety

- Latch is the only shared object; `threading.Event` thread-safe; no Qt object from worker; no DB.
- Controller accesses latch only via `is_set()`; worker only via `set()`.
- The latch is per-run and dropped after cleanup; no reuse.
- No `threading.Lock` around UI state; all controller state remains GUI-thread-only.
- The latch does not replace Qt signals; it's additional evidence.

### Why not other designs

- `isRunning()` alone: race.
- `isFinished()` alone: QThread may set finished before queued signals; and before start it's false. Doesn't prove entry.
- Worker-emitted "entered" signal only: queued, can be delayed; GUI may see thread finished first; also requires processing. Latch is synchronous and observable immediately.
- Monitor object with condition variable: more complex; Event suffices.
- `QSemaphore`: could work but Qt-specific and no need.
- `threading.Event` guarantees: set is atomic; `is_set` sees set after call; no lost wakeups; no blocking.

### Job state and UI messages exact

Define constants in job_controller (or page?). Single owner: signal emitted by controller. Message text constants in page. Codes are plain strings? To avoid secrets, constants:
```
START_FAILED_PREPARED_PERSIST = "prepared_persist_failed"
START_FAILED_WORKER_START = "worker_start_failed"
START_FAILED_WORKER_UNCERTAIN = "worker_start_uncertain"
START_FAILED_OUTCOME_UNRESOLVED = "worker_outcome_unresolved"
```
Page maps codes to messages:
- PREPARED: "The run was not started because its initial record could not be saved."
- WORKER_START: "The diagnostics task could not be started; the run was not executed."
- WORKER_UNCERTAIN: "The diagnostics worker's state could not be confirmed. The run remains active and normal close is blocked; do not start another run."
- OUTCOME_UNRESOLVED: "The diagnostics task may have run, but no result was received. The run is INDETERMINATE."

Avoid "%" and banned substrings ("success rate" etc.). "state" fine. Ensure not containing "throughput" etc. Fine.

For the uncertain message, mention next startup? "If the application is terminated externally, the next startup will mark the run INDETERMINATE." That's truthful. It's long but okay.

The page label objectName `job_run_notice`; `setWordWrap(True)`; initially empty+hidden. Does adding a hidden QLabel break `test_no_fabricated_metrics`? Empty text skipped. Fine. Does `page.findChildren(QLabel)` count anywhere? No exact count. Good.

Testing page notification without modifying test_job_center_page.py: `tests/workbench/test_ui_smoke.py` is allowed MODIFY; add tests there. The page tests remain untouched and will still pass because controller now has signal, page connects. Additional label no effect. Good.

### Summary tests

In `tests/workbench/test_job_run_persistence.py` (CREATE):
- `A` accepted (length 1).
- M03 em dash summary (`"—"` or actual `INDETERMINATE_SUMMARY` containing em dash?) accepted.
- Valid Unicode (e.g., "Résumé — 診断 ✓") accepted.
- `A\x00/B` rejected (both Python and SQL direct insert).
- `A\x00` rejected.
- `\x00A` rejected.
- empty and 513 chars rejected; 512 accepted.
- Direct SQL bypass attempt with `char(0)` rejected by CHECK (use repository only? To test SQL CHECK, execute raw parameterized INSERT into job_runs with valid FK? Could use the migration DB and raw insert. This tests defense in depth.)
- No truncation: rejected value not stored; `SELECT` count 0.
- The em dash is 3 UTF-8 bytes but length 1; confirms no byte-length equality.
- Python pre-check raises before any SQL (assert via mock connection? Use a repository with a fake connection counting executes, or assert error type/message and row count). Plan.

### Storage gate table

Let me construct:

| Gate | Trigger | Preconditions | Transition | Commit set | Failure |
| G0 | app start | DB absent/new | migrate v0→1 | schema | exit nonzero |
| G0b | app start | user_version>1 | none | reject | exit nonzero |
| G1 | start_run | no active | none→PREPARED (T1) | run row + job.prepared | no worker; start_failed |
| G2 | T1 committed | latch unset, thread not started | launch | none (no DB) | see F6/F7 |
| G3 | started signal | row PREPARED | PREPARED→RUNNING (T3) | update + job.started | in-memory RUNNING, NOT SAVED, DEGRADED |
| G4 | succeeded+started | RUNNING + valid snapshot | RUNNING→PASSED (T5) | update + job.finished | NOT SAVED |
| G5 | failed+started | RUNNING | RUNNING→FAILED (T6) | update + job.finished | NOT SAVED |
| G6 | completion w/o start | PREPARED | PREPARED→INDETERMINATE (T4) | update + job.finished | NOT SAVED |
| G7 | thread finished | RUNNING, no terminal | RUNNING→INDETERMINATE (T7) | update + job.finished | NOT SAVED |
| G8 | T10 trigger | PREPARED, latch unset, started never/terminated | PREPARED→INDETERMINATE via T4 | update + job.finished | same |
| G9 | second start | active | none→BLOCKED (T8) | insert + job.blocked | no record? UI error? |
| G10 | startup | PREPARED/RUNNING stale | →INDETERMINATE (T2/T9) | update + job.recovered_indeterminate | fail closed startup |
| G11 | settings save | valid | update | settings + settings.changed | old value retained |
| G12 | audit read | none | none | read-only | error |

Careful G9: If T8 BLOCKED audit transaction fails, what? M03 shows BLOCKED record; M04 persistence failure → storage degraded, in-memory BLOCKED retained NOT SAVED. Fine.

### Termination and cleanup

- After terminal commit, call `thread.quit()`; thread.finished → deleteLater.
- `_on_thread_finished` must not resolve before pending signals; use latch and terminal flag.
- The active identity clears only after: terminal outcome applied + thread finished, or T10, or deferred resolution complete.
- If terminal outcome applied but thread not finished (should quit), keep active until finished? M03 `_quit_worker_thread` then finished. `is_active` remains true until finished; that's existing behavior. Fine.
- If thread finished but no outcome and latch set → deferred.
- No worker/thread leaks on known failure paths: tests assert None.

### Potential issue: `thread.finished.connect(self._on_thread_finished)` and `worker.deleteLater`, after `thread.start()` raises synchronously

If start raises before thread runs, does `thread.finished` fire? Likely not. The controller's except must handle T10 and clean up: call `thread.deleteLater()` on GUI thread? QThread object created on GUI thread, not running; `deleteLater` safe. Set refs None. Also disconnect worker signals to avoid later. Worker never ran; worker parent None? moveToThread done but thread never started; deleteLater on worker? Worker lives in thread affinity; deleteLater posted to thread event loop that never runs → leak until process end. Better: since thread never started, we can `worker.moveToThread(QThread.currentThread())`? Complex. Or simply call `worker.deleteLater()` after moving back? There's a known pattern: if a QObject is moved to a thread that never starts, deleting from GUI thread is unsafe (wrong thread) but the thread is not running; `QObject.deleteLater` posts to its thread's event loop which won't process. Could use `sip`? Not. Alternative: don't `moveToThread` until just before start? Still. Plan: on pre-start failure, call `worker.moveToThread(QCoreApplication.instance().thread())` then `worker.deleteLater()`; since the target thread (GUI) runs, deletion occurs. `moveToThread` from GUI thread to GUI thread is allowed if object's current thread is the non-running QThread? The object affinity is the thread; moveToThread must be called from current affinity thread. Not allowed from GUI. Hmm.

Qt docs: `QObject::moveToThread` can only be called from the thread the object currently lives in, and the target thread must be different. Since worker affinity is the never-started QThread, GUI cannot move it. But if thread never started, no event loop, deleteLater won't process. The safe approach is to avoid moving worker until after `thread.start()`? But worker must be in thread before start so `thread.started` invokes `run` in that thread. Could connect with `Qt.DirectConnection`? No.

Known Qt pattern: if thread fails to start, the QThread object can be deleted; the worker child? The worker is not parented to thread (moveToThread doesn't parent). If the thread object is destroyed, worker remains with affinity to a destroyed QThread, dangerous but process continues. Could parent worker to controller? Worker's QObject parent must live in same thread as worker; constructor `parent=None`. After moveToThread, parent must be None. So no.

Simplest safe handling: if `start()` raises, do not delete the worker; retain the references (fail-closed) rather than risk unsafe cross-thread deletion. But the required test says "No leaked active identity or thread/Worker references after a known failure." Hmm. Conflict.

Could avoid the problem by creating the thread and starting it successfully is the only normal path; `QThread.start()` raising is rare (e.g., resource exhaustion). The test requirement wants no leaks after a known failure. For a **fake** QThread in unit tests, cleanup is trivial. For production, if start raises, we can:
- `thread.deleteLater()` (thread object lives in GUI thread, safe; it never started, no running thread).
- Worker: since the thread never started, and worker affinity is that thread, calling `worker.deleteLater()` posts to a thread that will never process. But when thread object is deleted, does it delete children? Worker isn't a child. Memory leak of worker QObject until process exit. We can retain a reference for process lifetime (bounded number of attempts because app likely fails closed after). Or call `worker.deleteLater()` anyway; it's a queued deletion that may never happen, but no crash. To meet "no leaked references" in the controller, set `_worker=None`; the Python wrapper may be GC'd? PySide wrapper deletion while C++ object lives could cause issues if signals connected. Disconnect all signals first (`worker.started.disconnect()`, etc.), then drop reference. The C++ object may be leaked but inert; process exits. Is that acceptable? Document as a bounded Qt lifecycle limitation: a Worker whose thread was never started cannot be safely destroyed from the GUI thread; its signals are disconnected and the Python reference dropped; the C++ object may persist until process exit. But the test wants no leaked references — references in controller are cleared; the test can assert controller refs None. The underlying C++ object is a documented limitation. Is that truthful? Yes.

Alternative design that avoids this: use a `QThread` subclass overriding `run()` instead of moveToThread. Then if `start()` raises, no separate worker object; the thread object itself. But M03 uses worker QObject pattern; changing is larger. Also QThread subclass `run` can emit signals; no deleteLater issues. But the existing tests and invariants rely on the worker pattern? We shouldn't redesign beyond need.

Another alternative: create the worker only after thread.start()? Can't.

We can also connect a `thread.started` lambda in GUI? No.

Document the Qt limitation in "limitations." Tests with fake thread can verify controller state cleared. For production start failure, the app can fail closed and exit? If worker start fails, run is INDETERMINATE, app remains usable for new runs. Multiple failures could leak inert workers. Rare. Could set a flag to disable further runs after worker start failure? That changes behavior. Or fail closed app exit? Too strong. Document bounded limitation and stop condition if repeated.

Maybe better: On start() raise before thread started, we can call `thread.start()` again? No, no retry allowed.

We'll state: no controller/UI references are retained; the never-started QThread is scheduled for deletion on the GUI thread; the worker's signals are disconnected and the controller drops its reference. Qt cannot safely destroy a QObject whose affinity is a never-started QThread from another thread; this is a documented, bounded process-lifetime object limitation, not a controller reference leak. If start() failure occurs after entry (latch set), the thread is running and normal cleanup applies.

Hmm, but `thread.deleteLater()` on a QThread that was never started: safe, object lives in GUI thread. Its `finished` might not fire. We handle cleanup synchronously.

### Testing start-raises-after-entry with real thread

Use monkeypatched `QThread` wrapper as described. But after `start()` raises, our code path sees latch set and does nothing; thread keeps running, emits succeeded; controller processes. Test then pumps. Good. The wrapper's `start` waits on a `callable_entered` threading.Event set inside the test callable, then raises. Ensure wait bounded.

### But what about `_launch_worker` storing thread then `thread.start()` raising: The exception is caught where? `start_run` must wrap `_launch_worker` in try/except BaseException (excluding KeyboardInterrupt? catch Exception). On catch:
- If latch is set: do not transition, do not emit start_failed, leave active; signals/finished will resolve.
- If latch unset: T10 via T4; emit start_failed(WORKER_START_FAILED); cleanup refs.
- If latch unset but thread isRunning true (race: start raised after thread actually started but before worker set latch): cannot conclude non-entry. Treat as uncertain: do not T10, schedule liveness probes; wait for started/latch/finished. This is the "start raises after the Worker has entered its callable" vs "before enters" distinction; also a middle window where started but latch not yet set. The latch is set immediately after started emit; if thread running and latch unset, worker may be between emit and set. Must not T10. So T10 requires latch unset **and** thread not running (finished or never started). If thread isRunning true and latch unset, treat as uncertain/pending, not non-entry.
  - On start raise + latch unset + thread.isRunning() false? Could be thread finished before setting latch? If run executed, latch set (after emit). If finish without latch, run never reached set → non-entry. But could thread have been running and finished between? If it ran the emit and then... set follows, so latch would be set. So latch unset + not running is non-entry. Unless QThread finished before worker.run was invoked. Then non-entry. Fine.
  - On start raise + latch unset + isRunning true → pending; schedule probes; wait.
- If start raise + latch set → pending outcome; no start-failed.

This nuance should be in the state machine.

### Worker "started" signal before latch

Could there be a false "started" if callable never runs? started emits before latch and callable; if the worker thread crashes between, started seen but callable not entered. Then latch unset. On finished, T4 INDETERMINATE (incomplete lifecycle), not PASSED. That's already correct. UI message? Start failed (not executed). Latch unset + finished proves non-entry even if started was seen? Wait, if started emitted but latch unset at finished, is that possible? emit returns, then set. If thread is forcibly killed after emit before set (external process termination), thread.finished may not be delivered. If QThread somehow ends? No. For safety, T10 requires latch unset **and** no terminal outcome; the "started seen" flag doesn't block T10 because non-entry is proven by latch. But if started seen, the worker body ran; still callable not entered. Message "not executed" is accurate (callable not executed). Fine.

However, a subtlety: `started.emit` triggers `_on_worker_started` queued, but if GUI hasn't processed it and thread finished with latch unset, we T4 PREPARED→INDETERMINATE. Then the queued started arrives, sees state INDETERMINATE (not PREPARED), ignores. Good—no RUNNING after terminal. That's why T10 must precede queued started handling; but queued order? thread.finished handled after started normally, but if not, our terminal guard handles.

### Summary NUL and SQLite `length` behavior

State: `length(summary)` stops at first NUL, so the NUL check is required for the length contract to be meaningful. `instr(summary, char(0)) = 0` ensures no NUL. Alternatively `instr(summary, char(0)) = 0` and `length(summary) BETWEEN 1 AND 512`. Also NOT NULL and typeof text? SQLite affinity could store integers; add `CHECK (typeof(summary) = 'text')`? Is that allowed? It's a new constraint, not a new table/index/trigger; Mission allows "necessary integrity constraints." But strict typed storage? AC-004 says constraints. Python pre-check ensures str. SQLite column declared TEXT with affinity will convert numbers to text. "Strict Python integer validation before SQL" suggests Python validates types and SQL affinity caveat documented. For summary, Python ensures str. DDL check could add `typeof(summary)='text'`; but affinity makes it text anyway. Not necessary. Keep minimal: NOT NULL, length, no NUL. Maybe `CHECK (length(CAST(summary AS BLOB)) > 0)`? No—byte length would fail Unicode. Avoid.

Need to mention: do not use `length(CAST(summary AS BLOB)) = length(summary)` because em dash is 3 bytes vs 1 char.

### Persistence of summary with NUL

SQLite can store NUL in TEXT; Python sqlite3 round-trips it. `length` stops; hence check.

### "Strict Python integer validation before SQL"

Preserve for settings. Note SQLite INTEGER affinity accepts `3.0`/`True`; Python `type(value) is int` and range check before bind.

### "Eight A1 storage-bootstrap codes"

I need to name them? The prompt says preserve exactly eight A1 storage-bootstrap codes. I don't have the exact codes from prior revisions. I should not invent wrong names. I can refer to "the eight A1 storage-bootstrap codes defined in Revision 6 §A1, unchanged" without listing, or list categories generically. Since the user expects complete doc, maybe list categories:
1. DB directory creation failed
2. DB open failed
3. PRAGMA setup failed
4. migration read/version failed
5. migration execution/rollback failed
6. schema newer than app
7. schema verification failed
8. initial service composition failed
But if R6 had exact names, renaming would violate. Better say "the exact eight R6 A1 codes are retained verbatim (no renaming, renumbering, merging or removal); this revision does not redefine A1." That's safe and truthful. Maybe include a table with "A1-1..A1-8 (unchanged; see R6)". Hmm, the user asked to preserve, not reprint. We can state IDs retained and that R7 adds no ninth code. `APP_UI_INITIALIZATION_FAILED` remains separate (not A1).

Actually "eight A1 storage codes" might mean `StorageBootstrapError` codes enumerated. I'll say "A1-01 … A1-08 retained exactly; no ninth code added; `APP_UI_INITIALIZATION_FAILED` is not an A1 code."

Need to be careful not to claim exact names I don't have. Use "identifiers as fixed in Revision 6" and table rows A1-01..A1-08 with "unchanged". That's acceptable.

### "Six M03 states and exact legal transitions"

List table.

### "Exactly four `job.finished` pairs"

Table:
1. T4 PREPARED→INDETERMINATE (incl. T10 trigger)
2. T5 RUNNING→PASSED
3. T6 RUNNING→FAILED
4. T7 RUNNING→INDETERMINATE
No other site writes `job.finished`. T2/T9 use `job.recovered_indeterminate`; T8 uses `job.blocked`.

### "INDETERMINATE shapes"

List:
- PREPARED→INDETERMINATE: started_at None (or preserved None), finished_at set, duration None, result None, summary INDETERMINATE_SUMMARY, error_detail "".
- RUNNING→INDETERMINATE: started_at preserved, finished_at set, duration = elapsed, result None, summary INDETERMINATE_SUMMARY, error_detail "".
- WAIT: existing `_on_thread_finished` uses `started_at=run.started_at`, duration `elapsed if run.started_at is not None else None`. Good.
- Succeeded from PREPARED: T4 sets started_at None, duration None? Current `_on_worker_succeeded` T4 sets `started_at=run.started_at or now` (which sets started_at to now!) — that's a bug? For completion without confirmed start, it sets started_at to now, duration computed. But M03 says INDETERMINATE shape maybe no fabricated start. The prompt says "Correct INDETERMINATE shapes." R6 presumably fixed. R7 must preserve. Define:
  - T4 from PREPARED: `started_at=None`, `finished_at=now`, `duration_seconds=None`, no result, summary INDETERMINATE_SUMMARY, error_detail="".
  - T7 from RUNNING: started_at preserved, finished_at=now, duration=monotonic elapsed, no result.
  - T10 via T4: same as T4; no fabricated start/duration.
  - Failed from PREPARED: T4 shape.
- Deferred outcome-unresolved from RUNNING: T7 shape with duration elapsed; from PREPARED: T4 shape. Message separate, summary maybe `INDETERMINATE_SUMMARY` to avoid new persisted summary? Could use the same summary; the UI message conveys uncertainty. To avoid changing the four-pair invariant and summary text, keep summary `INDETERMINATE_SUMMARY`. Good.

### `RUNNING_SUMMARY`, `PASSED...` constants unchanged

No new persisted summary text required. New UI-only messages in page.

### M03 page test compatibility with INDETERMINATE summary

Existing tests may assert `INDETERMINATE_SUMMARY`; keep.

### Worker isolation

The worker constructor gets definition, run_id, entry_latch. `threading.Event` is not a DB/service/UI object. No repository. Good.

### QThread ownership

- `QThread` created on GUI thread; object affinity GUI thread.
- Worker created on GUI thread then moved; latch created on GUI thread; Event safe cross-thread.
- All controller DB calls on GUI thread.
- No DB in worker.

### Why latch does not violate M03's "worker receives only fixed definition and run identity"

It's a synchronization primitive, not UI/service/data. Document.

### Recovery next startup

- Startup T2: `SELECT run_id FROM job_runs WHERE state='PREPARED'` and T9 for RUNNING; for each, update to INDETERMINATE with finished_at=now (or preserved created_at? truthful finish timestamp = startup time), no duration, no result, summary INDETERMINATE_SUMMARY, audit `job.recovered_indeterminate`, in one transaction per record or one transaction for all? Mission says "In one transaction" for all. Keep one transaction.
- This includes a run left PREPARED because the worker never entered and the process died before T10. On restart, INDETERMINATE; no claim not executed. Good.
- Do not auto-run.
- If recovery transaction fails → startup fails closed nonzero exit (no partial).

### Storage health and UI

- Separate from Runtime Health. No change to five diagnostics checks.
- On post-outcome persistence failure: `storage_health=DEGRADED`, disable state-changing operations (start_run rejected? or blocked), warning. The page shows NOT SAVED via controller query. M04 scope.
- The new notice label can show storage failure? The `start_failed` codes cover start; post-outcome failure is a history_changed/status warning. Keep separate; don't overload.

But "A later transition/audit transaction failure ... display a clear warning." Page can display a warning label, maybe the same `job_run_notice`? That would make it a second owner? The single-owner contract is specifically about start-failure notifications. We can define the notice label renders both start-failure codes and controller `persistence_warning_changed` signal? That adds another signal. Simpler: page queries `controller.storage_warning_text()` on history_changed and displays it. But then two sources write the same label. Hmm.

Define UI notification contract narrowly: `start_failed` is the sole owner of *start-failure* notices. Storage-degraded warnings are a separate controller signal `persistence_warning_changed(str)` displayed in a separate label or the same label with priority. To keep simple and avoid duplicate start messages, the page's `_show_run_notice` is the only writer of `job_run_notice`; storage warning goes to the existing status bar? The page has no status bar. MainWindow can show storage status in a dedicated status widget. Mission 3.7 says expose storage status separately. Likely main_window. Not central to this revision. I'll specify: storage health/warning is owned by M04's storage status surface, not by `start_failed`; the page's run notice is exclusively start-failure. This avoids freezing.

### Evidence labels

Use VERIFIED (source read), HISTORICAL, UNVERIFIED, NOT EXECUTED, NOT APPROVED, BLOCKED? For CI, "UNVERIFIED (Owner-supplied)." Don't overuse.

### Full document length

This will be long. Aim for a thorough but readable plan, maybe 500-800 lines. The user expects complete. I'll include all sections.

Let me also check the Mission's remaining sections (AC list done, allowlist done). Maybe read the end for stop conditions/roles but not necessary. I have enough.

One more important fact: "Current remote HEAD 55fb8c9..." vs Mission draft baseline `5f89e836...`. Revision 7 must use 55fb8c9 as current checkpoint and not reuse older HEADs. The Mission's source baseline is a draft; implementation must pin live HEAD. State that.

### Path matrix purpose details

20 CREATE:
1. application/__init__.py — package marker
2. application/ports.py — typed ports (JobRunPersistencePort, SettingsPort, AuditPort)
3. application/settings_service.py — settings validation/service
4. application/workbench_services.py — composition/recovery/DiagnosticsSnapshot codec
5. domain/audit_events.py — event types/payload validation
6. domain/settings.py — fixed settings keys/defaults/validation; nav ID allowlist without UI import
7. infrastructure/__init__.py
8. infrastructure/sqlite_database.py — connection, pragmas, path, storage health
9. infrastructure/sqlite_migrations.py — v1 DDL incl. summary CHECK
10. infrastructure/sqlite_job_run_repository.py — T1-T10 persistence, summary Python check, serialization
11. infrastructure/sqlite_settings_repository.py
12. infrastructure/sqlite_audit_repository.py
13. ui/dialogs/__init__.py
14. ui/dialogs/settings_dialog.py
15. ui/dialogs/audit_log_dialog.py
16. tests/workbench/test_sqlite_database.py — schema constraints incl. summary NUL
17. tests/workbench/test_settings_service.py
18. tests/workbench/test_job_run_persistence.py — summary NUL/Unicode + transitions + recovery
19. tests/workbench/test_audit_log.py
20. tests/workbench/test_workbench_services.py — composition/recovery/codec

6 MODIFY:
1. app.py — compose DB/migrate/services before QApplication, fail closed
2. job_controller.py — latch, start_failed, deferred resolution, persistence hooks
3. ui/main_window.py — inject services, storage status, close guard unchanged
4. ui/pages/job_center_page.py — single notice label, connect start_failed, no return branching, SESSION_NOTICE unchanged
5. tests/workbench/test_job_controller.py — race/fault tests
6. tests/workbench/test_ui_smoke.py — notice + navigation/capability regression

No `tests/workbench/test_job_center_page.py` modification.

### AC matrix statuses

All 22: "PLANNED / NOT EXECUTED" with "Design coverage" and "Required evidence at execution." Avoid claiming PASS. AC-020 requires GUI.

### Failure matrix and tests

List fault-injection tests with IDs:
- R7-T01 fast completion before signals.
- R7-T02 latch set/thread stopped.
- R7-T03 start raises after entry.
- R7-T04 start raises before entry.
- R7-T05 QTimer before queued signals.
- R7-T06 terminal outcomes not overwritten.
- R7-T07 no false start-failed after execution.
- R7-T08 no false not-executed claim with latch set.
- R7-T09 call count zero never-entered.
- R7-T10 no second worker.
- R7-T11 no leaked refs after known failure.
- R7-T12 bounded liveness probes (0/100/500/1500) using fake thread.
- R7-T13 uncertain guard persists for process lifetime (simulate with fake, no real thread).
- R7-T14 close guard blocked (main_window or controller is_active true).
- R7-T15 deferred outcome-unresolved.
- R7-T16 summary tests (SQL and Python).
- R7-T17 T1 failure call count zero.
- R7-T18 terminal persistence failure NOT SAVED/DEGRADED.

Tests must not leak threads into other tests; use fakes where possible, and bounded waits.

### Exact liveness policy wording

"State re-checks: four reads at t=0, +100 ms, +500 ms, +1500 ms after the uncertainty is detected (cumulative)." Each read is read-only. Evidence clearing:
- terminal signal processed → resolve; stop probes.
- thread.finished observed → liveness resolved; if latch unset T10/T4; if latch set enter outcome-settle (0/250/1000 ms) and T4/T7 if no terminal.
- isRunning true → cannot clear; continue; after last probe retain guard.
- isRunning false and isFinished true → finished path.
- query raises → no conclusion; continue; retain guard after last.
- latch set alone → not clearing; only forbids T10.

What if thread finished but no outcome and latch set, after settle probes no outcome: `OUTCOME_UNRESOLVED`, T4/T7, cleanup. This is not "uncertain liveness" because thread is dead; it's "uncertain outcome."

If thread not finished after 1500 ms: retain guard for process lifetime; fixed message; close blocked; no retry; next startup recovery. If the worker later completes and emits outcome, the controller still has signals connected and can resolve; the guard is retained until then. If it never completes, process lifetime.

`is_active()` returns true until cleanup; the close guard blocks. The page message is fixed. External termination is the only exit; next startup T2/T9.

### Cleanup conditions

- Known terminal outcome + thread finished → refs cleared.
- T10 + thread never started → refs cleared synchronously; thread deleteLater.
- Outcome-unresolved + thread finished → refs cleared after T4/T7.
- Lifetime uncertain → refs intentionally retained; not a leak, fail-closed.
- No active identity/thread/worker refs after known failure tests.

### QTimer probes and run identity

- `_probe_generation` increments on each run; probes capture `(run_id, generation)`; stale ignored.
- Probes only run on GUI thread.
- No DB writes in probes except final resolution.

### State machine table

Let me draft:

| Event | Latch | Thread | Outcome seen | Action | Persistence | Message |
|---|---|---|---|---|---|---|
| start_run | absent | not created | no | reject if active (T8) | T8 BLOCKED | none |
| T1 ok | created | not started | no | launch | T1 PREPARED | none |
| T1 fail | none | none | no | no launch | none | PREPARED_PERSIST_FAILED |
| start() raises | unset | not running | no | T10→T4 | INDETERMINATE | WORKER_START_FAILED |
| start() raises | unset | running | no | wait/probe | none yet | none (uncertain) |
| start() raises | set | any | no | wait | none yet | none |
| started signal | any | running | no | T3 | RUNNING | none |
| succeeded | any | any | yes | RUNNING→PASSED; PREPARED→INDETERMINATE | T5/T4 | none |
| failed | any | any | yes | RUNNING→FAILED; PREPARED→INDETERMINATE | T6/T4 | none |
| thread.finished | unset | finished | no | T10→T4 | INDETERMINATE | WORKER_START_FAILED |
| thread.finished | set | finished | no | settle; T4/T7 | INDETERMINATE | OUTCOME_UNRESOLVED |
| probes exhausted, thread not finished | any | unknown | no | retain guard | none | WORKER_START_UNCERTAIN |
| terminal applied + finished | any | finished | yes | cleanup | already | none |

For `started signal` when latch unset? The started signal can only be emitted by worker run, which then sets latch immediately; but queued signal may be processed after latch set. If GUI receives started while latch unset (worker between emit and set), T3 is still correct: the worker body began; callable will be invoked. No non-entry claim. Fine. T3 doesn't depend on latch.

If started signal arrives after T10 already transitioned to INDETERMINATE, `_on_worker_started` sees state not PREPARED and ignores. Good.

### "One worker" invariant

- `_active_run_id` set before launch; second start T8 BLOCKED; no second latch/thread.
- Even if first run is uncertain, active guard prevents second.

### "No auto-retry/relaunch"

Explicit.

### Close guard unchanged

No edits to closeEvent logic; only `JOB_CLOSE_GUARD_MESSAGE` remains. Main_window may change only for composition/storage status, not guard semantics.

### New dependency

`threading` is stdlib; no pyproject change. `QTimer` from PySide6 already available. No new dependency.

### Schema change

No new table/index/trigger; the summary CHECK constraints are part of the approved schema v1 `job_runs` integrity constraints (Mission 3.2 allows necessary constraints). Is adding CHECKs after v1 a schema change? The schema isn't implemented yet, so v1 DDL includes them. M04 is not implemented. Good. No schema version bump. State clearly: v1 DDL is authored once with these CHECKs; no migration v2.

### Owner approval

Mission v0.1.0 is DRAFT / NOT APPROVED per doc; Owner Approval Record v1.2.0 (historical) exists, but this revision does not imply approval. Wait, the summary says "Owner acceptance record v1.2.0" and Addendum 001 v1.0.2, and "OpenCode is the Owner-approved local engineering interface." There's tension: Mission doc says DRAFT/NOT APPROVED, but Owner approval record may approve execution method. The prompt's final disposition says acceptance NOT APPROVED and implementation authorization NOT APPROVED. So state: M04 Mission acceptance and implementation remain NOT APPROVED for this revision; the existing Owner Approval Record/Addendum are historical execution-method approvals, not acceptance of Revision 7. Don't overclaim.

### Files read this turn

Cite:
- Mission §5 ACs lines 206-235; §7 allowlist 265-305; §3.2 lines 71-89.
- job_controller lines 154-163, 222-243, 345-367, 383-508.
- job_models lines 49-93.
- page lines 84-91, 168-171, 255-260.
- main_window 440-455.
- pyproject line 10.
- test_job_center_page lines 226-233, 235-249, 319-351 (constraints).
- test page uses real controller lines 143-146.

### CI debt

Record separately at end. Latest supplied run 48848341068/#211 FAILURE; nine broken links from session-77b59800...; no newer run for HEAD 55fb8c9. CI is not PASS. This is historical/owner-supplied, not independently verified. No CI workflow modification allowed (not in 26 paths). The plan's tests are local only. Separate debt record, not a stop condition for planning, but must be resolved/reported before any acceptance claim.

### Handoff/archive consistency

Local sync to 55fb8c9 unverified; do not claim. Session archives exist (we saw). No Git operations.

### Checkpoint SHA

Current verified remote HEAD per user: 55fb8c9...; the Mission draft baseline 5f89e8... is historical. Implementation must re-read live HEAD and pin it; if differs, stop.

### Formatting

Use headings, tables. Keep tables readable. End exact line.

Let me now compose. I need to be careful with the exact final line: `READ-ONLY PLAN REVISION 7 COMPLETE — AWAITING ALICE REVIEW.` No extra text after.

Potential issue: the response may be very long; that's expected. Aim for completeness without redundant fluff.

Let me structure:

1. Header / disposition
2. §1 Evidence ledger and checkpoint
3. §2 R6→R7 correction matrix
4. §3 Execution-entry latch design and ownership
5. §4 Complete worker launch/failure state machine
6. §5 Uncertain-thread liveness and recovery
7. §6 Summary NUL validation
8. §7 UI failure-notification contract
9. §8 Transaction sequences T1–T10
10. §9 Storage gate table
11. §10 Fault-injection test plan
12. §11 22-AC matrix
13. §12 26-path matrix
14. §13 Failure matrix
15. §14 Stop conditions and future gates
16. §15 Consistency review
17. §16 Separate CI debt record
18. Final disposition / closing line

Include invariant preservation section maybe within §2 or §15. The prompt requires "ALL REVISION 6 INVARIANTS MUST REMAIN" — include a checklist table in §2 or §15. I'll add §2.2 invariant preservation checklist.

Let me draft carefully.

#### Evidence ledger details

Rows:
- E1 Mission v0.1.0 text: VERIFIED (read lines 1-320). Status DRAFT/NOT APPROVED (line 5). 22 ACs lines 206-235. 26 paths lines 269-305. Three tables lines 71-79.
- E2 job_controller.py: VERIFIED read. `_DiagnosticsWorker.run` lines 154-163; `start_run` 222-243; `_launch_worker` 345-367; handlers 383-508.
- E3 job_models.py: VERIFIED; six states 49-62; transitions 82-93; terminal 72-77.
- E4 job_center_page.py: VERIFIED; SESSION_NOTICE 87-91; label 168-171; handler 255-260.
- E5 main_window close guard: VERIFIED lines 440-455.
- E6 pyproject: VERIFIED only PySide6==6.12.0 line 10.
- E7 test_job_center_page constraints: VERIFIED lines 226-233 (one button, no progress/checkbox), 235-249 (banned text), 143-146 (real controller injection).
- E8 20 CREATE absent: last working-tree glob evidence; not re-run this turn? We did glob only for two files. The summary says confirmed no application/infrastructure source exists. Label HISTORICAL/VERIFIED-AT-CHECKPOINT; must re-verify before implementation.
- E9 remote HEAD 55fb8c9: OWNER-REPORTED, not independently Git-verified.
- E10 local sync: UNVERIFIED.
- E11 Owner approval/addendum: HISTORICAL prior reads; this plan doesn't re-verify.
- E12 tests/migration/GUI: NOT EXECUTED.
- E13 CI: UNVERIFIED owner-supplied.
- E14 archives: VERIFIED presence by glob (session-...md files); contents not re-read.

Do not claim test counts.

#### R6→R7 matrix

Columns: ID, R6 defect, R7 correction, invariant preserved.

R7-C1: isRunning-only non-entry. → latch.
R7-C2: latch not in worker. → Event param.
R7-C3: T10 unconditional. → gate.
R7-C4: thread finished immediate INDETERMINATE. → defer.
R7-C5: uncertain liveness undefined. → policy.
R7-C6: summary length exemption only. → instr NUL.
R7-C7: duplicate UI notification. → start_failed sole owner.
R7-C8: false "not executed" message. → message taxonomy.
R7-C9: cleanup/ref retention. → rules.
R7-C10: T10 vs four job.finished pairs. → fold T10 into T4.

#### Invariant checklist

- 8 A1 codes unchanged; no ninth; APP_UI_INITIALIZATION_FAILED separate.
- No Settings seeding.
- Strict Python integer validation.
- SQLite affinity documented.
- NUL protection ASCII identifiers.
- Six states/legal transitions.
- Four job.finished pairs.
- INDETERMINATE shapes.
- Canonical UUID.
- job_registry Qt-import legacy exception (is this in M04? Preserve).
- No Application/Domain import ui.navigation.
- Application DiagnosticsSnapshot codec.
- Audit reads all-or-nothing.
- Composition before QApplication.
- SAVED only after commit/hydration.
- PREPARED commit before launch.
- No worker DB/service/repo/UI refs.
- MainWindow close guard unchanged.
- No silent memory fallback.
- No raw exceptions/tracebacks/secrets/paths persisted.

#### Latch design

Details:
```
class _ExecutionEntryLatch? 
```
No new class; use `threading.Event` directly.

Controller fields:
```
self._entry_latch: threading.Event | None
self._worker_entered: bool? 
```
Don't duplicate; read `is_set`.
`self._terminal_outcome_applied: bool`
`self._started_signal_seen: bool`
`self._probe_generation: int`
`self._uncertain_since: float | None`

Worker:
```
def __init__(..., entry_latch: threading.Event):
    ...
    self._entry_latch = entry_latch
```
No default? To preserve tests that instantiate `_DiagnosticsWorker` directly? Search tests? Probably they don't. Could default `None` and only set if not None? But production must pass. If default None, a missed pass would silently disable latch. Better require it; tests in test_job_controller.py modified. Any other test constructs worker? Maybe not. `_DiagnosticsWorker` is private. Require.

```
@Slot()
def run(self):
    self.started.emit(self._run_id)
    self._entry_latch.set()
    try: ...
```
If `started.emit` raises (unlikely), latch never set, callable not entered; thread may propagate exception? Emit doesn't raise normally. Fine.

Why set after started? Because "started" means worker body began, not callable entered; latch precisely marks callable entry. If we set before started, T10 would be blocked even if emit fails. Requirement says immediately before invoking callable. So after emit.

Thread safety guarantees:
- Event internal lock.
- No data races on controller state.
- No UI/DB objects.
- No blocking in worker (set is non-blocking).
- Latch lifetime: one per run; retained until cleanup; not reused.

Alternative considered:
- `QAtomicInt` / `QSemaphore`: works but Qt-specific; Event is stdlib and testable.
- Worker `entered` signal: queued; can be delayed; not sufficient.
- `isRunning`/`isFinished`: not entry evidence.
- Mutex+bool: Event is equivalent, simpler.

#### State machine narrative

I'll include a compact pseudo-code for `_launch_worker` and `_on_thread_finished` plus table.

Pseudo-code:

```
def _launch_worker(definition, run_id):
    latch = threading.Event()
    worker = _DiagnosticsWorker(definition, run_id, latch)
    thread = QThread()
    ...
    self._entry_latch = latch
    self._terminal_outcome_applied = False
    self._started_signal_seen = False
    try:
        thread.start()
    except Exception:
        self._handle_launch_exception(thread, latch)
```

`_handle_launch_exception`:
```
if latch.is_set():
    return  # entered; await signals
if thread.isRunning():
    self._begin_liveness_probes(run_id, "start_raised")
    return
# latch unset + not running => never entered / cannot execute
self._resolve_non_entry(run_id, WORKER_START_FAILED)
```
But `thread.isRunning()` immediately after start raises could be false while the OS thread has not yet set running? If start raised, generally not started. If it started and raised in wrapper after `super().start()`, `isRunning` true. If `start()` raises before returning but thread begins asynchronously, isRunning might still be false momentarily! Race: wrapper calls super().start(), then immediately raises; the new thread may not have set isRunning yet? Qt's `start()` returns after the thread has started (it waits for the thread to begin? QThread::start returns void; it sets state). Actually `QThread::start()` returns immediately after creating the thread; `isRunning()` should be true once started. But not guaranteed? Qt docs: `isRunning()` returns true if thread is running. After `start()` returns, it should be running unless finished. If start raised after starting in a patched wrapper, there is a window. The latch unset + isRunning false could then be misclassified. To be fail-safe, add a bounded confirmation: on start exception with latch unset, do not immediately T10 if `thread.isFinished()` is false? For a never-started QThread, `isFinished()` is false too (it was never started). Hmm.

Need a reliable "thread never started" indicator. Track whether `thread.start()` returned normally? If it raised, we don't know. In the wrapper "start then raise" test, it did start. Could check `thread.isRunning() or thread.isFinished()`: if either true, it started. If both false, ambiguous (could be starting asynchronously or never started). A never-started QThread has `isRunning()==False`, `isFinished()==False`. A just-started thread might momentarily also be false? Qt docs: `isFinished()` returns true if the thread has finished; a never-started thread returns false. There's an ambiguity.

Fail-safe policy: on start() exception with latch unset, never immediately conclude non-entry. Schedule the liveness probes (0/100/500/1500). If within that window:
  - latch becomes set → entered; await outcome.
  - thread reports running → await.
  - thread reports finished (or finished signal) with latch unset → non-entry T10.
  - no signals and queries remain false/false after 1500 ms → what then? It could be a never-started thread. But we cannot prove it didn't start. Fail-closed uncertain: retain guard? That would leave the app unable to close on any start() failure, even clearly before entry. But the required test says "thread.start() raises before the Worker enters its callable" and expects T10/non-entry (collector count zero). We need a reliable signal for "never started."

We can know whether the QThread's `started` signal fired. Connect `thread.started` to a GUI-thread slot (queued? `thread.started` is emitted from the new thread; connection to controller is queued by default). We could connect a `thread.started` handler that sets `_thread_started = True`. But queued delivery may be delayed; and if the thread runs and finishes before GUI processes, `thread.finished` also queued. The latch is the immediate evidence. For start() exception:
- If thread actually started, `thread.started` was emitted (queued) and eventually delivered; latch likely set by then or soon.
- If never started, no started/finished signals.
- Bounded probes + queued `started` flags.

But at 1500 ms with latch unset, no started signal, no finished signal, thread.isRunning false, thread.isFinished false: is that "reliable never entered"? For a real thread that started and ran, it must have emitted started (thread.started) and either worker started or finished. If no evidence at all after 1500 ms, the thread likely never started. But absence of queued signal could be due to event loop blocked—probes run on GUI thread, so if we're probing, the event loop is running and queued events can be delivered. Thus after 1500 ms of GUI event loop processing, absence of `thread.started` is reasonable evidence it never started. But "reliable" vs "reasonable." The user demands exact policy. We can define:
- On start() exception, the controller records `start_returned = False` and does not classify immediately.
- It schedules probes.
- It also connects `thread.started` to set `_thread_started_seen` (queued) and `thread.finished` to existing cleanup.
- If latch becomes set → entered.
- If `_thread_started_seen` (or thread.isRunning/isFinished) → thread started; wait for entry/outcome.
- If after the final probe (1500 ms) there is **no** latch, **no** thread.started, **no** running/finished state, and no terminal outcome → classify as "start failed before thread execution" (T10). Is that reliable? The requirement says reliable evidence that callable never entered AND thread cannot subsequently execute. If thread.started was never emitted after 1500 ms, and no running state, and the QThread object is not running, it cannot subsequently execute (QThread cannot start later on its own). A queued started signal could still be pending beyond 1500 ms? The GUI processed probes; queued events from the thread would be delivered. If the GUI was busy, probes also delayed; when they run, events may still be queued ahead/behind. Qt event queue ordering: timers and posted events interleave; a timer could fire before a queued signal. So absence at a timer callback isn't absolute proof that no queued started exists. Could process events explicitly before the final decision (`QCoreApplication.sendPostedEvents` for the controller? Too invasive).

Better: use the thread's own lifecycle state via `isFinished()` after `wait()`? For a never-started thread, calling `wait()` returns true immediately? Qt docs: `wait()` returns true if the thread has finished; if the thread was never started, it returns true. Actually `QThread::wait()` "Returns true if the thread has finished; otherwise returns false." For a thread that was never started, it returns true. For a running thread, it blocks until finished—can't block GUI. But after start() raises, we could call `thread.wait(0)`? `wait(0)` maybe returns immediately? `wait(unsigned long time = ULONG_MAX)`; time 0 means return immediately? Qt: if time is ULONG_MAX, waits forever; otherwise waits until time ms. `wait(0)` should poll. If it returns true, thread finished or never started. If false, running. That distinguishes running vs not, but not never-started vs finished. However, combined with latch unset and no terminal outcome, "finished or never started" both imply callable not entered? If finished and latch unset, yes non-entry. If never started, yes. So `thread.wait(0) == true` plus latch unset is reliable non-entry! Is `wait(0)` reliable? Calling wait from GUI thread on a non-running thread doesn't block. Qt docs say wait() can only be called from a different thread; if called from the thread itself it deadlocks; we're on GUI. For a never-started thread, `wait()` returns true. Good.

But if the thread started and is still running, `wait(0)` returns false. Then uncertain. If it started and finished, wait true + latch maybe set. So:

- On start() exception:
  - if latch set → entered.
  - else if `thread.isRunning()` → running; wait for latch/signals/probes.
  - else if `thread.wait(0)` (non-blocking) → thread not running; latch unset; callable not entered; T10.
  - else ambiguous → probes.

Does `wait(0)` block? With time=0, it's a timed wait of 0 ms, returns immediately. Need to confirm semantics; Qt source: `wait(unsigned long time)` uses `QDeadlineTimer`; 0 means expired deadline, does a tryLock? It should not block. But `wait(0)` might be interpreted as wait forever? In Qt, `QThread::wait(QDeadlineTimer deadline = QDeadlineTimer(QDeadlineTimer::Forever))`; the overload `wait(unsigned long time = ULONG_MAX)`; `time=0` means wait 0 ms, so immediate. Yes.

However, calling `wait()` on a QThread that has never been started: Qt docs state "Returns true if the thread has finished; otherwise returns false." For a never-started thread, `isFinished()` returns true? Let me recall: QThread::isFinished() "Returns true if the thread is finished; otherwise returns false." For a thread that hasn't been started, isFinished() returns false (docs: "Note: This function returns false if the thread has not been started."). Hmm. `wait()` likely returns true immediately because there's no running thread; uncertain. We shouldn't rely on undocumented behavior.

Alternative reliable indicator: Qt 6 `QThread::isRunning()` and `isFinished()`: never-started = both false; finished = isFinished true. The ambiguous never-started vs just-starting can be resolved by the `thread.started` signal, which is emitted when the thread begins. We can connect it to a direct? `thread.started.connect(lambda: ..., Qt.DirectConnection)` — the lambda would run in the worker thread, setting a Python bool with GIL; not ideal but possible. Use a `threading.Event` `_thread_started_event` set in a slot connected with DirectConnection. Then:
- If latch unset and `thread_started_event` unset after a bounded event-loop turn, can we conclude never started? The thread could be scheduled late. But after 1500 ms and no started event, likely never. Still not absolute.

Maybe the cleanest: QThread `started` signal is emitted from the new thread just before `run()`; the latch is set as the first/second statement in worker.run. The window between thread.started and latch is tiny. For the "start raises before entry" test, a fake thread that raises without starting gives `thread_started_event` unset. For production, if `start()` raises, it almost certainly means the thread wasn't started. The dangerous "start raises after entry" is covered by latch. The middle "thread started but latch not yet set" is covered by treating `thread_started_event` or isRunning as evidence of possible entry; do not T10. If `thread_started_event` unset and isRunning false, T10 is safe **for a thread that never started**, but could the started signal still be queued? If we use a direct connection to a Python callable, it executes in the worker thread synchronously when emitted; no queue. Set a `threading.Event` there. That's reliable: if thread.started was emitted, the event is set immediately in the worker thread. So:
- `_thread_began = threading.Event()` passed? Connect thread.started to `lambda: _thread_began.set()` with `Qt.DirectConnection`. The lambda executes in worker thread; Event is thread-safe.
- On start exception, if latch unset and `_thread_began.is_set()` false and `thread.isRunning()` false → thread never emitted started; it cannot subsequently execute? A QThread that hasn't started yet could still start asynchronously? `start()` was called; if it raised, maybe the OS thread is starting. If `thread.started` hasn't been emitted by now, it might be emitted later. To be safe, wait bounded. But `thread.started` is emitted at the very beginning of `QThread::run`; if the thread is scheduled later, it could be after our check. We need "cannot subsequently execute." If `start()` raised, did the thread get created? Depends. If it did, it could run later. Without `wait`, not guaranteed. 

This is getting deep. The required test likely uses a fake thread to simulate; the plan can define the policy in terms of observed evidence and a final bounded wait. For production, `start()` raising is rare; fail-closed is acceptable. The user demands "thread.start() raises before the Worker enters its callable" test, likely with a fake thread that never starts; then T10.

Design decision: Use an explicit launch-generation object and a fake-thread test seam? Adding a private `_thread_factory` to JobController (default QThread) would make deterministic tests easy and doesn't expand product capability. Is that allowed? It's an internal test seam in the controller, like the existing `jobs` injection seam. It doesn't change paths/deps. We can define:
```
def __init__(..., jobs=None, repository=None, _thread_factory=None)
```
Private injection seam for tests. Production uses QThread. Tests can supply fakes that model start failure before/after entry deterministically. But then the "real thread race" tests still need real QThread for the fast-completion case. Use both.

Would the test seam violate "no new product capability"? It's test-only, private. The Mission already has an injection seam for jobs and ACs require injected collector call counts. Acceptable, document as test-only.

With a fake thread, "start raises before entry" is unambiguous: fake sets started_event? No. The controller's except path sees latch unset and fake reports not running/not started; T10. But in production, same policy. We can define: on start exception with latch unset, the controller consults the thread's `isRunning()`; if false, it **still** schedules one event-loop-turn confirmation (`QTimer.singleShot(0, ...)`) plus a 100 ms probe, then if latch still unset and no thread.started/finished signal, T10. This gives an asynchronously starting thread a chance to set started/latch. It's bounded and deterministic enough. If the thread starts later than 100 ms, extremely unlikely; but "cannot subsequently execute" not absolute. To be fail-closed, if the 100 ms probe sees `thread.isRunning()` true or `_thread_began` set, do not T10. If not, T10 with a documented assumption: QThread.start() raising means the thread was not started; if it nevertheless starts later, the latch/finished path still governs and T10 would have already written INDETERMINATE incorrectly. That's a residual race! The user explicitly wants no false "not started." Hmm.

Can we make T10 safe even if the thread starts later? Once T10 transitions PREPARED→INDETERMINATE and clears active identity, a later worker could execute, emit started (ignored because state terminal), execute the callable, emit succeeded (ignored) — dangerous but the task did execute; controller says INDETERMINATE, which is truthful (not PASSED/FAILED), and the message "could not be started" would be false. We must avoid the false message. If T10 is used, message should be "not confirmed started" not "not executed"? The user says T10 reports task not executed. We need certainty.

Safest: on any `start()` exception, **never** T10 automatically; retain the active guard and treat as uncertain until thread.finished or a bounded probe with hard evidence. For the before-entry test, we can use a fake thread that signals `finished`? A QThread that never started won't emit finished. Then we'd retain guard forever, failing the "collector count zero" test's expectation of cleanup? The test can assert call count zero and INDETERMINATE maybe. The prompt requires "thread.start() raises before the Worker enters its callable" test and "Collector call count is zero for a genuinely never-entered Worker" and "No leaked active identity or thread/Worker references after a known failure." So they expect resolution for pre-entry start failure. We need a reliable indicator.

Reliable indicator: track whether `thread.start()` was invoked and whether QThread reports it started. QThread has `isRunning()`; if `start()` raised **before** the thread started, `isRunning()` false. If it raised **after** the thread started, `isRunning()` likely true, but could have finished already. If finished, latch determines. The only dangerous window is start() raising after the OS thread is created but before `isRunning()` flips true. Qt's `QThread::start()` sets `d->running = true` before/while creating the thread and returns; if it raises after returning from the underlying start, running is true. Our wrapper raises after `super().start()` returns, so `isRunning()` true or finished. A real `QThread.start()` raising (e.g., `QThread::start` fails to create thread) means it never started and `running` false. So `isRunning()` is reliable at that point. The only "later start" scenario is if a wrapper raises before calling `super().start()`, then never starts (our code won't call start again). If a wrapper starts the thread and raises, isRunning true/finished. So:
- start() raises + latch set → entered.
- start() raises + latch unset + thread.isRunning() true → may enter; wait.
- start() raises + latch unset + thread.isRunning() false:
   - if thread.isFinished() true → thread ran and finished without latch → non-entry (callable never entered).
   - if both false → thread never started → cannot execute (no second start) → T10.
This is reliable given no asynchronous start after `start()` raises. But if `start()` internally began creating the thread and raised before setting running, could it run later? Qt's start either succeeds and sets running, or fails and doesn't create. A Python override that calls `super().start()` then raises is covered by running/finished. A Python override that spawns something then raises is not a real QThread.start contract; tests should model the real contract. Good enough. State the assumption explicitly: "`QThread.start()` either starts the thread (isRunning true or it finishes) or raises without starting it; no supported Qt path schedules execution after a raised start. Tests model both cases."

Thus T10 gating:
```
latch_unset AND no terminal_outcome AND (
    thread_never_started  # start raised, isRunning false, isFinished false
    OR thread_finished_without_latch
)
```
Plus for thread finished with latch unset, reliable.

For "start raises after entry", latch set → no T10.
For "start raises before entry", fake: isRunning false, isFinished false, latch unset → T10.
For a real thread that started and finished before start() returned/raised, isFinished true → T10 if latch unset; if latch set, defer.
For a real thread still running, isRunning true → wait.

This is coherent. Document the assumption and the fail-closed behavior if the state query itself raises: treat as uncertain, never T10.

What if `isRunning()` raises (C++ object deleted)? → uncertain; retain guard.

#### `_on_thread_finished` ordering and cleanup

Pseudo:
```
@Slot()
def _on_thread_finished(self):
    run_id = self._active_run_id
    latch = self._entry_latch
    self._thread_finished = True
    elapsed = self._elapsed()
    if run_id is None: cleanup refs; return
    if self._terminal_outcome_applied:
        self._finalize_cleanup(run_id)
        return
    if latch is not None and latch.is_set():
        # execution may have happened; pending outcome?
        self._begin_outcome_settle(run_id, elapsed)
        return
    # latch unset: non-entry
    self._resolve_non_entry(run_id, elapsed)
```
But `_begin_outcome_settle` must keep `_thread` reference until settle; thread already finished, safe to deleteLater later. Do not clear active.
Probes capture run_id/generation. At settle end:
```
if terminal applied: finalize
else: T4/T7 INDETERMINATE, message OUTCOME_UNRESOLVED, finalize
```
Thread finished means no further execution; safe to cleanup after settle.
`_finalize_cleanup` sets `_thread=None`, `_worker=None`, `_entry_latch=None`, `_active_run_id=None`, `_monotonic_started=None`, calls thread.deleteLater(), emits history_changed.

For `_resolve_non_entry`: transition via T4, emit start_failed(WORKER_START_FAILED) only if the run is still nonterminal and we're sure; then finalize cleanup. If start() raised, thread never started; deleteLater. If thread finished without latch, deleteLater safe.

But if thread finished without latch and no start() exception (e.g., event loop quit before worker.run), is that "start failed"? The run was never executed; message "could not be started" is accurate enough. Use same code.

#### Deferred outcome settle for thread finished + latch set

Delays: `0, 250, 1000` ms (three checks). At each:
- if terminal applied → finalize.
- else if pending timer remains → continue.
- at final → T4/T7 INDETERMINATE outcome-unresolved, finalize.
Because thread finished, no liveness uncertainty. This prevents overwriting queued succeeded/failed.

Is 1000 ms enough? Queued signals should deliver next event-loop iteration; 1 s is generous. If the GUI is blocked >1 s, the probes are also delayed; they run after unblock, and queued signals should have been processed before timers? Not guaranteed, but the timer at 0 gives the event loop a chance. At the final probe, if no terminal, resolve INDETERMINATE. Could a terminal signal still arrive later and be ignored (state terminal), losing a real PASSED? The worker emitted succeeded before thread finished; the queued event should be in the queue. If the event loop is processing timers before posted events, possible. To be extra safe, at the final probe call `QCoreApplication.sendPostedEvents(self, QEvent.MetaCall)`? That's advanced and could reenter. Alternatively, defer using a `QTimer.singleShot(0)` twice and a 1000 ms final; acceptable. But the requirement says terminal outcomes must not be overwritten by T10. Deferred T7 (not T10) with latch set could still overwrite a PASSED if signal delivery is delayed >1 s. We can make the settle window longer (e.g., 0, 250, 1000, 3000) or event-driven. But exact policy required. Maybe instead of a timeout, resolve only after **all queued signals from the worker thread have been delivered**, which can be ensured by posting a sentinel event to the GUI thread from the worker thread as the last action. The worker's `run()` could emit a private `finished` signal after succeeded/failed; that signal is queued after the terminal signal, so when the GUI processes the sentinel, the terminal signal has been delivered. But adding a signal to the worker is fine (internal). The worker already ends; `thread.finished` is emitted from the thread after run, queued after terminal signals? If queued ordering is FIFO per receiver, `thread.finished` (emitted from worker thread) is queued after `succeeded`. Then `_on_thread_finished` would see terminal already applied. Why does the race exist? Because `thread.finished` may be delivered before queued `started`/`succeeded` if signals use different connections/queues? Qt queued events are FIFO per receiver thread, but signals from different senders (worker QObject vs QThread object) are posted to the same receiver (controller) with the same priority; order of posting is emission order. `succeeded` is emitted inside `run`, then `run` returns, then QThread emits `finished`; so `succeeded` should be queued first. The race in R6 is about a QTimer (not thread.finished) observing `isRunning false` while signals queued. `_on_thread_finished` would be queued after succeeded, so it's safe. But fast worker + QTimer before queued signals is the main race. The latch handles T10; `_on_thread_finished` might still be processed after signals. The deferred settle is a belt-and-braces for unusual ordering.

Still, define deferred settle as: one event-loop turn (singleShot 0) is sufficient under Qt's FIFO queued delivery; if no terminal by then, use a second confirmation at 250 ms, then T7. This is bounded and reasonable. Document the Qt ordering assumption and the fail-safe: if a terminal arrives after resolution, it is ignored (terminal finality) but the run is INDETERMINATE, not falsely PASSED; the only loss is an unrecorded PASSED, which is fail-closed (truthful uncertainty). That is acceptable and stated.

Important: "Actual PASSED/FAILED/INDETERMINATE outcomes are not overwritten by T10." T7 deferred is not T10; and if terminal was applied, we never T7. Good.

#### Liveness probes for unknown thread

Delays 0/100/500/1500. At each:
- terminal applied → finalize.
- thread.finished flag → outcome settle/non-entry.
- latch set + thread.isFinished true → settle.
- thread.isRunning true → keep waiting.
- thread.isFinished true + latch unset → non-entry.
- query exception → record uncertainty, continue.
- last probe unresolved → retain guard (`_lifetime_uncertain = True`), emit start_failed(WORKER_START_UNCERTAIN) once, leave message; do not clear.
- If later thread.finished arrives, `_on_thread_finished` handles; if terminal arrives, resolves; then cleanup despite lifetime flag.

"Never clear the active guard while the Worker may still execute." In lifetime uncertain, thread may run; guard stays.

#### Fixed message

Define `WORKER_START_UNCERTAIN_MESSAGE` in page:
"The diagnostics worker's execution state could not be confirmed. The run remains active, further runs are blocked, and normal close is disabled. If the application is terminated externally, the next startup will mark this run INDETERMINATE."

This avoids "%". Good.

`WORKER_OUTCOME_UNRESOLVED_MESSAGE`:
"The diagnostics task may have run, but no result was received. The run is recorded as INDETERMINATE; it was not retried."

`WORKER_START_FAILED_MESSAGE`:
"The diagnostics task could not be started. The run was not executed and will not be retried."

`PREPARED_PERSISTENCE_FAILED_MESSAGE`:
"The diagnostics task was not started because its initial record could not be saved. Nothing was executed and no retry occurred."

Check banned text: "success rate", "%", "throughput", etc. None.

#### Page handler

```
def handler(_checked=False):
    self._clear_run_notice()
    self._controller.start_run(job_id=job_id)  # return ignored for display
```
`_clear_run_notice` hides label. Connect in `__init__` after controller assignment:
`self._controller.start_failed.connect(self._show_run_notice)`.
No duplicate because only the signal slot writes messages for start failures. The return value is not branched.

But if `start_run` synchronously emits `start_failed` during the call, `_clear_run_notice` runs before, then signal sets message. Good.

Add `start_failed = Signal(str)` to JobController. Does adding a signal conflict with existing tests? No.

Signal emitted exactly once per failure path; guard:
```
self._start_failed_emitted_for_run: uuid.UUID | None
```
to avoid duplicates from probes. Or emit only at resolution points. Define idempotent `_emit_start_failed(code, run_id)`.

#### Persistence controller API

`repository: JobRunRepositoryPort | None = None`; production requires. Methods:
- `persist_prepared(run) -> None` raises `PersistenceError`
- `persist_transition(run_id, updated, event) -> None`
- `persist_blocked(run)`
- `mark_unsaved(run_id)` in controller memory
- `persistence_state(run_id) -> "SAVED" | "NOT_SAVED"` (controller-side map)

On T1 failure: no append? But M03 tests expect `history()` after start. In no-repository mode, append as before. In repository mode, persist first then append; if persist fails, do not append; return transient record. The page ignores. Add tests in allowed paths.

On T3-T7 failure: keep in-memory update, add run_id to `_unsaved`, set storage DEGRADED via callback/status, emit `persistence_warning_changed` (M04). Subsequent state-changing operations disabled? Mission says disable subsequent state-changing operations. So `start_run` after a persistence failure returns BLOCKED with a storage-blocked summary? That's a new summary constant in job_controller. Allowed. Existing BLOCKED_ACTIVE/PRECONDITION unchanged. Add `BLOCKED_STORAGE_SUMMARY`? M03 tests won't be affected. Do not persist this BLOCKED record if storage is degraded? It's a state-changing operation; no DB. Show in memory NOT SAVED? Hmm. Not central to R7; prior revisions covered. Keep brief and consistent: after DEGRADED, `start_run` rejects with an in-memory BLOCKED record (not persisted) and a clear message; no worker. This is a product behavior change but M04 scope AC-018. Fine. However, `test_job_center_page.py` doesn't trigger storage failure. Safe.

#### Summary DDL exact

In `sqlite_migrations.py` v1:

```
CREATE TABLE job_runs (
  run_id TEXT PRIMARY KEY NOT NULL,
  job_id TEXT NOT NULL,
  job_version TEXT NOT NULL,
  state TEXT NOT NULL CHECK (state IN ('PREPARED','RUNNING','PASSED','FAILED','BLOCKED','INDETERMINATE')),
  created_at TEXT NOT NULL,
  started_at TEXT,
  finished_at TEXT,
  duration_seconds REAL,
  result_json TEXT,
  result_schema_version INTEGER,
  summary TEXT NOT NULL
      CHECK (length(summary) BETWEEN 1 AND 512)
      CHECK (instr(summary, char(0)) = 0),
  error_detail TEXT NOT NULL DEFAULT ''
      CHECK (length(error_detail) <= 200)
      CHECK (instr(error_detail, char(0)) = 0),
  ...
);
```
Is `summary` 1-512 characters approved? Yes.

Note: SQLite `length()` counts characters up to NUL; the NUL CHECK makes it correct. Em dash accepted. No `CAST AS BLOB`.

Also `CHECK (typeof(summary) = 'text')`? Column TEXT affinity; not needed. Avoid extra.

Triggers for terminal rewrites/illegal edges: unchanged except no new trigger. "No new trigger" means the approved schema v1 triggers are part of M04; R7 adds no additional trigger beyond approved. The summary CHECK is a constraint, not a trigger.

#### Summary Python

In repository `_validate_summary`:
```
if not isinstance(value, str): raise JobPersistenceValidationError
if not 1 <= len(value) <= 512: raise
if "\x00" in value: raise
```
Order: type, NUL? If NUL present, reject; length check before/after? A string with NUL and length 513 should reject either. No truncation. Ensure error doesn't include the value (no secrets). Message generic.

Bind as parameter, never interpolate.

#### Tests for summary

Detailed table with input, expected Python, expected SQL CHECK.

- "A": accept.
- "—": accept (len 1).
- "Résumé — 診断 ✓": accept.
- "A\x00/B": reject.
- "A\x00": reject.
- "\x00A": reject.
- "": reject.
- "x"*512: accept.
- "x"*513: reject.
- Direct SQL raw insert with `char(0)`: CHECK fail (IntegrityError).
- Ensure no row inserted after rejection.
- Ensure em dash byte length 3 ≠ char length 1.

#### AC matrix

I'll make a compact table: ID, requirement (short), R7 design coverage, status. 22 rows. Status all "PLANNED — NOT EXECUTED; no PASS claimed."

#### Path matrix

20+6 rows with full paths. Include "R7 relevance."

#### Failure matrix

Table with F-ID, condition, detection, latch/thread, resolution, persistence, UI, test.

#### Stop conditions

List.

#### Future gates

G0 baseline; G1 implementation; G2 tests; G3 Windows GUI; G4 acceptance; G5 closeout; G6 MCP separate; trading locked.

#### Consistency review

Bullet checks:
- No contradiction between "T10 permitted only latch unset" and "latch set defer".
- Four job.finished pairs.
- No duplicate UI.
- Summary NUL.
- M03 tests unmodified.
- No 27th path.
- No schema version bump.
- No new dependency.
- No claim of execution.
- T10 folded into T4.
- `started` vs latch ordering explained.
- Cleanup/ref leak limitation documented.
- isRunning never sole evidence.
- Recovery next startup.
- Close guard unchanged.
- No silent fallback.

Also note one residual limitation: start() raising before entry + thread never started is resolved by isRunning/isFinished both false; if Qt's state query itself is unusable, fail-closed uncertain. Document.

#### CI debt

Separate section.

#### Final disposition

List exact statuses and closing line.

I should be mindful of the user's instruction "Do not execute commands..." We didn't. Only read/glob. Good.

Now, length. I'll write a detailed document. Let's produce it.

One more thing: the user says "CURRENT VERIFIED REMOTE HEAD". They call it verified, but I cannot verify Git without commands. Label "Owner-reported checkpoint; not independently Git-verified in this read-only session." That's truthful. Avoid contradicting the user aggressively; state evidence basis.

Also "Mission v0.1.0" currently DRAFT/NOT APPROVED per doc line 5. The Owner Approval Record v1.2.0 might approve something. State: "The Mission document itself remains DRAFT / NOT APPROVED at line 5. The Owner Approval Record and Addendum are historical execution-method records; this revision does not assert acceptance." Good.

Let me ensure the final line is exactly the required one and nothing after. I can include a horizontal rule before it, but then the final line is still exact. Fine.

Let me write.

Potential table formatting issues with long cells; keep readable.

I'll start with a title and metadata block.

Note on "T1–T10": I define T10 as a resolution trigger persisted through T4, not a separate transaction. Explicitly explain this preserves four `job.finished` pairs. The user asked "Complete transaction sequences" not necessarily 10 separate transactions. Good.

Let me draft the transaction table:

| ID | Trigger | From → To | Row write | Audit | Atomic | Failure |
T1 | start_run accepted | ∅→PREPARED | insert | job.prepared | yes | no launch
T2 | startup stale PREPARED | PREPARED→INDETERMINATE | update | job.recovered_indeterminate | yes (one recovery tx) | startup fails
T3 | worker started signal | PREPARED→RUNNING | update | job.started | yes | in-memory RUNNING NOT SAVED
T4 | completion w/o start OR T10 | PREPARED→INDETERMINATE | update | job.finished | yes | NOT SAVED
T5 | succeeded + RUNNING + valid snapshot | RUNNING→PASSED | update + result | job.finished | yes | NOT SAVED
T6 | failed + RUNNING | RUNNING→FAILED | update + error class | job.finished | yes | NOT SAVED
T7 | thread finished + RUNNING + no terminal | RUNNING→INDETERMINATE | update | job.finished | yes | NOT SAVED
T8 | start while active / precondition / storage degraded | ∅→BLOCKED | insert | job.blocked | yes | in-memory BLOCKED NOT SAVED
T9 | startup stale RUNNING | RUNNING→INDETERMINATE | update | job.recovered_indeterminate | same recovery tx as T2 | startup fails
T10 | non-entry classification trigger | PREPARED→INDETERMINATE | **uses T4** | job.finished | via T4 | via T4

Wait: T2/T9 "In one transaction" — both in the same recovery transaction? Mission says inspect PREPARED/RUNNING and in one transaction convert each. Yes, one transaction for all recovered rows + events. T2/T9 are logical sub-cases, one physical transaction. State that.

T4's trigger includes "succeeded/failed from PREPARED" and T10. T10 is not a separate pair. Exactly four `job.finished` entry points: T4, T5, T6, T7.

T8: if storage degraded, no DB write allowed (state-changing disabled), so it would be in-memory only. Hmm, T8 normally inserts + audit. Define T8a normal BLOCKED persists; T8b storage-degraded BLOCKED is memory-only NOT SAVED, no DB. That's consistent with "disable subsequent state-changing operations." Fine.

Storage gate table can be transition-centric.

Fault-injection tests mapping.

Let me also mention `job.prepared` event for T1, `job.blocked` for T8. Four `job.finished` pairs are T4-T7.

#### "Exactly eight A1 codes"

I'll include a table with A1-01..A1-08 "identifier unchanged from R6" and a note that R7 adds none. But without names, is that useful? Maybe list the categories as "R6 slot" not names:
A1-01 … A1-08: retained verbatim; R7 does not rename/reorder/add. `APP_UI_INITIALIZATION_FAILED` separate.
That avoids inventing. In the invariant checklist, one row.

#### "No Settings seeding"

State: migrations create empty `settings` table; defaults are code-defined and applied only on explicit read; no INSERT at bootstrap. Keep.

#### "SQLite affinity caveat"

State: Python `type(v) is int` before SQL; SQLite INTEGER affinity would accept `3.0`/`True` and store integer, so Python must reject bool/float before bind. Document accurately.

#### "NUL protection on ASCII-only identifiers"

State: job_id, job_version, event types, UUID text etc. reject NUL via `instr(..., char(0)) = 0`; ASCII-only checks where applicable. Summary is Unicode and gets only the NUL check + length, not ASCII.

#### "No Application/Domain import of ui.navigation"

State: domain/settings.py defines a fixed nav-ID allowlist; consistency test in test_ui_smoke/test_workbench_services asserts it matches `NAV_ITEMS`; Application/Domain never import UI.

#### "Application-level DiagnosticsSnapshot codec"

State: in `application/workbench_services.py`, explicit versioned JSON encode/decode; no pickle/dynamic imports; reject unknown fields/versions; no raw exceptions.

#### "All-or-nothing Audit reads"

State: viewer reads in one transaction/query snapshot; no partial display.

#### "Production persistent-service composition before QApplication"

State: app.py opens DB, migrates, recovers, composes services, then constructs QApplication/main window; failure → safe message + nonzero exit; no Qt UI before storage gate.

#### "SAVED only after successful commit or hydration"

State: repository returns only after commit; controller marks SAVED then; hydration sets SAVED. No optimistic label.

#### "PREPARED commit before worker launch"

State: T1 commit return before `_launch_worker`; no worker on failure.

#### "No worker DB/service/repository/UI references"

State: constructor args only definition, run_id, Event.

#### "MainWindow close guard unchanged"

State: `closeEvent` logic lines 440-455 unchanged; R7 only relies on it.

#### "No silent memory fallback"

State: production requires repository; `repository=None` is an explicit test-only construction mode, not a runtime fallback; after DB failure, DEGRADED and no writes, not memory-only success.

Need to be careful: `repository=None` default could be seen as silent fallback. Document: production composition **must** pass a repository; `app.py` fails closed if it cannot. The default exists solely to preserve M03 unit tests that instantiate `JobController(jobs=...)`; it is not used by production. Add a guard: if `repository is None` and `require_persistence=True`, controller construction raises. Production passes `require_persistence=True`. Default `require_persistence=False` for tests? That's an explicit mode. This makes it not silent. Define:
```
JobController(..., repository=None, require_persistence=False)
```
Production: `require_persistence=True` + repository. Tests: default false. If true and repository None → `ValueError` at construction. This is a bounded test seam, no capability expansion. Good. But does adding a required arg break page tests? No, they use defaults.

M04 should ensure production never uses memory-only. AC-018 evidence: source review + runtime probe that `require_persistence=True` and a DB failure prevents operation.

#### Status of `qf-implementer`

NOT ENABLED. No subagents. State.

#### No 27th path

State exact count 20+6=26; the summary CHECKs are DDL in an existing CREATE path, not a new path; no new test file beyond the 20; race tests go in existing MODIFY test_job_controller.py; summary tests in CREATE test_job_run_persistence.py; page notice tests in MODIFY test_ui_smoke.py; `test_job_center_page.py` untouched.

#### CI debt

Use exact run ID and artifact. Nine broken links from `session-77b59800-e549-4bc9-bd67-2f1313acdd69.md`. No newer run for 55fb8c9. CI not PASS. Separate debt; no workflow edit allowed (not in allowlist). Do not claim it blocks this plan, but it blocks any acceptance claim that relies on CI.

#### Evidence date

Today Dec 14, 2026. Use "2026-12-14."

Now write. I'll be precise and not overly verbose in each table, but complete.

Let me think about the "R6→R7 correction matrix" exact defect statements. R6 §9.4 allowed isRunning false + PREPARED as proof. R6 used both signal and return. R6 summary exempted byte equality but no NUL. R6 uncertain liveness kept guard but no exact policy. R6 `_on_thread_finished` immediate INDETERMINATE. R6 worker had no latch. R6 T10 could fire after fast execution. R6 no deferred pending-signal resolution. R6 no message taxonomy for outcome-unresolved. R6 cleanup might clear refs. Good.

#### State machine diagram

Use a simple text diagram in a code block. Then table. Ensure no contradiction.

#### Latch "exact guarantees"

- `set()` happens-after `emit(started)` and before callable.
- `is_set()` true implies worker reached the statement after emit; callable entry is imminent or happened.
- `is_set()` false at a time when the thread is known dead implies the callable was not entered.
- `is_set()` false while thread may run is not evidence.
- No false negatives after thread death due to Event's synchronization.
- It does not prove success/failure; only entry.
- It is not a cancellation or retry mechanism.

"is_set false at thread death implies callable not entered" — assumes no exception between set and callable? Set is before `try: result = callable()`. If `set()` itself raises (MemoryError?), extremely unlikely; Event.set doesn't raise normally. Document "absent interpreter-level failure in `Event.set()`; such a failure would be a stop condition and is not classified as non-entry." Good. Also if `started.emit` raises, run aborts before set; callable not entered; non-entry true. Fine.

#### Thread ownership

- Event created on GUI thread, referenced by worker; no Qt affinity.
- Worker holds reference; controller holds reference; cleared after cleanup.
- No repository/service.

#### Test for latch while thread stopped

Real thread: callable sets a `callable_done` Event at end; GUI waits on it (blocking GUI thread, but test only) then checks controller state still PREPARED and latch set; then process events. Waiting on a threading.Event in the GUI thread blocks queued signals—deterministic. Good.

#### Test QTimer before queued signals

Directly invoke the probe method before `processEvents`; assert no T10 because latch set. Or schedule `QTimer.singleShot(0, probe)` and block GUI until worker done, then process only timer? `processEvents` processes both. Direct call is deterministic; label it "simulated timer callback." Fine.

#### Test no false start-failed

Connect to `start_failed`, collect codes; fast worker success; assert list empty.

#### Test start raises after entry

Use a `_thread_factory` test seam or monkeypatch module `QThread` with a subclass that waits on a test Event set by the callable, then raises. After start_run returns, pump until terminal; assert PASSED, no T10, no start-failed. Need the controller to catch the exception. If it catches and sees latch set, returns. The worker continues. Good.

#### Test start raises before entry

Fake thread class whose `start()` raises immediately; `isRunning()` false; `isFinished()` false. Controller T10 → T4; collector calls zero; `is_active()` false; refs None; message WORKER_START_FAILED. Persistence (if any) INDETERMINATE. Great.

#### Test no leaked refs

After pre-entry failure, assert `_thread is None`, `_worker is None`, `_entry_latch is None`, `_active_run_id is None`. For real QThread never started, deleteLater. Document C++ worker lifetime limitation? If fake, no issue. For production, the worker was created and moved to a never-started thread; our cleanup disconnects signals and drops Python ref, but C++ object may persist. The test with fake doesn't exercise real Qt. Add a separate real-Qt test? It might leak but not observable. We can state in limitations. The required test says "No leaked active identity or thread/Worker references after a known failure" — controller references, satisfied. Add "the never-started QThread is scheduled for deletion; worker C++ object lifetime is a documented Qt limitation."

Could we avoid creating the worker until after start succeeds? No. Could create the worker with parent=thread? Then thread.deleteLater deletes child? QObject parent must be in same thread; thread object lives in GUI thread, worker moved to thread; parenting across threads is not allowed. No.

Alternative: use `QThread` subclass with `run()` override, eliminating the worker QObject. Then no worker lifetime issue. But M03's worker class is existing; R7 could refactor to `_DiagnosticsThread(QThread)` with signals and `run()`; the latch is set inside `run()` before callable; no `moveToThread`, no deleteLater worker. This is arguably technically stronger and simpler. But it changes the M03 worker architecture significantly, and the Mission says preserve M03's single-worker execution model, not necessarily the exact class. The user's required design says "Worker sets the latch immediately before invoking the registered diagnostics callable" and "passed only to the Worker." A QThread subclass is a worker. Would this avoid the race? `QThread.start()` can raise before `run`; latch unset; non-entry. If start succeeds, `run` executes in the new thread; latch set; signals emitted from the QThread object (which lives in GUI thread but signals are emitted from run; connections queued to controller). No `moveToThread`, no dangling worker. Cleanup is just the thread object. This is stronger for lifecycle. But M03 tests may reference `_DiagnosticsWorker`? Let me check. Search via glob? I can read test_job_controller quickly for `_DiagnosticsWorker`. Let me inspect relevant portions.

**Tool: glob**

**Input:**
```json
{
  "pattern": "tests/workbench/test_job_controller.py"
}
```

C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\tests\workbench\test_job_controller.py

---

## Assistant

_Thinking:_

Read it to see whether it touches private worker/thread internals, which would constrain design.

**Tool: read**

**Input:**
```json
{
  "limit": 120,
  "offset": 1,
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\tests\\workbench\\test_job_controller.py"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\tests\workbench\test_job_controller.py, lines 1-120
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
[Output truncated. Continue reading with offset: 121]

---

## Assistant

_Thinking:_

They import `_DiagnosticsWorker` and likely test it directly. Let me find usage. Read more.

**Tool: read**

**Input:**
```json
{
  "limit": 220,
  "offset": 121,
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\tests\\workbench\\test_job_controller.py"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\tests\workbench\test_job_controller.py, lines 121-340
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
[Output truncated. Continue reading with offset: 341]

---

## Assistant

_Thinking:_

Critical: line 330-335 asserts `_DiagnosticsWorker.__init__` parameters exactly `["self", "definition", "run_id", "parent"]`. test_job_controller.py is in the MODIFY allowlist, so Revision 7 can modify this test to add `entry_latch`. But the prompt says "Preserve all Revision 6 invariants" — the worker signature test would be updated. Since test_job_controller.py is allowed MODIFY, okay. But the user says "26 paths" and test_job_controller is allowed. We can plan to update this structural assertion to `["self", "definition", "run_id", "entry_latch", "parent"]` or place latch before parent. Good. Must explicitly list this test update. Do not modify the unallowlisted page test.

Also line 334 comment says worker takes definition, run identity, optional parent. R7 changes contract to include latch; update the test and docstring. This is within allowed path. Note it in the 26-path matrix and test plan.

Could we avoid changing the signature by using a different mechanism, e.g., worker reads a latch injected via definition? No—definition is frozen and shouldn't carry a latch. Or controller sets an attribute on worker after construction: `worker._entry_latch = latch`. That keeps the signature and the existing test passes unmodified. But it introduces a post-construction required attribute; less clean, and hidden. The test asserts constructor parameters, not attributes. We could set `worker.entry_latch = latch` before moving? Then the worker docstring says it receives... The requirement says "owned by the controller and passed only to the Worker." Setting an attribute is a form of passing, but less explicit. Constructor injection is cleaner; test_job_controller is allowed to change. The prompt explicitly expects worker latch design and tests in that file, so changing the structural assertion is acceptable. Use constructor parameter `entry_latch` before `parent`:
```
def __init__(self, definition, run_id, entry_latch, parent=None)
```
Test update expected. Note that `test_job_center_page.py` doesn't import `_DiagnosticsWorker`, so safe.

What about other tests that inspect worker internals or cleanup? Read lines 338-450 to preserve.

**Tool: read**

**Input:**
```json
{
  "limit": 180,
  "offset": 338,
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\tests\\workbench\\test_job_controller.py"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\tests\workbench\test_job_controller.py, lines 338-517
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
[Output truncated. Continue reading with offset: 518]

---

## Assistant

_Thinking:_

Important existing tests inspect `_worker`, `_thread`, destruction via `deleteLater` pattern. R7 must preserve that cleanup behavior for normal runs. The latch is added to worker; tests need updating for the constructor signature. The `test_worker_receives_no_ui_object` structural test must be updated. Existing cleanup tests expect worker destroyed exactly once after thread finished. R7's deferred settle for latch set could delay `worker.deleteLater`? The worker's `deleteLater` is connected to `thread.finished` directly, so it still happens at thread finish, independent of controller cleanup. Good. `_worker`/`_thread` must be cleared after settle. The existing test `test_worker_destroyed_after_thread_finished_not_during_run` uses a blocking callable; latch set; thread finished after gate; no pending outcome? Succeeded emitted before thread finished; controller processes succeeded, then thread.finished. Should be terminal applied; cleanup immediate. Fine.

But if `_on_thread_finished` defers when latch set and terminal not yet applied, existing tests could see `is_active` true longer but `settle` pumps until inactive; within 1 s, fine. Destruction still occurs at thread finished. The test asserts `isValid(worker)` false after settle; fine.

`test_repeated_runs...` expects previous workers destroyed; fine.

`test_worker_receives_no_ui_object` signature update. Also perhaps tests check `_thread` is None after blocked starts; fine.

`test_second_concurrent_start` checks `controller._thread` not None while active; during deferred uncertain? Not for normal. Fine.

Now, consider adding `entry_latch` as a constructor parameter but preserving `parent` last. Update test expected list to `["self", "definition", "run_id", "entry_latch", "parent"]`. The prompt says worker receives latch and no UI; this test's intent preserved.

Could avoid changing the signature by passing latch through a keyword-only parameter? Inspection list would include `entry_latch`; still updated. Fine.

Now, should the worker be constructed with latch before `moveToThread`? Yes. Event is not a QObject.

One more existing test: `test_worker_receives_no_ui_object` asserts no extra params; R7 deliberately adds one synchronization primitive. Document as an approved change to the test, not an invariant violation (the invariant is no DB/service/repo/UI references, not "exactly four params"). The prompt says "No worker DB/service/repository/UI references" — latch is allowed.

Now, existing test `test_injected_collector_runs_exactly_once...` asserts `run.state is PREPARED` immediately after `start_run()`. With persistence absent, unchanged. With production persistence, the controller might persist synchronously but state still PREPARED. Fine.

Existing page tests: `JobController(jobs=...)` no repository; unchanged.

One more constraint: `JobController.__init__` currently signature `(parent=None, *, jobs=None)`. Adding `repository` and `require_persistence` keyword-only is fine. `start_failed` signal addition fine.

Existing tests import constants `BLOCKED_ACTIVE_SUMMARY`, etc. Don't rename. Add new constants.

Now, do we need to modify `test_ui_smoke.py`? It likely asserts page structure/navigation. Adding a label could affect? Let me check quickly for exact label counts or text scans. It's allowed MODIFY, so okay, but the plan should note. Let me inspect relevant parts to avoid an unforeseen invariant.

**Tool: read**

**Input:**
```json
{
  "limit": 120,
  "offset": 1,
  "path": "C:\\Users\\a\\AppData\\Roaming\\MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD\\tests\\workbench\\test_ui_smoke.py"
}
```

Read file C:\Users\a\AppData\Roaming\MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD\tests\workbench\test_ui_smoke.py, lines 1-120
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
[Output truncated. Continue reading with offset: 121]

---

## Assistant

_Thinking:_

No issue. Adding a label won't break nav. Test_ui_smoke is allowed modify if needed.

Now, I have enough. Let me write the document.

I need to keep the response focused and not mention tool calls. Use exact paths.

Let me formulate §5's exact policy clearly:

**Uncertain-thread liveness policy (R7)**

Definitions:
- "Uncertain liveness" = no terminal outcome, no `thread.finished` observation, and the controller cannot establish whether the worker thread is running or dead (query failure, or contradictory states).
- "Outcome uncertainty" = `thread.finished` observed with latch set, but no terminal outcome processed yet.
- "Non-entry" = latch unset AND (thread never started OR thread finished). Thread cannot execute again because a QThread cannot be restarted and no second start is issued.

Liveness probes:
- Trigger: at start() exception with latch unset and thread not clearly never-started/finished; or at a probe where state query fails; or when the controller notices a nonterminal run with no signals.
- Schedule: initial read at t=0, then `QTimer.singleShot` at 100, 500, 1500 ms after the trigger. Total 4 reads. No further automatic reads after 1500 ms.
- Each read: latch, isRunning, isFinished, terminal flag, thread-finished flag. Read-only. Exceptions recorded as indeterminate.
- Clearing evidence, in priority:
  1. terminal outcome processed → resolve T5/T6/T4.
  2. thread.finished observed → if latch unset, non-entry T4; if latch set, outcome uncertainty settle.
  3. latch set → never T10; keep waiting for outcome; at final probe if thread still running, retain guard.
  4. thread.isFinished true + latch unset → non-entry T4.
  5. thread.isRunning true → not cleared; continue.
- After final read:
  - If terminal/finished resolved → cleanup.
  - If thread still running or queries failed → retain guard for rest of process; set lifetime uncertainty; emit `WORKER_START_UNCERTAIN` once; fixed message; no further starts; normal close blocked.
  - If a later signal arrives after lifetime uncertainty, process it; on terminal + finished, cleanup; if finished + latch set + no terminal, outcome settle.
- Outcome settle after `thread.finished` with latch set: reads at 0, 250, 1000 ms (3 reads); if terminal arrives, resolve; otherwise T4/T7 INDETERMINATE with OUTCOME_UNRESOLVED; cleanup. This is bounded and fail-closed.
- Never clear guard while thread may execute. No `terminate()`, no `deleteLater` on a running thread, no forced deletion, no retry, no second worker.
- Close: `is_active()` true; unchanged `closeEvent` ignores and shows `JOB_CLOSE_GUARD_MESSAGE`. Normal close impossible; external termination is the only exit. Next startup T2/T9 recovers committed PREPARED/RUNNING to INDETERMINATE with `job.recovered_indeterminate`, no duration/result.
- Fixed message visible for lifetime: `WORKER_START_UNCERTAIN_MESSAGE`.
- Limitation explicit: fail-closed; process cannot close normally while uncertain.

Does the user ask "What evidence clears the uncertain state" — covered.

"Exact number and spacing" — 0/100/500/1500 and 0/250/1000.

Potential objection: after final probe at 1500 ms, if thread is not running and not finished and latch unset, earlier we defined start-raised + both false → T10. In the liveness probe path, if both false at final and no started evidence, is that non-entry? For a run that was launched normally (start returned), thread not running and not finished is contradictory; likely it never started or state query broken. If start succeeded, QThread should be running or finished. If both false, treat as uncertain, not non-entry, unless `start()` raised. Why distinction? Because start() raising is evidence of non-start; normal start returning with both false is contradictory and unsafe. Define:
- Non-entry T10 allowed for start() raised + isRunning false + isFinished false + latch unset.
- Or thread finished + latch unset.
- Not for a contradictory normal-start state; that's lifetime uncertain.
Good.

But what about `start()` raised after the thread started and finished with latch unset? isFinished true → non-entry. Fine.
`start()` raised after thread started, still running → wait.
`start()` raised before start, both false → T10.

This is precise.

What if `start()` returns normally but the worker never runs and thread finishes? `thread.finished` + latch unset → non-entry T4; message start-failed. Good.

What if `start()` returns normally and thread never starts (isRunning false, isFinished false forever)? Contradictory; lifetime uncertain; fail-closed. Rare.

Now, "T10 permitted only when reliable evidence ... and thread cannot subsequently execute it." In the start-raised + both-false case, could the thread execute later? We assume QThread.start raising means it wasn't started and the same QThread is never restarted. State this assumption as part of the contract: the controller never calls `start()` again; Qt does not auto-start. If a platform/Qt path violates this, the latch/finished path still governs and any later terminal outcome is ignored after T10, but that would be a defect; stop condition. Is that acceptable? The user wants exact guarantees. We can say: "Given the approved Qt contract that a raised `QThread.start()` leaves the thread not started, and the controller never calls `start()` again, the thread cannot subsequently execute." That's a clear assumption. Tests model it.

Maybe better: avoid T10 on start-raised + both false, and instead schedule a **0 ms event-loop turn + 100 ms confirmation** to allow any asynchronous start. But if start raised, no asynchronous start. Keep simple, note assumption.

Now, "If a different synchronization design is technically stronger, explain it and its exact guarantees." We considered QThread subclass, but preserving M03 worker pattern is required. Add a subsection "Alternatives considered and rejected" with:
- QThread subclass: would simplify cleanup but changes accepted M03 worker architecture and QObject destruction evidence; not chosen.
- Condition variable + state enum: equivalent, more code.
- Worker "entered" signal: queued, insufficient.
- isRunning/isFinished only: insufficient.
- Qt atomic: less portable/testable.
State why Event is stronger than the R6 check.

Now, "No false WORKER_START_FAILED_MESSAGE after actual execution": if latch set, never emit `WORKER_START_FAILED`; only `OUTCOME_UNRESOLVED` after settle. If terminal outcome arrives, no start-failed at all.

Now, the UI page's label and messages. Ensure no "not executed" claim when latch set. `OUTCOME_UNRESOLVED` says "may have run." Good.

Now, the summary SQL: include the exact DDL snippet. Mention `instr` is SQLite core, no extension.

Now, the 22 AC matrix. Let me write concise rows. I must include all 22 IDs. Use status "PLANNED / NOT EXECUTED" for all. Add coverage references like §3, §6, etc. This is a lot but manageable.

Now, 26 paths. Use exact paths. Add operation and R7 role. Ensure 20 CREATE + 6 MODIFY count.

Let me count CREATE list:
1 application/__init__.py
2 application/ports.py
3 application/settings_service.py
4 application/workbench_services.py
5 domain/audit_events.py
6 domain/settings.py
7 infrastructure/__init__.py
8 infrastructure/sqlite_database.py
9 infrastructure/sqlite_migrations.py
10 infrastructure/sqlite_job_run_repository.py
11 infrastructure/sqlite_settings_repository.py
12 infrastructure/sqlite_audit_repository.py
13 ui/dialogs/__init__.py
14 ui/dialogs/settings_dialog.py
15 ui/dialogs/audit_log_dialog.py
16 tests/workbench/test_sqlite_database.py
17 tests/workbench/test_settings_service.py
18 tests/workbench/test_job_run_persistence.py
19 tests/workbench/test_audit_log.py
20 tests/workbench/test_workbench_services.py
MODIFY:
1 app.py
2 job_controller.py
3 ui/main_window.py
4 ui/pages/job_center_page.py
5 tests/workbench/test_job_controller.py
6 tests/workbench/test_ui_smoke.py

Good.

Now, "No 27th path": summary NUL tests go in existing CREATE test_job_run_persistence; no new file. Race tests in MODIFY test_job_controller. UI notice tests in MODIFY test_ui_smoke. No change to test_job_center_page.

Now, the failure matrix. Keep ~16 rows.

Now, "Storage gate table" maybe use transitions with gate IDs. I'll make a table with 12 rows.

Now, "Complete transaction sequences" include T1-T10 table plus per-transaction detail for T1, T3-T7, T10 folded.

Now, "Evidence ledger and current checkpoint" includes no Git verification.

Now, "Stop conditions" include:
- HEAD mismatch/stale/dirty/unknown.
- CREATE path present.
- MODIFY path missing.
- Any 27th path.
- New dependency/schema version/table/index/trigger/capability.
- Attempt to use `isRunning()` as sole non-entry evidence.
- Latch passed DB/service/UI.
- T10 with latch set.
- T10 without thread dead/never-started.
- Retry/relaunch/terminate/forced delete.
- Duplicate notification or return-value display.
- Summary coercion/truncation/byte-length equality.
- Editing unallowlisted test.
- UI init before storage gate.
- Silent memory fallback.
- CI/workflow edits.
- MCP/trading.

Future gates:
- G0 baseline verification (Owner/Alice).
- G1 implementation authorization.
- G2 test execution.
- G3 Windows GUI AC-020.
- G4 technical acceptance.
- G5 closeout.
- G6 separate MCP.
- Trading locked.

Now, consistency review. Include a checklist and residual limitations.

CI debt section. Use exact run ID, #211, FAILURE, nine broken links, session file. State "UNVERIFIED (Owner-supplied); no GitHub query performed." No newer run for 55fb8c9. CI not PASS. No workflow changes allowed. This debt is not caused by M04 and not resolved by this plan.

Let me now write the final answer. I'll keep the tone formal.

One more check: the prompt says "All evidence labels must remain truthful." Use labels consistently:
- VERIFIED — direct repository read this session.
- HISTORICAL — prior accepted/recorded, not re-verified.
- OWNER-REPORTED — user-supplied checkpoint.
- UNVERIFIED — not independently checked.
- NOT EXECUTED — tests/migration/GUI.
- NOT APPROVED — acceptance/authorization.
- BLOCKED — only for actual blockers; maybe not use.
- APPROVED — do not use for this plan.

I should not label the Mission "APPROVED." State DRAFT/NOT APPROVED per its own line 5.

Let me write.

I'll include a short "Document control" at top.

Potential final length ~700 lines. Fine.

Let me ensure no markdown table cell contains a pipe in code; avoid.

Let me draft the AC matrix succinctly:

| AC | Requirement (Mission v0.1.0) | R7 design coverage | Status |
... 22 rows. For AC-019 mention baseline 205 as Mission-declared, not verified.

Now, the "full 26-path matrix" with full repository-relative paths. Use backticks.

Now, "Updated failure matrix" with columns F, Condition, Evidence, Resolution, Persistence, UI, Test.

Now, "Fault-injection test plan" with ~20 tests and expected results. Ensure all required worker race cases are present:
- fast completion before signals
- latch set/thread stopped
- start raises after entry
- start raises before entry
- QTimer before queued signals
- outcomes not overwritten
- no false start-failed
- no false not-executed
- call count zero
- no second worker
- no leaked refs
- bounded liveness
- close guard
- summary cases
- T1 failure
- terminal persistence failure.

Good.

Now, exact wording of the latch pseudo-code. Use a code block.

Now, "Thread ownership" bullet:
- Controller creates Event on GUI thread.
- Worker gets only definition, run_id, Event, optional parent.
- Event has no Qt affinity, no DB, no UI.
- Controller reads `is_set`; worker calls `set`; no other access.
- Event is per-run; cleared/dropped after cleanup; never reused.
- Event is not a cancellation token and does not influence callable.

Now, "Complete worker launch and failure state machine" table. Include `start()` exceptions and events.

Let me be precise about `_on_worker_started` with T3:
- Only if state PREPARED.
- If terminal (T10 already), ignore.
- Set `_monotonic_started`, `_started_signal_seen`.
- T3 persist RUNNING.
- If persistence fails, in-memory RUNNING NOT SAVED, DEGRADED; continue worker (actual outcome still captured).
Good.

`_on_worker_succeeded`:
- If state RUNNING and valid snapshot → T5.
- If state PREPARED → T4 (no confirmed start).
- If terminal → ignore.
- Mark terminal applied; quit thread; emit history.
- If persistence fails → in-memory terminal NOT SAVED; DEGRADED; still terminal; no false SAVED.
- Latch set but state PREPARED? This is the fast-worker case where `started` hasn't been processed yet but `succeeded` arrives first. Can `succeeded` be processed before `started`? Same sender, same receiver, FIFO; no. But if started is lost/ignored? If state PREPARED and succeeded arrives, T4 INDETERMINATE, even though latch set and callable executed. That would be wrong (actual execution, no confirmed start). R7 must handle: if latch is set and a terminal signal arrives while state is PREPARED, is that "completion without confirmed start"? M03 says completion without confirmed start → INDETERMINATE, never PASSED. But the latch proves callable entry, not start signal delivery. Should we set started_at and treat as PASSED? The M03 invariant says PASSED only from RUNNING; T3 requires the started signal. If started is queued and succeeded is queued after, FIFO ensures T3 first. But if the started signal is somehow not delivered (e.g., connection lost), T4 is the truthful fallback: execution happened but start wasn't confirmed; INDETERMINATE. The latch set means "do not claim not executed," but state INDETERMINATE is truthful. The UI should not say "not started." Our message for T4 triggered by completion-without-start should be...? We only emit start-failed at start-time, not for T4 from succeeded. The page sees INDETERMINATE with summary; no false "not executed" message. Good. But the record's summary `INDETERMINATE_SUMMARY` is generic. Fine.
- If latch set and state PREPARED on `succeeded`, T4 is correct per M03; not T10. Do not emit WORKER_START_FAILED. Document.

`_on_worker_failed` similarly: state PREPARED → T4, no start-failed message (the task may have run and failed before start confirmation); state RUNNING → T6.

`_on_thread_finished`:
- If terminal applied, cleanup.
- If latch set + no terminal → outcome settle.
- If latch unset → T4 non-entry; emit WORKER_START_FAILED only if the run never had a confirmed start and no terminal; this is a start failure.
- But if `started` was seen and latch unset (impossible unless run aborted between emit and set), T4; message start failed? The callable didn't execute, so yes.

Need to ensure `_on_thread_finished` doesn't clear `_active_run_id` before the page can show the message. It emits `start_failed` before cleanup; page updates. Fine.

Now, `start_run` exception handling:
- `_launch_worker` can raise from `QThread()` construction or connections/start. Wrap only the launch portion; T1 already committed. If construction fails before latch/thread, no worker; T10? The run is PREPARED and no thread; callable not entered; T4 INDETERMINATE; message WORKER_START_FAILED. Safe.
- If `start()` raises after latch set, defer.
- If `start()` raises before latch set but thread running, defer.
- If `start()` raises before start, T10.
- Do not let exception propagate to UI; start_run returns the (now INDETERMINATE) record.

`start_run` return: after launch exception, return the record found/updated; if T1 failed, return transient PREPARED. Page ignores.

Now, "No false assertion that the task was not executed when the latch is set" — ensure the page never maps `start_run()` return to a message; only `start_failed` codes. `OUTCOME_UNRESOLVED` says may have run. Good.

Now, "T10 could incorrectly replace a real execution with PREPARED → INDETERMINATE" — with latch set, no T10; if terminal arrives, T5/T6 or T4 (if start not confirmed). If no terminal and thread finished, T4/T7 INDETERMINATE outcome-unresolved. This still yields INDETERMINATE for a real execution with no outcome, which is truthful (outcome unknown), not "not executed." Good.

Now, "Actual PASSED/FAILED/INDETERMINATE outcomes are not overwritten by T10" — test each: fast PASSED, FAILED, malformed→INDETERMINATE. Ensure no T10 after terminal.

Now, "No leaked active identity or thread/Worker references after a known failure" — pre-entry start failure: cleanup synchronously; assert refs None. Outcome-unresolved: after settle, refs None. Lifetime uncertain: intentionally retained (fail-closed), test asserts retention, not leak.

Now, the "six M03 states" table. Include legal transitions.

Now, "four job.finished pairs" table:
- T4 PREPARED→INDETERMINATE (including T10).
- T5 RUNNING→PASSED.
- T6 RUNNING→FAILED.
- T7 RUNNING→INDETERMINATE.
No other `job.finished` writes.

Now, "eight A1 codes" row.

Now, "Settings no seeding" etc.

Now, "Application-level DiagnosticsSnapshot codec" etc.

Now, "CI debt" exact. Ensure no claim "nine broken links caused by M04."

Now, final line.

Let me write the answer now. I'll use `—` em dashes sparingly. The final line must use the exact em dash.

I should also include a "Scope statement" that no files were modified. At the end, "No source files modified" per required disposition.

Let me proceed.

# QUANTFORGE WB1-M04 — PLAN REVISION 7

**Worker Execution-Race and Data-Integrity Correction — Strict Read-Only**

| Field | Value |
|---|---|
| Role | `qf-planner` |
| Mode | STRICT READ-ONLY |
| Date | 2026-12-14 |
| Source plan | Revision 6 |
| Checkpoint branch | `assistant/direct-development` |
| Checkpoint HEAD | `55fb8c9b8937b1bfefb4ebfb97b861789ca8a6a4` (OWNER-REPORTED; not Git-verified in this session) |
| Mission | QF-WB1-M04-001 v0.1.0 — DRAFT / NOT APPROVED (per its own header) |
| Implementation | **NOT STARTED** |
| Tests | **NOT EXECUTED** |
| Migration | **NOT EXECUTED** |
| Windows GUI | **NOT EXECUTED** |
| Acceptance | **NOT APPROVED** |
| Implementation authorization | **NOT APPROVED** |
| `qf-implementer` | **NOT ENABLED** |

This document is a planning correction only. It does not authorize implementation, database migration, dependency changes, test execution, application launch, GitHub writes, MCP integration, or any trading operation.

---

## 1. Evidence ledger and current checkpoint

### 1.1 Repository evidence inspected this session

| ID | Evidence | Source | Label |
|---|---|---|---|
| E1 | Mission v0.1.0 has 22 acceptance criteria | `docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md` lines 206–235 | VERIFIED |
| E2 | Mission allowlist is exactly 20 CREATE + 6 MODIFY = 26 paths | same, lines 265–305 | VERIFIED |
| E3 | Mission schema v1 contains only `job_runs`, `settings`, `audit_events` | same, lines 71–79 | VERIFIED |
| E4 | Mission status is DRAFT / OWNER REVIEW REQUIRED / NOT APPROVED / NOT DISPATCHED | same, line 5 | VERIFIED |
| E5 | Worker `run()` currently emits `started`, then invokes the callable, then emits `succeeded`/`failed` | `src/quantforge_workbench/job_controller.py` lines 153–163 | VERIFIED |
| E6 | `_launch_worker` creates `_DiagnosticsWorker`, `QThread`, moves the worker, connects signals, then calls `thread.start()` | same, lines 345–367 | VERIFIED |
| E7 | `_on_thread_finished` currently clears references and converts a nonterminal run to `INDETERMINATE` immediately | same, lines 467–508 | VERIFIED |
| E8 | Six M03 states and the legal one-way transition table | `src/quantforge_workbench/domain/job_models.py` lines 49–93 | VERIFIED |
| E9 | `SESSION_NOTICE_TEXT` is the exact memory-only notice and is displayed | `src/quantforge_workbench/ui/pages/job_center_page.py` lines 84–91 and 168–171 | VERIFIED |
| E10 | The page handler currently calls `start_run(job_id=...)` and ignores its return value | same, lines 255–260 | VERIFIED |
| E11 | MainWindow close guard ignores close while `job_controller.is_active()` and shows `JOB_CLOSE_GUARD_MESSAGE` | `src/quantforge_workbench/ui/main_window.py` lines 440–455 | VERIFIED |
| E12 | Runtime dependency is only `PySide6==6.12.0`; Python is `>=3.11,<3.15` | `pyproject.toml` lines 9–10 | VERIFIED |
| E13 | The unallowlisted page test uses the real `JobController` with an injected job, asserts exactly one run button, no progress/checkbox controls, and scans visible label text | `tests/workbench/test_job_center_page.py` lines 143–146, 226–233, 235–249 | VERIFIED |
| E14 | `test_job_controller.py` currently asserts `_DiagnosticsWorker.__init__` parameters are exactly `self, definition, run_id, parent` | `tests/workbench/test_job_controller.py` lines 330–335 | VERIFIED |
| E15 | Existing cleanup tests assert real QObject destruction via `destroyed` + `shiboken6.isValid`, and that `_worker`/`_thread` become `None` after settlement | same, lines 353–421 | VERIFIED |
| E16 | Session archive files exist in `docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-11/`, including `session-d67bdc39-913a-4c6f-8169-7b209321d236.md` and `session-1c798639-6162-40ce-b5ca-2dca1e8fa38b.md` | directory glob | VERIFIED (presence only; contents not re-read) |

### 1.2 Checkpoint evidence that is not independently verified

| ID | Claim | Basis | Label |
|---|---|---|---|
| C1 | Current remote HEAD is `55fb8c9b8937b1bfefb4ebfb97b861789ca8a6a4` on `assistant/direct-development` | Owner-supplied checkpoint | OWNER-REPORTED / UNVERIFIED |
| C2 | Local working tree is synchronized to that HEAD | Not checked; no Git command executed | UNVERIFIED |
| C3 | 20 CREATE paths are absent in the working tree | Prior read-only glob/absence evidence; not re-run in this final pass | VERIFIED AT EARLIER CHECKPOINT; MUST RE-VERIFY BEFORE IMPLEMENTATION |
| C4 | 6 MODIFY paths are present | Same | VERIFIED AT EARLIER CHECKPOINT |
| C5 | Owner Approval Record v1.2.0 and Execution Addendum 001 v1.0.2 exist and authorize the execution-method boundary | Prior reads | HISTORICAL |
| C6 | Baseline suite is 205 tests | Mission text AC-019; not executed or counted in this session | HISTORICAL / NOT EXECUTED |
| C7 | Latest supplied CI run `48848341068` / #211 is FAILURE with nine broken links from `session-77b59800-e549-4bc9-bd67-2f1313acdd69.md` | Owner-supplied history; no GitHub query performed | UNVERIFIED / HISTORICAL |

### 1.3 Execution evidence

| Activity | Status |
|---|---|
| Tests | **NOT EXECUTED** |
| Migration | **NOT EXECUTED** |
| Application launch | **NOT EXECUTED** |
| Windows GUI | **NOT EXECUTED** |
| `pip check` | **NOT EXECUTED** |
| Git status / HEAD verification | **NOT EXECUTED** |
| GitHub / CI query | **NOT EXECUTED** |

**Checkpoint rule:** the Mission's draft baseline `5f89e836e881698945eae01a59b33fdc2d4933f8` is historical. Implementation must re-read and pin the exact live `assistant/direct-development` HEAD immediately before any edit. If it is not `55fb8c9b8937b1bfefb4ebfb97b861789ca8a6a4`, stop and re-plan. No older HEAD may be reused.

---

## 2. Revision 6 → Revision 7 correction matrix

### 2.1 Corrections

| ID | Revision 6 defect | Revision 7 correction | Invariant preserved |
|---|---|---|---|
| R7-C1 | §9.4 treated `isRunning() == False AND state == PREPARED` as proof of non-execution | Replace with a per-run execution-entry latch; `isRunning()` is never sole evidence | M03 one-worker model; no new state |
| R7-C2 | No worker-entry marker existed | Controller creates a `threading.Event`, passes it to the worker, worker sets it immediately before the callable | Worker receives no DB/service/repository/UI object |
| R7-C3 | T10 could fire after a fast worker had already entered and finished | T10 forbidden whenever the latch is set; T10 permitted only with latch unset plus thread-dead/never-started evidence | PREPARED → INDETERMINATE remains legal; no new transition |
| R7-C4 | `_on_thread_finished` immediately converted a nonterminal run to `INDETERMINATE` | When the latch is set, defer resolution so queued `started`/`succeeded`/`failed` signals can land; otherwise use outcome-unresolved resolution | Terminal finality; no overwrite of actual outcomes |
| R7-C5 | Uncertain-thread liveness retained the guard but had no exact policy | Exact bounded re-check schedule, evidence rules, lifetime retention, close behavior, fixed message, and startup recovery | MainWindow close guard unchanged; no terminate/retry |
| R7-C6 | `summary` was exempted from byte-length equality but had no embedded-NUL rejection | Add `instr(summary, char(0)) = 0` in SQL and `"\x00" in summary` in Python; keep 1–512 characters | Unicode and M03 em dash preserved; no truncation |
| R7-C7 | Both `start_failed` and the `start_run()` return value communicated failures, allowing duplicate UI messages | `start_failed` is the sole UI notification owner; the page ignores the return value for display | `SESSION_NOTICE_TEXT`, one-button rule, no nav change |
| R7-C8 | A failure message could imply “not executed” after actual execution | Message taxonomy separates persistence failure, worker-start failure, uncertain liveness, and outcome-unresolved; “may have run” wording is mandatory when the latch is set | Truthful evidence; no false claim |
| R7-C9 | Cleanup/ref-retention behavior was not fully specified for the race | Cleanup only after terminal resolution or reliable non-entry; lifetime-uncertain runs intentionally retain the guard and references | No unsafe deletion of a possibly running thread |
| R7-C10 | A separate T10 persistence pair would have added a fifth `job.finished` pair | T10 is a resolution trigger persisted through T4; exactly four `job.finished` pair sites remain | Exactly four `job.finished` pairs |

### 2.2 Revision 6 invariants retained unchanged

| Invariant | Revision 7 treatment |
|---|---|
| Exactly eight A1 storage-bootstrap codes | A1-01 … A1-08 retained verbatim; no ninth code added; no rename/merge/reorder |
| Separate non-storage `APP_UI_INITIALIZATION_FAILED` | Retained as a distinct UI-composition failure; not an A1 code |
| No Settings seeding | Migration creates an empty `settings` table; code-defined defaults are not inserted at bootstrap |
| Strict Python integer validation before SQL | Retained; `type(value) is int` and range checks before binding |
| SQLite INTEGER-affinity limitation | Documented accurately: SQLite would accept `3.0`/`True` as integer; Python must reject before SQL |
| NUL protection on ASCII-only identifiers | Retained for job IDs, versions, event types, UUID text, etc. |
| Six M03 states and exact legal transitions | Unchanged: PREPARED, RUNNING, PASSED, FAILED, BLOCKED, INDETERMINATE |
| Exactly four `job.finished` pairs | T4, T5, T6, T7 only; T10 folds into T4 |
| Correct INDETERMINATE shapes | No fabricated start, duration, or result |
| Canonical UUID validation | `uuid.UUID(run_id_text)` remains the only parse path |
| M03 `domain/job_registry.py` legacy Qt-import exception | Retained and documented; no new Domain/Application import of Qt or UI |
| No Application/Domain import of `ui.navigation` | Retained; domain settings use a fixed ID allowlist with a consistency test |
| Application-level `DiagnosticsSnapshot` codec | Retained; explicit versioned JSON, no pickle/dynamic import |
| All-or-nothing Audit reads | Retained; viewer reads a consistent snapshot |
| Production persistent-service composition before `QApplication` | Retained; DB/migration/recovery precede Qt UI creation |
| `SAVED` only after successful commit or hydration | Retained; no optimistic persistence claim |
| PREPARED commit before worker launch | Retained; T1 must commit before `_launch_worker` |
| No worker DB/service/repository/UI references | Retained; the only added worker object is a `threading.Event` |
| MainWindow close guard unchanged | Retained exactly; lines 440–455 are not modified in behavior |
| No silent memory fallback | Retained; production requires persistence; `repository=None` is an explicit test mode only |
| No raw exceptions, tracebacks, secrets, or paths persisted | Retained; only safe error class names and fixed text |

---

## 3. Execution-entry latch — exact design and thread ownership

### 3.1 Type and ownership

- Type: Python standard-library `threading.Event`.
- Created by: `JobController` on the GUI/application thread, once per launch, inside `_launch_worker`.
- Owned by: `JobController`, stored as `self._entry_latch`.
- Passed to: `_DiagnosticsWorker` as a constructor argument. It is the only new worker argument.
- Read by: the controller on the GUI thread via `is_set()`.
- Set by: the worker thread once, via `set()`.
- Lifetime: exactly one run. It is never reused, never reset, and is dropped only when the run’s cleanup is finalized.
- It exposes no database connection, repository, service, controller, page, widget, history, or navigation object.

### 3.2 Worker ordering

```python
@Slot()
def run(self) -> None:
    self.started.emit(self._run_id)   # queued to the GUI thread
    self._entry_latch.set()           # execution entry is now recorded
    try:
        result = self._definition.callable()
    except BaseException as exc:      # noqa: BLE001
        self.failed.emit(self._run_id, type(exc).__name__)
    else:
        self.succeeded.emit(self._run_id, result)
```

The ordering is deliberate:

1. `started` preserves the existing M03 lifecycle signal and queued GUI transition.
2. The latch is set **after** `started` and **immediately before** the callable.
3. The callable is invoked only after the latch is set.

### 3.3 Guarantees

| Observation | Guarantee |
|---|---|
| `latch.is_set()` is true | The worker reached the statement immediately before the callable. The callable is entering, executing, or has executed. The system must never claim “definitely not started.” |
| `latch.is_set()` is false while the thread may still run | No conclusion. The worker may be between `started.emit()` and `set()`, or not scheduled yet. |
| `latch.is_set()` is false and the thread is known dead (finished) | The callable was not entered. A QThread cannot restart, and the controller never calls `start()` again. |
| `latch.is_set()` is false and `start()` raised before the thread started | The callable was not entered. This is the pre-start failure case. |
| `latch.is_set()` is false and the thread state query fails | No conclusion; treat as uncertain and retain the guard. |
| `latch.is_set()` is true and no terminal outcome arrives | The task may have run; resolve only as outcome-unresolved `INDETERMINATE`, never as “not executed.” |

`threading.Event` uses an internal lock, so `set()` and `is_set()` are synchronized across threads. The latch is not a cancellation token, timeout, retry trigger, or success indicator.

### 3.4 Why this is stronger than `isRunning()`

`QThread.isRunning()` answers “is the thread currently running?”, not “was the callable entered?” A very short worker can:

1. enter `run()`,
2. emit `started`,
3. set the latch,
4. invoke and finish the callable,
5. emit `succeeded`/`failed`,
6. end the thread,

before the GUI thread processes any queued worker signal. At that moment `isRunning()` may already be false while the controller still sees PREPARED. The latch remains true, permanently recording that entry occurred. `isRunning()` alone cannot do that.

### 3.5 Alternatives considered

| Alternative | Assessment | Decision |
|---|---|---|
| `isRunning()` / `isFinished()` only | Cannot distinguish “never entered” from “entered and finished before queued signals” | Rejected |
| Worker `entered` Qt signal only | Queued; may be delayed behind the very signals it is meant to order around; not observable synchronously | Rejected as sole evidence |
| `QThread` subclass overriding `run()` | Would simplify some cleanup, but replaces the accepted M03 worker-object lifecycle and its destruction evidence | Not chosen; preserves M03 architecture |
| `threading.Lock` + boolean | Equivalent to `Event`, more code and easier to misuse | Rejected |
| `QSemaphore` / Qt atomic | Qt-specific, less directly testable with stdlib unit tests | Rejected |
| **`threading.Event`** | Atomic, synchronous, stdlib, thread-safe, no Qt affinity, minimal surface | **Selected** |

### 3.6 Worker signature change and the allowed test update

The worker constructor becomes:

```python
def __init__(
    self,
    definition: JobDefinition,
    run_id: uuid.UUID,
    entry_latch: threading.Event,
    parent: QObject | None = None,
) -> None:
```

The existing structural test in `tests/workbench/test_job_controller.py` (lines 330–335) must be updated to expect:

```text
["self", "definition", "run_id", "entry_latch", "parent"]
```

This is within the approved MODIFY path. The test’s intent — no UI/service/DB object — remains preserved; the latch is an explicit synchronization primitive, not a service reference. `tests/workbench/test_job_center_page.py` does not import `_DiagnosticsWorker` and remains unmodified.

---

## 4. Complete worker launch and failure state machine

### 4.1 Launch sequence

```text
start_run(job_id)
  │
  ├─ active run exists ──────────────► T8 BLOCKED record; no worker; no latch
  ├─ no matching definition ────────► T8 BLOCKED precondition; no worker
  ├─ storage DEGRADED ──────────────► T8 BLOCKED; memory-only NOT SAVED; no worker
  │
  └─ create PREPARED record
       │
       ├─ T1 commit fails ──────────► no history append; no worker; no latch
       │                              start_failed(PREPARED_PERSIST_FAILED)
       │                              return transient PREPARED record (display ignored)
       │
       └─ T1 committed
            │
            ├─ set _active_run_id
            ├─ create _entry_latch = threading.Event()
            ├─ create _DiagnosticsWorker(definition, run_id, latch)
            ├─ create QThread; move worker; wire signals
            ├─ thread.finished -> _on_thread_finished
            ├─ thread.finished -> worker.deleteLater
            └─ thread.start()
                 │
                 ├─ normal return ─────────────► await signals
                 │
                 └─ raises
                      │
                      ├─ latch.is_set() ──────► entered; await outcome
                      │                          no T10, no start-failed
                      │
                      ├─ thread.isRunning() ──► may enter; begin liveness probes
                      │                          no T10, no start-failed
                      │
                      ├─ thread.isFinished() ─► thread ran and ended;
                      │                          latch unset => non-entry
                      │                          T10 via T4; start_failed(WORKER_START_FAILED)
                      │
                      └─ isRunning false, isFinished false
                           │
                           └─ QThread.start() raised without starting
                              (approved Qt contract)
                              => non-entry; T10 via T4
                              => start_failed(WORKER_START_FAILED)
                              => cleanup
```

**Qt contract assumption:** a raised `QThread.start()` leaves the thread not started; a successfully started thread either reports running or finishes. The controller never calls `start()` a second time. Tests model both branches explicitly.

### 4.2 Event/state table

| Event | Entry latch | Thread state | Terminal outcome seen | Controller action | Persistence | UI notification |
|---|---|---|---|---|---|---|
| `start_run` while active | absent | — | — | T8 BLOCKED | T8 | none |
| T1 commit failure | absent | — | — | no launch | none | `PREPARED_PERSIST_FAILED` |
| `start()` raises before start | unset | not running, not finished | no | T10 → T4 | INDETERMINATE | `WORKER_START_FAILED` |
| `start()` raises after entry | set | running or finished | no | wait for signals | none yet | none |
| `start()` raises, thread running, latch unset | unset | running | no | liveness probes | none yet | none until resolved |
| `started` signal | any | — | no | T3 PREPARED→RUNNING | T3 | none |
| `succeeded` with RUNNING + valid snapshot | any | — | yes | T5 RUNNING→PASSED | T5 | none |
| `succeeded` with PREPARED | set or unset | — | yes | T4 PREPARED→INDETERMINATE | T4 | none; no “not executed” claim |
| `failed` with RUNNING | any | — | yes | T6 RUNNING→FAILED | T6 | none |
| `failed` with PREPARED | set or unset | — | yes | T4 PREPARED→INDETERMINATE | T4 | none; no “not executed” claim |
| `thread.finished`, terminal already applied | any | finished | yes | cleanup | already committed | none |
| `thread.finished`, latch unset, no terminal | unset | finished | no | T10 → T4 | INDETERMINATE | `WORKER_START_FAILED` |
| `thread.finished`, latch set, no terminal | set | finished | no | outcome settle; then T4/T7 | INDETERMINATE | `WORKER_OUTCOME_UNRESOLVED` |
| liveness probes exhausted, thread may run | any | unknown/running | no | retain guard for process lifetime | none | `WORKER_START_UNCERTAIN` |
| duplicate/stale signal | any | — | any | ignore | none | none |
| terminal persistence failure | any | — | yes | keep in-memory terminal; mark `NOT SAVED`; DEGRADED | none | separate storage warning |

### 4.3 Signal-handler rules

**`_on_worker_started(run_id_text)`**

- Resolve the run by canonical UUID.
- Ignore if the run is missing or not `PREPARED`.
- Set `self._monotonic_started` and `self._started_signal_seen = True`.
- Perform T3: PREPARED → RUNNING with `started_at=now`, `summary=RUNNING_SUMMARY`.
- If T3 persistence fails: keep the in-memory RUNNING record, mark `NOT SAVED`, set storage DEGRADED, and continue collecting the actual outcome. Do not claim it was saved.
- Never use the latch to skip T3.

**`_on_worker_succeeded(run_id_text, payload)`**

- Resolve the run; ignore stale/terminal.
- If state is `RUNNING` and `validate_diagnostics_snapshot(payload)` is true: T5 → PASSED with typed result and monotonic duration.
- If state is `RUNNING` and the payload is invalid/missing: T7 → INDETERMINATE with no result.
- If state is `PREPARED`: T4 → INDETERMINATE (completion without confirmed start); never PASSED.
- If the latch is set and state is PREPARED, this is still T4, not T10. The task may have executed; the record must not say “not executed.”
- Mark `self._terminal_outcome_applied = True`.
- Ask the worker thread to quit via the existing `quit()` path.
- If persistence fails, keep the actual in-memory terminal outcome, mark `NOT SAVED`, and expose DEGRADED.

**`_on_worker_failed(run_id_text, error_class)`**

- Resolve the run; ignore stale/terminal.
- If `RUNNING`: T6 → FAILED with class-name-only `error_detail`; never a message/traceback.
- If `PREPARED`: T4 → INDETERMINATE, no fabricated start or duration.
- Mark terminal outcome applied; quit the thread; persist atomically or mark `NOT SAVED`.

**`_on_thread_finished()`**

- Capture `run_id`, latch, elapsed, thread, and whether terminal was applied.
- If terminal applied: finalize cleanup.
- If latch is unset: reliable non-entry; T10 → T4; emit `WORKER_START_FAILED` once; finalize cleanup.
- If latch is set and terminal is not applied: start the outcome-settle schedule; **do not** transition immediately and **do not** clear the active identity yet.
- Finalize cleanup only after the deferred outcome resolution completes.
- Never touch the worker C++ object from this handler; `worker.deleteLater` remains connected directly to `thread.finished`.
- Never use `QThread.terminate()`, forced deletion, or cross-thread deletion.

### 4.4 Cleanup rules

| Path | References cleared | Guard cleared | Notes |
|---|---|---|---|
| Normal PASSED/FAILED/INDETERMINATE + thread finished | `_worker`, `_thread`, `_entry_latch`, `_monotonic_started` | Yes | `thread.deleteLater()`; worker destroyed by existing Qt pattern |
| T10 non-entry | Same | Yes | Thread never started or already finished; safe |
| Outcome-unresolved after finished thread | Same | Yes | T4/T7 written first |
| Lifetime uncertain, thread may still run | **Retained intentionally** | **No** | Fail-closed; not a leak |
| T1 persistence failure | No latch/thread created | Yes | No worker |
| Pre-start `start()` failure | Clear after T10/T4 | Yes | Never-started QThread scheduled for deletion |

**Qt limitation:** if `QThread.start()` raises before the thread starts, the controller can safely delete the `QThread` object on the GUI thread, but a `QObject` worker already moved to that never-started thread cannot be safely destroyed from the GUI thread. The controller disconnects worker signals and drops its Python references. The inert C++ worker object may persist until process exit. This is a documented, bounded Qt lifecycle limitation, not an active controller reference leak. No forced or cross-thread deletion is permitted.

---

## 5. Exact uncertain-thread liveness and recovery policy

### 5.1 Definitions

| Term | Meaning |
|---|---|
| **Non-entry** | Latch unset **and** the thread is known finished, or `start()` raised without starting the thread. The callable was never entered and the thread cannot execute it later. |
| **Outcome uncertainty** | `thread.finished` observed with the latch set, but no terminal outcome has been processed. The thread is dead; only queued outcome delivery is unresolved. |
| **Liveness uncertainty** | No terminal outcome, no `thread.finished`, and the controller cannot establish whether the thread is running or dead. |
| **Lifetime uncertainty** | Liveness uncertainty that remains after the bounded probes. The guard is retained for the rest of the process. |

### 5.2 Liveness probe schedule

Triggered when liveness is uncertain — for example, `start()` raises while the thread appears neither clearly running nor clearly finished, or a state query fails.

| Probe | Delay after detection | Action |
|---|---|---|
| P0 | 0 ms (immediate) | Read latch, `isRunning()`, `isFinished()`, terminal flag, finished flag |
| P1 | +100 ms | Same |
| P2 | +500 ms | Same |
| P3 | +1500 ms | Same; final automatic probe |

Exactly four reads. No further automatic reads after P3. The reads are read-only and run on the GUI thread. Each probe is tagged with `(run_id, generation)`; stale probes are ignored.

### 5.3 Evidence that clears uncertainty

In priority order:

1. **Terminal outcome processed** — resolve via T5, T6, or T4; stop probes.
2. **`thread.finished` observed**:
   - latch unset → non-entry; T10 → T4; `WORKER_START_FAILED`.
   - latch set → switch to outcome-settle; do not T10.
3. **`latch.is_set()` true** — never T10; keep waiting for an outcome. If the thread is still running at P3, retain the guard.
4. **`thread.isFinished()` true and latch unset** — non-entry; T10 → T4.
5. **`thread.isRunning()` true** — uncertainty not cleared; continue to the next probe.
6. **State query raises** (`RuntimeError` from a dead C++ object, etc.) — no conclusion; continue; retain the guard after P3.

`isRunning() == False` is never sufficient by itself.

### 5.4 Outcome-settle schedule after `thread.finished` with latch set

The thread is dead, so liveness is resolved; only queued outcome delivery is pending.

| Check | Delay | Action |
|---|---|---|
| S0 | 0 ms | Allow one event-loop turn; if terminal applied, resolve |
| S1 | +250 ms | If terminal applied, resolve |
| S2 | +1000 ms | If terminal applied, resolve; otherwise T4/T7 INDETERMINATE with `WORKER_OUTCOME_UNRESOLVED` |

Exactly three checks. If a terminal signal arrives after S2, terminal finality means it is ignored; the run remains truthfully `INDETERMINATE`, not falsely passed. This is a fail-closed limitation.

### 5.5 Behavior after P3 with no resolving evidence

- The active guard **remains for the rest of the process**.
- `_active_run_id`, `_thread`, `_worker`, and `_entry_latch` are **retained**.
- `is_active()` returns true.
- No second worker may start; `start_run()` returns BLOCKED.
- `start_failed(WORKER_START_UNCERTAIN)` is emitted exactly once.
- The fixed message `WORKER_START_UNCERTAIN_MESSAGE` remains visible.
- No cancellation, no `QThread.terminate()`, no forced deletion, no automatic retry, no relaunch, no timeout-based success.
- The existing MainWindow close guard sees `is_active() == true`, ignores the close event, and shows `JOB_CLOSE_GUARD_MESSAGE`.
- Normal application close is impossible while uncertainty remains. This is the fail-closed policy, stated explicitly.
- External process termination is the only exit. The committed PREPARED/RUNNING row remains in the database.
- At the next successful application startup, T2/T9 recovery converts every committed PREPARED/RUNNING row to `INDETERMINATE` with a truthful finish timestamp, no fabricated duration/result, and a `job.recovered_indeterminate` audit event. No task is resumed or retried.
- If the worker later emits a terminal signal, the still-connected controller handles it and resolves normally; if the thread later finishes with latch set and no terminal, outcome-settle applies; then cleanup.

### 5.6 Fixed lifetime message

`WORKER_START_UNCERTAIN_MESSAGE`:

> “The diagnostics worker’s execution state could not be confirmed. The run remains active, further runs are blocked, and normal close is disabled. If the application is terminated externally, the next startup will mark this run INDETERMINATE.”

This text contains no path, secret, username, hostname, traceback, or fabricated metric.

---

## 6. Corrected `summary` validation

### 6.1 Problem

Revision 6 correctly avoided byte-length equality because valid M03 summary text includes an em dash (U+2014), which is one character but three UTF-8 bytes. However, `length(summary)` alone does not reject an embedded NUL. SQLite's `length()` on text counts characters up to the first NUL, so a string like `'A' || char(0) || <511 characters>` can report length 1 and evade a 1–512 length check.

### 6.2 SQLite schema-v1 constraint

In `src/quantforge_workbench/infrastructure/sqlite_migrations.py` (CREATE path), the `job_runs.summary` column is defined as:

```sql
summary TEXT NOT NULL
    CHECK (length(summary) BETWEEN 1 AND 512)
    CHECK (instr(summary, char(0)) = 0)
```

- `instr(summary, char(0)) = 0` rejects any embedded NUL.
- `length(summary)` counts Unicode characters, so the em dash counts as one.
- No `CAST(summary AS BLOB)` length equality is used.
- No truncation or coercion is used.
- `summary` remains `NOT NULL`; SQLite `CHECK` constraints pass on NULL unless `NOT NULL` is present.
- This is an integrity constraint in the existing schema-v1 table, not a new table, index, trigger, or schema-version bump.

### 6.3 Python pre-SQL validation

In `src/quantforge_workbench/infrastructure/sqlite_job_run_repository.py` (CREATE path):

```python
def _validate_summary(summary: str) -> None:
    if not isinstance(summary, str):
        raise JobPersistenceValidationError("summary must be text")
    if "\x00" in summary:
        raise JobPersistenceValidationError("summary must not contain NUL")
    if not (1 <= len(summary) <= 512):
        raise JobPersistenceValidationError("summary length is invalid")
```

- Runs before any SQL bind.
- Counts Python characters; preserves Unicode.
- Rejects NUL without truncation.
- Error text never includes the offending value.
- SQL remains parameterized.

### 6.4 Required `summary` tests

All in `tests/workbench/test_job_run_persistence.py` (CREATE path), plus one raw-SQL constraint test in `tests/workbench/test_sqlite_database.py` (CREATE path).

| Input | Python pre-check | SQLite CHECK | Expected persistence |
|---|---|---|---|
| `"A"` | accept | pass | stored |
| `"—"` (M03 em dash text) | accept | pass | stored |
| `"Résumé — 診断 ✓"` | accept | pass | stored |
| `"A\x00/B"` | reject | reject if raw | no row |
| `"A\x00"` | reject | reject if raw | no row |
| `"\x00A"` | reject | reject if raw | no row |
| `""` | reject | reject | no row |
| 512 characters | accept | pass | stored |
| 513 characters | reject | reject | no row |
| Raw SQL insert using `char(0)` | bypassed by test | `IntegrityError` | no row |
| Em dash byte length vs character length | — | confirms `length()` == 1, bytes == 3 | no false rejection |

No test truncates or coerces the value.

### 6.5 Files not modified

- `src/quantforge_workbench/domain/job_models.py` is **not modified**.
- `src/quantforge_workbench/ui/pages/job_center_page.py` is not the validation owner.
- `tests/workbench/test_job_center_page.py` is **not modified**.

---

## 7. UI failure-notification contract

### 7.1 Single owner

`JobController.start_failed = Signal(str)` is the **sole** owner of start-failure UI notifications.

The page’s run handler becomes:

```python
def handler(_checked: bool = False) -> None:
    self._clear_run_notice()
    self._controller.start_run(job_id=job_id)  # return value intentionally ignored
```

The page **must not** branch on the `start_run()` return value to display a message. The return value remains for tests/compatibility and for callers that need the record, but it is not a notification channel.

### 7.2 Page presentation

- Add one `QLabel` named `job_run_notice` to the Job Center page.
- Initially empty and hidden.
- `setWordWrap(True)`.
- No new button, no new navigation entry, no progress control, no checkbox.
- Exactly one run button remains.
- `SESSION_NOTICE_TEXT` remains byte-for-byte unchanged and remains visible.
- The notice is memory-only; nothing is persisted.
- The notice text contains no `%`, “success rate,” “throughput,” path, secret, username, hostname, or traceback.

The existing unallowlisted page test asserts exactly one `QPushButton`, no `QProgressBar`, no `QCheckBox`, and scans non-empty label text for banned metric words. A hidden/empty label does not affect those assertions. No modification to `tests/workbench/test_job_center_page.py` is required or permitted.

### 7.3 Codes and messages

| Code | Trigger | Exact message constant | Meaning |
|---|---|---|---|
| `PREPARED_PERSIST_FAILED` | T1 commit failed; no worker launched | `PREPARED_PERSISTENCE_FAILED_MESSAGE` | “The diagnostics task was not started because its initial record could not be saved. Nothing was executed and no retry occurred.” |
| `WORKER_START_FAILED` | `start()` raised before thread start, or thread finished with latch unset | `WORKER_START_FAILED_MESSAGE` | “The diagnostics task could not be started. The run was not executed and will not be retried.” |
| `WORKER_START_UNCERTAIN` | P3 exhausted while the thread may still run | `WORKER_START_UNCERTAIN_MESSAGE` | Fixed lifetime uncertainty text in §5.6 |
| `WORKER_OUTCOME_UNRESOLVED` | S2 reached with latch set, thread finished, no terminal outcome | `WORKER_OUTCOME_UNRESOLVED_MESSAGE` | “The diagnostics task may have run, but no result was received. The run is recorded as INDETERMINATE; it was not retried.” |

Rules:

- Emit each code at most once per run.
- Never emit `WORKER_START_FAILED` when the latch is set.
- Never emit a “not executed” message for a latch-set run.
- A normal successful run emits no `start_failed` code.
- A BLOCKED start (active/precondition) does **not** emit `start_failed`; it remains the existing M03 BLOCKED history behavior.
- Post-outcome persistence failure is a separate storage-health warning, not a `start_failed` code.

### 7.4 Tests

Added to `tests/workbench/test_ui_smoke.py` (MODIFY path):

- Signal connection exists on a production controller.
- Exactly one notice label; no new buttons.
- Each code maps to exactly one message.
- No duplicate message after a successful run.
- No message when the latch is set and the task actually ran.
- `SESSION_NOTICE_TEXT` remains exact and visible.
- Ten navigation entries and seven capability statuses remain unchanged.

`tests/workbench/test_job_center_page.py` remains untouched.

---

## 8. Complete transaction sequences

### 8.1 Transaction table

| ID | Trigger | From → To | Row write | Audit event | Atomic | On failure |
|---|---|---|---|---|---|---|
| T1 | Accepted explicit start | ∅ → PREPARED | insert | `job.prepared` | Yes | No worker; `PREPARED_PERSIST_FAILED`; no history append |
| T2 | Startup, stale PREPARED | PREPARED → INDETERMINATE | update | `job.recovered_indeterminate` | Yes, same recovery transaction as T9 | Startup fails closed, nonzero exit |
| T3 | Worker `started` | PREPARED → RUNNING | update | `job.started` | Yes | In-memory RUNNING retained, `NOT SAVED`, DEGRADED |
| T4 | Completion without confirmed start; **also T10 non-entry** | PREPARED → INDETERMINATE | update | `job.finished` | Yes | In-memory INDETERMINATE retained, `NOT SAVED`, DEGRADED |
| T5 | `succeeded` + RUNNING + valid snapshot | RUNNING → PASSED | update + typed result | `job.finished` | Yes | In-memory PASSED retained, `NOT SAVED`, DEGRADED |
| T6 | `failed` + RUNNING | RUNNING → FAILED | update + error class | `job.finished` | Yes | In-memory FAILED retained, `NOT SAVED`, DEGRADED |
| T7 | Thread finished + RUNNING + no terminal | RUNNING → INDETERMINATE | update | `job.finished` | Yes | In-memory INDETERMINATE retained, `NOT SAVED`, DEGRADED |
| T8 | Second start / precondition / storage degraded | ∅ → BLOCKED | insert + audit (normal), or memory-only when DEGRADED | `job.blocked` | Yes when storage healthy | Memory-only BLOCKED `NOT SAVED` |
| T9 | Startup, stale RUNNING | RUNNING → INDETERMINATE | update | `job.recovered_indeterminate` | Yes, same recovery transaction as T2 | Startup fails closed |
| T10 | Non-entry **resolution trigger** | PREPARED → INDETERMINATE | **uses T4** | `job.finished` | Via T4 | Via T4 |

**Important:** T10 is not a separate persistence pair. It is the decision rule that authorizes the T4 transaction when non-entry is proven. This preserves exactly four `job.finished` pair sites.

### 8.2 Exactly four `job.finished` pairs

| Pair | Transition | Condition |
|---|---|---|
| 1 | PREPARED → INDETERMINATE (T4) | Completion without confirmed start, reliable non-entry (T10), or deferred outcome-unresolved from PREPARED |
| 2 | RUNNING → PASSED (T5) | Valid typed snapshot after confirmed RUNNING |
| 3 | RUNNING → FAILED (T6) | Exception class only after confirmed RUNNING |
| 4 | RUNNING → INDETERMINATE (T7) | Thread finished without terminal outcome, or deferred outcome-unresolved from RUNNING |

No other code path may write a `job.finished` audit event.

### 8.3 INDETERMINATE shapes

| Origin | `started_at` | `finished_at` | `duration_seconds` | `result` | `summary` | `error_detail` |
|---|---|---|---|---|---|---|
| T4 from PREPARED | `None` | set | `None` | `None` | `INDETERMINATE_SUMMARY` | `""` |
| T7 from RUNNING | preserved | set | monotonic elapsed | `None` | `INDETERMINATE_SUMMARY` | `""` |
| T10 via T4 | `None` | set | `None` | `None` | `INDETERMINATE_SUMMARY` | `""` |
| Deferred outcome-unresolved from PREPARED | `None` | set | `None` | `None` | `INDETERMINATE_SUMMARY` | `""` |
| Deferred outcome-unresolved from RUNNING | preserved | set | monotonic elapsed | `None` | `INDETERMINATE_SUMMARY` | `""` |

No fabricated start timestamp, duration, result, or success claim.

### 8.4 Startup recovery

At successful startup, in one transaction:

1. Select all committed `PREPARED` and `RUNNING` rows.
2. Convert each to `INDETERMINATE`.
3. Set a truthful finish timestamp (startup time); do not invent start/duration/result.
4. Append one `job.recovered_indeterminate` event per row.
5. Commit all or roll back all.
6. Do not auto-run, resume, or retry.

T2 covers PREPARED; T9 covers RUNNING. They are logical cases of one physical recovery transaction.

---

## 9. Storage gate transition table

| Gate | When | Preconditions | Allowed transition | Atomic write set | Failure behavior |
|---|---|---|---|---|---|
| G0 | Application start | Database may be absent | None → schema v1 | Migration DDL + `user_version=1` | Exit nonzero; do not create UI |
| G0b | Application start | `user_version > 1` | None | None | Reject newer schema; exit nonzero; no downgrade/recreate |
| G1 | `start_run` accepted | No active run | ∅ → PREPARED (T1) | `job_runs` insert + `job.prepared` | No worker; `PREPARED_PERSIST_FAILED` |
| G2 | T1 committed | Latch not yet set | Launch worker | No DB write | Start failure handling per §4 |
| G3 | `started` signal | Row PREPARED | PREPARED → RUNNING (T3) | Update + `job.started` | In-memory RUNNING `NOT SAVED`; DEGRADED |
| G4 | `succeeded` + RUNNING | Valid snapshot | RUNNING → PASSED (T5) | Update + result + `job.finished` | In-memory PASSED `NOT SAVED`; DEGRADED |
| G5 | `failed` + RUNNING | Safe class name | RUNNING → FAILED (T6) | Update + `job.finished` | In-memory FAILED `NOT SAVED`; DEGRADED |
| G6 | Completion without start | Row PREPARED | PREPARED → INDETERMINATE (T4) | Update + `job.finished` | In-memory INDETERMINATE `NOT SAVED`; DEGRADED |
| G7 | Thread finished, no terminal | Row RUNNING | RUNNING → INDETERMINATE (T7) | Update + `job.finished` | In-memory INDETERMINATE `NOT SAVED`; DEGRADED |
| G8 | T10 non-entry | Latch unset; thread dead/never started | PREPARED → INDETERMINATE via T4 | Update + `job.finished` | Same as T4 |
| G9 | Second start / precondition | Active or invalid | ∅ → BLOCKED (T8) | Insert + `job.blocked` | Memory-only BLOCKED `NOT SAVED` |
| G10 | Startup recovery | Stale PREPARED/RUNNING | → INDETERMINATE (T2/T9) | Updates + `job.recovered_indeterminate` | Startup fails closed |
| G11 | Settings save | Valid key/type/range | Update setting | `settings` update + `settings.changed` | Previous value retained; clear error |
| G12 | Audit read | None | Read-only | Consistent read transaction | Error shown; no partial display |

Gate rules:

- No DB operation runs in the worker thread.
- No `SAVED` label is shown before commit or hydration.
- After a post-outcome persistence failure, state-changing operations are disabled and storage health is DEGRADED.
- There is no memory-only success fallback.
- No new table, index, trigger, schema version, or dependency is introduced.

---

## 10. Full fault-injection test plan

All tests are **PLANNED / NOT EXECUTED**. Worker/race tests go in `tests/workbench/test_job_controller.py`; summary tests in `tests/workbench/test_job_run_persistence.py` and `tests/workbench/test_sqlite_database.py`; page notification tests in `tests/workbench/test_ui_smoke.py`.

| Test ID | Scenario | Deterministic method | Expected result |
|---|---|---|---|
| R7-T01 | Worker completes before GUI processes queued signals | Callable sets a `threading.Event` and returns; GUI waits on it without processing events | Latch set; controller still PREPARED; after pumping, final PASSED, never T10 |
| R7-T02 | Latch set while thread has stopped | Same as T01; assert `latch.is_set()` and thread not running before pumping | No non-entry classification; no `WORKER_START_FAILED` |
| R7-T03 | `thread.start()` raises after the worker entered the callable | Test `QThread` wrapper starts the real thread, waits for a callable-entry event, then raises | No T10; terminal PASSED; no start-failed message; no false “not executed” |
| R7-T04 | `thread.start()` raises before the worker enters | Fake thread whose `start()` raises immediately; `isRunning()`/`isFinished()` false | T10 → T4 INDETERMINATE; collector call count zero; `WORKER_START_FAILED` once; cleanup |
| R7-T05 | QTimer/probe runs before queued worker signals | Invoke the probe method directly while signals are queued and latch is set | No T10; no non-entry claim; later signals resolve normally |
| R7-T06 | Actual PASSED/FAILED/INDETERMINATE not overwritten by T10 | Parameterized fast outcomes: valid snapshot, exception, malformed payload | Final states PASSED, FAILED, INDETERMINATE respectively; no T10 rewrite |
| R7-T07 | No false `WORKER_START_FAILED` after actual execution | Connect to `start_failed`; fast successful run | Signal list empty |
| R7-T08 | No false “not executed” claim when latch is set | Latch-set, thread-finished, no terminal; settle | `INDETERMINATE` + `WORKER_OUTCOME_UNRESOLVED`; no “not executed” text |
| R7-T09 | Collector count zero for genuinely never-entered worker | Pre-start raise fake; counting callable | Calls list empty |
| R7-T10 | No concurrent second worker | Blocking first callable; second `start_run` | Second is BLOCKED; one thread; one latch; call count unchanged |
| R7-T11 | No leaked active identity/thread/worker refs after known failure | Pre-start raise; pump | `_active_run_id is None`, `_thread is None`, `_worker is None`, `_entry_latch is None` |
| R7-T12 | Bounded liveness probes 0/100/500/1500 | Fake thread reports ambiguous state; record probe timestamps | Exactly four reads; no fifth automatic read; guard retained |
| R7-T13 | Lifetime uncertainty retains guard | Fake thread never resolves; no terminal | `is_active()` true; refs retained; one `WORKER_START_UNCERTAIN`; no retry |
| R7-T14 | Close guard blocks while uncertain | `WorkbenchMainWindow` with uncertain controller; call `close()` | Close ignored; `JOB_CLOSE_GUARD_MESSAGE` shown |
| R7-T15 | Deferred outcome-unresolved after finished thread | Latch set, finished, no terminal; settle | T4/T7 INDETERMINATE; `WORKER_OUTCOME_UNRESOLVED`; cleanup |
| R7-T16 | Summary NUL/Unicode/length matrix | Direct repository and raw SQL inserts | Exactly §6.4 results; no truncation |
| R7-T17 | T1 persistence failure prevents execution | Inject repository failure on insert | Collector count zero; no worker; `PREPARED_PERSIST_FAILED`; no history row |
| R7-T18 | Terminal persistence failure marks `NOT SAVED` | Inject failure on transition commit | In-memory actual outcome retained; `NOT SAVED`; DEGRADED; no false saved claim |
| R7-T19 | Recovery of stale PREPARED/RUNNING | Seed rows, run startup recovery | Both INDETERMINATE; no duration/result; `job.recovered_indeterminate`; no auto-run |
| R7-T20 | Duplicate/stale signals | Emit old run ID / duplicate terminal | Ignored; terminal record unchanged |
| R7-T21 | Worker signature no UI/service references | Structural signature test updated for latch | Only definition, run_id, entry_latch, parent |
| R7-T22 | Real QObject destruction unchanged | Existing `destroyed` + `isValid` test | Worker destroyed exactly once; `_worker`/`_thread` None after settlement |

Test hygiene:

- Every test settles or explicitly retains its controller in teardown.
- No test leaves a real worker thread into interpreter shutdown.
- Fake threads are used for ambiguous/lifetime cases to avoid hanging the suite.
- Real Qt threads are used for the fast-completion and destruction tests.
- All waits are bounded.
- No test modifies `tests/workbench/test_job_center_page.py`.

---

## 11. Exact 22-AC matrix

Status for every criterion: **PLANNED / NOT EXECUTED**. No PASS is claimed.

| AC | Mission v0.1.0 requirement | R7 design coverage | Status |
|---|---|---|---|
| WB1-M04-AC-001 | Production DB only at approved local path, outside repo | `sqlite_database.py`; path composition in `app.py`; negative path check in `test_sqlite_database.py` | PLANNED / NOT EXECUTED |
| WB1-M04-AC-002 | Stdlib SQLite, required pragmas, GUI-thread-only DB calls | `sqlite_database.py`; thread-identity tests; worker isolation | PLANNED / NOT EXECUTED |
| WB1-M04-AC-003 | Schema v1 transactional; newer/unknown versions fail closed | `sqlite_migrations.py`; injected failure tests | PLANNED / NOT EXECUTED |
| WB1-M04-AC-004 | Three tables, indexes, constraints, migration marker match contract | Schema v1 DDL incl. summary NUL/length constraints; introspection tests | PLANNED / NOT EXECUTED |
| WB1-M04-AC-005 | Settings fixed keys and typed/ranged values only | `domain/settings.py`; `settings_service.py`; positive/negative tests | PLANNED / NOT EXECUTED |
| WB1-M04-AC-006 | Settings change + audit atomic and survive restart | `sqlite_settings_repository.py`; rollback test | PLANNED / NOT EXECUTED |
| WB1-M04-AC-007 | Working Settings dialog without expanding navigation | `settings_dialog.py`; `main_window.py` injection; ten-entry regression | PLANNED / NOT EXECUTED |
| WB1-M04-AC-008 | Every actual run persisted with typed identity/state/time/result/error | T1–T9; typed codec in `workbench_services.py`; repository tests | PLANNED / NOT EXECUTED |
| WB1-M04-AC-009 | Exact M03 transition matrix and terminal finality | `job_models.py` unchanged; T3–T7; trigger negative tests | PLANNED / NOT EXECUTED |
| WB1-M04-AC-010 | PREPARED committed before worker; failure prevents execution | T1 before `_launch_worker`; fault test R7-T17 | PLANNED / NOT EXECUTED |
| WB1-M04-AC-011 | State change + audit atomic; no false persisted terminal | T3–T7; injected audit failure; `NOT SAVED` + DEGRADED | PLANNED / NOT EXECUTED |
| WB1-M04-AC-012 | All rows stored; UI shows newest 50 only | Repository query limit; no deletion; >50 test | PLANNED / NOT EXECUTED |
| WB1-M04-AC-013 | Stale PREPARED/RUNNING recovered to INDETERMINATE with event | T2/T9; no fabricated duration/result; recovery test | PLANNED / NOT EXECUTED |
| WB1-M04-AC-014 | Audit only allowlisted event types/payloads, UTC timestamps | `domain/audit_events.py`; payload validation tests | PLANNED / NOT EXECUTED |
| WB1-M04-AC-015 | Audit UPDATE/DELETE rejected; no administrator overclaim | Schema triggers; trigger tests; documentation caveat | PLANNED / NOT EXECUTED |
| WB1-M04-AC-016 | Read-only viewer newest 200; no edit/delete/export | `audit_log_dialog.py`; UI test/manual evidence | PLANNED / NOT EXECUTED |
| WB1-M04-AC-017 | No DB in worker; worker gets no DB/service/UI refs | Latch only; structural test; thread-identity tests | PLANNED / NOT EXECUTED |
| WB1-M04-AC-018 | Failures visible and fail closed; no silent memory fallback | T1 failure; DEGRADED; no worker; no memory-only success | PLANNED / NOT EXECUTED |
| WB1-M04-AC-019 | M01/M02/M03 regression-clean | Full suite; baseline count re-established at execution; Mission text says 205 (HISTORICAL) | PLANNED / NOT EXECUTED |
| WB1-M04-AC-020 | Runnable on declared Windows/Python/PySide6; persists across restart | Genuine Windows GUI scenario required; source/CI alone insufficient | PLANNED / NOT EXECUTED |
| WB1-M04-AC-021 | No new dependency/network/process/secret/repo-write/trading capability | `threading` is stdlib; no `pyproject.toml` change; scans | PLANNED / NOT EXECUTED |
| WB1-M04-AC-022 | Storage status separate from M02 Runtime Health; no capability marked implemented | Separate storage status; capability registry unchanged | PLANNED / NOT EXECUTED |

AC-020 cannot be satisfied by this plan, source inspection, or CI. It requires an actual Windows 10 x64 GUI run.

---

## 12. Exact 26-path matrix

### 12.1 CREATE — 20 paths

| # | Operation | Exact repository-relative path | Revision 7 role |
|---|---|---|---|
| 1 | CREATE | `src/quantforge_workbench/application/__init__.py` | Application package marker |
| 2 | CREATE | `src/quantforge_workbench/application/ports.py` | Typed JobRun/Settings/Audit ports |
| 3 | CREATE | `src/quantforge_workbench/application/settings_service.py` | Fixed settings validation/service |
| 4 | CREATE | `src/quantforge_workbench/application/workbench_services.py` | Composition; application-level `DiagnosticsSnapshot` codec; recovery orchestration |
| 5 | CREATE | `src/quantforge_workbench/domain/audit_events.py` | Fixed event types and payload validation |
| 6 | CREATE | `src/quantforge_workbench/domain/settings.py` | Fixed keys/defaults/ranges; nav-ID allowlist without UI import |
| 7 | CREATE | `src/quantforge_workbench/infrastructure/__init__.py` | Infrastructure package marker |
| 8 | CREATE | `src/quantforge_workbench/infrastructure/sqlite_database.py` | Connection, pragmas, database path, storage health |
| 9 | CREATE | `src/quantforge_workbench/infrastructure/sqlite_migrations.py` | Schema v1 DDL, including `summary` NUL/length CHECK constraints |
| 10 | CREATE | `src/quantforge_workbench/infrastructure/sqlite_job_run_repository.py` | T1–T9 persistence; Python `summary` NUL/length pre-check; safe serialization |
| 11 | CREATE | `src/quantforge_workbench/infrastructure/sqlite_settings_repository.py` | Atomic settings writes |
| 12 | CREATE | `src/quantforge_workbench/infrastructure/sqlite_audit_repository.py` | Append-only audit writes/reads |
| 13 | CREATE | `src/quantforge_workbench/ui/dialogs/__init__.py` | Dialog package marker |
| 14 | CREATE | `src/quantforge_workbench/ui/dialogs/settings_dialog.py` | Settings dialog |
| 15 | CREATE | `src/quantforge_workbench/ui/dialogs/audit_log_dialog.py` | Read-only audit viewer |
| 16 | CREATE | `tests/workbench/test_sqlite_database.py` | Pragmas, schema, trigger, summary-constraint, path tests |
| 17 | CREATE | `tests/workbench/test_settings_service.py` | Settings positive/negative/boundary tests |
| 18 | CREATE | `tests/workbench/test_job_run_persistence.py` | T1–T9, summary NUL/Unicode/length, recovery, `NOT SAVED` tests |
| 19 | CREATE | `tests/workbench/test_audit_log.py` | Event validation, atomicity, read-only tests |
| 20 | CREATE | `tests/workbench/test_workbench_services.py` | Composition-before-QApplication, recovery, codec, DEGRADED tests |

### 12.2 MODIFY — 6 paths

| # | Operation | Exact repository-relative path | Revision 7 role |
|---|---|---|---|
| 21 | MODIFY | `src/quantforge_workbench/app.py` | Persistent-service composition and recovery before `QApplication`; fail-closed startup |
| 22 | MODIFY | `src/quantforge_workbench/job_controller.py` | Execution-entry latch; `start_failed`; T1–T10 orchestration; deferred outcome settle; bounded liveness |
| 23 | MODIFY | `src/quantforge_workbench/ui/main_window.py` | Inject services/storage status; **close guard behavior unchanged** |
| 24 | MODIFY | `src/quantforge_workbench/ui/pages/job_center_page.py` | Single `job_run_notice` label; connect `start_failed`; ignore return value for display; `SESSION_NOTICE_TEXT` unchanged |
| 25 | MODIFY | `tests/workbench/test_job_controller.py` | Worker latch signature; race, start-failure, liveness, no-leak, no-second-worker tests |
| 26 | MODIFY | `tests/workbench/test_ui_smoke.py` | Single-owner notice tests; navigation/capability regression |

### 12.3 Path invariants

- Total: 26. CREATE: 20. MODIFY: 6.
- No 27th path.
- `tests/workbench/test_job_center_page.py` is not modified.
- `pyproject.toml` is not modified.
- `src/quantforge_workbench/domain/job_models.py` is not modified.
- `src/quantforge_workbench/diagnostics.py` is not modified.
- `src/quantforge_workbench/ui/navigation.py`, `domain/capability_registry.py`, and `domain/job_registry.py` are not modified.
- No CI workflow, GitHub setting, `main`, or archive file is modified.
- The `summary` constraint is DDL inside the existing CREATE path `sqlite_migrations.py`; it does not create a new path.
- The `summary` Python check is inside the existing CREATE path `sqlite_job_run_repository.py`; it does not create a new path.
- Race tests are inside the existing MODIFY path `test_job_controller.py`; no new test path.

---

## 13. Updated failure matrix

| F-ID | Failure | Detection | Latch/thread state | Resolution | Persistence | UI | Test |
|---|---|---|---|---|---|---|---|
| F1 | DB open failure | Startup | No worker | Exit nonzero | None | Safe startup error | R7-T-lifecycle |
| F2 | Migration failure | Startup | No worker | Roll back; exit nonzero | None | Safe startup error | R7-T-lifecycle |
| F3 | Newer schema | Startup | No worker | Reject; exit nonzero | None | Safe startup error | R7-T-lifecycle |
| F4 | T1 insert/audit failure | `start_run` | No latch/thread | No worker | None | `PREPARED_PERSIST_FAILED` | R7-T17 |
| F5 | `start()` raises before entry | Launch | Latch unset; thread not running/finished | T10 → T4 | INDETERMINATE | `WORKER_START_FAILED` | R7-T04 |
| F6 | `start()` raises after entry | Launch | Latch set | Wait for terminal | Deferred | None | R7-T03 |
| F7 | Fast worker finishes before signals | GUI turn | Latch set; thread stopped | Process queued signals | T3/T5 | None | R7-T01, T02 |
| F8 | Thread finished, latch set, no outcome | `thread.finished` | Latch set; thread dead | S0–S2 then T4/T7 | INDETERMINATE | `WORKER_OUTCOME_UNRESOLVED` | R7-T15 |
| F9 | Thread finished, latch unset | `thread.finished` | Latch unset; thread dead | T10 → T4 | INDETERMINATE | `WORKER_START_FAILED` | R7-T04 |
| F10 | Liveness probes exhausted | P3 | Thread may run | Retain guard for process lifetime | None | `WORKER_START_UNCERTAIN`; close blocked | R7-T12, T13, T14 |
| F11 | Terminal persistence failure | Transition commit | Outcome known | In-memory terminal; `NOT SAVED`; DEGRADED | None | Storage warning | R7-T18 |
| F12 | Collector raises | Worker | Latch set; RUNNING | T6 FAILED class name only | T6 | None | R7-T06 |
| F13 | Malformed/missing snapshot | Worker | Latch set; RUNNING | T7 INDETERMINATE | T7 | None | R7-T06 |
| F14 | Duplicate/stale signal | Handler | Any | Ignore; terminal final | None | None | R7-T20 |
| F15 | Second start while active | `start_run` | Active | T8 BLOCKED; no second worker | T8 | None | R7-T10 |
| F16 | Summary with NUL | Python/SQL | No worker involvement | Reject; no truncation | No row | Clear validation error | R7-T16 |
| F17 | Summary empty/over 512 | Python/SQL | No worker involvement | Reject | No row | Clear validation error | R7-T16 |
| F18 | Settings invalid/type mismatch | Service | No worker involvement | Reject; previous value retained | None | Clear error | Settings tests |
| F19 | Audit UPDATE/DELETE | Trigger | No worker involvement | Reject | None | Read-only viewer | Audit tests |
| F20 | Restart with stale PREPARED/RUNNING | Startup | No worker | T2/T9 INDETERMINATE | Recovery event | Recovered record | R7-T19 |
| F21 | Close during active/uncertain | MainWindow | Active | Ignore close; show guard message | None | `JOB_CLOSE_GUARD_MESSAGE` | R7-T14 |
| F22 | No silent memory fallback | Composition | — | Production requires persistence; DEGRADED blocks writes | — | Clear failure | Composition tests |

---

## 14. Stop conditions and future gates

### 14.1 Stop conditions

Implementation must stop immediately if any of the following occurs:

1. Live HEAD differs from the pinned checkpoint without re-planning.
2. Worktree is dirty/unknown, or any CREATE path already exists.
3. Any MODIFY path is missing or has unexpected baseline content.
4. A 27th path is required.
5. A new dependency, schema version, table, index, trigger, or product capability is required.
6. Any attempt to use `isRunning()` alone as non-entry evidence.
7. The latch is passed a DB connection, repository, service, controller, page, widget, history, or navigation object.
8. T10 is authorized while the latch is set.
9. T10 is authorized without thread-dead/never-started evidence.
10. Any retry, relaunch, cancellation, timeout-success, `QThread.terminate()`, forced thread deletion, or second worker is introduced.
11. Duplicate failure notification or page branching on the `start_run()` return value.
12. `summary` truncation, coercion, byte-length equality, or missing NUL rejection.
13. Any modification to `tests/workbench/test_job_center_page.py`, `pyproject.toml`, `domain/job_models.py`, `diagnostics.py`, navigation, capability registry, CI workflow, `main`, or archives.
14. Storage/UI composition occurs before the DB/migration/recovery gate.
15. Silent memory-only fallback after a storage failure.
16. Any GitHub write, PR, merge, release, MCP enablement, plugin/Skill enablement, or trading action.
17. Any claim of PASS from source inspection or a plan alone.

### 14.2 Future gates

| Gate | Owner | Required evidence | Status |
|---|---|---|---|
| G0 Baseline verification | Alice / Owner | Exact HEAD, clean tracked worktree, 20 CREATE absent, 6 MODIFY present, Python/PySide6/pip check, full baseline | NOT EXECUTED |
| G1 Implementation authorization | Owner | Explicit approval of Revision 7 and exact Mission scope | NOT APPROVED |
| G2 Local test execution | Implementer + Alice | Full unittest output, exact count/exit code, fault-injection results | NOT EXECUTED |
| G3 Windows GUI evidence | Owner/Alice | Genuine Windows 10 x64 launch, run, close, restart, restored record, navigation/capability checks | NOT EXECUTED |
| G4 Technical acceptance | Alice / Owner | AC-001…AC-022 evidence matrix | NOT APPROVED |
| G5 Mission closeout | Owner | Acceptance record and closeout decision | NOT APPROVED |
| G6 Workbench MCP | Owner | Separate approved mission after M04 acceptance; no direct SQLite/WAL/SHM access | BLOCKED / NOT AUTHORIZED |
| G7 Demo / Live trading | Owner | Separate authorization; Demo NOT AUTHORIZED; Live DISABLED / LOCKED / NOT AUTHORIZED | NOT AUTHORIZED |

---

## 15. Final consistency review

### 15.1 Internal consistency checks

| Check | Result |
|---|---|
| Does the latch ever expose a DB/service/repository/UI object? | No. It is a `threading.Event` only. |
| Is `isRunning()` ever sole non-entry evidence? | No. Latch plus thread-dead/never-started evidence is required. |
| Can T10 fire while the latch is set? | No. Explicitly forbidden. |
| Can a real PASSED/FAILED outcome be overwritten by T10? | No. Terminal outcomes are applied first and are final. |
| Is “not executed” ever claimed when the latch is set? | No. Latch-set paths use `WORKER_OUTCOME_UNRESOLVED` (“may have run”). |
| Does `_on_thread_finished` still immediately clear a latch-set run? | No. It defers outcome resolution first. |
| Are exactly four `job.finished` pairs preserved? | Yes. T10 folds into T4; T4/T5/T6/T7 are the only sites. |
| Is the six-state transition table unchanged? | Yes. All transitions remain within `ALLOWED_TRANSITIONS`. |
| Are INDETERMINATE shapes truthful? | Yes. No fabricated start/duration/result. |
| Is the close guard behavior changed? | No. `closeEvent` logic and message remain unchanged. |
| Is there a safe normal close during lifetime uncertainty? | No. This is the explicit fail-closed limitation. |
| Is next-startup recovery defined? | Yes. T2/T9 convert committed PREPARED/RUNNING to INDETERMINATE with a recovery event. |
| Does `summary` reject NUL? | Yes, in Python and SQL. |
| Does `summary` preserve Unicode and the em dash? | Yes. Character length, not byte equality. |
| Is `summary` ever truncated? | No. Rejected values are not stored. |
| Is there duplicate UI failure notification? | No. `start_failed` is the sole owner; the return value is not displayed. |
| Is `SESSION_NOTICE_TEXT` unchanged? | Yes. |
| Is the one-button rule preserved? | Yes. No new button. |
| Is any nav entry added? | No. Ten entries unchanged. |
| Is `tests/workbench/test_job_center_page.py` modified? | No. |
| Is the 26-path count preserved? | Yes. 20 CREATE + 6 MODIFY exactly. |
| Is any new dependency/schema version/table/index/trigger added? | No. `threading` and `QTimer` are already available; summary CHECKs are schema-v1 constraints. |
| Is the worker signature test updated within an allowed path? | Yes. `test_job_controller.py` is MODIFY. |
| Is the production controller allowed to run without a repository? | Only via the explicit test seam; production requires persistence and fails closed. |
| Is there a silent memory fallback? | No. DEGRADED blocks state-changing operations; no false saved state. |
| Are any secrets/paths/tracebacks persisted? | No. Safe class names and fixed text only. |
| Are evidence labels truthful? | Yes. Implementation NOT STARTED; tests/migration/GUI NOT EXECUTED; acceptance/authorization NOT APPROVED; `qf-implementer` NOT ENABLED. |

### 15.2 Residual limitations stated explicitly

1. **Lifetime uncertainty cannot close normally.** If the thread’s liveness cannot be established after the bounded probes, the process must be terminated externally; the next startup recovers the committed row to `INDETERMINATE`.
2. **Start-raised non-entry relies on the Qt contract** that a raised `QThread.start()` leaves the thread not started and the controller never starts it again. If that contract is violated, the latch/finished path still prevents a false PASSED, but the run may already be `INDETERMINATE`.
3. **Never-started worker C++ lifetime.** A worker moved to a never-started QThread cannot be safely destroyed from the GUI thread. The controller disconnects signals and drops references; the inert C++ object may persist until process exit. This is bounded and documented.
4. **Late terminal after outcome-unresolved.** If a terminal signal arrives after the S2 resolution, terminal finality ignores it; the run remains truthfully `INDETERMINATE`, not falsely PASSED. This is fail-closed.
5. **No Windows verification in this plan.** AC-020 remains unmet until a genuine Windows GUI run is executed and reported.

---

## 16. Separate CI debt record

This is a separate, pre-existing debt record. It is not caused by M04, is not resolved by this plan, and does not authorize a workflow change.

| Field | Value | Label |
|---|---|---|
| Latest supplied CI run | `48848341068` / run #211 | UNVERIFIED / HISTORICAL |
| Supplied conclusion | COMPLETED / FAILURE | UNVERIFIED / HISTORICAL |
| Supplied cause | Nine broken links originating from `docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-11/session-77b59800-e549-4bc9-bd67-2f1313acdd69.md` | UNVERIFIED / HISTORICAL |
| Newer run for HEAD `55fb8c9b8937b1bfefb4ebfb97b861789ca8a6a4` | None supplied | UNVERIFIED |
| Current CI status | **NOT PASS** | UNVERIFIED / HISTORICAL |
| Workflow modification | Prohibited; CI workflow is not in the 26-path allowlist | VERIFIED BY ALLOWLIST |
| Relationship to Revision 7 | Separate debt; must not be reported as M04-caused or M04-resolved | — |

No GitHub query was performed in this read-only session. The CI record must not be used to claim M04 test success, and M04 test success must not be used to claim CI is green.

---

## Final disposition

- Implementation: **NOT STARTED**
- Tests: **NOT EXECUTED**
- Migration: **NOT EXECUTED**
- Windows GUI: **NOT EXECUTED**
- Acceptance: **NOT APPROVED**
- Implementation authorization: **NOT APPROVED**
- `qf-implementer`: **NOT ENABLED**
- Source files modified: **NONE**
- Mission scope changed: **NO**
- Owner approval implied: **NO**

READ-ONLY PLAN REVISION 7 COMPLETE — AWAITING ALICE REVIEW.
