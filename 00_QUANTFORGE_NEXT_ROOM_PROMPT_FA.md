# QUANTFORGE — Next-Room Continuation Prompt

- Document ID: QF-NEXT-ROOM-PROMPT-001
- Version: 1.4.0
- Status: ACTIVE NAVIGATION / CONTINUATION PROMPT
- Updated: 2026-11-28
- Repository: tahanazliyan/QUANTFORGE-CISD
- Integration branch: assistant/direct-development

## 1. Mission

Continue QUANTFORGE under the canonical governance system. First complete QF-REPO-001, the Canonical Repository Integrity & Governance Alignment mission. Do not start Workbench implementation until the canonical documentation PR is reviewed and accepted and Taha/Alice agree on the first implementation mission.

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

At the 2026-11-28 baseline audit:
- Repository visibility: Private.
- Default branch: main.
- Integration branch: assistant/direct-development.
- Integration HEAD: ae6d85dd96cd7856a47ff33eb874c3e2a9a34f29.
- Recursive Tree: 136 files, 13 directories, 149 entries, not truncated.
- PR #1 and #2 were OPEN and both targeted main. Do not alter them.
- Branch-protection/ruleset state was UNVERIFIED because the GitHub API returned 403.
- The QF-REPO-001 audit branch is audit/qf-repo-001-20261128. Fetch its live HEAD and PR state before continuing.

## 9. Immediate next action

Review PR #30 and complete the remaining QF-REPO-001 acceptance checks. PR #30 was last verified with head 9c4d1ad1088a94663c62dc000c3958fbb9509099 and base assistant/direct-development at ae6d85dd96cd7856a47ff33eb874c3e2a9a34f29; re-fetch both refs before acting because this prompt may itself be updated in the PR. Do not merge while effective branch-protection/ruleset controls remain UNVERIFIED. After PR acceptance, refresh the Current Session Handoff and File Catalog, then define the first Workbench implementation mission.

The head SHA above is the last verified checkpoint before this prompt's metadata refresh commit. Re-fetch the live PR and branch refs before any operation.


The head SHA above is the last verified checkpoint before this final metadata refresh commit. Re-fetch the live PR and branch refs before any operation.
