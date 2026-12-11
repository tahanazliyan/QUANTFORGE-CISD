# QUANTFORGE — OpenCode Engineering Efficiency & Session Continuity Backlog

- Record ID: QF-OPENCODE-EFFICIENCY-BACKLOG-001
- Created: 2026-12-11
- Status: **CAPTURED / RESEARCHED / PLANNER REVIEWED WITH BLOCKERS / NOT IMPLEMENTED / DEFERRED DURING WB1-M04**
- Current project: `tahanazliyan/QUANTFORGE-CISD`
- Current project branch at capture: `assistant/direct-development`
- Current repository HEAD at capture: `8b1b2e1862d4d6b330f264f936d31b98a26fc9c0`
- Current OpenCode task: WB1-M04 read-only planning with `qf-planner`

> This is a working backlog record only. It is not a Canonical QUANTFORGE policy, Mission, authorization, OpenCode config, plugin installation, Skill, MCP activation, or repository commit. The Planner report is now completed, exported and reviewed; efficiency work remains deferred while WB1-M04 planning/implementation gates are active. Do not install plugins or change OpenCode configuration under the active Mission.

## 1. Owner's objectives captured

1. Establish a repeatable, professional OpenCode operating procedure that minimizes unnecessary context and token consumption while preserving engineering accuracy.
2. Make prior session knowledge available to later sessions without repeatedly pasting long prompts or asking the agent to rediscover repository rules and architecture.
3. Evaluate repositories and techniques for persistent memory, checkpointing, context pruning, prompt caching, output compression, and task-specific context loading. Reuse designs or source code only after license, version, security, and Windows compatibility review.
4. Define a professional technical/engineering identity and disciplined operating standards for `qf-planner`, `qf-implementer`, and `qf-reviewer`.
5. Create a curated command-palette / slash-command reference and later define a small set of reusable QUANTFORGE commands.
6. Adopt a one-task-per-session lifecycle where appropriate: define one task, run the matching agent, collect its complete result, export the session, write a structured closeout/checkpoint, then open a fresh session for the next task.
7. Preserve session reports as Markdown, with a controlled workflow to merge reports from multiple sessions and optionally publish reviewed records to GitHub.
8. Keep full, potentially sensitive transcripts in a local archive by default. Publish only reviewed, sanitized engineering summaries to the public Canonical repository.

## 2. Current OpenCode screenshot observation

Owner-provided screenshot of the OpenCode TUI, captured while `qf-planner` was producing the WB1-M04 plan:

- Visible agent: `qf-planner`.
- Visible model: `DeepSeek V4.1 Flash Free`.
- Visible context gauge: approximately `23,003 tokens`, `12% used`.
- Visible compaction record: `108.5K in`, `2.1K out`.
- Visible work product: implementation plan, failure/recovery matrix, security/data-minimization review, and explicit statement that no implementation decisions were authorized.
- Session footer showed repository path on `assistant/direct-development`.

Interpretation caution: the `108.5K in / 2.1K out` line is an observed compaction event, not proof of 98% cost savings. Compaction input, summary output, retained recent messages, prompt-cache hits, and later requests must be measured separately. The `23,003 / 12%` gauge is a post-compaction context snapshot, not total historical token spend.

## 3. Native OpenCode features to use before third-party plugins

### Session lifecycle and export

- `/new`: start a separate task session.
- `/sessions`: list and resume prior sessions.
- `/compact`: request native compaction of the current session.
- `/export`: export the current conversation to Markdown and open it in the configured editor; save the result as a `.md` file.
- Default export shortcut: press `Ctrl+X`, release, then press `X` (default leader is `Ctrl+X`).
- `opencode session list --max-count 30 --format json`: list sessions with machine-readable metadata.
- `opencode session export <SESSION_ID> --sanitize`: export structured session data as sanitized JSON. Use as a secondary archival form, not as the human-readable Markdown report.

For a room that spans multiple OpenCode sessions, export each session separately, label each file with its session ID and sequence, then merge them in chronological order into a room-level Markdown report. Do not assume a new session automatically inherits the prior session's full context.

### Compaction settings to benchmark

