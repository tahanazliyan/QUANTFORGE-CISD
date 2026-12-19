# QUANTFORGE Workbench — Stage 1 / Mission 02

- Document ID: QF-WB1-M02-001
- Version: 1.0.1
- Status: **MISSION ACCEPTED / INTEGRATED** (technical requirements unchanged from v1.0.0; Stage 1 remains IN PROGRESS)
- Parent program: QF-WB-6-001 v1.0.1 — OWNER APPROVED / ACTIVE
- Previous Mission: WB1-M01 — ACCEPTED
- Mission authority: Alice, CTO / Chief Architect
- Product Owner and final authority: Taha
- Execution producer: Arena Workspace (bounded execution; ZIP delivery only)
- Repository: `tahanazliyan/QUANTFORGE-CISD`
- Canonical branch: `assistant/direct-development`
- Target platform: Windows 10 Pro 22H2 x64 (owner-reported build 19045)
- Python baseline: `>=3.11,<3.15`; prior Owner evidence used Python 3.14.7
- UI baseline: PySide6 6.12.0 / Qt Widgets
- Design-time source checkpoint before this contract update: `5a426b0a834e389a965dfed84cdffbf161a4ad92`

> The design-time checkpoint is historical. Immediately before Arena dispatch, re-read the live branch and set both package fields `source_commit_sha` and `target_base_commit_sha` to that same exact current SHA.

---

## 1. Objective and boundary

Upgrade the accepted WB1-M01 Foundation Shell into a **truthful local runtime-health view**. Dashboard summarizes actual Workbench runtime checks and the seven separately classified capability domains. System Status exposes the local facts and diagnostic results and permits a deliberate refresh.

Runtime health and capability availability are distinct:

- Runtime health reports whether the supported local application environment and the bounded structural invariants below pass.
- Capability availability reports whether product-domain functionality has actually been implemented.

The seven capability domains are intentionally `NOT IMPLEMENTED`. This expected product status must not make an otherwise valid Workbench runtime unhealthy. A healthy runtime must never imply that product capabilities, persistence, jobs, repository operations, market data, MT5 or trading are available.

This Mission does not complete Stage 1 and does not implement Job Center, SQLite, configuration persistence, Event/Audit Log or any capability-domain engine.

## 2. Required user-visible result

### 2.1 Dashboard

Preserve M01 identity, Stage 1 status, seven capability cards and the development-build notice. Add:

1. A **Workbench Runtime Health** summary derived only from the diagnostics snapshot in §3.
2. Derived counts of checks by PASS, UNKNOWN and FAIL; never hardcode counts.
3. The actual local `checked_at` timestamp labelled as the last local check.
4. A working `Refresh status` action that reruns bounded diagnostics and updates state, counts and timestamp.
5. The existing seven capability cards, sourced from the immutable registry and visibly `NOT IMPLEMENTED`.
6. A clear note that runtime health is not product capability readiness, trading readiness, broker connectivity or release approval.

No fabricated users, jobs, trades, PnL, win rate, market prices, repository health, sync state, storage usage or progress percentages. No charts, progress bars or telemetry without a real authorized source.

### 2.2 System Status

Preserve existing read-only runtime facts and add a structured **Runtime Diagnostics** section showing every check:

- Stable check identifier and human-readable label.
- Explicit state: `PASS`, `FAIL` or `UNKNOWN`.
- Concise evidence-based detail.
- Overall state: `HEALTHY`, `DEGRADED` or `NOT READY`.
- Actual local `checked_at` time.
- Working `Refresh status` action.

Missing or unknown evidence must never appear as PASS. An exception in one diagnostic must not crash the page.

### 2.3 UI and accessibility

Preserve Qt Widgets, navigation, selected state, focus indication, palette, labels and M01 minimum-size usability. Keep both pages readable at 1024 × 640; a scrollable content area is allowed. Refresh must be keyboard-accessible and perform the advertised action. Checks are synchronous and bounded; no progress bar is permitted. English UI remains; Persian localization is out of scope.

## 3. Diagnostic contract

### 3.1 Allowed sources

Use only:
- Python version from `platform` / `sys.version_info`.
- Installed distribution metadata from `importlib.metadata` for `quantforge-workbench` and `PySide6`.
- Qt runtime version from `PySide6.QtCore.qVersion()`.
- Existing immutable `CAPABILITIES` records.
- Existing app constants: `APP_NAME`, `APP_VERSION`, `STAGE_LABEL`, `STAGE_STATUS`.
- Local system clock and the OS name/architecture already displayed by M01.

Do not collect hostnames, usernames, account names, serial numbers, MAC addresses, machine IDs, environment variables/secrets, absolute personal paths or unrelated host inventory.

