# Arena — Controlled Delivery Records

**Purpose:** This directory contains an isolated repository-side transport mirror for owner-supplied Arena package contents and a separate index of approved, sanitized closeout records. `incoming/` is untrusted data storage only—not a quarantine workspace, source directory or execution environment.

## Mandatory delivery workflow

1. Start a fresh session in [Arena Agent Mode](https://arena.ai/agent).
2. Do **not** connect the QUANTFORGE GitHub repository. Keep the GitHub connector disabled. Do not grant repository write access, approve OAuth access or provide a PAT, password, SSH key or other credential.
3. Upload the exact Mission Brief Markdown file and give the Agent the Mission-specific execution prompt and Source/Target SHA supplied by Alice.
4. Ask Arena to create and test the allowlisted files in its own session workspace. Arena must not push, commit, create a PR or change Canonical.
5. Download the completed workspace as one ZIP from the Arena session.
6. Either attach the ZIP to the QUANTFORGE conversation, or mirror the extracted package contents under `incoming/<MISSION-ID>/<PACKAGE-ID>/` so Alice can inspect them from the public repository. The repository mirror is only a transport copy and does not replace quarantine or verification.
7. Alice independently validates the package. Only after technical acceptance may approved, sanitized reports or evidence summaries be added under `approved/`; no unreviewed file may be copied into source/runtime paths.

## Incoming package mirror (`incoming/`)

Use exactly this structure:

```text
Arena/incoming/<MISSION-ID>/<PACKAGE-ID>/
  PACKAGE_MANIFEST.json
  MISSION_REPORT.md
  CHANGES.patch
  PAYLOAD/
  EVIDENCE/
  SHA256SUMS
```

- Upload the extracted package contents without editing, renaming or selectively omitting declared package files.
- One immutable package per `<PACKAGE-ID>` directory. Never overwrite an existing package; revisions require a new package ID.
- Keep all incoming files inert. Do not execute scripts, binaries, installers, macros or embedded commands; do not import package modules into Workbench.
- The inbox is not a source, test-discovery, build, release or acceptance path. Presence in GitHub does not imply PASS, trust or approval.
- Alice still checks the manifest, checksums, archive/path safety, baseline SHA, allowlist, complete diff, dependencies, security and evidence before acceptance.
- Do not upload `.git`, virtual environments, caches, unrelated files, secrets or unnecessary personal/system data.
## Prohibited content

Never upload or commit here:

- Package contents outside `incoming/<MISSION-ID>/<PACKAGE-ID>/`.
- Any package content into source, tests, tools, runtime or approved-closeout paths before review.
- Raw logs containing secrets, personal/account information or unnecessary host details.
- Passwords, PATs, API keys, SSH keys, broker credentials, cookies, recovery codes or private data.

A SHA-256 match proves byte integrity against a known digest; it does not prove producer trust, correctness, safety or authorization.

## Current mission — 2026-12-09

- WB1-M01: ACCEPTED / INTEGRATED.
- WB1-M02: ACCEPTED / INTEGRATED.
- WB1-M03: OWNER ACCEPTED / MISSION CLOSED / PAYLOAD INTEGRATED at `eaa70e7abe3d942e7317561f0cc1d5f671fb2d53`.
- WB1-M04: Mission Brief v0.1.0 OWNER APPROVED; Arena Packages 005 and 006 have been received in the conversation but remain UNTRUSTED / NOT ACCEPTED / NOT INTEGRATED. Revision 006 has two open manifest/report consistency findings; Revision 007 is requested but not yet received. AC-007, AC-016 and AC-020 Windows evidence remains NOT EXECUTED.
- OpenCode is under evaluation as a project-local engineering pilot; it is not an approved replacement for Arena. See the proposed OpenCode Engineering Workflow Pilot.
- Stage 1 remains IN PROGRESS. Arena returns ZIP only; Alice reviews independently; accepted changes integrate directly on `assistant/direct-development` under QF-GOV-002.

## Canonical references

- [Arena Offline Workspace & Artifact Exchange Protocol](../docs/00_CONTROL_CENTER/QUANTFORGE_ARENA_OFFLINE_WORKSPACE_AND_ARTIFACT_EXCHANGE_PROTOCOL_FA.md)
- [WB1-M01 Mission Brief](../docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_01_FA.md)
- [Development & Validation Governance](../docs/00_CONTROL_CENTER/DEVELOPMENT_AND_VALIDATION_GOVERNANCE.md)
