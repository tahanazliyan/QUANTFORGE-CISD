# QUANTFORGE — Next-Room Continuation Prompt

- Document ID: QF-NEXT-ROOM-PROMPT-001
- Version: 1.8.0
- Status: ACTIVE NAVIGATION / CONTINUATION PROMPT
- Updated: 2026-11-28
- Repository: tahanazliyan/QUANTFORGE-CISD
- Integration branch: assistant/direct-development

## 1. Mission

Continue QUANTFORGE under the canonical governance system. PR #30 has been merged. Complete the QF-REPO-001 post-merge evidence synchronization and remaining acceptance checks before starting Workbench implementation. Do not mark QF-REPO-001 complete while AC-010 is UNVERIFIED or the remaining semantic/link audits are incomplete. Define the first Workbench implementation mission only after the remaining acceptance gates are resolved or explicitly owner-dispositioned.

## 2. Mandatory boot sequence

1. Read AI_START_HERE_AND_OPERATING_PROTOCOL_FA.md.
2. Read QUANTFORGE_CISD_PROJECT_KNOWLEDGE_INDEX_FA.md.
3. Read QUANTFORGE_CISD_CURRENT_SESSION_HANDOFF_FA.md.
4. Fetch the live repository metadata, branch refs, recursive Tree and PR inventory. Never assume a historical SHA is current.
5. Read Product Master, Workbench Product Charter, System Architecture, Company Operating Model, Decision Register, Arena Offline Exchange Protocol and Development & Validation Governance.
6. Read only the strategy, schema, requirements and validation documents relevant to the next task.
7. Treat README and this prompt as navigation only, not independent sources of technical authority.

## 3. Roles and authority

- Taha is Project Owner / Product Owner and final authority for product scope, capital, accounts, brokers, Demo, LIVE and material security/permission expansion.
- Alice is CTO / Chief Architect / Technical Authority and owns technical architecture, bounded implementation decisions, independent review and eligible GitHub PR lifecycle under QF-GOV-001.
- Arena Workspace is an engineering/research producer. It receives scoped inputs and returns ZIP packages. It has no GitHub write, approval, merge or canonical promotion authority.
- Workbench is the intended local application for package intake, validation, repository management, research, MT5 integration and evidence/journal workflows.

## 4. Selected product architecture

QUANTFORGE Workbench is the primary Windows desktop product with four domains:
1. Engineering & Repository Management.
2. Quantitative Research.
3. Trading Operations.
4. Evidence, Audit & Journal.

Selected stack direction: Local-first Modular Monolith, Python Core, PySide6 UI subject to license review, MQL5 adapter, PowerShell 7 host support, SQLite operational state/journal and versioned filesystem artifacts.

Workbench, its UI, Arena ZIP importer, backtest product integration and MT5 adapter are NOT IMPLEMENTED unless exact commit-bound evidence says otherwise.

## 5. Arena execution workflow

Arena Workspace → structured ZIP → Workbench quarantine → manifest/hash/path validation → safe extraction → operator-authorized isolated feature branch → PR to assistant/direct-development → Alice review → approved promotion to canonical paths.

Never auto-execute Arena payloads. Never push directly to main or assistant/direct-development. No secrets or credentials in inputs or outputs. The owner accepts the stated Workspace capacity of 10,000 files / 128.0 MB without additional capacity testing; do not claim independent capacity verification.

## 6. Trading and safety boundaries

- CISD Strategy Specification remains DRAFT / NOT APPROVED unless the live canonical document says otherwise.
- MT5 begins READ_ONLY.
- Signal-only and Shadow do not submit orders.
- Paper simulation is not the same as broker Demo.
- Demo requires separate explicit owner authorization and a risk-controlled profile.
- LIVE remains DISABLED / LOCKED / NOT AUTHORIZED.
- No architecture document, successful build, compile or backtest authorizes live trading.

## 7. Retired workflows

The prior Arena GitHub Agent / personal fork / cross-fork PR execution model is SUPERSEDED for the current workflow. The former three-session M-0003..M-0005 program is historical and not an active execution authorization.

The OpenHands / WSL / Docker / local-LLM runtime evaluation is RETIRED from the active roadmap. Do not enable Windows features, install Docker/OpenHands, or restart the host for that workstream. No local Agent runtime is selected.

## 8. Current repository checkpoint

Live-verified 2026-11-28:
- Repository: tahanazliyan/QUANTFORGE-CISD (Private).
- Default branch: main.
- Integration branch: assistant/direct-development @ 1a81f83ec12429cda774a885d576e1d970342d3d.
- PR #30 is CLOSED / MERGED at that exact commit.
- Controlled cleanup removed 29 obsolete branch refs. The retained long-lived refs are assistant/direct-development, main and arena/mission-1-foundation.
- Temporary documentation review branch: audit/qf-repo-001-postmerge-20261128.
- PR #31: OPEN / unmerged, targeting assistant/direct-development. At last checkpoint before this prompt refresh its head was a07bebe7a20c7a3827273193b71d9f69cf2355df; it was 12 commits ahead / 0 behind, 15 changed paths, 862 additions / 62 deletions.
- PR #31's latest Check Run #5 is completed / success: https://github.com/tahanazliyan/QUANTFORGE-CISD/actions/runs/46120068502. It checked 96 Markdown files, 17 relative targets, 10 JSON files, 0 missing paths, 0 invalid JSON and six unit tests.
- The workflow uses contents:read only; a real PR-triggered Check Run now exists.
- PR #31 still has no submitted GitHub Review and no requested reviewer; connected GitHub identity is the PR author, so no self-approval was submitted.
- PR #1 and PR #2 remain OPEN and target main; do not alter them.
- Branch-protection/ruleset enforcement remains UNVERIFIED because the GitHub API returned 403.
- QF-REPO-001 remains IN PROGRESS / NOT COMPLETE; semantic/anchor/external URL audits and AC-010 remain open.
- Workbench application and Arena ZIP importer remain NOT IMPLEMENTED.
- LIVE remains DISABLED / LOCKED / NOT AUTHORIZED.

## 9. Immediate next action

1. Obtain a genuine independent GitHub review for PR #31 from a separate trusted reviewer identity if formal approval is required by the project's release workflow.
2. Keep the existing successful repository-quality Check Run green and ensure subsequent PR commits trigger the single PR check.
3. Complete Markdown heading-anchor, HTML href/src and external URL validation, plus the semantic/version/provenance second-pass audit.
4. Resolve or formally owner-disposition AC-010. Effective branch-protection/ruleset enforcement is not VERIFIED.
5. Keep PR #31 targeted only at assistant/direct-development. Do not merge to main.
6. Keep QF-REPO-001 IN PROGRESS until remaining acceptance gates are resolved or formally accepted by the proper authority.
7. Only then define a bounded first Workbench implementation mission.
