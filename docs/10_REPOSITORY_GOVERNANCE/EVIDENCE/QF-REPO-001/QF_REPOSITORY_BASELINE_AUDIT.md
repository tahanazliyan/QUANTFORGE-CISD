# QF-REPO-001 — Repository Baseline Audit

- Evidence ID: QF-REPO-001-EV-01
- Snapshot time: 2026-11-28
- Repository: tahanazliyan/QUANTFORGE-CISD
- Baseline branch: assistant/direct-development
- Baseline HEAD: ae6d85dd96cd7856a47ff33eb874c3e2a9a34f29
- Parent: dff8d5e9122ec7a5d9551b2117cd4dc127a32f96
- Audit type: GitHub live metadata, branch, PR, commit and recursive tree read
- Write operations during baseline capture: none

## 1. Repository metadata

| Field | Observed value |
|---|---|
| Repository ID | 1464282881 |
| Visibility | Private |
| Default branch | main |
| Repository size | 2,742 KB (GitHub metadata field) |
| Pushed at | 2026-11-27T14:56:17Z |
| Archived / Disabled | false / false |
| Open issues count | 2 |
| Integration branch | assistant/direct-development |
| Integration HEAD | ae6d85dd96cd7856a47ff33eb874c3e2a9a34f29 |
| Integration commit date | 2026-11-26T14:08:48Z |
| Integration commit message | docs(handoff): clarify continuation baseline and live-ref check |

The repository default branch is main. The active development/integration branch is a separate branch and must not be confused with the default branch.

## 2. Branch inventory

The live branch endpoint returned 32 branches. All returned protected flags were false.

| Branch | HEAD SHA |
|---|---|
| arena/mission-1-foundation | bd3de8d379b81a5872c2315ef863c2641a031dd1 |
| assistant/direct-development | ae6d85dd96cd7856a47ff33eb874c3e2a9a34f29 |
| docs/arena-fork-identity-final-decision | 39b626d5757a8e9edb04b8c8e00f95b221228b37 |
| docs/arena-private-access-verified | ea404dc850087fc4ea82b199a9983a8e9fbbdc84 |
| docs/arena-three-session-build-program | e3c05b8e436eaaa846aec8f6bb2b6909d9a51e2f |
| docs/catalog-completion-2026-11-25 | 1520f2bb46160b70604ef97af602e2ccbc2df4e0 |
| docs/catalog-handoff-sync-2026-11-25 | 1d16b597634edc26f86d2a9508c91c032b4c4123 |
| docs/company-operating-model-and-local-evidence-pipeline | b5f18537785996e1d6ca154686a5988c735bf360 |
| docs/file-catalog-system-map | 08450cc57cdd0f1398b25a079a9a42eba980dc37 |
| docs/final-handoff-consistency | ffad4d3e209b770ecb8acc401afb6ac2e73838bc |
| docs/handoff-arena-preflight-loc0 | b0eebf595c301cb4da691fd9701a43aaeefb8003 |
| docs/handoff-company-model-merge-checkpoint | 7046bb4d9d9e75033e554ce5fd03bcb2fa9f746b |
| docs/handoff-merge-delegation-checkpoint | f026c083968cd7797b1c3688fbd567573f2b3ac5 |
| docs/handoff-record-loc1-plan-merge | b69c3db56070b7a053a4d58122616c4193932eec |
| docs/loc-0-merge-handoff-sync | 427186b3b9f3709b42bf3c96acc8c65827edb95a |
| docs/loc-0-specification-and-governance-alignment | d64ab212cd099150773ba8c508bea58247e762b2 |
| docs/loc-1-plan-and-loc0-exit-review | 297ab00ea1fb5b1d2c9580fe44c4005c01f7f3c2 |
| docs/product-approval-handoff-sync-2026-11-25 | 6a4d185c7e14bcadd6f9edea466635426db19bca |
| docs/product-master-approved-baseline-2026-11-25 | dc820fe1819c1e53ec7816032672cec2cbd90eeb |
| docs/product-master-handoff-sync-2026-11-25 | e7421a0c0c364d734fdb1d8fed35869e48e6fb2c |
| docs/product-master-specification-2026-11-25 | ae8738220d0e6509fee50dc3364d9596cc732eb3 |
| docs/record-arena-m3-package-delivery | 83db297f568b79391d92f649f7214b4f1d5accb1 |
| docs/record-arena-pr8-pr9-status | ec728f297e64f3295eb769aeae5af7e74d51ca7d |
| docs/record-arena-privacy-merge | e0d13a600e1b0f6f1febc378d582da471b277a5a |
| docs/record-arena-program-merge | 82ed9024cec4376b5d6fedccf17f12a81d322641 |
| docs/record-pr25-merge-result | 94b73482cff4274be6374e679cf0444f50a205a3 |
| docs/record-pr26-merge | deb010f80c827a0175570e3e3c3033e32cf411c5 |
| docs/system-architecture-baseline-2026-11-25 | 6596b57b88c6a1d94d96f6d0cf06289468793a2f |
| docs/system-architecture-handoff-sync-2026-11-25 | 7df6c40492b8d7cfb14b206c4761fc23a0703787 |
| feat/loc1-synthetic-core | d84f51f9cc6304024a0d433a44f270909cdb24f7 |
| main | 2cfe5ce1151132b0f4874fb70b87c3206d8543ca |
| workbench/architecture-governance-20261127 | ae6d85dd96cd7856a47ff33eb874c3e2a9a34f29 |

