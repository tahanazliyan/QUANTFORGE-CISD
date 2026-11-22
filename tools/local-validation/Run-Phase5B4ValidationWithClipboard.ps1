#requires -Version 7.0
[CmdletBinding()]
param(
    [switch]$PostSyncReentry
)

$ErrorActionPreference = "Stop"

$Repo = Join-Path $env:APPDATA "MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD"
$Python = Join-Path $env:LOCALAPPDATA "QUANTFORGE-CISD\schema-venv\Scripts\python.exe"
$ValidationDir = Join-Path $env:LOCALAPPDATA "QUANTFORGE-CISD\validation\RP07-Phase5B4"
$ReportPath = Join-Path $ValidationDir "RP07_Phase5B4_Validation_Latest.txt"
$ReadyBundlePath = Join-Path $ValidationDir "cross_record_ready_smoke_bundle.json"
$ReadyReportPath = Join-Path $ValidationDir "cross_record_ready_smoke_report.json"
$ModelABundlePath = Join-Path $ValidationDir "cross_record_model_a_smoke_bundle.json"
$ModelAReportPath = Join-Path $ValidationDir "cross_record_model_a_smoke_report.json"
$ModelBBundlePath = Join-Path $ValidationDir "cross_record_model_b_smoke_bundle.json"
$ModelBReportPath = Join-Path $ValidationDir "cross_record_model_b_smoke_report.json"
$BlockedReportPath = Join-Path $ValidationDir "cross_record_blocked_smoke_report.json"

$Phase5B3Runner = Join-Path $Repo "tools\local-validation\Run-Phase5B3ValidationWithClipboard.ps1"
$Resolver = Join-Path $Repo "tools\cisd-validation\cross_record_resolver.py"
$Builder = Join-Path $Repo "tools\cisd-validation\build_cross_record_ready_smoke_bundle.py"
$BlockedBundle = Join-Path $Repo "tools\cisd-validation\cross_record_blocked_smoke_bundle.json"
$ControlDocUpdater = Join-Path $Repo "tools\local-validation\Update-HermesControlCenter-Phase5B4.ps1"
$TestDir = Join-Path $Repo "tools\cisd-validation"

function Invoke-NativeCapture {
    param([Parameter(Mandatory)][scriptblock]$Command)

    $PreviousPreference = $ErrorActionPreference
    $Output = @()
    $ExitCode = 999
    try {
        $ErrorActionPreference = "Continue"
        $Output = @(& $Command 2>&1)
        $ExitCode = $LASTEXITCODE
    }
    catch {
        $Output += $_
        $ExitCode = 998
    }
    finally {
        $ErrorActionPreference = $PreviousPreference
    }

    [pscustomobject]@{
        ExitCode = $ExitCode
        Output = ($Output | Out-String).TrimEnd()
    }
}

if (-not (Test-Path -LiteralPath $Repo -PathType Container)) {
    throw "QUANTFORGE repository not found: $Repo"
}
if (-not (Test-Path -LiteralPath $Python -PathType Leaf)) {
    throw "Isolated Python executable not found: $Python"
}

$GitBranch = Invoke-NativeCapture { & git -C $Repo branch --show-current }
$GitHead = Invoke-NativeCapture { & git -C $Repo rev-parse HEAD }
$GitStatus = Invoke-NativeCapture { & git -C $Repo status --porcelain }
if ($GitBranch.ExitCode -ne 0 -or $GitBranch.Output.Trim() -ne "assistant/direct-development") {
    throw "Phase 5B4 validation requires branch assistant/direct-development. Found: $($GitBranch.Output)"
}
if ($GitHead.ExitCode -ne 0 -or $GitHead.Output.Trim() -notmatch "^[0-9a-fA-F]{40}$") {
    throw "Unable to resolve the exact local Git commit."
}
if ($GitStatus.ExitCode -ne 0 -or -not [string]::IsNullOrWhiteSpace($GitStatus.Output)) {
    throw "Working tree must be clean before Phase 5B4 validation. Review: $($GitStatus.Output)"
}
$InitialGitCommit = $GitHead.Output.Trim().ToLowerInvariant()
foreach ($Path in @($Phase5B3Runner, $Resolver, $Builder, $BlockedBundle, $ControlDocUpdater)) {
    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) {
        throw "Required Phase 5B4 file not found: $Path"
    }
}