Native compaction is enabled by default. Current docs describe a default recent-message retention near 15,000 tokens and a buffer of 15% (at least 16k); automatic compaction starts as the configured free buffer is reached. Compaction is lossy and does not guarantee exact preservation of old tool output. Test configuration changes against real M04 planning/review tasks before adopting them.

Potential native config dimensions to benchmark later:

- `compaction.auto`
- `compaction.keep.tokens`
- `compaction.buffer`
- `compaction.background`
- optional `agents.compaction.model` only if a suitable approved model is available and the cost/quality tradeoff is measured.

Do not change these values during the active `qf-planner` session.

## 4. Research candidates — evaluation only, no install authorized

### A. Dynamic Context Pruning (DCP)

Repository: https://github.com/gerardbalaoro/opencode-dcp

- Directly targets token/context reduction.
- Describes a `compress` tool to summarize closed/stale conversation spans, repeated-tool-call deduplication, and pruning of old failed tool inputs.
- Says it preserves the underlying session history and substitutes pruned content in requests sent to the model.
- Exposes `/dcp` and `/dcp-compress`.
- Repository declares AGPL-3.0-or-later.
- Its own README reports prompt-cache hit rates around 85% with DCP versus 90% without in its tests; this is project-reported, not an independent benchmark.
- Main tradeoff: pruning changes request prefixes and can reduce prompt-cache hits. Pruned context may no longer be verbatim in subsequent model requests, even if the stored session history remains.

Disposition: **HIGH-PRIORITY RESEARCH CANDIDATE / NOT APPROVED FOR INSTALLATION**. Audit exact source/version, plugin hooks, pruning rules, default permissions, protected files/tools, compaction interaction, licensing, Windows behavior and rollback before any pilot. No claim that it halves token consumption is verified.

### B. Manual fully-local Markdown memory

Repository: https://github.com/henokase/opencode-memory

- Manual capture through `/memory-create`; Markdown memory files; injects global/project memory into sessions.
- README claims no external services and no external dependencies; it uses OpenCode plugin/command APIs.
- Its README warns that injected memory content is treated as trusted system-level instruction and must not be filled with untrusted prompt-injection content.
- It does not provide semantic retrieval; it injects the selected memory content, so an oversized memory can itself increase every request's context.
- README describes project memory shards keyed to directory paths; moving/renaming the project can orphan the shard.
- GitHub metadata checked 2026-12-11: MIT license; repository's last push shown as 2026-09-10.

Disposition: **PROMISING DESIGN REFERENCE / NOT APPROVED FOR INSTALLATION**. Stronger fit than cloud/vector memory for local-first preference, but audit current API compatibility with OpenCode v2.5.1 and Windows path handling. Prefer first implementing a small native Markdown checkpoint protocol without a plugin.

### C. Three-level file-based memory

Repository: https://github.com/dot-opencode/memory

- Separates project, group, and workspace facts in Markdown.
- OpenCode V2 plugin injects indexes with a stated maximum of 25,600 characters and performs local memory backup.
- MIT licensed.
- Explicitly states Windows is unsupported because its project/group integration uses symlinks.
- Rust binary release assets are available for Linux/macOS, not Windows in the documented list; building yourself would be additional work.

Disposition: **DO NOT ADOPT ON THIS WINDOWS HOST**. Useful organizational model (project/group/workspace memory), but the README's explicit Windows limitation is disqualifying for direct use.

### D. Project checkpoints plugin

Repository: https://github.com/jadmadi/opencode-memory

- Uses `MEMORY.md`, `checkpoint.md`, and `notes.md` per OpenCode project.
- Injects a limited memory slice at session start and creates a checkpoint when conversation compacts.
- Default stated memory injection budget: 4,000 characters.
- Exposes `/remember`, `/memory`, `/checkpoint` and memory read/append/search tools.
- AGPL-3.0-only; README reports tests against an earlier OpenCode V2 version than the Owner's reported 2.5.1.

Disposition: **SECONDARY DESIGN REFERENCE / NOT APPROVED FOR INSTALLATION**. Review compaction hook behavior, token cost of checkpoint generation, plugin permission surface and current API compatibility.

### E. Large orchestration bundles (e.g. oh-my-openagent / oh-my-opencode families)

Research examples:

- https://github.com/sjawhar/oh-my-opencode
- https://github.com/happytalkman/oh-my-opencode

These projects demonstrate extensive multi-agent orchestration, hooks, built-in tools, session tools, MCP integrations, and model routing. They are useful as design references for role decomposition and reusable workflows, but they add a larger tool/instruction surface and are not automatically token-efficient or compatible with QUANTFORGE's restrictive M04 execution boundary.

Disposition: **DO NOT INSTALL FOR WB1-M04**. Use only as a source of ideas after checking license, code size, permissions, model assumptions, MCP behavior, context overhead and exact compatibility.

## 5. Proposed QUANTFORGE operating model — to design after Planner review

### Tier 0 — Stable identity and non-negotiable guardrails

A concise, stable agent identity should define:

- Principal-level software/quant engineering discipline.
- Evidence-first reporting; distinguish VERIFIED, OWNER-REPORTED, INCONCLUSIVE, UNVERIFIED, BLOCKED, PASS, FAIL, NOT EXECUTED.
- Mission/spec/allowlist supremacy; no scope expansion by inference.
- Security-first, fail-closed, least-privilege behavior.
- No fabricated tests, sources, commits, files, paths or approvals.
- Ask only for necessary missing details; otherwise stop explicitly when evidence is insufficient.
- Concise outputs; avoid dumping entire files or tool results when a narrow excerpt is sufficient.

Existing QF agent prompts must be inspected first. Do not create a competing persona or duplicate the current rules without a diff review.

### Tier 1 — Small persistent project index

A short entry point should hold only:

- Product/architecture identity and project root.
- Active branch and governance routing rule.
- Current active Mission and its canonical specification.
- Active restrictions and critical stop conditions.
- Links/paths to canonical docs, not copies of whole documents.
- Latest accepted checkpoint and next action.

Keep this index deliberately small. Do not inject all canonical docs into every session.

### Tier 2 — Mission-specific packet

Load only the minimum required material for the current task. For WB1-M04 this means the Mission Brief, Execution Addendum, Owner Approval Record, relevant System Architecture sections, and exact M03 source/tests needed to reason about interfaces. Read large files by relevant sections/ranges when possible.

### Tier 3 — Session closeout and durable checkpoint

At the end of each task session, generate a structured closeout containing:

1. Objective and requested mode (read-only plan / implement / review).
2. Session ID, model, agent and repository HEAD at session start/end.
3. Files read and files changed (explicitly state none for planning-only sessions).
4. Decisions and their authority/source.
5. Tests/commands actually executed with exact outcomes and exit codes.
6. Evidence hashes and report paths.
7. Open questions, risks, blockers and unverified claims.
8. Exact next action for the next session.
9. Token/context/compaction statistics if visible.

Keep durable facts in a concise checkpoint, not a full transcript replayed into every session. Store full transcripts locally for forensics; publish only a reviewed summary to the public repository.

### Tier 4 — Task-specific slash commands (candidate list)

No command is created in this record. Later candidates to design and validate:

- `/qf-start <task>` — load the short start packet and the task's canonical references; default read-only until mode is explicit.
- `/qf-plan <mission>` — plan-only output, traceability matrix, exact file allowlist and STOP conditions.
- `/qf-review` — adversarial review of a plan or proposed diff, read-only.
- `/qf-validate` — emit an operator validation protocol; must not run shell/tests if permissions prohibit it.
- `/qf-close` — structured closeout and next-session checkpoint.
- `/qf-context` — explain which files/instructions are currently relevant and why, to support prompt-size audits.

Keep native `/export`, `/compact`, `/new`, `/sessions`, `/agents`, `/models`, `/details`, `/help` in the reference list; do not override built-in command names.

## 6. Token-efficiency benchmark design

Do not accept marketing claims such as “cuts token use by 50%” without a reproducible test on this repository and model route.

Use the same bounded task in baseline and candidate runs, with identical prompt, model, repository HEAD, agent, allowed files and output format. Record:

- Input tokens, output tokens, cache-read/cache-write tokens if provider reports them.
- Context gauge before/after compaction.
- Number/size of tool outputs and files loaded.
- Number of compactions and compaction input/output.
- Time to complete, factual accuracy, missed constraints, and review corrections.
- Total cost/credits if exposed by the provider.

