# QUANTFORGE — AI Trading Company Research & Architecture

- Document ID: QF-AI-ORG-RESEARCH-001
- Version: 0.1.0
- Status: HISTORICAL RESEARCH RECORD / SUPERSEDED FOR ACTIVE ARCHITECTURE / NO IMPLEMENTATION AUTHORIZATION
- Date: 2026-11-21
- Branch: assistant/direct-development
- Owner: Project owner
- Technical research and architecture authority: delegated project technical lead
- Scope: archival research context only; no active runtime, multi-agent implementation or integration dependency

> **تذکر وضعیت — 2026-11-23:** این سند فقط برای حفظ تاریخچه پژوهش نگهداری می‌شود و معماری اجرایی فعال نیست. تصمیم‌های مربوط به استفاده از Hermes و ایجاد سازمان چندعاملی، پس از توقف کامل Hermes، superseded شده‌اند. هیچ‌یک از Hermes، OpenClaw، OpenBot، Paperclip یا Arena Agent در حال حاضر runtime یا dependency مصوب QUANTFORGE-CISD نیستند. جدول نقش‌های این سند فقط می‌تواند به‌عنوان ایده مسئولیت‌های سازمانی مطالعه شود؛ نقش‌های فعال پروژه در سند معماری جدید به‌صورت حوزه مسئولیت تعریف شده‌اند. مرجع فعلی: [QUANTFORGE-CISD Engineering Architecture & Roadmap](QUANTFORGE_CISD_ENGINEERING_ARCHITECTURE_AND_ROADMAP_FA.md).

## 1. Purpose and status

This document records an initial evidence-based research baseline for evolving QUANTFORGE from a trading-system project into a governed, local-first, multi-agent research and trading organization.

It is an architecture research note. It does not change CISD strategy semantics, authorize live trading, authorize broker connectivity, approve a new runtime, or authorize installation of third-party agent platforms.

External products and research are reference material, not project requirements. Every adoption requires a separate fit, security, resource, licensing and validation review.

## 2. Executive findings

1. Multi-agent trading research frameworks exist. TradingAgents models specialist financial roles; LiveTradeBench and Agent Market Arena focus on evaluating agents under live or evolving market conditions.
2. Agent workspaces and organization orchestrators are emerging as distinct product categories. OpenClaw is an agent runtime; OpenBot is a coworker workspace; Paperclip is an organization/orchestration layer.
3. Persistent memory and autonomous skill creation are available in projects such as Hermes Agent, but self-generated skills must be treated as untrusted candidate changes until tested and approved.
4. Evidence of multi-agent activity or a positive paper-account return is not proof of persistent, independently audited live profitability.
5. The highest-value initial self-improvement target is the surrounding system (data quality, evaluation, memory, skills, workflow and tooling), not uncontrolled online modification of model weights or production trading rules.
6. QUANTFORGE should preserve deterministic, versioned strategy semantics and risk authorization. LLM agents may research, propose, critique, implement in isolated branches and explain evidence; they must not bypass deterministic gates.

## 3. Reference landscape

### 3.1 Agent runtimes and personal execution agents

**OpenClaw**
- Open-source local/self-hostable personal agent runtime with messaging, browser, desktop, file and tool capabilities.
- Useful reference for persistent task execution and tool integration.
- Security review is mandatory: separate trust boundaries, isolate credentials, restrict tools, sandbox execution and audit actions.
- Not selected as QUANTFORGE's control plane.

**Hermes Agent**
- Provides persistent memory, procedural skills, scheduled routines, subagents and tool integrations.
- Useful reference for skill lifecycle, memory retrieval, scheduled work and isolated subagent tasks.
- Existing QUANTFORGE Local-First Hermes decisions remain authoritative. Do not add cloud model fallbacks or cloud providers to the project architecture.
- Any skill generated from experience is a candidate artifact and must pass review and tests before promotion.

### 3.2 Agent workspaces

