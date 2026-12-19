# QUANTFORGE — Master Execution Roadmap
**Document ID:** QF-MASTER-ROADMAP-001  
**Version:** 1.0.0  
**Date:** 2026-12-15  
**Status:** PLANNING BASELINE — NOT A PRODUCT MISSION OR IMPLEMENTATION AUTHORIZATION  
**Branch:** `assistant/direct-development`

---

## 1. Purpose and authority

This document consolidates the strategic execution sequence for QUANTFORGE: completion of the six approved Workbench stages, the two-wave delivery model, repository knowledge architecture, AI onboarding, evidence traceability, and the controlled evaluation of GitHub Spec Kit.

This roadmap is a planning and navigation artifact. It does **not**:
- amend or supersede the Workbench Product Charter, the approved six-stage plan, System Architecture, Governance records, any Owner Approval Record, or a Mission;
- approve implementation, expand a Mission's path allowlist, authorize a new dependency, or change product/security/trading authority;
- authorize changes to `main`, branch protections, repository settings, CI workflows, broker access, MT5 Demo, or LIVE;
- change the status of any Acceptance Criterion or declare any stage complete.

In a conflict, the latest applicable Owner-approved canonical record and repository governance rules prevail. Taha remains Project Owner and final authority for reserved decisions. Alice's delegated technical authority covers normal reversible technical work only within the approved scope.

## 2. Executive decision

**Chosen direction: preserve the existing repository topology and improve its information architecture before considering physical restructuring.**

QUANTFORGE will use three complementary layers:

1. **Repository tree:** the physical, predictable placement of source, tests, tools, documentation, workflows, and archives.
2. **Knowledge graph:** explicit, reviewable relationships between product capabilities, architecture decisions, requirements, Missions, source files, tests, validators, and evidence.
3. **Evidence system:** verifiable links from acceptance claims to exact commits, test runs, reports, and owner dispositions.

Do not attempt a broad directory rename or move now. Do not install Spec Kit into the active repository during WB1-M04. First complete the active Mission safely and close Stage 1. This minimizes broken references, avoids scope contamination, and directs effort toward the current product gate.

The “neural system” metaphor is implemented as a **Knowledge Graph**, not as a machine-learning neural network. The graph is metadata and traceability; it never becomes a competing authority for canonical project status.

## 3. Product delivery: six stages in two waves

The six official stages remain unchanged. The two waves are portfolio-level groupings, not replacements for the six stages and not single giant Missions.

### Wave A — Core Platform and Data Foundation (Stages 1–4)

**Objective:** establish a reliable local-first workbench, governed engineering workflow, qualified product/data intake, and deterministic quantitative foundation.

| Stage | Name | Intended outcome | Key exit gate |
|---|---|---|---|
| 1 | Workbench Foundation | Stable desktop shell, settings, persistent operational state, audit, job lifecycle, truthful storage health, regression and restart-persistence evidence | All Stage 1 Missions accepted; required Windows GUI evidence complete; Owner disposition recorded |
| 2 | Engineering Hub and Arena Exchange | Repository/mission workflows, controlled package intake, quarantine, validation, review, operator approval, evidence exchange | No untrusted package can write to Canonical; end-to-end intake evidence accepted |
| 3 | Product Warehouse and Intake | Versioned product/asset registry, immutable source preservation, metadata, qualification and provenance | Intake and artifact lineage are reproducible and auditable |
| 4 | Data Platform and Deterministic Core | Instrument registry, data admission/quality, calendars, market structure, deterministic replay and reproducible calculations | Data contracts and deterministic replay tests/evidence accepted |

### Wave B — Strategy Intelligence and Controlled Operations (Stages 5–6)

**Objective:** build research and strategy validation on top of the deterministic foundation, then introduce controlled operational integration.

| Stage | Name | Intended outcome | Key exit gate |
|---|---|---|---|
| 5 | Strategy Studio and Quant Research | Versioned strategy specifications, backtesting, out-of-sample, walk-forward, robustness and research evidence | Strategy validation and independent acceptance evidence complete |
| 6 | MT5 Operations and Product Readiness | MT5 integration, read-only and signal/shadow workflows, journal, reconciliation, backup/restore and packaging | Operational controls, recovery evidence and product readiness accepted |

### Dependency rules

- Stage 1 must be accepted before broad Stage 2–6 product expansion.
- Stage 4 is the dependable data and deterministic foundation for Stage 5.
- Stage 6 consumes only approved strategy/research outputs; it must not bypass validation.
- Stage completion is based on its canonical acceptance criteria and evidence, not on roadmap estimates or source-code volume.
- Each stage is decomposed into small, independently scoped Missions with explicit ACs, path allowlists, test plans, evidence requirements and Owner gates.

## 4. Immediate execution sequence

### Gate 0 — Resume and verify local engineering environment

1. Restart native Windows OpenCode from the verified repository root.
2. Verify executable version, repository root, current branch, local HEAD, upstream HEAD, tracked worktree/index, and preserved untracked local agent/configuration files.
3. Fast-forward only when the remote development branch is a strict descendant and the tracked worktree/index is clean.
4. Never force-push, reset, clean, delete untracked files, or change `main` as part of synchronization.

