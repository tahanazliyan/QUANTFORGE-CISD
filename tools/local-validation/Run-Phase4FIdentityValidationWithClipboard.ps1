[CmdletBinding()]
param(
    [string]$RepoPath = (Join-Path $env:APPDATA "MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD")
)

$ErrorActionPreference = "Stop"
$Python = Join-Path $env:LOCALAPPDATA "QUANTFORGE-CISD\schema-venv\Scripts\python.exe"
$SyncScript = Join-Path $RepoPath "tools\local-validation\Sync-Repository.ps1"
$Requirements = Join-Path $RepoPath "tools\cisd-validation\requirements-identity.txt"
$SchemaValidator = Join-Path $RepoPath "tools\cisd-validation\validate_schema.py"
$SemanticTests = Join-Path $RepoPath "tools\cisd-validation\test_validate_semantics.py"
$SemanticValidator = Join-Path $RepoPath "tools\cisd-validation\validate_semantics.py"
$SemanticBundle = Join-Path $RepoPath "tools\cisd-validation\semantic_smoke_bundle.json"
$IdentityTests = Join-Path $RepoPath "tools\cisd-validation\test_identity_contract.py"
$IdentityValidator = Join-Path $RepoPath "tools\cisd-validation\validate_identity.py"
$IdentityBundle = Join-Path $RepoPath "tools\cisd-validation\identity_smoke_bundle.json"

$ReportDir = Join-Path $env:LOCALAPPDATA "QUANTFORGE-CISD\validation"
$ReportPath = Join-Path $ReportDir "RP07_Phase4F_IdentityValidation_Latest.txt"
$IdentityReport = Join-Path $ReportDir "RP07_IdentityValidation_Latest.json"
New-Item -ItemType Directory -Force -Path $ReportDir | Out-Null

$Report = [System.Collections.Generic.List[string]]::new()
$Stage = "BOOTSTRAP"
$ExitCodes = [ordered]@{
    Sync = 99; Dependency = 99; Schema = 99; Phase4E_Tests = 99
    Phase4E_Bundle = 99; Phase4F_Tests = 99; Phase4F_Bundle = 99
}

