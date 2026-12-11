# Arena Incoming — Untrusted Package Mirror

- Purpose: public-repository transport mirror for owner-supplied Arena package contents.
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

A repository upload proves only that bytes were transferred to this public repository. It does not prove authenticity, integrity, correctness, safety or acceptance. A SHA-256 match proves byte integrity against a known digest only.

## Current intake

- `WB1-M04`: Mission Brief v0.1.0 is Owner-approved. Revisions 005 and 006 were delivered to the conversation and remain outside this Git inbox; both are untrusted and not accepted. Revision 006 has open manifest/report consistency findings; Revision 007 is pending.
- No package has been accepted or integrated by virtue of ZIP receipt, local quarantine review or directory presence. The current repository inbox remains a transport-only area.
