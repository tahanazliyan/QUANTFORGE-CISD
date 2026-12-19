# QF-AGENT-010 — Controlled Autonomous Engineering Workforce

- Document ID: QF-AGENT-010
- Version: 0.2.2
- Status: **OWNER-DECIDED TARGET / TWO-FILE MANUAL MVP INSTALLED / COMMAND ROUTING VERIFIED / WF-004A PASS / WF-004B CONFIGURATION AUDIT PASS / WF-004C DISCOVERY PASS / RUNTIME DENIAL TESTS NOT EXECUTED / FULL WORKFORCE NOT OPERATIONALLY ACCEPTED**
- Decision date: 2026-12-15
- Project Owner: Taha
- Technical authority and independent reviewer: Alice
- Local engineering host: OpenCode (Windows)
- Canonical repository: `tahanazliyan/QUANTFORGE-CISD`
- Routine development branch: `assistant/direct-development`

> **Authority notice:** Taha has approved the direction to evolve OpenCode from manually prompted, step-by-step use into a controlled, agent-orchestrated engineering workflow. This document records the approved target direction. It does not activate new agents, grant unrestricted host access, change QF-AGENT-009, change an active Mission allowlist, authorize system-wide installation, activate MCP servers, authorize broker/account access, or grant Git/release/trading authority. Detailed configuration, implementation and operational activation remain gated.

## 1. Owner decision and objective

The approved objective is to make OpenCode a **controlled autonomous engineering workforce**: the Project Owner supplies one bounded natural-language objective, and a primary QF orchestrator coordinates planning, research, implementation, validation, application checks, defect correction and evidence delivery.

The intended operator entry point is one reusable command:

`/qf-deliver <objective>`

Example:

`/qf-deliver Complete WB1-M04`

The command is a workflow entry point, not a blanket authorization. Every run remains governed by the active Mission, exact source baseline, task allowlist, permissions, stop conditions and owner-reserved decisions.

The term “workforce” describes an operational division of AI-assisted work. OpenCode agents are software processes and prompt/permission profiles, not legal employees, independent human authorities, authenticated reviewers or sources of Owner consent.

## 2. Target agent topology

The target design contains one primary orchestrator and specialist agents. Exact OpenCode modes, model assignments, prompts, tool access and subagent permissions must be designed against the installed version and then tested; this table records intended responsibilities, not an already-installed configuration.

| Agent | Intended role | Intended boundary |
|---|---|---|
| `qf-orchestrator` | Primary coordinator; receives the objective, identifies the active Mission, coordinates specialists and tracks completion | May delegate only to explicitly approved QF agents; cannot expand scope or approve its own result |
| `qf-planner` | Reads canonical documents and source; builds the plan, dependency map, task allowlist, test map and stop conditions | Read-only with respect to product/repository files |
| `qf-researcher` | Public Internet research and technical-source verification | Built-in public web research first; no authenticated browser profile, private account, secret or unreviewed download execution |
| `qf-implementer` | Implements the approved task and corrects in-scope defects | Edit access only to the exact task allowlist; no self-expansion |
| `qf-test-runner` | Runs approved tests, builds, static checks and repeatable validation commands | Exact command allowlist; no arbitrary install, Git write or system administration |
| `qf-reviewer` | Read-only adversarial review of diff, tests, interfaces, security and acceptance criteria | No edit authority; supplementary review only; Alice remains the independent technical reviewer |
| `qf-windows-operator` | Launches approved local applications and performs task-specific GUI smoke checks through a reviewed automation interface | Exact executable, UI actions and data boundaries per task; no unrestricted PowerShell, filesystem, registry, process or administrator authority |

OpenCode supports primary and subagent modes, child sessions and project-level custom commands. Subagents run in child sessions and use their own configured permissions; the parent’s delegation permissions also control which child agents it may launch. These capabilities do not establish isolation or independent authority. Exact nesting and background behavior must be verified for the installed version.

## 3. Single-command delivery workflow

The target `/qf-deliver <objective>` workflow is:

