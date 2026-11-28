> Workbench alignment notice (2026-11-28): This document remains the canonical functional specification for the Local Operations capability subset intended to sit under Workbench. The Workbench application and Arena ZIP importer are NOT IMPLEMENTED. This specification does not define a separate product or override the Workbench Product Charter / System Architecture.
>
> Delivery supersession notice: the former M-0003 dedicated Arena identity, personal-fork, upstream arena-staging and cross-fork PR path in §§10 and 12 is HISTORICAL / SUPERSEDED by QF-ARENA-008, QF-SEC-003 and QF-GOV-002. Do not execute that old path; Arena has no GitHub write identity or PR/merge authority.

# QUANTFORGE Workbench — Local Operations Subsystem (LOC-0 Specification and Acceptance Contract)

- Document ID: QF-LOC-0-SPEC-001
- Version: 0.2.0
- Status: CANONICAL SPECIFICATION / LOC-0 EXIT GATES AC-001 AND AC-002 REVIEWED
- Date: 2026-11-25
- Last updated: 2026-11-28
- Scope: Requirements traceability, threat model, job registry, evidence contracts and acceptance tests
- Canonical implementation boundary: Existing Local Validation Bridge; no duplicate domain validator

## 1. Purpose and decision boundary

LOC-0 freezes the smallest safe contract for a deterministic local evidence pipeline before executable orchestration is built.

LOC-0 is a specification and acceptance-design phase. It is not a completed executable prototype and does not authorize MT5 integration, WPF, broker/account access, arbitrary shell execution, GitHub publication automation, Strategy Tester automation or live trading.

Approved architecture relationship and delivery gates:
1. LOC-0 remains the canonical specification for Local Operations requirements, trust boundaries, registry/evidence contracts and acceptance design.
2. QUANTFORGE Workbench is the primary Windows desktop product: Python Core, PySide6 UI subject to license review, MQL5 adapter and PowerShell 7 host support. Workbench is NOT IMPLEMENTED.
3. The former LOC-1 PowerShell-first prototype plan and LOC-5 WPF shell are HISTORICAL / SUPERSEDED as the primary application plan; compatible requirements may be reused only after review against Workbench Architecture.
4. Arena ZIP intake/quarantine is owned by QF-ARENA-008 / QF-SEC-003 and the Arena Offline Exchange Protocol; the importer is NOT IMPLEMENTED.
5. Any future MT5 adapter remains READ_ONLY and separately gated. Demo is NOT AUTHORIZED; LIVE is DISABLED / LOCKED / NOT AUTHORIZED.
6. No implementation mission is authorized merely by this sequence; a bounded Workbench mission requires separate scope and acceptance.

## 2. Requirements traceability

