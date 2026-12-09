# QUANTFORGE — OpenCode Engineering Workflow Pilot

- Document ID: QF-OPENCODE-PILOT-001
- Version: 0.2.0
- Status: **OWNER-AUTHORIZED LIMITED TECHNICAL PILOT / IMPLEMENTATION GATES OPEN / ARENA REPLACEMENT NOT APPROVED**
- Date: 2026-12-09
- Repository: `tahanazliyan/QUANTFORGE-CISD`
- Routine development branch: `assistant/direct-development`
- Project Owner: Taha
- Technical authority / reviewer: Alice
- Candidate execution interface: OpenCode v2.5.0 (locally inspected; local process, hosted model inference)
- Owner-reported selected model: DeepSeek V4.1 Flash Free

> **Authority notice:** This is a pilot proposal, not a replacement of the approved Arena workforce model. QF-ORG-003 and QF-ORG-004 remain active. Arena remains the approved bounded ZIP producer until Taha explicitly changes that decision. This document does not authorize changes to `main`, repository security settings, permissions, broker access, Demo, LIVE or capital exposure.

## 1. Purpose and current disposition

OpenCode v2.5.0 is verified as installed and executable on the Owner's Windows QUANTFORGE checkout. Read-only diagnostics verified the repository identity, branch, exact baseline and clean working tree at `381605d39e64f7f728a113015eb628d689177f9b`; they also found no configured MCP servers or plugins, schema-only global config, and broad built-in agent permissions that still require project-scoped hard policy and negative testing. The Owner-reported DeepSeek V4.1 Flash Free session identity remains not independently confirmed; its inference route is hosted OpenCode Console, not local inference.

This pilot separates four identities which must not be conflated:

1. **OpenCode application/agent host:** the local CLI/TUI or desktop process operating against the selected local workspace.
2. **Model/inference provider:** the service that receives model requests and returns completions.
3. **Project workspace:** the local Git working copy and its filesystem permissions.
4. **Canonical GitHub repository:** the public, owner-controlled remote source of truth.

OpenCode running locally does not make the inference model local, make all host files private, or authorize GitHub writes. Owner-reported facts are not yet local-configuration verification.

## 2. Current model and data-handling facts

The official OpenCode Console model catalogue currently lists **DeepSeek V4.1 Flash Free** with model ID `deepseek-v4.1-flash-free` at the OpenCode inference endpoint `https://opencode.ai/inference/openai/v1/chat/completions`, using an OpenAI-compatible adapter. Its published model table marks input/output as Free. The same catalogue describes the offer as **free for a limited time** and states that this model's provider follows a **zero-retention policy** and does not use submitted data for model training.

References:
- https://opencode.ai/docs/console/models
- https://opencode.ai/docs/config

**Implications:**
- This is hosted/remote inference through OpenCode Console, not a locally running DeepSeek model.
- A zero-retention/no-training statement is the provider's published policy; it is not proof of offline processing or a substitute for minimizing submitted data.
- The free offer may expire, change or become subject to limits. Do not add a paid provider, credit balance, auto-recharge or fallback without separate explicit Owner approval.
- Never send secrets, PATs, SSH keys, broker/account details, recovery codes, cookies, raw private conversations or unrelated personal/system data. Treat prompts, selected files and tool outputs as information that may be transmitted to the inference service.
- The canonical repository is PUBLIC and all committed content/history must be treated as publicly readable in addition to the model-provider data boundary.

## 3. Relationship to the approved operating model

The currently approved workforce decisions remain:
- Taha: Founder / Product Owner / Capital Owner / final authority for owner-reserved matters.
- Alice: CTO / Chief Architect / delegated technical authority, mission designer, reviewer and continuity owner.
- Arena: approved bounded engineering/research producer, ZIP-only, no GitHub write/approval/merge authority.

OpenCode is an **Owner-authorized limited technical pilot** and an additional local engineering interface, not an organizational replacement for Arena. During the pilot:
- OpenCode may work only in the explicitly selected local QUANTFORGE checkout.
- Alice reviews all diffs, requirements, security findings, tests and evidence before any canonical integration.
- OpenCode cannot approve its own output, change the Mission Brief, redefine product/strategy semantics, or authorize production release.
- Arena's ZIP/quarantine workflow remains in force for Arena-produced packages. No OpenCode command may execute an incoming Arena script/binary or treat ZIP contents as trusted.

A change to the workforce model still requires a separate explicit Owner decision and versioned update to the Company Operating Model and Decision Register. This pilot does not supersede QF-ORG-003/QF-ORG-004.

## 4. Proposed OpenCode project structure

After a read-only local version/configuration inventory, the project may adopt the following project-scoped structure:

```text
AGENTS.md
opencode.jsonc
.opencode/
  agents/
    qf-planner.md
    qf-implementer.md
    qf-reviewer.md
    qf-security-reviewer.md
    qf-test-runner.md
  skills/
    qf-governance/SKILL.md
    qf-repository-audit/SKILL.md
    qf-workbench-delivery/SKILL.md
    qf-validation-evidence/SKILL.md
    qf-safe-powershell/SKILL.md
    qf-arena-quarantine/SKILL.md
  commands/
    qf-audit.md
    qf-plan.md
    qf-review.md
    qf-validate.md
```