New-Item -ItemType Directory -Path $ValidationDir -Force | Out-Null

$Report = [System.Collections.Generic.List[string]]::new()
$Report.Add("=== QUANTFORGE CISD - RP07 PHASE 5B4 VALIDATION ===")
$Report.Add("GeneratedAt: $([DateTime]::UtcNow.ToString('o'))")
$Report.Add("Repository: $Repo")
$Report.Add("PowerShell: $($PSVersionTable.PSVersion)")
$Report.Add("Python: $Python")
$Report.Add("")

# 1. Re-run the complete Phase 5B3 prerequisite chain.
$PowerShell51 = (Get-Command powershell.exe -ErrorAction Stop).Source
$Phase5B3 = Invoke-NativeCapture { & $PowerShell51 -NoProfile -ExecutionPolicy Bypass -File $Phase5B3Runner }
$Report.Add("=== PHASE 5B3 PREREQUISITE ===")
$Report.Add("ExitCode: $($Phase5B3.ExitCode)")
$Report.Add($Phase5B3.Output)
if ($Phase5B3.ExitCode -ne 0 -or $Phase5B3.Output -notmatch "PHASE5B3_VALIDATION_PASSED") {
    $Report.Add("RESULT: PHASE5B4_BLOCKED_BY_PHASE5B3")
    $Final = $Report -join [Environment]::NewLine
    $Final | Write-Host
    $Final | Set-Content -LiteralPath $ReportPath -Encoding utf8
    try { Set-Clipboard -Value $Final } catch {}
    exit 1
}

# Phase 5B3 may have fast-forwarded the development branch during its safe
# synchronization. Re-resolve the exact commit that the following Phase 5B4
# tests will execute, and reject any unexpected branch or working-tree change.
$GitBranchAfterPrerequisite = Invoke-NativeCapture { & git -C $Repo branch --show-current }
$GitHeadAfterPrerequisite = Invoke-NativeCapture { & git -C $Repo rev-parse HEAD }
$GitStatusAfterPrerequisite = Invoke-NativeCapture { & git -C $Repo status --porcelain }
if ($GitBranchAfterPrerequisite.ExitCode -ne 0 -or
    $GitBranchAfterPrerequisite.Output.Trim() -ne "assistant/direct-development" -or
    $GitHeadAfterPrerequisite.ExitCode -ne 0 -or
    $GitHeadAfterPrerequisite.Output.Trim() -notmatch "^[0-9a-fA-F]{40}$" -or
    $GitStatusAfterPrerequisite.ExitCode -ne 0 -or
    -not [string]::IsNullOrWhiteSpace($GitStatusAfterPrerequisite.Output)) {
    $Report.Add("POST_SYNC_BRANCH: $($GitBranchAfterPrerequisite.Output)")
    $Report.Add("POST_SYNC_HEAD: $($GitHeadAfterPrerequisite.Output)")
    $Report.Add("POST_SYNC_STATUS: $($GitStatusAfterPrerequisite.Output)")
    $Report.Add("RESULT: PHASE5B4_POST_SYNC_REPOSITORY_STATE_INVALID")
    $Final = $Report -join [Environment]::NewLine
    $Final | Write-Host
    $Final | Set-Content -LiteralPath $ReportPath -Encoding utf8
    try { Set-Clipboard -Value $Final } catch {}
    exit 1
}
$GitCommit = $GitHeadAfterPrerequisite.Output.Trim().ToLowerInvariant()
if ($GitCommit -ne $InitialGitCommit) {
    if ($PostSyncReentry) {
        $Report.Add("InitialCommitBeforePrerequisite: $InitialGitCommit")
        $Report.Add("CommitAfterPrerequisite: $GitCommit")
        $Report.Add("RESULT: PHASE5B4_REPOSITORY_MOVED_DURING_REENTRY")
        $Final = $Report -join [Environment]::NewLine
        $Final | Write-Host
        $Final | Set-Content -LiteralPath $ReportPath -Encoding utf8
        try { Set-Clipboard -Value $Final } catch {}
        exit 1
    }

    Write-Host "Development branch advanced during Phase 5B3 synchronization. Restarting Phase 5B4 from the updated runner and exact commit." -ForegroundColor Yellow
    $CurrentPowerShell = (Get-Process -Id $PID).Path
    $Reentry = Invoke-NativeCapture {
        & $CurrentPowerShell -NoProfile -ExecutionPolicy Bypass -File $PSCommandPath -PostSyncReentry
    }
    if (-not [string]::IsNullOrWhiteSpace($Reentry.Output)) {
        $Reentry.Output | Write-Host
    }
    exit $Reentry.ExitCode
}
$Report.Add("InitialCommitBeforePrerequisite: $InitialGitCommit")
$Report.Add("ValidatedCommitAfterPrerequisite: $GitCommit")

