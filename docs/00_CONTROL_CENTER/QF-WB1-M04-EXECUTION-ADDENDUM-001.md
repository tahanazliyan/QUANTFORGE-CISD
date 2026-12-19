# WB1-M04 — OpenCode Execution Method Addendum

- Document ID: QF-WB1-M04-EXEC-ADD-001
- Version: 1.0.2
- Status: OWNER APPROVED / EXECUTION-METHOD CHANGE ONLY / PLANNER REVIEW CONDITIONAL / IMPLEMENTATION GATE CLOSED
- Effective date: 2026-12-10
- Parent Mission: QF-WB1-M04-001 v0.1.0
- Owner: Taha
- Technical authority and independent reviewer: Alice
- Execution interface: OpenCode v2.5.1 with project-scoped QF agents
- Canonical branch: assistant/direct-development

> This Addendum changes only the authorized engineering delivery mechanism for WB1-M04. It does not revise the approved technical Mission, increase its scope, accept any Arena package, or authorize release to main.

## 1. Owner direction and authority

On 2026-12-10, Taha accepted Alice's immediately preceding recommendation to replace Arena ZIP-only production with the constrained local OpenCode engineering workflow for the active WB1-M04 implementation, and instructed Alice to complete and update the project records. This is a bounded method decision, not an unrestricted grant of tool, repository, host, account or release authority.

The original Owner acceptance remains unchanged:

- Mission: QF-WB1-M04-001 v0.1.0.
- Approved Mission Brief blob SHA: 3a8445a6fde958d41a9ad2906f8b550b69392edb.
- Owner Approval Record v1.0.0, dated 2026-12-08.
- Scope: 22 acceptance criteria (AC-001 through AC-022).
- Allowlist: exactly 26 paths (20 CREATE + 6 MODIFY).

## 2. Execution method decision

OpenCode running in the Owner's local Windows checkout is the authorized implementation interface for WB1-M04. Its agents are constrained tools, not independent project authorities.

| Agent | Mode | Authorized function | Boundary |
|---|---|---|---|
| qf-planner | primary / default | Read source, Mission, tests and prepare a bounded implementation plan | Read-only; no file edits, shell or Git writes |
| qf-implementer | primary | Implement the approved WB1-M04 Mission | Edit permission only for the exact 26 Mission paths; shell, Git writes, MCP, plugins, Skills and external paths denied |
| qf-reviewer | primary / invoked for review | Read-only adversarial review of the proposed diff and Mission compliance | No edits, shell or Git writes |

OpenCode may edit only the exact 26 paths listed in the original Mission Brief. No new path, dependency, schema, acceptance criterion, interface contract or product capability may be added under this Addendum.

## 3. Immutable technical scope

The original Mission Brief v0.1.0 remains the sole technical specification. The following remain unchanged:

- SQLite operational database at the specified LOCALAPPDATA path; standard-library sqlite3 only.
- GUI/application-thread ownership of the database connection; workers receive no repository, service or connection object.
- Transactional migrations and fail-closed handling of unknown future schema versions.
- Existing M03 Job lifecycle and terminal-state semantics.
- Typed/versioned JSON persistence; no pickle or dynamic import.
- Fixed, typed and non-sensitive Settings allowlist.
- Append-only operational Audit Log with constrained event types and payloads.
- Interrupted PREPARED/RUNNING recovery to INDETERMINATE without auto-retry.
- All 22 original acceptance criteria and all original stop conditions.

Any proposed deviation, including a required file outside the 26-path allowlist, is a STOP condition. Alice must prepare a newly versioned Mission proposal and obtain renewed Owner approval before implementation.

## 4. Arena package disposition

Arena package revisions 005 and 006 remain UNTRUSTED / NOT ACCEPTED / NOT INTEGRATED. They are retained as historical artifacts and must not be executed, imported, applied or used as a source of code for this implementation.