### Gate 1 — Resolve WB1-M04 planning blockers

WB1-M04 remains bounded by its approved Mission, Owner Approval Record, Execution Addendum v1.0.2, 22 ACs and exact 26-path allowlist (20 CREATE + 6 MODIFY). No path outside that allowlist may be changed under this Mission.

Revision 8 archive is **not yet an approved implementation plan**. The planner/reviewer must produce a complete, separately reviewable plan artifact and resolve, at minimum:

- **B1 — QThread.start exception:** never infer that the worker callable cannot execute merely from a thrown `start()` call or `isRunning()/isFinished()` probes. T10 requires reliable proof that callable entry did not occur and that future execution is impossible. Otherwise retain the fail-closed active/uncertain guard; no retry or second Worker.
- **B2 — deterministic fast-worker test:** distinguish callable completion from actual QThread completion. Use a separate bounded thread-finished barrier while GUI queued signals remain unprocessed.
- **B3 — terminal signal ordering:** prove the Qt/PySide6 delivery ordering used by the settling policy, or revise it so a real PASSED/FAILED result cannot be discarded or overwritten by an uncertainty transition.
- **B4 — exact acceptance traceability:** reproduce all 22 Mission ACs and their Required Evidence verbatim from the canonical Mission source; retain the exact 26-path matrix.
- Verify the Qt thread-affinity and quit/termination design against official Qt documentation and deterministic PySide6 tests. A test double alone is not proof of actual Qt runtime behavior.

Required final planner disposition must explicitly state implementation NOT STARTED, tests NOT EXECUTED unless actually run, migration NOT EXECUTED, Windows GUI NOT EXECUTED unless actually run, acceptance NOT APPROVED, implementation authorization NOT APPROVED, and `qf-implementer` NOT ENABLED until all gates pass.

### Gate 2 — Independent Alice review and Owner implementation authorization

1. Review the complete plan against canonical Mission, Owner Approval Record, Addendum, Governance and live repository state.
2. Resolve every critical/high blocker with exact evidence.
3. Re-verify branch/HEAD and the 26-path allowlist.
4. Only after technical review is APPROVED, obtain explicit Owner authorization to activate implementation.
5. Keep all source edits inside the exact Mission allowlist. No unrelated repository-architecture, Spec Kit, README, CI, or folder restructuring work may be bundled into M04.

### Gate 3 — Implement, validate and accept Stage 1

1. Run the exact-HEAD pre-implementation baseline.
2. Implement only authorized M04 paths and invariants.
3. Run focused tests, full required regression, quality checks and exact-SHA CI.
4. Complete actual Windows GUI restart-persistence acceptance evidence required by AC-020.
5. Perform Alice review of the exact diff and SHA.
6. Record Owner disposition. Only then proceed to the next Stage 1 Mission (including M05) under its own authority.
7. Do not infer Stage 1 completion from M04 completion alone; close all Stage 1 acceptance requirements.

### Gate 4 — Repository Knowledge Architecture (separate Mission after Stage 1)

Create a separately scoped Mission for:
- AI onboarding and a single authoritative navigation path;
- canonical-document registry and freshness metadata;
- repository taxonomy and file catalog reconciliation;
- Knowledge Graph schema and validation;
- requirement-to-source-to-test-to-evidence traceability;
- stale-link, orphan-document, duplicate-authority and supersession checks;
- Arena/OF Arena ownership and lifecycle clarification;
- README, AGENTS, AI Start Here and Current Handoff consistency.

Do not physically move directories as the first step. First inventory, classify, map references, and validate. Any future move must be an explicit, dependency-aware migration with redirect/alias policy, link validation and rollback evidence.

### Gate 5 — Spec Kit controlled evaluation

Spec Kit is a useful candidate for specification-driven planning, but is not a new authority layer.

1. Do not install it in the active repository during WB1-M04 or before Stage 1 closure.
2. After Stage 1, create a disposable Scratch Copy or isolated test repository.
3. Evaluate the current official Spec Kit release, license, Windows support, OpenCode integration, generated paths, commands, dependencies, telemetry/network behavior and update behavior.
4. Test it against one non-production sample Mission. Compare its Constitution/Specify/Plan/Tasks/Analyze/Converge outputs with QUANTFORGE's existing governance and Mission format.
5. Adopt only if it reduces ambiguity and improves traceability without weakening Owner approval, Mission scope, exact-SHA review, local-first constraints or evidence requirements.
6. If adopted, integrate through a separate Owner-approved Mission. Never use overwrite/force options against existing project files without an explicit reviewed migration plan.

## 5. Target repository knowledge architecture

The current high-level separation of `docs/`, `src/`, `tests/`, `tools/`, `.github/` and Arena-related areas is retained as the starting point.

### Physical tree principles