# 2. Run the focused cross-record resolver unit suite.
$ExpectedUnitTestCount = 63
$UnitTests = Invoke-NativeCapture { & $Python -m unittest discover -s $TestDir -p "test_cross_record_resolver.py" }
$UnitTestMatch = [regex]::Match($UnitTests.Output, "(?m)^Ran\s+(?<count>\d+)\s+tests?\s+in\s+")
$UnitTestCount = if ($UnitTestMatch.Success) { [int]$UnitTestMatch.Groups["count"].Value } else { 0 }
$Report.Add("")
$Report.Add("=== CROSS-RECORD RESOLVER UNIT TESTS ===")
$Report.Add("ExitCode: $($UnitTests.ExitCode)")
$Report.Add("ExpectedTestCount: $ExpectedUnitTestCount")
$Report.Add("ExecutedTestCount: $UnitTestCount")
$Report.Add($UnitTests.Output)
if ($UnitTests.ExitCode -ne 0 -or $UnitTestCount -ne $ExpectedUnitTestCount -or $UnitTests.Output -notmatch "(?m)^OK\s*$") {
    $Report.Add("RESULT: PHASE5B4_UNIT_TESTS_FAILED")
    $Final = $Report -join [Environment]::NewLine
    $Final | Write-Host
    $Final | Set-Content -LiteralPath $ReportPath -Encoding utf8
    try { Set-Clipboard -Value $Final } catch {}
    exit 1
}

# 3. Build and validate a positive, fully linked Validation Context fixture.
$Build = Invoke-NativeCapture { & $Python $Builder --output $ReadyBundlePath }
$Report.Add("")
$Report.Add("=== POSITIVE CONTEXT FIXTURE BUILD ===")
$Report.Add("ExitCode: $($Build.ExitCode)")
$Report.Add($Build.Output)
if ($Build.ExitCode -ne 0 -or -not (Test-Path -LiteralPath $ReadyBundlePath -PathType Leaf)) {
    $Report.Add("RESULT: PHASE5B4_POSITIVE_FIXTURE_BUILD_FAILED")
    $Final = $Report -join [Environment]::NewLine
    $Final | Write-Host
    $Final | Set-Content -LiteralPath $ReportPath -Encoding utf8
    try { Set-Clipboard -Value $Final } catch {}
    exit 1
}

$ReadyRun = Invoke-NativeCapture { & $Python $Resolver --bundle $ReadyBundlePath --report $ReadyReportPath }
$Report.Add("")
$Report.Add("=== POSITIVE CROSS-RECORD CONTEXT RESOLUTION ===")
$Report.Add("ExitCode: $($ReadyRun.ExitCode)")
$Report.Add($ReadyRun.Output)
if ($ReadyRun.ExitCode -ne 0 -or -not (Test-Path -LiteralPath $ReadyReportPath -PathType Leaf)) {
    $Report.Add("RESULT: PHASE5B4_POSITIVE_CONTEXT_RESOLUTION_FAILED")
    $Final = $Report -join [Environment]::NewLine
    $Final | Write-Host
    $Final | Set-Content -LiteralPath $ReportPath -Encoding utf8
    try { Set-Clipboard -Value $Final } catch {}
    exit 1
}