Revision 007 is no longer a prerequisite for WB1-M04 execution and is not requested for this delivery route. This does not retroactively accept or validate revisions 005/006, and it does not delete their records. Any future Arena-originated artifact remains untrusted and must be quarantined and independently reviewed under the applicable artifact-intake protocol.

## 5. Mandatory pre-implementation gates

Implementation must not begin until the following are directly evidenced:

1. Local checkout identity is correct, branch is assistant/direct-development, and local HEAD equals the freshly pinned remote HEAD.
2. Tracked worktree and index are clean. Known local OpenCode configuration files remain untracked and must be preserved; unknown changes stop the run.
3. The 20 CREATE paths are absent and the 6 MODIFY paths exist at the pinned baseline.
4. A dedicated Workbench environment uses Python 3.14.7 x64, PySide6 6.12.0 and Qt 6.12.0, with pip check successful.
5. The current complete Workbench unit-test baseline is executed from the exact pinned source and its test count, exit code and log are recorded. The historical M03 result of 205/205 is reference evidence only, not a substitute for this fresh baseline.
6. The OpenCode project configuration is loaded from the repository root and its effective permissions are checked again after any configuration change.

At Addendum creation, items 1–3 were verified against remote SHA 3a15e132ef005598df8cf1ed3fa16308dd2e6a48; local re-sync to the new documentation commit is still required. Items 4–5 are BLOCKED / NOT EXECUTED because the four Python interpreters inspected by the Owner did not contain PySide6. A separate PowerShell baseline script has been prepared; it has not yet been executed.

### 5.1 Subsequent Owner-run pre-implementation verification — 2026-12-10

The later Safe Fast-forward and Baseline v2 reports supersede the open status above for gates 1–5:

- Gate 1: PASS — local repository identity and branch verified; local HEAD and live `origin/assistant/direct-development` both equaled `751da2128562deb71ef1aab3e3cb66a9d0dc896b`.
- Gate 2: PASS — tracked worktree and index clean; only the four known local OpenCode project-policy files were untracked and preserved; the baseline script confirmed Git status unchanged.
- Gate 3: PASS — 20/20 CREATE paths absent and 6/6 MODIFY paths present.
- Gate 4: PASS — dedicated Python 3.14.7 x64 virtual environment; PySide6 6.12.0; Qt 6.12.0; `pip check` clean.
- Gate 5: PASS — Workbench suite 205/205 and Repository Quality unit suite 19/19; aggregate 224/224; all test and final script exit codes 0.
- Evidence: `QF-M04-WORKBENCH-BASELINE-v2.ps1`, SHA-256 `0AF7CD5594F80A1E4B845A3B4A7669F439D06455BA2F8AE4E1F95D03B2B224A3`; report timestamp `2026-12-10T20:56:19.7933068+03:30`; log `C:\Users\a\Downloads\QF-Transfer-Logs\QF-M04-WORKBENCH-BASELINE-20261210-205619\QF-M04-WORKBENCH-BASELINE.log`.
- Gate 6: no new OpenCode configuration change is reported; its existing Owner-run evidence remains PARTIALLY VERIFIED. In particular, the read-only-agent write-denial probe is still INCONCLUSIVE and complete higher-priority policy enforcement is not claimed. Keep all existing restrictions; do not broaden tools or permissions.

This PASS is the pre-implementation regression baseline only. It does not satisfy any M04 AC, prove M04 persistence or GUI restart behavior, or authorize source changes outside the original Mission. The branch has subsequently advanced through a documentation-only continuity update; fast-forward to the new live HEAD before invoking qf-planner. Repeat the exact-HEAD baseline before the first source edit.


## 6. Recorded OpenCode policy evidence

Owner-run report dated 2026-12-10 records OpenCode v2.5.1 and the following project configuration hashes:

