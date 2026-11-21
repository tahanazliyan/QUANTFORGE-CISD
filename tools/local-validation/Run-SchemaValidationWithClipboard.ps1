[CmdletBinding()]
param(
    [string]$RepoPath = (Join-Path $env:APPDATA "MetaQuotes\\Terminal\\065434634B76DD288A1DDF20131E8DDB\\MQL5\\Experts\\QUANTFORGE-CISD")
)

$ErrorActionPreference = "Stop"
$Python = Join-Path $env:LOCALAPPDATA "QUANTFORGE-CISD\\schema-venv\\Scripts\\python.exe"
$SyncScript = Join-Path $RepoPath "tools\\local-validation\\Sync-Repository.ps1"
$Validator = Join-Path $RepoPath "tools\\cisd-validation\\validate_schema.py"
$ReportDir = Join-Path $env:LOCALAPPDATA "QUANTFORGE-CISD\\validation"
$ReportPath = Join-Path $ReportDir "RP07_SchemaValidation_Latest.txt"

New-Item -ItemType Directory -Force -Path $ReportDir | Out-Null

$SyncOutput = @()
$ValidationOutput = @()
$SyncExit = 99
$SchemaExit = 99

try {
    if (-not (Test-Path $SyncScript)) { throw "Sync script not found: $SyncScript" }
    if (-not (Test-Path $Validator)) { throw "Schema validator not found: $Validator" }
    if (-not (Test-Path $Python)) { throw "Isolated schema Python not found: $Python" }

    Write-Host "=== SYNC APPROVED DEVELOPMENT BRANCH ==="
    $SyncOutput = @(& $SyncScript -RepoPath $RepoPath 2>&1)
    $SyncExit = $LASTEXITCODE
    if ($SyncExit -ne 0) { throw "Repository synchronization failed with exit code $SyncExit." }

    Write-Host "=== RUN DRAFT 2020-12 SCHEMA VALIDATOR ==="
    $ValidationOutput = @(& $Python $Validator 2>&1)
    $SchemaExit = $LASTEXITCODE

    $Report = @(
        "QUANTFORGE CISD - SCHEMA VALIDATION"
        "GeneratedAt: $([DateTime]::UtcNow.ToString('o'))"
        "Repository: $RepoPath"
        "Python: $Python"
        "SyncExit: $SyncExit"
        "SchemaExit: $SchemaExit"
        ""
        "=== SYNC OUTPUT ==="
        ($SyncOutput | Out-String)
        "=== VALIDATOR OUTPUT ==="
        ($ValidationOutput | Out-String)
        "=== RESULT ==="
        $(if ($SchemaExit -eq 0) { "SCHEMA_VALIDATION_PASSED" } else { "SCHEMA_VALIDATION_FAILED" })
    ) -join [Environment]::NewLine

    Set-Content -LiteralPath $ReportPath -Value $Report -Encoding UTF8

    try {
        Set-Clipboard -Value $Report
        $ClipboardStatus = "COPIED"
    }
    catch {
        $ClipboardStatus = "UNAVAILABLE: $($_.Exception.Message)"
    }

    Write-Host ""
    Write-Host "=== FINAL REPORT ==="
    Write-Host $Report
    Write-Host ""
    Write-Host "CLIPBOARD_STATUS: $ClipboardStatus"
    Write-Host "REPORT_FILE: $ReportPath"

    if ($SchemaExit -ne 0) { exit $SchemaExit }
    exit 0
}
catch {
    $Failure = $_ | Out-String
    $FailureReport = @(
        "QUANTFORGE CISD - SCHEMA VALIDATION EXECUTION ERROR"
        "GeneratedAt: $([DateTime]::UtcNow.ToString('o'))"
        "Repository: $RepoPath"
        "SyncExit: $SyncExit"
        "SchemaExit: $SchemaExit"
        ""
        $Failure
        "=== PARTIAL SYNC OUTPUT ==="
        ($SyncOutput | Out-String)
        "=== PARTIAL VALIDATOR OUTPUT ==="
        ($ValidationOutput | Out-String)
    ) -join [Environment]::NewLine
    Set-Content -LiteralPath $ReportPath -Value $FailureReport -Encoding UTF8
    try { Set-Clipboard -Value $FailureReport; $ClipboardStatus = "COPIED" }
    catch { $ClipboardStatus = "UNAVAILABLE: $($_.Exception.Message)" }
    Write-Host $FailureReport
    Write-Host "CLIPBOARD_STATUS: $ClipboardStatus"
    Write-Host "REPORT_FILE: $ReportPath"
    exit 4
}