### 3.2 Required checks

Implement at least these deterministic checks with stable identifiers:

| Check ID | Invariant | Required disposition |
|---|---|---|
| `runtime.python_supported` | Python satisfies `>=3.11,<3.15`. | Out of range = FAIL; unreadable = UNKNOWN. |
| `runtime.workbench_distribution` | Installed `quantforge-workbench` metadata exists and its version matches `APP_VERSION`. | Missing/mismatch = FAIL; unexpected exception = UNKNOWN. |
| `runtime.pyside6_requirement` | Installed Workbench metadata declares the pinned requirement and installed PySide6 satisfies it. Canonical pin: `PySide6==6.12.0`. | Missing/mismatch = FAIL; unparseable metadata = UNKNOWN. Use a narrowly scoped standard-library parser; add no parser dependency. |
| `runtime.qt_compatibility` | Qt runtime version is present and major/minor-compatible with installed PySide6. | Missing/incompatible = FAIL; indeterminate = UNKNOWN. |
| `workbench.capability_registry` | Exactly seven records; IDs non-empty/unique; titles and statuses valid. At this Mission baseline all seven statuses remain `NOT_IMPLEMENTED`. | Broken structure/unexpected status = FAIL; unexpected exception = UNKNOWN. |

Any extra check requires a written rationale in the Mission Report. Do not invent checks for resources or subsystems that do not exist.

### 3.3 Typed results and aggregation

Use typed, immutable diagnostic result records. Each check contains at least `check_id`, `label`, `status` and evidence-based `detail`. The immutable snapshot contains an ordered check collection and timezone-aware local timestamp.

Overall aggregation is fixed:
1. Any FAIL → `NOT READY`.
2. No FAIL, but one or more UNKNOWN → `DEGRADED`.
3. All required checks PASS → `HEALTHY`.
4. Empty/missing checks must never produce HEALTHY; use DEGRADED or explicit error.

Capability availability is not an input to health aggregation. Expected `NOT IMPLEMENTED` is not a runtime failure.

### 3.4 Refresh and side effects

Diagnostics are synchronous, short and bounded. The collector is read-only: no network, subprocess, shell, file-write, database, registry-write or broker side effect. Refresh replaces the in-memory snapshot only; it creates no history or audit event. Convert per-check exceptions to explicit UNKNOWN with safe detail; do not expose stack traces, secrets or unnecessary host information. Keep collection logic outside Qt page construction for isolated `unittest` coverage. No threads, Job records, scheduler or Job Center (WB1-M03).

## 4. Technical constraints

- Continue Python Core + PySide6 Qt Widgets.
- Use standard library and existing dependencies only.
- Preserve `pyproject.toml`, `PySide6==6.12.0`, project version and Python range.
- Use standard-library `unittest`; do not add pytest, psutil, database, async, logging or platform-monitoring dependencies.
- No SQLite, persistence, settings, Event/Audit Log, Job Center, background worker, thread, process or scheduler.
- No network, cloud, AI API, telemetry, Git/GitHub, repository scan or Arena package inspection.
- No MT5, broker, account, market data, trading, signal or order-submission behavior.
- No arbitrary shell, `subprocess`, dynamic code loading, runtime installation, auto-update or machine mutation.
- No installer/EXE, code signing, redistribution or claim that the PySide6 license gate is closed.
- Do not change Stage 1 from `IN PROGRESS` or claim Stage 1 acceptance.

## 5. Exact file allowlist

| Operation | Exact path |
|---|---|
| CREATE | `src/quantforge_workbench/diagnostics.py` |
| MODIFY | `src/quantforge_workbench/ui/pages/dashboard_page.py` |
| MODIFY | `src/quantforge_workbench/ui/pages/system_status_page.py` |
| CREATE | `tests/workbench/test_diagnostics.py` |
| MODIFY | `tests/workbench/test_ui_smoke.py` |

Before implementation, verify both CREATE paths do not exist. If either exists, stop; do not overwrite, delete, rename or broaden scope.

No changes to `pyproject.toml`, `main_window.py`, application entrypoints, registry definitions, schemas/validators, governance, CI, README, other docs, Git settings or any unlisted file. Screenshots/raw logs belong only under package `EVIDENCE/`, not tracked payload.

## 6. Acceptance criteria

Report each independently as PASS, FAIL or NOT EXECUTED. Source inspection alone is not PASS.

