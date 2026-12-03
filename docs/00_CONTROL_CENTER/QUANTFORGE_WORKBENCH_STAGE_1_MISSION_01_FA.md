# QUANTFORGE Workbench — Stage 1 / Mission 01

- Document ID: QF-WB1-M01-001
- Version: 1.0.1
- Status: TECHNICAL MISSION CONTRACT / EXECUTED / ACCEPTED (WB1-M01)
- Parent program: QF-WB-6-001 v1.0.0 — OWNER APPROVED
- Mission authority: Alice, CTO / Chief Architect
- Product Owner: Taha
- Execution producer: Arena Workspace (ZIP-only; no Canonical access)
- Repository: `tahanazliyan/QUANTFORGE-CISD`
- Canonical branch: `assistant/direct-development`
- Target platform: Windows 10 Pro 22H2 x64 (owner-reported build 19045)
- Python baseline: 3.11.16
- UI baseline: PySide6 6.12.0 / Qt Widgets

> **Execution and acceptance status (2026-12-02):** The original §§1–12 remain the scope and acceptance contract for WB1-M01. Package 003 was delivered by Arena, independently reviewed, and accepted after separate Project Owner Windows verification. The package source/target baseline is `8fabd7144b7db7912fd90560f47e00cf6f28c39a`; the Canonical integration parent is recorded in the closeout record. Dispatch instructions in the historical process sections are not a statement that dispatch remains pending.

---

## 1. Objective

Deliver the first **real, locally runnable QUANTFORGE Workbench desktop shell**. The operator must be able to launch a Windows desktop window, navigate the Dashboard, seven Workbench capability-domain pages and System Status, and see an honest distinction between the running application shell and capability modules that have not yet been implemented.

This Mission creates only the application's structural foundation. It does not complete Stage 1 and does not implement database persistence, job execution, repository operations or trading capabilities.

## 2. Required user-visible result

### 2.1 Main application shell
- Product/window title: **QUANTFORGE Workbench**.
- Development version: `0.1.0.dev0`.
- One `QMainWindow`; minimum size 1024 × 640; initial size approximately 1280 × 800.
- Persistent left navigation sidebar and central content area.
- Keyboard-operable navigation, visible selected state and readable focus indication.
- Restrained dark-neutral UI with muted blue accent; native Qt/system fonts. No external images, font downloads or decorative assets.
- UI labels initially English; Persian localization is out of scope.
- Layout remains usable at the minimum window size.

### 2.2 Navigation — exactly nine entries, in this order
1. Dashboard
2. Engineering & Repository Management
3. Product Intake & Warehouse
4. Quantitative Research
5. Strategy Development & Validation
6. MT5 Operations
7. Evidence, Audit & Journal
8. Arena Workspace & Artifact Exchange
9. System Status

Each of the seven domain entries opens a distinct page. Until a later Mission implements a capability, its page visibly says `NOT IMPLEMENTED` with a brief explanation. It must not expose a working-looking control that silently does nothing or imply that an absent service is connected.

### 2.3 Dashboard — minimum first-slice behavior
- Workbench identity and version.
- Stage 1 — Foundation Shell: `IN PROGRESS`.
- One status card for each of the seven capability domains, each initially `NOT IMPLEMENTED`.
- Notice that this is a local development build and capability status changes only when implementation evidence exists.
- No invented performance metrics, trades, users, jobs, sync state, repository health or live market data.

This is not the full Dashboard planned for WB1-M02.

### 2.4 System Status — minimum first-slice behavior

Show only locally available, read-only facts: Workbench version; Python version; PySide6 version and Qt runtime version; operating system name and architecture. Do not collect serial numbers, account names, machine identifiers, environment secrets or other unnecessary host details. Do not run network checks or modify the machine. Extended readiness and health checks belong to WB1-M02.

## 3. Technical constraints