Compare native compaction only, concise task-packet protocol, and candidate DCP only after separate permission/security review. Measure both raw and cache-adjusted input use. Any aggressive pruning must be checked for loss of critical Mission constraints, tool outputs, AC traceability or exact evidence.

## 7. Session export and Markdown archival procedure

For each OpenCode session:

1. Wait until the current agent has completed its report. Do not invoke export in the middle of generation.
2. In the TUI, run `/export` (default shortcut: press `Ctrl+X`, release, then `X`). OpenCode exports the current conversation to Markdown and opens it in the configured editor. Save As a uniquely named `.md` file.
3. Repeat for every session that belongs to the same engineering task/room. Use ordered filenames such as `01-planner-session.md`, `02-review-session.md`.
4. Optional structured backup: `opencode session list --max-count 30 --format json`, then `opencode session export <SESSION_ID> --sanitize` for each relevant session. Keep JSON backups private.
5. Merge the Markdown files in chronological order to create a room-level report. Do not overwrite or delete the individual session exports.
6. Store full exports under a local archive outside the Git working tree by default.
7. Before public GitHub publication, review every transcript for secrets, provider/account data, local paths, private user data, unrelated source content and prompt-injection text. Prefer publishing a sanitized engineering closeout, not the unfiltered raw transcript.

The operator helper `QF-OPENCODE-SESSION-PUBLISH.ps1` is now prepared (NOT EXECUTED). It verifies the exact branch and live remote SHA, accepts only the expected four local OpenCode policy files plus the named session export, checks UTF-8 and high-confidence credential markers, stages exactly the session archive and this backlog, requires the explicit `PUBLISH-PUBLIC-TRANSCRIPT` confirmation, creates one commit, pushes normally (no force), verifies remote read-back, and records the result/log/SHAs. It must not bypass QF-GOV-002 or publish if a credential marker is detected.

## 8. Deferred execution order

1. Finish current `qf-planner` run; do not change its current session/config/plugins/commands while it is generating.
2. Export this Planner session to Markdown and preserve its session ID and exact parent HEAD.
3. Alice independently reviews the plan against all 22 WB1-M04 ACs and the immutable 26-path allowlist.
4. Only then activate the next authorized M04 step. Baseline v2 must be rerun at the exact live HEAD before the first source edit, as recorded in the latest Handoff.
5. After M04's immediate planning/implementation gate is stable, design the OpenCode context-efficiency workflow as a separate, bounded task.
6. Audit QF current global/project config and existing qf agents before proposing new AGENTS.md instructions, Skills or commands.
7. Prototype a native Markdown checkpoint / slash-command workflow first; benchmark it against the current approach.
8. Audit DCP and memory-plugin candidates in isolated review workspaces; pin versions and inspect source before any installation.
9. Create a session-export/merge/hash/sanitized-publication PowerShell operator workflow only after the archive format is verified on actual v2.5.1 exports.
10. Do not broaden OpenCode permissions, enable shell, install plugins, activate MCP, or let OpenCode perform Git writes under this backlog.

## 9. Current disposition

- Owner requirements: **CAPTURED**.
- Screenshot: **INSPECTED**; no image edit or third-party upload requested/performed.
- Current qf-planner session: **EXPORTED by Owner to Markdown; Planner result NOT YET INDEPENDENTLY REVIEWED by Alice at capture time**.
- Web research: **INITIAL SURVEY COMPLETE**; exact plugin compatibility/security still requires code review.
- Session export mechanism: **DOCUMENTED; NOT YET TESTED ON THE OWNER'S CURRENT SESSION**.
- Plugin installations / config modifications / command creation: **NOT EXECUTED**.
- GitHub publication of this backlog: **NOT EXECUTED**.

## 10. References checked on 2026-12-11

Official OpenCode documentation:

- CLI commands, including session listing, JSON export and sanitized export: https://opencode.ai/docs/cli/commands/
- TUI sessions and `/new` / `/sessions`: https://opencode.ai/docs/cli/tui
- Keybindings, including `session.export` = `<leader>x` and the default leader `Ctrl+X`: https://opencode.ai/docs/cli/keybinds/
- Compaction behavior and configuration: https://opencode.ai/docs/compaction/
- Persistent project instructions (`AGENTS.md`): https://opencode.ai/docs/instructions
- Agent definitions and permissions: https://opencode.ai/docs/agents
- Reusable Skills: https://opencode.ai/docs/skills
- Custom slash commands: https://opencode.ai/docs/commands

