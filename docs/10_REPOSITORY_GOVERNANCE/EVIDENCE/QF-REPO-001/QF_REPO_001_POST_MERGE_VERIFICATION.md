# QF-REPO-001 — Post-Merge Verification & Repository State

- Evidence ID: QF-REPO-001-EV-08
- Verification date: 2026-11-28
- Repository: tahanazliyan/QUANTFORGE-CISD
- Integration branch: assistant/direct-development
- Status: VERIFIED FOR MERGE METADATA, TREE SNAPSHOT AND BRANCH CLEANUP; MISSION REMAINS IN PROGRESS

## 1. PR #30 merge evidence

| Field | Verified value |
|---|---|
| PR | [#30 — QF-REPO-001: Canonical repository integrity & governance alignment](https://github.com/tahanazliyan/QUANTFORGE-CISD/pull/30) |
| State | CLOSED / MERGED |
| Merged at | 2026-11-28T05:37:11Z |
| Base branch | assistant/direct-development |
| Base SHA | ae6d85dd96cd7856a47ff33eb874c3e2a9a34f29 |
| Head branch | audit/qf-repo-001-20261128 |
| Head SHA before merge | 03d1b4cb28a72247cc16f1f8b09615a00e99b7f2 |
| Merge commit / resulting integration HEAD | 1a81f83ec12429cda774a885d576e1d970342d3d |
| Commits | 5 |
| Changed files | 29 |
| Additions / deletions | 1,353 / 694 |

GitHub commit metadata for the merge commit reports signature verification:
- verified: true
- reason: valid

The 29 changed paths are documentation, navigation and QF-REPO-001 evidence. No strategy source implementation, runtime code, JSON Schema, validator, trading logic or repository security setting was changed in PR #30.

## 2. Merge Tree snapshot

The recursive Git Tree for merge commit 1a81f83ec12429cda774a885d576e1d970342d3d returned:

- Tree SHA: ec297842f0dbaad82891f0690ff50c552e9585c4
- Truncated: false
- Total entries: 162
- Blob/file entries: 146
- Directory entries: 16
- Total blob bytes: 2,986,076

File-type distribution:
- Markdown: 94
- JSON: 10
- Python: 27
- PowerShell: 11
- TXT: 2
- SVG: 1
- .gitignore: 1

All 10 JSON files in this merge Tree were fetched from GitHub and parsed successfully. This confirms JSON syntax only; it does not prove schema conformance, semantic validity or runtime behavior.

## 3. Controlled branch-ref cleanup

After PR #30 merged, a separate read-only preflight verified:
- 32/32 branch names and SHAs against the exact inventory snapshot;
- 13/13 ancestor branches had ahead_by=0 and their merge-base SHA equaled the branch SHA;
- 16/16 divergent branches had matching CLOSED / MERGED PRs, head branch, head SHA and integration base;
- only PR #1 and PR #2 were open; their head refs and SHAs were explicitly excluded from deletion.

Taha explicitly entered the confirmation phrase `DELETE 29 BRANCHES`. The PowerShell deletion run reported success for all 29 candidate refs. Its post-delete read returned exactly these three branches:

| Retained branch | SHA |
|---|---|
| assistant/direct-development | 1a81f83ec12429cda774a885d576e1d970342d3d |
| main | 2cfe5ce1151132b0f4874fb70b87c3206d8543ca |
| arena/mission-1-foundation | bd3de8d379b81a5872c2315ef863c2641a031dd1 |

An independent GitHub API read after cleanup confirmed the same three refs and exact SHAs.

The cleanup did not modify any commit, tree or file content. It removed branch refs only.

## 4. Open PR preservation

A fresh GitHub API read confirmed:
- PR #1 remains OPEN / unmerged; head arena/mission-1-foundation at bd3de8d379b81a5872c2315ef863c2641a031dd1; base main.
- PR #2 remains OPEN / unmerged; head assistant/direct-development at 1a81f83ec12429cda774a885d576e1d970342d3d; base main.
- main remains at 2cfe5ce1151132b0f4874fb70b87c3206d8543ca.

Neither PR was closed, retargeted or merged by the branch cleanup.

A temporary follow-up branch, audit/qf-repo-001-postmerge-20261128, was created from integration commit 1a81f83ec12429cda774a885d576e1d970342d3d for this documentation-only synchronization package. It is a temporary review branch, not a new long-lived development branch.

## 5. CI, reviews and repository-control limitations

For PR #30 and its merge commit:
- PR review submissions returned: 0.
- GitHub Actions check runs returned: 0.
- Commit status contexts returned: 0; aggregate state was pending with total_count=0.
- No runtime tests or full SAST were run as part of this documentation audit.

Effective security enforcement remains UNVERIFIED:
- Branch protection read returned HTTP 403: Resource not accessible by integration.
- Repository rulesets read returned HTTP 403 with a plan limitation message.
- Branch listing protected=false is not evidence that no applicable ruleset exists.
- No repository, organization, permission, visibility, secret or security setting was changed.

The local Windows working tree, unpushed commits and local-only branches are not observable through this GitHub API audit.

## 6. Markdown relative-link path scan

A fresh static path-existence pass was run against the complete recursive Tree for review branch `audit/qf-repo-001-postmerge-20261128`:

- Branch head at scan: `5a6cf5f1139ef701c4bf91f0cb2b9aad79c5d8a2`.
- Tree SHA: `f410894c5a7d4d81e7aeecbe75c4d9f30cebc17a`.
- Tree response: `truncated=false`.
- Markdown files fetched and scanned: 95.
- Relative Markdown link targets extracted from inline links and reference definitions: 42.
- Missing relative file/directory targets: 0.
- Fetch errors: 0.

The scan ignored fenced code and inline code, resolved relative paths against the source Markdown file, and checked target existence in the exact Git Tree. It did not resolve heading fragments, parse arbitrary HTML `href`/`src` attributes, or probe external URLs. Therefore this is a PASS for the scanned relative target-path existence only, not a complete link or content-validity guarantee.

## 7. Decision Register table audit

The live Decision Register primary index was fetched from the review branch and parsed:

- Decision Register before this metadata correction: v1.14.0.
- Decision rows: 47.
- Unique decision IDs: 47.
- Duplicate IDs: 0.
- Before normalization: 32 DECIDED, 12 SUPERSEDED, 2 APPROVED and one extended status label.
- QF-LOC-006 describes the legacy LOC-1 prototype and is superseded by the Workbench direction. Its status label was normalized from `SUPERSEDED as primary Workbench shell` to the canonical status `SUPERSEDED`; the decision title retains the explanatory context.
- Decision Register version advanced to 1.14.1.
- After normalization: 32 DECIDED, 13 SUPERSEDED and 2 APPROVED rows (47 total).

This is a uniqueness and status-vocabulary check of the Decision Register's primary index only. It does not replace the remaining cross-document traceability/provenance review.

## 8. QF-REPO-001 acceptance status

QF-REPO-001 remains IN PROGRESS / NOT COMPLETE.

Verified:
- PR #30 merged into assistant/direct-development.
- Merge commit signature metadata verified by GitHub.
- Merge Tree inventory is complete and not truncated.
- 10/10 JSON files parse.
- 29 obsolete branch refs were deleted after the specified checks and explicit user confirmation.
- Exactly three retained long-lived refs remained immediately after cleanup.
- PR #1, PR #2 and main were preserved.

Still partial or blocked:
- Full second-pass semantic review of historical/current documentation.
- Full Markdown anchor and external URL validation.
- Full decision-ID and cross-document version/status audit.
- Effective branch-protection/ruleset enforcement (UNVERIFIED).
- Runtime tests, SAST and dependency/security scans were not performed by this audit.

The original QF_REPO_001_EVIDENCE_MANIFEST.json is retained as a historical feature-branch/pre-merge snapshot. Its PR #30 OPEN/unmerged fields accurately describe the time of its capture and are superseded for current lifecycle status by this post-merge verification record.

## 9. Post-merge synchronization PR #31

- PR: [#31 — QF-REPO-001: post-merge evidence and continuity synchronization](https://github.com/tahanazliyan/QUANTFORGE-CISD/pull/31).
- State at live read: OPEN / not merged.
- Base: assistant/direct-development @ 1a81f83ec12429cda774a885d576e1d970342d3d.
- Head branch: audit/qf-repo-001-postmerge-20261128.
- Head SHA at the latest verified checkpoint before this evidence refresh: a07bebe7a20c7a3827273193b71d9f69cf2355df.
- Compare at that checkpoint: 12 commits ahead, 0 behind.
- Changed paths: 15 (11 documentation/navigation/evidence paths and 4 repository-quality CI/validator paths).
- Diff at that checkpoint: 862 additions / 62 deletions.
- Tree: f47623143cee350494058c79090eac95a8c5e1c3; truncated=false; 151 blobs, 20 directories, 171 entries.
- GitHub mergeability at latest live read before this evidence refresh: mergeable=true, mergeable_state=clean, rebaseable=true.
- Latest PR-triggered Check Run at that head: `repository-quality`, completed / success; run #5, ID 46120068502, job ID 140902417559.
- Review submissions at that read: 0. No reviewer was requested. The connected GitHub identity is the PR author; no synthetic/self-approval was submitted.
- PR #31 targets assistant/direct-development only. It does not target main. PR #1 and #2 remain OPEN and untouched.
- The evidence refresh itself advances the PR head and triggers another pull_request check. Treat the SHA above as a pre-refresh checkpoint; re-read live branch/PR refs before any Git action.
- No merge has been performed. QF-REPO-001 remains IN PROGRESS / NOT COMPLETE until the remaining acceptance gates are resolved or formally dispositioned.

## 11. Repository-quality CI implementation and live PR Check Run

### Workflow implementation

PR #31 adds four scoped files:
- `.github/workflows/repository-quality.yml`
- `tools/repository-quality/validate_repository.py`
- `tools/repository-quality/tests/test_validate_repository.py`
- `tools/repository-quality/README.md`

The workflow:
- Triggers on `pull_request` targeting `assistant/direct-development` and on pushes to `assistant/direct-development`.
- Uses one `ubuntu-latest` job with a five-minute timeout.
- Grants only `contents: read`.
- Pins `actions/checkout` to immutable commit `3d3c42e5aac5ba805825da76410c181273ba90b1` (v7.0.1) and sets `persist-credentials: false`.
- Uses Python standard library only; no third-party Python install, repository secret, PAT, artifact upload, cache or write permission is used.
- Uses a concurrency group to cancel superseded runs.

### CI execution history

| Run | Event | Head SHA | Result | Note |
|---|---|---|---|---|
| 46119830748 | push | c367b02b522139280f7b0adb6bc3420deb332b0a | FAILURE | Initial validator regex failed at import with `re.PatternError: missing ), unterminated subpattern at position 17`. |
| 46119831424 | pull_request | c367b02b522139280f7b0adb6bc3420deb332b0a | FAILURE | Same initial regex defect; test step was skipped. |
| 46119917447 | push | f877b795f6984acbd7bce083c598c36769fd0cd8 | SUCCESS | Corrected regex and test fixtures; full job passed. |
| 46119921084 | pull_request | f877b795f6984acbd7bce083c598c36769fd0cd8 | SUCCESS | Same corrected implementation; both push and PR triggers ran on that transition. |
| 46120068502 | pull_request | a07bebe7a20c7a3827273193b71d9f69cf2355df | SUCCESS | Final post-dedup PR event; one job completed successfully. |

Run #5 exact links:
- Workflow run: https://github.com/tahanazliyan/QUANTFORGE-CISD/actions/runs/46120068502
- Check Run job: https://github.com/tahanazliyan/QUANTFORGE-CISD/actions/runs/46120068502/job/140902417559

Run #5 log output:
- Markdown files scanned: 96.
- Relative Markdown targets: 17.
- JSON files parsed: 10.
- Missing relative targets: 0.
- Invalid JSON files: 0.
- Result: PASS.
- Unit tests: 6 ran; result OK.

### Interpretation and limitations

This creates a real, PR-triggered GitHub Check Run. The green result validates only the documented path-existence and JSON-syntax checks plus the six unit tests. It does not validate heading anchors, raw HTML href/src, external URL reachability, JSON Schema semantics, Python/MQL5 runtime, CISD backtests, trading rules, SAST or dependency vulnerabilities.

The workflow-trigger policy was narrowed after observing duplicate push + pull_request runs on a feature-branch update. Current policy runs PR checks on the PR event and push checks only on `assistant/direct-development`, reducing duplicate feature-branch compute.

### Review state remains separate

- PR #31 currently has zero submitted GitHub reviews and no requested reviewer.
- The linked GitHub identity is the PR author (`tahanazliyan`). No self-approval or fabricated Alice identity was submitted.
- A successful Check Run does not create an approving Review.
- A genuine independent GitHub review requires a separate trusted collaborator or separately configured review identity with appropriate permission. Whether an approval is technically required for merge depends on active branch-protection/ruleset controls, which remain UNVERIFIED through the API.
- PR #31 is not merged by this evidence update.

## 12. Authority and implementation boundaries

- Taha remains Project Owner and owner of owner-reserved product, risk, account, broker, release-to-main and LIVE decisions.
- Alice retains delegated technical/architecture authority and independent review responsibilities within the current governance.
- Arena Workspace has no GitHub write, approval or merge authority.
- Workbench application: NOT IMPLEMENTED.
- Arena ZIP importer: NOT IMPLEMENTED.
- MT5 initial integration boundary: READ_ONLY.
- Demo: NOT AUTHORIZED.
- LIVE: DISABLED / LOCKED / NOT AUTHORIZED.

This report records repository state and evidence. It does not authorize Workbench implementation, Arena mission execution, broker access or trading operations.

## 13. 2026-11-28 — Direct fast-forward integration and QF-GOV-002

- Owner approval: Taha approved direct routine integration on assistant/direct-development and rejected routine task branches/PRs. The canonical policy is QF-GOV-002 in Development & Validation Governance §18.
- PR #31 was integrated by a normal fast-forward update of assistant/direct-development from 1a81f83ec12429cda774a885d576e1d970342d3d to 19c128093c2128a74eea2ac8dd11b8cf4c755104. No force update was used.
- GitHub reports PR #31 CLOSED / MERGED at 2026-11-28T07:44:20Z; merge_commit_sha equals the fast-forwarded head SHA.
- PR #31 had 0 GitHub Review submissions. This was consistent with the newly owner-approved direct-integration path; no self-approval or synthetic reviewer identity was used.
- The repository-quality push Check Run completed SUCCESS on the exact integration SHA: run 46122574278, job 140910074514. Link: https://github.com/tahanazliyan/QUANTFORGE-CISD/actions/runs/46122574278.
- The repository-quality workflow's active triggers are push to assistant/direct-development and pull_request targeting main. Routine integration no longer creates pull_request events; the main-target trigger is reserved for owner-authorized release PRs.
- main remains unchanged at 2cfe5ce1151132b0f4874fb70b87c3206d8543ca.
- The source branch audit/qf-repo-001-postmerge-20261128 was automatically removed after GitHub marked PR #31 merged. The remaining branch refs are assistant/direct-development, main and historical arena/mission-1-foundation.
- PR #1 and #2 remain OPEN and untouched. No release to main is authorized.
- Branch-protection read still returns 403 Resource not accessible by integration and repository Rulesets read returns 403 plan limitation. Effective server-side enforcement remains UNVERIFIED; no security setting was changed.
- QF-REPO-001 remains IN PROGRESS / NOT COMPLETE. This delivery does not close AC-010 or the remaining semantic/link audits.

The historical state in §§9–12 above is preserved as an audit trail. This section is the current lifecycle addendum.

## 14. 2026-11-28 — QF-GOV-002 direct-integration policy committed

- QF-GOV-002 was added to the active governance set by commit 2e3cb82db5a55d9befdb317087200aa59abd3434 on assistant/direct-development.
- The package updated 13 existing files. No task/feature/audit branch or routine PR was created.
- Routine engineering, documentation, tests and accepted Arena ZIP-derived content are committed directly to assistant/direct-development after Alice's internal technical review.
- QF-GOV-001 is exception-only. A PR to main requires Taha's explicit release-candidate authorization, a successful repository-quality Check for the exact candidate SHA and explicit owner release approval before merge.
- Workflow triggers now cover pushes to assistant/direct-development and PRs targeting main.
- Push Check Run 46123228908 completed SUCCESS on exact commit 2e3cb82db5a55d9befdb317087200aa59abd3434.
- Existing PR #2 to main caused a second successful pull_request Check Run 46123233251 on the same SHA; no new PR was created.
- Live branch inventory remained three branches: assistant/direct-development, main and historical arena/mission-1-foundation. main remains unchanged at 2cfe5ce1151132b0f4874fb70b87c3206d8543ca.
- Effective branch-protection/ruleset enforcement remains UNVERIFIED. QF-REPO-001 remains IN PROGRESS / NOT COMPLETE.

## 15. 2026-11-28 — Local Markdown/HTML anchor validation checkpoint

- Commit tested: e20d0b2adb54833316b44fd24d565a8e2a08e910 on assistant/direct-development.
- Current integration Tree at this commit: 151 blobs, 20 directories, 171 total entries, 3,074,172 blob bytes, truncated=false; 96 Markdown and 10 JSON files.
- Validator now checks Markdown inline/reference links, raw HTML href/src attributes, local Markdown heading fragments (Unicode headings, duplicate slugs, explicit IDs) and JSON syntax.
- Push Check Run 46125210837: completed SUCCESS on exact SHA e20d0b2adb54833316b44fd24d565a8e2a08e910. Job: 140918190087. Link: https://github.com/tahanazliyan/QUANTFORGE-CISD/actions/runs/46125210837/job/140918190087.
- Existing PR #2 targeting main triggered a second Check Run 46125215492; completed SUCCESS on the same SHA. This was not a new PR or branch.
- CI output: 96 Markdown files, 17 local Markdown/HTML targets, 0 missing, 0 invalid local anchors, 0 raw HTML href/src targets present, 28 external HTTP(S) references counted but not fetched, 10 JSON files, 15 unit tests passed.
- Manual URL review: the 14 unique URLs in the retired Local Agent Runtime document were reviewed; one OpenHands SDK README path was not retrievable; two Microsoft Learn pages showed access-authorization notices. These remain historical/superseded references and are not dependencies of the active Workbench architecture.
- main remains 2cfe5ce1151132b0f4874fb70b87c3206d8543ca; the branch inventory remains assistant/direct-development, main and historical arena/mission-1-foundation.
- PR #1 and #2 remain OPEN and untouched. PR #31 remains CLOSED / MERGED at its previously verified fast-forward SHA.
- QF-GOV-002 is active. QF-REPO-001 remains IN PROGRESS / NOT COMPLETE; AC-010 remains BLOCKED / UNVERIFIED.

This current audit checkpoint supersedes earlier current-state descriptions in this report only where explicitly re-verified.