$ReadyResult = Get-Content -LiteralPath $ReadyReportPath -Raw -Encoding utf8 | ConvertFrom-Json
if ($ReadyResult.overall_status -ne "CROSS_RECORD_VALIDATION_PASSED" -or
    $ReadyResult.summary_counts.errors -ne 0 -or
    $ReadyResult.summary_counts.blockers -ne 0 -or
    $ReadyResult.context_results.Count -ne 1 -or
    $ReadyResult.context_results[0].resolver_status -ne "VALIDATION_CONTEXT_READY") {
    $Report.Add("READY_SMOKE_STATUS: $($ReadyResult.overall_status)")
    $Report.Add("READY_SMOKE_FINDINGS: $($ReadyResult.findings | ConvertTo-Json -Depth 12 -Compress)")
    $Report.Add("RESULT: PHASE5B4_POSITIVE_CONTEXT_ASSERTION_FAILED")
    $Final = $Report -join [Environment]::NewLine
    $Final | Write-Host
    $Final | Set-Content -LiteralPath $ReportPath -Encoding utf8
    try { Set-Clipboard -Value $Final } catch {}
    exit 1
}
$Report.Add("READY_SMOKE_STATUS: $($ReadyResult.overall_status)")
$Report.Add("READY_CONTEXT_COUNT: $($ReadyResult.summary_counts.context_count)")
$Report.Add("READY_RECORD_COUNT: $($ReadyResult.summary_counts.records)")
$Report.Add("READY_REPORT_ID: $($ReadyResult.report_id)")

# 4. Validate complete Model A and Model B qualification paths.
$ModelAReportId = ""
$ModelBReportId = ""
foreach ($Model in @("A", "B")) {
    $ModelBundlePath = if ($Model -eq "A") { $ModelABundlePath } else { $ModelBBundlePath }
    $ModelReportPath = if ($Model -eq "A") { $ModelAReportPath } else { $ModelBReportPath }

    $ModelBuild = Invoke-NativeCapture { & $Python $Builder --model $Model --output $ModelBundlePath }
    if ($ModelBuild.ExitCode -ne 0 -or -not (Test-Path -LiteralPath $ModelBundlePath -PathType Leaf)) {
        $Report.Add("MODEL_$($Model)_BUILD_EXIT: $($ModelBuild.ExitCode)")
        $Report.Add($ModelBuild.Output)
        $Report.Add("RESULT: PHASE5B4_MODEL_$($Model)_FIXTURE_BUILD_FAILED")
        $Final = $Report -join [Environment]::NewLine
        $Final | Write-Host
        $Final | Set-Content -LiteralPath $ReportPath -Encoding utf8
        try { Set-Clipboard -Value $Final } catch {}
        exit 1
    }

    $ModelRun = Invoke-NativeCapture { & $Python $Resolver --bundle $ModelBundlePath --report $ModelReportPath }
    if ($ModelRun.ExitCode -ne 0 -or -not (Test-Path -LiteralPath $ModelReportPath -PathType Leaf)) {
        $Report.Add("MODEL_$($Model)_RESOLVER_EXIT: $($ModelRun.ExitCode)")
        $Report.Add($ModelRun.Output)
        $Report.Add("RESULT: PHASE5B4_MODEL_$($Model)_RESOLUTION_FAILED")
        $Final = $Report -join [Environment]::NewLine
        $Final | Write-Host
        $Final | Set-Content -LiteralPath $ReportPath -Encoding utf8
        try { Set-Clipboard -Value $Final } catch {}
        exit 1
    }

    $ModelResult = Get-Content -LiteralPath $ModelReportPath -Raw -Encoding utf8 | ConvertFrom-Json
    if ($ModelResult.overall_status -ne "CROSS_RECORD_VALIDATION_PASSED" -or
        $ModelResult.qualification_results.Count -ne 1 -or
        $ModelResult.qualification_results[0].model_id -ne $Model -or
        $ModelResult.qualification_results[0].resolver_status -ne "VERIFIED") {
        $Report.Add("MODEL_$($Model)_STATUS: $($ModelResult.overall_status)")
        $Report.Add("MODEL_$($Model)_FINDINGS: $($ModelResult.findings | ConvertTo-Json -Depth 12 -Compress)")
        $Report.Add("RESULT: PHASE5B4_MODEL_$($Model)_ASSERTION_FAILED")
        $Final = $Report -join [Environment]::NewLine
        $Final | Write-Host
        $Final | Set-Content -LiteralPath $ReportPath -Encoding utf8
        try { Set-Clipboard -Value $Final } catch {}
        exit 1
    }

    $Report.Add("MODEL_$($Model)_STATUS: $($ModelResult.overall_status)")
    $Report.Add("MODEL_$($Model)_QUALIFICATION: $($ModelResult.qualification_results[0].resolver_status)")
    $Report.Add("MODEL_$($Model)_REPORT_ID: $($ModelResult.report_id)")
    if ($Model -eq "A") { $ModelAReportId = $ModelResult.report_id } else { $ModelBReportId = $ModelResult.report_id }
}

