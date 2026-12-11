#requires -Version 7.0
[CmdletBinding()]
param()

$ErrorActionPreference = "Stop"

$Repo = Join-Path $env:APPDATA "MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD"
$Python = Join-Path $env:LOCALAPPDATA "QUANTFORGE-CISD\schema-venv\Scripts\python.exe"
$ValidationDir = Join-Path $env:LOCALAPPDATA "QUANTFORGE-CISD\validation\RP07-Phase5B5"
$ReportPath = Join-Path $ValidationDir "RP07_Phase5B5_Validation_Latest.txt"

$Phase5B4Runner = Join-Path $Repo "tools\local-validation\Run-Phase5B4ValidationWithClipboard.ps1"
$Builder = Join-Path $Repo "tools\cisd-validation\build_c1_c2_e2e_smoke_bundle.py"
$Resolver = Join-Path $Repo "tools\cisd-validation\cross_record_resolver.py"
$TestDir = Join-Path $Repo "tools\cisd-validation"
$TestFile = Join-Path $TestDir "test_phase5b5_c1_c2_e2e.py"

$C1Bundle = Join-Path $ValidationDir "c1_e2e_bundle.json"
$C1Report = Join-Path $ValidationDir "c1_e2e_report.json"
$C2Bundle = Join-Path $ValidationDir "c2_e2e_bundle.json"
$C2Report = Join-Path $ValidationDir "c2_e2e_report.json"

New-Item -ItemType Directory -Path $ValidationDir -Force | Out-Null
$Report = [System.Collections.Generic.List[string]]::new()
$Failed = $false
$Stage = "BOOTSTRAP"