- Keep product source, tests, developer tools, CI workflows and project documentation in distinct top-level domains.
- Keep session archives immutable and clearly historical.
- Avoid duplicate active instructions and duplicate canonical documents.
- Use stable IDs for Missions, ACs, architecture decisions, schemas, tests and evidence.
- Prefer adding an explicit index over mass renaming existing paths.
- Do not create a permissive root-level LICENSE without an Owner decision; public visibility is not itself an open-source license grant.

### Knowledge Graph principles

The graph should express typed relationships such as:

- `governs`: canonical authority or policy relationship;
- `implements`: source implementation of a requirement;
- `depends_on`: technical dependency;
- `validates`: test/validator coverage;
- `evidenced_by`: proof supporting an acceptance claim;
- `supersedes`: explicit replacement of an older record;
- `derived_from`: provenance relationship.

The graph must be deterministic, reviewable and machine-validated. Dependency edges should be acyclic where they represent build/runtime dependency. Historical records remain queryable but must not be mistaken for current authority. The graph is an index/traceability model, not an independent status database.

### Evidence chain

Every accepted capability should be traceable as:

`Product Capability → Requirement / Mission → AC → Architecture / Contract → Source Path → Test / Validator → Exact Commit SHA / CI Run → Evidence Artifact → Owner Disposition`

No acceptance claim without an identifiable evidence source. No evidence is silently upgraded from HISTORICAL or UNVERIFIED to VERIFIED.

## 6. AI-first onboarding protocol

A newly arriving AI or engineer should follow this sequence:

1. Read `AGENTS.md` and the designated AI Start Here document.
2. Read the current Knowledge Index and current-session handoff.
3. Verify the live branch, HEAD, worktree/index and current repository state.
4. Identify the applicable Product Charter, System Architecture, Governance and current Mission.
5. Resolve each document's status: canonical, approved, draft, historical, superseded or unverified.
6. Read only the relevant Mission, contracts, source, tests and evidence for the assigned task.
7. Produce a scope/evidence plan before editing.
8. Stop on conflicts, missing authority, path expansion, unclear status or insufficient evidence.

README and onboarding documents must point to canonical sources rather than copy mutable Mission details. Handoff documents are snapshots, never a substitute for live Git state.

## 7. Repository quality debt and historical failures

The following known CI failures are repository documentation/quality debt, not evidence of M04 product-code failure:

- Revision 5 archive CI run #211 / ID `48848341068`;
- Revision 6 archive CI run #213 / ID `48854134082`;
- Revision 8-era branch runs #219 / ID `49291868419` and #220 / ID `49291877352`, observed failing the relative Markdown path / JSON syntax validation step.

Earlier investigations associated the Rev5/Rev6 failures with nine broken relative links in historical archive `session-77b59800-e549-4bc9-bd67-2f1313acdd69.md`. The later run failures must be re-inspected at their exact run SHA before assigning a current root cause.

Treat this as a separate repository-quality task. Do not edit historical archives, CI workflows or unrelated documents as part of WB1-M04. Re-run current CI and inspect exact failing paths before claiming the debt is still active or resolved.

## 8. Security, trading and operational invariants

- Repository development remains on `assistant/direct-development`; `main` remains Owner-controlled.
- Branch protection/ruleset enforcement has historically been UNVERIFIED; do not claim server-side enforcement without fresh evidence.
- MT5 baseline remains READ_ONLY. Signal/Shadow may not place orders.
- Demo remains NOT AUTHORIZED. LIVE remains DISABLED / LOCKED / NOT AUTHORIZED.
- No credentials, secrets, broker account data, cookies or recovery codes in prompts, logs or evidence artifacts.
- No automatic package execution, import or write from Arena/quarantine to Canonical.
- No cloud fallback, paid model fallback, billing change, MCP/plugin enablement or auto-recharge without explicit authorization.
- No force push, destructive cleanup, unreviewed migration or broad path move.

## 9. Status vocabulary

Use the project's exact evidence-oriented statuses: `VERIFIED`, `HISTORICAL`, `UNVERIFIED`, `BLOCKED`, `APPROVED`, `NOT APPROVED`, `PLANNED`, `NOT STARTED`, `NOT EXECUTED`, and `IN PROGRESS`.

A planned action is not executed. A test not run is not PASS. A technical review is not Owner approval. A public repository is not necessarily an open-source-licensed product.

## 10. Current baseline at publication

- Roadmap version: 1.0.0.
- Publication branch: `assistant/direct-development`.
- Product stage status: Stage 1 IN PROGRESS; Stages 2–6 NOT STARTED / PLANNED pending their own canonical records.
- WB1-M04: implementation NOT STARTED; Revision 8 plan NOT APPROVED pending completion and independent review.
- `qf-implementer`: NOT ENABLED.
- Spec Kit: NOT INSTALLED in the active repository; evaluation PLANNED after Stage 1.
- Repository physical restructuring: NOT STARTED; deferred pending a dedicated Mission.
- MT5: READ_ONLY; Demo NOT AUTHORIZED; LIVE DISABLED / LOCKED / NOT AUTHORIZED.

This document is a strategic roadmap and must be reconciled against live canonical sources whenever used. Update it only through a reviewed, versioned change; do not use it to silently change product scope or authority.
