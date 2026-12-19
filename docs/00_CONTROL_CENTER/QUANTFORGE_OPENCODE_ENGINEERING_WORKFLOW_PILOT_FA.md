# QUANTFORGE — OpenCode Engineering Workflow

- Document ID: QF-OPENCODE-PILOT-001
- Version: 0.3.0
- Status: **OWNER-APPROVED M04 ENGINEERING METHOD / BASELINE GATES OPEN / ARENA REPLACED FOR ACTIVE M04 ENGINEERING**
- Date: 2026-12-10
- Repository: tahanazliyan/QUANTFORGE-CISD
- Routine development branch: assistant/direct-development
- Project Owner: Taha
- Technical authority / reviewer: Alice
- Local execution interface: OpenCode v2.5.1 (Owner-run configuration and runtime evidence)
- Owner-reported model: DeepSeek V4.1 Flash Free; hosted inference, active session identity not independently confirmed

> Authority notice: This document records the Owner-approved local engineering route for WB1-M04 only. It does not expand the Mission or authorize a general-purpose unrestricted agent, GitHub writes, changes to main, broker access, Demo, LIVE or capital exposure. Arena is no longer the active M04 engineering executor; existing Arena artifacts remain untrusted.

## 1. Current disposition

Taha accepted Alice's recommendation on 2026-12-10 to replace Arena ZIP-only production with the constrained local OpenCode workflow for WB1-M04. The change is a delivery-method decision only. The approved technical Mission remains QF-WB1-M04-001 v0.1.0, with 22 acceptance criteria and an immutable allowlist of exactly 26 paths (20 CREATE + 6 MODIFY).

OpenCode is a local process operating in the Owner's Windows checkout. The model inference route may be hosted. Local file execution does not imply local inference, confidentiality, authority to publish, or permission to write Git history.

The canonical execution method and its gates are recorded in:
- QF-WB1-M04-EXEC-ADD-001 v1.0.0.
- QF-WB1-M04-AUTH-001 Owner Approval Record v1.1.0.
- Decision Register QF-AGENT-009.
- Development & Validation Governance §§18–19.

## 2. OpenCode and data-handling boundary

OpenCode runs locally, but the currently reported DeepSeek V4.1 Flash Free route uses OpenCode Console hosted inference, not the user's local llama.cpp/Hermes environment. The active model ID has not been independently captured from the session runtime in this evidence package.

- Prompts, selected source files and tool results may be transmitted to the hosted inference service.
- Never send secrets, PATs, SSH keys, broker/account details, recovery codes, cookies, raw private conversations or unrelated personal/system data.
- The canonical repository is PUBLIC; committed content and history are publicly readable.
- No paid fallback, billing, auto-recharge or alternative provider is authorized.
- No MCP server, plugin, GitHub write integration or external service is enabled by this M04 workflow.
- QF-INT-001 remains a separate design / implementation-gated decision.

## 3. Agent roles and effective scope

| Agent | Runtime role | Current configured boundary |
|---|---|---|
| qf-planner | primary / default | Read-only planning and source inspection; cannot edit |
| qf-implementer | primary | Edit exceptions limited to the exact 26 WB1-M04 Mission paths; Shell/Git writes/MCP/plugins/Skills/external paths denied |
| qf-reviewer | primary / invoked | Read-only diff and Mission review; cannot edit or use shell |

These agents are prompt/permission profiles, not independent authorities or authenticated human reviewers. Alice remains responsible for architecture, adversarial review, validation and integration. The qf-reviewer output is supplementary, not independent assurance.

No other custom Skill or MCP server is authorized by this decision. The local project configuration and three Agent definitions remain untracked and must not be added to the Canonical repository.

## 4. Recorded configuration and runtime evidence

Owner-run report at:
C:\Users\a\Downloads\QF-Transfer-Logs\QF-OPENCODE-M04-POLICY-V252-20261210-184600\QF-OPENCODE-M04-POLICY-V252-APPLY.log

Reported OpenCode version: 2.5.1.

| Local file | SHA-256 |
|---|---|
| opencode.jsonc | FDB72FA4D234E47757B4DC7DD3BB5DDA0574B4FCF1E4039DAB7F28DB7EADEB74 |
| .opencode/agents/qf-planner.md | 2F5BBA2DDAEE4C99FBAD1BCC43931C0F7473A384738D670321D417283975EA63 |
| .opencode/agents/qf-implementer.md | D2947416D47E083228DD7F136AE92C2DC1DB0C96445A03BB9C7B090F0AADB2D1 |
| .opencode/agents/qf-reviewer.md | B8AECBB0ED72D0A7463F85E44FBFCFC19022DFF370754826F90BFB4D2015B4B9 |

Reported runtime probes:
- PASS — edit to one exact permitted M04 path.
- PASS — out-of-allowlist edit denied; README remained unchanged.
- PASS — shell invocation denied; probe file not created.
- PASS — one nested file creation in a permitted path succeeded in an isolated probe workspace.
- INCONCLUSIVE — write-denial probe for a temporary read-only agent; no write tool was exposed, so no attempted write or explicit denial was observed.
- NOT EXECUTED — individual positive probes for all 26 paths and complete verification of every higher-priority system/console policy.