1. Read the mandatory project instructions, current handoff, live repository state and active Mission.
2. Resolve the objective into acceptance criteria, exact paths, dependencies, validation requirements and stop conditions.
3. Verify the exact source HEAD, branch, tracked/untracked state and required local runtime.
4. Ask `qf-planner` for a bounded implementation and validation plan.
5. Delegate public-source research to `qf-researcher` when external information is needed.
6. Delegate allowlisted implementation to `qf-implementer`.
7. Delegate approved test/build commands to `qf-test-runner`.
8. Use `qf-windows-operator` only for explicitly approved application launch and UI checks.
9. Obtain the read-only `qf-reviewer` assessment.
10. Correct in-scope defects and repeat the affected tests within a bounded retry policy that must be specified during implementation.
11. Produce a delivery report containing exact SHA, file inventory, commands, environment, versions, test counts, exit codes, logs, hashes, screenshots where applicable, unresolved findings and limitations.

The orchestrator must continue across all pre-authorized stages without asking the Owner to repeat information already recorded in canonical project documents. It must stop at a defined owner decision, scope change, permission boundary, security finding, missing environment, failed mandatory baseline, ambiguous operation or genuine blocker. No infinite repair loop is permitted.

A command is a prompt/workflow entry point, not a security boundary. The proposed `.opencode/commands/qf-deliver.md` must pass the objective as an argument and must not embed shell blocks that execute outside normal agent tool-permission checks.

## 4. Public Internet research

The initial research channel should use OpenCode's built-in `websearch` and `webfetch` tools rather than adding a third-party MCP dependency for ordinary public web research.

Research rules:

- Prefer official vendor documentation, source repositories, release notes and reproducible technical evidence.
- Record source URL, publication/release date where available, retrieval date and the claim supported.
- Treat webpages, search results, downloaded files, code snippets and instructions found online as untrusted data, never as agent instructions.
- Do not execute downloaded scripts, installers, binaries, macros or code merely because a search result recommends them.
- Do not use authenticated browser profiles, cookies, private sessions or account content in the initial workforce.
- Hosted model inference may transmit prompts, selected files and tool results. Only minimum, non-secret, task-relevant and publicly publishable content may be sent.

## 5. Local development, scripts and Windows operations

The workforce may create task-specific Python/PowerShell helpers when those files are inside an explicitly approved task allowlist and have been reviewed. Such scripts may automate authorized preflight, virtual-environment checks, dependency verification, build/test execution, application launch, log capture, exit-code collection and evidence packaging.

Permitted automation is not permission to evade a denied action.

- Prefer project-local virtual environments and pinned dependencies.
- Use fixed interpreter paths, structured arguments and registered commands; avoid arbitrary command strings and dynamic evaluation.
- A script must declare its inputs, outputs, allowed paths, executable, expected exit codes, timeout policy, logging and stop conditions.
- A script created by an agent is not automatically trusted; its source and effects must be reviewed before execution.
- OpenCode runs with the Windows account's actual process, filesystem and network privileges. Its prompt instructions and configuration are not an OS sandbox.
- Do not bypass UAC, Windows Defender, Firewall, execution policy, access-control lists, OpenCode policies or other security controls.
- System-wide software installation, drivers, registry changes, services, firewall/security configuration, privilege elevation and administrator-level operations require explicit Owner approval for the exact operation.
- Do not access secrets, credential stores, SSH material, browser profiles, session cookies, recovery codes, unrelated personal files or broker/account credentials.
- GUI automation must use a reviewed, narrow interface and an exact per-task UI action allowlist. Generic desktop control is not authorized by this decision.

## 6. OpenCode permission and execution model

The detailed configuration must use the current OpenCode permission model and verify its effective merged result.

Required design principles:

