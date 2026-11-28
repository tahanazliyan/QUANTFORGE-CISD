> HISTORICAL NOTICE (2026-11-28): This legacy Arena mission brief belongs to the superseded GitHub-Agent execution model. It is not authorization to run an Arena mission, write to any repository or start M-0003. Current execution is governed by the Arena Offline Workspace & Artifact Exchange Protocol and a separately approved Workbench mission.

# ARENA MISSION 1 — FOUNDATION DOCUMENTATION & GOVERNANCE

**Project:** QUANTFORGE-CISD  
**Repository:** tahanazliyan/QUANTFORGE-CISD  
**Base branch:** main  
**Working branch:** arena/mission-1-foundation  
**Mission status:** HISTORICAL / SUPERSEDED / NOT AUTHORIZED  
**Specification freeze:** NOT GRANTED  
**Implementation scope:** DOCUMENTATION ONLY

## 1. Mission objective

Create the repository foundation for QUANTFORGE-CISD: documentation structure, governance registers, schema catalog, traceability framework, test-plan structure, and an auditable completion report.

This is not authorization to invent or finalize missing trading rules. Preserve source statements and their confidence/status. Where the source package is incomplete, create an explicit OPEN ISSUE rather than filling the gap with an assumption.

## 2. Source-of-truth hierarchy

1. Explicit, latest user-approved CISD strategy definitions.
2. Project-specific QUANTFORGE-CISD master specification and versioned contracts, when supplied and verified.
3. Project-specific decision records with explicit status and approval evidence.
4. Project-specific requirements, schemas, tests, and evidence.
5. Research notes and conversation summaries, which are contextual evidence only and are not automatically approved specifications.
6. General QUANTFORGE AI / Hermes operating documents. These are not CISD strategy specifications.

If two sources conflict, do not choose silently. Record both sources, exact conflicting statements, impact, proposed resolution, and the decision authority required.

## 3. Non-negotiable controls

- Preserve every supplied decision status. PROPOSED must never become ACCEPTED by inference.
- Do not invent DEC, REQ, TEST, SCHEMA, GATE identifiers or missing registry entries.
- Do not claim tests, validation, review, or approval unless actually performed with evidence.
- Do not change user-defined strategy semantics.
- Do not create executable MQL5 or Python trading implementation in Mission 1.
- Do not connect to MT5, a broker, trading account, market data account, or external execution service.
- Do not include credentials, secrets, personal data, or broker account identifiers.
- Do not modify main and do not merge the Pull Request.
- Do not delete, rename, or overwrite existing files without documenting the exact impact and obtaining authorization.
- Do not treat a proposed directory tree as proof that the repository already contains those files.

## 4. Known project architecture context

The target product is an MT5 Expert Advisor (EA), not a standalone indicator. The EA is intended to be modular, with separate responsibilities for runtime control, market data, event detection, session/context, model evaluation, signals, risk, execution, persistence, analytics, and user interface.

The documented strategy research includes:
- Model A: classic CISD; liquidity sweep is not mandatory.
- Model B: liquidity sweep plus CISD; sweep must be validated before CISD.
- Model C: sweep, CISD, displacement, FVG, and aligned higher-timeframe structure bias.
- C1 treats MSS as optional; C2 requires MSS.
- Primary timeframe roles: H1 higher-timeframe bias, M15 setup/sweep, M5 CISD/entry; M1 is research-only in the initial research design.
- CISD confirmation is based on a closed candle close through the Origin; wick-only crossing is not confirmation.
- The documented Origin method is the Open of the first candle in the final unbroken delivery run. Doji interrupts a run.
- Risk and Execution are independent control domains. Signal logic cannot bypass risk authorization.
- Auto Trading is not authorized by this mission. Research and signal-only modes precede any deployment decision.

These bullets are a contextual summary, not a substitute for the complete versioned strategy specification. Preserve the exact detailed definitions from authoritative project sources when those sources are available.

## 5. Mission work packages

