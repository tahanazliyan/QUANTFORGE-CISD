> CURRENT WORKFLOW NOTICE (2026-11-28): This governance document is updated for QUANTFORGE Workbench and Arena Workspace ZIP exchange. Any older Arena personal-fork, GitHub Agent identity, or cross-fork PR instruction in this document is superseded by §16 and the Arena Offline Workspace & Artifact Exchange Protocol. This document does not authorize direct pushes or unreviewed promotion.

# QUANTFORGE-CISD — Direct Development & Independent Validation Governance

**Status:** ACTIVE PROJECT GOVERNANCE  
**Development branch:** assistant/direct-development  
**Repository default branch:** main (not the routine PR target)  
**Technical decision authority:** Alice (CTO / Chief Architect, delegated by the project owner)  
**Product, capital and release authority:** Project owner  
**Architecture and technical review lead:** Alice; Arena Workspace is a ZIP-producing engineering/research producer  
**Independent review:** Alice reviews Arena ZIP-derived PRs; Arena does not review or approve its own work  
**Scope:** Project workflow and quality controls

## 1. Operating decision

The primary development workflow is Workbench-controlled local engineering and Git delivery. Alice owns architecture and independent technical review; Arena Workspace produces scoped ZIP packages; Taha authorizes package staging and retains owner-reserved decisions.

**Superseded on 2026-11-24:** the former reviewer-only/optional Arena operating model is replaced by the approved AI workforce model below. Arena Workspace now produces bounded engineering and research packages as ZIP artifacts; it remains non-authoritative for architecture approval, self-review, canonical promotion and release.

This decision does not authorize merge to main, live trading, broker access, or deployment.

## 2. Responsibilities

### Alice — CTO / Chief Architect / Technical Authority
- Reconcile available project sources and preserve provenance.
- Maintain the master specification, decision register, requirements, schemas, and roadmap.
- Research, select, decide and document technical and strategy-design baselines under the delegated authority policy; defer only when evidence or prerequisites are genuinely insufficient.
- Implement project files incrementally on a dedicated working branch.
- Create unit, integration, replay, and regression test assets where feasible.
- Inspect diffs and run available static/structural validation.
- Report limitations honestly, including tests that require the user's MT5 terminal, broker environment, or external data.
- Never claim a test or compilation succeeded unless its output was actually observed.

### Project owner
- Owns product objectives, financial risk appetite, capital allocation, live deployment authorization, and release/merge-to-main authority. Routine technical PR lifecycle management on approved development/integration branches is delegated to Alice under QF-GOV-001.
- Supplies missing primary source artifacts or environment-specific broker details when required.
- Explicitly authorizes any live-trading activation and other consequential account operations.

### Arena Workspace — AI Engineering & Research Employee

Arena is an execution employee for bounded research and engineering missions, not a formally independent reviewer. Arena may implement code, tests, tools and documentation under a written mission brief. Alice reviews its deliverables; Arena must not approve its own work. The connected GitHub identity and permission model must be verified independently; the M-0001 audit observed the owner's admin identity and did not establish a separate least-privilege identity.
- Receives a written mission brief with exact scope, input allowlist, acceptance criteria, test/evidence requirements and stop conditions.
- May research, implement, test, document and prepare PRs for bounded work packages.
- Must report findings with file paths, line references, severity, and reproducible rationale.
- Has no authority to silently alter accepted strategy semantics, approve its own work, merge to protected release branches or authorize live operations.
- Alice performs technical review; this self-review is not represented as independent third-party approval.

## 3. Development and validation separation

Development and review are separate workflow stages even when Alice performs both:
1. Author changes.
2. Inspect the complete diff.
3. Run available automated validation.
4. Perform a separate adversarial review pass.
5. Record unresolved risks and limitations.
6. Request independent review for high-impact changes where useful.
7. Keep main unchanged until explicit project-owner release authorization; technical decisions on the development branch are governed by the delegated authority policy.

Self-review is not represented as independent third-party approval.