Community repositories reviewed:

- DCP: https://github.com/gerardbalaoro/opencode-dcp
- Local Markdown memory: https://github.com/henokase/opencode-memory
- Three-level agent memory (Windows unsupported): https://github.com/dot-opencode/memory
- Session checkpoint memory: https://github.com/jadmadi/opencode-memory
- Large orchestration bundle reference: https://github.com/sjawhar/oh-my-opencode

Research status is a dated snapshot. Re-check repository activity, license, releases, compatibility and source code before adopting any community project.

## 11. Research addendum — stronger token-optimization candidate identified

### Sleev — leading candidate for a controlled benchmark, not an automatic adoption

- Product: https://sleev.ai/
- Documentation: https://sleev.ai/docs/what-is-sleev
- Performance report: https://sleev.ai/performance
- Privacy: https://sleev.ai/privacy
- OpenCode provider matrix: https://sleev.ai/docs/config/providers
- Install / product terms: https://sleev.ai/docs/quickstart/install and https://sleev.ai/terms

Findings checked on 2026-12-11:

- Sleev is a **proprietary** local gateway (the installer documentation explicitly says proprietary software; public source code was not located). It sits between OpenCode and the configured model provider. A local gateway does not mean local model inference.
- The vendor says prompts, code, session history, tool input/output, and provider credentials remain on the device and are not sent to Sleev servers; it does collect account/operational/usage information. This is a vendor privacy-policy claim, not an independent security audit. The configured upstream model provider still receives requests and applies its own data terms.
- Account-free mode is documented with 500 free Premium requests/month; a free account is documented with 2,000. Only requests to models on the Premium list where Sleev saves tokens count toward this quota; other/free models are documented as free to optimize. Plans and eligible models can change.
- Sleev's own DeepSWE 1.1 performance report uses 113 real-repository tasks and four runs for the key Sleev/baseline conditions. It reports:
  - One task per fresh session: mean input tokens 4,380,061 baseline vs 3,253,863 with Sleev (about 25.7% fewer); solve rate 57.5% vs 59.1%.
  - Six tasks chained in one context: mean input tokens 18,566,080 baseline vs 3,491,998 with Sleev (about 81.2% fewer); cost per task $18.08 vs $3.99 (about 77.9% lower); solve rate 61.1% vs 61.9%.
  - The batched results are the strongest match to the long-session/context-bloat problem, but the vendor notes that the batched GPT model/reasoning setup differs from the one-task standard setup. These are vendor-run benchmark results, not an independent reproduction and not a promise for DeepSeek V4.1 Flash Free or this QUANTFORGE workload.
- Sleev says optimization decides whether token savings outweigh provider-cache update costs; its optimization pipeline can make additional provider requests. It therefore must be measured on the actual provider/model route and must not be assumed to lower cost on every task.
- OpenCode's documented built-in provider list for Sleev includes OpenCode Zen and OpenCode Go, along with several other providers. The Owner's currently reported `DeepSeek V4.1 Flash Free` route through OpenCode Console is not established by the reviewed provider list. Do not assume it will work without a tested custom endpoint/auth path.

Disposition: **BEST CANDIDATE FOR A FUTURE, ISOLATED BENCHMARK / NOT APPROVED FOR INSTALLATION OR USE**. Before any pilot, verify (1) exact OpenCode 2.5.1 compatibility, (2) support for the exact DeepSeek V4.1 Flash Free route and its authentication, (3) account-free/quota and proprietary license terms, (4) privacy/telemetry behavior, (5) provider cost including any optimization requests, (6) exact reversible deconfiguration. Do not run its installer or change OpenCode provider configuration during WB1-M04 planning/implementation.

### DCP upstream correction