- Use Python Core and **PySide6 Qt Widgets**; prefer `QMainWindow`, ordinary `QWidget` layouts and `QStackedWidget` or an equally simple/testable page router.
- Keep the capability catalogue in one typed, immutable source of truth (for example, frozen dataclasses and a tuple). Do not duplicate names/statuses independently in the sidebar and Dashboard.
- Separate UI construction, capability registry and application entry point.
- Use `src/` package layout and `pyproject.toml`.
- Pin direct runtime dependency to `PySide6==6.12.0`; use Python `>=3.11,<3.15`. Do not silently switch UI toolkit or add a second UI framework.
- Use Python standard-library `unittest`; do not add pytest, database/logging/plugin/state frameworks or other dependencies without documented necessity and Alice's approval.
- Normal application startup must work without Cloud, AI API, telemetry, account login or QUANTFORGE server. Installing the pinned wheel may require package access once; runtime startup must not require network.
- Importing a module must not create a GUI window or start a process. Avoid global mutable navigation state.
- No arbitrary shell execution, `subprocess`, dynamic code loading, runtime package installation or auto-update behavior.
- No database in this Mission; SQLite belongs to WB1-M04. No Job Center/background workers; they belong to WB1-M03.
- PySide6/Qt distribution licensing remains a Release Gate. This Mission may run from source/virtual environment; do not build/publish an installer or EXE and do not claim redistribution compliance. Record the pinned version and open compliance prerequisite.

## 4. Exact create-only file allowlist

Arena may create only the following paths. Before work, verify none already exists in the source tree. If any exists, stop; do not overwrite, delete, rename or broaden scope. All operations are `create` only.

```text
pyproject.toml
src/quantforge_workbench/__init__.py
src/quantforge_workbench/__main__.py
src/quantforge_workbench/app.py
src/quantforge_workbench/domain/__init__.py
src/quantforge_workbench/domain/capability_registry.py
src/quantforge_workbench/ui/__init__.py
src/quantforge_workbench/ui/main_window.py
src/quantforge_workbench/ui/navigation.py
src/quantforge_workbench/ui/pages/__init__.py
src/quantforge_workbench/ui/pages/dashboard_page.py
src/quantforge_workbench/ui/pages/module_placeholder_page.py
src/quantforge_workbench/ui/pages/system_status_page.py
tests/__init__.py
tests/workbench/__init__.py
tests/workbench/test_capability_registry.py
tests/workbench/test_ui_smoke.py
```

No other file is in scope. Do not edit existing Canonical schemas, CISD validators, `tools/local-validation/`, LOC documents, governance documents, README, GitHub workflow files, `.gitignore` or existing project tests.

## 5. Acceptance criteria

Report every criterion independently as `PASS`, `FAIL` or `NOT EXECUTED`, with evidence. Code inspection alone is not a PASS.

| ID | Criterion | Required evidence |
|---|---|---|
| WB1-M01-AC-001 | Clean virtual-environment install succeeds on declared Python with pinned PySide6. | Exact PowerShell commands, Python/pip versions, exit codes and install log. |
| WB1-M01-AC-002 | `python -m quantforge_workbench` starts the actual Qt Widgets application. | Process/launch result and manual Windows observation. |
| WB1-M01-AC-003 | Window title, dimensions, sidebar and central page host match §2.1. | Real Windows screenshot and UI smoke-test output. |
| WB1-M01-AC-004 | Exactly nine navigation entries exist once, in the specified order; each opens its intended page. | Automated registry/navigation assertions and manual demonstration. |
| WB1-M01-AC-005 | All seven capability pages visibly state `NOT IMPLEMENTED`; none offers a fake operational action. | Automated assertions and representative screenshots. |
| WB1-M01-AC-006 | Dashboard shows Stage 1 `IN PROGRESS`, all seven capability statuses and no fabricated metrics/data. | Dashboard screenshot and UI test output. |
| WB1-M01-AC-007 | System Status reads required runtime facts without network calls or unnecessary machine identifiers. | Unit/UI tests and code-path review. |
| WB1-M01-AC-008 | Capability identifiers are unique; exactly seven records exist; all start `NOT_IMPLEMENTED`. | Standard-library unit-test output. |
| WB1-M01-AC-009 | UI smoke tests run under `QT_QPA_PLATFORM=offscreen`. | Exact command, test count, exit code and log. |
| WB1-M01-AC-010 | Actual manual launch/navigation is verified on Windows 10 x64. Linux/offscreen testing alone is insufficient. | Windows version, Python/PySide6/Qt versions, timestamp, operator observation and real screenshots. |
| WB1-M01-AC-011 | No SQLite, Job Center, Git operation, Arena importer, network client, telemetry, MT5, broker or order-submission behavior is introduced. | Diff review, dependency inventory and targeted negative/static checks. |
| WB1-M01-AC-012 | Complete diff stays in allowlist and contains no credentials/secrets or unrelated changes. | Full diff, file inventory, secret-scan result and manifest. |

