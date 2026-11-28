# QUANTFORGE — Next-Room Continuation Prompt

- Document ID: QF-NEXT-ROOM-PROMPT-001
- Version: 1.19.0
- Status: ACTIVE NAVIGATION / CONTINUATION PROMPT
- Updated: 2026-11-28
- Repository: tahanazliyan/QUANTFORGE-CISD
- Integration branch: assistant/direct-development

## 1. Mission

Continue QUANTFORGE under the canonical governance system. QF-REPO-001 is COMPLETE WITH OWNER-ACCEPTED LIMITATION. Two repository stewardship documents are now prepared for Owner review: QF-REPO-002 Repository Hygiene Standard v0.1.0 and Next Execution Roadmap v0.1.0. Both are DRAFT and not active normative policy or mission authorization until Taha approves them. AC-010 server-side enforcement remains UNVERIFIED; no security, plan, visibility, permission or main changes are authorized.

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
- Alice is CTO / Chief Architect / Technical Authority and owns technical architecture, bounded implementation decisions, internal technical review and routine direct integration under QF-GOV-002. QF-GOV-001 applies only to exceptional PRs explicitly authorized by Taha.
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

Arena Workspace → structured ZIP → Workbench external quarantine → manifest/hash/path/size validation → safe extraction → Alice technical review and diff inspection → direct integration on assistant/direct-development → push-triggered repository-quality Check.

Never auto-execute Arena payloads. Do not create a routine Git feature branch or PR for accepted Arena packages. No direct push to main. A temporary branch requires Taha's explicit approval for a documented isolation need. No secrets or credentials in inputs or outputs. The owner accepts the stated Workspace capacity of 10,000 files / 128.0 MB without additional capacity testing; do not claim independent capacity verification.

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
- Routine development/integration branch: assistant/direct-development.
- Last verified live integration HEAD: e5581770a62253d03e019168e4393f9afee85429 (parent bf3385622962d712e8d6a1a83e623650e2682eee); fetch the live HEAD again before any write.
- PR #31 was fast-forwarded into assistant/direct-development and GitHub reports CLOSED / MERGED at 2026-11-28T07:44:20Z. Its merge_commit_sha equals the fast-forwarded head; no separate merge commit was created.
- Push-triggered repository-quality Check Run 46127940146 completed SUCCESS on exact HEAD e5581770a62253d03e019168e4393f9afee85429: https://github.com/tahanazliyan/QUANTFORGE-CISD/actions/runs/46127940146.
- A second successful pull_request Check Run 46127944462 on the same SHA was triggered by the pre-existing open PR #2 targeting main; no new PR was created: https://github.com/tahanazliyan/QUANTFORGE-CISD/actions/runs/46127944462.
- Validator result on e5581770...: 96 Markdown files; 17 local Markdown/HTML references; 0 missing; 0 invalid anchors; 0 raw HTML href/src attributes present; 111 external HTTP(S) occurrences counted (not deduplicated or fetched); 10 JSON files; 17 unit tests passed.
- main remains at 2cfe5ce1151132b0f4874fb70b87c3206d8543ca.
- The retained branches are assistant/direct-development, main and historical arena/mission-1-foundation. No new routine task branch is to be created.
- PR #1 and PR #2 remain OPEN and target main; they were not altered by this integration.
- The temporary audit branch audit/qf-repo-001-postmerge-20261128 was removed automatically after GitHub marked PR #31 merged.
- Repository Rulesets read returned 403: GitHub requires Pro or public visibility for this private repository. Branch-protection read was previously 403 Resource not accessible by integration. Effective server-side enforcement remains UNVERIFIED; do not infer absence from protected=false.
- QF-REPO-001 remains IN PROGRESS / NOT COMPLETE. Local path/anchor CI is PASS on the exact audit commit; external URL reachability and cross-document semantic/version/provenance review remain open; AC-010 remains BLOCKED / UNVERIFIED.
- Workbench application and Arena ZIP importer remain NOT IMPLEMENTED.
- LIVE remains DISABLED / LOCKED / NOT AUTHORIZED.

## 9. Immediate next action