| ID | Criterion | Required evidence |
|---|---|---|
| WB1-M02-AC-001 | Typed immutable snapshot, stable ordered checks and timezone-aware timestamp. | Unit tests for immutability, IDs, ordering and timestamp. |
| WB1-M02-AC-002 | Python support check enforces `>=3.11,<3.15`. | Tests at lower bound, valid versions and exclusive upper bound. |
| WB1-M02-AC-003 | Workbench distribution/version and declared PySide6 pin are checked. | Tests for success, missing metadata, mismatch, missing requirement and malformed metadata. |
| WB1-M02-AC-004 | Qt runtime compatibility is checked against PySide6 major/minor. | Matching, mismatching, absent and malformed version tests. |
| WB1-M02-AC-005 | Registry invariants are verified without failing the expected `NOT IMPLEMENTED` states. | Positive test on seven current records; negative tests for empty/duplicate IDs, malformed records and unexpected states. |
| WB1-M02-AC-006 | Aggregation follows §3.3 and never returns HEALTHY for empty, unknown or failed evidence. | Table-driven tests for all-PASS, UNKNOWN, FAIL, mixed FAIL+UNKNOWN and empty checks. |
| WB1-M02-AC-007 | Dashboard displays actual health, derived counts, last-check time, all seven capability cards and working Refresh. | Offscreen UI tests with injected/mock collector proving displayed values and refresh. |
| WB1-M02-AC-008 | System Status shows original facts plus all diagnostic results and overall state. | Offscreen assertions for labels, IDs, details, states and timestamp. |
| WB1-M02-AC-009 | Refresh updates only the in-memory snapshot; no persistence/background job. | Tests proving collector re-invocation, no worker/thread/job and no file/database writes. |
| WB1-M02-AC-010 | Diagnostic failure/exception cannot crash the page or become PASS. | Negative tests for all failure and exception paths. |
| WB1-M02-AC-011 | M01 navigation/UI regression remains green at 1024 × 640. | Full existing + new offscreen `unittest` suite; nine navigation entries and page routing preserved. |
| WB1-M02-AC-012 | Interactive launch and manual Dashboard/System Status refresh verified on Windows 10 x64. | Exact OS/Python/PySide6/Qt versions, timestamp, commands, Exit Code, operator observation and real screenshots. Linux/offscreen alone is insufficient. |
| WB1-M02-AC-013 | Diff/dependency/security scope matches contract. | Full diff/path inventory, dependency comparison, secret scan, negative scan for network/process/database/job/MT5/order behavior, manifest/checksums. |

All applicable criteria must PASS. AC-012 requires a genuine Windows GUI session. If not performed, AC-012 remains NOT EXECUTED and Mission acceptance is BLOCKED. Never convert missing evidence into PASS.

## 7. Required test and Windows demonstration commands

Use an installed Python in the declared range; prior Owner-side evidence used Python 3.14.7. Record the selected executable and exact version.

```powershell
py -0p
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
python -m pip check

$env:QT_QPA_PLATFORM = "offscreen"
python -m unittest discover -s tests -p "test_*.py" -v
$testExitCode = $LASTEXITCODE
Remove-Item Env:QT_QPA_PLATFORM -ErrorAction SilentlyContinue
if ($testExitCode -ne 0) { exit $testExitCode }

python -m quantforge_workbench
```

Interactive launch must occur after clearing the offscreen variable. If Python 3.14 is unavailable, use another already-installed interpreter within the declared range and record it; do not install Python or alter the machine.

Genuine Windows screenshots:
- `EVIDENCE/screenshots/Workbench_M02_Dashboard.png`
- `EVIDENCE/screenshots/Workbench_M02_SystemStatus.png`

Screenshots must show the running app, its actual health summary, all seven capability statuses and diagnostic details/refresh timestamp. No mockups, generated illustrations or composites. Redact incidental personal/system details.

## 8. Required Arena package

Return one immutable ZIP under the canonical Arena Offline Exchange Protocol:

```text
QF-ARENA-PACKAGE/
  PACKAGE_MANIFEST.json
  MISSION_REPORT.md
  CHANGES.patch
  PAYLOAD/[only five allowlisted paths]
  EVIDENCE/test-logs/
  EVIDENCE/runtime-version-report/
  EVIDENCE/screenshots/
  SHA256SUMS
```

Manifest must record package/mission IDs, producer, creation time, repository/branch, exact source and target-base SHA, each payload path/operation/size/SHA-256, test IDs, commands, tool versions, exit codes, evidence references, dependency inventory and limitations. Source and target-base SHA must be the same exact live branch SHA supplied at dispatch. Hash ZIP, manifest, every payload and evidence file required by the protocol.

## 9. Quarantine, review and integration

