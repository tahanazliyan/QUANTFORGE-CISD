# Arena — Controlled Delivery Records

**Purpose:** This directory is the Canonical index for reviewed Arena mission deliveries and approved, sanitized records. It is not an upload inbox, quarantine workspace, extraction directory or execution environment.

## Mandatory delivery workflow

1. Start a fresh session in [Arena Agent Mode](https://arena.ai/agent).
2. Do **not** connect the QUANTFORGE GitHub repository. Keep the GitHub connector disabled. Do not grant repository write access, approve OAuth access or provide a PAT, password, SSH key or other credential.
3. Upload the exact Mission Brief Markdown file and give the Agent the Mission-specific execution prompt and Source/Target SHA supplied by Alice.
4. Ask Arena to create and test the allowlisted files in its own session workspace. Arena must not push, commit, create a PR or change Canonical.
5. Download the completed workspace as one ZIP from the Arena session.
6. Attach that ZIP to the corresponding QUANTFORGE ChatGPT conversation for Alice's independent quarantine, integrity, manifest, allowlist, diff, test and evidence review.
7. Only after Alice accepts the delivery may approved, sanitized reports or evidence summaries be added under this directory. The raw Arena ZIP and rejected/unreviewed payloads stay outside Canonical.

## Prohibited content

Never upload or commit here:

- Raw Arena ZIP packages, unreviewed PAYLOAD files or rejected packages.
- Scripts, binaries, installers or other executable Arena outputs before independent review.
- Raw logs containing secrets, personal/account information or unnecessary host details.
- Passwords, PATs, API keys, SSH keys, broker credentials, cookies, recovery codes or private data.

A SHA-256 match proves byte integrity against a known digest; it does not prove producer trust, correctness, safety or authorization.

## Current mission

- Mission: `WB1-M01` — Workbench Foundation Shell / Main Window and Navigation.
- Canonical Mission Brief: `docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_01_FA.md`.
- Status: `WB1-M01 ACCEPTED` on 2026-12-02. See [sanitized Package 003 closeout](approved/WB1-M01/QF-WB1-M01-PKG-003-CLOSEOUT-2026-12-02.md). Arena's AC-010 remains NOT EXECUTED in its own report; the Project Owner's separate Windows evidence closes that criterion.
- Arena returns a ZIP only. Alice reviews it; accepted changes are integrated directly on `assistant/direct-development` under QF-GOV-002.

## Canonical references

- [Arena Offline Workspace & Artifact Exchange Protocol](../docs/00_CONTROL_CENTER/QUANTFORGE_ARENA_OFFLINE_WORKSPACE_AND_ARTIFACT_EXCHANGE_PROTOCOL_FA.md)
- [WB1-M01 Mission Brief](../docs/00_CONTROL_CENTER/QUANTFORGE_WORKBENCH_STAGE_1_MISSION_01_FA.md)
- [Development & Validation Governance](../docs/00_CONTROL_CENTER/DEVELOPMENT_AND_VALIDATION_GOVERNANCE.md)