**OpenBot (CopilotKit)**
- Self-hostable AI coworker workspace with agent computers, browser/files/tools, permission policies, approvals and audit records.
- MIT-licensed application template; some Intelligence services have separate licensing and deployment requirements.
- Supports local configurations, but a connected cloud model or external application still receives the data sent to it.
- Useful reference for human approval UX, per-agent tool permissions, auditability and workspace design.
- Not selected for installation or adoption.

### 3.3 Organization orchestration

**Paperclip**
- Open-source organization/orchestration layer for goals, org charts, agents, budgets, task assignment, approvals and activity history.
- Its own positioning distinguishes an agent runtime from the organization that coordinates agent employees.
- Its roadmap includes capabilities at different maturity states; features shown as planned must not be treated as implemented.
- Useful reference for agent accountability, budgets, job definitions and organization-level governance.
- Candidate for a later controlled proof of concept, not a current dependency.

### 3.4 Trading and evaluation research

**TradingAgents**
- Multi-agent financial research architecture with specialist analysts, researchers, trader/risk roles and portfolio-level coordination.
- Useful for role decomposition and structured hand-offs.
- Research framework results are not proof of live trading profitability.

**LiveTradeBench**
- Evaluates LLM trading agents with live market data and sequential portfolio decisions.
- Its reported 50-day evaluation of 21 models illustrates that general model benchmarks do not reliably predict trading outcomes.

**Agent Market Arena**
- Research direction for ongoing multi-market evaluation of trading agents, including differing risk styles and memory-based reasoning.

**Inside the Trading Loop**
- Reports a positive paper-account result over a specified 2026 period, alongside higher maximum drawdown than its benchmark.
- Treat as a paper-account research result, not independently audited live-capital evidence.

## 4. Proposed QUANTFORGE organization

The project owner is the founder and retains product, capital and release authority. The technical orchestrator coordinates work but has no independent authority to expose capital.

| Role | Primary responsibility | Authority boundary |
|---|---|---|
| Founder / Capital Owner | Mission, capital allocation, live release | Sole human authority for live capital and production release |
| Alice / Technical Orchestrator | Roadmap, delegation, integration, technical decisions | Cannot authorize live trading or override risk gates |
| Research Director | Research questions, evidence hierarchy, experiment backlog | Cannot promote a strategy without validation |
| Market Data & Quality Agent | Data lineage, feed checks, calendar, revisions, missing data | Cannot repair/backdate evidence silently |
| CISD Structure Specialist | RP-01…RP-07 contract interpretation and event research | Cannot alter accepted contracts without versioned decision |
| Strategy Hypothesis Agent | Generate falsifiable candidate rules and parameter hypotheses | Proposal only; no direct production edits |
| Quant Engineering Agent | Deterministic implementation, test fixtures, reproducible builds | Isolated branch; protected branch rules apply |
| Backtest & Statistics Agent | Costs, walk-forward, out-of-sample and robustness evaluation | Cannot access sealed holdout before authorized stage |
| Adversarial Reviewer | Counterexamples, leakage tests, failure-mode analysis | Independent challenge role; cannot self-certify implementation |
| Risk Officer Agent | Exposure, drawdown, correlation, kill-switch and eligibility checks | Independent veto; cannot be overruled by signal agents |
| Execution Operations Agent | Paper/shadow order lifecycle and execution reconciliation | No live credentials or live execution in research phases |
| Memory & Audit Librarian | Evidence registry, decisions, lessons, versions and traceability | Append-only records; no silent rewriting |

Agents must exchange typed, versioned artifacts and explicit hand-offs rather than relying on long unstructured group conversations. Disagreement is recorded as competing hypotheses with evidence, not resolved by majority voting.

## 5. Controlled self-improvement loop

The approved research direction is a gated loop:

1. **Observe:** ingest versioned market data, agent traces, validation results and execution outcomes.
2. **Diagnose:** identify a measurable failure, instability, cost or missed opportunity.
3. **Propose:** create one falsifiable hypothesis with expected benefit, risk and measurable success criteria.
4. **Specify:** translate the hypothesis into a versioned rule, experiment contract or tool/skill change.
5. **Implement:** make the candidate change on an isolated development branch.
6. **Verify:** schema, unit, semantic, deterministic replay and regression tests.
7. **Evaluate:** realistic spread, commission, slippage, latency, walk-forward splits, out-of-sample data and robustness checks.
8. **Red-team:** search for lookahead, leakage, overfitting, brittle regimes, data revisions and execution assumptions.
9. **Shadow:** observe live market data without submitting orders.
10. **Paper:** run simulated execution with realistic costs and reconciliation.
11. **Review:** compare the candidate against the frozen baseline and record a promotion/rejection decision.
12. **Promote:** only after all gates and required human approvals; preserve the prior version and a rollback path.

No candidate may tune itself against the final holdout. Repeated optimization against a validation set converts that set into training data; use new sealed periods or nested evaluation when needed.

## 6. What may and may not self-improve

### Allowed as candidate changes
- Retrieval quality and memory organization.
- Agent prompts, role instructions and structured output contracts.
- Skills and deterministic helper tools.
- Research prioritization and task scheduling.
- Test coverage, diagnostics and observability.
- Candidate strategy hypotheses and parameter ranges.
- Documentation, checklists and failure taxonomies.

### Prohibited without explicit review and promotion
- Editing accepted RP-01…RP-07 semantics in place.
- Changing risk limits or capital allocation.
- Disabling a failed test, data-quality rule or safety gate.
- Modifying protected branches or promoting code directly to production.
- Giving research agents broker credentials or unrestricted terminal access.
- Training on leaked future data or reusing sealed holdout outcomes.
- Self-approving a strategy, execution change or live deployment.

Model-weight fine-tuning is not the initial learning strategy. First establish high-quality records, deterministic replay, evaluations and skill/prompt versioning. Fine-tuning, if later justified, is a separate research workstream with dataset provenance and independent evaluation.

## 7. Trading research lifecycle and promotion gates

| Stage | Permitted behavior | Minimum evidence |
|---|---|---|
| G0 — Contract | Formalize rules and event semantics | Versioned specification, traceability and invariants |
| G1 — Deterministic reference | Replay and classify historical events | Unit tests, semantic tests, identity and replay determinism |
| G2 — Historical research | Test candidate setups and risk hypotheses | Cost-aware backtest, walk-forward and leakage checks |
| G3 — Sealed evaluation | Evaluate unseen periods | Frozen candidate, sealed data, reproducible report |
| G4 — Shadow | Process current market data without orders | Point-in-time integrity, latency and signal audit |
| G5 — Paper | Simulated orders and portfolio accounting | Broker/simulator reconciliation, realistic costs and risk limits |
| G6 — Controlled live proposal | Prepare a restricted deployment plan | Independent review, risk case, kill switch, rollback and explicit owner authorization |

Passing a stage does not automatically authorize the next stage. Live trading remains disabled unless the project owner explicitly authorizes it.

## 8. Checklist and operating cadence

Checklists are operational memory and control gates, not substitutes for competence or judgment. Their effectiveness depends on training, clear ownership, practical use and a culture that treats deviations seriously.

Required checklist families:

- **Research intake:** source quality, publication date, evidence type, reproducibility and relevance.
- **Data release:** instrument identity, source lineage, calendar, gaps, revisions, availability and timestamp integrity.
- **Strategy change:** hypothesis, baseline, exact diff, causal assumptions, test coverage and rollback.
- **Backtest release:** costs, spread, slippage, data leakage, walk-forward, out-of-sample and regime sensitivity.
- **Agent release:** role boundaries, tool permissions, prompt/skill version, resource budget, audit and failure behavior.
- **Paper session:** connection state, instrument settings, order reconciliation, exposure, drawdown and kill-switch readiness.
- **Incident response:** stop affected workflow, preserve logs, identify blast radius, revoke credentials if needed, reproduce and document root cause.
- **Weekly review:** strategy performance, data quality, false positives/negatives, agent reliability, cost, open risks and next experiments.

