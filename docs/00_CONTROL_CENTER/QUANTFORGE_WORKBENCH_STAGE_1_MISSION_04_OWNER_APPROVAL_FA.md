# QUANTFORGE Workbench — WB1-M04 Owner Approval Record

- Document ID: QF-WB1-M04-AUTH-001
- Version: 1.2.0
- Status: **OWNER APPROVED / OPENCODE M04 EXECUTION AUTHORIZED / INTEGRATION AFTER ALICE REVIEW UNDER QF-GOV-002**
- Original Mission approval date: 2026-12-08
- Execution-method approval date: 2026-12-10
- Project Owner: Taha
- Technical authority: Alice, CTO / Chief Architect
- Canonical repository: `tahanazliyan/QUANTFORGE-CISD`
- Routine development branch: `assistant/direct-development`

## 1. Exact Owner acceptance

The Project Owner explicitly submitted the following approval statement in this conversation:

```text
APPROVED — ACCEPT WB1-M04 MISSION v0.1.0
```

This record accepts the exact technical Mission Brief below, without changing its technical scope:

- Document: `docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_04_FA.md`
- Document ID: `QF-WB1-M04-001`
- Version: `0.1.0`
- Approved Git blob SHA at the time of acceptance: `3a8445a6fde958d41a9ad2906f8b550b69392edb`
- Acceptance scope: Sections 1–10, 22 acceptance criteria (AC-001–AC-022), and exact 26-path allowlist (20 CREATE + 6 MODIFY).

The approved Mission Brief is retained as the immutable technical proposal. This record captures the later Owner disposition; the Mission Brief itself is not edited to rewrite its original review history.

## 2. Authorization granted

### 2.1 Historical v1.0.0 Arena authorization — superseded for active M04 execution

The 2026-12-08 authorization for sanitized Arena input preparation and ZIP-only production is retained as historical provenance. It is superseded for WB1-M04 by the Owner's 2026-12-10 execution-method decision recorded in QF-WB1-M04-EXEC-ADD-001 v1.0.0. No Arena ZIP was accepted or integrated under the former authorization.

### 2.2 Current v1.1.0 OpenCode authorization

Alice is authorized to:

1. Use the local OpenCode v2.5.1 project session and the three QF agents for WB1-M04 only.
2. Permit qf-implementer edits only to the exact 26 paths in Mission v0.1.0; qf-planner and qf-reviewer remain read-only.
3. Complete the fresh repository preflight and Python/PySide6 test baseline before the first M04 source edit.
4. Independently review and validate the complete implementation diff and evidence.
5. Integrate a fully reviewed and validated bounded result directly on assistant/direct-development under QF-GOV-002, with one coherent commit and exact-SHA CI verification.

OpenCode is not authorized to run shell commands, perform Git writes, access GitHub write credentials, activate MCP/plugins, alter the Mission, extend the allowlist, write to main, merge PRs, or change repository security settings. Any change outside the approved 26 paths is a STOP condition requiring a newly versioned Mission and renewed Owner approval.

Arena package revisions 005 and 006 remain untrusted historical artifacts and Revision 007 is no longer a prerequisite for this M04 execution route. See QF-WB1-M04-EXEC-ADD-001 v1.0.0 for the complete method boundary.

## 3. Approved scope invariants

The Mission remains limited to the exact v0.1.0 specification:

- Local SQLite operational state; fixed typed/non-sensitive Settings; operational append-only Event/Audit Log.
- Existing M03 Job lifecycle persistence and interrupted-run recovery.
- Python standard-library `sqlite3`; no new runtime dependency.
- GUI/application-thread-owned database access; workers receive no database or service objects.
- The exact 26-path allowlist and AC-001 through AC-022.
- No market-data/CISD event schema, strategy, MT5, broker/account, order, signal, Demo or LIVE behavior.
- No generic scheduler, subprocess, shell, PowerShell execution, network service, arbitrary settings, secret storage, audit export/purge, installer or Stage-1 closure.

Any scope, dependency, schema or allowlist change is a STOP condition and requires a newly versioned Mission Brief and renewed Owner approval.

## 4. Pre-authorization repository check

The live pre-authorization check returned:

| Item | Verified result |
|---|---|
| Repository visibility | PUBLIC |
| Default branch | `main` |
| Development HEAD before approval-record sync | `0961a02fced20dc37ec8d5a8e34f2beace72db90` |
| Commit tree | `217826949f3bfdd9c52e52a9b8bf98675c9743e0` |
| Recursive tree | 242 entries; 204 blobs; 38 trees; `truncated=false` |
| CREATE path check | 20/20 absent |
| MODIFY path check | 6/6 present |
| Code diff since design-review baseline | No Workbench source/test paths changed |
| `main` HEAD | `2cfe5ce1151132b0f4874fb70b87c3206d8543ca` |
| PR #1 / #2 | OPEN / UNMERGED; both target `main` |

The final Arena pin must be obtained again after the approval-record/documentation commit. The pre-authorization HEAD above is an audit checkpoint, not the final dispatch pin.

## 5. Reserved authority and prohibitions

This approval does not authorize:

- Any commit, push, merge, PR retargeting/closure or release to `main`.
- Changes to repository visibility, permissions, branch protection, Rulesets, secrets or security settings.
- Execution of Arena scripts/binaries or direct use of untrusted ZIP contents.
- Creation/modification of a production SQLite database on the Owner's machine.
- Source integration before independent Alice review, trusted testing, exact-SHA CI and the required evidence.
- Any MT5 write, broker/account access, order placement, Demo or LIVE operation.
- Any claim that an AC, Mission, Capability Domain or Stage Gate has passed without direct evidence.

## 6. Current execution status

- Owner acceptance of Mission v0.1.0: **VERIFIED**.
- Owner approval of OpenCode execution-method change: **VERIFIED**; Addendum QF-WB1-M04-EXEC-ADD-001 v1.0.0.
- Mission scope: **APPROVED / UNCHANGED**; 22 ACs and exact 26-path allowlist.
- Historical live remote baseline at method-change review: `3a15e132ef005598df8cf1ed3fa16308dd2e6a48`. Subsequent Owner-run Safe Fast-forward: **PASS**; local and remote development HEAD both `751da2128562deb71ef1aab3e3cb66a9d0dc896b` at baseline execution.
- Exact M04 structural preflight at that HEAD: **PASS** — 20/20 CREATE paths absent and 6/6 MODIFY paths present.
- OpenCode local policy: **PARTIALLY VERIFIED** from Owner-run reports; one read-only Agent write probe remains INCONCLUSIVE.
- Dedicated Python 3.14.7 x64 / PySide6 6.12.0 / Qt 6.12.0 environment: **VERIFIED / PASS**; SQLite runtime 3.50.4; `pip check` clean.
- Fresh pre-implementation Workbench regression baseline: **PASS** — 205/205 Workbench tests and 19/19 Repository Quality unit tests; aggregate 224/224, all exits 0. Baseline v2 SHA-256 `0AF7CD5594F80A1E4B845A3B4A7669F439D06455BA2F8AE4E1F95D03B2B224A3`; complete report/log details are recorded in Addendum v1.0.1 and Current Session Handoff §95.
- M04 source implementation / SQLite migration: **NOT STARTED**. No M04 AC has been accepted.
- Arena R005/R006: **UNTRUSTED / NOT ACCEPTED / NOT INTEGRATED**; R007 is not a prerequisite and remains NOT REQUESTED under this route.
- Integration: authorized only after Alice review and validation under QF-GOV-002; no main release authorization.
- Stage 1: **IN PROGRESS**.

## 7. Version history

| Version | Date | Change |
|---|---|---|
| 1.0.0 | 2026-12-08 | Record the Project Owner's exact acceptance of WB1-M04 Mission Brief v0.1.0 and the then-authorized Arena ZIP-only dispatch route; this execution method was superseded on 2026-12-10 without changing the technical Mission. |
| 1.1.0 | 2026-12-10 | Record the Owner-approved OpenCode execution-method change for WB1-M04 only; preserve all 22 ACs, exact 26-path allowlist, Alice review, QF-GOV-002 integration and owner-controlled main release. |
| 1.2.0 | 2026-12-10 | Update technical execution status with the Owner-run exact-HEAD pre-implementation baseline PASS; no change to the original Owner-approved Mission scope or reserved authority. |