## 4. Repository workflow

- Use assistant/direct-development for direct project development.
- Preserve main as the protected release baseline.
- Group related changes into one coherent commit at the next local-validation checkpoint; avoid micro-commits while a bounded package is still being developed. Do not combine unrelated workstreams.
- Never overwrite an existing file without fetching its current content and blob SHA first.
- Never run concurrent writes to the same file.
- Use feature branches and Pull Requests for bounded technical changes to approved integration branches.
- Alice may merge eligible technical PRs after independent review within delegated scope, without a routine owner click.
- Merge to main, production release and deployment remain owner-controlled unless separately and explicitly delegated.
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

**Historical proposal — SUPERSEDED 2026-11-24:** Use Alice as primary development lead and Arena only as optional reviewer/specialist. The approved current model is the three-role AI workforce in §11, with Arena as bounded execution employee and Alice as architecture owner/reviewer.

**Rationale:** Reduces handoff overhead, preserves continuity across the accumulated CISD design work, and enables incremental repository changes under a single coherent architecture process.

**Current control:** Arena may execute substantial bounded engineering/research missions under a written brief; Alice independently reviews its output. Arena may not approve itself or promote directly to canonical.

**Safety constraint:** Alice's delegated technical merge authority applies only within approved scope and existing GitHub controls; it never authorizes live deployment, capital exposure, broker access, or merge to main.

## 9. Delegated technical decision authority

The project owner has delegated technical and strategy-design decision authority and eligible technical PR lifecycle management to Alice/Alice. Alice is responsible for researching, selecting, documenting and maintaining the best-supported CISD semantics and technical architecture without requiring the owner to adjudicate specialist details.

This delegation supersedes earlier wording requiring owner approval for every routine technical decision. It does not authorize live trading, capital exposure, production release, or merge to main.

The controlling policy is:
- `docs/00_CONTROL_CENTER/TECHNICAL_DECISION_AUTHORITY_AND_EVIDENCE_GOVERNANCE.md`

Decision statuses must distinguish DECIDED, SPECIFIED, IMPLEMENTED, VALIDATED, EMPIRICALLY_SUPPORTED, RELEASE_ELIGIBLE, OWNER_AUTHORIZED, DEFERRED and SUPERSEDED. A decision is not considered tested merely because it was documented or committed.


## 10. Durable session handoff and repository state

The repository, not conversational memory or a chat summary, is the durable source of truth for project decisions, implementation status and validation evidence.

At the end of each substantial development session, update the affected project documents and record a handoff containing:

- active branch and exact HEAD commit;
- working-tree state and changed paths;
- decisions made, with rationale and affected contracts;
- implementation status separately from validation status;
- exact validation command, environment, execution time, exit code, test counts and final marker when executed;
- tests not run, unresolved evidence gaps, blockers and explicit scope limitations;
- the next concrete action and its prerequisites.

At the start of a later session, inspect the current repository state and the latest verified report before continuing. Do not infer that a previously planned action completed, and do not ask the owner to repeat information already present in current project records.

Use the project's status vocabulary consistently. A file committed to GitHub is IMPLEMENTED/AUTHORED only; it becomes VALIDATED only after the required test output has been observed and reviewed. A local validation report must identify the exact commit it tested.


## 11. Aggregated change packages and local-validation checkpoints

The active delivery unit is a bounded validation package, not an individual file edit.

1. Define one package with a clear scope, affected requirements/invariants, acceptance criteria and validation command.
2. Accumulate related implementation, tests and documentation changes on assistant/direct-development until the package reaches a reviewable local-validation checkpoint.
3. Before committing, inspect the full diff, file inventory, test coverage, unresolved findings and scope limitations.
4. Create one coherent aggregate commit whose parent is the exact branch HEAD inspected for the package.
5. Update the branch with an expected-SHA check and a normal fast-forward update. Never force-push or rewrite branch history.
6. The local PowerShell sync must confirm the expected branch, exact resulting HEAD and clean working tree before tests begin.
7. Execute the dedicated validation runner once for the checkpoint. Preserve its complete report and final marker.
8. The report must identify the exact tested commit, host/runtime versions, commands, exit codes, test counts, scope and limitations.
9. A failed checkpoint returns the package to implementation; do not mark it VALIDATED. Accumulate corrective changes into the next coherent checkpoint.
10. Avoid re-running unrelated historical gates unless a dependency changed, a regression risk exists, or a specific audit requires it.