Every checklist item must have an owner, pass/fail/blocked state, evidence reference and exception procedure. A checked box without evidence is not proof of completion.

## 9. Metrics for the organization

### Trading system
- Net expectancy after all costs.
- Profit factor and return distribution.
- Maximum drawdown, tail loss and time under water.
- Risk-adjusted return, exposure and concentration.
- Slippage, spread sensitivity, latency and rejected orders.
- Out-of-sample stability and regime dependence.
- Signal frequency, missed setups and false positives.

### Agent organization
- Task completion rate and independently verified correctness.
- Unsupported-claim rate and reference accuracy.
- Regression rate after skill/prompt changes.
- Reproducibility of the same task and evidence set.
- Human override and escalation rate.
- Tool failure, timeout and recovery rate.
- Runtime, memory, CPU/GPU use and energy/resource cost.
- Cost per accepted research result.
- Security-policy violations and unapproved actions.

Agent activity, token volume, number of agents and number of trades are not success metrics by themselves.

## 10. Security and local-first requirements

- Keep the existing Local-First model/provider decision authoritative.
- Bind local services to loopback by default.
- Use per-agent identities, least-privilege tool permissions and separate workspaces.
- Keep broker secrets outside agent-readable project files.
- Research agents receive read-only market data and reports by default.
- Code-writing agents operate in isolated branches/worktrees and cannot access production credentials.
- Browser, shell, filesystem and messaging actions require explicit allowlists and audit records.
- Treat external pages, emails, skills and downloaded code as untrusted input; defend against prompt injection and malicious tool instructions.
- Use OS/container isolation for agents with execution capability.
- Log actor, tool, input reference, output, timestamp, policy decision and approval.
- Establish backups, credential rotation and incident-response procedures before expanding autonomy.

OpenClaw and similar runtimes demonstrate why tool power, persistent memory and external content require strict trust boundaries. No third-party runtime is exempt from this review.

## 11. Architecture selection — current recommendation

Do not install a multi-agent company platform yet.

Recommended sequence:

1. Finish RP-07 Phase 4F canonical identity verification.
2. Complete specialist cross-record semantic validation for RP-01…RP-06 and close remaining identity/replay gaps.
3. Establish reproducible research datasets, experiment records and the deterministic evaluation harness.
4. Build the first small Arena research team with isolated roles and typed artifacts.
5. Evaluate Paperclip as an organization control plane and OpenBot as an approval/audit workspace against actual requirements.
6. Reuse Hermes only where it fits the existing Local-First architecture; do not replace the current model-serving decision without evidence.
7. Add shadow and paper-trading evaluation only after deterministic strategy and risk gates are accepted.

The first Arena team should be small: Orchestrator, CISD Researcher, Quant Engineer, Backtest/Evaluation, Adversarial Reviewer and Risk Officer. Add agents only when measured workload or quality evidence justifies them.

## 12. Open research questions

- Can the current local hardware support the desired number of concurrent agents without degrading model quality or reliability?
- Which orchestration layer has the lowest operational complexity while preserving local-only execution?
- Should organization-level scheduling and budgeting be custom-built or delegated to a self-hosted platform?
- What minimum evidence is required before a strategy candidate is considered statistically credible?
- How should agent skill changes be tested against fixed benchmark tasks and regression suites?
- Which data sources provide sufficiently reliable point-in-time history for XAUUSD and the selected broker feed?
- How should research agents be isolated from execution and capital-management capabilities?

## 13. Evidence references