- Primary upstream is `https://github.com/Tarquinen/opencode-dynamic-context-pruning` (not only the previously listed fork). GitHub metadata checked 2026-12-11: AGPL-3.0, approximately 4.6k stars, 291 forks, latest push 2026-12-03.
- Upstream README now says DCP development has slowed because most new context-management work moved to Sleev. DCP remains available, but new work lands in Sleev first.
- DCP's upstream behavior remains relevant for study: selective compression of stale message ranges, deduplication of repeated tool calls, purge of old failed tool inputs, protected tools/files, and `/dcp` / `/dcp-compress`. It changes the request context sent to the model while retaining original session history.
- DCP carries AGPL-3.0-or-later; its cache trade-off and pruning-safety configuration still require independent review.

### Decision update

The request for “roughly half the token usage” now has a credible technique/product to benchmark: context-aware pruning/compression of long sessions can report >50% input-token reduction in specific long-horizon benchmark conditions. No universal 50% guarantee has been found. For the QUANTFORGE setup, the correct order remains: native session/checkpoint discipline first; controlled benchmark second; only then evaluate proprietary Sleev or the open-source DCP plugin. The current M04 `qf-planner` run remains untouched.

## 12. TUI command-palette reference and command-authoring guardrail

The active OpenCode TUI supports `/` autocomplete and `Ctrl+P` for the action/command palette. The default leader is `Ctrl+X`; press it, release it, then press the second key.

Core commands/actions to include in a future curated QF reference (confirm against the current installed version before relying on any shortcut):

| Action | Command / shortcut | Intended use |
|---|---|---|
| Help | `/help` | Discover available commands in the running build |
| Command palette | `Ctrl+P` | Search all currently available actions |
| New session | `/new` or `Ctrl+X`, then `N` | Start the next bounded task |
| Sessions | `/sessions` or `Ctrl+X`, then `L` | Resume a prior task session |
| Compact | `/compact` or `Ctrl+X`, then `C` | Summarize older context when appropriate |
| Export current session | `/export` or `Ctrl+X`, then `X` | Produce a Markdown conversation export in the configured editor |
| Select agent | `/agents` or `Ctrl+X`, then `A` | Choose qf-planner / qf-implementer / qf-reviewer |
| Select model | `/models` or `Ctrl+X`, then `M` | Inspect/select the model for the session |
| Details | `/details` | Toggle tool-execution detail visibility |
| Prompt editor | `/editor` or `Ctrl+X`, then `E` | Compose a large prompt externally |
| Undo / redo | `/undo`, `/redo` | Revert/restore a previous interaction; note that these may revert file operations too |

**Security guardrail for custom slash commands:** OpenCode's command system supports shell blocks (`!` followed by a shell command) inside command templates, and its documentation warns that these execute outside the agent tool-permission flow. Therefore QF custom commands must contain no shell blocks, no implicit file writes, no Git commands, and no embedded execution. They should be prompt templates only, subject to the same agent role and permissions as the current session.

Screenshot archive copied from the user's upload: `QF-OPENCODE-SCREENSHOT-2026-12-11.png` (1920×1160 PNG). The image file is kept separately next to this Markdown backlog when downloaded.

## 13. Owner-directed initial publication and actual Export settings — 2026-12-11

The Owner has now explicitly requested that the current exported OpenCode session Markdown and this backlog be stored in the PUBLIC Canonical repository so Alice can review the Planner result from GitHub. This is a one-off publication direction for the named report and backlog; it is not blanket permission to publish every future raw transcript automatically.

The Owner's actual TUI export screenshots show:

- Format: `markdown`.
- Location: `project`.
- Thinking: `exclude`.
- Tools: `exclude`.
- The user selected `save to file` and OpenCode created `session-5858aa06-0169-49d5-9103-44b83cc28a00.md` at the repository root.

Interpretation: the export is useful for reviewing the visible conversation and final Planner response, but it does not preserve the hidden Thinking content or full tool-call/tool-output trace. Do not describe it as a complete execution audit log. If a later decision requires tool-by-tool provenance, export a separate copy with Tools included (and still exclude hidden Thinking unless there is a specific, justified need).

Publication guardrail: the repository is PUBLIC and the committed report is publicly accessible regardless of whether a human is expected to inspect it. The Owner has explicitly requested this named publication. The publication script must still stop on high-confidence credential/secret patterns (private keys, API keys, GitHub tokens, bearer tokens, AWS keys, etc.); detected credentials must be removed or rotated before publication. Host paths and environment details are not automatically stripped in this one-off report because the Owner explicitly requested the complete session export, but the log must disclose that they may be present. Future reports require their own explicit publication decision.

