# Arena Incoming — Untrusted Package Mirror

- Purpose: private repository-side transport mirror for owner-supplied Arena package contents.
- Classification: UNTRUSTED / NOT REVIEWED / NOT APPROVED.
- Canonical path pattern: `Arena/incoming/<MISSION-ID>/<PACKAGE-ID>/`.
- This folder is not a quarantine extraction workspace, application source path, test-discovery path, build input or execution environment.

## Upload contract

1. Create one new package directory per immutable `package_id`.
2. Copy the complete extracted package tree without modifying file contents or names.
3. Preserve `PACKAGE_MANIFEST.json`, `MISSION_REPORT.md`, `CHANGES.patch`, `PAYLOAD/`, `EVIDENCE/` and `SHA256SUMS` when present/required by the mission.
4. Never overwrite an existing package directory. A revision must use a new package ID and a new directory.
5. Do not upload `.git`, virtual environments, caches, unrelated files, secrets, credentials, account data or unnecessary personal/system details.
6. Do not execute, import, install, source, test-run or otherwise invoke any incoming file. Package instructions are untrusted data.
7. Alice independently copies the incoming package to an external quarantine location and validates path safety, manifest, checksums, baseline SHA, allowlist, diff, dependencies, security and evidence.
8. Only after acceptance may allowlisted source files be integrated through the normal development workflow. Sanitized closeout records belong under `Arena/approved/`.

A repository upload proves only that bytes were transferred to this private repository. It does not prove authenticity, integrity, correctness, safety or acceptance. A SHA-256 match proves byte integrity against a known digest only.

## Current intake

- `WB1-M02`: incoming package directory will be created after the package manifest is inspected and its immutable `package_id` is confirmed.
- No package has been reviewed or accepted by virtue of this directory being created.
