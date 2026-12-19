[CmdletBinding()]
param(
    [string]$RepoPath = (Join-Path $env:APPDATA "MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD")
)

$ErrorActionPreference = "Stop"
$Python = Join-Path $env:LOCALAPPDATA "QUANTFORGE-CISD\schema-venv\Scripts\python.exe"
$SyncScript = Join-Path $RepoPath "tools\local-validation\Sync-Repository.ps1"
$SchemaValidator = Join-Path $RepoPath "tools\cisd-validation\validate_schema.py"
$SemanticTestsDir = Join-Path $RepoPath "tools\cisd-validation"
$SemanticValidator = Join-Path $SemanticTestsDir "validate_semantics.py"
$SemanticBundle = Join-Path $SemanticTestsDir "semantic_smoke_bundle.json"
$ReportDir = Join-Path $env:LOCALAPPDATA "QUANTFORGE-CISD\validation"
$ReportPath = Join-Path $ReportDir "RP07_Phase4E_Validation_Latest.txt"
$SemanticJsonReport = Join-Path $ReportDir "RP07_SemanticValidation_Latest.json"

New-Item -ItemType Directory -Force -Path $ReportDir | Out-Null
$SyncOutput = @()
$SchemaOutput = @()
$TestOutput = @()
$SemanticOutput = @()
$SyncExit = 99
$SchemaExit = 99
$TestExit = 99
$SemanticExit = 99

try {
    foreach ($RequiredPath in @($SyncScript, $SchemaValidator, $SemanticValidator, $SemanticBundle, $Python)) {
        if (-not (Test-Path -LiteralPath $RequiredPath -PathType Leaf)) {
            throw "Required validation file or interpreter not found: $RequiredPath"
        }
    }

    Write-Host "=== SYNC APPROVED DEVELOPMENT BRANCH ==="
    $SyncOutput = @(& $SyncScript -RepoPath $RepoPath 2>&1)
    $SyncExit = $LASTEXITCODE
    if ($SyncExit -ne 0) { throw "Repository synchronization failed with exit code $SyncExit." }

    Write-Host "=== RUN DRAFT 2020-12 SCHEMA VALIDATOR ==="
    $SchemaOutput = @(& $Python $SchemaValidator 2>&1)
    $SchemaExit = $LASTEXITCODE

    if ($SchemaExit -eq 0) {
        Write-Host "=== RUN PHASE 4E UNIT TESTS ==="
        $TestOutput = @(& $Python -m unittest discover -s $SemanticTestsDir -p "test_*.py" 2>&1)
        $TestExit = $LASTEXITCODE
    }

    if ($SchemaExit -eq 0 -and $TestExit -eq 0) {
        Write-Host "=== RUN PHASE 4E SEMANTIC BUNDLE VALIDATOR ==="
        $SemanticOutput = @(& $Python $SemanticValidator --bundle $SemanticBundle --report $SemanticJsonReport 2>&1)
        $SemanticExit = $LASTEXITCODE
    }

    $SchemaStatus = if ($SchemaExit -eq 0) { "SCHEMA_VALIDATION_PASSED" } else { "SCHEMA_VALIDATION_FAILED_OR_BLOCKED" }
    $TestStatus = if ($SchemaExit -ne 0) { "NOT_RUN_SCHEMA_GATE" } elseif ($TestExit -eq 0) { "SEMANTIC_UNIT_TESTS_PASSED" } else { "SEMANTIC_UNIT_TESTS_FAILED" }
    $SemanticStatus = if ($SchemaExit -ne 0 -or $TestExit -ne 0) { "NOT_RUN_PREREQUISITE_GATE" } elseif ($SemanticExit -eq 0) { "SEMANTIC_VALIDATION_PASSED" } elseif ($SemanticExit -eq 2) { "SEMANTIC_VALIDATION_BLOCKED" } else { "SEMANTIC_VALIDATION_FAILED" }

    $Report = @(
        "QUANTFORGE CISD - RP-07 PHASE 4E VALIDATION"
        "GeneratedAt: $([DateTime]::UtcNow.ToString('o'))"
        "Repository: $RepoPath"
        "Python: $Python"
        "SyncExit: $SyncExit"
        "SchemaExit: $SchemaExit"
        "UnitTestExit: $TestExit"
        "SemanticExit: $SemanticExit"
        ""
        "=== SYNC OUTPUT ==="
        ($SyncOutput | Out-String)
        "=== SCHEMA VALIDATOR OUTPUT ==="
        ($SchemaOutput | Out-String)
        "=== SEMANTIC UNIT TEST OUTPUT ==="
        ($TestOutput | Out-String)
        "=== SEMANTIC BUNDLE OUTPUT ==="
        ($SemanticOutput | Out-String)
        "=== RESULT ==="
        "SchemaStatus: $SchemaStatus"
        "SemanticUnitTestStatus: $TestStatus"
        "SemanticStatus: $SemanticStatus"
        "SemanticJsonReport: $SemanticJsonReport"
    ) -join [Environment]::NewLine

    Set-Content -LiteralPath $ReportPath -Value $Report -Encoding UTF8
    try { Set-Clipboard -Value $Report; $ClipboardStatus = "COPIED" }
    catch { $ClipboardStatus = "UNAVAILABLE: $($_.Exception.Message)" }

    Write-Host ""
    Write-Host "=== FINAL REPORT ==="
    Write-Host $Report
    Write-Host ""
    Write-Host "CLIPBOARD_STATUS: $ClipboardStatus"
    Write-Host "REPORT_FILE: $ReportPath"

    if ($SchemaExit -ne 0) { exit $SchemaExit }
    if ($TestExit -ne 0) { exit 1 }
    exit $SemanticExit
}
catch {
    $Failure = $_ | Out-String
    $FailureReport = @(
        "QUANTFORGE CISD - RP-07 PHASE 4E VALIDATION EXECUTION ERROR"
        "GeneratedAt: $([DateTime]::UtcNow.ToString('o'))"
        "Repository: $RepoPath"
        "SyncExit: $SyncExit"
        "SchemaExit: $SchemaExit"
        "UnitTestExit: $TestExit"
        "SemanticExit: $SemanticExit"
        ""
        $Failure
        "=== PARTIAL SYNC OUTPUT ==="
        ($SyncOutput | Out-String)
        "=== PARTIAL SCHEMA OUTPUT ==="
        ($SchemaOutput | Out-String)
        "=== PARTIAL UNIT TEST OUTPUT ==="
        ($TestOutput | Out-String)
        "=== PARTIAL SEMANTIC OUTPUT ==="
        ($SemanticOutput | Out-String)
    ) -join [Environment]::NewLine
    Set-Content -LiteralPath $ReportPath -Value $FailureReport -Encoding UTF8
    try { Set-Clipboard -Value $FailureReport; $ClipboardStatus = "COPIED" }
    catch { $ClipboardStatus = "UNAVAILABLE: $($_.Exception.Message)" }
    Write-Host $FailureReport
    Write-Host "CLIPBOARD_STATUS: $ClipboardStatus"
    Write-Host "REPORT_FILE: $ReportPath"
    exit 4
}