Initial destination proposal:

- Session export: `docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-11/session-5858aa06-0169-49d5-9103-44b83cc28a00.md`.
- This backlog: `docs/00_CONTROL_CENTER/QF-OPENCODE-ENGINEERING-EFFICIENCY-BACKLOG.md`.

The raw local export remains the source of truth for forensic archive; the Canonical copy is a published reference. Its SHA-256 must be recorded after upload and verified by remote read-back.

## 14. Immediate implementation order for context/token efficiency

The first improvement should not be a third-party plugin. Implement and measure a small native workflow first:

1. Short `QF-START` task packet: active Mission, current HEAD, exact role/mode, links to canonical references, allowed paths and stop conditions. It contains references, not duplicate document text.
2. Short `QF-CLOSE` checkpoint: task result, files read/changed, decisions and their sources, exact tests/exit codes, risks, unresolved items, evidence hashes, next action, and visible context/compaction figures.
3. One task per Session when a task reaches a stable deliverable. Export Markdown, produce the closeout/checkpoint, then open a fresh Session that loads only the start packet and task-specific references.
4. Use the existing native compaction before the limit only when it is useful; do not lower `keep.tokens` aggressively until tests prove the summary preserves all Mission constraints. Current OpenCode docs list `compaction.auto=true`, `keep.tokens=15000`, and `buffer=15%` (at least 16k) as defaults. Compaction is lossy and a pre-written background summary can consume tokens even when unused.
5. Measure a repeatable, identical task before and after each change. Capture input/output/cache tokens, compaction input/output, files read, tool-output sizes, elapsed time, cost/credits if exposed, correctness, missed constraints and review corrections. No “50% reduction” claim without same-task measurement on the actual model/provider route.
6. After the native workflow baseline, pilot DCP in an isolated configuration/workspace with a pinned release and fully reversible uninstall. DCP v3.2.2 (latest release observed 2026-12-11) includes OpenCode V2 support from v3.2.0; however, exact compatibility with the Owner's OpenCode v2.5.1 + DeepSeek V4.1 Flash Free Console route remains UNVERIFIED. AGPL-3.0-or-later and prompt-cache trade-offs require review.
7. Evaluate Sleev separately. It is a proprietary local gateway with a Windows PowerShell installer. Its privacy policy claims that prompts, code, transcripts, tool content and provider keys stay local, while usage/account/operational metadata are collected. Its published token-saving numbers are vendor-run and use other model/task conditions; exact route compatibility and cost savings for this QUANTFORGE model are UNVERIFIED.
8. Do not install either DCP or Sleev, alter OpenCode provider routing, or change permissions while WB1-M04 planning/implementation gates are active. First Alice reviews the exported Planner result and the current M04 execution state; context-efficiency work then proceeds as a separately tracked bounded change.

## 15. Current status update — 2026-12-11

- Safe local fast-forward to commit `8b1b2e1862d4d6b330f264f936d31b98a26fc9c0`: OWNER-REPORTED PASS, exit 0; exact remote/local HEAD matched; four expected local OpenCode configuration files were preserved.
- Session archive and backlog are now publicly published and remotely read back in commit `3eeb4d780ff8a4525a6974151d5a27607c04bfcd`; exact paths and hashes are recorded in §16.
- Owner-run publication script v2 completed with PASS; exact two-file commit and remote read-back verified. See §16.
- Planner result: **REVIEWED WITH BLOCKERS / NOT APPROVED FOR IMPLEMENTATION** by Alice. qf-implementer remains disabled pending plan corrections and a new independent review.
- DCP/Sleev: RESEARCHED / NOT INSTALLED. The native Session Start/Close checkpoint workflow and measurable token benchmark remain deferred until WB1-M04 reaches a stable implementation/closeout boundary.


## 16. Published Planner session and Alice's independent technical review — 2026-12-11

### 16.1 Publication evidence