| ID | Requirement | Canonical source | LOC-0 contract | Acceptance evidence |
|---|---|---|---|---|
| LOC-R-001 | Reuse existing validation/domain logic | Company Operating Model §5.1; Local Validation Bridge §§2–4 | Registered job adapter invokes existing scripts; no duplicate schema/semantic/CISD rules | Inventory maps each job to existing script or explicitly identifies new work |
| LOC-R-002 | Windows orchestration | Company Operating Model §5.2; Product Requirements | PowerShell 7 orchestrator, Python task executors | Synthetic CLI run on supported Windows environment in LOC-1 |
| LOC-R-003 | No local AI/API dependency | Company Operating Model §§3, 5 | Deterministic local execution only | Dependency audit; no AI SDK/API configuration |
| LOC-R-004 | Registered jobs only | Company Operating Model §5.2; Product Requirements §5 | Versioned Job Registry and exact allowlist | Unknown ID/version/path rejected |
| LOC-R-005 | Sequential default | Company Operating Model §5.2 | One job at a time; future parallelism requires explicit dependencies | Order and stop-on-failure tests |
| LOC-R-006 | Synthetic-first | Product Requirements §11 | Fixtures require no MT5, broker or account | Entire LOC-1 acceptance suite runs offline on fixtures |
| LOC-R-007 | Structured provenance | Company Operating Model §5.4 | JSON manifest and Markdown report | Schema and cross-field validation |
| LOC-R-008 | SHA-256 integrity | Company Operating Model §5.4 | Hash every declared input/output; verify before export | Tamper and mismatch negative tests |
| LOC-R-009 | External evidence store | Company Operating Model §5.4; Product Requirements §6 | Output root outside repository by default | Path-boundary tests |
| LOC-R-010 | Fail-closed behavior | Company Operating Model §§5.2, 7 | Unknown, malformed, ambiguous, timeout or incomplete => BLOCKED/FAILED/INDETERMINATE | Negative test matrix |
| LOC-R-011 | Explicit execution/cancellation | Product Requirements §§5, 8 | User initiates each run; cancellation is recorded | Cancel/timeout tests |
| LOC-R-012 | Explicit sanitized GitHub export | Company Operating Model §5.5 | Export is a separate future action; no automatic push | Allowlist/redaction contract and rejection tests |
| LOC-R-013 | MT5 read-only first adapter | Company Operating Model §5.3 | Not in LOC-0/1; future adapter exposes read-only operations | Separate LOC-3 security/interface gate |
| LOC-R-014 | WPF deferred | Company Operating Model §§5–6 | No GUI in LOC-0/1 | Scope inspection |
| LOC-R-015 | No secrets/raw private exports | Company Operating Model §7; AI Operating Protocol | Data classification and redaction; hash is not sanitization | Secret-marker/private-data fixture rejection |

## 2.1 Decision-to-requirement traceability

| Decision ID | Requirement coverage | Acceptance coverage |
|---|---|---|
| QF-LOC-001 | LOC-R-001, LOC-R-002, LOC-R-004, LOC-R-005 | LOC-AC-002 through LOC-AC-007 |
| QF-LOC-002 | LOC-R-002, LOC-R-014 | LOC-AC-017 plus explicit WPF scope inspection |
| QF-LOC-003 | LOC-R-003 | LOC-AC-017 |
| QF-LOC-004 | LOC-R-013 | LOC-AC-017 and separate LOC-3 gate |
| QF-LOC-005 | LOC-R-001, LOC-R-004, LOC-R-007, LOC-R-008, LOC-R-010 | LOC-AC-002 through LOC-AC-016 |
| QF-LOC-006 | LOC-R-002, LOC-R-005, LOC-R-006, LOC-R-010, LOC-R-014 | LOC-AC-003 through LOC-AC-019 |
| QF-LOC-007 | LOC-R-002, LOC-R-010 | LOC-AC-011, LOC-AC-013, LOC-AC-017 |
| QF-LOC-008 | LOC-R-004, LOC-R-005, LOC-R-010, LOC-R-011 | LOC-AC-005, LOC-AC-006, LOC-AC-007, LOC-AC-014 |
| QF-LOC-009 | LOC-R-007, LOC-R-008 | LOC-AC-004, LOC-AC-016 |
| QF-EVD-001 | LOC-R-007, LOC-R-008, LOC-R-009, LOC-R-010 | LOC-AC-009 through LOC-AC-016, LOC-AC-018, LOC-AC-019 |
| QF-EVD-002 | LOC-R-012, LOC-R-015 | LOC-AC-015, LOC-AC-020 |

### LOC-0 exit review

Alice reviewed the decision-to-requirement-to-acceptance crosswalk against the active Decision Register. AC-001 is satisfied as a documentation/traceability gate. This is a technical review result, not an executed software test or independent third-party approval.

## 2.2 Existing Local Validation Bridge inventory and adapter boundary

