# QUANTFORGE-CISD — Direct Development & Independent Validation Governance

**Status:** PROPOSED FOR PROJECT GOVERNANCE  
**Development branch:** assistant/direct-development  
**Parent branch:** arena/mission-1-foundation  
**Decision owner:** Project owner  
**Architecture and implementation lead:** ChatGPT  
**Independent review:** Separate review pass and, when useful, Arena Agent  
**Scope:** Project workflow and quality controls

## 1. Operating decision

The primary development workflow is direct, incremental development by ChatGPT in the QUANTFORGE-CISD GitHub repository.

Arena Agent is removed from the critical path for routine specification authoring and implementation. It may be used selectively as an independent reviewer, adversarial auditor, or bounded specialist—not as the default project builder.

This decision does not authorize merging to main, live trading, broker access, or deployment.

## 2. Responsibilities

### ChatGPT — Architecture and implementation lead
- Reconcile available project sources and preserve provenance.
- Maintain the master specification, decision register, requirements, schemas, and roadmap.
- Make and document technical recommendations where evidence is sufficient.
- Implement project files incrementally on a dedicated working branch.
- Create unit, integration, replay, and regression test assets where feasible.
- Inspect diffs and run available static/structural validation.
- Report limitations honestly, including tests that require the user's MT5 terminal, broker environment, or external data.
- Never claim a test or compilation succeeded unless its output was actually observed.

### Project owner
- Owns the product objective and final authority over material strategy changes, financial risk appetite, live deployment, and merging to main.
- Supplies missing primary source artifacts or environment-specific broker details when required.
- Explicitly authorizes any live-trading activation and other consequential account operations.

### Arena Agent — Optional independent reviewer
- May inspect a bounded commit, specification, schema set, or pull request.
- Must receive a precise review brief and immutable commit reference.
- Must report findings with file paths, line references, severity, and reproducible rationale.
- Has no authority to silently alter accepted strategy semantics or approve its own work.
- Is not required for routine development if direct repository work and available validation are sufficient.

## 3. Development and validation separation

Development and review are separate workflow stages even when ChatGPT performs both:
1. Author changes.
2. Inspect the complete diff.
3. Run available automated validation.
4. Perform a separate adversarial review pass.
5. Record unresolved risks and limitations.
6. Request independent review for high-impact changes where useful.
7. Keep main unchanged until explicit project-owner approval.

Self-review is not represented as independent third-party approval.

## 4. Repository workflow

- Use assistant/direct-development for direct project development.
- Preserve main as the protected release baseline.
- Keep commits small, coherent, and reviewable.
- Never overwrite an existing file without fetching its current content and blob SHA first.
- Never run concurrent writes to the same file.
- Use Pull Requests for proposed integration into main.
- Do not merge without explicit project-owner authorization.
- The existing arena/mission-1-foundation branch is retained as the historical handoff branch; it is not the active development branch.

## 5. Delivery sequence

### Phase A — Source recovery and specification consolidation
- Recover project-specific CISD source documents and registries.
- Distinguish primary source, approved decision, proposal, and conversation-derived context.
- Reconcile conflicts and create a versioned master specification.
- Do not invent missing details.

### Phase B — Contract and architecture foundation
- Finalize stable identifiers and common types.
- Define JSON Schemas for critical events and lifecycle contracts.
- Establish component boundaries, data flow, state transitions, and invariants.
- Validate schemas with an actual Draft 2020-12 validator when available.

### Phase C — Core EA implementation
- Implement the MQL5 EA in small modules.
- Keep detection, context, model evaluation, signal, risk, execution, persistence, and UI responsibilities separate.
- Build compileable increments rather than a large unverified code drop.
- Preserve RESEARCH and SIGNAL_ONLY modes before any trading mode.

### Phase D — Verification
- Run static checks and tests available in the current environment.
- Use independent reference calculations/oracles for critical financial and strategy logic.
- Use MT5 Strategy Tester, real terminal compilation, and broker/demo validation only when those environments are actually accessible.
- Record every test as PLANNED, EXECUTED, PASSED, FAILED, or BLOCKED with evidence.

### Phase E — Controlled release
- Review security, recovery, reconciliation, risk, execution, and operational gates.
- Submit a Pull Request.
- Keep live trading disabled until all required gates and explicit owner authorization are satisfied.

## 6. Environment and capability boundaries

Direct GitHub file operations do not imply access to:
- the user's local Windows filesystem;
- the user's installed MetaTrader 5 terminal;
- the broker's private execution environment;
- authenticated market-data subscriptions;
- a running MQL5 compiler or Strategy Tester unless a connected tool actually exposes it.

When a validation step requires one of these unavailable environments, create a reproducible test instruction or artifact for execution there and mark the result BLOCKED/NOT_EXECUTED until evidence is returned.

## 7. Quality gates

A change is not complete merely because a file was committed.

For each material change, record:
- source and rationale;
- affected requirements and decisions;
- changed files;
- static/schema/test validation performed;
- test evidence;
- known limitations;
- rollback considerations;
- review status.

Critical risk, order lifecycle, position reconciliation, and financial arithmetic changes require explicit tests and adversarial review before release.

## 8. Decision record

**Proposed decision:** Use ChatGPT as the primary direct development and repository-maintenance lead; use Arena Agent only as an optional independent reviewer or bounded specialist.

**Rationale:** Reduces handoff overhead, preserves continuity across the accumulated CISD design work, and enables incremental repository changes under a single coherent architecture process.

**Rejected alternative:** Making Arena Agent the default builder for all specifications and implementation. This adds a handoff layer and can introduce interpretation drift when the source material is distributed across prior project work.

**Safety constraint:** The development lead cannot self-authorize live deployment or merge protected release changes.