The active RP-01 Increment 2 checkpoint combines the 27-test Source/Swing suite and the 14-test Evidence Integrity suite. The expected total is 41 tests; the runner verifies the observed count, not merely the process exit code.

## 12. Retired Hermes workflow

Hermes has been discontinued and is outside the active QUANTFORGE-CISD scope.

- No Hermes control documents are maintained or synchronized for this repository.
- No validation runner may update files under a Hermes directory.
- Historical Phase 5B4/5B5 reports that mention a past Hermes update are retained only as historical execution facts.
- Hermes-related helper scripts are retired and must not be recreated as project dependencies.
- Durable handoff, decisions, roadmap and validation state belong in this repository.
- General lessons about traceability, evidence provenance, checklists, versioning and controlled change remain applicable only where represented by active governance documents.


## 13. Chat-room continuity, project knowledge index and deduplication

Alice conversation rooms are temporary workspaces, not independent sources of truth. Moving to a new room must not reset project decisions, repeat completed research, or create parallel copies of specifications.

The following repository records form the continuity layer:

- `docs/00_CONTROL_CENTER/QUANTFORGE_CISD_PROJECT_KNOWLEDGE_INDEX_FA.md`: canonical document map, authority rules, classification and deduplication policy.
- `docs/00_CONTROL_CENTER/QUANTFORGE_CISD_CURRENT_SESSION_HANDOFF_FA.md`: the single rolling operational handoff. Update it before a planned room transition and after material progress.
- `docs/00_CONTROL_CENTER/QUANTFORGE_CISD_SESSION_HANDOFF_LOG_FA.md`: append-only, concise index of room transitions and handoff revisions. It points to canonical records and does not repeat their contents.
- `docs/00_CONTROL_CENTER/QUANTFORGE_CISD_HISTORICAL_CONVERSATION_RECOVERY_FA.md`: separate pending task for recovering the 18 historical CISD conversations from the user's Alice export.

### Required transition protocol

1. Before ending a substantial room or moving to its successor, inspect the current branch HEAD and the latest validation report.
2. Update the affected canonical domain document(s) first. A strategy definition belongs in the strategy specification; a schema rule belongs in its schema/contract; a test result belongs in validation evidence. Do not place full domain content in a chat summary.
3. Update the rolling Current Session Handoff with the exact remote HEAD, known local-validation state, active work package, completed work, open blockers, next command and explicit scope limitations.
4. Append one short metadata entry to the Session Handoff Log: room label, date, handoff revision/commit, canonical documents touched and next room. Do not copy the handoff body into the log.
5. The first action in the successor room is to read the Knowledge Index and Current Session Handoff, inspect the live GitHub branch HEAD, then continue from the recorded next action. Do not assume the previous room's planned actions were executed.
6. The room number is a navigation aid, not a technical milestone. If context lasts longer or shorter than expected, transition when necessary; the planned historical-export analysis room is an estimate, not a hard dependency.
7. At the start and end of each room, check for duplicate claims and reconcile status changes in the canonical source. Preserve superseded decisions as traceable history rather than silently deleting or repeating them.

### Information classification and security

- Store durable project knowledge, technical decisions, evidence references, test outcomes and non-secret operational handoff details.
- Never commit passwords, API keys, access tokens, private keys, recovery codes, session cookies, personal account identifiers, or unrelated sensitive personal information.
- Raw Alice export archives and raw conversation dumps remain local/private unless the owner explicitly chooses a secure handling method. The repository receives only reviewed, project-relevant findings and provenance references.
- If a conversation contains a credential or secret, redact it from all handoff and canonical documents; do not preserve it merely for continuity.