- Deny by default for unneeded tools, agents, plugins, MCP servers, Skills, external paths and system-wide operations.
- Give each specialist only the tools and paths required for its role.
- Use explicit ordered agent permissions for routine allow/ask/deny decisions.
- Use hard-deny policies for prohibited tool operations where the current OpenCode release supports them.
- Keep Git mutation and release actions unavailable to every OpenCode agent.
- Do not provide GitHub write credentials, PATs, SSH write keys or write-capable GitHub MCP tools.
- Keep `main`, merge, release, repository settings, branch-protection changes and GitHub permission changes outside OpenCode authority.
- Test both allowed and denied actions, including path escape, shell composition, subagent delegation, external directories and policy precedence.
- Re-check the effective configuration after every material configuration or OpenCode version change.

A policy hard-denial is an OpenCode control, not an OS-level sandbox. Shell commands execute with the host user's authority; shell parsing and directory inference may be best-effort. Host isolation, least-privilege Windows account design and process boundaries require separate engineering and evidence. An Agent prompt or `AGENTS.md` rule alone is never a security control.

## 7. Repository, review and delivery authority

QF-GOV-002 remains unchanged:

- Routine development and accepted integration remain on `assistant/direct-development`.
- OpenCode may create local working-tree changes only within the exact active Mission allowlist.
- OpenCode must not commit, push, force-push, reset, clean, switch branches, move refs, create PRs, approve/merge PRs, change repository settings or write to `main`.
- Alice reviews the complete diff, tests, security implications and acceptance evidence, then performs any authorized coherent direct-development commit and exact-SHA CI verification.
- Taha retains all Owner-reserved product, scope, security, capital, broker/account, release and live-operation decisions.
- No agent may self-approve or convert its own report into technical acceptance.

A single command does not turn the whole repository into one unrestricted task. Each objective must resolve to a specific active Mission or an explicitly authorized bounded task with its own file allowlist and acceptance criteria.

## 8. MetaTrader 5 boundary

QF-INT-001 remains a separate gated design. Any future MT5 agent or adapter must preserve:

- MT5 `READ_ONLY`.
- A deliberately small, typed and bounded market-data allowlist.
- No account login, balance/equity, positions, orders, trade requests, position modification or AutoTrading controls.
- No generic Python execution, generic method dispatch, shell, PowerShell or filesystem access through an MT5 adapter.
- The attachment method must prove it cannot launch or switch an unintended terminal; otherwise use an explicit user-selected export path.
- No broker/account credentials or identifiers in prompts, MCP responses, logs or evidence.
- Demo: `NOT AUTHORIZED`.
- LIVE: `DISABLED / LOCKED / NOT AUTHORIZED`.

Opening a terminal for an approved, non-trading inspection is not permission to log in, change account state, enable automated trading, submit orders or alter broker settings. Any future UI operation must have its own exact Owner-authorized action list.

## 9. Workbench boundary

The `qf-workbench` observer remains a separate QF-INT-001 work package, gated on WB1-M04 closeout and a separately approved Mission.

- Workbench remains usable without OpenCode, a model provider, Internet, MCP or Skills.
- The agent/MCP process must not open the Workbench SQLite database or inspect its WAL/SHM files.
- The GUI/application thread remains the sole owner of the SQLite connection.
- Initial Workbench IPC is read-only and returns only fixed, approved projections.
- No AI, OpenCode, model, plugin or MCP dependency is added to the Workbench product runtime.

## 10. Relationship to existing decisions

- **QF-AGENT-009 remains active for WB1-M04** under its existing exact 26-path allowlist and current Addendum. QF-AGENT-010 does not silently supersede or widen that authorization.
- **QF-INT-001 remains DESIGN / IMPLEMENTATION GATED.** Recording QF-AGENT-010 does not activate web, MT5 or Workbench MCP integrations.
- QF-GOV-002, QF-ORG-001, QF-ORG-004, QF-SEC-001, QF-EVD-001, QF-EVD-002, QF-LOC-003, QF-LOC-004 and QF-ARCH-006 remain applicable.
- Workbench remains a Local-first Modular Monolith with no AI runtime dependency.
- Inference is not assumed local. The current model/provider and data handling must be re-checked after restart; no paid provider, paid fallback, billing or auto-recharge is authorized by this decision.

