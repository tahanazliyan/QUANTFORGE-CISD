# QUANTFORGE — Arena Three-Session Build Program

- Document ID: QF-ARENA-BUILD-PROGRAM-001
- Version: 1.1.0
- Status: HISTORICAL / SUPERSEDED FOR CURRENT EXECUTION MODEL / NOT AUTHORIZATION
- Date: 2026-11-25
- Product authority: Taha (Product Owner)
- Technical authority and independent reviewer: Alice
- Delegated implementation executor: Arena Agent
- Canonical authority repository: `tahanazliyan/QUANTFORGE-CISD`
- Arena workspace: `tahanazliyan/QUANTFORGE-ARENA`
- Program limit: exactly three Arena implementation sessions, M-0003 through M-0005

> HISTORICAL NOTICE (2026-11-28): This three-session GitHub-Agent program is superseded for current execution by the Arena Workspace ZIP exchange protocol and QUANTFORGE Workbench. Its old fork/identity/PR instructions are not active. M-0003..M-0005 are not authorized to start under this document. Preserve this file as history. The former program text below records the prior plan. This program previously authorized a compressed three-session attempt to deliver the maximum evidence-backed, locally usable QUANTFORGE MVP. It does not override the Product Master, System Architecture, strategy approval gates, security policy, or release authority. Three sessions are a hard execution budget, not a guarantee that every target-platform capability can be completed safely within that budget.

---

## 1. Purpose and decision

The Product Master v0.2.1 and System Architecture v0.1.3 establish the approved product intent and target technical architecture. Arena is to be used as the delegated implementation executor in a tightly bounded, three-session build program.

The objective is to avoid fragmented, low-throughput tasks. Each Arena session must be a substantial autonomous engineering run that:
- reads the current authoritative inputs and inspects the actual repository state;
- executes the largest coherent work package that fits the approved scope;
- runs available tests and produces reproducible evidence;
- submits one reviewable PR to the Arena staging branch;
- leaves a durable handoff so the next session resumes without rediscovery.

The Arena Agent must not treat a strong model, a large code diff, or a self-reported completion message as proof of correctness.

## 2. Authority and source hierarchy

The following documents remain authoritative in the private canonical repository:
1. Product Master Specification v0.2.1 — product intent, scope and non-goals.
2. System Architecture v0.1.3 — target system boundaries and technical architecture.
3. Decision Register v1.7.0 — approved product, architecture and Arena-program decisions.
4. CISD Strategy Specification — currently DRAFT / NOT APPROVED; not executable authority for unresolved strategy semantics.
5. Canonical requirements, schemas, validation policies, LOC specifications, Engineering Architecture/Roadmap, Knowledge Index, File Catalog and current Handoff.

Arena may create implementation details that conform to these authorities. It may propose changes where a requirement is incomplete, but must label them PROPOSED and must not silently convert them into approved semantics.

If two authoritative sources conflict, stop the affected implementation, document the conflict and request a decision. Do not choose whichever interpretation is easiest to code.

## 3. Mandatory preconditions before M-0003

### 3.1 Repository confidentiality

At the time this program was approved, `QUANTFORGE-ARENA` was verified as **Public**, while `QUANTFORGE-CISD` was verified as **Private**.

Therefore:
- Do not copy Product Master, System Architecture, proprietary strategy specifications, private requirements, private source data or other confidential canonical material into the existing public Arena repository.
- Before importing the Authority Pack, the owner must either change `QUANTFORGE-ARENA` to Private and verify the resulting GitHub metadata, or establish a separate Private Arena execution repository.
- Changing visibility does not erase historical public exposure. Continue treating all content previously committed while public as publicly disclosed.
- `QUANTFORGE-CISD` must remain Private.
- Never commit secrets, access tokens, credentials, personal data, broker/account information, customer data or raw private exports.

### 3.2 Agent identity and access

Before write-enabled execution, verify which GitHub identity Arena actually uses and its effective permission on the target private workspace. Do not infer an independent Arena identity from a co-author trailer. Do not share credentials. Do not grant Admin or Maintain to an execution identity; use the minimum role that supports branch/PR delivery. If identity or access cannot be verified, stop before write operations.

### 3.3 Baseline verification

At the start of M-0003, fetch the live default branch, exact HEAD, open PRs, branch rules, repository visibility and current file tree. Previously observed SHAs are historical context, not current authority. Inventory existing code and validators before creating replacements.

