# QUANTFORGE-CISD

**QUANTFORGE** is a local-first, evidence-driven quantitative research and controlled trading engineering platform. CISD is the initial strategy domain. The product is being organized around **QUANTFORGE Workbench**, the primary Windows desktop application.

## Current canonical direction — 2026-11-30

- Product: QUANTFORGE Workbench.
- Architecture: Local-first Modular Monolith.
- Stack direction: Python Core, PySide6 desktop UI (license review required before distribution), MQL5 platform adapter, PowerShell 7 Windows support, SQLite operational state/journal, versioned filesystem artifacts.
- Workbench capability domains (seven, as defined by Charter v1.1.0): Engineering & Repository Management; Product Intake & Warehouse; Quantitative Research; Strategy Development & Validation; MT5 Operations; Evidence, Audit & Journal; Arena Workspace & Artifact Exchange. These are bounded modules in one Local-first Modular Monolith, not seven products or microservices. The Product Master retains its separate four-group, higher-level product framing.
- Arena: isolated Workspace producer that returns structured ZIP packages. Workbench quarantines and validates outputs externally; Alice reviews the package/diff and integrates accepted files directly on assistant/direct-development.
- Local OpenHands/WSL/Docker Agent runtime: not selected; historical only.
- MT5: READ_ONLY initially. Signal-only and Shadow are non-order-submitting. Demo requires separate explicit authorization. LIVE is DISABLED / LOCKED / NOT AUTHORIZED.
- Implementation status: Workbench application and Arena ZIP importer are NOT IMPLEMENTED. Architecture approval is not implementation or validation evidence.
- Build program: QF-WB-6 v1.0.0 is OWNER APPROVED (2026-11-30); Stage 1 is READY TO START and WB1-M01 is the first bounded Mission. No runtime implementation or test is claimed.
- WB1-M01 Mission contract v1.0.0 is stored in Canonical and is READY FOR ARENA DISPATCH; Arena execution, application runtime and acceptance are NOT EXECUTED.

## Repository state