These project files are **planned; implementation is gated**. OpenCode v2.5.0 and its current config/agent sources have now been inventoried. Project config and MCP activation still require policy authoring, effective-policy inspection and negative tests. The three external channels are specified in `QUANTFORGE_OPENCODE_EXTERNAL_INTEGRATION_CHECKLIST_FA.md`.

Official feature documentation:
- Config and project/global precedence: https://opencode.ai/docs/config
- Agents: https://opencode.ai/docs/agents
- Skills: https://opencode.ai/docs/skills
- Commands: https://opencode.ai/docs/commands
- Instructions / AGENTS.md: https://opencode.ai/docs/instructions

## 5. Proposed Agent roles

| Agent ID | Mode | Intended responsibility | Permission boundary |
|---|---|---|---|
| `qf-planner` | primary | Read canonical docs, inspect current state, prepare a plan and explicit allowlist | No file edits; shell denied or ask-only |
| `qf-implementer` | primary | Implement one approved bounded task in the selected checkout | Edit only project workspace; shell Ask by default; Git writes denied |
| `qf-reviewer` | subagent | Review complete diff, regressions, requirements and tests | Read-only; no edit or shell |
| `qf-security-reviewer` | subagent | Adversarial review of paths, secrets, process/network and trust boundaries | Read-only; no edit or shell |
| `qf-test-runner` | subagent | Propose and run only explicitly approved validators | Shell Ask; no Git mutation; no environment installation |

Agents are reusable prompt/permission profiles, not independent human reviewers. Subagent output remains model-generated and must be reviewed by Alice. A reviewer subagent cannot be described as independent assurance merely because it has a separate name.

## 6. Proposed Skills

Skills are reusable task instructions; they do not themselves sandbox the agent or create new trusted tools. Each skill should include `SKILL.md`, a precise description, mandatory preconditions, allowed inputs, stop conditions, and expected evidence.

- **qf-governance:** QF-GOV-002, authority hierarchy, branch rules, Owner-reserved matters and status vocabulary.
- **qf-repository-audit:** read-only tree/commit/branch/PR/CI audit with exact SHA and no assumptions from stale Handoff snapshots.
- **qf-workbench-delivery:** mission ID, approved path allowlist, source/target-base identity, tests, evidence and stop conditions.
- **qf-validation-evidence:** exact command, runtime, SHA, exit code, observed count, output hash and explicit NOT EXECUTED/limitations.
- **qf-safe-powershell:** one-paste PowerShell blocks, log file, clipboard summary, immediate native exit-code capture, SHA verification and read-only defaults.
- **qf-arena-quarantine:** archive inspection, manifest/hash/path/size validation and external quarantine; incoming content is never executed.

Skills must not ask OpenCode to infer missing Owner approvals or bypass the controls in canonical documents.

## 7. Mandatory least-privilege configuration

The initial project configuration should implement these rules, then be tested with actual permission prompts/denials:

1. **Default shell permission: ASK.** Only narrowly scoped, non-mutating inspection commands may be allowlisted.
2. **Explicit DENY:** `git push`, `git commit`, `git reset`, `git clean`, `git checkout`, `git switch`, `git branch`, `git update-ref`, force-push, GitHub PR merge, repository settings/permission mutation, and destructive filesystem commands.
3. **No main writes.** Do not expose GitHub write credentials, PATs, SSH keys, GitHub MCP servers with write scope, or write-capable plugins.
4. **External directories: DENY by default.** Do not read or edit outside the selected repository unless the Owner explicitly approves one exact path for one bounded task.
5. **Sensitive paths: DENY.** Block `.env*`, credentials, private keys, local token stores, broker/account exports, browser profiles, cookies and personal archives.
6. **Protected Git internals: DENY.** Do not read or edit `.git/**` as ordinary files; use read-only Git commands for inspection.
7. **MCP / Plugins:** start with none enabled. Add only a named server/plugin after schema, data access, permissions, retention and necessity are reviewed. Do not assume that an MCP tool is safe because it uses the standard protocol.
8. **No automatic model fallback to paid models.** If the selected free model becomes unavailable, stop and request an explicit decision rather than incur a charge.

OpenCode's documentation notes that permission rules are ordered and the last matching rule wins. Configuration must be inspected after merging global, project, agent and system-level sources; a project file alone is not proof of effective policy.

References:
- https://opencode.ai/docs/permissions
- https://opencode.ai/docs/mcp-servers
- https://opencode.ai/docs/tools

## 8. Proposed delivery workflow