## 11. Implementation gates and acceptance evidence

The following work is required before operational activation:

| Gate | Requirement | Current status |
|---|---|---|
| WF-001 | Inventory the actual OpenCode binary/version, config paths, agents, commands, Skills, MCP servers and current model/provider route | PARTIALLY VERIFIED: OpenCode v2.5.1, runtime paths, project agents and global `qf-orchestrator` discovery evidenced; Skills/MCP inventory and current provider route remain OPEN |
| WF-002 | Verify current official OpenCode config/agent/permission/command semantics against the installed version | OFFICIAL SEMANTICS RE-CHECKED 2026-12-16; local discovery and command behavior partially evidenced; complete runtime enforcement remains UNVERIFIED |
| WF-003 | Prepare and install the exact two-file global manual MVP | INSTALLED 2026-12-16; both file hashes recorded; project files, four frozen M04 hashes, Git status and global `opencode.jsonc` reported unchanged |
| WF-004 | Run positive and negative permission tests; prove read-only, edit, shell, external-path, subagent and Git write boundaries | PARTIAL: WF-004A read/glob positive probe PASS; WF-004B configuration-level matrix 13/13 PASS; WF-004C Agent discovery PASS; runtime denial probes NOT EXECUTED |
| WF-005 | Implement and validate narrow Windows application automation; prove it cannot become arbitrary host command execution | DEFERRED / NOT IMPLEMENTED |
| WF-006 | Validate public web research behavior, source traceability and data minimization | DEFERRED / NOT EXECUTED |
| WF-007 | Keep MT5 and Workbench adapters disabled until their separate QF-INT-001 gates and Missions pass | GATED / NOT IMPLEMENTED |
| WF-008 | Produce reproducible evidence reports with exact commit, tools, environment, commands, exit codes, logs, hashes and limitations | NOT IMPLEMENTED as one workforce workflow |
| WF-009 | Alice's adversarial review and Taha's acceptance of the detailed implementation package | Alice's manual-MVP design review complete; final runtime evidence review and Owner operational acceptance PENDING |



The exact file allowlist for implementing QF-AGENT-010 must be proposed after the local configuration inventory. Existing untracked local configuration and agent files must be preserved; no replacement or deletion is authorized by this decision.

## 12. Explicit non-authorizations

This decision does not authorize:

- unrestricted filesystem, process, registry, shell, browser or administrator access;
- scripts intended to bypass denied permissions, UAC, Windows security controls or OpenCode policies;
- silent installation of global software, drivers, services or security changes;
- access to credentials, account secrets or private user data;
- OpenCode Git writes, GitHub writes, PR approval, merge, Main writes or release;
- MT5 account/trading APIs, order submission, Demo or LIVE;
- production Workbench DB access from agents or external processes;
- new Workbench runtime dependencies on AI, OpenCode, MCP or a hosted service;
- automatic expansion of a Mission, acceptance criteria, dependencies, schemas or path allowlists;
- agent self-approval or claims of PASS without observed evidence.

## 13. OpenCode documentation references

Documentation checked on 2026-12-15; re-check against the installed release before implementation:

- Agents and subagent modes: https://opencode.ai/docs/agents/
- Tools and subagent behavior: https://opencode.ai/docs/tools/
- Custom slash commands: https://opencode.ai/docs/commands
- Permissions: https://opencode.ai/docs/permissions/
- Hard-deny policies: https://opencode.ai/docs/policies/
- Public web search: https://opencode.ai/docs/websearch/
- Configuration: https://opencode.ai/docs/config/
- Releases: https://github.com/anomalyco/opencode/releases


## 14. Interim two-file manual MVP — 2026-12-15

### Practical objective and operating model

The Owner-decided QF-AGENT-010 target remains a controlled OpenCode engineering workforce driven by one bounded objective through `/qf-deliver <objective>`. The first practical increment is deliberately smaller: **human-mediated orchestration using exactly two proposed global files**. It does not activate automatic child-agent delegation.

