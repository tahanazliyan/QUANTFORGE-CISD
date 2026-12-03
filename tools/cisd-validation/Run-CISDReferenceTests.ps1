[CmdletBinding()]
param(
    [string]$PythonPath = ""
)

$ErrorActionPreference = "Stop"

$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$TestRoot = Join-Path $PSScriptRoot "tests"
$ReportRoot = Join-Path $env:LOCALAPPDATA "QUANTFORGE-CISD\validation"

if (-not (Test-Path -LiteralPath $TestRoot -PathType Container)) {
    throw "Test directory not found: $TestRoot"
}

if ([string]::IsNullOrWhiteSpace($PythonPath)) {
    $PythonCommand = Get-Command python -ErrorAction SilentlyContinue
    if (-not $PythonCommand) {
        throw "Python was not found on PATH. Install Python or pass -PythonPath."
    }
    $PythonPath = $PythonCommand.Source
}

if (-not (Test-Path -LiteralPath $PythonPath -PathType Leaf)) {
    throw "Python executable not found: $PythonPath"
}

New-Item -ItemType Directory -Path $ReportRoot -Force | Out-Null
$Stamp = (Get-Date).ToUniversalTime().ToString("yyyyMMddTHHmmssZ")
$LogPath = Join-Path $ReportRoot "cisd-reference-tests-$Stamp.log"
$JsonPath = Join-Path $ReportRoot "cisd-reference-tests-$Stamp.json"

$StartedUtc = (Get-Date).ToUniversalTime().ToString("o")
$PythonVersion = (& $PythonPath --version 2>&1 | Out-String).Trim()

Push-Location $RepoRoot
try {
    $OutputLines = & $PythonPath -m unittest discover -s $TestRoot -p "test_*.py" -v 2>&1
    $ExitCode = $LASTEXITCODE
}
finally {
    Pop-Location
}

$FinishedUtc = (Get-Date).ToUniversalTime().ToString("o")
$OutputText = ($OutputLines | Out-String).TrimEnd()
$OutputText | Set-Content -LiteralPath $LogPath -Encoding UTF8

$Status = if ($ExitCode -eq 0) { "REFERENCE_TESTS_PASSED" } else { "REFERENCE_TESTS_FAILED" }
$LogHash = (Get-FileHash -LiteralPath $LogPath -Algorithm SHA256).Hash

$Report = [ordered]@{
    status = $Status
    exit_code = $ExitCode
    started_utc = $StartedUtc
    finished_utc = $FinishedUtc
    repository_root = $RepoRoot
    test_root = $TestRoot
    python_executable = $PythonPath
    python_version = $PythonVersion
    log_path = $LogPath
    log_sha256 = $LogHash
}

$Report | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $JsonPath -Encoding UTF8
$Summary = @(
    "Status       : $Status"
    "ExitCode     : $ExitCode"
    "Python       : $PythonPath"
    "PythonVersion: $PythonVersion"
    "Log          : $LogPath"
    "Report       : $JsonPath"
    "LogSHA256    : $LogHash"
    ""
    $OutputText
) -join [Environment]::NewLine

$Summary | Set-Clipboard
Write-Output $Summary
Write-Output "REPORT_JSON: $JsonPath"

if ($ExitCode -ne 0) {
    exit $ExitCode
}