### Single-source and duplication rules

- Each fact or rule has one canonical home. Other documents link to it and summarize only what their audience needs.
- The Knowledge Index is a directory, not a second specification.
- The Current Session Handoff is a temporary operational snapshot, not a second roadmap or decision ledger.
- The Session Handoff Log is an append-only navigation/audit trail, not a transcript.
- Chat-derived claims remain PROPOSED/OPEN/CONFLICT until reconciled with approved sources and evidence. A chat statement alone does not promote a rule to DECIDED or VALIDATED.
- When a fact changes, update its canonical home and the affected status/pointer; do not create a competing "latest" copy.


## 14. Mandatory per-response persistence and AI entrypoint

The mandatory bootstrap and response-checkpoint protocol is defined in:

- `docs/00_CONTROL_CENTER/AI_START_HERE_AND_OPERATING_PROTOCOL_FA.md`

This document is the first-read entrypoint for every Alice room and every assistant instance working on this repository. It defines the ordered boot sequence, repository knowledge tree, authority boundaries, and mandatory PER-RESPONSE CHECKPOINT.

### Required behavior

1. Every project-related assistant response must end with a continuity checkpoint; this is not limited to room transitions.
2. When the user supplies a new report, decision, commit, defect, or other durable project fact, update its canonical document and the rolling Current Session Handoff before declaring the response complete.
3. Aggregate related document updates into a coherent commit. Verify the new branch HEAD before reporting success.
4. If no durable state changed, do not create a noise commit; explicitly report `NO_PERSISTENT_CHANGE`.
5. Append to Session Handoff Log only for an actual room transition or a meaningful continuity milestone, never as a per-message transcript.
6. If a required update cannot be completed, report `UPDATE_BLOCKED` and identify the exact unpersisted state.
7. The successor room must begin with the entrypoint BOOT SEQUENCE and verify the live branch HEAD.

The three allowed checkpoint outcomes are `HANDOFF_UPDATED`, `NO_PERSISTENT_CHANGE`, and `UPDATE_BLOCKED`. A successful status may only be reported after the GitHub commit and resulting branch HEAD are verified.

 
## 11. AI workforce operating model — approved 2026-11-24

The owner approved the three-role company model and the use of Arena for substantial bounded engineering/research execution. This changes the previous operational assumption that Arena is limited to small documentation experiments; it does **not** transfer technical decision authority or release authority.

- Taha remains Founder, Product Owner and Capital Owner.
- Alice (Alice) remains CTO/Chief Architect and delegated technical decision authority. Alice defines architecture, decomposes work, writes mission briefs, reviews Arena output and maintains canonical project knowledge.
- Arena is an execution employee for bounded missions: research, implementation, tests, tools, documentation and evidence production. Arena does not approve its own output, redefine normative strategy semantics without an approved brief, promote to canonical, or authorize release.
- Arena tasks must have a mission ID, exact repository/branch scope, allowlisted paths, sanitized inputs, acceptance criteria, test/evidence requirements, limitations and stop conditions.
- All Arena output is untrusted until reviewed. Public Arena artifacts are treated as public; private CISD source, raw MT5 account data, credentials and private conversation exports must not be placed in the public Arena repository.
- The GitHub identity observed in M-0001 was the owner's admin identity; no separate least-privilege Arena identity was demonstrated. Do not assume independent identity from a co-author trailer. Resolve identity and permissions before expanding automated write access.
- Owner retains product, capital, broker/account, merge-to-main, production release and live-trading authority.

Canonical operating model: `QUANTFORGE_COMPANY_OPERATING_MODEL_AND_LOCAL_EVIDENCE_PIPELINE_FA.md`.


## 12. Delegated technical PR lifecycle management — QF-GOV-001 (owner-approved 2026-11-25)

