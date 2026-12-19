#requires -Version 7.0
[CmdletBinding()]
param()

$ErrorActionPreference = "Stop"
$Repo = Join-Path $env:APPDATA "MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD"
$Python = Join-Path $env:LOCALAPPDATA "QUANTFORGE-CISD\schema-venv\Scripts\python.exe"
$ValidationDir = Join-Path $env:LOCALAPPDATA "QUANTFORGE-CISD\validation\RP07-Phase5B-RP01"
$ReportPath = Join-Path $ValidationDir "RP07_Phase5B_RP01_SourceCorrection_Latest.txt"
$SyncScript = Join-Path $Repo "tools\local-validation\Sync-Repository.ps1"
$TestSuites = @(
    [pscustomobject]@{ Pattern = "test_rp01_source_swing.py"; ExpectedTests = 27 },
    [pscustomobject]@{ Pattern = "test_rp01_evidence_integrity.py"; ExpectedTests = 16 },
    [pscustomobject]@{ Pattern = "test_rp01_source_correction.py"; ExpectedTests = 20 }
)

foreach ($Path in @($Python, $SyncScript)) {
    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) { throw "Required file not found: $Path" }
}
foreach ($Suite in $TestSuites) {
    $TestPath = Join-Path $Repo ("tools\cisd-validation\" + $Suite.Pattern)
    if (-not (Test-Path -LiteralPath $TestPath -PathType Leaf)) {
        throw "Required RP-01 test module not found: $TestPath"
    }
}
New-Item -ItemType Directory -Path $ValidationDir -Force | Out-Null
$Report = [System.Collections.Generic.List[string]]::new()
$Report.Add("=== QUANTFORGE CISD - RP-01 SOURCECORRECTION SPECIALIST ===")
$Report.Add("GeneratedAt: $([DateTime]::UtcNow.ToString('o'))")
$Report.Add("Repository: $Repo")
$Report.Add("Python: $Python")
$Report.Add("PowerShellVersion: $($PSVersionTable.PSVersion.ToString())")
$PreviousNativePreference = $PSNativeCommandUseErrorActionPreference
$PSNativeCommandUseErrorActionPreference = $false
try {
    Push-Location $Repo
    try {
        $Report.Add("=== SAFE REPOSITORY SYNC ===")
        $SyncOutput = @(& pwsh -NoProfile -ExecutionPolicy Bypass -File $SyncScript 2>&1)
        $SyncExit = $LASTEXITCODE
        $Report.Add("SyncExitCode: $SyncExit")
        foreach ($Line in $SyncOutput) { $Report.Add([string]$Line) }
        if ($SyncExit -ne 0) { throw "Safe repository synchronization failed." }

        $Branch = (& git branch --show-current).Trim()
        $Head = (& git rev-parse HEAD).Trim()
        $Status = @(& git status --porcelain)
        $Report.Add("Branch: $Branch")
        $Report.Add("Commit: $Head")
        $Report.Add("WorkingTree: $([string]::Join(';', $Status))")
        if ($Branch -ne "assistant/direct-development") { throw "Unexpected branch: $Branch" }
        if ($Status.Count -gt 0) { throw "Working tree is not clean after sync." }

        $PythonVersionOutput = @(& $Python --version 2>&1)
        $PythonVersionExit = $LASTEXITCODE
        $Report.Add("PythonVersionExitCode: $PythonVersionExit")
        foreach ($Line in $PythonVersionOutput) { $Report.Add("PythonRuntime: $Line") }
        if ($PythonVersionExit -ne 0) { throw "Unable to query the isolated Python runtime version." }

        $TotalTests = 0
        foreach ($Suite in $TestSuites) {
            $Pattern = $Suite.Pattern
            $Report.Add("")
            $Report.Add("=== TEST: $Pattern ===")
            $Report.Add("ExpectedTests: $($Suite.ExpectedTests)")
            $Output = @(& $Python -m unittest discover -s (Join-Path $Repo "tools\cisd-validation") -p $Pattern -v 2>&1)
            $Exit = $LASTEXITCODE
            $Report.Add("ExitCode: $Exit")
            foreach ($Line in $Output) { $Report.Add([string]$Line) }
            if ($Exit -ne 0) { throw "Validation failed for $Pattern" }

            $SummaryText = [string]::Join([Environment]::NewLine, [string[]]$Output)
            $SummaryMatch = [regex]::Match($SummaryText, 'Ran\s+(\d+)\s+tests?')
            if (-not $SummaryMatch.Success) { throw "Test summary count was not found for $Pattern." }
            $ActualTests = [int]$SummaryMatch.Groups[1].Value
            $Report.Add("ObservedTests: $ActualTests")
            if ($ActualTests -ne $Suite.ExpectedTests) {
                throw "Unexpected test count for $Pattern. Expected $($Suite.ExpectedTests), observed $ActualTests."
            }
            $TotalTests += $ActualTests
        }

        if ($TotalTests -ne 63) { throw "Unexpected aggregate RP-01 test count: $TotalTests (expected 63)." }
        $Report.Add("TOTAL_TESTS: $TotalTests/63")
        $Report.Add("")
        $Report.Add("RESULT: RP01_SOURCE_CORRECTION_SPECIALIST_LOCAL_VALIDATION_PASSED")
        $Report.Add("SCOPE: RP-01 source-admission preflight, seven-candle Swing geometry, exact raw-payload byte hashing, existing content-hash recipes, typed-link/scope checks, synchronization-reference regressions, and SourceCorrection endpoint identity/hash/lineage/availability checks. Provenance authenticity and RP-06 dependency closure remain outside this validator.")
        $Report.Add("LIMITATION: This is not policy interpretation, full Validation Context resolution, provider finality proof, EA compilation, Strategy Tester, AutoTrading, or live-trading authorization.")
    }
    finally { Pop-Location }
}
catch {
    $Report.Add("")
    $Report.Add("RESULT: RP01_SOURCE_CORRECTION_SPECIALIST_LOCAL_VALIDATION_FAILED")
    $Report.Add("EXECUTION_ERROR: $($_.Exception.Message)")
    $Final = $Report -join [Environment]::NewLine
    Set-Content -LiteralPath $ReportPath -Value $Final -Encoding utf8
    Set-Clipboard -Value $Final
    Write-Host "REPORT_FILE: $ReportPath"
    throw
}
finally { $PSNativeCommandUseErrorActionPreference = $PreviousNativePreference }
$Final = $Report -join [Environment]::NewLine
Set-Content -LiteralPath $ReportPath -Value $Final -Encoding utf8
Set-Clipboard -Value $Final
Write-Host "RESULT: RP01_SOURCE_CORRECTION_SPECIALIST_LOCAL_VALIDATION_PASSED"
Write-Host "REPORT_FILE: $ReportPath"
Write-Host "CLIPBOARD_STATUS: COPIED"
