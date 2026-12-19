# QF-REPO-001 — AC-010 Owner Disposition Record

- Evidence ID: QF-REPO-001-EV-09
- Record date: 2026-11-28
- Repository: `tahanazliyan/QUANTFORGE-CISD`
- Scope: QF-REPO-001 acceptance criterion AC-010 only
- Authority: Project Owner

## 1. Explicit Owner instruction

The Project Owner explicitly submitted the following instruction in the QUANTFORGE project conversation:

`AC-010 OWNER-DISPOSITION: ACCEPTED WITH LIMITATION`

Disposition meaning: **ACCEPTED WITH LIMITATION**.

## 2. Limitation presented for acceptance

The documented server-side enforcement limitation was:

- Branch API summaries for `main` and `assistant/direct-development` reported `protected=false` and `protection.enabled=false`.
- The Branch Protection detail read returned 403 (Resource not accessible by integration).
- The repository Rulesets read returned 403 under the private-repository plan limitation.
- Effective server-side branch-protection / Rulesets enforcement could not be proven from the available read access.

This acceptance does **not** convert those facts into proof of absent or present underlying controls. Effective enforcement remains **UNVERIFIED**.

## 3. Recorded disposition

- AC-010: **OWNER-DISPOSITIONED / ACCEPTED LIMITATION**.
- QF-REPO-001: **COMPLETE WITH OWNER-ACCEPTED LIMITATION**.
- This is a Project Owner risk decision, not technical evidence and not a CI result.
- No technical PASS or VERIFIED claim is assigned to server-side enforcement.

## 4. Continuing compensating governance controls

The following project controls remain active and are not waived by this decision:

- `main` remains owner-controlled; no direct push, merge or promotion to `main` is authorized.
- PR #1 and PR #2 remain OPEN and untouched; this disposition does not authorize their merge.
- Routine work follows QF-GOV-002 on `assistant/direct-development`; no routine task branch or PR is created.
- Exact-SHA repository-quality CI and evidence review remain required for integrated changes.
- Taha retains final release, merge, security and permission authority.
- No secrets, credentials, PATs, passwords or API keys are to be requested, stored or placed in repository artifacts.

## 5. Scope and exclusions

This record closes only QF-REPO-001 with the expressly accepted limitation. It does not authorize:

- changing GitHub plan, repository visibility, branch protection, Rulesets, permissions or collaborator access;
- merging PR #1 or PR #2, or promoting any commit to `main`;
- implementing Workbench or the Arena ZIP importer;
- approving the CISD Strategy Specification;
- enabling MT5 Demo or LIVE trading, broker/account access or capital deployment.

## 6. Traceability

The disposition is summarized in the QF-REPO-001 Acceptance Report §17 and the Current Session Handoff §57. Earlier status snapshots remain historical evidence and are not rewritten.