try {
    $Report.Add("QUANTFORGE CISD - RP-07 PHASE 4F IDENTITY VALIDATION")
    $Report.Add("GeneratedAt: $([DateTime]::UtcNow.ToString('o'))")
    $Report.Add("Repository: $RepoPath")
    $Report.Add("Python: $Python")

    $Stage = "BOOTSTRAP"
    foreach ($Required in @($SyncScript, $Python)) {
        if (-not (Test-Path -LiteralPath $Required -PathType Leaf)) {
            throw "REQUIRED_BOOTSTRAP_FILE_MISSING: $Required"
        }
    }

    $Stage = "BRANCH_CHECK"
    $Branch = git -C $RepoPath branch --show-current
    if ($LASTEXITCODE -ne 0) { throw "GIT_BRANCH_CHECK_FAILED" }
    if ($Branch -ne "assistant/direct-development") {
        throw "WRONG_BRANCH: expected assistant/direct-development; found $Branch"
    }
    $Report.Add("Branch: $Branch")

    $Stage = "SAFE_SYNC"
    $SyncOutput = @(& $SyncScript -RepoPath $RepoPath 2>&1)
    $ExitCodes.Sync = $LASTEXITCODE
    $Report.Add("=== SAFE DEVELOPMENT BRANCH SYNC ===")
    $Report.Add(($SyncOutput | Out-String).TrimEnd())
    $Report.Add("SyncExit: $($ExitCodes.Sync)")
    if ($ExitCodes.Sync -ne 0) { throw "SAFE_SYNC_FAILED" }

    foreach ($Required in @($Requirements, $SchemaValidator, $SemanticTests, $SemanticValidator, $SemanticBundle, $IdentityTests, $IdentityValidator, $IdentityBundle)) {
        if (-not (Test-Path -LiteralPath $Required -PathType Leaf)) {
            throw "REQUIRED_PHASE4F_FILE_MISSING: $Required"
        }
    }

    $Stage = "DEPENDENCY_CHECK"
    & $Python -c "import importlib.metadata as m; v=m.version('rfc8785'); print('rfc8785 version:', v); raise SystemExit(0 if v == '0.1.4' else 3)"
    $PackageCheck = $LASTEXITCODE
    if ($PackageCheck -ne 0) {
        $Report.Add("=== INSTALL HASH-PINNED RFC8785 0.1.4 IN ISOLATED VENV ===")
        $InstallOutput = @(& $Python -m pip install --disable-pip-version-check --requirement $Requirements 2>&1)
        $ExitCodes.Dependency = $LASTEXITCODE
        $Report.Add(($InstallOutput | Out-String).TrimEnd())
        if ($ExitCodes.Dependency -ne 0) { throw "RFC8785_DEPENDENCY_INSTALL_FAILED" }
        & $Python -c "import importlib.metadata as m; v=m.version('rfc8785'); print('Verified rfc8785 version:', v); raise SystemExit(0 if v == '0.1.4' else 4)"
        if ($LASTEXITCODE -ne 0) { throw "RFC8785_DEPENDENCY_VERSION_MISMATCH" }
    }
    else {
        $ExitCodes.Dependency = 0
        $Report.Add("Hash-pinned RFC8785 0.1.4 dependency already available.")
    }

    $Stage = "PRIMARY_SCHEMA"
    $SchemaOutput = @(& $Python $SchemaValidator 2>&1)
    $ExitCodes.Schema = $LASTEXITCODE
    $Report.Add("=== DRAFT 2020-12 SCHEMA VALIDATION ===")
    $Report.Add(($SchemaOutput | Out-String).TrimEnd())
    $Report.Add("SchemaExit: $($ExitCodes.Schema)")
    if ($ExitCodes.Schema -ne 0) { throw "SCHEMA_GATE_FAILED" }

    $Stage = "PHASE4E_UNIT_TESTS"
    $EtestOutput = @(& $Python -m unittest discover -s (Split-Path $SemanticTests -Parent) -p "test_validate_semantics.py" 2>&1)
    $ExitCodes.Phase4E_Tests = $LASTEXITCODE
    $Report.Add("=== PHASE 4E UNIT TESTS ===")
    $Report.Add(($EtestOutput | Out-String).TrimEnd())
    $Report.Add("Phase4EUnitTestExit: $($ExitCodes.Phase4E_Tests)")
    if ($ExitCodes.Phase4E_Tests -ne 0) { throw "PHASE4E_UNIT_TESTS_FAILED" }

    $Stage = "PHASE4E_SEMANTIC_BUNDLE"
    $EbundleOutput = @(& $Python $SemanticValidator --bundle $SemanticBundle 2>&1)
    $ExitCodes.Phase4E_Bundle = $LASTEXITCODE
    $Report.Add("=== PHASE 4E SEMANTIC BUNDLE ===")
    $Report.Add(($EbundleOutput | Out-String).TrimEnd())
    $Report.Add("Phase4ESemanticExit: $($ExitCodes.Phase4E_Bundle)")
    if ($ExitCodes.Phase4E_Bundle -ne 0) { throw "PHASE4E_SEMANTIC_BUNDLE_FAILED" }

    $Stage = "PHASE4F_UNIT_TESTS"
    $FtestOutput = @(& $Python -m unittest discover -s (Split-Path $IdentityTests -Parent) -p "test_identity_contract.py" 2>&1)
    $ExitCodes.Phase4F_Tests = $LASTEXITCODE
    $Report.Add("=== PHASE 4F JCS AND IDENTITY TESTS ===")
    $Report.Add(($FtestOutput | Out-String).TrimEnd())
    $Report.Add("Phase4FUnitTestExit: $($ExitCodes.Phase4F_Tests)")
    if ($ExitCodes.Phase4F_Tests -ne 0) { throw "PHASE4F_UNIT_TESTS_FAILED" }

    $Stage = "PHASE4F_IDENTITY_BUNDLE"
    $FbundleOutput = @(& $Python $IdentityValidator --bundle $IdentityBundle --report $IdentityReport 2>&1)
    $ExitCodes.Phase4F_Bundle = $LASTEXITCODE
    $Report.Add("=== PHASE 4F IDENTITY SMOKE BUNDLE ===")
    $Report.Add(($FbundleOutput | Out-String).TrimEnd())
    $Report.Add("Phase4FIdentityExit: $($ExitCodes.Phase4F_Bundle)")
    if ($ExitCodes.Phase4F_Bundle -ne 0) { throw "PHASE4F_IDENTITY_BUNDLE_FAILED" }

    $Report.Add("")
    $Report.Add("RESULT: PHASE4F_IDENTITY_VALIDATION_PASSED")
}
catch {
    $Report.Add("")
    $Report.Add("FAILED_STAGE: $Stage")
    $Report.Add("EXECUTION_ERROR: $($_.Exception.Message)")
    if ($_.ScriptStackTrace) { $Report.Add("SCRIPT_STACK_TRACE: $($_.ScriptStackTrace)") }
    if ($_.InvocationInfo -and $_.InvocationInfo.PositionMessage) {
        $Report.Add("INVOCATION: $($_.InvocationInfo.PositionMessage)")
    }
    $Report.Add("RESULT: PHASE4F_VALIDATION_FAILED_OR_BLOCKED")
}
finally {
    foreach ($Key in $ExitCodes.Keys) { $Report.Add("$($Key)Exit: $($ExitCodes[$Key])") }
    $FinalReport = $Report -join [Environment]::NewLine
    Set-Content -LiteralPath $ReportPath -Value $FinalReport -Encoding UTF8
    try { Set-Clipboard -Value $FinalReport; $ClipboardStatus = "COPIED" }
    catch { $ClipboardStatus = "UNAVAILABLE" }
    Write-Host $FinalReport
    Write-Host "CLIPBOARD_STATUS: $ClipboardStatus"
    Write-Host "REPORT_FILE: $ReportPath"
    if ($ExitCodes.Phase4F_Bundle -eq 0 -and $ExitCodes.Phase4F_Tests -eq 0) { exit 0 }
    if ($ExitCodes.Schema -eq 0 -and $ExitCodes.Phase4E_Tests -eq 0 -and $ExitCodes.Phase4E_Bundle -eq 0) { exit 1 }
    exit 2
}