- Owner-run publication result: **PASS**, exit code 0.
- Commit: `3eeb4d780ff8a4525a6974151d5a27607c04bfcd`; parent `8b1b2e1862d4d6b330f264f936d31b98a26fc9c0`; exactly two Markdown files; push and remote ref read-back verified.
- Session archive: `docs/00_CONTROL_CENTER/SESSION_ARCHIVE/2026-12-11/session-5858aa06-0169-49d5-9103-44b83cc28a00.md`; raw source SHA-256 `175d180f828602546f2e4911f8a67ed773b519f7e3e2a20455f85ac5e2b786d7`; normalized archive SHA-256 `51990e45cb8587f0ec19e17d5f78725cd59a1954bd7593c6c97246b0d3494f36`; 11,213 lines.
- Backlog archive SHA-256: `8623c1b97888909398b950986d64f3daeeef5467cb6110755ca2dca5aa4ee5fd`.
- Export was Markdown/project with Thinking and Tools excluded. It provides visible messages and the final Planner deliverable, not the complete tool-call audit trace.
- Exact-SHA Repository Quality Push Run `48740114613` and PR Check Run `48740123527` were SUCCESS.

### 16.2 Planner result assessment

The final plan provides all requested sections: architecture-aligned sequence; 22-row AC-to-file-to-test matrix; exact 26-path per-file plan; SQLite schema/migration/transaction proposal; failure/recovery table; security/data-minimization review; risks, ambiguities and STOP conditions. It remains READ-ONLY and makes no AC acceptance claim.

Alice's disposition is **CONDITIONAL / NOT APPROVED FOR IMPLEMENTATION**. Required corrections:

1. **DDL constant-validator blocker:** the proposed character allowlist `[a-z0-9._]` rejects uppercase `JobState` values such as `PREPARED` and `RUNNING`; allow uppercase ASCII too, still reject unsafe SQL characters, and test every constant.
2. **Frozen schema v1 alignment:** verify each SQL state-shape CHECK and the `error_detail <=128` bound against all current M03 `JobRun` construction/transition paths. Never silently truncate; resolve before applying the first migration.
3. **PREPARED write failure semantics:** when PREPARED+audit cannot commit, no worker has started. Do not label the attempt INDETERMINATE. Use a truthful blocked/not-started outcome (explicitly NOT SAVED if represented transiently) or safe start error; never launch a worker or fall back to memory-only execution.
4. **Storage/M02 vocabulary:** prefer storage-specific `AVAILABLE / DEGRADED / UNAVAILABLE` labels, not `Storage: HEALTHY`, to make AC-022 separation unambiguous. Do not change M02 health semantics.
5. **Diagnostics codec boundary:** `diagnostics.py` imports PySide6; review the planned serializer's dependency direction so SQLite infrastructure does not improperly pull UI/Qt concerns into persistence.
6. Add direct schema round-trip/negative tests for every current M03 JobState shape and fixed SQL enum list. Preserve the unallowlisted `test_job_center_page.py` expectations unchanged in memory-only mode.

### 16.3 Alice's bounded interpretations

- Startup storage failure: safe generic message, non-zero exit, no main window; injectable error reporter only for tests.
- Corrupt settings JSON: fail closed; defaults only for missing keys.
- BLOCKED records: persist the blocked records created by current M03 controller flows whenever storage is healthy, with fixed reason codes.
- Persistence labels: SAVED only after a successful commit or hydration; NOT SAVED on failure.
- UI text: preserve exact memory-only constants; use separate text in persistent mode.
- Close-time failure: warn and allow close; append `application.closed` only while the storage gate permits writes.

The PREPARED-failure handling and DDL/schema blockers must be reflected in the plan before implementation.

### 16.4 Current work disposition

- M04 source implementation: **NOT STARTED**.
- M04 AC-001 through AC-022: **NOT EXECUTED / NOT ACCEPTED**.
- qf-implementer: **NOT ENABLED FOR THIS PLAN**.
- Previous baseline 224/224 remains verified at source parent SHA `751da2128562deb71ef1aab3e3cb66a9d0dc896b`; rerun on the exact live HEAD before first source edit.
- DCP/Sleev, memory plugins, new Skills/MCP and OpenCode config changes remain NOT INSTALLED / NOT APPROVED while WB1-M04 is active.