| Capability | Existing canonical implementation | LOC-1 treatment |
|---|---|---|
| Safe repository synchronization | tools/local-validation/Sync-Repository.ps1 | Existing state-changing operation; excluded from the synthetic-only LOC-1 job. |
| CISD Draft 2020-12 schema validation | tools/cisd-validation/validate_schema.py and requirements-schema.txt | Reuse unchanged for CISD event contracts; do not copy domain rules. Reuse the jsonschema library for LOC envelope schemas. |
| CISD semantic validation | tools/cisd-validation/validate_semantics.py and test_validate_semantics.py | Future exact-path registered adapter; no duplicate CISD semantics. |
| RP-01 source/swing validation | tools/cisd-validation/rp01_source_swing.py and matching tests | Future exact-path/hash-pinned adapter. |
| RP-01 evidence-integrity validation | tools/cisd-validation/rp01_evidence_integrity.py and matching tests | Future exact-path/hash-pinned adapter. |
| Other specialist validators | tools/cisd-validation/* specialist modules and tests | Admit only by exact path and versioned registry entry; no wildcard execution. |
| MetaEditor compilation | tools/local-validation/compile_ea.py via Run-LocalValidation.ps1 | Deferred; not part of LOC-1 synthetic acceptance. |
| Composite PowerShell wrappers | Run-LocalValidation.ps1 and Run-SchemaValidationWithClipboard.ps1 | Not generic LOC-1 jobs: they include sync and/or clipboard/report/compile side effects. |
| LOC registry/manifest/report/path/hash/lock orchestration | No generic LOC implementation found in inspected tree | New LOC infrastructure; orchestration/evidence plumbing, not duplicate CISD validation. |
| Synthetic evidence-check task | No existing equivalent found | New minimal deterministic LOC-1 test task. |

AC-002 is satisfied as an inventory/documentation gate. This inventory does not authorize running any existing domain validator during LOC-1.

## 3. System context and trust boundaries

### 3.1 Actors and assets

Actors:
- Owner/operator: selects an approved run profile and explicitly starts or cancels a job.
- Alice: architecture owner, mission author and technical reviewer.
- Arena: future bounded executor; no local execution privilege or canonical promotion authority is implied.
- Local orchestrator: deterministic PowerShell 7 process.
- Registered Python task: reviewed, versioned executable operation.
- Existing Local Validation Bridge: trusted only for its documented functions and approved source commit.
- GitHub: source/version authority; remote repository content is untrusted until reviewed.

Assets:
- Source repository and exact commit identity.
- Job registry and script allowlist.
- Synthetic or later approved input artifacts.
- Run manifest, report, stdout/stderr and logs.
- Output directory and SHA-256 digests.
- GitHub credentials held by secure credential manager (never read or copied by LOC jobs).

### 3.2 Trust boundaries

TB-01 — Repository to local machine: remote files may be stale, malformed or malicious. Synchronization uses existing safe-sync rules; no fetched script executes merely because it exists in Git.

TB-02 — Registry to process launch: only a reviewed registry entry selects an executable. User input may select job ID/version and validated parameters, never a command line, executable path, script path or shell fragment.

TB-03 — Orchestrator to task: pass structured arguments, use a fixed interpreter profile, capture stdout/stderr/exit code, enforce timeout and never interpret task output as orchestration instructions.

TB-04 — Task to filesystem: every output resolves beneath the run-specific output root; reject traversal, absolute-path escape, symlink/reparse-point escape, unexpected file type and undeclared outputs.

TB-05 — Evidence store to GitHub: local artifacts are private by default. Only a separate explicit export step may select allowlisted sanitized outputs. Hashing is integrity evidence, not confidentiality or redaction.

TB-06 — Local validation to trading environment: LOC-0/1 has no MT5 write, broker, account, order, position or AutoTrading capability.

### 3.3 Threat model and mitigations

| Threat | Example | Required control | Failure outcome |
|---|---|---|---|
| Command injection | Parameter contains shell syntax | No arbitrary command strings; typed parameter schema; structured argument passing | REJECTED |
| Registry tampering | Script path/hash changed without review | Versioned registry, pinned SHA-256, source commit, review | BLOCKED |
| Path traversal | Parent-directory escape | Canonical path containment and reparse-point checks | REJECTED |
| Unexpected executable | Registry points to arbitrary EXE | Fixed interpreter allowlist; repository-relative registered script only | BLOCKED |
| Remote prompt/script injection | Task output asks runner to launch another command | Treat repository content/output as data; no dynamic instruction execution | BLOCKED |
| Output pollution | Task writes undeclared files | Per-run isolated output root and output inventory | INDETERMINATE |
| Hash mismatch | Artifact changed after capture | SHA-256 at capture and pre-export verification | FAILED |
| Secret leakage | Token/account ID in logs | No credential collection; redaction scan; public export allowlist | BLOCKED |
| Timeout/resource exhaustion | Hung task or oversized output | Per-job timeout, output caps, cancellation, stop-on-failure | TIMED_OUT |
| Concurrent mutation | Two runs write same target | Single-run lock; unique run directory; no parallelism in LOC-1 | BLOCKED |
| Partial execution | Later task runs after prerequisite fails | Sequential dependency chain and stop-on-first-non-success | BLOCKED |
| False success | Exit 0 but report incomplete | Validate output schema and evidence; derive status from all gates | INDETERMINATE |
| Symlink/reparse escape | Output link points outside run directory | Reject reparse points; verify final resolved path | REJECTED |
| Log injection | Control chars spoof report fields | Structured JSON capture; escape untrusted text in Markdown | SANITIZED |
| TOCTOU | Script changes after preflight | Recheck pinned hashes immediately before launch; immutable run snapshot | BLOCKED |

### 3.4 Residual risk and execution model

PowerShell + Python under the user's Windows account is not an OS sandbox. Allowlisting, hash pinning and review reduce accidental/dynamic execution risk but do not contain a malicious approved script. LOC-1 must run without elevation, use reviewed script bytes, use synthetic fixtures and a dedicated output directory, avoid network APIs and never read credential stores, browser profiles or MT5 account data. The network restriction is a code-level contract, not a claim of OS network isolation.

Any future hostile-code isolation requirement needs a separate Windows sandbox/container/AppContainer design and security review; it must not be assumed to exist in LOC-1.

## 4. Versioned Job Registry and execution allowlist

### 4.1 Registry invariants

Each executable operation is identified by immutable pair job_id + version. A version is never silently repointed to different script bytes; behavior changes require a new version or job ID.

Required fields:
- job_id: stable lowercase identifier matching ^[a-z][a-z0-9-]{2,63}$.
- version: semantic version MAJOR.MINOR.PATCH.
- display_name: human-readable label.
- executor: enum python or powershell; no arbitrary executable path.
- script_path: repository-relative path, no absolute path, traversal or reparse point.
- script_sha256: 64 lowercase hexadecimal characters, pinned to reviewed source bytes.
- script_source_commit: exact 40-hex commit that introduced the exact pinned script bytes; it must be an ancestor of the run's repository commit. The actual runtime HEAD is recorded separately in manifest.repository.commit.
- parameter_schema: closed schema; additionalProperties=false.
- input_allowlist: declared logical inputs and permitted roots/extensions.
- output_allowlist: declared relative outputs beneath the run root.
- timeout_seconds: bounded integer, default 300, maximum 1800 for LOC-1.
- max_output_bytes: bounded stdout/stderr plus artifact budget.
- network_access: false for LOC-1.
- requires_mt5: false for LOC-0/1.
- execution_mode: sequential only in LOC-1.
- expected_exit_codes: explicit; zero is necessary but not sufficient for PASS.
- evidence_requirements: required manifest/report/output keys.

### 4.2 Illustrative registry fragment

    {
      "registry_schema_version": "1.0.0",
      "registry_id": "quantforge-local-jobs",
      "registry_version": "1.0.0",
      "jobs": [{
        "job_id": "synthetic-evidence-check",
        "version": "1.0.0",
        "display_name": "Synthetic Evidence Check",
        "executor": "python",
        "script_path": "tools/local-control-center/jobs/synthetic_evidence_check.py",
        "script_sha256": "<reviewed-64-character-sha256>",
        "script_source_commit": "<40-character-commit-sha>",
        "parameter_schema": {
          "type": "object",
          "properties": {
            "fixture_id": {"type": "string", "enum": ["fixture-valid-01"]}
          },
          "required": ["fixture_id"],
          "additionalProperties": false
        },
        "input_allowlist": ["fixtures/synthetic/fixture-valid-01.json"],
        "output_allowlist": ["results/summary.json"],
        "timeout_seconds": 300,
        "max_output_bytes": 1048576,
        "network_access": false,
        "requires_mt5": false,
        "execution_mode": "sequential",
        "expected_exit_codes": [0],
        "evidence_requirements": ["summary.json", "input_sha256", "output_sha256"]
      }]
    }

The example hashes are placeholders and are not executable pins. No registry entry is executable until its real script bytes, source commit and hash are reviewed and tested.

### 4.3 Execution algorithm

1. Validate registry schema and uniqueness of job_id + version.
2. Resolve the exact requested pair; reject unknown or duplicate entries.
3. Verify repository identity, branch, clean/safe source state and source commit.
4. Resolve repository-relative script path and prove containment under repository root.
5. Reject symlinks/reparse points and unregistered executables.
6. Recompute and compare pinned script SHA-256 immediately before launch.
7. Validate parameters against the closed schema.
8. Create a unique run directory outside the Git working tree.
9. Write a PREPARED manifest before process launch.
10. Launch only the fixed approved interpreter with structured arguments; never concatenate shell command text.
11. Capture timestamps, stdout, stderr, exit code and timeout/cancellation.
12. Inventory outputs; reject undeclared files, path escapes and invalid output types.
13. Hash declared inputs/outputs; validate required output schemas.
14. Derive final status from all gates; write final manifest and Markdown report.
15. Never export to GitHub automatically.

## 5. JSON Run Manifest contract

### 5.1 Required top-level fields

- manifest_schema_version
- run_id (UUID)
- run_status: PREPARED, RUNNING, PASSED, FAILED, BLOCKED, INDETERMINATE, CANCELLED or TIMED_OUT
- created_at_utc, started_at_utc, finished_at_utc (RFC 3339 UTC)
- repository: url, branch, commit, working_tree
- runtime: os, powershell_version, python_version, architecture
- registry: id, version, sha256
- jobs[]: job identity, executor, script path/hash, sanitized parameters, start/end, exit code, stdout/stderr artifact refs, status, warnings
- artifacts[]: logical name, relative path, media type, byte size, SHA-256, classification, required/optional flag
- summary: passed/failed/blocked/indeterminate counts
- limitations[], warnings[], export_eligibility

### 5.2 Integrity and privacy invariants

- Hashes are lowercase SHA-256 hex of exact file bytes; no text normalization unless a future contract defines canonicalization.
- Manifest never embeds raw inputs, credentials, account identifiers or private conversation data.
- Store only sanitized parameters; secret-like parameter names are prohibited.
- Every artifact path is relative to the run root and resolves within it.
- A hash proves byte identity only, not origin authenticity, safety, correctness or confidentiality.
- Manifest and report share run_id. Avoid self-referential hashing: hash artifacts first, serialize final manifest, then hash the manifest externally in a sidecar checksum file.

### 5.3 Illustrative manifest fragment

```json
{
  "manifest_schema_version": "1.0.0",
  "run_id": "00000000-0000-4000-8000-000000000001",
  "run_status": "PASSED",
  "created_at_utc": "2026-11-25T08:00:00Z",
  "started_at_utc": "2026-11-25T08:00:01Z",
  "finished_at_utc": "2026-11-25T08:00:03Z",
  "repository": {
    "url": "https://github.com/tahanazliyan/QUANTFORGE-CISD",
    "branch": "assistant/direct-development",
    "commit": "0000000000000000000000000000000000000000",
    "working_tree": "CLEAN"
  },
  "runtime": {
    "os": "Windows",
    "powershell_version": "7.x",
    "python_version": "3.x",
    "architecture": "x64"
  },
  "registry": {
    "id": "quantforge-local-jobs",
    "version": "1.0.0",
    "sha256": "0000000000000000000000000000000000000000000000000000000000000000"
  },
  "jobs": [],
  "artifacts": [],
  "summary": {"passed": 1, "failed": 0, "blocked": 0, "indeterminate": 0},
  "limitations": [],
  "warnings": [],
  "export_eligibility": "LOCAL_ONLY"
}
```

The sample is illustrative only; zero hashes/commit are placeholders and must never be accepted as valid provenance. Use the non-circular script pinning procedure in LOC-1 Implementation Plan: commit script bytes first, then commit the registry pin referencing that earlier script-source commit.

## 6. Markdown Report contract

Every run produces report.md with:
1. Title and run ID.
2. Overall status and UTC start/end/duration.
3. Repository URL, branch, exact commit and working-tree state.
4. Job ID/version, script path/hash and execution order.
5. Runtime/tool versions.
6. Inputs/outputs (logical names, sizes, SHA-256, classification; no raw sensitive contents).
7. Per-job status, exit code, timeout/cancellation and stdout/stderr references.
8. Summary counts.
9. Warnings, limitations, failure details and stop reason.
10. Export eligibility and manifest/checksum references.

Markdown is a human-readable projection of the manifest, not a second authority. If report and manifest disagree, the run is INDETERMINATE and cannot be exported.

## 7. Status derivation

- PASSED: every required job/evidence gate passed; output schemas valid; hashes verified; no undeclared outputs; no invalidating warning.
- FAILED: a required task executed and returned substantive failure, hash mismatch, invalid output or failed assertion.
- BLOCKED: prerequisite, permission, registry, path or runtime check prevented execution.
- INDETERMINATE: outcome/evidence is ambiguous, incomplete, inconsistent or unverifiable.
- CANCELLED: explicit user cancellation; partial outputs retained but never reported PASSED.
- TIMED_OUT: required process exceeded timeout; no downstream job runs.
- PREPARED/RUNNING: transient only; incomplete runs are non-exportable.

Exit code zero alone never establishes PASSED. Any non-PASSED required job stops the sequential run.

## 8. Acceptance criteria — LOC-0 contract and LOC-1 prototype

| AC | Requirement | Positive evidence | Negative/adversarial evidence |
|---|---|---|---|
| LOC-AC-001 | Traceability complete | Every QF-LOC/QF-EVD requirement maps to contract and test | Unmapped requirement fails review |
| LOC-AC-002 | Existing bridge reused | Inventory maps each job to existing script, inputs, outputs and limits | Duplicate schema/semantic validator rejected |
| LOC-AC-003 | Registry deterministic | Unique ID/version resolves one exact entry | Duplicate ID/version or unknown version rejected |
| LOC-AC-004 | Script pin enforced | Correct script SHA permits preflight | One-byte change blocks launch |
| LOC-AC-005 | No arbitrary execution | Registered job launches fixed interpreter/script | User-supplied executable/path/shell fragment rejected |
| LOC-AC-006 | Parameter schema closed | Valid typed fixture accepted | Unknown property, wrong type, injection string rejected |
| LOC-AC-007 | Sequential stop-on-failure | Job B starts only after Job A passes | Failure/timeout in A prevents B |
| LOC-AC-008 | Path confinement | Declared output remains inside run root | Traversal, absolute path, symlink/reparse escape rejected |
| LOC-AC-009 | Output inventory | Declared outputs captured and hashed | Undeclared file => INDETERMINATE |
| LOC-AC-010 | SHA-256 integrity | Recomputed digest matches exact bytes | Tamper/mismatch => FAILED |
| LOC-AC-011 | Manifest schema | Complete fixture validates against versioned schema | Missing field, malformed timestamp, invalid enum rejected |
| LOC-AC-012 | Report/manifest consistency | Shared run ID and matching derived status | Contradictory status/counts => INDETERMINATE |
| LOC-AC-013 | Fail-closed statuses | Missing runtime => BLOCKED; assertion failure => FAILED | Exit 0 with missing evidence cannot pass |
| LOC-AC-014 | Timeout/cancel | Timeout and cancellation captured distinctly | No downstream task after timeout/cancel |
| LOC-AC-015 | Privacy/export boundary | Synthetic public-safe fixture passes scan | Secret/account/private-export marker blocks export |
| LOC-AC-016 | Provenance | Exact repo/branch/commit/runtime/registry/script hashes | Missing/moving source identity blocks run |
| LOC-AC-017 | Offline synthetic mode | LOC-1 suite runs without MT5/broker/network | MT5/account/network dependency rejected |
| LOC-AC-018 | Output isolation | Run artifacts outside Git working tree | Output inside repository/outside approved root rejected |
| LOC-AC-019 | Single-run lock | One run acquires lock | Concurrent run blocked without overwriting evidence |
| LOC-AC-020 | Reviewable delivery | Sanitized allowlisted artifacts and immutable test report | Raw reports, secrets or unallowlisted files rejected |

LOC-AC-001/002 and contract completeness are LOC-0 exit gates. Executable ACs are LOC-1 tests; authoring them here does not mean they were executed.

## 9. Synthetic fixture set

LOC-1 must include deterministic fixtures with no external dependency:
- fixture-valid-01.json: valid synthetic input and deterministic expected output.
- fixture-invalid-schema-01.json: required field missing.
- fixture-invalid-parameter-01.json: unknown parameter.
- fixture-path-traversal-01.json: attempted output path escape.
- fixture-secret-marker-01.json: fake token/account marker for rejection tests; never a real credential.
- fixture-hash-tamper-01.bin: controlled byte mutation for digest mismatch.
- fixture-timeout-job: bounded test double exceeding a short test timeout.
- fixture-failure-job: nonzero exit proving stop-on-failure.

Fixtures are synthetic, labelled, deterministic and contain no user or broker data.

## 10. Historical mission and delivery plan — M-0003 fork workflow SUPERSEDED

### M-0003 — Local Evidence Pipeline Prototype: LOC-0 (HISTORICAL)

Execution state: HISTORICAL / SUPERSEDED / NOT AUTHORIZED. Arena identity and fork-delivery are no longer prerequisites; the current ZIP exchange workflow is governed by QF-ARENA-008 / QF-SEC-003.

Allowed after the gate opens:
- Inspect this specification and existing bridge files.
- Implement LOC-0 schema/fixture/test assets only within an explicit mission allowlist.
- Use synthetic fixtures only.
- Produce traceability report, threat-model review, JSON schemas, Markdown report template, positive/negative tests and evidence.
- Prepare a PR from the dedicated personal fork to upstream arena-staging.

Forbidden:
- Direct upstream pushes or upstream Write/Maintain/Admin permissions.
- Any access to private QUANTFORGE-CISD source or user local files.
- Real MT5/broker/account data, credentials or raw ChatGPT exports.
- Arbitrary shell execution, network calls, dynamic package installation or self-modifying scripts.
- MT5 integration, WPF, Strategy Tester, order/account operations or live trading.
- Self-approval, canonical promotion or merge.

Alice review gates:
1. Verify exact fork owner and head repository.
2. Verify no upstream collaborator write permission for Arena identity.
3. Verify PR base is arena-staging, never main.
4. Review complete diff, scripts, dependencies, tests, evidence and public-data exposure.
5. Review deterministic tests; classify unavailable Windows tests as NOT_EXECUTED/BLOCKED.
6. Merge only if acceptance criteria and repository rules pass.

Stop conditions: identity mismatch; wrong PR base; unallowlisted path; secret/private data; new network/arbitrary execution behavior; changed approved semantics; missing evidence; failed checks; unresolved high-severity finding.

## 11. Open questions intentionally deferred

- Exact Windows sandbox/isolation technology, if hostile-code execution is ever required.
- Cross-process job scheduling and safe parallelism.
- GUI design and WPF packaging.
- MT5 read-only transport and terminal discovery.
- GitHub export UI and redaction implementation.
- Long-term log retention, rotation and disk quota.

These are not blockers for LOC-0 specification but must be decided before the phase that needs them.

## 12. Status and evidence ledger

| Item | Status | Evidence |
|---|---|---|
| Workbench Local Operations subsystem direction | DECIDED / SPECIFIED | Owner-approved Workbench Charter, System Architecture and Company Operating Model; application not implemented |
| Existing Local Validation Bridge | IMPLEMENTED for current validators | LOCAL_VALIDATION_BRIDGE.md and tools/local-validation |
| LOC-0 requirements/threat/contracts | SPECIFIED / MERGED / AC-001 and AC-002 REVIEWED | Decision crosswalk and bridge inventory in §§2.1–2.2 |
| Job runner prototype | NOT IMPLEMENTED | LOC-1 not started |
| Manifest/report schema files | SPECIFIED conceptually; executable schemas NOT IMPLEMENTED | This contract |
| Synthetic fixture execution | NOT EXECUTED | No run evidence |
| Former Arena identity/fork/cross-fork PR delivery | SUPERSEDED / NOT REQUIRED | Replaced by QF-ARENA-008 and QF-SEC-003; no Arena GitHub write identity is required |
| Arena ZIP intake/quarantine/importer | SPECIFIED / NOT IMPLEMENTED | Arena Offline Exchange Protocol; Workbench integration not built |\n| MT5 read-only adapter | NOT IMPLEMENTED / OUT OF SCOPE | Separate owner-authorized gate |
| PySide6 Workbench UI | APPROVED ARCHITECTURE DIRECTION / NOT IMPLEMENTED | Workbench Charter; license review required before distribution |
| Broker/live trading | PROHIBITED / NOT AUTHORIZED | Governance and risk boundaries |

## 13. Change control

Changes to job trust, executable allowlists, path boundaries, data classification, evidence publication, MT5 access or live-operation boundaries require a versioned decision and review. Preserve prior versions; never silently broaden execution authority.

## 14. Current Workbench and Arena exchange alignment — 2026-11-28

- LOC-0 remains a subsystem specification under QUANTFORGE Workbench; it is not a separate product shell.
- The older M-0003 personal-fork / dedicated GitHub identity / cross-fork PR plan is retained as history only and is SUPERSEDED. Do not execute its old "Allowed after gate opens" steps.
- Current Arena delivery: untrusted ZIP package, external quarantine, manifest/hash/path/size checks, no auto-execution, Alice technical review, then allowlisted direct integration on assistant/direct-development under QF-GOV-002. No Arena GitHub Write/Approval/Merge/Promotion authority.
- Workbench application and Arena ZIP importer: NOT IMPLEMENTED. This document's specification status does not imply execution or acceptance evidence.

## 15. Version history

| Version | Date | Change |
|---|---|---|
| 0.2.0 | 2026-11-28 | Align LOC-0 as Workbench Local Operations subsystem; supersede M-0003 personal-fork/cross-fork PR delivery; correct Arena ZIP and Workbench implementation status. |
