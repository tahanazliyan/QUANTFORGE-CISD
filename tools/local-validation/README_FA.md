# QUANTFORGE-CISD — Local Validation Bridge

**Status:** PROPOSED / IMPLEMENTATION BASELINE
**Branch:** assistant/direct-development
**Purpose:** Safely synchronize the private repository to Windows and invoke the real local MetaEditor compiler.

## Safety rules

1. This project uses a dedicated local clone and does not modify existing QUANTFORGE workspaces.
2. Synchronization is restricted to assistant/direct-development.
3. The scripts never run reset --hard, clean, stash, delete files, or push automatically.
4. A dirty working tree stops synchronization to protect local changes.
5. A non-empty destination that is not the expected Git repository is never overwritten.
6. GitHub credentials are not stored in scripts; use Git Credential Manager or another secure Git credential provider.
7. Compilation is not a strategy backtest, broker validation, or permission to trade.
8. Reports are written outside the repository under LocalAppData so they do not block later pulls.

## Default local path

`%USERPROFILE%\source\QUANTFORGE-CISD`

Optional override:

```powershell
$env:QUANTFORGE_CISD_HOME = "D:\QUANTFORGE_CISD_WORKSPACE"
```

An existing non-empty non-Git directory is left untouched and causes a safe stop.

## Requirements

- Windows 10/11
- Git CLI in PATH
- Python 3.11 or newer
- MetaTrader 5 and MetaEditor installed
- Authenticated GitHub access through Git Credential Manager or an equivalent secure method

## Synchronize

First run clones the branch. Later runs fetch and fast-forward pull only. Wrong branch or local changes cause a safe stop.

```powershell
$Repo = Join-Path $env:USERPROFILE "source\QUANTFORGE-CISD"
& "$Repo\tools\local-validation\Sync-Repository.ps1" -RepoPath $Repo
```

## Compile the EA

Expected entry point:

`MQL5/Experts/QUANTFORGE/CISD/QUANTFORGE_CISD.mq5`

Run synchronization and compile:

```powershell
& "$Repo\tools\local-validation\Run-LocalValidation.ps1" -RepoPath $Repo
```

Set MetaEditor explicitly if auto-discovery does not find it:

```powershell
$env:QUANTFORGE_METAEDITOR = "C:\Path\To\metaeditor64.exe"
& "$Repo\tools\local-validation\Run-LocalValidation.ps1" -RepoPath $Repo
```

## Reports

JSON reports and MetaEditor logs are written to:

`%LOCALAPPDATA%\QUANTFORGE-CISD\validation`

Primary states:

- `COMPILE_PASSED`
- `COMPILE_FAILED`
- `COMPILE_INDETERMINATE`
- `BLOCKED_SOURCE_NOT_CREATED`
- `BLOCKED_METAEDITOR_NOT_FOUND`
- `BLOCKED_COMPILER_TIMEOUT`

At the current project stage, the EA source file has not yet been created. Therefore BLOCKED_SOURCE_NOT_CREATED is an expected result, not a compiler failure.

## Workflow

1. ChatGPT develops on the GitHub development branch.
2. Run local synchronization.
3. Run MetaEditor compilation.
4. Return the JSON report and compiler log to ChatGPT, or publish selected evidence through a separately reviewed process.
5. Analyze errors, update the source, and repeat.
6. Add Strategy Tester automation only after test inputs, data manifests, and deterministic configurations are defined.

## Current scope boundary

This first version provides safe Git synchronization and compile automation only. It does not run Strategy Tester, Demo trading, terminal control, account management, or order submission.
## First-time bootstrap

The synchronization script is stored inside the repository, so the first clone must be done once before that script can be invoked:

```powershell
$Repo = Join-Path $env:USERPROFILE "source\QUANTFORGE-CISD"
git clone --branch assistant/direct-development --single-branch https://github.com/tahanazliyan/QUANTFORGE-CISD.git $Repo
& "$Repo\tools\local-validation\Sync-Repository.ps1" -RepoPath $Repo
```

If the destination already exists, inspect it first. Do not delete or empty an existing folder to make the clone command succeed. GitHub authentication should be handled by Git Credential Manager; never paste a Personal Access Token into the script or terminal command.
