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
