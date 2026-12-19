#requires -Version 7.0
[CmdletBinding()]
param()

$ErrorActionPreference = "Stop"
$Repo = Join-Path $env:APPDATA "MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD"
$Python = Join-Path $env:LOCALAPPDATA "QUANTFORGE-CISD\schema-venv\Scripts\python.exe"
$ValidationDir = Join-Path $env:LOCALAPPDATA "QUANTFORGE-CISD\validation\RP07-Phase5A"
$ReportPath = Join-Path $ValidationDir "RP07_Phase5A_TraceabilityAudit_Latest.txt"
$TestPath = Join-Path $Repo "tools\cisd-validation\test_phase5a_traceability_audit.py"
$AuditPath = Join-Path $Repo "tools\cisd-validation\audit_phase5a_traceability.py"

foreach ($RequiredPath in @($Python, $TestPath, $AuditPath)) {
    if (-not (Test-Path -LiteralPath $RequiredPath -PathType Leaf)) {
        throw "Required Phase5A audit file not found: $RequiredPath"
    }
}

New-Item -ItemType Directory -Path $ValidationDir -Force | Out-Null
$Report = [System.Collections.Generic.List[string]]::new()
$Report.Add("=== QUANTFORGE CISD - RP07 PHASE 5A TRACEABILITY AUDIT ===")
$Report.Add("GeneratedAt: $([DateTime]::UtcNow.ToString('o'))")
$Report.Add("Repository: $Repo")
$Report.Add("Python: $Python")
$Report.Add("Branch: $(& git -C $Repo branch --show-current)")
$Report.Add("Commit: $(& git -C $Repo rev-parse HEAD)")
$Report.Add("WorkingTree:")
$Report.Add((& git -C $Repo status --short | Out-String).Trim())
$Report.Add("")

$PreviousNativePreference = $PSNativeCommandUseErrorActionPreference
$PSNativeCommandUseErrorActionPreference = $false
try {
    Push-Location $Repo
    try {
        $Report.Add("=== PHASE 5A AUDIT UNIT TESTS ===")
        $TestArgs = @("-m", "unittest", "discover", "-s", (Join-Path $Repo "tools\cisd-validation"), "-p", "test_phase5a_traceability_audit.py", "-v")
        $TestOutput = @(& $Python @TestArgs 2>&1)
        $TestExit = $LASTEXITCODE
        $Report.Add("ExitCode: $TestExit")
        foreach ($Line in $TestOutput) { $Report.Add([string]$Line) }
        if ($TestExit -ne 0) { throw "Phase5A traceability unit tests failed." }
        $Report.Add("")

        $Report.Add("=== PHASE 5A TRACEABILITY REPOSITORY AUDIT ===")
        $AuditOutput = @(& $Python $AuditPath 2>&1)
        $AuditExit = $LASTEXITCODE
        $Report.Add("ExitCode: $AuditExit")
        foreach ($Line in $AuditOutput) { $Report.Add([string]$Line) }
        $AuditText = [string]::Join([Environment]::NewLine, [string[]]$AuditOutput)
        if ($AuditExit -ne 0 -or $AuditText -notmatch "PHASE5A_TRACEABILITY_AUDIT_PASSED") {
            throw "Phase5A traceability repository audit did not pass."
        }

        $Report.Add("")
        $Report.Add("RESULT: PHASE5A_TRACEABILITY_AUDIT_PASSED")
        $Report.Add("NOTE: Traceability/documentation audit only. It does not resolve evidence gaps or validate RP-01..RP-06 semantic behavior.")
    }
    finally {
        Pop-Location
    }
}
catch {
    $Report.Add("")
    $Report.Add("RESULT: PHASE5A_TRACEABILITY_AUDIT_FAILED")
    $Report.Add("EXECUTION_ERROR: $($_.Exception.Message)")
    $Final = $Report -join [Environment]::NewLine
    Set-Content -LiteralPath $ReportPath -Value $Final -Encoding utf8
    Set-Clipboard -Value $Final
    Write-Host "REPORT_FILE: $ReportPath"
    throw
}
finally {
    $PSNativeCommandUseErrorActionPreference = $PreviousNativePreference
}

$Final = $Report -join [Environment]::NewLine
Set-Content -LiteralPath $ReportPath -Value $Final -Encoding utf8
Set-Clipboard -Value $Final
Write-Host "RESULT: PHASE5A_TRACEABILITY_AUDIT_PASSED"
Write-Host "REPORT_FILE: $ReportPath"
Write-Host "CLIPBOARD_STATUS: COPIED"