Taha delegates to Alice end-to-end technical pull-request lifecycle management for changes that remain within an owner-approved architecture, documented decision, and bounded mission scope. This delegation includes independently inspecting the current diff and changed files; reviewing correctness, security, scope, tests and acceptance evidence; requesting corrections or closing/rejecting unsuitable proposals; merging eligible PRs using an allowed GitHub merge method; and verifying the resulting target-branch HEAD and canonical handoff synchronization.

Alice must not request a routine owner click for an otherwise eligible technical PR. This delegation does not permit bypassing branch protection, required checks or review rules; self-approval; merging when evidence is insufficient or scope is unclear; force-push or destructive history rewrite; exposing secrets; or weakening security controls.

Explicit owner decision remains required before: changing normative strategy semantics or risk rules; authorizing live trading, broker/account access or financial actions; expanding permissions or weakening security boundaries; changing product/capital commitments; merging to `main` or releasing/deploying to production where not already explicitly delegated; or taking any consequential action outside the approved technical scope.

If GitHub permissions, rulesets, required approvals/checks, merge conflicts, or tool limitations prevent Alice from completing the merge, Alice must report the exact blocker and the minimum owner action required. A successful merge claim requires GitHub confirmation and verification of the resulting target branch HEAD. A handoff claim requires the canonical Handoff update itself to be committed and its resulting branch HEAD verified.


## 15. Alice delegated technical PR lifecycle — QF-GOV-001 (owner-approved 2026-11-25)

This section controls eligible technical PRs and supersedes conflicting historical wording in §§1–9 and the former proposal language in §8.

- Alice inspects the live PR, complete diff, changed files, requirements traceability, security, tests, acceptance evidence and mergeability.
- Alice requests changes or rejects/closes a PR when findings are unresolved, scope is unclear or evidence is insufficient.
- When all gates pass, Alice merges directly using a repository-permitted method and expected PR head SHA; no routine owner click is requested.
- Alice verifies merged PR metadata and target branch ref, then synchronizes canonical Handoff and related records.
- No branch protection, required review/check, ruleset, permission boundary or security control may be bypassed.
- No force push, destructive history rewrite, self-approval, secret publication or Arena self-approval.
- Delegation covers approved technical integration branches and the Arena arena-staging route. It excludes main, production release, deployment and all owner-reserved boundaries.
- Owner decision remains required for strategy semantics/risk rules, live trading, broker/account access, financial actions, permission expansion/security weakening, and material product/capital decisions.
- If GitHub or a policy gate blocks merge, report the exact blocker and minimum required owner action.

Canonical authority: QF-GOV-001 in QUANTFORGE_DECISION_REGISTER_FA.md and Current Session Handoff §17.


## 16. Arena Workspace ZIP delivery — effective 2026-11-28

The former Arena dedicated GitHub identity / personal fork / cross-fork PR route is superseded for the current execution model. Arena Workspace receives scoped inputs and returns a structured ZIP. Workbench quarantines and validates the package, checks source commit and hashes, extracts into a clean quarantine directory, and stages allowlisted files on an isolated feature branch.

The feature branch is created from the verified assistant/direct-development HEAD. Candidate files may be placed under a review-package path on that feature branch so Alice can inspect them in GitHub. After review, approved files are promoted to canonical paths and the PR is updated. The PR target is assistant/direct-development, never main. No direct push to the integration branch, force push, blind overwrite or auto-execution is allowed.

Arena has no GitHub write credential, approval, merge or promotion authority. Taha authorizes package intake/staging; Alice reviews technical scope and correctness. Effective branch protection/rulesets must be known before merge. If GitHub controls remain UNVERIFIED, merge is BLOCKED.

The canonical ZIP, manifest, quarantine and extraction rules are owned by QUANTFORGE_ARENA_OFFLINE_WORKSPACE_AND_ARTIFACT_EXCHANGE_PROTOCOL_FA.md. Workbench capabilities and boundaries are owned by QUANTFORGE_WORKBENCH_PRODUCT_CHARTER_FA.md.
