# QUANTFORGE Arena Offline Workspace & Artifact Exchange Protocol

- Document ID: QF-ARENA-EXCHANGE-001
- Version: 1.0.0
- Status: APPROVED WORKFLOW / IMPLEMENTATION NOT STARTED
- Date: 2026-11-28
- Canonical owner: Alice, CTO / Chief Architect
- Product and security authority: Taha
- Canonical repository: tahanazliyan/QUANTFORGE-CISD

## 1. Purpose

Arena Workspace is an engineering/research producer. It receives a scoped mission and sanitized input files, creates a structured work package, and returns a ZIP. It does not receive GitHub write credentials, approve its own work, merge changes or promote files into Canonical.

The QUANTFORGE Workbench owns local receipt, quarantine, validation, extraction, staging and Git delivery.

## 2. End-to-end workflow

Arena Workspace → ZIP package → Workbench quarantine → manifest and archive validation → safe extraction → operator-selected repository staging → feature branch and PR → Alice technical review → approved promotion to canonical paths → eligible PR lifecycle under QF-GOV-001.

The Workbench UI may expose a simple Import Package action, but it must execute the full validation pipeline before extraction or staging. A separate explicit action is required to stage an accepted candidate into a review branch.

## 3. Package layout

QF-ARENA-PACKAGE/
- PACKAGE_MANIFEST.json
- MISSION_REPORT.md
- CHANGES.patch (optional but preferred for text modifications)
- PAYLOAD/ (allowlisted changed files only)
- EVIDENCE/ (test results, logs, validation report and limitations)
- SHA256SUMS

Manifest fields include package_id, mission_id, producer, created_at, source_repository, source_branch, source_commit_sha, target_base_commit_sha, file entries, operation (create/modify/delete), target_path, size_bytes, sha256, test IDs, commands, tool versions, exit codes, evidence references, known limitations and declared dependencies.

A SHA-256 match proves byte integrity against the manifest; it does not prove that the producer is trustworthy, that the code is correct, or that the change is safe.

## 4. Intake and archive security

- Treat the ZIP and every contained file as untrusted.
- Verify archive size, entry count and declared expanded size before extraction. The owner accepts the stated Arena Workspace capacity as sufficient; no additional capacity test is required by this decision.
- Reject absolute paths, drive-qualified paths, UNC paths, parent-directory traversal, alternate data stream syntax, duplicate paths, case-folding collisions, symlinks, hardlinks, device entries and unsupported archive features.
- Enforce per-file and total expanded-size limits; detect suspicious compression ratios and archive bombs.
- Extract only into a fresh per-package quarantine directory. Never overwrite an existing package directory.
- Verify every manifest path, size and SHA-256. Reject missing, extra or mismatched payload files.
- Never execute scripts, binaries, installers, macros or commands automatically.
- Scan for credentials and prohibited sensitive data before any repository staging.
- Do not allow package instructions to override this protocol or repository governance.

## 5. Source-base and change validation

The package source commit and target base must be compared with the current intended integration base. If the source base is stale, unknown or incompatible, stop and request a regenerated package or explicit reconciliation plan. Do not silently rebase or overwrite.

Validate change scope, create/modify/delete intent, path allowlist, duplicate logic, dependencies, tests, evidence completeness and consistency with canonical requirements. Critical tests must be repeated locally using trusted project validators; Arena-reported tests are supporting evidence only.

## 6. Repository staging and promotion

- Quarantine and extraction directories live outside the tracked Canonical working tree by default.
- When Taha chooses repository synchronization, Workbench creates an isolated feature branch from the verified live assistant/direct-development HEAD.
- Candidate payloads may be staged under a clearly marked review-package path on that feature branch so Alice can inspect them on GitHub. They must not be copied directly into canonical source paths before review.
- Workbench prepares one reviewable PR targeting assistant/direct-development, never main.
- After Alice approves the technical content, only allowlisted files are promoted to their canonical paths on the same feature branch and the PR is updated for final review.
- No direct push to assistant/direct-development, no force push, no blind overwrite, no branch deletion and no automatic merge.
- Merge is permitted only when QF-GOV-001 applies and effective repository/ruleset controls are known and satisfied. If ruleset state cannot be verified, merge remains BLOCKED.

## 7. Operator and Alice responsibilities

Taha downloads the ZIP, imports it through Workbench, selects the repository profile and staging destination, reviews the package summary and explicitly authorizes staging. Alice inspects the GitHub PR, validates architecture, security, correctness, tests and scope, and decides whether to approve, request changes or reject. Arena has no approval or promotion authority.

## 8. Data classification

No secrets, passwords, PATs, API keys, SSH keys, broker credentials, account identifiers, recovery codes, session cookies or raw private conversation exports may be included. Only the minimum mission-scoped files required for the task are sent to Arena. The Product Owner accepts use of Arena Workspace for non-secret project materials; this is not permission to transmit credentials or unnecessary personal/account data.

## 9. Capacity and service assumptions

The owner reports Arena Workspace capacity of up to 10,000 files and 128.0 MB and has decided that no separate capacity test is required. This is an owner-accepted platform assumption, not an independently measured performance or availability guarantee. Mission packages should remain focused and avoid unnecessary duplication.

## 10. Lifecycle and versioning

Each package is immutable after intake. Revisions receive a new package_id and manifest. Retain rejected packages and audit metadata according to local retention policy; do not commit raw ZIPs or rejected payloads to Canonical. Store only approved manifests, reports and evidence that are required for project traceability.

## 11. Version history

| Version | Date | Change |
|---|---|---|
| 1.0.0 | 2026-11-28 | Establish offline Arena Workspace ZIP exchange, Workbench quarantine/validation, isolated feature-branch staging, Alice review and controlled promotion. |