## 4. Three-session execution plan

The mission IDs are reserved and must not be reused:

| Session | Mission | Primary objective | Required delivery |
|---|---|---|---|
| 1 | M-0003 | Secure intake, full baseline audit, requirements-to-code map, implementation blueprint, and the highest-value foundation/vertical slice | Audited baseline, gap/risk register, executable work map, repository/build foundation, at least one end-to-end local path where requirements are unambiguous, tests and evidence |
| 2 | M-0004 | Implement the highest-priority deterministic core and validation workflows in dependency order | Reused/extended canonical contracts and validators, deterministic processing components, integrated automated tests, fixtures and reproducible reports |
| 3 | M-0005 | Complete local integration, hardening, packaging, regression and final technical audit | Documented local-use workflow, package/build instructions, complete available regression evidence, requirement traceability, defect/deviation register, final audit and allowlisted delivery manifest |

### M-0003 — Secure intake, audit and foundation

Arena must:
1. Read the complete Authority Pack and all applicable governance instructions.
2. Inspect the actual Arena workspace and, where authorized, the sanitized/private source snapshot supplied for implementation.
3. Map every in-scope product capability to an existing file, requirement, schema, validator, implementation, test or explicit gap.
4. Identify reusable code and prohibit duplicate validators, schemas, business logic or parallel canonical documents.
5. Produce a dependency-ordered work breakdown sized for the remaining two sessions.
6. Establish or verify the build/test entry points, dependency pins, repository hygiene, logging and evidence conventions.
7. Implement the most valuable unambiguous foundation and one vertical slice from input/fixture through deterministic processing to a traceable output.
8. Explicitly mark every blocked item, particularly strategy-dependent semantics.

M-0003 must deliver one PR, immutable mission report, exact test evidence and a handoff for M-0004.

### M-0004 — Core implementation

Arena must:
1. Resume from the merged M-0003 baseline and verify its actual HEAD.
2. Implement the highest-priority unblocked modules from the approved dependency graph.
3. Reuse existing canonical schemas and validation tools; do not rewrite them merely to fit a preferred framework.
4. Implement deterministic, testable processing and the core local workflows that can be specified without inventing strategy rules.
5. Add positive, negative, boundary, regression and deterministic-replay tests as applicable.
6. Maintain traceability from requirements to code and tests.
7. Deliver one PR, immutable evidence and a precise M-0005 handoff.

### M-0005 — Integration, hardening and final audit

Arena must:
1. Integrate the implemented modules into the smallest coherent local-use product.
2. Provide repeatable setup, build, test, run and troubleshooting instructions.
3. Run all available unit, contract, integration, end-to-end and regression tests; record exact commands, environment, versions, counts, failures and skipped tests.
4. Check dependency security, unsafe defaults, error handling, data provenance, deterministic output and evidence completeness.
5. Perform a requirement-by-requirement architecture compliance audit. The audit must inspect code and execute tests; it must not merely restate earlier Arena reports.
6. Produce a defect/deviation register with severity, impact, reproduction and disposition.
7. Produce an allowlisted delivery manifest for any proposed promotion to the private canonical repository.
8. Deliver one final PR and a complete handoff. Do not self-approve or claim release readiness without independent review.

## 5. Three-session scope and definition of usable

The three-session target is a **local research/validation MVP**, not an unrestricted completion of every future L0–L8 capability.

A deliverable may be called READY FOR LOCAL MVP USE only if all applicable conditions are evidenced:
- a clean setup can be performed from documented instructions;
- the supported local build and run path works in the declared environment;
- at least one representative end-to-end workflow completes deterministically;
- canonical contracts are validated at the boundaries;
- automated tests pass for the claimed scope;
- outputs include provenance and reproducible run metadata;
- failures are explicit and fail closed rather than silently producing plausible results;
- known limitations, unsupported environments and deferred capabilities are documented;
- Alice has independently reviewed the delivery against the canonical specifications and evidence.

A module is not complete merely because source files exist or a test suite is present. A test suite that was not executed is NOT EXECUTED, not PASS.

If the full target system cannot meet these conditions in three sessions, the final status must be PARTIAL / NOT READY, with a precise list of completed, validated, blocked and deferred work. Do not lower acceptance criteria or relabel incomplete work to meet the time limit.

## 6. Explicitly gated or excluded from the three-session MVP

