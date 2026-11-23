# QUANTFORGE-CISD — Current Session Handoff

- Document ID: QF-CISD-HANDOFF-CURRENT-001
- Version: 1.0.0
- Status: ACTIVE HANDOFF
- Updated: 2026-11-23
- Branch: `assistant/direct-development`
- Remote HEAD at handoff creation: `426c392af412f1d5a48497b8e40a7dfdcd426703`
- Continuity-system commit created from that baseline: `6cfaca4be3642ce894b450633eeb6ad214efcdc2`

## 1. هدف این فایل

این فایل snapshot عملیاتی و قابل جایگزینی برای انتقال بین اتاق‌های ChatGPT است. این فایل منبع اصلی تعریف استراتژی، schema، تصمیم یا معماری نیست؛ برای جزئیات به اسناد canonical ارجاع بده.

## 2. موقعیت گفتگو و برنامه انتقال

- Current ChatGPT room reported by owner: «ادامه تحقیق استراتژی CISD (2)»
- Expected successor: «ادامه تحقیق استراتژی CISD (3)»
- Further rooms may be (4), (5), and beyond if required.
- Historical ChatGPT Export analysis is tentatively expected around room (6), but this is an estimate—not a deadline or dependency.
- The project must continue on the current roadmap while the Export is being prepared.

## 3. Current repository state

- Repository: `tahanazliyan/QUANTFORGE-CISD`
- Active branch: `assistant/direct-development`
- Remote HEAD verified: `426c392af412f1d5a48497b8e40a7dfdcd426703`
- Main: protected; do not modify or merge without explicit owner authorization.
- Local Windows working-tree state: UNKNOWN until safe sync is run.
- Hermes: discontinued; no active dependency or control documents.

## 4. Active work package

**RP-01 — RP-07 Phase 5B6 Increment 2: Evidence Integrity & Typed Linking**

Canonical implementation description:
`docs/08_VALIDATION/RP07_PHASE_5B6_INCREMENT_2_EVIDENCE_INTEGRITY.md`

Expected local suites:
- `test_rp01_source_swing.py`: 27 tests
- `test_rp01_evidence_integrity.py`: 14 tests
- Total expected: 41 tests

Expected marker:
`RP01_EVIDENCE_INTEGRITY_LOCAL_VALIDATION_PASSED`

### Latest local attempt

The owner attempted to launch the runner, but PowerShell returned a command-not-found error. The runner did not start; therefore this is **NOT EXECUTED**, not a test failure and not a PASS.

The latest runner on GitHub includes:
- test-module existence preflight;
- correct unittest summary-count regex;
- expected branch and clean working-tree checks;
- safe sync invocation;
- report file and Clipboard output.

## 5. Next action — safe sync, verify path, run validation

Run the following exact PowerShell 7 block. Do not append a trailing backslash to any line.

```powershell
$ErrorActionPreference = "Stop"
$Repo = Join-Path $env:APPDATA "MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD"
$Sync = Join-Path $Repo "tools\local-validation\Sync-Repository.ps1"
$Runner = Join-Path $Repo "tools\local-validation\Run-Phase5B_RP01EvidenceIntegrityValidationWithClipboard.ps1"

if (-not (Test-Path -LiteralPath $Sync -PathType Leaf)) {
    throw "Safe sync script not found: $Sync"
}

& $Sync
# Sync-Repository.ps1 throws on failure; do not inspect LASTEXITCODE for a PowerShell script invocation.

if (-not (Test-Path -LiteralPath $Runner -PathType Leaf)) {
    throw "Validation runner not found after sync: $Runner"
}

& $Runner
```

The sync script refuses to overwrite a dirty local working tree. If it stops for that reason, inspect local changes; do not delete or reset them to force sync.

Expected report:
`%LOCALAPPDATA%\QUANTFORGE-CISD\validation\RP07-Phase5B-RP01\RP07_Phase5B_RP01_EvidenceIntegrity_Latest.txt`

Send the complete report after execution. Do not infer success from the script existing or from GitHub commit status.

## 6. Historical conversation recovery — pending parallel track

The user requested ChatGPT account data export and received confirmation that preparation has started.

- Target conversations: 18, enumerated in `QUANTFORGE_CISD_HISTORICAL_CONVERSATION_RECOVERY_FA.md`.
- Export archive: NOT YET RECEIVED.
- Extraction: PENDING.
- Historical analysis: PENDING.
- Architecture changes based solely on unrecovered history: NOT AUTHORIZED.

When the ZIP arrives, extract only the 18 requested conversation IDs from `conversations.json` using PowerShell 7. Keep the full archive and raw conversations local/private. Analyze the selected conversations chronologically, build a source-linked Decision Ledger, classify claims as CONFIRMED / PROPOSED / SUPERSEDED / OPEN / CONFLICT, and reconcile them against current normative documents before changing architecture.

## 7. Critical project constraints

- GitHub is the durable source of truth.
- RP-01 to RP-06 are normative market-structure workstreams; RP-07 carries evidence/schema/validation contracts.
- Evidence integrity, source provenance, time correctness and deterministic semantics precede EA work.
- GAP-01 through GAP-12 remain OPEN until independently evidenced closed.
- No provider or broker selected.
- No SOURCE_ADMISSION policy grammar may be invented; formalize exact approved grammar before interpreter implementation.
- No MT5 acquisition adapter, EA, Strategy Tester, AutoTrading or live execution authorization yet.
- Never claim local validation passed without the actual report and exact tested commit.

## 8. Required reading at the start of the next room

1. `QUANTFORGE_CISD_PROJECT_KNOWLEDGE_INDEX_FA.md`
2. This file.
3. `QUANTFORGE_CISD_ENGINEERING_ARCHITECTURE_AND_ROADMAP_FA.md`
4. `DEVELOPMENT_AND_VALIDATION_GOVERNANCE.md`
5. Active RP-01 Increment 2 validation specification.
6. Latest local report, if one has been generated.

Then verify current GitHub branch HEAD before acting. If it differs from the HEAD above, inspect the intervening commits and use the live repository state.

## 9. Update rules

At the end of each substantial room:
- update canonical documents only where facts or decisions changed;
- replace this handoff with the latest operational snapshot;
- append one concise entry to `QUANTFORGE_CISD_SESSION_HANDOFF_LOG_FA.md`;
- update the Knowledge Index only if canonical ownership or document map changed.

Do not paste full domain specifications or repeated summaries into this handoff.