| File | SHA-256 |
|---|---|
| opencode.jsonc | FDB72FA4D234E47757B4DC7DD3BB5DDA0574B4FCF1E4039DAB7F28DB7EADEB74 |
| .opencode/agents/qf-planner.md | 2F5BBA2DDAEE4C99FBAD1BCC43931C0F7473A384738D670321D417283975EA63 |
| .opencode/agents/qf-implementer.md | D2947416D47E083228DD7F136AE92C2DC1DB0C96445A03BB9C7B090F0AADB2D1 |
| .opencode/agents/qf-reviewer.md | B8AECBB0ED72D0A7463F85E44FBFCFC19022DFF370754826F90BFB4D2015B4B9 |

Reported runtime probes:

- PASS: an edit to one exact permitted M04 path.
- PASS: an edit outside the allowlist was denied and README remained unchanged.
- PASS: shell invocation was denied and the probe file was not created.
- PASS: one nested file creation in a permitted path succeeded in an isolated probe workspace.
- INCONCLUSIVE: a write-denial probe for a temporary read-only agent; the agent exposed no write tool, so an attempted write and explicit denial were not observed.
- NOT EXECUTED: individual positive probes for all 26 paths and complete runtime enforcement of every higher-priority system/console policy.

These are user-run reports, not a claim that Alice independently executed the probes. The local project configuration is not part of the tracked repository; preserve it as four untracked files. Do not stage or commit it.

## 7. Review, validation and integration authority

- OpenCode edits the local working tree only. It must not commit, push, create or update PRs, merge, move Git refs, change repository settings, or write to main.
- Alice reviews the complete diff, all 26-path scope, security boundaries, architectural invariants, tests and evidence. The reviewer agent is supplementary and does not replace Alice's review.
- Tests and host-level validation are run by the approved external PowerShell/operator workflow, not by granting the implementer shell access.
- After all Mission requirements and required evidence pass, Alice may make one coherent direct-development commit under QF-GOV-002, verify push read-back and exact-SHA Repository Quality CI, and update the closeout record.
- This does not authorize main release, merge of PR #1/#2, broker access, MT5 writes, Demo or LIVE.

## 8. Cost, privacy and external integrations

The selected OpenCode inference route is hosted, not local. Never send secrets, credentials, broker/account data, private user data or unrelated host data. No paid fallback, billing, auto-recharge, MCP server, plugin, GitHub write integration or external service is enabled by this Addendum. QF-INT-001 remains separately gated and unchanged.

## 9. Current disposition

- Mission technical scope: APPROVED / UNCHANGED.
- OpenCode as WB1-M04 engineering interface: OWNER APPROVED on 2026-12-10.
- Agent edit scope: exact 26 Mission paths only.
- OpenCode policy evidence: PARTIALLY VERIFIED; read-only Agent runtime denial probe remains INCONCLUSIVE.
- Fresh Python/PySide6 environment: VERIFIED / PASS (Python 3.14.7 x64; PySide6 / Qt 6.12.0; SQLite runtime 3.50.4; pip check clean).
- Current pre-implementation Workbench regression baseline: **PASS** — 205/205 Workbench tests and 19/19 Repository Quality unit tests; aggregate 224/224; all exits 0. This does not claim M04 AC acceptance.
- M04 source implementation: NOT STARTED.
- M04 acceptance, integration and Stage 1 closure: NOT CLAIMED.

## 11. Version history

| Version | Date | Change |
|---|---|---|
| 1.0.0 | 2026-12-10 | Record the Owner-directed replacement of Arena ZIP-only engineering delivery with bounded local OpenCode execution for WB1-M04; preserve the Mission v0.1.0 scope and all review, validation and release gates. |
| 1.0.1 | 2026-12-10 | Record the Owner-run exact-HEAD pre-implementation baseline PASS (224 tests) and advance the next gate to read-only qf-planner planning; preserve all Mission scope, policy and integration restrictions. |
| 1.0.2 | 2026-12-11 | Record the published read-only Planner plan and Alice's conditional technical review; keep the exact 22-AC / 26-path scope unchanged and close the implementation gate pending correction of identified design blockers. |