function Invoke-NativeCapture {
    param([Parameter(Mandatory)][scriptblock]$Command)
    $PreviousPreference = $ErrorActionPreference
    try {
        $ErrorActionPreference = "Continue"
        $Output = @(& $Command 2>&1)
        $ExitCode = $LASTEXITCODE
    }
    catch {
        $Output = @($_)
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

function Get-GitState {
    $Branch = Invoke-NativeCapture { & git -C $Repo branch --show-current }
    $Head = Invoke-NativeCapture { & git -C $Repo rev-parse HEAD }
    $Status = Invoke-NativeCapture { & git -C $Repo status --porcelain }
    [pscustomobject]@{
        Branch = $Branch.Output.Trim()
        Head = $Head.Output.Trim().ToLowerInvariant()
        Status = $Status.Output.Trim()
        ExitCode = if ($Branch.ExitCode -ne 0 -or $Head.ExitCode -ne 0 -or $Status.ExitCode -ne 0) { 1 } else { 0 }
    }
}

try {
    $Report.Add("=== QUANTFORGE CISD - RP07 PHASE 5B5 VALIDATION ===")
    $Report.Add("GeneratedAt: $([DateTime]::UtcNow.ToString('o'))")
    $Report.Add("Repository: $Repo")
    $Report.Add("PowerShell: $($PSVersionTable.PSVersion)")
    $Report.Add("Python: $Python")
    $Report.Add("")

    foreach ($Required in @($Repo, $Python, $Phase5B4Runner, $Builder, $Resolver, $TestFile)) {
        if (-not (Test-Path -LiteralPath $Required)) {
            throw "REQUIRED_PHASE5B5_FILE_MISSING: $Required"
        }
    }

    $Stage = "REPOSITORY_STATE"
    $InitialState = Get-GitState
    if ($InitialState.ExitCode -ne 0 -or
        $InitialState.Branch -ne "assistant/direct-development" -or
        -not [string]::IsNullOrWhiteSpace($InitialState.Status)) {
        throw "PHASE5B5_REQUIRES_CLEAN_DEVELOPMENT_BRANCH: branch=$($InitialState.Branch); status=$($InitialState.Status)"
    }
    $Report.Add("InitialCommit: $($InitialState.Head)")
    $Report.Add("InitialWorkingTree: CLEAN")

    $Stage = "PHASE5B4_PREREQUISITE"
    $CurrentPowerShell = (Get-Process -Id $PID).Path
    $Phase5B4 = Invoke-NativeCapture {
        & $CurrentPowerShell -NoProfile -ExecutionPolicy Bypass -File $Phase5B4Runner
    }
    $Report.Add("")
    $Report.Add("=== PHASE 5B4 PREREQUISITE ===")
    $Report.Add("ExitCode: $($Phase5B4.ExitCode)")
    $Report.Add($Phase5B4.Output)
    if ($Phase5B4.ExitCode -ne 0 -or $Phase5B4.Output -notmatch "PHASE5B4_IMPLEMENTATION_VALIDATION_PASSED") {
        throw "PHASE5B4_PREREQUISITE_FAILED"
    }

    $PostPrerequisiteState = Get-GitState
    if ($PostPrerequisiteState.ExitCode -ne 0 -or
        $PostPrerequisiteState.Branch -ne "assistant/direct-development" -or
        $PostPrerequisiteState.Head -ne $InitialState.Head -or
        -not [string]::IsNullOrWhiteSpace($PostPrerequisiteState.Status)) {
        throw "REPOSITORY_STATE_CHANGED_DURING_PHASE5B4_PREREQUISITE"
    }

    $Stage = "PHASE5B5_UNIT_TESTS"
    $ExpectedTestCount = 11
    $Tests = Invoke-NativeCapture {
        & $Python -m unittest discover -s $TestDir -p "test_phase5b5_c1_c2_e2e.py"
    }
    $TestMatch = [regex]::Match($Tests.Output, "(?m)^Ran\s+(?<count>\d+)\s+tests?\s+in\s+")
    $TestCount = if ($TestMatch.Success) { [int]$TestMatch.Groups["count"].Value } else { 0 }
    $Report.Add("")
    $Report.Add("=== C1/C2 END-TO-END UNIT TESTS ===")
    $Report.Add("ExitCode: $($Tests.ExitCode)")
    $Report.Add("ExpectedTestCount: $ExpectedTestCount")
    $Report.Add("ExecutedTestCount: $TestCount")
    $Report.Add($Tests.Output)
    if ($Tests.ExitCode -ne 0 -or $TestCount -ne $ExpectedTestCount -or $Tests.Output -notmatch "(?m)^OK\s*$") {
        throw "PHASE5B5_C1_C2_UNIT_TESTS_FAILED"
    }

    foreach ($Model in @("C1", "C2")) {
        $Stage = "MODEL_$($Model)_FIXTURE_BUILD"
        $BundlePath = if ($Model -eq "C1") { $C1Bundle } else { $C2Bundle }
        $ReportPathForModel = if ($Model -eq "C1") { $C1Report } else { $C2Report }

        $Build = Invoke-NativeCapture {
            & $Python $Builder --model $Model --output $BundlePath
        }
        $Report.Add("")
        $Report.Add("=== MODEL $Model FIXTURE BUILD ===")
        $Report.Add("ExitCode: $($Build.ExitCode)")
        $Report.Add($Build.Output)
        if ($Build.ExitCode -ne 0 -or -not (Test-Path -LiteralPath $BundlePath -PathType Leaf)) {
            throw "MODEL_$($Model)_FIXTURE_BUILD_FAILED"
        }

        $Stage = "MODEL_$($Model)_FULL_RESOLVER"
        $Run = Invoke-NativeCapture {
            & $Python $Resolver --bundle $BundlePath --report $ReportPathForModel
        }
        $Report.Add("")
        $Report.Add("=== MODEL $Model FULL RESOLVER ===")
        $Report.Add("ExitCode: $($Run.ExitCode)")
        $Report.Add($Run.Output)
        if ($Run.ExitCode -ne 0 -or -not (Test-Path -LiteralPath $ReportPathForModel -PathType Leaf)) {
            throw "MODEL_$($Model)_FULL_RESOLVER_FAILED"
        }

        $Result = Get-Content -LiteralPath $ReportPathForModel -Raw -Encoding utf8 | ConvertFrom-Json
        if ($Result.overall_status -ne "CROSS_RECORD_VALIDATION_PASSED" -or
            $Result.summary_counts.errors -ne 0 -or
            $Result.summary_counts.blockers -ne 0 -or
            $Result.qualification_results.Count -ne 1 -or
            $Result.qualification_results[0].model_id -ne $Model -or
            $Result.qualification_results[0].resolver_status -ne "VERIFIED") {
            $Report.Add("MODEL_$($Model)_STATUS: $($Result.overall_status)")
            $Report.Add("MODEL_$($Model)_QUALIFICATION: $($Result.qualification_results | ConvertTo-Json -Depth 12 -Compress)")
            $Report.Add("MODEL_$($Model)_FINDINGS: $($Result.findings | ConvertTo-Json -Depth 12 -Compress)")
            throw "MODEL_$($Model)_END_TO_END_ASSERTION_FAILED"
        }

        $Report.Add("MODEL_$($Model)_STATUS: $($Result.overall_status)")
        $Report.Add("MODEL_$($Model)_QUALIFICATION: $($Result.qualification_results[0].resolver_status)")
        $Report.Add("MODEL_$($Model)_REPORT_ID: $($Result.report_id)")
    }

    $FinalState = Get-GitState
    if ($FinalState.ExitCode -ne 0 -or
        $FinalState.Head -ne $InitialState.Head -or
        -not [string]::IsNullOrWhiteSpace($FinalState.Status)) {
        throw "REPOSITORY_STATE_CHANGED_DURING_PHASE5B5_VALIDATION"
    }

    $Report.Add("")
    $Report.Add("VALIDATED_COMMIT: $($InitialState.Head)")
    $Report.Add("RESULT: PHASE5B5_C1_C2_END_TO_END_VALIDATION_PASSED")
    $Report.Add("NOTE: This validates deterministic C1/C2 qualification fixtures and resolver behavior only. It does not authorize specialist promotion, EA compilation, Strategy Tester, AutoTrading or live execution.")
}
catch {
    $Failed = $true
    $Report.Add("")
    $Report.Add("FAILED_STAGE: $Stage")
    $Report.Add("EXECUTION_ERROR: $($_.Exception.Message)")
    if ($_.ScriptStackTrace) {
        $Report.Add("SCRIPT_STACK_TRACE: $($_.ScriptStackTrace)")
    }
}
finally {
    $Final = $Report -join [Environment]::NewLine
    Set-Content -LiteralPath $ReportPath -Value $Final -Encoding utf8
    try {
        Set-Clipboard -Value $Final
        $ClipboardStatus = "COPIED"
    }
    catch {
        $ClipboardStatus = "UNAVAILABLE"
    }
    Write-Host $Final
    Write-Host "CLIPBOARD_STATUS: $ClipboardStatus"
    Write-Host "REPORT_FILE: $ReportPath"
}

if ($Failed) { exit 1 }
exit 0
