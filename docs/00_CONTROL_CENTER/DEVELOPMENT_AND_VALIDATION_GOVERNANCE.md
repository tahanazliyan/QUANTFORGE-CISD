> CURRENT WORKFLOW NOTICE (2026-11-28): QF-GOV-002 is the active routine-delivery rule. Normal engineering and documentation changes are made directly on assistant/direct-development; routine task branches and PRs are not created. main remains the owner-controlled release baseline. Arena ZIPs remain untrusted and must pass quarantine, integrity, scope and Alice technical review before direct integration. See §§16–17.

# QUANTFORGE-CISD — Direct Development & Independent Validation Governance

**Status:** ACTIVE PROJECT GOVERNANCE  
**Development branch:** assistant/direct-development  
**Repository default branch:** main (owner-controlled release baseline)  
**Routine delivery:** direct commits to assistant/direct-development; no task branch or routine PR  
**Technical decision authority:** Alice (CTO / Chief Architect, delegated by the project owner)  
**Product, capital and release authority:** Project owner  
**Architecture and technical review lead:** Alice; Arena Workspace is a ZIP-producing engineering/research producer  
**Technical review:** Alice performs internal pre-commit review and adversarial validation; no separately authenticated GitHub Review is claimed  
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
- Implement routine project files directly on assistant/direct-development. Do not create a dedicated Git branch for each task or package.
- Create unit, integration, replay, and regression test assets where feasible.
- Inspect diffs and run available static/structural validation.
- Report limitations honestly, including tests that require the user's MT5 terminal, broker environment, or external data.
- Never claim a test or compilation succeeded unless its output was actually observed.

### Project owner
- Owns product objectives, financial risk appetite, capital allocation, live deployment authorization, and release/merge-to-main authority. Routine technical implementation and direct integration on assistant/direct-development are delegated to Alice under QF-GOV-002; QF-GOV-001 applies only to exceptional PRs explicitly authorized by Taha.
- Supplies missing primary source artifacts or environment-specific broker details when required.
- Explicitly authorizes any live-trading activation and other consequential account operations.

### Arena Workspace — Engineering & Research Producer

Arena Workspace receives a scoped mission and sanitized input files, produces research/engineering artifacts and returns a structured ZIP package. It does not need a GitHub execution identity, personal fork, collaborator permission, PAT or SSH key. It has no direct access to Canonical GitHub writes and cannot approve, merge or promote its own work.

- Receives a written mission brief with exact scope, input allowlist, acceptance criteria, test/evidence requirements and stop conditions.
- May research, implement, test and document bounded work packages and return the complete package as ZIP.
- Must report findings with file paths, line references, severity, reproducible rationale, exact source commit and test evidence.
- Workbench performs quarantine, manifest/hash/path validation and safe extraction outside the tracked Canonical working tree. Only accepted files are staged on assistant/direct-development after Alice's technical review.
- Alice reviews the package contents and complete proposed diff before committing; this is an internal technical review, not a separately authenticated GitHub Review. Arena has no review, approval or promotion authority.

## 3. Development and validation separation

Routine integration does not use a Pull Request or a second Git branch. Alice performs a distinct internal technical review before a change is committed to assistant/direct-development.

1. Define a bounded work package, acceptance criteria, affected requirements and validation scope.
2. Implement related changes directly on assistant/direct-development; keep temporary experiments and untrusted package contents outside the tracked repository until accepted.
3. Inspect the complete diff, changed-file inventory, scope, security boundaries and rollback impact.
4. Run available local/static/schema/unit validation before committing; record unavailable environment-dependent tests as BLOCKED / NOT_EXECUTED.
5. Perform a separate adversarial review pass and resolve material findings before commit.
6. Create one coherent aggregate commit on assistant/direct-development. Do not create a task branch or routine PR.
7. Verify the commit and branch HEAD, then inspect the repository-quality GitHub Actions Check Run triggered by the push. A failed Check must be corrected before that commit is considered a validated checkpoint.
8. Keep main unchanged unless Taha explicitly authorizes a release candidate.

Alice's internal technical review is not represented as an independent GitHub Approval. CI is a separate automated signal and is not a substitute for technical review. A passing Check does not approve strategy semantics, risk, release or trading authorization.

## 4. Repository workflow

- assistant/direct-development is the single active routine development and integration branch.
- All normal implementation, documentation, tests, tooling and accepted Arena package changes are committed directly to assistant/direct-development.
- Do not create task, feature, audit, review-package or per-mission Git branches for routine work. Do not open PRs targeting assistant/direct-development for routine changes.
- Group related changes into one coherent commit at the next local-validation checkpoint; avoid micro-commits while a bounded package is still being developed. Do not combine unrelated workstreams.
- Never overwrite an existing file without fetching its current content and blob SHA first. Never run concurrent writes to the same file.
- Use an expected-HEAD check and a normal fast-forward update. Never force-push or rewrite branch history.
- The repository-quality workflow runs on every push to assistant/direct-development. Its result is post-commit evidence for the exact pushed SHA; failures must be corrected before that commit is considered a validated checkpoint.
- main is the owner-controlled release baseline. A PR to main is created only after Taha explicitly authorizes a release candidate. Before any merge to main, Alice must verify the exact candidate SHA, a successful repository-quality Check and the owner's explicit release approval.
- A separate temporary Git branch is an exception, not the default. It requires Taha's explicit approval and a documented reason such as a destructive/high-risk experiment or external contribution. Delete the temporary branch after the bounded purpose ends; never turn it into a long-lived task branch.
- The retained arena/mission-1-foundation branch is historical and is not the active development branch.
- No direct push to main, no merge to main without explicit owner approval, and no deployment/live authorization is implied by an integration commit.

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
- Review security, recovery, reconciliation, risk, execution and operational gates.
- Prepare a release candidate from the verified assistant/direct-development HEAD.
- Create a PR to main only after Taha explicitly authorizes the release candidate.
- Verify that the exact candidate SHA has a successful repository-quality Check and obtain the owner's explicit release approval before changing main.
- Keep live trading disabled until all required gates and separate explicit owner authorization are satisfied.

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

