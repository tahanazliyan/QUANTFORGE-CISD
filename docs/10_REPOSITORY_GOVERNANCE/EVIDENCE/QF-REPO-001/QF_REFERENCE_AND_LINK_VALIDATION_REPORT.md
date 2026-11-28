# QF-REPO-001 — Reference and Link Validation Report

- Evidence ID: QF-REPO-001-EV-05
- Source branch: assistant/direct-development
- Source commit: ae6d85dd96cd7856a47ff33eb874c3e2a9a34f29
- Validation date: 2026-11-28

## 1. Git Tree identity

The recursive Tree API returned 149 entries: 136 blobs and 13 directories, with truncated=false. Total blob size was 2,945,955 bytes.

## 2. Markdown link-path validation

- Markdown files inspected: 94 (85 baseline files plus 9 new Markdown files).
- Relative Markdown link targets checked against the exact recursive Tree: all 85 files.
- Missing internal link target paths found: 0.
- External URL reachability: NOT CHECKED.
- Anchor fragment correctness: NOT CHECKED.
- Non-Markdown references embedded in JSON, SVG, code comments or plain text: not covered by this link scan.

Result: PASS for relative Markdown target-path existence only; not a claim that every URL or anchor is valid.

## 3. JSON validation

All 10 JSON files in the feature Tree parsed successfully with JSON parsing:
- PROJECT_PROGRESS_MODEL.json
- CISD_EVENT_CONTRACTS.schema.json
- RP07_EVIDENCE_ARTIFACTS.schema.json
- cross_record_blocked_smoke_bundle.json
- evidence_hash_known_answer_vectors.json
- evidence_schema_smoke_cases.json
- identity_smoke_bundle.json
- schema_smoke_cases.json
- semantic_smoke_bundle.json

The principal CISD event schema contains 103 definitions; the RP07 evidence schema contains 70 definitions. The QF-REPO-001 evidence manifest also parses successfully. JSON parsing does not prove schema validity against all fixtures or semantic correctness.

## 4. Code inventory and static screening

- Python files: 27.
- PowerShell files: 11.
- Static pattern screening covered dynamic execution, shell launch, network APIs, secret-like identifiers, destructive filesystem operations and unsafe deserialization.
- Observed shell launches are fixed-purpose Git synchronization and MetaEditor compilation using argument arrays / shell=False; code review is limited to the inspected files and patterns.
- No full SAST, dependency vulnerability scan, secret scanner, runtime sandbox test or full test suite was executed.

## 5. Test execution

Project tests were NOT EXECUTED as part of this repository documentation audit. Historical test reports remain tied to their own recorded commits and environments and must not be re-labelled as tests of HEAD ae6d85d....

## 6. Acceptance interpretation

The path and JSON checks above are narrow static checks. They do not prove architecture consistency, test pass, runtime behavior, security completeness, trading readiness or release authorization.

Feature-branch validation: nine newly added Markdown files were checked against the feature Tree; no missing relative link target paths were found. The modified README and continuation documents remain subject to the final second-pass scan.

## 7. Current integration reference and anchor validation — 2026-11-28

- Source commit: e20d0b2adb54833316b44fd24d565a8e2a08e910 on assistant/direct-development.
- Recursive Tree: 171 entries; 151 blobs; 20 directories; truncated=false; 3,074,172 blob bytes.
- Markdown files scanned: 96.
- Local Markdown/HTML targets: 17.
- Missing local targets: 0.
- Invalid local Markdown anchors: 0.
- Raw HTML href/src targets present: 0.
- JSON files: 10; invalid JSON: 0.
- Unit tests: 15 ran; result OK.
- External HTTP(S) references counted by CI: 28. CI intentionally does not fetch external URLs.
- Manual external review found 14 unique URLs in QUANTFORGE_LOCAL_AGENT_RUNTIME_AND_ZERO_COST_POLICY_FA.md, a HISTORICAL / SUPERSEDED document. Eleven pages were retrievable, two Microsoft Learn pages showed authorization notices, and one OpenHands SDK README path could not be fetched. This does not constitute a complete URL audit; external reachability remains PARTIAL / UNVERIFIED.
- Workflow push run 46125210837 completed SUCCESS on the exact source SHA. The pre-existing PR #2 targeting main also triggered successful run 46125215492 on the same SHA.

### Scope and acceptance interpretation

Local Markdown/HTML target existence and local Markdown anchor correctness are PASS for the exact audited commit. No raw HTML href/src attributes were present in the scanned repository, so the HTML parser ran with zero current attributes to validate. External URL reachability is NOT FULLY VALIDATED. JSON syntax PASS does not prove JSON Schema semantic validity. Runtime, MQL5, CISD strategy, SAST and dependency-vulnerability validation are outside this run.

This current scan supersedes the earlier baseline scan at ae6d85d... and historical PR-branch scan counts above.

## 8. Latest live reference/anchor validation checkpoint — 2026-11-28

- Source branch: assistant/direct-development.
- Exact source commit: e5581770a62253d03e019168e4393f9afee85429.
- Parent: bf3385622962d712e8d6a1a83e623650e2682eee.
- Tree SHA: ecd7470da7d2e0853a43e23326f7c6997feabae7.
- Recursive Tree: 171 entries; 151 blobs; 20 directories; 3,101,815 blob bytes; truncated=false.
- Markdown files scanned: 96.
- Local Markdown/HTML targets: 17; missing targets: 0.
- Invalid local Markdown anchors: 0.
- Raw HTML href/src attributes: 0 present in this repository snapshot.
- JSON files: 10 parsed; invalid JSON: 0.
- Unit tests: 17 ran; result OK.
- External HTTP(S) target occurrences reported by the Validator: 111. This is an occurrence count, not a deduplicated unique-URL count. No external URL was fetched by the Validator.
- Push run 46127940146 and the pre-existing PR #2 run 46127944462 both completed SUCCESS on the exact source SHA e5581770....
- External reference deduplication, canonical-vs-historical classification and reachability testing remain NOT COMPLETED. The current count must not be described as 111 unique URLs or as 111 reachable URLs.

### Acceptance interpretation

Local Markdown/HTML target existence, local Markdown anchor resolution, JSON syntax and the 17 Validator unit tests PASS for the exact source SHA. External URL reachability remains OPEN. This report does not establish JSON Schema semantic conformance, product runtime, CISD strategy behavior, SAST, dependency vulnerability status or trading authorization.

## 9. Post-continuity exact-SHA repository-quality result — 2026-11-28

- Exact tested commit: 35342e4dcf7ce2da29eba78646fe642695bd6ae1.
- Commit Tree SHA: 3da7f0ed54d6b004e7869491636aa1c40d671cd8.
- Recursive inventory: 171 entries; 151 blobs; 20 directories; 3,117,280 bytes; truncated=false.
- Push Check Run 46134639632: COMPLETED / SUCCESS.
- Existing PR #2 pull_request Check Run 46134643782: COMPLETED / SUCCESS.
- Both run logs: 96 Markdown; 17 local Markdown/HTML targets; 0 missing; 0 invalid anchors; 0 raw HTML href/src; 10 JSON; 0 invalid JSON; 17 unit tests OK.
- External HTTP(S) target occurrences: 113. This number is not a unique-URL count and no external target was fetched by CI.
- Therefore local path/anchor and JSON syntax checks PASS at this exact commit. External URL reachability remains OPEN; JSON Schema semantics, product runtime, CISD strategy behavior, SAST, dependency vulnerabilities and trading authorization remain outside scope.
