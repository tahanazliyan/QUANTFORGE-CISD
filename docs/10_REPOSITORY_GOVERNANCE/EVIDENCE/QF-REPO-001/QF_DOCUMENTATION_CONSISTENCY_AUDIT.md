# QF-REPO-001 — Documentation Consistency Audit

- Evidence ID: QF-REPO-001-EV-03
- Baseline: ae6d85dd96cd7856a47ff33eb874c3e2a9a34f29
- Review date: 2026-11-28

## 1. Findings

| ID | Severity | Finding | Evidence | Required disposition |
|---|---|---|---|---|
| DOC-001 | CRITICAL | Arena workflow still requires a dedicated GitHub identity, personal fork and cross-fork PR under QF-SEC-002. | Decision Register v1.13.0; Company Operating Model §5.5; Arena Program v1.1.0; Next-Room Prompt §§3, 5, 13–16 | Supersede for current execution with Arena Workspace ZIP exchange and Workbench-controlled staging. |
| DOC-002 | HIGH | OpenHands/WSL/Docker candidate is presented as current or next infrastructure path although the owner selected no local Agent Runtime. | README §§7–8; Decision Register QF-AGENT-001..007; Local Agent Runtime v0.2.2; Handoff §§36–38; Next-Room Prompt §§14–16 | Retire OpenHands/WSL/Docker path from active roadmap; preserve the policy document as historical. |
| DOC-003 | CRITICAL | Workbench is the selected primary desktop product but no Workbench Charter or Arena Exchange Protocol exists in the live Tree. | Recursive Tree inventory; Product Master §15; System Architecture v0.1.3 | Add the two canonical documents and link them from all navigation and ownership documents. |
| DOC-004 | HIGH | Existing Local Control Center documents describe a PowerShell-first orchestration shell and later WPF, not the selected Python Core / PySide6 Workbench. | System Architecture §§2, 6, 10; Company Operating Model §§5–6; LOC Product Requirements v0.3 | Define LOC as an internal subsystem/legacy implementation track under Workbench; select Python Core and PySide6 as the product direction. |
| DOC-005 | HIGH | Arena Mission 1 Brief claims readiness for Agent execution, while M-0003 is historically BLOCKED and the current Workspace ZIP workflow is not yet implemented. | ARENA_MISSION_1_BRIEF.md; Arena Program v1.1.0; Handoff v1.34.0 | Mark old brief historical/superseded and explicitly NOT AUTHORIZED for execution. |
| DOC-006 | HIGH | Current Handoff and Next-Room Prompt direct the next session toward old OpenHands/WSL preflight and M-0003 identity/fork gates. | Handoff §§36–38; Next-Room Prompt §§10, 14–16 | Publish a fresh handoff and concise continuation prompt; preserve old sections as historical. |
| DOC-007 | HIGH | File Catalog inventory is pinned to 131 files and commit 65b1325..., while live Tree has 136 files and current HEAD ae6d85d... | File Catalog v0.6.0 §§1, 4, 12; live Git Tree | Refresh current inventory baseline and identify the five net additions since the historical snapshot. |
| DOC-008 | HIGH | README repeats stale OpenHands/WSL and M-0003 state rather than functioning as concise navigation. | README §§7–8, 126 onward | Replace with a short status/navigation page linked to canonical documents. |
| DOC-009 | MEDIUM | The repository default branch is main but the active development/integration branch is assistant/direct-development; several documents use “main” ambiguously as the active development branch. | Repository metadata; branch and PR inventory; Development Governance | Explicitly distinguish default branch, integration branch and release branch in all current instructions. |
| DOC-010 | HIGH | Ruleset/branch-protection enforcement cannot be established from the connected GitHub API. | Branch listing protected=false; protection and rulesets API 403 | Preserve UNVERIFIED status and block merge until effective controls are verified. |
| DOC-011 | MEDIUM | Current decision register uses QF-ARCH-003 filesystem persistence without distinguishing operational relational state from immutable artifact storage. | Decision Register v1.13.0; System Architecture §8 | Clarify SQLite for operational state/journal and filesystem for versioned immutable datasets/evidence. |
| DOC-012 | HIGH | PR #1 and PR #2 are open against main; PR #2 is the integration branch itself. New work must not accidentally retarget or merge either. | Live PR inventory | Leave both PRs untouched; target the new audit PR to assistant/direct-development. |

## 2. Consistency checks

- 85 Markdown files were scanned for relative Markdown link targets against the live recursive Tree. No missing target paths were found.
- Anchor fragments and external URLs were not independently resolved.
- All 9 JSON files parsed successfully.
- The two principal JSON Schema files parsed and exposed 103 and 70 definitions respectively.
- 38 Python/PowerShell files were inventoried and statically screened for selected dynamic execution, shell launch, network, secret-like and destructive-operation patterns. Pattern hits were reviewed as code identifiers or fixed-purpose operations; this is not a full security audit.
- No project runtime tests were executed in this audit environment.

## 3. Overall assessment

The repository has a coherent and substantial CISD contract/validation body, but its company/Arena/workbench governance layer has significant drift. The critical contradictions are architectural and operational, not merely cosmetic. The new Workbench Charter and Arena Exchange Protocol are the canonical sources for the selected direction; the old execution program and local Agent Runtime are historical until a new implementation program is approved.