### WP-01 — Repository baseline
- Inspect the complete repository tree, default branch, branches, existing files, and recent history using available repository tools.
- Record the exact inspected commit SHA and inspection time.
- Do not infer unlisted files or branch-protection settings.
- Report any repository inspection limitation.

### WP-02 — Documentation foundation
- Create a clear documentation tree for control center, product scope, architecture, strategy, market/context, risk, execution, research/validation, operations/security, and governance.
- Create a README that explains project purpose, status, document map, and contribution rules.
- Keep project-specific documentation separate from general QUANTFORGE AI/Hermes material.

### WP-03 — Governance registers
Create templates and populate only source-verifiable records:
- Decision Register
- Requirements Register
- Conflict Register
- Open Issues Register
- Change Log
- Requirements Traceability Matrix

Keep proposed, accepted, rejected, deferred, superseded, and under-review states distinct. Preserve existing identifiers only when their source is verified. Mark uncertain identifiers as unresolved; do not renumber them.

### WP-04 — Schema foundation
- Use JSON Schema Draft 2020-12.
- Create a Schema Catalog and common conventions.
- Implement only contracts whose fields, types, units, precision, timestamps, and lifecycle are sufficiently specified by source.
- Mark incomplete contracts as DRAFT or SPECIFICATION_GAP.
- Validate every created schema with an actual validator and report validator name/version and results.
- Do not claim full schema coverage if only priority contracts are implemented.

### WP-05 — Test and acceptance foundation
- Create a test strategy covering unit, integration, deterministic replay, regression, simulation, and safety gates as appropriate.
- Map tests to requirements and decisions where identifiers are verified.
- Separate planned tests from executed tests.
- No fabricated test output.

### WP-06 — Audit and Pull Request
- Produce a repository baseline report, final tree, change inventory, schema validation report, traceability report, unresolved issues, and mission completion report.
- Commit work in logical units on this branch.
- Open a Pull Request to main.
- Do not merge.

## 6. Required document status vocabulary

Use these states precisely:
- CREATED: artifact exists.
- VALIDATED: a defined structural or technical check actually passed.
- REVIEWED: content was reviewed and the review is recorded.
- APPROVED: an authorized approval exists.
- BLOCKED: work cannot safely proceed.
- NOT_STARTED: work has not begun.
- DRAFT: content exists but is not frozen or approved.
- SPECIFICATION_GAP: source information is insufficient.

A file existing does not mean it is validated, reviewed, or approved.

## 7. Critical acceptance criteria

1. Repository baseline is recorded against an exact commit.
2. No changes are made to main.
3. No strategy semantics are invented or changed.
4. Proposed decisions remain proposed.
5. No unsupported DEC/REQ identifiers are fabricated.
6. All known conflicts and specification gaps are visible.
7. Every implemented JSON Schema passes actual Draft 2020-12 validation.
8. Every critical requirement has an acceptance criterion and verification method, or is explicitly marked as a gap.
9. Tests are labeled planned or executed accurately.
10. All generated files are internally consistent and traceable.
11. Pull Request targets main and remains unmerged.
12. Final report distinguishes created, validated, reviewed, approved, blocked, and not-started work.

## 8. Stop conditions

Stop the affected work package and report a blocker if:
- the repository source cannot be inspected adequately;
- strategy source material conflicts and no authoritative resolution exists;
- a required field or behavior would have to be invented;
- an operation would modify main or destroy existing content;
- a task requires credentials, broker access, live trading, or out-of-scope implementation.

Do not stop unrelated documentation work when a single work package is blocked.

## 9. Final response format

Report:
1. inspected commit and repository state;
2. branch and PR details;
3. files created/changed;
4. schemas actually validated and validator versions;
5. requirements and decisions with traceability coverage;
6. unresolved conflicts and specification gaps;
7. tests planned versus actually executed;
8. explicit status for each deliverable;
9. confirmation that main was not modified and PR was not merged.

**Mission boundary:** Documentation and governance foundation only. No trading implementation and no deployment authorization.