1. OpenClaw official introduction: https://openclaw.ai/blog/introducing-openclaw
2. OpenClaw security documentation: https://docs.openclaw.ai/security
3. OpenBot project: https://github.com/CopilotKit/OpenBot
4. Paperclip project: https://github.com/paperclipai/paperclip
5. Hermes Agent documentation: https://hermes-agent.nousresearch.com/docs
6. TradingAgents research: https://arxiv.org/abs/2412.20138
7. LiveTradeBench research: https://arxiv.org/abs/2511.03628
8. Agent Market Arena research: https://arxiv.org/abs/2510.11695
9. Agentic AI evaluation review: https://link.springer.com/article/10.1007/s10462-026-11571-0
10. Checklist implementation and human-factors study: https://pmc.ncbi.nlm.nih.gov/articles/PMC9246552/

## 14. Change control

This document is research context and a proposed organizational architecture. It does not supersede accepted CISD contracts, the technical authority policy, the Arena mission brief, product requirements or live-trading approval boundaries.

Any adoption decision must include:
- exact feature and version reviewed;
- local execution and licensing constraints;
- security and permission model;
- resource profile;
- integration impact;
- acceptance tests;
- rollback plan;
- status: PROPOSED, ACCEPTED, REJECTED or DEFERRED.

No external platform is an approved dependency until those conditions are met.


## 15. Long-term company vision — QUANTFORGE as a continuously improving research and trading company

**Status:** LONG-TERM VISION / ASPIRATIONAL TARGET. This section records the founder's intended destination; it is not a statement that the company has already been incorporated, staffed, launched or made profitable.

### 15.1 Target state

QUANTFORGE is intended to grow from a governed research and engineering project into an operating research-and-trading company in which:

- the company has a clear operating structure, documented responsibilities, accountable human leadership and appropriately governed specialist AI/automation roles;
- people and agents collaborate through explicit assignments, reproducible artifacts, review gates and auditable hand-offs rather than informal, untraceable activity;
- research teams develop, test, challenge, deploy only when authorized, monitor and continuously improve multiple strategy families;
- strategies are considered deployable only after evidence-based validation of data integrity, costs, execution assumptions, out-of-sample robustness and risk controls; profitability is a target to demonstrate, never a premise to assume;
- research, risk, engineering, data quality, execution operations and company management remain coordinated but retain independent responsibilities and veto boundaries;
- the founder retains company direction and capital/release authority; the technical orchestrator coordinates research and delivery but cannot independently authorize exposure of capital;
- every accepted strategy, tool, workflow and organizational process has version history, measurable outcomes, rollback or retirement criteria and an accountable owner.

### 15.2 Continuous professionalization principle

**At every step, QUANTFORGE must improve the quality with which it performs the next step.**

This principle applies to both the trading system and the company itself:
1. measure the quality and outcome of the current stage;
2. identify process, technical, research, risk or coordination weaknesses;
3. record evidence and a falsifiable improvement proposal;
4. implement the improvement under version control and explicit ownership;
5. verify that the improvement works and does not weaken existing safeguards;
6. carry the lesson into the next stage's operating standard.

Growth is therefore not measured by agent count, trade count, lines of code, activity volume or optimistic return claims. It is measured by independently verified correctness, reproducibility, risk-adjusted performance, operational reliability, decision quality, accountability and the ability to learn without corrupting historical evidence.

### 15.3 Staged realization

The target state is pursued progressively: (a) reliable research and engineering foundations; (b) a small, role-separated research team with governed collaboration; (c) reproducible historical, out-of-sample, shadow and paper evaluation; (d) controlled strategy promotion with independent risk review and explicit founder authorization; and (e) formal company operations, staffing/agent governance, management cadence and any required legal/administrative establishment.

No stage is presumed complete because it appears in this vision. Company launch, legal formation, team activation, strategy profitability and live trading each require their own evidence, approvals and operational readiness.

### 15.4 Management commitment

The founder and technical orchestrator are expected to continue managing the company's direction, priorities, quality and development as the organization matures. The management system itself must also be reviewed and improved at each stage. This is a durable strategic principle, not a promise of autonomous or unsupervised operation.