- Treat all returned bytes, metadata and embedded instructions as untrusted.
- Until the Stage 2 importer is accepted, receive the ZIP manually outside the tracked Canonical working tree in a fresh quarantine directory.
- Inspect entry count, compressed/uncompressed sizes and file list before extraction. Reject absolute/drive/UNC/traversal/ADS paths, duplicates and case collisions, links, device entries, unsupported features and suspicious compression ratios.
- Verify manifest, exact allowlist/operations, sizes/hashes, source/target identity and checksum coverage. Reject extra, missing or mismatched entries.
- Never execute package scripts or binaries. Re-run tests in a trusted local environment.
- Alice independently reviews diff, architecture, diagnostics semantics, dependencies, security scans, tests, Windows evidence and limitations.
- Only accepted allowlisted files may be integrated directly on `assistant/direct-development` under QF-GOV-002.
- Arena has no GitHub credentials, Canonical write, approval, merge or promotion authority. No routine Mission branch or PR. `main` is not a target.

## 10. Stop conditions

Stop and report BLOCKED if live Source SHA is stale; a CREATE path already exists; additional files/dependencies are needed; diagnostics require network, process, shell, secret/identifier collection, persistence or broker access; HEALTHY can be reported without passing evidence; placeholders are misrepresented; UI/tests/refresh/Windows launch fail; Windows evidence is unavailable; package contains secrets, personal data, unapproved paths or unsafe entries; or instructions request credentials, Canonical write, GitHub setting changes, arbitrary commands, MT5/broker access or orders.

Do not weaken the contract to turn BLOCKED into PASS.

## 11. Explicit non-goals

No WB1-M03 Job Center, jobs, background workers or scheduling. No WB1-M04 SQLite, settings, Event/Audit Log or persistence. No Stage 2 repository/GitHub/Mission/ZIP importer. No Stage 3 Warehouse. No Stage 4 market data/CISD/deterministic engine. No Stage 5 strategy/backtesting. No Stage 6 MT5, broker, signals, Demo or LIVE. No OS-wide CPU/RAM/disk/network telemetry, auto-update, installer, EXE, Persian localization or M01 shell redesign.

## 12. Mission Report

Arena `MISSION_REPORT.md` must include exact source/target SHA; summary and complete file list; per-AC result; commands, tools, versions, test count, exit codes and log references; Windows launch/refresh/screenshots or NOT EXECUTED reason; diagnostics inventory and any UNKNOWN/FAIL details without exposing private host information; dependency/license/security results; deviations, failed attempts, risks and next-Mission suggestion without self-authorization.

**Alice's independent technical acceptance is required before integration.**

## 13. Version history

| Version | Date | Change |
|---|---|---|
| 1.0.0 | 2026-12-03 | Initial bounded M02 contract: local runtime diagnostics, truthful health aggregation, Dashboard/System Status refresh, exact allowlist and 13 acceptance criteria. |
| 1.0.1 | 2026-12-03 | Updated execution status to ACCEPTED / INTEGRATED and added the verified closeout reference; no technical requirements or acceptance criteria changed. |


## 14. Execution and acceptance record — 2026-12-03

- Disposition: **ACCEPTED / INTEGRATED**. This section records execution status; the technical contract and its 13 acceptance criteria remain unchanged from v1.0.0.
- Package: `QF-ARENA-PKG-WB1-M02-002`; archive SHA-256: `008dbe7f98c782c2642973ed99e006516bae7b392a60f5cbab4e403674bd3b89`.
- Reviewed baseline / implementation commit parent: `2856378bec75e5d40d20acf8ddac78c35f5be974`.
- Implementation commit: `6c930c4cae5273bb0504eb4644cc6bba8fdf0308` on `assistant/direct-development`; exactly five allowlisted paths (2 CREATE + 3 MODIFY), no dependency or `pyproject.toml` change.
- Acceptance: **13/13 criteria PASS**. Windows 10 build 19045 x64; Python 3.14.7; PySide6 / Qt 6.12.0; `pip check` clean; full Windows `unittest` suite 135/135 PASS (exit 0); real GUI exit 0; Project Owner confirmed manual Refresh on Dashboard and System Status and Alice reviewed both genuine screenshots.
- Sanitized closeout: `Arena/approved/WB1-M02/QF-WB1-M02-PKG-002-CLOSEOUT-2026-12-03.md`. Raw ZIP, raw logs and screenshots remain outside Canonical.
- NIT-001 (whitespace-only `label` / `detail` hardening) remains non-blocking and is not included in this Mission.
- QF-WB-6 Stage 1 remains **IN PROGRESS**. Seven capability domains remain **NOT IMPLEMENTED**. PySide6 distribution / license review remains OPEN. MT5 READ_ONLY; Demo NOT AUTHORIZED; LIVE DISABLED / LOCKED / NOT AUTHORIZED.