Unless the relevant authority is formally updated before implementation, Arena must not:
- invent, finalize or implement unresolved CISD strategy semantics while the Strategy Specification remains DRAFT / NOT APPROVED;
- enable live trading, send orders, access broker credentials or connect to a funded account;
- add MT5 write/order/trade capabilities; the initial MT5 boundary remains read-only;
- claim profitability, statistical edge, production readiness or release eligibility without the required independent evidence;
- introduce cloud/hosted runtime, AI API, local AI model or Hermes dependency;
- introduce portfolio allocation, multi-tenancy or external customer commitments;
- advance WPF ahead of its LOC gate or replace the approved PowerShell/Python responsibilities;
- bypass security, branch protection, review, evidence or owner-approval gates;
- add arbitrary shell execution, automatic privileged installation, destructive scripts or unapproved external network access.

A future capability may be scaffolded only when doing so does not imply its semantics or authorization are approved. Mark it clearly as DEFERRED or NOT AUTHORIZED.

## 7. Delivery protocol

- Target workspace branch: `arena-staging` (or the explicitly approved staging branch in the verified private replacement repository).
- Each Arena session creates one cohesive feature branch and one PR.
- One PR per Agent session; never assume the same session can push after its PR is merged.
- The executing agent must not merge or approve its own PR.
- Alice performs independent technical review; the authorized maintainer performs/authorizes merge. No bypass or force push.
- After each merge, the next session fetches the new exact HEAD and continues from it.
- Each mission preserves immutable reports/evidence under `MISSIONS/M-XXXX/`; `HANDOFF/LATEST_ARENA_REPORT.md` is updated only after immutable evidence and final delivery identifiers exist.
- Arena remains a non-canonical execution workspace until an explicit allowlisted promotion is reviewed and merged into the private canonical repository.
- No full-repository mirror or blind merge from Arena into the canonical repository is permitted.

## 8. Roles

| Role | Responsibility |
|---|---|
| Taha | Product Owner, product decisions, confidentiality choice, final release/live authority |
| Alice | Chief Architect, scope control, mission design, independent technical review, evidence review and canonical promotion |
| Arena Agent | Authorized implementation, tests, reports, handoffs and PR delivery |

These roles do not imply that the Agent is a separate GitHub identity. Identity and permission must be verified independently.

## 9. Final program outcome

At the end of M-0005, exactly one of these outcomes must be recorded:
- `MVP_READY_FOR_INDEPENDENT_ACCEPTANCE` — all local MVP criteria are evidenced; Alice's independent acceptance remains required.
- `PARTIAL_NOT_READY` — useful implementation exists, but one or more required criteria remain unmet.
- `BLOCKED` — a security, authority, specification or environment blocker prevents a safe deliverable.

No other completion wording may imply that the entire QUANTFORGE target architecture, CISD strategy, MT5 execution system or live-trading capability is complete.

## 10. Source snapshot and version history

- Product Master: v0.2.1, APPROVED BASELINE.
- System Architecture: v0.1.3, TECHNICAL BASELINE / NOT IMPLEMENTED AS A COMPLETE SYSTEM.
- Decision Register before this program: v1.6.0.
- Knowledge Index before this program: v2.3.0.
- File Catalog before this program: v0.5.2.
- Canonical source branch: `assistant/direct-development`.
- Verified source HEAD at program preparation: `491435bdcf152d579775c02b211c000c0cf079a9`.
- Arena repository observed at program preparation: Public; default branch `arena-staging`; verified HEAD `b85b72db91faecbcc052f3d849455070a880ade5`.
- Arena M-0001 and M-0002 are historical completed bootstrap/governance missions; the build program starts at M-0003.

| Version | Date | Change |
|---|---|---|
| 1.0.0 | 2026-11-25 | Establish owner-approved three-session Arena build program, confidentiality/access preconditions, bounded local MVP definition, M-0003..M-0005 sequence, delivery controls and explicit non-authorizations. |


---

## 11. Post-approval repository security verification — 2026-11-25

