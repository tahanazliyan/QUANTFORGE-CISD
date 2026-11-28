# QUANTFORGE-CISD

**QUANTFORGE** is a local-first, evidence-driven quantitative research and controlled trading engineering platform. CISD is the initial strategy domain. The product is being organized around **QUANTFORGE Workbench**, the primary Windows desktop application.

## Current canonical direction — 2026-11-28

- Product: QUANTFORGE Workbench.
- Architecture: Local-first Modular Monolith.
- Stack direction: Python Core, PySide6 desktop UI (license review required before distribution), MQL5 platform adapter, PowerShell 7 Windows support, SQLite operational state/journal, versioned filesystem artifacts.
- Capability domains: Engineering & Repository Management; Quantitative Research; Trading Operations; Evidence, Audit & Journal.
- Arena: isolated Workspace producer that returns structured ZIP packages. Workbench quarantines, validates and stages outputs; Alice independently reviews the GitHub PR.
- Local OpenHands/WSL/Docker Agent runtime: not selected; historical only.
- MT5: READ_ONLY initially. Signal-only and Shadow are non-order-submitting. Demo requires separate explicit authorization. LIVE is DISABLED / LOCKED / NOT AUTHORIZED.
- Implementation status: Workbench application and Arena ZIP importer are NOT IMPLEMENTED. Architecture approval is not implementation or validation evidence.

## Repository state

- Canonical repository: tahanazliyan/QUANTFORGE-CISD (Private).
- Default branch: main.
- Active development/integration branch: assistant/direct-development.
- Integration HEAD after PR #30 merge, verified 2026-11-28: 1a81f83ec12429cda774a885d576e1d970342d3d.
- PR #30 is CLOSED / MERGED; the merge commit is the current integration HEAD.
- After controlled cleanup, the three retained long-lived refs are assistant/direct-development, main and arena/mission-1-foundation. A temporary documentation review branch may exist while a post-merge PR is open.
- Open PR #1 (arena/mission-1-foundation → main) and PR #2 (assistant/direct-development → main) remain untouched and must not be changed without a separate decision.
- Branch-protection/ruleset enforcement is UNVERIFIED through the current GitHub integration.

## Canonical documents

| Subject | Canonical document |
|---|---|
| Product scope | [Product Master](docs/00_CONTROL_CENTER/QUANTFORGE_PRODUCT_MASTER_SPECIFICATION_FA.md) |
| Workbench product | [Workbench Product Charter](docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_PRODUCT_CHARTER_FA.md) |
| System architecture | [System Architecture](docs/00_CONTROL_CENTER/QUANTFORGE_SYSTEM_ARCHITECTURE_FA.md) |
| Company roles and authority | [Company Operating Model](docs/00_CONTROL_CENTER/QUANTFORGE_COMPANY_OPERATING_MODEL_AND_LOCAL_EVIDENCE_PIPELINE_FA.md) |
| Decisions | [Decision Register](docs/00_CONTROL_CENTER/QUANTFORGE_DECISION_REGISTER_FA.md) |
| Arena ZIP exchange | [Arena Offline Exchange Protocol](docs/00_CONTROL_CENTER/QUANTFORGE_ARENA_OFFLINE_WORKSPACE_AND_ARTIFACT_EXCHANGE_PROTOCOL_FA.md) |
| Git, PR and validation | [Development & Validation Governance](docs/00_CONTROL_CENTER/DEVELOPMENT_AND_VALIDATION_GOVERNANCE.md) |
| CISD engineering roadmap | [CISD Engineering Architecture & Roadmap](docs/00_CONTROL_CENTER/QUANTFORGE_CISD_ENGINEERING_ARCHITECTURE_AND_ROADMAP_FA.md) |
| Knowledge navigation | [Project Knowledge Index](docs/00_CONTROL_CENTER/QUANTFORGE_CISD_PROJECT_KNOWLEDGE_INDEX_FA.md) |
| File inventory | [File Catalog & System Map](docs/00_CONTROL_CENTER/QUANTFORGE_FILE_CATALOG_AND_SYSTEM_MAP_FA.md) |
| Current execution snapshot | [Current Session Handoff](docs/00_CONTROL_CENTER/QUANTFORGE_CISD_CURRENT_SESSION_HANDOFF_FA.md) |

## Security and evidence principles

- No credentials, secrets, broker/account details or raw private conversation exports in Git or Arena packages.
- Arena output is untrusted; no automatic execution or direct canonical promotion.
- Every validation claim identifies its exact source commit, tool/runtime, input identity, command, exit code, logs, result and limitations.
- A commit is not a test; a passing test is not trading authorization.
- No direct push to main or assistant/direct-development. Use isolated feature branches and reviewable PRs.
- LIVE trading remains unauthorized.

## Entry point

Start with [AI Start Here & Operating Protocol](docs/00_CONTROL_CENTER/AI_START_HERE_AND_OPERATING_PROTOCOL_FA.md), then read the [Knowledge Index](docs/00_CONTROL_CENTER/QUANTFORGE_CISD_PROJECT_KNOWLEDGE_INDEX_FA.md) and [Current Session Handoff](docs/00_CONTROL_CENTER/QUANTFORGE_CISD_CURRENT_SESSION_HANDOFF_FA.md). The root [Next-Room Prompt](00_QUANTFORGE_NEXT_ROOM_PROMPT_FA.md) is navigation only and does not override canonical documents.

## Latest governance checkpoint — 2026-11-28

- QF-REPO-001 PR #30 merged into assistant/direct-development at 1a81f83ec12429cda774a885d576e1d970342d3d.
- The post-merge merge Tree contains 146 blobs and 16 directories (162 entries; not truncated).
- 29 obsolete branch refs were deleted in a separately audited cleanup; the retained long-lived refs are assistant/direct-development, main and arena/mission-1-foundation.
- QF-REPO-001 remains IN PROGRESS / NOT COMPLETE: effective repository security enforcement and full semantic/link second-pass checks remain unresolved.
- Workbench and Arena ZIP importer remain NOT IMPLEMENTED.
- See QF_REPO_001_POST_MERGE_VERIFICATION.md under docs/10_REPOSITORY_GOVERNANCE/EVIDENCE/QF-REPO-001/ for the detailed evidence record.

## Repository quality CI — 2026-11-28

- Pull requests to `assistant/direct-development` run the repository-quality job.
- The workflow checks simple relative Markdown target paths and JSON syntax, then runs six standard-library unit tests.
- Least privilege: `contents: read`, immutable `actions/checkout` SHA, `persist-credentials: false`, one 5-minute Ubuntu job.
- First successful final PR Check Run: [Run #5](https://github.com/tahanazliyan/QUANTFORGE-CISD/actions/runs/46120068502).
- This check does not validate anchors, HTML links, external URLs, JSON Schema semantics, application runtime, CISD strategy behavior, SAST or dependency vulnerabilities.
- A passing CI check is not an independent code review or trading authorization.