1. **Preflight:** verify repository root, exact branch, HEAD, origin and clean/expected working-tree state. Stop on unknown/untracked files or unexpected divergence; do not clean automatically.
2. **Bootstrap:** read AI Start Here, Knowledge Index, Current Session Handoff, Development Governance, the active Mission Brief and applicable architecture contracts.
3. **Plan:** create a bounded task plan with scope, exact allowlist, non-goals, acceptance criteria, risk and commands. No edits before the task is authorized.
4. **Implement:** work only inside the approved local worktree; preserve the existing branch; no independent Git commits or pushes.
5. **Validate:** run only approved project validators. Preserve exact commands, environment, test count, exit code, logs and limitations.
6. **Review:** inspect the entire diff, status and generated artifacts. Ask a read-only reviewer/security reviewer for supplementary findings where useful. Alice independently reviews.
7. **Integrate:** Alice follows QF-GOV-002 and commits coherent reviewed work directly to `assistant/direct-development`; exact-SHA push read-back and Repository Quality Check are verified. No routine branch/PR.
8. **Release:** `main`, release, broker, Demo and LIVE remain outside this pilot and require their separate authority gates.

## 9. Pilot acceptance gates

The pilot is not adopted as the default engineering executor until all gates pass:

- Exact OpenCode version, installation path, effective config sources and active model identity are recorded.
- Model privacy/cost/availability and remote data flow are understood; no paid fallback or unapproved billing is possible.
- Effective shell/edit/external-directory/MCP permissions are tested, including negative tests for blocked Git and filesystem operations.
- Project instructions, custom agents and Skills are discovered and loaded by the actual installed version.
- A documentation-only task completes with no out-of-scope change, exact diff review and truthful evidence.
- A later bounded code task, if separately authorized, passes project tests and independent Alice review.
- No local secrets, credentials, broker/account data or unrelated personal data are transmitted or committed.
- Owner decides whether OpenCode supplements or replaces Arena. Until then, Arena remains the approved producer.

## 10. Current status and next action

- OpenCode version/path: **VERIFIED** — v2.5.0; executable path and local repository checkout were recorded in the Owner-run diagnostic.
- Local Git state at the diagnostic: **VERIFIED** — \`assistant/direct-development\`, HEAD \`381605d39e64f7f728a113015eb628d689177f9b\`, clean.
- Global config: schema-only; no project config yet. Built-in agents include broad default allow rules; effective least-privilege is **NOT CONFIGURED / NOT VALIDATED**.
- MCP: **NONE CONFIGURED**. Plugins: **NONE FOUND**. Background service exit was 0 but exact status remains UNVERIFIED after redaction.
- Claude/Ruflo compatibility instructions, identical global \`hf-cli\` Skills and one opaque Agent hook are present. Their global files are not to be edited/deleted as part of this project pilot; project policy must prevent unapproved tools from being used.
- Owner-reported model: DeepSeek V4.1 Flash Free; active session model identity remains **NOT VERIFIED**. Inference is hosted OpenCode Console, not local.
- QF-INT-001 authorizes a design/controlled pilot for built-in public Internet research, read-only MT5 observation and read-only Workbench IPC observation. No server, Agent, Skill, project policy or connection is yet implemented/activated.
- Arena remains approved. Replacement is **NOT APPROVED**.
- Canonical execution checklist: \`docs/00_CONTROL_CENTER/QUANTFORGE_OPENCODE_EXTERNAL_INTEGRATION_CHECKLIST_FA.md\`.

## 11. Sources and version history

Official OpenCode documentation (reviewed 2026-12-09):
- https://opencode.ai/docs/config
- https://opencode.ai/docs/agents
- https://opencode.ai/docs/skills
- https://opencode.ai/docs/commands
- https://opencode.ai/docs/instructions
- https://opencode.ai/docs/permissions
- https://opencode.ai/docs/tools
- https://opencode.ai/docs/mcp-servers
- https://opencode.ai/docs/console/models

| Version | Date | Change |
|---|---|---|
| 0.1.0 | 2026-12-09 | Initial proposed OpenCode engineering workflow pilot; preserve Arena as approved workflow pending explicit Owner decision; define hosted-inference privacy boundary, least privilege, agent/skill structure and acceptance gates. |
| 0.2.0 | 2026-12-09 | Record read-only local diagnostics, Owner authorization for a bounded technical pilot, and QF-INT-001 design for public Internet, read-only MT5 and read-only Workbench IPC. Arena replacement and actual MCP activation remain unapproved/gated. |


## 12. QF-INT-001 external integration design — 2026-12-09

Read and follow the canonical operational checklist: \`docs/00_CONTROL_CENTER/QUANTFORGE_OPENCODE_EXTERNAL_INTEGRATION_CHECKLIST_FA.md\`.

- Internet research starts with built-in public \`websearch\` / \`webfetch\`; no generic third-party web MCP is required for Phase 1.
- \`qf-mt5-readonly\` is a future local stdio MCP; no account/trade tools. It must not use a connection method that launches or switches a terminal. Export-only is the fallback.
- \`qf-workbench\` is a future local stdio MCP over a fixed versioned Windows IPC contract. Workbench application services and its GUI-thread SQLite owner remain authoritative; no direct DB/SQL or HTTP/TCP.
- No integration is active merely because this design is recorded. Complete project policy, negative tests and separate implementation gates first.
- WB1-M04 remains unchanged. Workbench MCP implementation needs M04 closeout and a separate mission.
- Arena remains the approved bounded ZIP producer. No workforce-model replacement is decided.
