# Arena — Controlled Delivery Records

**Purpose:** This directory contains an isolated repository-side mirror for owner-supplied Arena package contents and a separate index of approved, sanitized closeout records. `incoming/` is untrusted data storage only—not a quarantine workspace, source directory or execution environment.

## Mandatory delivery workflow

1. Start a fresh session in [Arena Agent Mode](https://arena.ai/agent).
2. Do **not** connect the QUANTFORGE GitHub repository. Keep the GitHub connector disabled. Do not grant repository write access, approve OAuth access or provide a PAT, password, SSH key or other credential.
3. Upload the exact Mission Brief Markdown file and give the Agent the Mission-specific execution prompt and Source/Target SHA supplied by Alice.
4. Ask Arena to create and test the allowlisted files in its own session workspace. Arena must not push, commit, create a PR or change Canonical.
5. Download the completed workspace as one ZIP from the Arena session.
6. Either attach the ZIP to the QUANTFORGE conversation, or mirror the extracted package contents under `incoming/<MISSION-ID>/<PACKAGE-ID>/` so Alice can inspect them from the private repository. The repository mirror is only a transport copy and does not replace quarantine or verification.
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

## Current mission

- Mission: `WB1-M01` — Workbench Foundation Shell / Main Window and Navigation.
- Canonical Mission Brief: `docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_01_FA.md`.
- Status: `WB1-M01 ACCEPTED` on 2026-12-02. See [sanitized Package 003 closeout](approved/WB1-M01/QF-WB1-M01-PKG-003-CLOSEOUT-2026-12-02.md). Arena's AC-010 remains NOT EXECUTED in its own report; the Project Owner's separate Windows evidence closes that criterion.
- Next mission: `WB1-M02` — package intake and independent review are pending; no acceptance is claimed.
- Arena returns a ZIP only. Alice reviews it; accepted changes are integrated directly on `assistant/direct-development` under QF-GOV-002.

## Canonical references

- [Arena Offline Workspace & Artifact Exchange Protocol](../docs/00_CONTROL_CENTER/QUANTFORGE_ARENA_OFFLINE_WORKSPACE_AND_ARTIFACT_EXCHANGE_PROTOCOL_FA.md)
- [WB1-M01 Mission Brief](../docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_01_FA.md)
- [Development & Validation Governance](../docs/00_CONTROL_CENTER/DEVELOPMENT_AND_VALIDATION_GOVERNANCE.md)