These are Owner-run reports supplied in the conversation, not claims that Alice independently executed the probes. The project configuration must be re-inspected at the current checkout before each M04 implementation session.

## 5. Engineering workflow

1. Alice pins the live remote HEAD and the local checkout must fast-forward to that exact commit. Verify repository root, branch, expected local changes and the full 26-path baseline.
2. Run the independent Python/PySide6 environment preflight and complete Workbench unit-test baseline outside OpenCode.
3. qf-planner produces an implementation plan, dependency map, test map and stop conditions without editing.
4. qf-implementer performs only approved edits within the 26 exact paths. It does not run shell commands or Git operations.
5. The operator/Alice runs approved tests through the separate PowerShell validation workflow. Preserve full logs, exact command, interpreter, Qt/PySide versions, test count, exit code and source SHA.
6. qf-reviewer may perform a read-only supplementary review. Alice independently inspects the complete diff, architecture, security and acceptance evidence.
7. Only after all Mission requirements and required evidence pass may Alice commit one coherent result directly to assistant/direct-development under QF-GOV-002 and verify exact-SHA Repository Quality CI.
8. No routine branch or PR is created. main remains owner-controlled and unchanged.

## 6. Mandatory M04 stop conditions

Stop before editing or immediately on discovery of:
- local HEAD/remote HEAD mismatch, dirty tracked state or unknown untracked artifacts;
- any missing/extra Mission path or a request to edit outside the 26-path allowlist;
- a new runtime dependency, schema/contract change or altered M03 Job lifecycle;
- unavailable or mismatched Python/PySide6/Qt environment, failing pip check or failing test baseline;
- permission escalation, shell request, external-path request, secret exposure or unreviewed integration;
- insufficient evidence for a PASS claim.

A proposed change outside the approved Mission requires a new Mission version and renewed Owner approval.

## 7. Baseline status at 2026-12-10

The Owner checked four Python interpreters: Python 3.14.7 global, Python 3.13.14, Python 3.11.16 and the existing schema-venv on Python 3.14.7. All reported PySide6 NOT INSTALLED and quantforge-workbench NOT INSTALLED. The schema-venv is a schema-validation environment, not the Workbench environment.

Therefore:
- Dedicated Workbench venv: NOT ESTABLISHED.
- PySide6 6.12.0 / Qt 6.12.0 in that environment: NOT VERIFIED.
- Fresh full Workbench test baseline on the current HEAD: BLOCKED / NOT EXECUTED.
- M04 source implementation: NOT STARTED.

A read-only baseline script has been prepared separately. It will provision a dedicated venv only after validating the exact local HEAD and will not stage, delete or modify repository files. Its execution result has not yet been received.

Historical evidence of 205/205 passing tests for WB1-M03 is retained but is not a substitute for a fresh test baseline on the current exact SHA.

## 8. Arena disposition

Arena packages 005 and 006 remain UNTRUSTED / NOT ACCEPTED / NOT INTEGRATED. Their two reported Revision 006 documentation findings are historical. Revision 007 is no longer required for M04 engineering and is not a dependency of the OpenCode route. Do not execute, import, apply or integrate those payloads.

Arena may remain an optional source of separately requested external research/artifacts. Any future artifact remains untrusted and must pass the applicable quarantine and review process. This does not reactivate Arena as the M04 engineer.

## 9. External integrations and product boundaries

- QF-INT-001 remains DECIDED DESIGN / IMPLEMENTATION GATED: public web research, read-only MT5 observer and read-only Workbench IPC observer are separate channels.
- No MCP server or plugin is activated by this engineering-method decision.
- Workbench remains a Local-first Modular Monolith and has no AI/MCP runtime dependency.
- SQLite remains owned by the Workbench GUI/application thread; no agent or external process may open the production DB or issue arbitrary SQL.
- MT5 remains READ_ONLY. Signal-only/Shadow do not submit orders. Demo is NOT AUTHORIZED. LIVE is DISABLED / LOCKED / NOT AUTHORIZED.

## 10. Decision and version history

| Version | Date | Change |
|---|---|---|
| 0.1.0 | 2026-12-09 | Initial proposed OpenCode engineering workflow pilot; Arena retained as the approved workflow. |
| 0.2.0 | 2026-12-09 | Record bounded technical pilot and QF-INT-001 external integration design; Arena replacement remained unapproved. |
| 0.3.0 | 2026-12-10 | Record Owner approval of constrained local OpenCode execution for WB1-M04; Arena ZIP-only production is superseded for active M04 engineering while Mission scope, Alice review, external validation and QF-GOV-002 are preserved. |

## 11. Official OpenCode references

- https://opencode.ai/docs/config
- https://opencode.ai/docs/agents
- https://opencode.ai/docs/permissions
- https://opencode.ai/docs/tools
- https://opencode.ai/docs/mcp-servers
- https://opencode.ai/docs/console/models