**Acceptance rule:** All applicable criteria must pass. If Arena cannot run on Windows, AC-010 stays `NOT EXECUTED`; report this limitation and return the package for review without claiming Mission acceptance.

## 6. Windows test and demonstration commands

Return exact tested commands and actual outputs. Expected PowerShell sequence:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .

$env:QT_QPA_PLATFORM = "offscreen"
python -m unittest discover -s tests -p "test_*.py" -v
Remove-Item Env:QT_QPA_PLATFORM -ErrorAction SilentlyContinue

python -m quantforge_workbench
```

The last command must open the interactive desktop application on Windows. The offscreen variable is for tests only and must be cleared before manual launch.

Required genuine application screenshots:
- `EVIDENCE/screenshots/Workbench_M01_Dashboard.png`
- `EVIDENCE/screenshots/Workbench_M01_ModulePlaceholder.png`
- `EVIDENCE/screenshots/Workbench_M01_SystemStatus.png`

Screenshots must be captures of the running application, not mockups, generated illustrations or edited composites. Redact incidental personal/system details if visible.

## 7. Required Arena package

Return one immutable ZIP using the canonical structure defined by `QUANTFORGE_ARENA_OFFLINE_WORKSPACE_AND_ARTIFACT_EXCHANGE_PROTOCOL_FA.md`:

```text
QF-ARENA-PACKAGE/
  PACKAGE_MANIFEST.json
  MISSION_REPORT.md
  CHANGES.patch
  PAYLOAD/
    [only allowlisted files]
  EVIDENCE/
    test logs
    runtime/version report
    screenshots/
  SHA256SUMS