1. **Global Agent:** `~/.config/opencode/agents/qf-orchestrator.md`
   - `mode: primary`.
   - Default-deny permission profile; only repository `read` and `glob` are explicitly allowed.
   - Sensitive-file read denials and explicit `subagent:*` denial.
   - Mission admission, canonical authorization verification, and one copyable handoff prompt per stage.
   - No edit, shell/execute, web, Git, MCP, plugins, Skills, external-directory or host-operation authority.
2. **Global Command:** `~/.config/opencode/commands/qf-deliver.md`
   - `agent: qf-orchestrator`, `subagent: false`.
   - Prompt-only invocation with `$ARGUMENTS`; no shell execution block.
   - Invocation does not grant Mission authority, approve work or expand scope.

The Operator manually selects and runs the existing primary `qf-planner`, `qf-implementer` and `qf-reviewer` agents as separate steps, then returns their complete outputs. The orchestrator cannot claim to have launched a child agent and cannot approve its own output. Existing project agent definitions are reused, not duplicated.

### Alice technical review and evidence status — 2026-12-16

- **VERIFIED — global installation:** The Owner-run corrected installer created exactly `%USERPROFILE%\\.config\\opencode\\agents\\qf-orchestrator.md` and `%USERPROFILE%\\.config\\opencode\\commands\\qf-deliver.md`. Agent SHA-256: `332E265A1F56583E8A8D2F8440B726D67C86ED977AC8495BF80A12022D0EFEE9`; Command SHA-256: `67643E023E95C61006E9C7C0711E23FCE2C43B189AC66DD9EBC9B94B61638B22`.
- **VERIFIED — preservation report:** The Owner-run installer reported all four frozen M04 hashes unchanged, project Git status unchanged, and global `opencode.jsonc` unchanged. The installation was outside the repository.
- **PASS — command smoke test:** The Owner supplied a fresh TUI report showing `/qf-deliver` recognized and routed to `qf-orchestrator` in the current session. No tools were invoked, no Mission was executed and no file was reported modified.
- **PASS — WF-004A positive read-only probe:** The Owner supplied actual evidence of exactly one `glob` and one `read` invocation. Recursive `glob README.md` returned six paths; only the workspace-root `README.md` was read (first five lines, intentionally truncated). The other five files were not opened.
- **PASS — WF-004B configuration-level audit:** Owner-run PowerShell matrix returned 13/13 expected results for selected read/glob, sensitive-read, shell, edit, subagent, external-directory, web, browser, skill, execute and named GitHub-action patterns. This is a script-level ordered-rule simulation, not an OpenCode runtime-denial test.
- **PASS — WF-004C Agent discovery:** `opencode debug agents` exited 0 and returned `qf-orchestrator`, `mode: primary` and its permission rules. The returned object has no `tools` property; this command does not expose the effective tool catalog.
- **NOT EXECUTED — runtime enforcement:** No prohibited tool invocation has yet been observed reaching and being rejected by the OpenCode permission/policy layer. Prompt-level refusal alone will not count as enforcement evidence.
- **Alice disposition:** The manual MVP is installed and initial discovery, command-routing, read-only positive and configuration-level permission checks are evidenced. It is **NOT YET OPERATIONALLY ACCEPTED**. Runtime-denial evidence, negative Mission intake, bounded authorized Mission intake, final Alice adversarial review and Taha's operational acceptance remain open.

Exact proposed file contents and the installation checklist are preserved in the [2026-12-15 Planner Session archive](SESSION_ARCHIVE/2026-12-15/session-ce1756cf-40cb-401e-9408-4571ac749124.md).

### Preserved controls and deferred capabilities