- Canonical repository: tahanazliyan/QUANTFORGE-CISD (Private).
- Default branch: main.
- Active development/integration branch: assistant/direct-development.
- Latest live `assistant/direct-development` HEAD at this checkpoint: `086cf3156f8b125b2ccc88efddf85cf34c1be889`; exact-SHA Push Run [#54](https://github.com/tahanazliyan/QUANTFORGE-CISD/actions/runs/46438244190) and existing PR #2 Run [#55](https://github.com/tahanazliyan/QUANTFORGE-CISD/actions/runs/46438259464) both completed SUCCESS on that SHA. The pre-P0-B `04fe5ecb...` / Run #45 snapshot remains historical.
- PR #30 and PR #31 are CLOSED / MERGED; PR #31 was integrated by fast-forward, without a separate merge commit.
- Retained branches: assistant/direct-development (routine development), main (owner-controlled release baseline), arena/mission-1-foundation (historical; not active development).
- PR #1 (arena/mission-1-foundation → main) and PR #2 (assistant/direct-development → main) remain OPEN and untouched; neither is authorized for merge.
- Branch-protection/ruleset enforcement is UNVERIFIED through the current GitHub integration.

## Canonical documents

| Subject | Canonical document |
|---|---|
| Product scope | [Product Master](docs/00_CONTROL_CENTER/QUANTFORGE_PRODUCT_MASTER_SPECIFICATION_FA.md) |
| Workbench product | [Workbench Product Charter](docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_PRODUCT_CHARTER_FA.md) |
| Workbench build program | [QF-WB-6 Six-Stage Build Plan](docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_SIX_STAGE_BUILD_PLAN_FA.md) — OWNER APPROVED; implementation not started |
| First Workbench Mission | [WB1-M01 Mission Brief](docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_01_FA.md) — READY FOR ARENA DISPATCH; execution not started |
| System architecture | [System Architecture](docs/00_CONTROL_CENTER/QUANTFORGE_SYSTEM_ARCHITECTURE_FA.md) |
| Company roles and authority | [Company Operating Model](docs/00_CONTROL_CENTER/QUANTFORGE_COMPANY_OPERATING_MODEL_AND_LOCAL_EVIDENCE_PIPELINE_FA.md) |
| Decisions | [Decision Register](docs/00_CONTROL_CENTER/QUANTFORGE_DECISION_REGISTER_FA.md) |
| Arena ZIP exchange | [Arena Offline Exchange Protocol](docs/00_CONTROL_CENTER/QUANTFORGE_ARENA_OFFLINE_WORKSPACE_AND_ARTIFACT_EXCHANGE_PROTOCOL_FA.md) |
| Git, PR and validation | [Development & Validation Governance](docs/00_CONTROL_CENTER/DEVELOPMENT_AND_VALIDATION_GOVERNANCE.md) |
| Repository hygiene (proposal) | [QF-REPO-002 Standard](docs/00_CONTROL_CENTER/QUANTFORGE_REPOSITORY_HYGIENE_STANDARD_FA.md) |
| Next execution sequence (proposal) | [Next Execution Roadmap](docs/00_CONTROL_CENTER/QUANTFORGE_NEXT_EXECUTION_ROADMAP_FA.md) |
| CISD engineering roadmap | [CISD Engineering Architecture & Roadmap](docs/00_CONTROL_CENTER/QUANTFORGE_CISD_ENGINEERING_ARCHITECTURE_AND_ROADMAP_FA.md) |
| Knowledge navigation | [Project Knowledge Index](docs/00_CONTROL_CENTER/QUANTFORGE_CISD_PROJECT_KNOWLEDGE_INDEX_FA.md) |
| File inventory | [File Catalog & System Map](docs/00_CONTROL_CENTER/QUANTFORGE_FILE_CATALOG_AND_SYSTEM_MAP_FA.md) |
| Current execution snapshot | [Current Session Handoff](docs/00_CONTROL_CENTER/QUANTFORGE_CISD_CURRENT_SESSION_HANDOFF_FA.md) |

## Arena delivery records

- [Arena directory](Arena/README.md): reviewed Arena delivery records and approved/sanitized post-review summaries only. Do not upload raw ZIPs or unreviewed payloads into Canonical; return Arena ZIP packages to Alice through the QUANTFORGE conversation for quarantine and independent review.

## Security and evidence principles

- No credentials, secrets, broker/account details or raw private conversation exports in Git or Arena packages.
- Arena output is untrusted; no automatic execution or direct canonical promotion.
- Every validation claim identifies its exact source commit, tool/runtime, input identity, command, exit code, logs, result and limitations.
- A commit is not a test; a passing test is not trading authorization.
- Routine work is committed directly to assistant/direct-development under QF-GOV-002; do not create task branches or routine PRs. No direct push to main. A PR to main is opened only after Taha explicitly authorizes a release candidate, with a successful repository-quality Check for its exact SHA and explicit owner release approval.
- LIVE trading remains unauthorized.

## Entry point

Start with [AI Start Here & Operating Protocol](docs/00_CONTROL_CENTER/AI_START_HERE_AND_OPERATING_PROTOCOL_FA.md), then read the [Knowledge Index](docs/00_CONTROL_CENTER/QUANTFORGE_CISD_PROJECT_KNOWLEDGE_INDEX_FA.md) and [Current Session Handoff](docs/00_CONTROL_CENTER/QUANTFORGE_CISD_CURRENT_SESSION_HANDOFF_FA.md). The root [Next-Room Prompt](00_QUANTFORGE_NEXT_ROOM_PROMPT_FA.md) is navigation only and does not override canonical documents.

## QF-REPO-001 baseline integration checkpoint (historical; interim status superseded) — 2026-11-28

> Historical snapshot only. The interim IN PROGRESS / NOT COMPLETE status recorded below was superseded by the explicit Owner disposition in the later closure section.

- QF-REPO-001 PR #30 merged into assistant/direct-development at 1a81f83ec12429cda774a885d576e1d970342d3d.
- The post-merge merge Tree contains 146 blobs and 16 directories (162 entries; not truncated).
- 29 obsolete branch refs were deleted in a separately audited cleanup; the retained long-lived refs are assistant/direct-development, main and arena/mission-1-foundation.
- QF-REPO-001 remains IN PROGRESS / NOT COMPLETE: effective repository security enforcement and full semantic/link second-pass checks remain unresolved.
- Workbench and Arena ZIP importer remain NOT IMPLEMENTED.
- See QF_REPO_001_POST_MERGE_VERIFICATION.md under docs/10_REPOSITORY_GOVERNANCE/EVIDENCE/QF-REPO-001/ for the detailed evidence record.

## Repository quality CI — 2026-11-28

- Pushes to `assistant/direct-development` and pull requests targeting `main` run the repository-quality job.
- The workflow validates Markdown/HTML local targets and anchors, JSON syntax, and runs 15 standard-library unit tests. External HTTP(S) references are counted but not fetched.
- Least privilege: `contents: read`, immutable `actions/checkout` SHA, `persist-credentials: false`, one 5-minute Ubuntu job.
- Direct-push Check Run for validator enhancement commit e20d0b2adb54833316b44fd24d565a8e2a08e910: [Run #46125210837](https://github.com/tahanazliyan/QUANTFORGE-CISD/actions/runs/46125210837), completed SUCCESS.
- The pre-existing open PR #2 to main also triggered [Run #46125215492](https://github.com/tahanazliyan/QUANTFORGE-CISD/actions/runs/46125215492), completed SUCCESS on the same SHA; no new PR was created.
- The check reports 28 external HTTP(S) references but does not fetch them. It does not validate external URL reachability, JSON Schema semantics, application runtime, CISD strategy behavior, SAST or dependency vulnerabilities.
- Alice's internal review is not a separate GitHub Approval; CI is a distinct automated control. A passing Check is not trading authorization.

## Historical live repository checkpoint — 2026-11-28 (superseded by the 2026-11-29 checkpoint below)

- Latest exact-SHA second-pass audit source: `2ee47170d6c67e00a86933dad3b20a864b3ceb2f` on `assistant/direct-development`.
- Later documentation/evidence sync HEAD: `44f30f796e055610c8a12f93a44308f74269332e` (parent 7185d5a6...); its exact-SHA Push/PR Checks both passed.
- Recursive Tree at tested package HEAD: 154 blobs, 20 directories, 174 entries, 3,219,607 bytes, `truncated=false`.
- Branch refs: `assistant/direct-development`, `main`, and historical `arena/mission-1-foundation`; exactly three refs. PR #1 and #2 remain OPEN to `main`; PR #31 is CLOSED / MERGED by fast-forward.
- `main` remains unchanged at `2cfe5ce1151132b0f4874fb70b87c3206d8543ca`.
- Latest exact-SHA repository-quality Push Run [#46127940146](https://github.com/tahanazliyan/QUANTFORGE-CISD/actions/runs/46127940146) and existing PR #2 Run [#46127944462](https://github.com/tahanazliyan/QUANTFORGE-CISD/actions/runs/46127944462) both completed SUCCESS.
- Source-checkpoint CI: 96 Markdown; 17 local targets; 0 missing; 0 invalid anchors; 0 raw HTML href/src; 11 JSON; 19 unit tests PASS. Push Run 46161917501 and existing PR #2 Run 46161922276 both SUCCESS on exact SHA 84376fa4f4dfdad6b0ba514f97ad4d13e3f20f67.
- External URL audit classified 112 occurrences / 80 unique resources. Per-URL outcomes are recorded in QF_EXTERNAL_URL_AUDIT_RESULTS.json; inaccessible sources retain UNVERIFIED statuses.
- Branch protection / Rulesets server-side enforcement remains UNVERIFIED; the Rulesets API returned 403 because GitHub requires Pro or public visibility for this private repository. No security setting was changed.
- QF-REPO-001 remains IN PROGRESS / NOT COMPLETE. Workbench and Arena ZIP importer remain NOT IMPLEMENTED. MT5 remains READ_ONLY; Demo NOT AUTHORIZED; LIVE DISABLED / LOCKED / NOT AUTHORIZED.
- This section supersedes the older e20d0b2... repository-quality snapshot above; earlier content remains historical evidence.

## Historical QF-REPO-001 second-pass status — 2026-11-28 (superseded by Owner disposition)

- Active Company/Workbench/Arena/Governance/LOC documents reconciled; Decision Register v1.14.4 (48 unique IDs); LOC-0 old Arena fork/PR route marked historical/superseded.
- All 80 external resources classified; four historical personal Arena PR links are source-not-found/unverified, not assumed deleted.
- QF-REPO-001 is READY FOR OWNER DISPOSITION — NOT COMPLETE while AC-010 remains BLOCKED / UNVERIFIED. No security setting or plan changed.
- Workbench application and Arena ZIP importer remain NOT IMPLEMENTED; CISD Strategy remains DRAFT / NOT APPROVED; MT5 READ_ONLY; Demo NOT AUTHORIZED; LIVE DISABLED / LOCKED / NOT AUTHORIZED.

## Historical final QF-REPO-001 pre-disposition checkpoint — 2026-11-28 (superseded by Owner disposition)

- Tested audit package HEAD: `84376fa4f4dfdad6b0ba514f97ad4d13e3f20f67`.
- External resource audit: 112 occurrences / 80 unique resources, individually classified in `QF_EXTERNAL_URL_AUDIT_RESULTS.json`.
- Current acceptance: READY FOR OWNER DISPOSITION / NOT COMPLETE. AC-010 remains BLOCKED / UNVERIFIED because current Branch API summaries report protected=false and effective Rulesets cannot be read under the private-repository plan restriction.
- No security setting, plan, repository visibility or permission was changed. main remains owner-controlled; PR #1 and #2 remain OPEN and untouched.

## QF-REPO-001 closure — Owner-accepted limitation — 2026-11-28

- QF-REPO-001 is **COMPLETE WITH OWNER-ACCEPTED LIMITATION** after the Project Owner explicitly submitted `AC-010 OWNER-DISPOSITION: ACCEPTED WITH LIMITATION`.
- AC-010 is **OWNER-DISPOSITIONED / ACCEPTED LIMITATION**, not a technical PASS. Effective server-side Branch Protection / Rulesets enforcement remains **UNVERIFIED**.
- The owner decision record is `docs/10_REPOSITORY_GOVERNANCE/EVIDENCE/QF-REPO-001/QF_REPO_001_OWNER_DISPOSITION_2026-11-28.md` (EV-09); see Acceptance Report §17.
- No GitHub plan, repository visibility, branch protection, Rulesets, permission or security setting changed. `main` remains owner-controlled; PR #1/#2 remain OPEN and unmerged.
- Workbench and Arena ZIP importer remain NOT IMPLEMENTED; CISD Strategy remains DRAFT / NOT APPROVED; MT5 READ_ONLY; Demo NOT AUTHORIZED; LIVE DISABLED / LOCKED / NOT AUTHORIZED.

## Repository stewardship and next execution — 2026-11-28

- [QF-REPO-002 Repository Hygiene Standard](docs/00_CONTROL_CENTER/QUANTFORGE_REPOSITORY_HYGIENE_STANDARD_FA.md): DRAFT / OWNER APPROVAL REQUIRED.
- [Next Execution Roadmap](docs/00_CONTROL_CENTER/QUANTFORGE_NEXT_EXECUTION_ROADMAP_FA.md): DRAFT / OWNER REVIEW REQUIRED; includes a detailed plan and a compressed technical dependency path.
- Neither draft changes QF-GOV-002, Product Master, Strategy approval, repository security settings, permissions, branch policy or trading authorization.
- Until Taha approves the standard, it is a prepared proposal, not an enforced repository rule.


## Pre-change repository checkpoint — 2026-11-29

- Live assistant/direct-development HEAD: 04fe5ecb2312d58f65773e19ce621a60fdaa1516; comparison with the recorded baseline is identical (0 ahead / 0 behind).
- Current inventory snapshot at that HEAD: Tree 6e59a04d217267f2ca11cbe77ea2a1d0dcce570d; 157 tracked blobs, 20 directory entries, 177 total entries; truncated=false.
- main remains at 2cfe5ce1151132b0f4874fb70b87c3206d8543ca. Branch inventory: assistant/direct-development, main and historical arena/mission-1-foundation.
- PR #1 and PR #2 are OPEN and unmerged; neither is authorized for merge. No branch or PR was created by this checkpoint.
- Existing PR-triggered repository-quality Run #45 completed SUCCESS on the exact HEAD SHA. The current combined-status endpoint returned no status entries; the workflow-run record and job were directly checked.
- QF-REPO-001: COMPLETE WITH OWNER-ACCEPTED LIMITATION; AC-010 remains UNVERIFIED as a technical control.
- QF-REPO-002 remains DRAFT / OWNER APPROVAL REQUIRED. Next Execution Roadmap remains DRAFT / OWNER REVIEW REQUIRED.
- Workbench and Arena ZIP importer remain NOT IMPLEMENTED. CISD Strategy Specification remains DRAFT / NOT APPROVED. MT5 READ_ONLY; Demo NOT AUTHORIZED; LIVE DISABLED / LOCKED / NOT AUTHORIZED.


## P0-B documentation synchronization checkpoint — 2026-11-30

This is the verified source checkpoint immediately before the final documentation closeout commit. The resulting closeout commit is documentation-only and changes existing paths only; always re-read the live branch HEAD before subsequent work.


- Pre-closeout source HEAD: `bb3787ae40fd490ba6140de454c2278e03e8076b` on `assistant/direct-development`; source Tree SHA: `8f7ee20204c4da284a8bc80e0e859a640e16a7fc`.
- Recursive source inventory: 177 entries (157 blobs, 20 directories), 3,303,863 bytes, `truncated=false`.
- Branch refs: `assistant/direct-development`, `main`, and historical `arena/mission-1-foundation`.
- `main` remained at `2cfe5ce1151132b0f4874fb70b87c3206d8543ca`.
- PR #1: OPEN / unmerged; `arena/mission-1-foundation` → `main`; head `bd3de8d379b81a5872c2315ef863c2641a031dd1`.
- PR #2: OPEN / unmerged; `assistant/direct-development` → `main`; head `bb3787ae40fd490ba6140de454c2278e03e8076b`.
- Comparison against the pre-P0-B source `04fe5ecb2312d58f65773e19ce621a60fdaa1516`: 3 commits ahead / 0 behind. The sequence is `b460c98b8bbb703ff596527869442bdae884dfb3`, `c7b88bcf0a9e383cc33131c151d7715b7c7017e0`, `bb3787ae40fd490ba6140de454c2278e03e8076b`.
- No branch, PR, merge, `main` update, repository setting, permission or security configuration was changed by this closeout.


- Push Run #50 (ID `46293300682`) and existing PR #2 Run #51 (ID `46293306456`) both completed SUCCESS on exact source SHA `bb3787ae40fd490ba6140de454c2278e03e8076b`.
- Push job `repository-quality`: `141441530653`; PR job: `141441548467`; all reported steps completed SUCCESS.
- Run #50 repository validation: 99 Markdown files; 23 relative Markdown/HTML targets; 0 missing targets; 0 invalid anchors; 0 raw HTML href/src targets; 11 JSON files parsed; 0 invalid JSON; 19 unit tests passed.
- Offline external-resource inventory counted 118 HTTP(S) targets; the inventory job reported `NETWORK REQUESTS: NONE`. This is not external URL reachability verification.

- P0-B documentation synchronization covers README, Project Knowledge Index, File Catalog & System Map, and Current Session Handoff. AI Start Here v1.3.0 was reviewed and retained unchanged because its boot sequence and QF-GOV-002 direct-development rules remain aligned.
- P0-B status: **COMPLETE WITH DOCUMENTED FOLLOW-UP** for the defined synchronization scope. QF-REPO-002 remains DRAFT / OWNER APPROVAL REQUIRED; the Next Execution Roadmap remains DRAFT / OWNER REVIEW REQUIRED.
- Follow-up resolution: the Roadmap v0.1.1 upstream references and source baseline were refreshed in commit `086cf3156f8b125b2ccc88efddf85cf34c1be889`. The Roadmap remains DRAFT / OWNER REVIEW REQUIRED; this documentation update does not approve or activate it.
- QF-REPO-001 remains COMPLETE WITH OWNER-ACCEPTED LIMITATION. Effective server-side Branch Protection / Rulesets enforcement remains UNVERIFIED, not a technical PASS.
- Workbench executable and Arena ZIP importer remain NOT IMPLEMENTED. CISD Strategy Specification remains DRAFT / NOT APPROVED. MT5 remains READ_ONLY; Demo NOT AUTHORIZED; LIVE DISABLED / LOCKED / NOT AUTHORIZED.


## Current repository checkpoint — post-Roadmap reference refresh (2026-11-30)

- Live source checkpoint: `assistant/direct-development` @ `086cf3156f8b125b2ccc88efddf85cf34c1be889`; Tree `f963abca7a126f5867d8e294627e174d0ad97ad4`; recursive inventory 177 entries / 157 blobs / 20 directories / 3,322,130 blob bytes; `truncated=false`.
- File types: 99 Markdown, 11 JSON, 31 Python, 11 PowerShell, 1 YAML, 1 SVG, 2 TXT and 1 `.gitignore`.
- `main` remains unchanged at `2cfe5ce1151132b0f4874fb70b87c3206d8543ca`. The three branch refs are `assistant/direct-development`, `main` and historical `arena/mission-1-foundation`.
- PR #1 (`arena/mission-1-foundation` → `main`) and PR #2 (`assistant/direct-development` → `main`) remain OPEN / UNMERGED. Neither is authorized for merge.
- Push Run #54 (`46438244190`) and existing PR #2 Run #55 (`46438259464`) both completed SUCCESS on exact HEAD `086cf315...`.
- QF-REPO-001 remains COMPLETE WITH OWNER-ACCEPTED LIMITATION. Branch summaries report `protected=false`; detailed branch-protection access returned 403 and the Rulesets endpoint returned 403 because GitHub Pro or public visibility is required. Effective server-side enforcement remains UNVERIFIED.
- P0-B synchronization is COMPLETE WITH DOCUMENTED FOLLOW-UP for its defined scope. The Roadmap reference/baseline follow-up is now resolved; QF-REPO-002 remains DRAFT / OWNER APPROVAL REQUIRED and Roadmap v0.1.1 remains DRAFT / OWNER REVIEW REQUIRED.
- Active CISD technical work remains Authority & Calendar Closure: Stage 1 is REVIEWED / EXIT BLOCKED; Stage 2 is IN_PROGRESS; Steps 2.3 Lifecycle and 2.4 Scope Applicability are COMPLETE AS DESIGN REVIEW ONLY / PROPOSED / NON-NORMATIVE; next is Step 2.5 Local-Time Grammar.
- Workbench and Arena ZIP importer remain NOT IMPLEMENTED; CISD Strategy Specification remains DRAFT / NOT APPROVED; MT5 READ_ONLY; Demo NOT AUTHORIZED; LIVE DISABLED / LOCKED / NOT AUTHORIZED.

This checkpoint records the exact pre-closeout source state. The documentation-only commit that updates this checkpoint is discoverable as the next child commit on `assistant/direct-development`; always re-read the branch ref before a subsequent write.


## CISD design checkpoint — Authority & Calendar Closure Step 2.3 (2026-11-30)

- Step 2.3 — Closure evidence lifecycle, correction, cancellation and revocation: COMPLETE AS DESIGN REVIEW ONLY / PROPOSED / NON-NORMATIVE.
- Calendar Closure Proposal v0.2.0 §15 and the canonical checklist record semantic distinctions, point-in-time rules, append-only lineage, conflict cases and future Golden Vector families.
- No JSON Schema, Resolver, hash recipe, canonicalization, migration code or executable implementation was changed. No local validation or engineering Gate was advanced.
- AUTH-OPEN-01..12 remain OPEN where recorded; revocation-source/key-compromise policy and cross-issuer/cardinality policy remain unresolved.
- Next technical design action: Stage 2 / Step 2.4 — Scope Applicability. Stage 2 remains IN_PROGRESS; Contract Freeze and implementation are not authorized.


## CISD design checkpoint — Authority & Calendar Closure Step 2.4 (2026-11-30)

- Step 2.4 — Calendar scope applicability and exact matching: COMPLETE AS DESIGN REVIEW ONLY / PROPOSED / NON-NORMATIVE.
- Calendar Closure Proposal v0.3.0 §16 and checklist §16 record candidate exact matching for feed, venue/market, instrument/class and timeframe, separate effective-time and knowledge-time checks, and explicit handling of missing/ambiguous scope.
- The current schema does not expose a distinct `market_id`; `domain` remains opaque. Source-feed/venue singular/plural forms, instrument-ID/class semantics and absent `effective_to` remain open. ISO 10383 MIC and ISO 10962 CFI are research references only; no identifier adoption was made.
- No Schema, Resolver, hash recipe, identity mapping, migration code or executable implementation was changed. No local validation or engineering Gate was advanced.
- Next technical design action: Stage 2 / Step 2.6 — Timezone Binding. Stage 2 remains IN_PROGRESS; Contract Freeze and implementation remain unauthorized.


## CISD design checkpoint — Authority & Calendar Closure Step 2.5 (2026-11-30)

- Step 2.5 — Local-time grammar, precision and representation: COMPLETE AS DESIGN REVIEW ONLY / PROPOSED / NON-NORMATIVE.
- Calendar Closure Proposal v0.4.0 §17 and checklist §17 distinguish recurring minute-precision `HH:mm`, candidate date-aware whole-second local closure endpoints, and canonical UTC instants.
- Local values are Calendar-bound, not floating; no offset, `Z`, host timezone, silent rounding or truncation is inferred. DST resolution, interval semantics and UTC derivation remain later Stage 2 steps.
- RFC 5545, RFC 3339 and RFC 9557 are comparison references only; no serialization or external resolver policy is adopted.
- No JSON Schema, Resolver, hash recipe, migration code or executable implementation was changed. No local validation or engineering Gate was advanced.
- Next technical design action: Stage 2 / Step 2.7 — DST Fold/Gap Semantics. Stage 2 remains IN_PROGRESS; Contract Freeze and implementation remain unauthorized.


## CISD design checkpoint — Authority & Calendar Closure Step 2.6 (2026-11-30)

- Step 2.6 — Exact Calendar timezone, tzdb artifact and resolver binding: COMPLETE AS DESIGN REVIEW ONLY / PROPOSED / NON-NORMATIVE.
- Calendar Closure Proposal v0.5.0 §18 and checklist §18 separate the IANA timezone key, upstream tzdb release, exact consumed data-artifact SHA-256, resolver ID/version and versioned TimeRule references.
- No host/system timezone or latest installed tzdata fallback is permitted. The current schema does not pin the resolver executable/build hash; that remains a runtime evidence gap.
- IANA release 2026f (27 October 2026) is a research snapshot, not a mandatory QUANTFORGE Calendar selection. No tzdb package or resolver was selected.
- No JSON Schema, Resolver, hash recipe, migration code, host setting or executable implementation was changed. No local validation or engineering Gate was advanced.
- Next technical design action: Stage 2 / Step 2.7 — DST Fold/Gap Semantics. Stage 2 remains IN_PROGRESS; Contract Freeze and implementation remain unauthorized.