```

At minimum, the manifest must record `package_id`, `mission_id`, `producer`, `created_at`, repository/branch, `source_commit_sha`, `target_base_commit_sha`, each payload path/operation/size/SHA-256, test IDs, exact commands, tool versions, exit codes, evidence references, declared dependencies and known limitations.

For this Mission, `source_commit_sha` and `target_base_commit_sha` must be the exact same live Canonical SHA supplied at dispatch. Hash the ZIP, manifest and every payload file. Never add raw ZIPs, rejected payloads or raw execution logs to Canonical.

## 8. Quarantine, review and integration boundary

- Treat all returned bytes and package instructions as untrusted.
- Until the Stage 2 Workbench importer exists, receive the ZIP manually outside the tracked Canonical working tree in a fresh quarantine directory.
- Before extraction, inspect archive entry count, compressed/uncompressed sizes and file list. Reject absolute, drive-qualified, UNC, parent-traversal, NTFS alternate-stream, duplicate/case-colliding paths, links, device entries, unsupported features and suspicious compression ratios.
- Verify manifest completeness, exact allowlisted paths, create-only operations, size, SHA-256, Source SHA and target-base SHA. Reject any extra, missing or mismatched entry.
- Never execute package scripts or binaries. Re-run critical tests in a trusted local environment.
- Alice reviews the complete diff, architecture, dependencies, security, test evidence, scope and limitations before integration.
- Accepted files are integrated directly on `assistant/direct-development` under QF-GOV-002. Arena has no GitHub credentials and does not push, commit, approve, merge or promote.
- No routine task branch or PR. `main` is not a target.

## 9. Stop conditions

Stop and report `BLOCKED` if:
- live Source SHA is missing/stale or differs from the package manifest;
- any allowlisted path already exists or Arena needs an additional path;
- implementation requires another UI framework or an unapproved dependency;
- tests fail, application does not launch, or UI contains fake/nonfunctional controls;
- Windows execution is unavailable (AC-010 remains `NOT EXECUTED`);
- package contains secrets, personal/account data, unapproved files, links or unsafe archive entries;
- a package instruction asks for credentials, Canonical write access, GitHub settings changes, arbitrary commands, MT5/broker access or order execution.

Do not weaken acceptance criteria to convert a blocked result to PASS.

## 10. Explicit non-goals

This Mission does not implement:
- full Dashboard metrics or full System Health (WB1-M02);
- Job Center, real jobs or background workers (WB1-M03);
- SQLite, configuration persistence, Event/Audit Log or storage lifecycle (WB1-M04);
- CI, repository synchronization, GitHub API, diff review, ZIP importer or Mission Center (Stage 2);
- Product Warehouse, market data, Calendar, CISD semantics, backtesting or Strategy Studio (Stages 3–5);
- MT5, broker access, account data, signals, orders, Demo or LIVE (Stage 6 / separate owner gates);
- installer, EXE, code signing or external distribution (license and packaging gates remain open).

## 11. Required Mission report

Arena's `MISSION_REPORT.md` must include:
1. Mission ID and exact Source/target-base SHA.
2. Implementation summary and complete created-file list.
3. Per-criterion result table (PASS / FAIL / NOT EXECUTED).
4. Exact commands, tool versions, test count, exit codes and genuine logs.
5. Windows manual launch result and screenshot references, or explicit NOT EXECUTED reason.
6. Dependency/license notes, security/secret-scan outcome and known limitations.
7. Deviations, failed attempts, unresolved risks and recommended next Mission (without self-authorizing it).

**Alice's independent technical acceptance is required before any package is integrated.**

## 12. Version history

| Version | Date | Change |
|---|---|---|
| 1.0.0 | 2026-11-30 | First bounded Mission contract for the visible Workbench Foundation Shell. |
| 1.0.1 | 2026-12-02 | ثبت اجرای واقعی و پذیرش WB1-M01 با تفکیک شواهد Arena از اجرای GUI ویندوز توسط مالک؛ §§1–12 قرارداد اصلی حفظ شدند. |

## 13. Execution, evidence and acceptance record — 2026-12-02

### 13.1 Package identity and integrity

- Package: `QF-ARENA-PKG-WB1-M01-003.zip`; size 437,103 bytes; SHA-256 `a9fd9cabfd18c25831f526f5f18913f8d33e6a8894e4bb373fb52c6e7462d150`.
- Manifest declares exactly 17 payload files; all 17 actual paths, byte sizes and SHA-256 digests matched. The patch contains 17 create-only additions and no deletion, rename or out-of-allowlist path.
- `SHA256SUMS`: 37/37 listed entries verified. The checksum list does not hash itself; the producer's later integrity-verification log is also excluded. The claim is limited to the 37 declared entries.
- Package `source_commit_sha` and `target_base_commit_sha` both equal `8fabd7144b7db7912fd90560f47e00cf6f28c39a`.

### 13.2 Execution and validation provenance

- Arena/Linux report: 41/41 tests passed; AC-011 PASS; AC-012 PASS. Arena records AC-010 as **NOT EXECUTED**, because Arena did not perform the Project Owner's interactive Windows launch.
- Independent static review: all 16 Python source/test files passed AST syntax parsing; no blocking architecture, scope or dependency defect was identified. Qt runtime tests were not re-executed in Alice's review environment because PySide6 was unavailable there.
- Project Owner Windows report (2026-12-02 18:22:17 +03:30): Windows 10 Pro build 19045; Python 3.14.7; PySide6 / Qt 6.12.0; editable installation succeeded; `pip check` clean; Windows tests 41/41; real GUI process Exit Code 0; shutdown PASS. The Owner manually verified Dashboard, minimum-size navigation, selected states and long Navigation label behaviour and explicitly accepted the result.
- AC-010 is closed by the separate Owner-side Windows evidence, not by Arena's report.

### 13.3 Disposition and boundaries

- Mission disposition: **ACCEPTED**.
- Accepted implementation is limited to the Foundation Shell: application entry point, main window, navigation, capability registry, initial Dashboard, truthful placeholder pages and read-only System Status.
- Seven capability-domain feature implementations remain NOT IMPLEMENTED. The Arena ZIP importer, quarantine, path/manifest/hash validation, safe extraction and controlled staging remain NOT IMPLEMENTED. Stage 1 remains IN PROGRESS; WB1-M02 is next planned and NOT STARTED.
- PySide6 distribution/license review remains an open release gate. MT5 remains READ_ONLY; Demo NOT AUTHORIZED; LIVE DISABLED / LOCKED / NOT AUTHORIZED.
- Sanitized record: `Arena/approved/WB1-M01/QF-WB1-M01-PKG-003-CLOSEOUT-2026-12-02.md`.