## 4. Resolution status on QF-REPO-001 feature branch

| Finding | Current disposition | Evidence |
|---|---|---|
| DOC-001 Arena GitHub identity/fork route | RESOLVED ON FEATURE BRANCH | Decision Register v1.14.0; Company Model §5.5; Arena Exchange Protocol; Development Governance §16 |
| DOC-002 OpenHands/WSL/Docker local runtime | RESOLVED ON FEATURE BRANCH | Decision Register supersession; Local Agent Runtime historical notice; AI Start §13 |
| DOC-003 Missing Workbench/Arena canonical documents | RESOLVED ON FEATURE BRANCH | New Workbench Charter and Arena Exchange Protocol |
| DOC-004 LOC vs Workbench shell | RESOLVED ON FEATURE BRANCH | Workbench Charter; System Architecture v0.2.0; LOC subsystem/historical notices |
| DOC-005 Arena Mission 1 execution-ready claim | RESOLVED ON FEATURE BRANCH | Mission Brief marked HISTORICAL / SUPERSEDED / NOT AUTHORIZED |
| DOC-006 stale Handoff/Next Prompt action | RESOLVED ON FEATURE BRANCH | Handoff §§39–41; Next-Room Prompt v1.2.0 |
| DOC-007 File Catalog snapshot | RESOLVED ON FEATURE BRANCH | File Catalog v0.9.0; 146-file feature snapshot |
| DOC-008 stale README | RESOLVED ON FEATURE BRANCH | README navigation rewrite |
| DOC-009 default vs integration branch | RESOLVED ON FEATURE BRANCH | README, Next-Room Prompt and Development Governance |
| DOC-010 effective ruleset/branch-protection state | BLOCKED / UNVERIFIED | GitHub API 403; no security-setting change or merge |
| DOC-011 filesystem vs SQLite persistence | RESOLVED ON FEATURE BRANCH | QF-ARCH-003 in Decision Register and System Architecture |
| DOC-012 existing PRs #1/#2 | VERIFIED PRESERVED | Live PR inventory; both remain open to main and unchanged |

These are dispositions on the PR branch, not proof that the changes have been merged into the integration branch. Full semantic review of every historical document remains a limitation.

## 5. Integration status after PR #30 — 2026-11-28

- PR #30 is verified CLOSED / MERGED into assistant/direct-development at merge commit 1a81f83ec12429cda774a885d576e1d970342d3d.
- The dispositions in §4 are therefore integrated into the canonical integration branch; they are no longer merely feature-branch proposals.
- This merge does not imply that every acceptance criterion is complete. DOC-010 remains BLOCKED / UNVERIFIED because effective branch-protection and ruleset enforcement could not be read through the current GitHub integration (403 responses).
- Full semantic review of every historical document, anchor-fragment correctness and external URL reachability remain pending.
- PR #30 returned no review submissions, check runs or commit status contexts. No runtime tests were run as part of this documentation audit.
- The current live repository/PR/branch snapshot and post-cleanup state are recorded in QF_REPO_001_POST_MERGE_VERIFICATION.md.
- Historical statements in this audit describing the feature-branch state before PR #30 merge remain valid as historical checkpoints; this section is the current integration-status addendum.

## 6. Current integration and direct-branch policy consistency — 2026-11-28

- The former RESOLVED ON FEATURE BRANCH dispositions in §4 describe the historical staging state at that time. The resulting product and governance changes are now integrated; PR #31 was fast-forwarded to assistant/direct-development at 19c128093c2128a74eea2ac8dd11b8cf4c755104.
- QF-GOV-002 is the active routine delivery policy: direct integration on assistant/direct-development, no routine task branches or PRs to that branch, internal technical review and exact-SHA push CI. QF-GOV-001 is exception-only.
- Development & Validation Governance section numbering is normalized: AI workforce §15, exceptional PR lifecycle §16, Arena ZIP delivery §17, QF-GOV-002 §18.
- Company Operating Model, Decision Register, Knowledge Index and handoff references are being synchronized to QF-GOV-002 §18.
- System Architecture v0.3.0 updates the Git delivery/release model and Arena ZIP integration to match QF-GOV-002; the stale routine feature-branch/PR instructions in §§7.3, 16.1 and the Workbench/Arena appendix are superseded by direct integration.
- Repository-quality validator Check Run 46125210837 passed on e20d0b2adb54833316b44fd24d565a8e2a08e910: 96 Markdown, 17 local targets, 0 missing, 0 invalid anchors, 0 raw HTML href/src attributes, 10 JSON and 15 tests.
- DOC-010 remains BLOCKED / UNVERIFIED because the effective branch-protection/Rulesets controls are not observable through the available GitHub integration (403). No security setting was changed.
- External URL reachability remains PARTIAL. The one unresolved SDK README URL and two Microsoft Learn pages belong to a HISTORICAL / SUPERSEDED local Agent runtime policy, not the active Workbench architecture.
- Full semantic/version/provenance second-pass review across all historical domain documents remains OPEN; this addendum does not claim complete repository consistency.