# 5. Verify the resolver fails closed on the intentionally empty bundle.
$BlockedRun = Invoke-NativeCapture { & $Python $Resolver --bundle $BlockedBundle --report $BlockedReportPath }
$Report.Add("")
$Report.Add("=== FAIL-CLOSED EMPTY BUNDLE SMOKE ===")
$Report.Add("ExitCode: $($BlockedRun.ExitCode) (expected 1)")
if ($BlockedRun.ExitCode -ne 1 -or -not (Test-Path -LiteralPath $BlockedReportPath -PathType Leaf)) {
    $Report.Add($BlockedRun.Output)
    $Report.Add("RESULT: PHASE5B4_FAIL_CLOSED_SMOKE_FAILED")
    $Final = $Report -join [Environment]::NewLine
    $Final | Write-Host
    $Final | Set-Content -LiteralPath $ReportPath -Encoding utf8
    try { Set-Clipboard -Value $Final } catch {}
    exit 1
}

$BlockedResult = Get-Content -LiteralPath $BlockedReportPath -Raw -Encoding utf8 | ConvertFrom-Json
$BlockedCodes = @($BlockedResult.findings | ForEach-Object { $_.code })
$RequiredBlockedCodes = @("CONTEXT_REQUEST_REQUIRED", "VALIDATION_CONTEXT_REQUIRED")
$MissingBlockedCodes = @($RequiredBlockedCodes | Where-Object { $_ -notin $BlockedCodes })
if ($BlockedResult.overall_status -ne "CROSS_RECORD_VALIDATION_BLOCKED" -or
    $BlockedResult.summary_counts.errors -ne 0 -or
    $MissingBlockedCodes.Count -gt 0) {
    $Report.Add("BLOCKED_SMOKE_STATUS: $($BlockedResult.overall_status)")
    $Report.Add("BLOCKED_SMOKE_CODES: $($BlockedCodes -join ',')")
    $Report.Add("RESULT: PHASE5B4_FAIL_CLOSED_ASSERTION_FAILED")
    $Final = $Report -join [Environment]::NewLine
    $Final | Write-Host
    $Final | Set-Content -LiteralPath $ReportPath -Encoding utf8
    try { Set-Clipboard -Value $Final } catch {}
    exit 1
}
$Report.Add("BLOCKED_SMOKE_STATUS: $($BlockedResult.overall_status)")
$Report.Add("BLOCKED_SMOKE_CODES: $($BlockedCodes -join ',')")
$Report.Add("BLOCKED_SMOKE_REPORT_ID: $($BlockedResult.report_id)")

$Report.Add("")
$Report.Add("=== HERMES CONTROL DOCUMENT UPDATE ===")
$CurrentPowerShell = (Get-Process -Id $PID).Path
$ControlUpdate = Invoke-NativeCapture {
    & $CurrentPowerShell -NoProfile -ExecutionPolicy Bypass -File $ControlDocUpdater -CommitSha $GitCommit -ValidationReportPath $ReportPath -ContextReportId $ReadyResult.report_id -ModelAReportId $ModelAReportId -ModelBReportId $ModelBReportId
}
$Report.Add("ExitCode: $($ControlUpdate.ExitCode)")
$Report.Add($ControlUpdate.Output)
if ($ControlUpdate.ExitCode -ne 0) {
    $Report.Add("WARNING: Core Phase 5B4 validation passed, but HERMES control documents could not be updated.")
}

$Report.Add("")
$Report.Add("VALIDATED_COMMIT: $GitCommit")
$Report.Add("RESULT: PHASE5B4_IMPLEMENTATION_VALIDATION_PASSED")
$Report.Add("NOTE: Model A/B VERIFIED statuses apply only to deterministic smoke fixtures. They do not authorize specialist promotion, AutoTrading or live execution.")

$Final = $Report -join [Environment]::NewLine
$Final | Write-Host
$Final | Set-Content -LiteralPath $ReportPath -Encoding utf8
try {
    Set-Clipboard -Value $Final
    Write-Host "`nREPORT COPIED." -ForegroundColor Green
}
catch {}

exit 0