1. Continue QF-REPO-001: deduplicate the 111 external HTTP(S) occurrences, classify active canonical vs historical references, test priority URL reachability and complete semantic/version/provenance audits. Local path/anchor and JSON syntax CI now pass on e5581770....
2. Resolve or formally owner-disposition AC-010. Do not claim effective branch-protection/ruleset enforcement is verified.
3. Continue all routine changes directly on assistant/direct-development under QF-GOV-002; group related work and avoid additional task branches or PRs.
4. Verify the repository-quality Check Run for each new integration-branch push and correct failures before calling a checkpoint validated.
5. Do not modify main, merge PR #1 or PR #2, or authorize a release without Taha's explicit approval.
6. Define the first bounded Workbench implementation mission only after the remaining QF-REPO-001 acceptance gates are resolved or explicitly owner-dispositioned.

## 10. Latest continuity package checkpoint — 2026-11-28

- The direct integration branch's latest verified continuity commit is 35342e4dcf7ce2da29eba78646fe642695bd6ae1 (parent e5581770a62253d03e019168e4393f9afee85429).
- Seven existing navigation/handoff/catalog/acceptance files were updated directly on assistant/direct-development; no routine branch or PR was created.
- Push Check Run 46134639632 and legacy PR #2 Check Run 46134643782 both completed SUCCESS on that exact SHA. Both ran the repository-quality job.
- Exact output: 96 Markdown; 17 local Markdown/HTML targets; 0 missing; 0 invalid anchors; 0 raw HTML href/src; 10 JSON parsed; 0 invalid JSON; 17 unit tests passed.
- External HTTP(S) targets counted: 113 occurrences; NOT deduplicated and NOT fetched. Reachability audit remains open.
- main remains 2cfe5ce1151132b0f4874fb70b87c3206d8543ca. PR #1 and #2 remain OPEN / untouched / target main; PR #31 remains CLOSED / MERGED. Three branches remain; do not create routine task branches or PRs.
- Repository Rulesets read returned 403 with the private-repository plan restriction; AC-010 remains BLOCKED / UNVERIFIED.
- Immediate work: deduplicate/classify the external references, verify priority URL reachability, complete semantic/version/provenance second pass and update acceptance evidence. QF-REPO-001 remains IN PROGRESS / NOT COMPLETE.

## 11. Latest URL-audit and repository-quality checkpoint — 2026-11-28

- Latest tested integration SHA: 7185d5a6e7c89bf9afb8a1eb255652f6cbeff36d (parent e32d6bcd2570d9b5a1557cbfc75d4559d3e06d70).
- Recursive Tree: 153 blobs, 20 directories, 173 entries, 3,132,763 bytes, truncated=false.
- Push Run 46135392718 and existing PR #2 Run 46135396096 completed SUCCESS on that exact SHA. CI: 96 Markdown; 17 local targets; 0 missing; 0 invalid anchors; 0 raw HTML href/src; 10 JSON; 19 tests PASS.
- Offline external-resource inventory: 112 occurrences; 80 unique resource URLs after stripping fragments. The full URL/source mapping is printed in the repository-quality job log; this inventory step performs no network requests.
- Selected technical external references were browser-checked. Four old personal Arena PR links remain UNVERIFIED / SOURCE NOT ACCESSIBLE; do not substitute same-number PRs from the organization Arena repository.
- AC-005 remains PARTIAL PASS pending the remaining endpoint reachability review. AC-010 remains BLOCKED / UNVERIFIED. QF-REPO-001 remains IN PROGRESS / NOT COMPLETE.
- Continue semantic/version/provenance review and finish the 80-resource reachability audit. Do not create routine branches or PRs; do not modify main or legacy PRs.

## 12. Current integration HEAD after audit-report synchronization — 2026-11-28

- Latest live integration HEAD at this checkpoint: 44f30f796e055610c8a12f93a44308f74269332e; parent 7185d5a6e7c89bf9afb8a1eb255652f6cbeff36d.
- This is a seven-file documentation/evidence synchronization commit. It does not change the tested source inventory or product/strategy/runtime behavior.
- Push Run 46135661005 and existing PR #2 Run 46135665564 completed SUCCESS on exact SHA 44f30f796e055610c8a12f93a44308f74269332e; 19 tests passed.
- The exact external-reference audit remains bound to SHA 7185d5a6...: 112 occurrences / 80 unique resource URLs. Reachability is partial, not complete.
- Branches remain three. PR #1 and PR #2 remain OPEN to main; PR #31 remains CLOSED / MERGED. main remains unchanged at 2cfe5ce1151132b0f4874fb70b87c3206d8543ca.
- Next: continue the remaining unique-URL reachability checks and semantic/version/provenance review, directly on assistant/direct-development. No routine branch/PR; do not modify main or legacy PRs.