The workbench/architecture-governance-20261127 branch has the exact same HEAD as assistant/direct-development. It is not an independent content delta and no separate PR for it was found in the PR inventory.

## 3. Pull request inventory

The live pull request collection returned 29 PRs:
- PRs #3 through #29: 27 closed and merged.
- PR #1: OPEN, head arena/mission-1-foundation at bd3de8d..., base main at 2cfe5ce...
- PR #2: OPEN, head assistant/direct-development at ae6d85d..., base main at 2cfe5ce...

PR #1 and PR #2 were not modified. PR #2 has no submitted reviews and no commit status checks were returned. GitHub reported mergeable=true at the time of read. PR #2 reports 136 changed files. Both open PRs target main, not assistant/direct-development.

## 4. Recursive tree inventory

The recursive Git Tree for integration HEAD ae6d85dd96cd7856a47ff33eb874c3e2a9a34f29 returned:
- 149 total tree entries
- 136 blob/file entries
- 13 tree/directory entries
- 2,945,955 bytes across blob entries
- truncated=false

File-type distribution:
- 85 Markdown
- 9 JSON
- 27 Python
- 11 PowerShell
- 2 TXT
- 1 SVG
- 1 .gitignore

The main branch recursive tree returned one blob only: README.md, 17 bytes. The project source, documentation and tools currently reside on assistant/direct-development, not main.

## 5. Historical comparison

- Current integration HEAD is 761 commits ahead of main and 0 behind according to GitHub compare.
- Compared with the historical File Catalog snapshot commit 65b1325fabf99686c63444dca2c943956d6dfaa9, the current integration branch is 32 commits ahead and 0 behind.
- The 32-commit delta is documented in Git history; the five net file additions since the historical 131-file catalog snapshot are the root next-room prompt, Arena three-session program, Local Agent Runtime policy, Product Master and System Architecture. Other files in that interval were modified.
- The current File Catalog still describes its 131-file count as a historical snapshot and has not been refreshed to the current 136-file Tree.

## 6. Branch protection and rulesets

- Branch listing returned protected=false for all 32 branches.
- GET branch protection returned 403 Resource not accessible by integration.
- GET repository rulesets returned 403 with GitHub's plan limitation message.
- Therefore effective ruleset/protection state is UNVERIFIED. protected=false is not proof that no applicable ruleset exists.
- No repository, organization, permission, visibility, secret or security setting was changed.

## 7. Local working tree and uncommitted changes

GitHub API does not expose the user's local working-tree status. Local dirty/clean state, local-only branches, unpushed commits and filesystem changes are UNVERIFIED. No claim is made about them.

## 8. Audit branch

After the baseline snapshot, the isolated audit branch audit/qf-repo-001-20261128 was created from exact baseline HEAD ae6d85dd96cd7856a47ff33eb874c3e2a9a34f29. It is not part of the 32-branch pre-audit inventory above.

## 9. Evidence limitations

This baseline is based on live GitHub API responses captured on 2026-11-28. It does not prove local filesystem state, effective ruleset behavior, successful runtime tests, or any change that has not been committed and read back from GitHub.

## 10. Current repository state after QF-GOV-002 — 2026-11-28

This is a current-state addendum; §§1–9 remain the original baseline captured at ae6d85dd... and must not be interpreted as the live branch count.

- Integration branch HEAD at audit checkpoint: e20d0b2adb54833316b44fd24d565a8e2a08e910.
- main HEAD: 2cfe5ce1151132b0f4874fb70b87c3206d8543ca (unchanged).
- Branch inventory: exactly three refs — assistant/direct-development, main and historical arena/mission-1-foundation.
- PR #1 and PR #2 remain OPEN / untouched, both target main. PR #31 is CLOSED / MERGED at its previously verified fast-forward SHA 19c128093c2128a74eea2ac8dd11b8cf4c755104.
- Recursive Tree: 151 blobs, 20 directories, 171 entries, 3,074,172 blob bytes, truncated=false; 96 Markdown / 10 JSON.
- Repository-quality run 46125210837 completed SUCCESS on exact integration SHA e20d0b2a; existing PR #2 triggered a second successful run 46125215492 on the same SHA.
- QF-GOV-002 is active. Routine changes are committed directly to assistant/direct-development; no task branch or routine PR is used. main is owner-controlled.
- Branch-protection endpoint and repository Rulesets endpoint continue to return 403. Effective server-side enforcement remains UNVERIFIED; no security setting was changed.
- The repository tree and local GitHub checks do not expose the user's local working-tree status, local-only branches or unpushed changes. Those remain UNVERIFIED.
