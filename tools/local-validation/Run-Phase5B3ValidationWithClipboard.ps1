[CmdletBinding()]
param(
    [string]$RepoPath = (Join-Path $env:APPDATA "MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD")
)

$ErrorActionPreference = "Stop"

$Python = Join-Path $env:LOCALAPPDATA "QUANTFORGE-CISD\schema-venv\Scripts\python.exe"
$Phase4FRunner = Join-Path $RepoPath "tools\local-validation\Run-Phase4FIdentityValidationWithClipboard.ps1"
$EvidenceSchemaValidator = Join-Path $RepoPath "tools\cisd-validation\validate_evidence_schema.py"
$EvidenceHashTests = Join-Path $RepoPath "tools\cisd-validation\test_evidence_hash_contract.py"

$ReportDir = Join-Path $env:LOCALAPPDATA "QUANTFORGE-CISD\validation"
$ReportPath = Join-Path $ReportDir "RP07_Phase5B3_Validation_Latest.txt"
New-Item -ItemType Directory -Force -Path $ReportDir | Out-Null

$Report = [System.Collections.Generic.List[string]]::new()
$ExecutionFailed = $false
$Stage = "BOOTSTRAP"

function Invoke-NativeCapture {
    param(
        [Parameter(Mandatory = $true)][string]$ExecutablePath,
        [string[]]$Arguments = @()
    )

    # Native stderr is captured without allowing PowerShell 5.1 to terminate
    # orchestration before the child process exit code is recorded.
    $PreviousPreference = $ErrorActionPreference
    try {
        $ErrorActionPreference = "Continue"
        $NativeOutput = @(& $ExecutablePath @Arguments 2>&1)
        $NativeExitCode = $LASTEXITCODE
    }
    finally {
        $ErrorActionPreference = $PreviousPreference
    }

    return [PSCustomObject]@{
        ExitCode = $NativeExitCode
        Output = @($NativeOutput)
    }
}

$ExitCodes = [ordered]@{
    Phase4F_Prerequisite = 99
    EvidenceSchema = 99
    EvidenceHashTests = 99
}

try {
    $Report.Add("QUANTFORGE CISD - RP-07 PHASE 5B-3 VALIDATION")
    $Report.Add("GeneratedAt: $([DateTime]::UtcNow.ToString('o'))")
    $Report.Add("Repository: $RepoPath")
    $Report.Add("Python: $Python")

    foreach ($Required in @($Phase4FRunner, $Python, $EvidenceSchemaValidator, $EvidenceHashTests)) {
        if (-not (Test-Path -LiteralPath $Required -PathType Leaf)) {
            throw "REQUIRED_PHASE5B3_FILE_MISSING: $Required"
        }
    }

    $Stage = "PHASE4F_CHILD_PROCESS"
    $PowerShellExe = (Get-Command powershell.exe -ErrorAction Stop).Source

    $Phase4FResult = Invoke-NativeCapture -ExecutablePath $PowerShellExe -Arguments @("-NoProfile", "-ExecutionPolicy", "Bypass", "-File", $Phase4FRunner, "-RepoPath", $RepoPath)
    $Phase4FOutput = $Phase4FResult.Output
    $ExitCodes.Phase4F_Prerequisite = $Phase4FResult.ExitCode
    $Report.Add("=== PHASE 4F / BASELINE PREREQUISITE ===")
    $Report.Add(($Phase4FOutput | Out-String).TrimEnd())
    $Report.Add("Phase4FPrerequisiteExit: $($ExitCodes.Phase4F_Prerequisite)")
    if ($ExitCodes.Phase4F_Prerequisite -ne 0) {
        throw "PHASE4F_BASELINE_PREREQUISITE_FAILED"
    }

    $Stage = "EVIDENCE_SCHEMA"
    $EvidenceSchemaResult = Invoke-NativeCapture -ExecutablePath $Python -Arguments @($EvidenceSchemaValidator)
    $EvidenceSchemaOutput = $EvidenceSchemaResult.Output
    $ExitCodes.EvidenceSchema = $EvidenceSchemaResult.ExitCode
    $Report.Add("=== PHASE 5B-3 DRAFT 2020-12 EVIDENCE SCHEMA ===")
    $Report.Add(($EvidenceSchemaOutput | Out-String).TrimEnd())
    $Report.Add("EvidenceSchemaExit: $($ExitCodes.EvidenceSchema)")
    if ($ExitCodes.EvidenceSchema -ne 0) {
        throw "PHASE5B3_EVIDENCE_SCHEMA_FAILED_OR_BLOCKED"
    }

    $Stage = "EVIDENCE_HASH_TESTS"
    $EvidenceTestDir = Split-Path $EvidenceHashTests -Parent
    $HashTestResult = Invoke-NativeCapture -ExecutablePath $Python -Arguments @("-m", "unittest", "discover", "-s", $EvidenceTestDir, "-p", "test_evidence_hash_contract.py")
    $HashTestOutput = $HashTestResult.Output
    $ExitCodes.EvidenceHashTests = $HashTestResult.ExitCode
    $Report.Add("=== PHASE 5B-3 JCS / SHA-256 EVIDENCE HASH TESTS ===")
    $Report.Add(($HashTestOutput | Out-String).TrimEnd())
    $Report.Add("EvidenceHashTestsExit: $($ExitCodes.EvidenceHashTests)")
    if ($ExitCodes.EvidenceHashTests -ne 0) {
        throw "PHASE5B3_EVIDENCE_HASH_TESTS_FAILED"
    }

    $Report.Add("")
    $Report.Add("RESULT: PHASE5B3_VALIDATION_PASSED")
}
catch {
    $ExecutionFailed = $true
    $Report.Add("")
    $Report.Add("FAILED_STAGE: $Stage")
    $Report.Add("EXECUTION_ERROR: $($_.Exception.Message)")
    if ($_.ScriptStackTrace) { $Report.Add("SCRIPT_STACK_TRACE: $($_.ScriptStackTrace)") }
    if ($_.InvocationInfo -and $_.InvocationInfo.PositionMessage) {
        $Report.Add("INVOCATION: $($_.InvocationInfo.PositionMessage)")
    }
    $Report.Add("RESULT: PHASE5B3_VALIDATION_FAILED_OR_BLOCKED")
}
finally {
    foreach ($Key in $ExitCodes.Keys) {
        $Report.Add("$($Key)Exit: $($ExitCodes[$Key])")
    }

    $FinalReport = $Report -join [Environment]::NewLine
    Set-Content -LiteralPath $ReportPath -Value $FinalReport -Encoding UTF8

    try {
        Set-Clipboard -Value $FinalReport
        $ClipboardStatus = "COPIED"
    }
    catch {
        $ClipboardStatus = "UNAVAILABLE"
    }

    Write-Host $FinalReport
    Write-Host "CLIPBOARD_STATUS: $ClipboardStatus"
    Write-Host "REPORT_FILE: $ReportPath"

    if ((-not $ExecutionFailed) -and (($ExitCodes.Values | Where-Object { $_ -ne 0 }).Count -eq 0)) {
        exit 0
    }
    exit 1
}