**Current control:** Arena may execute substantial bounded engineering/research missions under a written brief. Alice reviews the returned ZIP, validates scope and evidence, performs pre-commit technical review and directly integrates accepted allowlisted files on assistant/direct-development under QF-GOV-002. Arena may not approve itself or promote directly to canonical.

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


## 12. Exceptional technical PR lifecycle — QF-GOV-001 (owner-approved 2026-11-25)

QF-GOV-001 remains applicable only when Taha explicitly authorizes an exceptional PR workflow, such as a release PR to main or a bounded isolated contribution. It does not govern routine work on assistant/direct-development and does not require routine PRs or GitHub Reviews.

For an explicitly authorized PR, Alice may inspect the complete diff, request changes, reject unsuitable work, use a permitted merge method and verify the resulting target HEAD. No self-approval, policy bypass, force-push or merge to main without explicit owner release approval is permitted.

The default direct-integration workflow is QF-GOV-002 in §17.


## 15. Alice delegated technical PR lifecycle — QF-GOV-001

**Narrowed effective 2026-11-28:** this section applies only to exceptional PRs explicitly authorized by Taha, including release PRs to main or a bounded isolated contribution. It does not require PRs for routine work on assistant/direct-development. QF-GOV-002 in §17 is the controlling routine-delivery policy.

For an explicitly authorized exceptional PR, Alice inspects the exact diff, changed files, security, acceptance evidence and checks; requests changes or rejects unsuitable work; and manages the permitted PR lifecycle. Alice never self-approves, bypasses required checks or branch protections, force-pushes, or merges to main without explicit owner release authorization. No routine owner click is needed for ordinary integration because it does not use a PR.

## 16. Arena Workspace ZIP delivery — revised 2026-11-28

The former Arena dedicated GitHub identity / personal fork / cross-fork PR route is superseded. Arena Workspace receives scoped inputs and returns a structured ZIP. Workbench quarantines the package outside the tracked repository, validates the manifest, source commit, hashes, paths, file sizes and allowed operations, then safely extracts it into a clean staging workspace.

Alice reviews the package, tests and complete proposed diff before any canonical write. Once accepted and within the approved mission scope, allowlisted files are applied directly to assistant/direct-development and committed as part of a coherent validation package. No feature branch, review-package branch or PR to assistant/direct-development is created for routine Arena delivery.

Arena has no GitHub write credential, approval, merge or promotion authority. Taha authorizes mission scope and sensitive input sharing; Alice owns technical acceptance and direct integration within delegated scope. A temporary Git branch may be used only with Taha's explicit approval for a documented high-risk isolation need. No direct push or merge to main is permitted by this section.

The canonical ZIP, manifest, quarantine and extraction rules are owned by QUANTFORGE_ARENA_OFFLINE_WORKSPACE_AND_ARTIFACT_EXCHANGE_PROTOCOL_FA.md. Workbench capabilities and boundaries are owned by QUANTFORGE_WORKBENCH_PRODUCT_CHARTER_FA.md.

## 17. Direct integration workflow and branch minimization — QF-GOV-002

**Status:** DECIDED / ACTIVE — owner-approved 2026-11-28.

1. assistant/direct-development is the sole routine development and integration branch.
2. Alice works directly on that branch for ordinary implementation, documentation, tests, maintenance and accepted Arena ZIP deliveries.
3. No routine task/feature/mission/audit/review-package branch is created, and no routine PR is opened to assistant/direct-development.
4. Work is accumulated into coherent, bounded validation packages and committed with normal fast-forward history. No force-push or history rewrite.
5. The repository-quality workflow runs on push to assistant/direct-development. The Check Run must be inspected for the exact SHA; a failed Check is not a validated checkpoint and must be fixed before release promotion.
6. Alice performs pre-commit technical review and adversarial checks. This internal review is not represented as an independent GitHub Review.
7. main remains the owner-controlled release baseline. A PR to main is created only after Taha explicitly authorizes a release candidate. The exact candidate SHA must have a successful repository-quality Check, and Taha must explicitly approve the release before merge.
8. GitHub server-side enforcement of required approvals/status checks remains UNVERIFIED until repository settings can be inspected with sufficient permission. The operational policy remains mandatory even when GitHub cannot enforce it technically.
9. Any exceptional temporary branch requires Taha's explicit approval, a written reason, a defined cleanup point and removal after use. It must not become a permanent task branch.

This policy supersedes conflicting routine feature-branch/PR instructions in earlier documents. QF-GOV-001 is narrowed to explicitly authorized exceptional PRs only. QF-GOV-002 does not authorize changes to owner-reserved product, strategy-risk, capital, account, broker, Demo, LIVE, security or production-release boundaries.