- The owner reported that `QUANTFORGE-ARENA` had been changed to Private.
- GitHub repository metadata was independently re-fetched and confirmed `visibility: private`, `default_branch: arena-staging`, and `archived: false`.
- `QUANTFORGE-CISD` was also re-fetched and remains `visibility: private`.
- Arena staging branch name was confirmed to exist. The last verified staging HEAD at this check was `b85b72db91faecbcc052f3d849455070a880ade5`; re-fetch exact HEAD again at M-0003 start.
- Authenticated GitHub identity is `tahanazliyan` (user id `156947853`) and the connected identity has effective repository permission `admin`. This is the owner identity, not proof of a separate Arena Agent identity.
- No separate least-privilege Arena execution identity has been demonstrated. Do not invent one, share credentials, or assume the co-author trailer `arena-agent` is an authenticated GitHub principal.
- Until an independent execution identity is established, the owner-connected Agent workflow must be treated as operating with owner-level OAuth authority. Mission instructions must prohibit repository settings, collaborator, ruleset, secret, canonical-repository, and merge operations; all changes must remain feature-branch/PR scoped. The protected staging branch and current Ruleset settings must be freshly checked before M-0003.
- **Precondition status:** repository confidentiality SATISFIED; execution identity/least-privilege verification OPEN; exact branch-protection revalidation OPEN.
- This status update does not authorize broader access, canonical promotion, live trading, or any change to strategy approval gates.


---

## 12. Owner financial objective and execution priority — 2026-11-25

The Product Owner has reaffirmed that the purpose of QUANTFORGE is to build a rigorous, independently validated research and trading-system development capability that may support improved financial outcomes, a future prop-firm evaluation, and—only if achieved—real withdrawals. This is an objective, not a profitability guarantee or a claim that the current strategy has an established edge.

### 12.1 Priority sequence
1. Complete the bounded QUANTFORGE local research/validation MVP under the existing three-session program (M-0003, M-0004, M-0005).
2. Separately finalize and approve strategy semantics before treating any strategy as executable.
3. Implement a reproducible backtesting and validation workflow, including realistic costs, out-of-sample evaluation, walk-forward analysis, robustness checks and forward testing as applicable.
4. Consider a prop-firm evaluation only after predefined evidence-based readiness criteria are met; passing and withdrawals are uncertain and are not promised.
5. Reinvest only actually received, withdrawable proceeds into optional tool upgrades (including GitHub Pro, ChatGPT Pro and Arena paid capabilities), subject to the owner's financial circumstances.

### 12.2 Financial constraints and tool policy
- The Product Owner has explicitly declined GitHub Pro and other paid upgrades for now due to current financial constraints.
- Keep the Arena and Canonical repositories Private. Do not make either repository public to obtain free-tier features.
- Do not purchase subscriptions, change repository visibility, weaken security controls or bypass mandatory governance gates to accelerate delivery.
- Use currently available free capabilities and permitted read-only preparation where possible. Any blocked write-enabled mission remains BLOCKED until its mandatory controls are genuinely satisfied.

### 12.3 Strategy and risk boundary
- No system may be described as profitable, prop-ready or withdrawal-capable without reproducible evidence.
- CISD Strategy Specification remains DRAFT / NOT APPROVED until the formal strategy approval process is completed.
- No live trading, broker/account access or order execution is authorized by this objective.
- The three-session budget is for a local research/validation MVP; it is not a guarantee of completing or validating a profitable trading strategy within three sessions.


## 13. Local execution candidate and zero-cost constraint — 2026-11-26

The Product Owner requires the engineering-agent MVP to use Free/Open Source self-hosted tooling and forbids paid subscriptions, paid model APIs and paid Cloud execution without separate explicit approval.

OpenHands Agent Canvas + Agent Server is being evaluated as a **local runtime candidate** for the QUANTFORGE engineering workforce. This does not establish that an unrelated Hosted Arena service supports local installation, nor does it automatically replace the execution route in QF-ARENA-007. The candidate, host preflight, model/provider separation and security conditions are governed by `QUANTFORGE_LOCAL_AGENT_RUNTIME_AND_ZERO_COST_POLICY_FA.md`.

Any local execution pilot must begin with a synthetic project and Offline Patch Mode. The Agent receives no GitHub credential, direct write permission, Docker Socket, Canonical source package or unrelated host-file access. The trusted operator handles review and any allowlisted repository export.

This local-runtime evaluation does not waive M-0003's existing identity, private-fork, branch/session, security, authority-pack, acceptance or review preconditions. M-0003 remains BLOCKED / NOT_STARTED until its own gates pass. No mission execution, Arena repository write, paid upgrade or security downgrade is authorized by this section.