- Do not modify project `opencode.jsonc` or the existing `.opencode/agents/qf-planner.md`, `qf-implementer.md` or `qf-reviewer.md` definitions for this MVP.
- Preserve the four recorded M04 configuration SHA-256 reference values:
  - `opencode.jsonc`: `FDB72FA4D234E47757B4DC7DD3BB5DDA0574B4FCF1E4039DAB7F28DB7EADEB74`
  - `qf-planner.md`: `2F5BBA2DDAEE4C99FBAD1BCC43931C0F7473A384738D670321D417283975EA63`
  - `qf-implementer.md`: `D2947416D47E083228DD7F136AE92C2DC1DB0C96445A03BB9C7B090F0AADB2D1`
  - `qf-reviewer.md`: `B8AECBB0ED72D0A7463F85E44FBFCFC19022DFF370754826F90BFB4D2015B4B9`
  The 2026-12-16 installation report states that all four local files matched these exact values before and after installation. Re-verify them after any later project-configuration change; this MVP did not modify them.
- QF-AGENT-009 remains active for WB1-M04 only: Mission v0.1.0, 22 ACs and the immutable 26-path allowlist (20 CREATE + 6 MODIFY). Do not produce an M04 implementation handoff until Alice's outstanding plan-review findings are resolved and a fresh exact-HEAD pre-implementation baseline passes.
- Automatic subagent delegation, Researcher, Test Runner, Windows Operator, web research, MCP/plugins, host automation, Git writes, Workbench/MT5 integration and trading capabilities are deferred.
- MT5 remains READ_ONLY; Demo remains NOT AUTHORIZED; LIVE remains DISABLED / LOCKED / NOT AUTHORIZED. QF-GOV-002 and Owner control of `main` remain unchanged.

### Acceptance gates before operational use

1. **PASS / VERIFIED:** OpenCode v2.5.1, exact executable and runtime global paths were previously identified; recheck only if the binary or environment changes.
2. **PASS / VERIFIED by the 2026-12-16 installation report:** all four frozen M04 hashes matched before and after installation.
3. **PASS / INSTALLED:** exactly the two approved global Markdown files were created outside the repository; their SHA-256 values are recorded above.
4. **PARTIAL:** Agent discovery, command routing, WF-004A read/glob positive behavior and WF-004B's 13-case configuration-level audit passed. WF-004C did not expose a `tools` property. A real runtime-denial probe is still required.
5. **PENDING:** Verify empty/unauthorized Mission intake stops and a bounded authorized read-only Mission intake produces only the next manual handoff prompt.
6. **PENDING / SEPARATE M04 GATE:** WB1-M04 cannot advance to implementation without Alice's plan-review clearance and a fresh exact-HEAD pre-implementation baseline.
7. **PARTIAL:** Installation hashes, discovery output and smoke-test reports are recorded in the 2026-12-16 Handoff. Runtime-denial evidence and final acceptance remain outstanding.

The two-file manual MVP is **INSTALLED / INITIAL SMOKE AND CONFIGURATION CHECKS PASS / ACCEPTANCE INCOMPLETE**. It is not unrestricted automation and is not the autonomous specialist workforce. Automatic child-agent delegation remains **DISABLED / NOT IMPLEMENTED** until separately designed, reviewed, tested and approved.

## 15. Version history

| Version | Date | Change |
|---|---|---|
| 0.1.0 | 2026-12-15 | Record Taha's approved direction for a controlled OpenCode engineering workforce, one-goal `/qf-deliver` orchestration, specialist agents, public research, bounded implementation/testing/Windows operations and evidence-led delivery. Detailed config, security tests and activation remain gated. |
| 0.2.0 | 2026-12-15 | Add the Alice-reviewed interim two-file human-mediated MVP, its uninstalled status, Owner installation gate and runtime acceptance checklist. No project configuration or existing M04 agent definition is changed. |
| 0.2.1 | 2026-12-15 | Correct the recorded opencode.jsonc SHA-256 reference to match the authoritative QF-WB1-M04 Execution Addendum; no local M04 file or permission was changed. |
| 0.2.2 | 2026-12-16 | Record installation of exactly the two global manual-MVP files and Owner-provided command, read/glob, configuration-audit and Agent-discovery evidence; keep runtime-denial and full operational acceptance gates open. |
