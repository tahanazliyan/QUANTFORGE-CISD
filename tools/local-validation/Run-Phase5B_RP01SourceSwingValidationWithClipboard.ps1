#requires -Version 7.0
[CmdletBinding()]
param()

$ErrorActionPreference = "Stop"
$Repo = Join-Path $env:APPDATA "MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD"
$Python = Join-Path $env:LOCALAPPDATA "QUANTFORGE-CISD\schema-venv\Scripts\python.exe"
$ValidationDir = Join-Path $env:LOCALAPPDATA "QUANTFORGE-CISD\validation\RP07-Phase5B-RP01"
$ReportPath = Join-Path $ValidationDir "RP07_Phase5B_RP01_SourceSwing_Latest.txt"
$TestPath = Join-Path $Repo "tools\cisd-validation\test_rp01_source_swing.py"

foreach ($Path in @($Python, $TestPath)) {
    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) {
        throw "Required RP-01 validation file not found: $Path"
    }
}

New-Item -ItemType Directory -Path $ValidationDir -Force | Out-Null
$Report = [System.Collections.Generic.List[string]]::new()
$Report.Add("=== QUANTFORGE CISD - RP-07 PHASE 5B RP-01 SOURCE & SWING ===")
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
        $Report.Add("=== RP-01 SOURCE & SWING UNIT TESTS ===")
        $Output = @(& $Python -m unittest discover -s (Join-Path $Repo "tools\cisd-validation") -p "test_rp01_source_swing.py" -v 2>&1)
        $Exit = $LASTEXITCODE
        $Report.Add("ExitCode: $Exit")
        foreach ($Line in $Output) { $Report.Add([string]$Line) }
        if ($Exit -ne 0) { throw "RP-01 Source & Swing unit tests failed." }

        $Report.Add("")
        $Report.Add("RESULT: RP01_SOURCE_SWING_UNIT_TESTS_PASSED")
        $Report.Add("SCOPE: Source-admission evidence preflight and deterministic seven-candle Swing geometry. No provider is selected; no live MT5 adapter is implemented.")
        $Report.Add("LIMITATION: Source admission remains blocked until exact SOURCE_ADMISSION policy-body interpretation and authoritative source/calendar/specification evidence are supplied.")
    }
    finally { Pop-Location }
}
catch {
    $Report.Add("")
    $Report.Add("RESULT: RP01_SOURCE_SWING_UNIT_TESTS_FAILED")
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
Write-Host "RESULT: RP01_SOURCE_SWING_UNIT_TESTS_PASSED"
Write-Host "REPORT_FILE: $ReportPath"
Write-Host "CLIPBOARD_STATUS: COPIED"