## 13. Latest QF-REPO-001 second-pass checkpoint — 2026-11-28

- Live source read for second-pass audit: 2ee47170d6c67e00a86933dad3b20a864b3ceb2f; Tree 173 entries / 153 blobs / 20 directories / 3,152,424 bytes.
- Current audit package reconciles active Company/Workbench/Arena/Governance/LOC sources; Decision Register v1.14.4 has 48 unique IDs; LOC-0 v0.2.0 marks the former personal-fork/PR route HISTORICAL / SUPERSEDED.
- External URL audit: 112 occurrences / 80 unique resources, every URL classified in QF_EXTERNAL_URL_AUDIT_RESULTS.json. Unresolved access outcomes remain explicit.
- AC-010 is the sole Owner-bound completion gate: branch API summaries indicate no branch protection; the detailed Branch Protection and Rulesets reads are blocked (403), with private-repository plan restrictions on Rulesets. No settings or plan changed.
- Current disposition: QF-REPO-001 READY FOR OWNER DISPOSITION / NOT COMPLETE. Obtain Taha's explicit disposition or verifiable server-side evidence before changing to COMPLETE. No main merge or trading authorization.

## 14. Latest tested audit package — 2026-11-28

- Exact tested HEAD: 84376fa4f4dfdad6b0ba514f97ad4d13e3f20f67 on assistant/direct-development.
- Push Run 46161917501 and existing PR #2 Run 46161922276 both SUCCESS; 96 Markdown, 17 local targets, 0 missing, 0 invalid anchors, 0 raw HTML href/src, 11 JSON, 19 unit tests PASS.
- External inventory: 112 occurrences / 80 unique resources; every URL is individually classified in QF_EXTERNAL_URL_AUDIT_RESULTS.json.
- Sole open Owner-reserved gate: AC-010. Current Branch API summary says protected=false for main and assistant/direct-development; Branch Protection details are 403 and Rulesets API is blocked by private-plan restriction.
- No plan, visibility, permissions, branch settings, main or legacy PRs were changed. QF-REPO-001 is READY FOR OWNER DISPOSITION / NOT COMPLETE.

## 15. Latest QF-REPO-001 owner disposition — 2026-11-28

- Owner instruction: `AC-010 OWNER-DISPOSITION: ACCEPTED WITH LIMITATION`.
- AC-010: OWNER-DISPOSITIONED / ACCEPTED LIMITATION; server-side enforcement remains UNVERIFIED, not PASS.
- Mission: **COMPLETE WITH OWNER-ACCEPTED LIMITATION**.
- Full owner decision record: `docs/10_REPOSITORY_GOVERNANCE/EVIDENCE/QF-REPO-001/QF_REPO_001_OWNER_DISPOSITION_2026-11-28.md` (EV-09); Acceptance Report §17 is authoritative.
- Do not alter GitHub security settings, plan, visibility, permissions or `main`; PR #1/#2 remain open and unmerged.
- Workbench and Arena ZIP importer remain NOT IMPLEMENTED; CISD Strategy DRAFT / NOT APPROVED; MT5 READ_ONLY; Demo NOT AUTHORIZED; LIVE DISABLED / LOCKED / NOT AUTHORIZED.

## 16. Repository stewardship and next execution proposals — 2026-11-28

- Review `docs/00_CONTROL_CENTER/QUANTFORGE_REPOSITORY_HYGIENE_STANDARD_FA.md` (QF-REPO-002 v0.1.0) and `docs/00_CONTROL_CENTER/QUANTFORGE_NEXT_EXECUTION_ROADMAP_FA.md` (v0.1.0).
- Both are DRAFT / OWNER APPROVAL REQUIRED. Do not treat their gates as mandatory or launch P1–P9 until Taha approves or amends the plan.
- QF-REPO-002, once approved, must be registered in Decision Register and referenced in AI Start Here and Development & Validation Governance.
- The detailed plan and compressed work-package path are in the Roadmap; canonical product/architecture/domain documents remain authoritative.
- Current product boundaries remain unchanged: Strategy DRAFT / NOT APPROVED; Workbench and Arena importer NOT IMPLEMENTED; MT5 READ_ONLY; Demo NOT AUTHORIZED; LIVE DISABLED / LOCKED / NOT AUTHORIZED.
