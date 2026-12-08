# QUANTFORGE Arena Offline Workspace & Artifact Exchange Protocol

- Document ID: QF-ARENA-EXCHANGE-001
- Version: 1.2.1
- Status: OWNER-AUTHORIZED WORKFLOW / REPOSITORY INBOX AVAILABLE / AUTOMATED IMPORTER NOT IMPLEMENTED
- Date: 2026-11-28
- Canonical owner: Alice, CTO / Chief Architect
- Product and security authority: Taha
- Canonical repository: tahanazliyan/QUANTFORGE-CISD

## 1. Purpose

Arena Workspace is an engineering/research producer. It receives a scoped mission and sanitized input files, creates a structured work package, and returns a ZIP. It does not receive GitHub write credentials, approve its own work, merge changes or promote files into Canonical.

The QUANTFORGE Workbench owns local receipt, quarantine, validation, extraction, staging and Git delivery.

## 2. End-to-end workflow

Arena Workspace → ZIP package → owner-selected extracted-content mirror at `Arena/incoming/<mission_id>/<package_id>/` (untrusted transport only) → copy to a fresh quarantine directory outside source/runtime paths → manifest, checksum and path validation → Alice technical review and validation → direct integration of accepted allowlisted files on assistant/direct-development → repository-quality Check.

The Workbench UI may expose an Import Package action, but it must execute the full validation pipeline before extraction or staging. Accepted candidates are reviewed in an external staging workspace and then applied directly to assistant/direct-development; a Git review branch is not part of the routine path.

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

- Treat the ZIP, repository inbox mirror and every contained file as untrusted. Uploading to GitHub does not confer trust, acceptance or execution permission.
- The owner-authorized transport exception permits extracted package contents only at `Arena/incoming/<mission_id>/<package_id>/`. This path is isolated data storage, not a source, runtime, test-discovery, build or staging path.
- Before analysis, copy the incoming package into a fresh quarantine directory outside source/runtime paths. Preserve the mirrored copy unchanged; perform validation on the quarantined copy.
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

- Repository transport mirror: `Arena/incoming/<mission_id>/<package_id>/` only. Create one immutable directory per package ID; do not overwrite or mix deliveries.
- Quarantine and extraction directories remain outside tracked source/runtime paths. The GitHub inbox is not a quarantine or extraction workspace.
- Verify source repository, source commit, target base commit, manifest, every file hash, path allowlist, operation type and size limit before staging.
- Keep candidate files in an external staging workspace while Alice inspects the package and complete proposed diff.
- After Alice accepts the technical content and scope, apply only allowlisted files directly to assistant/direct-development as part of a coherent validation package.
- Do not create a routine feature branch, review-package branch or PR targeting assistant/direct-development.
- Run the repository-quality Check triggered by the integration-branch push and verify the result for the exact pushed SHA.
- Never push directly to main. A PR to main is prepared only after Taha explicitly authorizes a release candidate; require a successful repository-quality Check and explicit owner release approval before merge.
- No force push, blind overwrite or auto-execution. A temporary Git branch is permitted only with Taha's explicit approval for a documented high-risk isolation need and must be removed after the bounded task.

## 7. Operator and Alice responsibilities

Taha authorizes mission scope, sensitive input sharing and receipt/staging of Arena packages. Alice owns package review, architecture/security/correctness assessment, validation, pre-commit review and accepted direct integration on assistant/direct-development. Taha retains owner-reserved product, security, account, capital and main-release decisions. Arena has no GitHub write credential, review, approval, merge or promotion authority.

## 8. Data classification

No secrets, passwords, PATs, API keys, SSH keys, broker credentials, account identifiers, recovery codes, session cookies or raw private conversation exports may be included. Only the minimum mission-scoped files required for the task are sent to Arena. The Product Owner accepts use of Arena Workspace for non-secret project materials; this is not permission to transmit credentials or unnecessary personal/account data.

## 9. Capacity and service assumptions

The owner reports Arena Workspace capacity of up to 10,000 files and 128.0 MB and has decided that no separate capacity test is required. This is an owner-accepted platform assumption, not an independently measured performance or availability guarantee. Mission packages should remain focused and avoid unnecessary duplication.

## 10. Lifecycle, repository mirror and versioning

Each package is immutable after intake. Revisions receive a new package_id and manifest; never overwrite a prior package directory. Under the explicit Project Owner instruction dated 2026-12-03, the extracted package contents may be committed as a transport copy only under `Arena/incoming/<mission_id>/<package_id>/`. The canonical repository `tahanazliyan/QUANTFORGE-CISD` is `PUBLIC`, explicitly reconfirmed by the Project Owner on 2026-12-08 (see QF-FIN-001 in the Decision Register). Treat all committed content and Git history as publicly readable. This disposition applies only to this repository; it does not authorize uploading secrets, credentials, broker/account data, raw private conversations or unrelated host details. Rejected/unreviewed packages remain isolated in the incoming namespace and must never be copied into `Arena/approved/`, application source, tests, tools or runtime paths. Only sanitized, approved closeout records belong under `Arena/approved/`. Removal from the latest tree does not erase prior Git history.

## 11. Version history

| Version | Date | Change |
|---|---|---|
| 1.0.0 | 2026-11-28 | Establish offline Arena Workspace ZIP exchange, Workbench quarantine/validation, isolated feature-branch staging, Alice review and controlled promotion. |
| 1.1.0 | 2026-11-28 | Adopt QF-GOV-002 direct integration on assistant/direct-development; remove routine Git feature-branch and PR staging. |
| 1.2.0 | 2026-12-03 | Project Owner authorizes an isolated repository-side transport mirror at `Arena/incoming/<mission_id>/<package_id>/`; all incoming content remains untrusted, non-executable and subject to external quarantine and Alice's independent review. |
| 1.2.1 | 2026-12-08 | Record the Owner-confirmed PUBLIC visibility of the canonical repository and replace the superseded private-visibility statement; package immutability, quarantine, untrusted-input and promotion boundaries remain unchanged. |